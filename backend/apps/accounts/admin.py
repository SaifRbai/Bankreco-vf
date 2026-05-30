from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Client, BankAdvisor, Administrator, AuditLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'role', 'is_active', 'must_change_password', 'created_at')
    list_filter = ('role', 'is_active', 'must_change_password')
    search_fields = ('email', 'username')
    ordering = ('-created_at',)
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Rôle & Statut', {'fields': ('role', 'is_active', 'is_staff', 'must_change_password')}),
        ('Permissions', {'fields': ('groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'role', 'password1', 'password2'),
        }),
    )


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('user', 'situation_familiale', 'situation_pro', 'revenus_net', 'nb_enfants')
    search_fields = ('user__username', 'user__email')


@admin.register(BankAdvisor)
class BankAdvisorAdmin(admin.ModelAdmin):
    list_display = ('user', 'matricule', 'branch')
    search_fields = ('user__username', 'matricule', 'branch')


@admin.register(Administrator)
class AdministratorAdmin(admin.ModelAdmin):
    list_display = ('user',)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'admin', 'action', 'target_user', 'detail')
    list_filter = ('action',)
    search_fields = ('target_user', 'admin__username')
    readonly_fields = ('admin', 'action', 'target_user', 'detail', 'timestamp')
