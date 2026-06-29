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


def send_account_unlocked_email(user):
    subject = "Votre compte BankReco a été débloqué"
    context = {
        'username': user.username,
        'login_url': 'http://localhost:5173/login',
    }
    # Utilisation de templates simples ou texte brut pour éviter les erreurs de chemin
    plain_message = (
        f"Bonjour {user.username},\n\n"
        f"Votre compte BankReco a été débloqué par un administrateur.\n"
        f"Vous pouvez maintenant vous connecter à votre espace : {context['login_url']}\n\n"
        f"BankReco"
    )

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def send_recommendation_feedback_email(recommendation):
    advisor = getattr(recommendation.client, 'advisor', None)
    if not advisor:
        return
    advisor_email = advisor.user.email
    action = recommendation.statut  # 'accepted' or 'rejected'
    context = {
        'client_name': recommendation.client.user.get_full_name() or recommendation.client.user.username,
        'product_name': recommendation.product.nom,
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

