from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView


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
        data = super().validate(attrs)
        user = self.user
        if (
            user.temp_password_expires_at
            and timezone.now() > user.temp_password_expires_at
        ):
            raise serializers.ValidationError(
                "Votre mot de passe temporaire a expiré. Veuillez en demander un nouveau."
            )
        return data


class BankRecoTokenObtainPairView(TokenObtainPairView):
    serializer_class = BankRecoTokenSerializer

    def post(self, request, *args, **kwargs):
        from apps.accounts.models import LoginHistory, User
        ip = (
            request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip()
            or request.META.get('REMOTE_ADDR', '')
        ) or None
        user_agent = request.META.get('HTTP_USER_AGENT', '')[:512]
        email = request.data.get('email', '')

        try:
            response = super().post(request, *args, **kwargs)
            try:
                user = User.objects.filter(email=email).first()
                if user:
                    LoginHistory.objects.create(user=user, ip_address=ip, user_agent=user_agent, success=True)
            except Exception:
                pass
            return response
        except Exception:
            try:
                user = User.objects.filter(email=email).first()
                if user:
                    LoginHistory.objects.create(user=user, ip_address=ip, user_agent=user_agent, success=False)
            except Exception:
                pass
            raise
