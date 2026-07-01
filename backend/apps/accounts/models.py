from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire")
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('role', 'admin')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('client', 'Client'),
        ('client_societe', 'Client Société'),
        ('advisor', 'Conseiller Bancaire'),
        ('admin', 'Administrateur'),
    ]

    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    must_change_password = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    failed_login_attempts = models.IntegerField(default=0)
    lockout_until = models.DateTimeField(null=True, blank=True)
    temp_password_expires_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    objects = UserManager()

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_client(self):
        return self.role in ('client', 'client_societe')

    @property
    def is_company(self):
        return self.role == 'client_societe'

    @property
    def is_advisor(self):
        return self.role == 'advisor'

    @property
    def is_admin(self):
        return self.role == 'admin'

    def is_locked_out(self):
        # Le verrouillage est permanent tant que lockout_until n'est pas None
        return self.lockout_until is not None

    def register_failed_attempt(self):
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            # Blocage permanent et désactivation du compte
            self.lockout_until = timezone.now() + timezone.timedelta(days=365*10)
            self.is_active = False
        self.save(update_fields=['failed_login_attempts', 'lockout_until', 'is_active'])

    def unlock(self):
        self.failed_login_attempts = 0
        self.lockout_until = None
        self.is_active = True
        self.save(update_fields=['failed_login_attempts', 'lockout_until', 'is_active'])

    def reset_failed_attempts(self):
        if self.failed_login_attempts > 0 or self.lockout_until:
            self.failed_login_attempts = 0
            self.lockout_until = None
            self.save(update_fields=['failed_login_attempts', 'lockout_until'])


COMPANY_NEED_CHOICES = [
    ('investissement', 'Investissement'),
    ('trésorerie', 'Trésorerie'),
    ('équipement', 'Équipement'),
    ('immobilier', 'Immobilier'),
    ('export', 'Export'),
]


class Client(models.Model):
    SITUATION_FAMILIALE = [
        ('single', 'Célibataire'),
        ('married', 'Marié(e)'),
        ('divorced', 'Divorcé(e)'),
        ('widowed', 'Veuf/Veuve'),
    ]
    SITUATION_PRO = [
        ('employed', 'Salarié'),
        ('self_employed', 'Indépendant'),
        ('unemployed', 'Sans emploi'),
        ('retired', 'Retraité'),
        ('student', 'Étudiant'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    date_naissance = models.DateField(null=True, blank=True)
    situation_familiale = models.CharField(max_length=20, choices=SITUATION_FAMILIALE, default='single')
    situation_pro = models.CharField(max_length=20, choices=SITUATION_PRO, default='employed')
    revenus_net = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    nb_enfants = models.IntegerField(default=0)
    telephone = models.CharField(max_length=20, blank=True)
    advisor = models.ForeignKey('BankAdvisor', null=True, blank=True, on_delete=models.SET_NULL, related_name='clients')

    address = models.CharField(max_length=255, blank=True, default='')
    fiscal_registration = models.CharField(max_length=50, blank=True, default='')

    # Business / company profile fields (nullable — existing clients unaffected)
    sector = models.ForeignKey(
        'credits.Sector', null=True, blank=True, on_delete=models.SET_NULL, related_name='clients'
    )
    company_age_years = models.IntegerField(null=True, blank=True)
    annual_revenue = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    employee_count = models.IntegerField(null=True, blank=True)
    primary_need = models.CharField(max_length=20, choices=COMPANY_NEED_CHOICES, null=True, blank=True)

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['id']

    def __str__(self):
        return f"Client — {self.user.username}"


class BankAdvisor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='advisor_profile')
    matricule = models.CharField(max_length=50, unique=True)
    branch = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Conseiller Bancaire"
        verbose_name_plural = "Conseillers Bancaires"

    def __str__(self):
        return f"Conseiller {self.matricule} — {self.branch}"


class Administrator(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')

    class Meta:
        verbose_name = "Administrateur"
        verbose_name_plural = "Administrateurs"

    def __str__(self):
        return f"Admin — {self.user.username}"


class PasswordResetToken(models.Model):
    """Token de réinitialisation de mot de passe par email (expiry 1h)."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_tokens')
    token = models.CharField(max_length=64, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Token de réinitialisation"
        verbose_name_plural = "Tokens de réinitialisation"
        ordering = ['-created_at']

    def __str__(self):
        return f"Reset {self.user.email} ({'utilisé' if self.used_at else 'actif'})"

    def is_valid(self):
        return self.used_at is None and timezone.now() < self.expires_at

    def mark_used(self):
        self.used_at = timezone.now()
        self.save(update_fields=['used_at'])


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('create_user',   'Création d\'utilisateur'),
        ('delete_user',   'Suppression d\'utilisateur'),
        ('toggle_active', 'Activation / Désactivation'),
        ('change_role',   'Changement de rôle'),
        ('create_product', 'Création de produit'),
        ('update_product', 'Mise à jour de produit'),
        ('delete_product', 'Suppression de produit'),
    ]

    admin = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='audit_actions'
    )
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    target_user = models.CharField(max_length=150)
    detail = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Journal d'audit"
        verbose_name_plural = "Journal d'audit"
        ordering = ['-timestamp']

    def __str__(self):
        admin_name = str(self.admin) if self.admin else "Système"
        return f"[{self.timestamp:%d/%m/%Y %H:%M}] {admin_name} → {self.get_action_display()} sur {self.target_user}"


class LoginHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Historique de connexion"
        verbose_name_plural = "Historique de connexions"

    def __str__(self):
        status = 'OK' if self.success else 'Échec'
        return f"[{self.timestamp:%d/%m/%Y %H:%M}] {self.user.username} — {status} — {self.ip_address}"


class ClientNote(models.Model):
    advisor = models.ForeignKey('BankAdvisor', on_delete=models.CASCADE, related_name='client_notes')
    client = models.ForeignKey('Client', on_delete=models.CASCADE, related_name='advisor_notes')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Note CRM"
        verbose_name_plural = "Notes CRM"

    def __str__(self):
        return f"Note [{self.advisor}] → {self.client} — {self.created_at:%d/%m/%Y}"
