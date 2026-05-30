from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.accounts.models import Administrator

User = get_user_model()


class Command(BaseCommand):
    help = "Crée le compte administrateur initial de BankReco"

    def add_arguments(self, parser):
        parser.add_argument('--email', default='admin@bankreco.dz')
        parser.add_argument('--username', default='admin')
        parser.add_argument('--password', default='Admin@2026!')

    def handle(self, *args, **options):
        email = options['email']
        username = options['username']
        password = options['password']

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f"Un admin existe déjà avec l'email {email}."))
            return

        user = User.objects.create_superuser(
            email=email,
            username=username,
            password=password,
            role='admin',
        )
        Administrator.objects.get_or_create(user=user)

        self.stdout.write(self.style.SUCCESS(
            f"\n Admin créé avec succès !\n"
            f"  Email    : {email}\n"
            f"  Username : {username}\n"
            f"  Password : {password}\n"
            f"\n Connectez-vous sur http://127.0.0.1:8000/auth/login/"
        ))
