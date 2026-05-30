"""Reset known demo passwords and clear must_change_password for screenshot capture.

Run from project root:
    cd backend
    ..\venv\Scripts\activate.bat  (or whichever venv path you use)
    python ..\scripts\setup_demo_accounts.py
"""
import os
import sys
import django

# scripts/setup_demo_accounts.py -> backend/ is sibling of scripts/
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "backend"))
sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bankreco.settings.dev")
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

DEMO_PWD = "Demo@2026!"
TARGETS = [
    ("BhBank@gmail.com", "admin"),
    ("imen.benali@bhbank.tn", "advisor"),
    ("amine.khalfaoui@bhbank.tn", "client"),
]

for email, role in TARGETS:
    try:
        u = User.objects.get(email=email)
    except User.DoesNotExist:
        print(f"  - missing: {email} ({role})")
        continue
    u.set_password(DEMO_PWD)
    if hasattr(u, "must_change_password"):
        u.must_change_password = False
    u.failed_login_attempts = 0 if hasattr(u, "failed_login_attempts") else None
    u.is_active = True
    u.save()
    print(f"  - reset: {email} ({role})")

print("Demo password is:", DEMO_PWD)
