from django.db import models, connection
from django.contrib.auth.models import User


class Tenant(models.Model):
    
    name = models.CharField(max_length=255, unique=True)
    schema_name = models.CharField(max_length=63, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'tenants'
    
    def __str__(self):
        return self.name
    
class TenantUser(models.Model):
    "User=Tenant"
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, default='member')
    
    class Meta:
        db_table = 'tenant_users'
        unique_together = ('user', 'tenant')
    
    def __str__(self):
        return f"{self.user.username} @ {self.tenant.name}"
    
class Project(models.Model):
    """Modelo con RLS - cada proyecto pertenece a un tenant"""
    tenant = models.ForeignKey(
        Tenant, 
        on_delete=models.CASCADE,
        db_column='tenant_id' 
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta: 
        db_table = 'projects'
        indexes = [
            models.Index(fields=['tenant']) # Performance
        ]
    
    def __str__(self):
        return f"{self.name} ({self.tenant.name})"
    
    @classmethod
    def enable_rls(cls):
        """Habilita RLS en esta tabla"""
        with connection.cursor() as cursor:
            # Habilitar RLS
            cursor.execute(f"""
                ALTER TABLE {cls._meta.db_table} ENABLE ROW LEVEL SECURITY;
            """)
            
            # Política: usuarios solo ven sus datos
            cursor.execute(f"""
                DROP POLICY IF EXISTS tenant_isolation_policy ON {cls._meta.db_table};
                
                CREATE POLICY tenant_isolation_policy ON {cls._meta.db_table}
                USING (tenant_id = current_setting('app.current_tenant_id')::integer)
                WITH CHECK (tenant_id = current_setting('app.current_tenant_id')::integer);
            """)
            

class Task(models.Model):
    """Otro modelo con RLS"""
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        db_column='tenant_id'
    )
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tasks'
        indexes = [
            models.Index(fields=['tenant']),
        ]

    def __str__(self):
        return self.title

    @classmethod
    def enable_rls(cls):
        """Habilita RLS en esta tabla"""
        with connection.cursor() as cursor:
            cursor.execute(f"""
                ALTER TABLE {cls._meta.db_table} ENABLE ROW LEVEL SECURITY;
            """)
            
            cursor.execute(f"""
                DROP POLICY IF EXISTS tenant_isolation_policy ON {cls._meta.db_table};
                
                CREATE POLICY tenant_isolation_policy ON {cls._meta.db_table}
                USING (tenant_id = current_setting('app.current_tenant_id')::integer)
                WITH CHECK (tenant_id = current_setting('app.current_tenant_id')::integer);
            """)