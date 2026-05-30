"""Génère 10 comptes de démonstration prêts à utiliser pour la soutenance PFE.

Composition :
  - 1 admin (admin@bankreco.dz / Admin@2026!) — créé seulement si absent
  - 2 conseillers (Imen, Karim) — agences Tunis-Centre et Sfax
  - 7 clients aux profils variés (étudiant, jeune actif, famille, senior...)

Tous les comptes démo ont le même mot de passe : Demo@2026!
Les clients sont assignés au conseiller "Imen" par défaut.
"""
from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

from apps.accounts.models import Client, BankAdvisor, Administrator
from apps.profiles.models import FinancialProfile
from apps.recommendations.services import RecommendationService

User = get_user_model()

DEMO_PASSWORD = "Demo@2026!"

ADVISORS = [
    {
        "username": "imen.conseillere",
        "email": "imen@bankreco.dz",
        "matricule": "ADV-001",
        "branch": "Tunis-Centre",
    },
    {
        "username": "karim.conseiller",
        "email": "karim@bankreco.dz",
        "matricule": "ADV-002",
        "branch": "Sfax",
    },
]

CLIENTS = [
    {
        "username": "amine.etudiant",
        "email": "amine@demo.bankreco.dz",
        "date_naissance": date(2003, 5, 14),
        "situation_familiale": "single",
        "situation_pro": "student",
        "revenus_net": Decimal("12000"),
        "nb_enfants": 0,
        "telephone": "+216 22 111 111",
        "profile": {
            "capacite_epargne": Decimal("500"),
            "charges_mensuelles": Decimal("4000"),
            "tolerance_risque": "low",
            "produits_detenus": [],
            "projets": ["epargne_etudes"],
            "priorites": ["liquidite", "securite"],
        },
    },
    {
        "username": "sarra.jeune",
        "email": "sarra@demo.bankreco.dz",
        "date_naissance": date(1997, 9, 3),
        "situation_familiale": "single",
        "situation_pro": "employed",
        "revenus_net": Decimal("65000"),
        "nb_enfants": 0,
        "telephone": "+216 22 222 222",
        "profile": {
            "capacite_epargne": Decimal("12000"),
            "charges_mensuelles": Decimal("18000"),
            "tolerance_risque": "high",
            "produits_detenus": ["livret_a"],
            "projets": ["achat_immobilier", "investissement"],
            "priorites": ["rendement"],
        },
    },
    {
        "username": "mehdi.famille",
        "email": "mehdi@demo.bankreco.dz",
        "date_naissance": date(1985, 2, 21),
        "situation_familiale": "married",
        "situation_pro": "employed",
        "revenus_net": Decimal("95000"),
        "nb_enfants": 2,
        "telephone": "+216 22 333 333",
        "profile": {
            "capacite_epargne": Decimal("15000"),
            "charges_mensuelles": Decimal("45000"),
            "tolerance_risque": "medium",
            "produits_detenus": ["livret_a", "assurance_vie"],
            "projets": ["achat_immobilier", "education_enfants"],
            "priorites": ["securite", "fiscalite"],
        },
    },
    {
        "username": "nadia.cadre",
        "email": "nadia@demo.bankreco.dz",
        "date_naissance": date(1980, 11, 8),
        "situation_familiale": "married",
        "situation_pro": "employed",
        "revenus_net": Decimal("150000"),
        "nb_enfants": 1,
        "telephone": "+216 22 444 444",
        "profile": {
            "capacite_epargne": Decimal("40000"),
            "charges_mensuelles": Decimal("55000"),
            "tolerance_risque": "high",
            "produits_detenus": ["livret_a", "pea", "assurance_vie"],
            "projets": ["investissement", "epargne_retraite"],
            "priorites": ["rendement", "fiscalite"],
        },
    },
    {
        "username": "youssef.indep",
        "email": "youssef@demo.bankreco.dz",
        "date_naissance": date(1990, 6, 12),
        "situation_familiale": "single",
        "situation_pro": "self_employed",
        "revenus_net": Decimal("78000"),
        "nb_enfants": 0,
        "telephone": "+216 22 555 555",
        "profile": {
            "capacite_epargne": Decimal("10000"),
            "charges_mensuelles": Decimal("30000"),
            "tolerance_risque": "medium",
            "produits_detenus": ["livret_a"],
            "projets": ["creation_entreprise"],
            "priorites": ["rendement", "liquidite"],
        },
    },
    {
        "username": "hela.divorcee",
        "email": "hela@demo.bankreco.dz",
        "date_naissance": date(1978, 3, 25),
        "situation_familiale": "divorced",
        "situation_pro": "employed",
        "revenus_net": Decimal("70000"),
        "nb_enfants": 2,
        "telephone": "+216 22 666 666",
        "profile": {
            "capacite_epargne": Decimal("8000"),
            "charges_mensuelles": Decimal("35000"),
            "tolerance_risque": "low",
            "produits_detenus": ["livret_a"],
            "projets": ["education_enfants", "epargne_securite"],
            "priorites": ["securite"],
        },
    },
    {
        "username": "rachid.senior",
        "email": "rachid@demo.bankreco.dz",
        "date_naissance": date(1962, 7, 17),
        "situation_familiale": "married",
        "situation_pro": "retired",
        "revenus_net": Decimal("55000"),
        "nb_enfants": 3,
        "telephone": "+216 22 777 777",
        "profile": {
            "capacite_epargne": Decimal("18000"),
            "charges_mensuelles": Decimal("25000"),
            "tolerance_risque": "low",
            "produits_detenus": ["livret_a", "assurance_vie", "pea"],
            "projets": ["epargne_retraite", "transmission"],
            "priorites": ["securite", "fiscalite"],
        },
    },
]


class Command(BaseCommand):
    help = "Génère 10 comptes de démo (1 admin + 2 conseillers + 7 clients) + recommandations ML."

    def add_arguments(self, parser):
        parser.add_argument(
            '--skip-ml', action='store_true',
            help="Ne pas lancer le moteur ML (création seule des comptes/profils)",
        )
        parser.add_argument(
            '--reset', action='store_true',
            help="Supprime les comptes démo existants avant de recréer",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            self._reset()

        self._ensure_admin()
        advisors = self._create_advisors()
        primary_advisor = advisors[0]  # Imen
        clients_created = self._create_clients(primary_advisor)

        if not options['skip_ml']:
            self._generate_recommendations(clients_created)
        else:
            self.stdout.write(self.style.WARNING("ML skippé (--skip-ml)"))

        self._print_summary()

    def _reset(self):
        emails = [c['email'] for c in CLIENTS] + [a['email'] for a in ADVISORS]
        deleted, _ = User.objects.filter(email__in=emails).delete()
        self.stdout.write(self.style.WARNING(f"Reset : {deleted} comptes démo supprimés"))

    def _ensure_admin(self):
        if not User.objects.filter(email='admin@bankreco.dz').exists():
            user = User.objects.create_superuser(
                email='admin@bankreco.dz', username='admin',
                password='Admin@2026!', role='admin',
            )
            Administrator.objects.get_or_create(user=user)
            self.stdout.write(self.style.SUCCESS("Admin créé"))
        else:
            self.stdout.write("Admin déjà présent — skip")

    def _create_advisors(self):
        created = []
        for data in ADVISORS:
            user, was_created = User.objects.get_or_create(
                email=data['email'],
                defaults={'username': data['username'], 'role': 'advisor'},
            )
            if was_created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            advisor, _ = BankAdvisor.objects.get_or_create(
                user=user,
                defaults={'matricule': data['matricule'], 'branch': data['branch']},
            )
            created.append(advisor)
            self.stdout.write(f"Conseiller : {data['username']} ({data['branch']})")
        return created

    def _create_clients(self, advisor):
        created = []
        for data in CLIENTS:
            user, was_created = User.objects.get_or_create(
                email=data['email'],
                defaults={'username': data['username'], 'role': 'client'},
            )
            if was_created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            client, _ = Client.objects.update_or_create(
                user=user,
                defaults={
                    'date_naissance': data['date_naissance'],
                    'situation_familiale': data['situation_familiale'],
                    'situation_pro': data['situation_pro'],
                    'revenus_net': data['revenus_net'],
                    'nb_enfants': data['nb_enfants'],
                    'telephone': data['telephone'],
                    'advisor': advisor,
                },
            )
            FinancialProfile.objects.update_or_create(
                client=client,
                defaults=data['profile'],
            )
            created.append(client)
            self.stdout.write(f"Client     : {data['username']} ({data['situation_pro']})")
        return created

    def _generate_recommendations(self, clients):
        service = RecommendationService()
        self.stdout.write("Génération des recommandations ML...")
        for client in clients:
            try:
                top = service.generate_for_client(client)
                self.stdout.write(
                    f"  - {client.user.username} -> {len(top)} recos generees"
                )
            except Exception as e:
                self.stdout.write(self.style.WARNING(
                    f"  - {client.user.username} : ML échoué ({e})"
                ))

    def _print_summary(self):
        self.stdout.write(self.style.SUCCESS("\n" + "=" * 60))
        self.stdout.write(self.style.SUCCESS("COMPTES DÉMO CRÉÉS"))
        self.stdout.write(self.style.SUCCESS("=" * 60))
        self.stdout.write(f"\nAdmin     : admin@bankreco.dz / Admin@2026!")
        self.stdout.write(f"\nConseillers (mot de passe : {DEMO_PASSWORD}) :")
        for a in ADVISORS:
            self.stdout.write(f"  - {a['email']}  ({a['branch']})")
        self.stdout.write(f"\nClients (mot de passe : {DEMO_PASSWORD}) :")
        for c in CLIENTS:
            self.stdout.write(f"  - {c['email']}  ({c['situation_pro']}, {c['situation_familiale']})")
        self.stdout.write("\nLancez : python manage.py runserver")
        self.stdout.write("URL    : http://127.0.0.1:8000/")
