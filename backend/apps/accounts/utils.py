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
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:5173')
    context = {
        'username': user.username,
        'email': user.email,
        'temp_password': temp_password,
        'role': user.get_role_display(),
        'login_url': f'{frontend_url}/login',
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


def send_account_activated_email(user):
    subject = "Votre compte BankReco est activé"
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:5173')
    context = {
        'username': user.username,
        'login_url': f'{frontend_url}/login',
    }
    html_message = render_to_string('email/account_activated.html', context)
    plain_message = render_to_string('email/account_activated.txt', context)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_account_opening_request_email(user):
    subject = "Nouvelle demande d'ouverture de compte BankReco"
    admin_email = settings.DEFAULT_FROM_EMAIL # Or a specific admin email
    context = {
        'username': user.username,
        'email': user.email,
        'role': user.get_role_display(),
    }
    html_message = render_to_string('email/account_opening_request.html', context)
    plain_message = render_to_string('email/account_opening_request.txt', context)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[admin_email],
        html_message=html_message,
        fail_silently=True,
    )

def send_account_opening_client_alert_email(user):
    subject = "Information importante concernant votre compte BankReco"
    context = {
        'username': user.username,
    }
    html_message = render_to_string('email/account_opening_client_alert.html', context)
    plain_message = render_to_string('email/account_opening_client_alert.txt', context)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=True,
    )

def send_failed_login_attempt_email(user):
    subject = "Alerte : Tentative de connexion suspecte"
    context = {
        'username': user.username,
    }
    # Assumant que vous allez créer ces fichiers template
    html_message = render_to_string('email/failed_login_attempt.html', context)
    plain_message = render_to_string('email/failed_login_attempt.txt', context)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )

def send_account_locked_email(user):
    subject = "Alerte : Votre compte a été verrouillé"
    context = {
        'username': user.username,
    }
    html_message = render_to_string('email/account_locked.html', context)
    plain_message = render_to_string('email/account_locked.txt', context)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )

def send_recommendation_feedback_email(recommendation):
    try:
        advisor = getattr(recommendation.client, 'advisor', None)
        if not advisor:
            return
        advisor_email = advisor.user.email
        action = recommendation.statut  # 'accepted' or 'rejected'

        # Safely extract the French product name from the multilingual dict
        nom = recommendation.product.nom
        if isinstance(nom, dict):
            product_name = nom.get('fr') or nom.get('en') or next(iter(nom.values()), '') or str(nom)
        else:
            product_name = str(nom) if nom else ''

        context = {
            'client_name': recommendation.client.user.get_full_name() or recommendation.client.user.username,
            'product_name': product_name,
            'action': action,
            'comment': recommendation.feedback_comment,
            'date': recommendation.date_feedback.strftime('%d/%m/%Y %H:%M') if recommendation.date_feedback else '',
        }
        html_message = render_to_string('email/recommendation_feedback.html', context)
        plain_message = render_to_string('email/recommendation_feedback.txt', context)
        send_mail(
            subject=f"BankReco — {context['client_name']} a {'accepté' if action == 'accepted' else 'refusé'} une recommandation",
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[advisor_email],
            html_message=html_message,
            fail_silently=True,
        )
    except Exception:
        # Never let email errors bubble up as a 500
        pass
