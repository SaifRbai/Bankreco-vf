from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from .models import User, Client, BankAdvisor, Administrator, AuditLog
from .forms import LoginForm, CreateUserForm, ChangePasswordForm
from .utils import (
    generate_temp_password, send_account_creation_email, 
    send_account_activated_email, send_failed_login_attempt_email,
    send_account_locked_email
)
from .decorators import admin_required


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    form = LoginForm(request, data=request.POST or None)

    if request.method == 'POST':
        email = request.POST.get('username', '').strip()

        # Vérifier si le compte existe et est verrouillé
        try:
            user_check = User.objects.get(email=email)
            if user_check.is_locked_out():
                remaining = int((user_check.lockout_until - timezone.now()).total_seconds() // 60) + 1
                messages.error(
                    request,
                    f"Compte temporairement verrouillé suite à trop de tentatives. "
                    f"Réessayez dans {remaining} minute(s)."
                )
                return render(request, 'auth/login.html', {'form': form})
        except User.DoesNotExist:
            pass

        if form.is_valid():
            user = form.get_user()
            user.reset_failed_attempts()
            login(request, user)
            if user.must_change_password:
                return redirect('accounts:change_password')
            return redirect('dashboard:home')
        else:
            # Identifiants incorrects — incrémenter le compteur
            try:
                user_check = User.objects.get(email=email)
                user_check.register_failed_attempt()
                
                # NOUVEAU : Notification au 3ème essai
                if user_check.failed_login_attempts == 3:
                    try:
                        send_failed_login_attempt_email(user_check)
                    except Exception as e:
                        import logging
                        logger = logging.getLogger(__name__)
                        logger.error(f"Erreur lors de l'envoi de l'email d'alerte : {e}", exc_info=True)
                        print(f"Erreur lors de l'envoi de l'email d'alerte : {e}")
                
                remaining_attempts = max(0, 5 - user_check.failed_login_attempts)
                if user_check.is_locked_out():
                    try:
                        send_account_locked_email(user_check)
                    except Exception as e:
                        import logging
                        logger = logging.getLogger(__name__)
                        logger.error(f"Erreur lors de l'envoi de l'email de blocage : {e}", exc_info=True)
                        print(f"Erreur lors de l'envoi de l'email de blocage : {e}")
                    
                    messages.error(
                        request,
                        "Compte verrouillé pendant 15 minutes après 5 tentatives échouées."
                    )
                elif remaining_attempts > 0:
                    messages.error(
                        request,
                        f"Identifiants invalides. Il vous reste {remaining_attempts} tentative(s) avant verrouillage."
                    )
            except User.DoesNotExist:
                pass

    return render(request, 'auth/login.html', {'form': form})


def invite_login_view(request):
    """Lien depuis les emails d'invitation : déconnecte l'utilisateur courant puis affiche le login."""
    if request.user.is_authenticated:
        logout(request)
    return redirect('accounts:login')


@login_required
def logout_view(request):
    logout(request)
    return redirect('accounts:login')


@login_required
def change_password_view(request):
    form = ChangePasswordForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        request.user.set_password(form.cleaned_data['new_password'])
        request.user.must_change_password = False
        request.user.save()
        update_session_auth_hash(request, request.user)
        messages.success(request, "Mot de passe mis à jour avec succès.")
        return redirect('dashboard:home')
    return render(request, 'auth/change_password.html', {'form': form})


@login_required
@admin_required
def admin_users_list(request):
    users = User.objects.exclude(id=request.user.id).order_by('-created_at')
    audit_logs = AuditLog.objects.select_related('admin')[:20]
    return render(request, 'admin/users_list.html', {'users': users, 'audit_logs': audit_logs})


@login_required
@admin_required
def admin_create_user(request):
    form = CreateUserForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        temp_password = generate_temp_password()

        user = User.objects.create_user(
            email=data['email'],
            username=data['username'],
            password=temp_password,
            role=data['role'],
            must_change_password=True,
        )

        if data['role'] == 'client':
            Client.objects.create(user=user, telephone=data.get('telephone', ''))
        elif data['role'] == 'advisor':
            BankAdvisor.objects.create(
                user=user,
                matricule=data['matricule'],
                branch=data['branch'],
            )

        AuditLog.objects.create(
            admin=request.user,
            action='create_user',
            target_user=user.username,
            detail=f"Rôle : {user.get_role_display()} | Email : {user.email}",
        )

        try:
            send_account_creation_email(user, temp_password)
            messages.success(
                request,
                f"Compte créé pour {user.username}. Un email a été envoyé à {user.email}."
            )
        except Exception as e:
            messages.warning(
                request,
                f"Compte créé mais email échoué : {e}. Mot de passe temporaire : {temp_password}"
            )

        return redirect('accounts:admin_users_list')

    return render(request, 'admin/create_user.html', {'form': form})


@login_required
@admin_required
def admin_toggle_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if not user.is_active:
        # Réactiver et débloquer
        user.unlock()
        status = "activé"
        
        # Notification email (utiliser la même logique que admin.py)
        try:
            send_mail(
                'Votre compte a été réactivé',
                f'Bonjour {user.username},\n\nVotre compte a été réactivé par un administrateur. Vous pouvez désormais vous reconnecter.\n\nCordialement,\nL\'équipe BankReco',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
        except Exception as e:
            messages.warning(request, f"Compte activé, mais notification email échouée : {e}")
    else:
        user.is_active = False
        user.save(update_fields=['is_active'])
        status = "désactivé"

    AuditLog.objects.create(
        admin=request.user,
        action='toggle_active',
        target_user=user.username,
        detail=f"Compte {status} par {request.user.username}.{' Tentatives réinitialisées.' if status == 'activé' else ''}",
    )

    messages.success(request, f"L'utilisateur {user.username} a été {status}.")
    return redirect('accounts:admin_users_list')


@login_required
@admin_required
def admin_unlock_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    # Utiliser la méthode unlock() du modèle pour une réinitialisation complète et cohérente
    user.unlock()

    # Envoyer l'email de notification (utiliser la même logique que les autres vues)
    try:
        send_mail(
            'Votre compte a été réactivé',
            f'Bonjour {user.username},\n\nVotre compte a été réactivé par un administrateur. Vous pouvez désormais vous reconnecter.\n\nCordialement,\nL\'équipe BankReco',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
    except Exception as e:
        messages.warning(request, f"Compte débloqué, mais l'email de notification a échoué : {e}")

    AuditLog.objects.create(
        admin=request.user,
        action='unlock_user',
        target_user=user.username,
        detail="Compte débloqué et réactivé par administrateur. Tentatives réinitialisées.",
    )

    messages.success(request, f"L'utilisateur {user.username} a été débloqué et réactivé.")
    return redirect('accounts:admin_users_list')

@login_required
@admin_required
def admin_delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        username = user.username
        email = user.email
        AuditLog.objects.create(
            admin=request.user,
            action='delete_user',
            target_user=username,
            detail=f"Email supprimé : {email}",
        )
        user.delete()
        messages.success(request, f"L'utilisateur {username} a été supprimé.")
        return redirect('accounts:admin_users_list')
    return render(request, 'admin/confirm_delete_user.html', {'target_user': user})


@login_required
@admin_required
def admin_change_role(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        new_role = request.POST.get('new_role')
        allowed = [r[0] for r in User.ROLE_CHOICES]
        if new_role not in allowed:
            messages.error(request, "Rôle invalide.")
            return redirect('accounts:admin_users_list')

        old_role = user.get_role_display()
        user.role = new_role

        # Mettre à jour is_staff si passage en admin
        user.is_staff = (new_role == 'admin')
        user.save()

        # Créer le profil lié si nécessaire
        if new_role == 'client' and not hasattr(user, 'client_profile'):
            Client.objects.create(user=user)
        elif new_role == 'advisor' and not hasattr(user, 'advisor_profile'):
            matricule = request.POST.get('matricule', f"MAT-{user.id}")
            branch = request.POST.get('branch', 'Non définie')
            BankAdvisor.objects.create(user=user, matricule=matricule, branch=branch)
        elif new_role == 'admin' and not hasattr(user, 'admin_profile'):
            Administrator.objects.create(user=user)

        AuditLog.objects.create(
            admin=request.user,
            action='change_role',
            target_user=user.username,
            detail=f"{old_role} → {user.get_role_display()}",
        )

        messages.success(
            request,
            f"Rôle de {user.username} changé : {old_role} → {user.get_role_display()}."
        )

    return redirect('accounts:admin_users_list')
