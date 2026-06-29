"""Génère 5 comptes client société (client_societe) pour la démo PFE.

Mot de passe commun : client123
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

from apps.accounts.models import Client, BankAdvisor

User = get_user_model()

PASSWORD = "client123"

SOCIETES = [
    {
        "username": "sarl.techpro",
        "email": "techpro@bankreco.com",
        "telephone": "+213 21 11 22 33",
        "address": "Zone industrielle Rouiba, Alger",
        "fiscal_registration": "RC-16-B-0012345",
        "sector_name": "Technologies et numérique",
        "company_age_years": 5,
        "annual_revenue": Decimal("12000000"),
        "employee_count": 28,
        "primary_need": "équipement",
    },
    {
        "username": "eurl.agrobio",
        "email": "agrobio@bankreco.com",
        "telephone": "+213 36 55 66 77",
        "address": "Route nationale 5, Sétif",
        "fiscal_registration": "RC-19-B-0078901",
        "sector_name": "Agriculture",
        "company_age_years": 3,
        "annual_revenue": Decimal("5500000"),
        "employee_count": 12,
        "primary_need": "trésorerie",
    },
    {
        "username": "spa.construbat",
        "email": "construbat@bankreco.com",
        "telephone": "+213 41 88 99 00",
        "address": "Cité des affaires, Oran",
        "fiscal_registration": "RC-31-B-0034567",
        "sector_name": "BTP et immobilier",
        "company_age_years": 10,
        "annual_revenue": Decimal("45000000"),
        "employee_count": 85,
        "primary_need": "investissement",
    },
    {
        "username": "sarl.translog",
        "email": "translog@bankreco.com",
        "telephone": "+213 25 33 44 55",
        "address": "Port de Béjaïa, Béjaïa",
        "fiscal_registration": "RC-06-B-0056789",
        "sector_name": "Transport et logistique",
        "company_age_years": 7,
        "annual_revenue": Decimal("22000000"),
        "employee_count": 40,
        "primary_need": "équipement",
    },
    {
        "username": "eurl.medipharm",
        "email": "medipharm@bankreco.com",
        "telephone": "+213 31 77 88 99",
        "address": "Parc technologique, Constantine",
        "fiscal_registration": "RC-25-B-0090123",
        "sector_name": "Santé et pharmacie",
        "company_age_years": 6,
        "annual_revenue": Decimal("18000000"),
        "employee_count": 35,
        "primary_need": "immobilier",
    },
]


class Command(BaseCommand):
    help = "Génère 5 comptes client société pour la démo."

    @transaction.atomic
    def handle(self, *args, **options):
        from apps.credits.models import Sector

        advisor = BankAdvisor.objects.first()
        if not advisor:
            self.stdout.write(self.style.ERROR(
                "Aucun conseiller trouvé. Lancez d'abord : python manage.py seed_demo"
            ))
            return

        created_count = 0
        for data in SOCIETES:
            sector = Sector.objects.filter(name=data["sector_name"]).first()
            if not sector:
                self.stdout.write(self.style.WARNING(
                    f"Secteur '{data['sector_name']}' introuvable — lancez seed_credits d'abord."
                ))

            user, was_created = User.objects.get_or_create(
                email=data["email"],
                defaults={"username": data["username"], "role": "client_societe"},
            )
            if was_created:
                user.set_password(PASSWORD)
                user.save()
                created_count += 1

            Client.objects.update_or_create(
                user=user,
                defaults={
                    "telephone": data["telephone"],
                    "address": data["address"],
                    "fiscal_registration": data["fiscal_registration"],
                    "sector": sector,
                    "company_age_years": data["company_age_years"],
                    "annual_revenue": data["annual_revenue"],
                    "employee_count": data["employee_count"],
                    "primary_need": data["primary_need"],
                    "advisor": advisor,
                },
            )
            status = "créé" if was_created else "mis à jour"
            self.stdout.write(f"  Société [{status}] : {data['username']} — {data['sector_name']}")

        self.stdout.write(self.style.SUCCESS(f"\n{created_count} nouveau(x) compte(s) société créé(s)."))
        self.stdout.write("\nComptes société (mot de passe : client123) :")
        for s in SOCIETES:
            self.stdout.write(f"  - {s['email']}  ({s['sector_name']})")
