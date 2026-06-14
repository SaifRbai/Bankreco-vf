from django.core.management.base import BaseCommand
from apps.credits.models import Sector, CreditOffer, OfferSector


SECTORS = [
    ('Agriculture', 'Secteur agricole : cultures, élevage, pêche et agro-industrie.'),
    ('Industrie manufacturière', 'Production industrielle, transformation et fabrication.'),
    ('Commerce et distribution', 'Commerce de gros, détail et distribution.'),
    ('Services aux entreprises', 'Conseil, audit, nettoyage et services B2B.'),
    ('Technologies et numérique', 'IT, logiciels, startups tech et numérique.'),
    ('BTP et immobilier', 'Bâtiment, travaux publics, promotion immobilière.'),
    ('Transport et logistique', 'Transport de marchandises, logistique et supply chain.'),
    ('Tourisme et hôtellerie', 'Hôtels, restaurants, agences de voyage.'),
    ('Santé et pharmacie', 'Cliniques, pharmacies, laboratoires médicaux.'),
    ('Énergie', 'Énergie renouvelable, pétrole, gaz et utilities.'),
]

OFFERS = [
    # ── Équipement ──────────────────────────────────────────────────────────────
    {
        'title': 'Crédit Équipement PME',
        'description': (
            'Financement d\'équipements industriels et matériels pour PME. '
            'Idéal pour moderniser votre parc machine ou renouveler votre flotte de véhicules professionnels.'
        ),
        'min_amount': 10000,
        'max_amount': 500000,
        'min_duration_months': 12,
        'max_duration_months': 84,
        'interest_rate': 8.5,
        'target_need': 'équipement',
        'min_company_age_years': 1,
        'sector_names': ['Industrie manufacturière', 'BTP et immobilier', 'Transport et logistique'],
    },
    {
        'title': 'Crédit Véhicules Utilitaires',
        'description': (
            'Financement de flottes de véhicules utilitaires légers et lourds pour professionnels. '
            'Camions, fourgonnettes, engins de chantier — remboursement adapté à votre cycle d\'activité.'
        ),
        'min_amount': 15000,
        'max_amount': 400000,
        'min_duration_months': 12,
        'max_duration_months': 60,
        'interest_rate': 8.0,
        'target_need': 'équipement',
        'min_company_age_years': 1,
        'sector_names': ['Transport et logistique', 'Commerce et distribution', 'BTP et immobilier'],
    },
    {
        'title': 'Crédit Équipement Médical',
        'description': (
            'Acquisition d\'équipements médicaux, d\'imagerie ou de laboratoire. '
            'Destiné aux cliniques, cabinets médicaux et officines pharmaceutiques souhaitant se moderniser.'
        ),
        'min_amount': 20000,
        'max_amount': 600000,
        'min_duration_months': 24,
        'max_duration_months': 84,
        'interest_rate': 7.5,
        'target_need': 'équipement',
        'min_company_age_years': 2,
        'sector_names': ['Santé et pharmacie'],
    },
    {
        'title': 'Crédit Énergie Solaire & Efficacité',
        'description': (
            'Financement de l\'installation de panneaux solaires, systèmes de stockage et équipements d\'efficacité '
            'énergétique pour réduire vos charges et valoriser votre transition écologique.'
        ),
        'min_amount': 30000,
        'max_amount': 800000,
        'min_duration_months': 36,
        'max_duration_months': 120,
        'interest_rate': 7.0,
        'target_need': 'équipement',
        'min_company_age_years': 0,
        'sector_names': ['Énergie', 'Agriculture', 'Industrie manufacturière', 'BTP et immobilier'],
    },

    # ── Trésorerie ───────────────────────────────────────────────────────────────
    {
        'title': 'Crédit Trésorerie Express',
        'description': (
            'Solution rapide pour couvrir vos besoins de trésorerie court terme. '
            'Libérez vos fonds de roulement et faites face aux aléas de votre activité sans délai.'
        ),
        'min_amount': 5000,
        'max_amount': 100000,
        'min_duration_months': 6,
        'max_duration_months': 24,
        'interest_rate': 9.5,
        'target_need': 'trésorerie',
        'min_company_age_years': 0,
        'sector_names': ['Commerce et distribution', 'Services aux entreprises', 'Technologies et numérique'],
    },
    {
        'title': 'Ligne de Trésorerie Renouvelable',
        'description': (
            'Facilité de caisse renouvelable pour piloter votre BFR au quotidien. '
            'Utilisez uniquement les montants dont vous avez besoin et remboursez à votre rythme sur 12 mois glissants.'
        ),
        'min_amount': 10000,
        'max_amount': 250000,
        'min_duration_months': 6,
        'max_duration_months': 12,
        'interest_rate': 10.0,
        'target_need': 'trésorerie',
        'min_company_age_years': 1,
        'sector_names': None,  # all sectors
    },
    {
        'title': 'Micro-Crédit Professionnel',
        'description': (
            'Solution de micro-financement destinée aux très petites entreprises et auto-entrepreneurs. '
            'Accès rapide à un capital de démarrage ou de renforcement sans garanties lourdes.'
        ),
        'min_amount': 1000,
        'max_amount': 30000,
        'min_duration_months': 6,
        'max_duration_months': 36,
        'interest_rate': 11.0,
        'target_need': 'trésorerie',
        'min_company_age_years': 0,
        'sector_names': None,  # all sectors
    },

    # ── Investissement ───────────────────────────────────────────────────────────
    {
        'title': 'Crédit Investissement Agricole',
        'description': (
            'Accompagnement des projets agricoles sur le long terme : irrigation, serres, matériel de récolte '
            'et développement de surfaces cultivées.'
        ),
        'min_amount': 20000,
        'max_amount': 300000,
        'min_duration_months': 24,
        'max_duration_months': 120,
        'interest_rate': 7.0,
        'target_need': 'investissement',
        'min_company_age_years': 0,
        'sector_names': ['Agriculture'],
    },
    {
        'title': 'Crédit Startup & Innovation',
        'description': (
            'Financement dédié aux startups et jeunes entreprises innovantes. '
            'Accès au capital pour développer votre MVP, recruter vos premiers talents et accélérer votre go-to-market.'
        ),
        'min_amount': 10000,
        'max_amount': 200000,
        'min_duration_months': 12,
        'max_duration_months': 60,
        'interest_rate': 8.5,
        'target_need': 'investissement',
        'min_company_age_years': 0,
        'sector_names': ['Technologies et numérique', 'Services aux entreprises'],
    },
    {
        'title': 'Crédit Rénovation & Modernisation Hôtelière',
        'description': (
            'Financement de la rénovation, de l\'extension ou de la modernisation d\'établissements touristiques. '
            'Hôtels, maisons d\'hôtes, restaurants gastronomiques — rehaussez votre classement et votre attractivité.'
        ),
        'min_amount': 50000,
        'max_amount': 1500000,
        'min_duration_months': 36,
        'max_duration_months': 120,
        'interest_rate': 7.5,
        'target_need': 'investissement',
        'min_company_age_years': 2,
        'sector_names': ['Tourisme et hôtellerie'],
    },
    {
        'title': 'Crédit Grands Travaux BTP',
        'description': (
            'Financement de chantiers de grande envergure : routes, ouvrages d\'art, logements collectifs. '
            'Montants importants avec franchise adaptée au cycle de facturation des marchés publics et privés.'
        ),
        'min_amount': 100000,
        'max_amount': 5000000,
        'min_duration_months': 24,
        'max_duration_months': 120,
        'interest_rate': 7.8,
        'target_need': 'investissement',
        'min_company_age_years': 3,
        'sector_names': ['BTP et immobilier'],
    },
    {
        'title': 'Crédit Logistique & Entrepôts',
        'description': (
            'Investissement dans des infrastructures logistiques : entrepôts frigorifiques, plateformes de distribution, '
            'systèmes de gestion WMS. Optimisez votre chaîne d\'approvisionnement.'
        ),
        'min_amount': 80000,
        'max_amount': 2000000,
        'min_duration_months': 36,
        'max_duration_months': 120,
        'interest_rate': 7.9,
        'target_need': 'investissement',
        'min_company_age_years': 2,
        'sector_names': ['Transport et logistique', 'Commerce et distribution'],
    },

    # ── Immobilier ───────────────────────────────────────────────────────────────
    {
        'title': 'Crédit Immobilier Professionnel',
        'description': (
            'Acquisition, construction ou rénovation de locaux professionnels. '
            'Bureaux, entrepôts, showrooms — financement adapté à tous les secteurs.'
        ),
        'min_amount': 50000,
        'max_amount': 2000000,
        'min_duration_months': 60,
        'max_duration_months': 240,
        'interest_rate': 7.5,
        'target_need': 'immobilier',
        'min_company_age_years': 2,
        'sector_names': None,  # all sectors
    },
    {
        'title': 'Crédit Promotion Immobilière',
        'description': (
            'Financement de programmes de promotion immobilière résidentielle et commerciale. '
            'Lotissements, résidences, centres commerciaux — accompagnement de A à Z jusqu\'à la livraison.'
        ),
        'min_amount': 200000,
        'max_amount': 10000000,
        'min_duration_months': 24,
        'max_duration_months': 120,
        'interest_rate': 8.2,
        'target_need': 'immobilier',
        'min_company_age_years': 3,
        'sector_names': ['BTP et immobilier'],
    },

    # ── Export ────────────────────────────────────────────────────────────────────
    {
        'title': 'Crédit Export & International',
        'description': (
            'Financement des opérations à l\'international : préfinancement export, couverture de risque change '
            'et accompagnement des marchés étrangers.'
        ),
        'min_amount': 30000,
        'max_amount': 1000000,
        'min_duration_months': 12,
        'max_duration_months': 60,
        'interest_rate': 8.0,
        'target_need': 'export',
        'min_company_age_years': 2,
        'sector_names': ['Industrie manufacturière', 'Agriculture', 'Technologies et numérique'],
    },
    {
        'title': 'Crédit Commerce International PME',
        'description': (
            'Solution dédiée aux PME souhaitant développer leurs exportations. '
            'Financement du cycle d\'exploitation lié aux commandes export, lettres de crédit et cautions douanières.'
        ),
        'min_amount': 20000,
        'max_amount': 500000,
        'min_duration_months': 6,
        'max_duration_months': 36,
        'interest_rate': 8.8,
        'target_need': 'export',
        'min_company_age_years': 1,
        'sector_names': ['Commerce et distribution', 'Industrie manufacturière', 'Agriculture'],
    },
]


