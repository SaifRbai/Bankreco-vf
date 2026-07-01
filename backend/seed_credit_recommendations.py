import os
import sys
import django
import random
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankreco.settings.dev')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.db import transaction
from apps.accounts.models import Client
from apps.products.models import BankProduct
from apps.credits.models import Sector, CreditOffer, CreditApplication
from apps.recommendations.models import Recommendation


SAMPLE_SECTORS = [
    {'name': 'Technologie', 'description': 'Entreprises du secteur tech.'},
    {'name': 'Commerce', 'description': 'Commerce de détail et services.'},
    {'name': 'Immobilier', 'description': 'Promoteurs et agences immobilières.'},
    {'name': 'Agriculture', 'description': 'Activités agricoles et agroalimentaires.'},
    {'name': 'Export', 'description': 'Entreprises exportatrices.'},
]

SAMPLE_OFFERS = [
    {
        'title': 'Crédit Personnel',
        'description': 'Financement à la consommation pour projets personnels.',
        'min_amount': Decimal('2000.00'),
        'max_amount': Decimal('50000.00'),
        'min_duration_months': 12,
        'max_duration_months': 72,
        'interest_rate': Decimal('7.50'),
        'target_need': 'trésorerie',
        'min_company_age_years': 0,
        'target_client_type': 'individual',
        'sectors': ['Commerce', 'Technologie'],
    },
    {
        'title': 'Crédit Immobilier',
        'description': 'Prêt immobilier pour achat ou construction de logement.',
        'min_amount': Decimal('20000.00'),
        'max_amount': Decimal('500000.00'),
        'min_duration_months': 120,
        'max_duration_months': 300,
        'interest_rate': Decimal('5.25'),
        'target_need': 'immobilier',
        'min_company_age_years': 0,
        'target_client_type': 'individual',
        'sectors': ['Immobilier'],
    },
    {
        'title': 'Crédit Auto',
        'description': 'Financement pour l’achat d’un véhicule personnel.',
        'min_amount': Decimal('5000.00'),
        'max_amount': Decimal('100000.00'),
        'min_duration_months': 12,
        'max_duration_months': 84,
        'interest_rate': Decimal('6.20'),
        'target_need': 'trésorerie',
        'min_company_age_years': 0,
        'target_client_type': 'individual',
        'sectors': ['Commerce'],
    },
    {
        'title': 'Crédit PME',
        'description': 'Financement pour les petites et moyennes entreprises.',
        'min_amount': Decimal('20000.00'),
        'max_amount': Decimal('300000.00'),
        'min_duration_months': 24,
        'max_duration_months': 120,
        'interest_rate': Decimal('8.10'),
        'target_need': 'investissement',
        'min_company_age_years': 2,
        'target_client_type': 'corporate',
        'sectors': ['Technologie', 'Commerce', 'Export'],
    },
    {
        'title': 'Crédit Trésorerie',
        'description': 'Crédit court terme pour gérer la trésorerie de l’entreprise.',
        'min_amount': Decimal('10000.00'),
        'max_amount': Decimal('150000.00'),
        'min_duration_months': 6,
        'max_duration_months': 36,
        'interest_rate': Decimal('9.20'),
        'target_need': 'trésorerie',
        'min_company_age_years': 1,
        'target_client_type': 'corporate',
        'sectors': ['Agriculture', 'Export', 'Commerce'],
    },
]

JUSTIFICATIONS = {
    'accepted': [
        'Cette recommandation correspond bien au profil du client.',
        'Produit recommandé après analyse du conseiller.',
        'Bonne adéquation entre le besoin et le produit.',
    ],
    'pending': [
        'En attente de confirmation du client.',
        'Le conseiller propose ce produit pour validation.',
        'Nécessite un complément d’information du client.',
    ],
    'rejected': [
        'Produit jugé trop risqué pour le profil actuel.',
        'Le client a refusé après discussion avec son conseiller.',
        'Le client préfère une autre solution financière.',
    ],
}

STATUS_SEQUENCE = ['accepted', 'pending', 'rejected']


def ensure_offers():
    sectors = {}
    for sector_data in SAMPLE_SECTORS:
        sector, _ = Sector.objects.get_or_create(name=sector_data['name'], defaults={'description': sector_data['description']})
        sectors[sector.name] = sector

    offers = []
    for offer_data in SAMPLE_OFFERS:
        offer, created = CreditOffer.objects.get_or_create(
            title=offer_data['title'],
            defaults={
                'description': offer_data['description'],
                'min_amount': offer_data['min_amount'],
                'max_amount': offer_data['max_amount'],
                'min_duration_months': offer_data['min_duration_months'],
                'max_duration_months': offer_data['max_duration_months'],
                'interest_rate': offer_data['interest_rate'],
                'target_need': offer_data['target_need'],
                'min_company_age_years': offer_data['min_company_age_years'],
                'target_client_type': offer_data['target_client_type'],
            }
        )
        for name in offer_data['sectors']:
            if name in sectors:
                offer.sectors.add(sectors[name])
        offers.append(offer)
    return offers


def make_recommendations(clients, products):
    created = 0
    for client in clients:
        existing = client.recommendations.count()
        if existing > 0:
            continue
        candidate_products = [p for p in products if p.is_active]
        if not candidate_products:
            break
        random.shuffle(candidate_products)
        count = min(3, len(candidate_products))
        for idx in range(count):
            product = candidate_products[idx]
            status = STATUS_SEQUENCE[idx % len(STATUS_SEQUENCE)]
            Recommendation.objects.create(
                client=client,
                product=product,
                score_relevance=round(random.uniform(0.55, 0.95), 4),
                justification=random.choice(JUSTIFICATIONS[status]),
                statut=status,
            )
            created += 1
    return created


def make_credit_applications(clients, offers):
    created = 0
    for client in clients:
        if client.credit_applications.exists():
            continue
        target_type = 'corporate' if client.user.role == 'client_societe' else 'individual'
        eligible = [o for o in offers if o.target_client_type == target_type]
        if not eligible:
            continue
        chosen = random.choice(eligible)
        amount = random.choice([chosen.min_amount, (chosen.min_amount + chosen.max_amount) / 2, chosen.max_amount])
        duration = random.choice([chosen.min_duration_months, (chosen.min_duration_months + chosen.max_duration_months) // 2, chosen.max_duration_months])
        status = random.choice(['pending', 'approved', 'rejected'])
        CreditApplication.objects.create(
            company=client,
            offer=chosen,
            requested_amount=amount,
            requested_duration_months=duration,
            message=f"Demande de financement pour {chosen.title.lower()}.",
            status=status,
        )
        created += 1
    return created


with transaction.atomic():
    clients = list(Client.objects.select_related('user').all())
    if not clients:
        print('Aucun client trouvé.')
        sys.exit(0)

    offers = ensure_offers()
    products = list(BankProduct.objects.filter(is_active=True))

    created_recos = make_recommendations(clients, products)
    created_apps = make_credit_applications(clients, offers)

    print(f'Clients totaux: {len(clients)}')
    print(f'Recommandations créées: {created_recos}')
    print(f'Demandes de crédit créées: {created_apps}')
