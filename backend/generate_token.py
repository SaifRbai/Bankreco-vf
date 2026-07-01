import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankreco.settings.dev')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.accounts.models import User
from rest_framework_simplejwt.tokens import RefreshToken

# Get admin user
user = User.objects.get(username='adminbh')

# Create tokens
refresh = RefreshToken.for_user(user)
access = str(refresh.access_token)

print(f"ACCESS_TOKEN={access}")
