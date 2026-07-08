import re
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, Client, BankAdvisor
from .serializers import PublicRegisterSerializer
from .utils import send_account_opening_request_email, send_account_opening_client_alert_email


def _validate_password_strength(password: str):
    """Retourne une liste d'erreurs si le mot de passe ne respecte pas les règles."""
    errors = []
    if len(password) < 8:
        errors.append("Le mot de passe doit contenir au moins 8 caractères.")
    if not re.search(r'[A-Z]', password):
        errors.append("Le mot de passe doit contenir au moins une majuscule.")
    if not re.search(r'\d', password):
        errors.append("Le mot de passe doit contenir au moins un chiffre.")
    return errors


class RegisterAPIView(APIView):
    """
    POST /api/auth/register/
    Body: role + role-specific fields
    Returns JWT tokens on success.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PublicRegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        role = data['role']

        password_errors = _validate_password_strength(data['password'])
        if password_errors:
            return Response({'password': password_errors[0]}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(
            email=data['email'],
            username=data['username'],
            password=data['password'],
            role=role,
            is_active=True,
            must_change_password=False,
        )

        # Envoyer l'email de notification aux admins
        try:
            send_account_opening_request_email(user)
        except Exception:
            pass

        # Envoyer l'email de notification au client
        try:
            send_account_opening_client_alert_email(user)
        except Exception:
            pass

        if role in ('client', 'client_societe'):
            sector_obj = None
            if data.get('sector_id'):
                try:
                    from apps.credits.models import Sector
                    sector_obj = Sector.objects.get(pk=data['sector_id'])
                except Exception:
                    pass
            Client.objects.create(
                user=user,
                telephone=data.get('telephone', ''),
                date_naissance=data.get('date_naissance'),
                address=data.get('address', ''),
                fiscal_registration=data.get('fiscal_registration', ''),
                sector=sector_obj,
                primary_need=data.get('primary_need') or None,
                company_age_years=data.get('company_age_years'),
                annual_revenue=data.get('annual_revenue'),
                employee_count=data.get('employee_count'),
            )
        elif role == 'advisor':
            BankAdvisor.objects.create(
                user=user,
                matricule=data['matricule'],
                branch=data['branch'],
            )

        refresh = RefreshToken.for_user(user)
        refresh['user_id'] = user.id
        refresh['username'] = user.username
        refresh['role'] = user.role
        refresh['must_change_password'] = False

        return Response(
            {
                'detail': "Compte créé avec succès.",
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )


class ChangePasswordAPIView(APIView):
    """
    POST /api/auth/change-password/
    Body: { "old_password": "...", "new_password": "...", "confirm_password": "..." }

    Requiert un token JWT valide.
    Après succès : retourne de nouveaux tokens avec must_change_password=False.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old_password = request.data.get('old_password', '').strip()
        new_password = request.data.get('new_password', '').strip()
        confirm_password = request.data.get('confirm_password', '').strip()

        errors = {}

        if not old_password:
            errors['old_password'] = "L'ancien mot de passe est requis."
        if not new_password:
            errors['new_password'] = "Le nouveau mot de passe est requis."
        if not confirm_password:
            errors['confirm_password'] = "La confirmation du mot de passe est requise."

        if errors:
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)

        # Vérifier l'ancien mot de passe
        if not request.user.check_password(old_password):
            return Response(
                {'old_password': "L'ancien mot de passe est incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Vérifier la confirmation
        if new_password != confirm_password:
            return Response(
                {'confirm_password': "Les mots de passe ne correspondent pas."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Vérifier la robustesse
        strength_errors = _validate_password_strength(new_password)
        if strength_errors:
            return Response(
                {'new_password': strength_errors[0]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Appliquer le changement
        user = request.user
        user.set_password(new_password)
        user.must_change_password = False
        user.temp_password_expires_at = None
        user.save(update_fields=['password', 'must_change_password', 'temp_password_expires_at'])

        # Générer de nouveaux tokens avec must_change_password=False
        refresh = RefreshToken.for_user(user)
        refresh['user_id'] = user.id
        refresh['username'] = user.username
        refresh['role'] = user.role
        refresh['must_change_password'] = False

        return Response(
            {
                'detail': "Mot de passe mis à jour avec succès.",
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            },
            status=status.HTTP_200_OK,
        )
