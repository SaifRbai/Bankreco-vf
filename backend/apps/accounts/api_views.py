import re
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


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
