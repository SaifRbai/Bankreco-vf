import secrets
import string
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings


def generate_temp_password(length=12):
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    # Garantir au moins une majuscule, un chiffre, un caractère spécial
    password = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
        secrets.choice("!@#$%"),
    ]
    password += [secrets.choice(alphabet) for _ in range(length - 3)]
    secrets.SystemRandom().shuffle(password)
    return ''.join(password)


def send_account_creation_email(user, temp_password):
    subject = "Votre compte BankReco a été créé"
    context = {
        'username': user.username,
        'email': user.email,
        'temp_password': temp_password,
        'role': user.get_role_display(),
        'login_url': 'http://127.0.0.1:8000/auth/invite/',
    }
    html_message = render_to_string('email/account_created.html', context)
    plain_message = render_to_string('email/account_created.txt', context)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )
