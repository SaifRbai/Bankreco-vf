import os
import sys
import django
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankreco.settings.dev')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.db import transaction

from apps.accounts.models import User, Client, BankAdvisor, Administrator
from apps.products.models import BankProduct
from apps.profiles.models import FinancialProfile
from apps.recommendations.models import Recommendation, ClientSegment


DEFAULT_PASSWORD = '12341234Aa.'
ADMIN_PASSWORD = '123123'


def create_segments():
    segments = [
        ('Jeune Actif', 'Profil jeune avec objectifs d’épargne et de mobilité.'),
        ('Famille Stable', 'Profil familial orienté sécurité et projets de long terme.'),
        ('Senior Prudent', 'Profil prudent avec forte priorité sécurité et retraite.'),
        ('Investisseur Dynamique', 'Profil à forte tolérance au risque et recherche de rendement.'),
    ]
    created = []
    for label, description in segments:
        seg, _ = ClientSegment.objects.get_or_create(label=label, defaults={'description': description, 'centroid': {}})
        created.append(seg)
    return created


def create_products():
    products = [
        {'nom': 'Compte Épargne Jeune', 'type': 'epargne', 'taux_interet': 2.1, 'conditions': 'Ouverture sans frais pour moins de 30 ans.', 'cible_profil': 'Jeune actif', 'description': 'Produit d’épargne simple et accessible.'},
        {'nom': 'Livret A', 'type': 'epargne', 'taux_interet': 3.0, 'conditions': 'Disponible pour tout résident fiscal.', 'cible_profil': 'Famille stable', 'description': 'Épargne sécurisée et liquide.'},
        {'nom': 'Crédit Immobilier', 'type': 'credit', 'taux_interet': 4.5, 'conditions': 'Approuvé sur dossier et apport minimum.', 'cible_profil': 'Famille stable', 'description': 'Financement pour l’acquisition d’un logement.'},
        {'nom': 'Assurance Vie', 'type': 'assurance', 'taux_interet': 2.8, 'conditions': 'Garantie de capital avec options de placement.', 'cible_profil': 'Investisseur dynamique', 'description': 'Produit de protection et d’épargne.'},
        {'nom': 'PEA', 'type': 'investissement', 'taux_interet': 5.2, 'conditions': 'Placement à moyen terme avec fiscalité avantageuse.', 'cible_profil': 'Investisseur dynamique', 'description': 'Produit d’investissement en actions.'},
        {'nom': 'Plan Retraite', 'type': 'retraite', 'taux_interet': 3.5, 'conditions': 'Épargne retraite avec avantages fiscaux.', 'cible_profil': 'Senior prudent', 'description': 'Préparation de la retraite à long terme.'},
    ]
    created = []
    for payload in products:
        obj, _ = BankProduct.objects.get_or_create(nom=payload['nom'], defaults=payload)
        created.append(obj)
    return created


def create_advisors():
    advisors = []
    advisor_data = [
        {'email': 'sara.khaled@bhbank.com', 'username': 'sara.khaled', 'first_name': 'Sara', 'last_name': 'Khaled', 'matricule': 'ADV-001', 'branch': 'Tunis Centre'},
        {'email': 'mohamed.benali@bhbank.com', 'username': 'mohamed.benali', 'first_name': 'Mohamed', 'last_name': 'Benali', 'matricule': 'ADV-002', 'branch': 'Sousse'},
    ]
    for item in advisor_data:
        user = User.objects.create_user(
            email=item['email'],
            username=item['username'],
            password=DEFAULT_PASSWORD,
            role='advisor',
            must_change_password=False,
        )
        advisor = BankAdvisor.objects.create(user=user, matricule=item['matricule'], branch=item['branch'])
        advisors.append((user, advisor))
    return advisors


def create_admin():
    user = User.objects.create_user(
        email='bhbank02@gmail.com',
        username='bhbank02',
        password=ADMIN_PASSWORD,
        role='admin',
        is_staff=True,
        is_superuser=True,
        must_change_password=False,
    )
    Administrator.objects.get_or_create(user=user)
    return user


def create_clients(advisors, segments, products):
    client_data = [
        {'email': 'sarah.taleb@gmail.com', 'username': 'sarah.taleb', 'first_name': 'Sarah', 'last_name': 'Taleb', 'role': 'client', 'birth': date(1995, 3, 12), 'situation_familiale': 'single', 'situation_pro': 'employed', 'revenus_net': 4200, 'nb_enfants': 0, 'telephone': '21622100101', 'segment': segments[0], 'advisor_index': 0, 'company': False},
        {'email': 'amine.bensalah@gmail.com', 'username': 'amine.bensalah', 'first_name': 'Amine', 'last_name': 'Bensalah', 'role': 'client', 'birth': date(1988, 7, 22), 'situation_familiale': 'married', 'situation_pro': 'employed', 'revenus_net': 7600, 'nb_enfants': 2, 'telephone': '21622100102', 'segment': segments[1], 'advisor_index': 1, 'company': False},
        {'email': 'sofia.hamdi@gmail.com', 'username': 'sofia.hamdi', 'first_name': 'Sofia', 'last_name': 'Hamdi', 'role': 'client', 'birth': date(1992, 11, 4), 'situation_familiale': 'single', 'situation_pro': 'self_employed', 'revenus_net': 5800, 'nb_enfants': 0, 'telephone': '21622100103', 'segment': segments[0], 'advisor_index': 0, 'company': False},
        {'email': 'karim.aitali@gmail.com', 'username': 'karim.aitali', 'first_name': 'Karim', 'last_name': 'Ait Ali', 'role': 'client', 'birth': date(1985, 1, 17), 'situation_familiale': 'married', 'situation_pro': 'employed', 'revenus_net': 9800, 'nb_enfants': 3, 'telephone': '21622100104', 'segment': segments[1], 'advisor_index': 1, 'company': False},
        {'email': 'leila.benyoussef@gmail.com', 'username': 'leila.benyoussef', 'first_name': 'Leila', 'last_name': 'Benyoussef', 'role': 'client', 'birth': date(1991, 9, 8), 'situation_familiale': 'divorced', 'situation_pro': 'employed', 'revenus_net': 5100, 'nb_enfants': 1, 'telephone': '21622100105', 'segment': segments[0], 'advisor_index': 0, 'company': False},
        {'email': 'yacine.messaoudi@gmail.com', 'username': 'yacine.messaoudi', 'first_name': 'Yacine', 'last_name': 'Messaoudi', 'role': 'client', 'birth': date(1978, 5, 20), 'situation_familiale': 'married', 'situation_pro': 'retired', 'revenus_net': 6400, 'nb_enfants': 2, 'telephone': '21622100106', 'segment': segments[2], 'advisor_index': 1, 'company': False},
        {'email': 'nour.khelifi@gmail.com', 'username': 'nour.khelifi', 'first_name': 'Nour', 'last_name': 'Khelifi', 'role': 'client', 'birth': date(1997, 2, 14), 'situation_familiale': 'single', 'situation_pro': 'student', 'revenus_net': 1800, 'nb_enfants': 0, 'telephone': '21622100107', 'segment': segments[0], 'advisor_index': 0, 'company': False},
        {'email': 'hichem.saidi@gmail.com', 'username': 'hichem.saidi', 'first_name': 'Hichem', 'last_name': 'Saidi', 'role': 'client', 'birth': date(1982, 8, 30), 'situation_familiale': 'married', 'situation_pro': 'self_employed', 'revenus_net': 11200, 'nb_enfants': 2, 'telephone': '21622100108', 'segment': segments[3], 'advisor_index': 1, 'company': False},
        {'email': 'salma.djebar@gmail.com', 'username': 'salma.djebar', 'first_name': 'Salma', 'last_name': 'Djebar', 'role': 'client', 'birth': date(1994, 6, 2), 'situation_familiale': 'single', 'situation_pro': 'employed', 'revenus_net': 4700, 'nb_enfants': 0, 'telephone': '21622100109', 'segment': segments[0], 'advisor_index': 0, 'company': False},
        {'email': 'mehdi.farhat@gmail.com', 'username': 'mehdi.farhat', 'first_name': 'Mehdi', 'last_name': 'Farhat', 'role': 'client', 'birth': date(1987, 4, 25), 'situation_familiale': 'married', 'situation_pro': 'employed', 'revenus_net': 8900, 'nb_enfants': 2, 'telephone': '21622100110', 'segment': segments[1], 'advisor_index': 1, 'company': False},
        {'email': 'aya.boudiaf@gmail.com', 'username': 'aya.boudiaf', 'first_name': 'Aya', 'last_name': 'Boudiaf', 'role': 'client', 'birth': date(1990, 12, 11), 'situation_familiale': 'married', 'situation_pro': 'employed', 'revenus_net': 6200, 'nb_enfants': 1, 'telephone': '21622100111', 'segment': segments[1], 'advisor_index': 0, 'company': False},
        {'email': 'oussama.benali@gmail.com', 'username': 'oussama.benali', 'first_name': 'Oussama', 'last_name': 'Benali', 'role': 'client', 'birth': date(1983, 10, 1), 'situation_familiale': 'married', 'situation_pro': 'employed', 'revenus_net': 10300, 'nb_enfants': 3, 'telephone': '21622100112', 'segment': segments[3], 'advisor_index': 1, 'company': False},
        {'email': 'ines.rezzoug@gmail.com', 'username': 'ines.rezzoug', 'first_name': 'Ines', 'last_name': 'Rezzoug', 'role': 'client_societe', 'birth': date(1989, 1, 16), 'situation_familiale': 'married', 'situation_pro': 'self_employed', 'revenus_net': 12500, 'nb_enfants': 1, 'telephone': '21622100113', 'segment': segments[3], 'advisor_index': 0, 'company': True},
        {'email': 'rami.ziani@gmail.com', 'username': 'rami.ziani', 'first_name': 'Rami', 'last_name': 'Ziani', 'role': 'client_societe', 'birth': date(1981, 7, 6), 'situation_familiale': 'married', 'situation_pro': 'self_employed', 'revenus_net': 15000, 'nb_enfants': 2, 'telephone': '21622100114', 'segment': segments[3], 'advisor_index': 1, 'company': True},
        {'email': 'chahinez.belkacem@gmail.com', 'username': 'chahinez.belkacem', 'first_name': 'Chahinez', 'last_name': 'Belkacem', 'role': 'client', 'birth': date(1996, 5, 3), 'situation_familiale': 'single', 'situation_pro': 'employed', 'revenus_net': 5200, 'nb_enfants': 0, 'telephone': '21622100115', 'segment': segments[0], 'advisor_index': 0, 'company': False},
        {'email': 'tarek.mokrani@gmail.com', 'username': 'tarek.mokrani', 'first_name': 'Tarek', 'last_name': 'Mokrani', 'role': 'client', 'birth': date(1979, 9, 27), 'situation_familiale': 'married', 'situation_pro': 'employed', 'revenus_net': 8700, 'nb_enfants': 2, 'telephone': '21622100116', 'segment': segments[2], 'advisor_index': 1, 'company': False},
        {'email': 'hana.ferhat@gmail.com', 'username': 'hana.ferhat', 'first_name': 'Hana', 'last_name': 'Ferhat', 'role': 'client_societe', 'birth': date(1993, 3, 18), 'situation_familiale': 'single', 'situation_pro': 'employed', 'revenus_net': 9400, 'nb_enfants': 0, 'telephone': '21622100117', 'segment': segments[1], 'advisor_index': 0, 'company': True},
        {'email': 'nabil.cherif@gmail.com', 'username': 'nabil.cherif', 'first_name': 'Nabil', 'last_name': 'Cherif', 'role': 'client', 'birth': date(1986, 11, 29), 'situation_familiale': 'married', 'situation_pro': 'employed', 'revenus_net': 10100, 'nb_enfants': 1, 'telephone': '21622100118', 'segment': segments[3], 'advisor_index': 1, 'company': False},
        {'email': 'meriem.haddad@gmail.com', 'username': 'meriem.haddad', 'first_name': 'Meriem', 'last_name': 'Haddad', 'role': 'client_societe', 'birth': date(1991, 2, 21), 'situation_familiale': 'divorced', 'situation_pro': 'self_employed', 'revenus_net': 13600, 'nb_enfants': 1, 'telephone': '21622100119', 'segment': segments[1], 'advisor_index': 0, 'company': True},
        {'email': 'mona.ghorbel@gmail.com', 'username': 'mona.ghorbel', 'first_name': 'Mona', 'last_name': 'Ghorbel', 'role': 'client', 'birth': date(1998, 8, 9), 'situation_familiale': 'single', 'situation_pro': 'employed', 'revenus_net': 7100, 'nb_enfants': 0, 'telephone': '21622100120', 'segment': segments[0], 'advisor_index': 1, 'company': False},
    ]

    created_clients = []
    for item in client_data:
        user = User.objects.create_user(
            email=item['email'],
            username=item['username'],
            password=DEFAULT_PASSWORD,
            role=item['role'],
            must_change_password=False,
        )
        advisor = advisors[item['advisor_index']][1]
        client = Client.objects.create(
            user=user,
            date_naissance=item['birth'],
            situation_familiale=item['situation_familiale'],
            situation_pro=item['situation_pro'],
            revenus_net=item['revenus_net'],
            nb_enfants=item['nb_enfants'],
            telephone=item['telephone'],
            advisor=advisor,
        )
        if item['company']:
            client.company_age_years = 6
            client.annual_revenue = item['revenus_net'] * 12
            client.employee_count = 12
            client.primary_need = 'investissement'
            client.save()
        fp = FinancialProfile.objects.create(
            client=client,
            capacite_epargne=int(item['revenus_net'] * 0.25),
            charges_mensuelles=int(item['revenus_net'] * 0.45),
            tolerance_risque='medium' if item['segment'].label != 'Senior Prudent' else 'low',
            produits_detenus=['Compte Épargne Jeune'] if item['role'] == 'client' else ['PEA', 'Assurance Vie'],
            projets=['logement', 'épargne'] if item['segment'].label == 'Jeune Actif' else ['retraite', 'investissement'],
            priorites=['securite', 'rendement'],
            segment=item['segment'],
        )
        fp.save()
        for product in products[:2]:
            Recommendation.objects.create(
                client=client,
                product=product,
                score_relevance=round(0.72 + (len(created_clients) % 4) * 0.05, 4),
                justification='Produit adapté au profil du client et à ses objectifs financiers.',
                statut='accepted' if len(created_clients) % 3 != 0 else 'pending',
            )
        created_clients.append(client)
    return created_clients


with transaction.atomic():
    Recommendation.objects.all().delete()
    FinancialProfile.objects.all().delete()
    Client.objects.all().delete()
    BankAdvisor.objects.all().delete()
    Administrator.objects.all().delete()
    User.objects.all().delete()
    ClientSegment.objects.all().delete()
    BankProduct.objects.all().delete()

    segments = create_segments()
    products = create_products()
    advisors = create_advisors()
    create_admin()
    create_clients(advisors, segments, products)

    print('Base de données initialisée avec succès.')
    print(f'Admin: bhbank02@gmail.com / 123123')
    print(f'Conseillers: {len(advisors)}')
    print(f'Clients: {Client.objects.count()}')
    print(f'Recommandations: {Recommendation.objects.count()}')
