from rest_framework import serializers
from .models import User, Client, BankAdvisor, AuditLog


class ClientProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['telephone', 'date_naissance', 'situation_familiale', 'situation_pro',
                  'revenus_net', 'nb_enfants', 'advisor']


class AdvisorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankAdvisor
        fields = ['matricule', 'branch']


class UserListSerializer(serializers.ModelSerializer):
    client_profile = ClientProfileSerializer(read_only=True)
    advisor_profile = AdvisorProfileSerializer(read_only=True)
    is_locked = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'role', 'is_active', 'is_locked',
                  'created_at', 'last_login', 'client_profile', 'advisor_profile']

    def get_is_locked(self, obj):
        return obj.is_locked_out()


class CreateUserSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField(max_length=150)
    role = serializers.ChoiceField(choices=[('client', 'Client'), ('client_societe', 'Client Société'), ('advisor', 'Conseiller Bancaire'), ('admin', 'Administrateur')])
    telephone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    matricule = serializers.CharField(max_length=50, required=False, allow_blank=True)
    branch = serializers.CharField(max_length=100, required=False, allow_blank=True)

    # Individual profile fields
    date_naissance      = serializers.DateField(required=False, allow_null=True)
    situation_familiale = serializers.ChoiceField(
        choices=['single', 'married', 'divorced', 'widowed'],
        required=False, allow_blank=True,
    )
    situation_pro = serializers.ChoiceField(
        choices=['employed', 'self_employed', 'unemployed', 'retired', 'student'],
        required=False, allow_blank=True,
    )
    revenus_net = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    nb_enfants  = serializers.IntegerField(required=False, allow_null=True, min_value=0)

    # Company profile — sent only when client_type='company'
    sector_id = serializers.IntegerField(required=False, allow_null=True)
    company_age_years = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    annual_revenue = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    employee_count = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    primary_need = serializers.ChoiceField(
        choices=['investissement', 'trésorerie', 'équipement', 'immobilier', 'export'],
        required=False, allow_null=True, allow_blank=True,
    )

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
        return value

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value

    def validate(self, data):
        if data.get('role') == 'advisor':
            if not data.get('matricule'):
                raise serializers.ValidationError({"matricule": "Le matricule est obligatoire pour un conseiller."})
            if not data.get('branch'):
                raise serializers.ValidationError({"branch": "L'agence est obligatoire pour un conseiller."})
            if BankAdvisor.objects.filter(matricule=data['matricule']).exists():
                raise serializers.ValidationError({"matricule": "Ce matricule est déjà utilisé."})
        return data


class UpdateUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'is_active']

    def validate_username(self, value):
        user = self.instance
        if User.objects.filter(username=value).exclude(pk=user.pk).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value


class ChangeRoleSerializer(serializers.Serializer):
    new_role = serializers.ChoiceField(choices=User.ROLE_CHOICES)
    matricule = serializers.CharField(max_length=50, required=False, allow_blank=True)
    branch = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate(self, data):
        if data.get('new_role') == 'advisor':
            if not data.get('matricule'):
                raise serializers.ValidationError({"matricule": "Le matricule est obligatoire pour un conseiller."})
            if not data.get('branch'):
                raise serializers.ValidationError({"branch": "L'agence est obligatoire pour un conseiller."})
        return data


class PublicRegisterSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=['client', 'client_societe', 'advisor'])
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    username = serializers.CharField(max_length=150)
    telephone = serializers.CharField(max_length=20, required=False, allow_blank=True)

    # client fields
    date_naissance = serializers.DateField(required=False, allow_null=True)
    address = serializers.CharField(max_length=255, required=False, allow_blank=True)

    # client_societe extra fields
    fiscal_registration = serializers.CharField(max_length=50, required=False, allow_blank=True)
    sector_id = serializers.IntegerField(required=False, allow_null=True)
    primary_need = serializers.ChoiceField(
        choices=['investissement', 'trésorerie', 'équipement', 'immobilier', 'export'],
        required=False, allow_null=True, allow_blank=True,
    )
    company_age_years = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    annual_revenue = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    employee_count = serializers.IntegerField(required=False, allow_null=True, min_value=0)

    # advisor fields
    matricule = serializers.CharField(max_length=50, required=False, allow_blank=True)
    branch = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
        return value

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value

    def validate(self, data):
        role = data.get('role')
        if role == 'advisor':
            if not data.get('matricule'):
                raise serializers.ValidationError({"matricule": "Le matricule est obligatoire pour un conseiller."})
            if not data.get('branch'):
                raise serializers.ValidationError({"branch": "L'agence est obligatoire pour un conseiller."})
            if BankAdvisor.objects.filter(matricule=data['matricule']).exists():
                raise serializers.ValidationError({"matricule": "Ce matricule est déjà utilisé."})
        return data


class AuditLogSerializer(serializers.ModelSerializer):
    admin_username = serializers.CharField(source='admin.username', read_only=True)

    class Meta:
        model = AuditLog
        fields = ['id', 'admin_username', 'action', 'target_user', 'detail', 'timestamp']
