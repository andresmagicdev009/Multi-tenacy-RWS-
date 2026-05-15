from django.core.management.base import BaseCommand
from django.db import connection
from apps.tenants.models import Project, Task

class Command(BaseCommand):
    help = 'Configura Row-Level Security en todas las tablas'

    def handle(self, *args, **options):
        self.stdout.write('🔒 Configurando RLS...')
        
        # Habilitar RLS en cada modelo
        models_with_rls = [Project, Task]
        
        for model in models_with_rls:
            try:
                model.enable_rls()
                self.stdout.write(
                    self.style.SUCCESS(f'✓ RLS habilitado en {model.__name__}')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Error en {model.__name__}: {e}')
                )
        
        self.stdout.write(self.style.SUCCESS('\n✅ RLS configurado correctamente'))