class Command(BaseCommand):
    help = 'Seed credit sectors and offers (idempotent — resets all existing data).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--append',
            action='store_true',
            help='Append offers without deleting existing data.',
        )

    def handle(self, *args, **options):
        append = options.get('append', False)

        if not append:
            self.stdout.write('Deleting existing sectors and offers...')
            OfferSector.objects.all().delete()
            CreditOffer.objects.all().delete()
            Sector.objects.all().delete()

        self.stdout.write('Creating sectors...')
        sector_map = {}
        for name, description in SECTORS:
            s, _ = Sector.objects.get_or_create(name=name, defaults={'description': description})
            sector_map[name] = s
            self.stdout.write(f'  + {name}')

        self.stdout.write('Creating credit offers...')
        for offer_data in OFFERS:
            sector_names = offer_data.pop('sector_names')

            title = offer_data['title']
            if CreditOffer.objects.filter(title=title).exists():
                self.stdout.write(f'  ~ {title} (already exists, skipping)')
                offer_data['sector_names'] = sector_names  # restore for next run safety
                continue

            offer = CreditOffer.objects.create(**offer_data)

            if sector_names is None:
                targets = list(sector_map.values())
            else:
                targets = [sector_map[n] for n in sector_names if n in sector_map]

            for sector in targets:
                OfferSector.objects.get_or_create(offer=offer, sector=sector)

            sector_list = ', '.join(s.name for s in targets) if sector_names else 'tous'
            self.stdout.write(f'  + {offer.title}  [{sector_list}]')

        self.stdout.write(self.style.SUCCESS(
            f'\nDone — {Sector.objects.count()} sectors, {CreditOffer.objects.count()} offers in database.'
        ))
