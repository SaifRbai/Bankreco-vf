from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User

class BankRecoTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['user_id'] = user.id
        token['username'] = user.username
        token['role'] = user.role
        token['must_change_password'] = user.must_change_password
        return token

    def validate(self, attrs):
        # DRF SimpleJWT uses 'email' field for the identifier defined in USERNAME_FIELD
        email = attrs.get('email')
        
        try:
            user = User.objects.get(email=email)
            user.refresh_from_db() # Ensure fresh data
            if user.is_locked_out():
                raise AuthenticationFailed("Authentication failed. Your account is locked. Please contact the CUSTOMER RELATIONSHIP CENTER on 31 31 18 18, or your branch to unlock it.")
            if not user.is_active:
                raise AuthenticationFailed("Compte inactif. Veuillez contacter votre administrateur.")
        except User.DoesNotExist:
            pass


        try:
            # Tenter l'authentification
            data = super().validate(attrs)
            
            # Succès : réinitialiser les tentatives
            user = self.user
            user.reset_failed_attempts()
            
            # Vérifier l'expiration du mdp temporaire
            if (
                user.temp_password_expires_at
                and timezone.now() > user.temp_password_expires_at
            ):
                raise AuthenticationFailed(
                    "Votre mot de passe temporaire a expiré. Veuillez en demander un nouveau."
                )
            return data
        except serializers.ValidationError as e:
            # Échec : incrémenter le compteur seulement si l'utilisateur existe
            try:
                user = User.objects.get(email=email)
                user.register_failed_attempt()
                
                # Alerte sur 3ème tentative
                if user.failed_login_attempts == 3:
                    try:
                        from .utils import send_failed_login_attempt_email
                        send_failed_login_attempt_email(user)
                    except Exception as ex:
                        print(f"Erreur envoi mail alerte: {ex}")

                remaining = max(0, 5 - user.failed_login_attempts)
                if user.is_locked_out():
                    # Alerte de verrouillage
                    try:
                        from .utils import send_account_locked_email
                        send_account_locked_email(user)
                    except Exception as ex:
                        print(f"Erreur envoi mail verrouillage: {ex}")
                    raise AuthenticationFailed("Authentication failed. Your account is locked. Please contact the CUSTOMER RELATIONSHIP CENTER on 31 31 18 18, or your branch to unlock it.")
                raise AuthenticationFailed(f"Identifiants invalides. Tentatives restantes : {remaining}/5")
            except User.DoesNotExist:
                # L'email n'existe pas, renvoyer une erreur générique sans compteur
                raise AuthenticationFailed("Identifiants invalides.")
        except Exception:
            # Cas d'erreur 401 interne de SimpleJWT
            try:
                user = User.objects.get(email=email)
                user.register_failed_attempt()
                
                # Alerte sur 3ème tentative
                if user.failed_login_attempts == 3:
                    try:
                        from .utils import send_failed_login_attempt_email
                        send_failed_login_attempt_email(user)
                    except Exception as ex:
                        print(f"Erreur envoi mail alerte: {ex}")

                remaining = max(0, 5 - user.failed_login_attempts)
                if user.is_locked_out():
                    # Alerte de verrouillage
                    try:
                        from .utils import send_account_locked_email
                        send_account_locked_email(user)
                    except Exception as ex:
                        print(f"Erreur envoi mail verrouillage: {ex}")
                    raise AuthenticationFailed("Authentication failed. Your account is locked. Please contact the CUSTOMER RELATIONSHIP CENTER on 31 31 18 18, or your branch to unlock it.")
                raise AuthenticationFailed(f"Identifiants invalides. Tentatives restantes : {remaining}/5")
            except User.DoesNotExist:
                # L'email n'existe pas, renvoyer une erreur générique sans compteur
                raise AuthenticationFailed("Identifiants invalides.")

class BankRecoTokenObtainPairView(TokenObtainPairView):
    serializer_class = BankRecoTokenSerializer
