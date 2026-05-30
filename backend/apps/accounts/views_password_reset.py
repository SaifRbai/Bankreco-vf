"""Reset password par email — request + confirm (token expiry 1h)."""
import secrets
from datetime import timedelta

from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from .models import User, PasswordResetToken
from .api_views import _validate_password_strength


TOKEN_VALIDITY = timedelta(hours=1)


def _send_reset_email(user, token_value, reset_link):
    """Envoie l'email avec le lien de reset. Lève une exception si SMTP échoue."""
    context = {
        'username': user.username,
        'reset_link': reset_link,
        'expiry_hours': 1,
    }
    try:
        html_message = render_to_string('email/password_reset.html', context)
    except Exception:
        html_message = None
    plain_message = (
        f"Bonjour {user.username},\n\n"
        f"Vous avez demandé la réinitialisation de votre mot de passe BankReco.\n"
        f"Cliquez sur ce lien (valide 1 heure) :\n\n"
        f"{reset_link}\n\n"
        f"Si vous n'êtes pas à l'origine de cette demande, ignorez ce message.\n\n"
        f"BankReco"
    )
    send_mail(
        subject="Réinitialisation de votre mot de passe BankReco",
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )


class PasswordResetRequestView(APIView):
    """
    POST /api/auth/password-reset/request/
    Body: { "email": "..." }

    Toujours retourne 200 même si l'email n'existe pas (anti-énumération).
    Génère un token, l'enregistre, envoie l'email avec le lien.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get('email') or '').strip().lower()
        if not email:
            return Response(
                {'email': "L'adresse email est requise."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        generic_response = Response(
            {'detail': "Si un compte existe pour cette adresse, un email vient d'être envoyé."},
            status=status.HTTP_200_OK,
        )

        try:
            user = User.objects.get(email__iexact=email, is_active=True)
        except User.DoesNotExist:
            return generic_response

        token_value = secrets.token_urlsafe(32)
        PasswordResetToken.objects.create(
            user=user,
            token=token_value,
            expires_at=timezone.now() + TOKEN_VALIDITY,
        )

        frontend_base = getattr(
            settings, 'FRONTEND_URL', 'http://localhost:5173'
        )
        reset_link = f"{frontend_base}/reset-password?token={token_value}"

        try:
            _send_reset_email(user, token_value, reset_link)
        except Exception:
            # En dev (console backend) ça ne lèvera pas ; en prod si SMTP fail
            # on retourne quand même succès générique mais on log.
            import logging
            logging.getLogger(__name__).exception("SMTP failed for password reset")

        return generic_response


class PasswordResetConfirmView(APIView):
    """
    POST /api/auth/password-reset/confirm/
    Body: { "token": "...", "new_password": "...", "confirm_password": "..." }

    Vérifie le token, applique le nouveau mot de passe, marque le token comme utilisé.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        token_value = (request.data.get('token') or '').strip()
        new_password = (request.data.get('new_password') or '').strip()
        confirm_password = (request.data.get('confirm_password') or '').strip()

        errors = {}
        if not token_value:
            errors['token'] = "Token manquant."
        if not new_password:
            errors['new_password'] = "Nouveau mot de passe requis."
        if not confirm_password:
            errors['confirm_password'] = "Confirmation requise."
        if errors:
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm_password:
            return Response(
                {'confirm_password': "Les mots de passe ne correspondent pas."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        strength_errors = _validate_password_strength(new_password)
        if strength_errors:
            return Response(
                {'new_password': strength_errors[0]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = PasswordResetToken.objects.select_related('user').get(token=token_value)
        except PasswordResetToken.DoesNotExist:
            return Response(
                {'token': "Token invalide ou expiré."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not token.is_valid():
            return Response(
                {'token': "Token invalide ou expiré."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = token.user
        user.set_password(new_password)
        user.must_change_password = False
        # Si le compte était verrouillé, on le déverrouille
        user.failed_login_attempts = 0
        user.lockout_until = None
        user.save(update_fields=[
            'password', 'must_change_password',
            'failed_login_attempts', 'lockout_until',
        ])
        token.mark_used()

        return Response(
            {'detail': "Mot de passe réinitialisé avec succès. Vous pouvez maintenant vous connecter."},
            status=status.HTTP_200_OK,
        )
