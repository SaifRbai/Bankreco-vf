from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.core.mail import send_mail
from django.conf import settings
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

    def save_model(self, request, obj, form, change):
        # Récupérer l'état AVANT le save de l'admin (qui inclut les changements du formulaire)
        if change:
            old_obj = User.objects.get(pk=obj.pk)
        else:
            old_obj = None
            
        super().save_model(request, obj, form, change)
        
        # Après le save du formulaire, vérifier si on doit réactiver
        if change and old_obj and not old_obj.is_active and obj.is_active:
            # Réactiver et débloquer
            obj.unlock()
            
            AuditLog.objects.create(
                admin=request.user,
                action='toggle_active',
                target_user=obj.username,
                detail=f"Compte réactivé par l'admin {request.user.username}. Tentatives de connexion réinitialisées."
            )
            
            try:
                send_mail(
                    'Votre compte a été réactivé',
                    f'Bonjour {obj.username},\n\nVotre compte a été réactivé par un administrateur. Vous pouvez désormais vous reconnecter.\n\nCordialement,\nL\'équipe BankReco',
                    settings.DEFAULT_FROM_EMAIL,
                    [obj.email],
                    fail_silently=False,
                )
            except Exception as e:
                print(f"Erreur lors de l'envoi de l'email : {e}")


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
