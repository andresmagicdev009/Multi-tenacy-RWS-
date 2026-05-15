from django.db import connection
from django.http import HttpResponseForbidden
from .models import TenantUser

class TenantMiddleware:
    """
    Establece el tenant_id en PostgreSQL para cada request.
    RLS filtrará automáticamente los datos.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Solo para usuarios autenticados
        if request.user.is_authenticated:
            tenant_id = self._get_tenant_id(request.user)
            
            if tenant_id:
                self._set_tenant(tenant_id)
            else:
                # Usuario sin tenant asignado
                return HttpResponseForbidden("No tenant assigned")
        else:
            # Request anónimo - establecer tenant_id = 0 (sin acceso)
            self._set_tenant(0)

        response = self.get_response(request)
        return response

    def _get_tenant_id(self, user):
        """Obtiene el tenant_id del usuario"""
        try:
            # Podrías guardar esto en sesión para optimizar
            tenant_user = TenantUser.objects.select_related('tenant').get(user=user)
            return tenant_user.tenant.id
        except TenantUser.DoesNotExist:
            return None

    def _set_tenant(self, tenant_id):
        """Establece el tenant_id en PostgreSQL"""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.current_tenant_id', %s, false)",
                [str(tenant_id)]
            )