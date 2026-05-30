import os, sys, django, datetime, random
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankreco.settings.dev')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.db import transaction
from django.utils import timezone
from apps.accounts.models import User, Client, BankAdvisor, Administrator
from apps.products.models import BankProduct
from apps.profiles.models import FinancialProfile
from apps.recommendations.models import Recommendation, ClientSegment

with transaction.atomic():
    # ── 1. Emails .dz → .com ──
    mapping = {
        'admin@bankreco.dz':        'admin@bankreco.com',
        'imen@bankreco.dz':         'imen@bankreco.com',
        'karim@bankreco.dz':        'karim@bankreco.com',
        'amine@demo.bankreco.dz':   'amine@bankreco.com',
        'sarra@demo.bankreco.dz':   'sarra@bankreco.com',
        'mehdi@demo.bankreco.dz':   'mehdi@bankreco.com',
        'nadia@demo.bankreco.dz':   'nadia@bankreco.com',
        'youssef@demo.bankreco.dz': 'youssef@bankreco.com',
        'hela@demo.bankreco.dz':    'hela@bankreco.com',
        'rachid@demo.bankreco.dz':  'rachid@bankreco.com',
    }
    for old, new in mapping.items():
        n = User.objects.filter(email=old).update(email=new)
        if n:
            print(f'Updated: {old} -> {new}')

    # ── 2. Segments ──
    segs_data = [
        ('Jeune Actif',            'Moins de 30 ans, revenus modestes, horizon long'),
        ('Famille Stable',         '30-50 ans, revenus moyens/eleves, enfants'),
        ('Senior Prudent',         'Plus de 50 ans, tolerance faible, epargne retraite'),
        ('Investisseur Dynamique', 'Tout age, tolerance elevee, patrimoine important'),
    ]
    segments = []
    for label, desc in segs_data:
        s, _ = ClientSegment.objects.get_or_create(label=label, defaults={'description': desc, 'centroid': {}})
        segments.append(s)
    print('Segments OK:', [s.label for s in segments])

    # ── 3. Advisors ──
    imen  = User.objects.get(email='imen@bankreco.com')
    karim = User.objects.get(email='karim@bankreco.com')
    adv_imen  = BankAdvisor.objects.get(user=imen)
    adv_karim = BankAdvisor.objects.get(user=karim)

    # ── 4. Mise a jour clients existants ──
    existing = [
        dict(email='amine@bankreco.com',
             cli=dict(situation_familiale='single', situation_pro='student',
                      revenus_net=1800, nb_enfants=0, telephone='0550123401',
                      date_naissance=datetime.date(2001,3,15)),
             prof=dict(capacite_epargne=800, charges_mensuelles=600, tolerance_risque='low',
                       produits_detenus=['Compte Jeune'], projets=['logement','epargne'],
                       priorites=['securite','disponibilite']),
             seg=segments[0], adv=adv_imen),
        dict(email='sarra@bankreco.com',
             cli=dict(situation_familiale='single', situation_pro='employed',
                      revenus_net=3200, nb_enfants=0, telephone='0550123402',
                      date_naissance=datetime.date(1998,7,22)),
             prof=dict(capacite_epargne=1200, charges_mensuelles=900, tolerance_risque='low',
                       produits_detenus=['Livret A'], projets=['mariage','epargne'],
                       priorites=['securite','retraite']),
             seg=segments[0], adv=adv_imen),
        dict(email='mehdi@bankreco.com',
             cli=dict(situation_familiale='married', situation_pro='employed',
                      revenus_net=6500, nb_enfants=2, telephone='0550123403',
                      date_naissance=datetime.date(1985,11,5)),
             prof=dict(capacite_epargne=2000, charges_mensuelles=2500, tolerance_risque='medium',
                       produits_detenus=['Credit Immobilier','Assurance Vie'],
                       projets=['education_enfants','epargne'],
                       priorites=['famille','securite']),
             seg=segments[1], adv=adv_karim),
        dict(email='nadia@bankreco.com',
             cli=dict(situation_familiale='married', situation_pro='employed',
                      revenus_net=8500, nb_enfants=1, telephone='0550123404',
                      date_naissance=datetime.date(1980,4,18)),
             prof=dict(capacite_epargne=3000, charges_mensuelles=1800, tolerance_risque='medium',
                       produits_detenus=['PEA','Assurance Vie Epargne'],
                       projets=['retraite','investissement'],
                       priorites=['rendement','diversification']),
             seg=segments[3], adv=adv_karim),
        dict(email='youssef@bankreco.com',
             cli=dict(situation_familiale='married', situation_pro='self_employed',
                      revenus_net=9000, nb_enfants=3, telephone='0550123405',
                      date_naissance=datetime.date(1979,9,30)),
             prof=dict(capacite_epargne=1500, charges_mensuelles=2000, tolerance_risque='high',
                       produits_detenus=['Credit Pro','OPCVM'],
                       projets=['expansion_business','investissement'],
                       priorites=['rendement','croissance']),
             seg=segments[3], adv=adv_imen),
        dict(email='hela@bankreco.com',
             cli=dict(situation_familiale='divorced', situation_pro='employed',
                      revenus_net=3800, nb_enfants=2, telephone='0550123406',
                      date_naissance=datetime.date(1987,1,12)),
             prof=dict(capacite_epargne=900, charges_mensuelles=1200, tolerance_risque='low',
                       produits_detenus=['Livret A','Assurance Deces'],
                       projets=['education_enfants','securite'],
                       priorites=['securite','disponibilite']),
             seg=segments[1], adv=adv_imen),
        dict(email='rachid@bankreco.com',
             cli=dict(situation_familiale='married', situation_pro='employed',
                      revenus_net=12000, nb_enfants=4, telephone='0550123407',
                      date_naissance=datetime.date(1965,6,8)),
             prof=dict(capacite_epargne=4000, charges_mensuelles=1500, tolerance_risque='low',
                       produits_detenus=['Plan Retraite','Certificat Depot','Assurance Vie'],
                       projets=['retraite','succession'],
                       priorites=['securite','retraite']),
             seg=segments[2], adv=adv_karim),
    ]

    all_clients = []
    for d in existing:
        user = User.objects.get(email=d['email'])
        cli = user.client_profile
        for k, v in d['cli'].items():
            setattr(cli, k, v)
        cli.advisor = d['adv']
        cli.save()
        fp, _ = FinancialProfile.objects.get_or_create(client=cli)
        for k, v in d['prof'].items():
            setattr(fp, k, v)
        fp.segment = d['seg']
        fp.save()
        all_clients.append(cli)
        print(f'  Profil maj: {user.username}')

    # ── 5. Nouveaux clients ──
    new_users = [
        dict(email='omar@bankreco.com', username='omar.retraite', password='client123',
             cli=dict(situation_familiale='married', situation_pro='retired',
                      revenus_net=15000, nb_enfants=3, telephone='0550123408',
                      date_naissance=datetime.date(1958,2,20)),
             prof=dict(capacite_epargne=5000, charges_mensuelles=2000, tolerance_risque='low',
                       produits_detenus=['Rente Viagere','Plan Retraite'],
                       projets=['succession','voyage'], priorites=['securite','retraite']),
             seg=segments[2], adv=adv_karim),
        dict(email='lina@bankreco.com', username='lina.investisseuse', password='client123',
             cli=dict(situation_familiale='single', situation_pro='employed',
                      revenus_net=11000, nb_enfants=0, telephone='0550123409',
                      date_naissance=datetime.date(1990,5,25)),
             prof=dict(capacite_epargne=4500, charges_mensuelles=2500, tolerance_risque='high',
                       produits_detenus=['PEA','OPCVM Actions'],
                       projets=['investissement','immobilier'], priorites=['rendement','croissance']),
             seg=segments[3], adv=adv_imen),
        dict(email='tarek@bankreco.com', username='tarek.famille', password='client123',
             cli=dict(situation_familiale='married', situation_pro='employed',
                      revenus_net=5500, nb_enfants=3, telephone='0550123410',
                      date_naissance=datetime.date(1983,8,14)),
             prof=dict(capacite_epargne=1000, charges_mensuelles=3000, tolerance_risque='medium',
                       produits_detenus=['Assurance Habitation','Credit Conso'],
                       projets=['logement','education_enfants'], priorites=['famille','securite']),
             seg=segments[1], adv=adv_karim),
        dict(email='sarah@bankreco.com', username='sarah.etudiante', password='client123',
             cli=dict(situation_familiale='single', situation_pro='student',
                      revenus_net=900, nb_enfants=0, telephone='0550123411',
                      date_naissance=datetime.date(2003,11,3)),
             prof=dict(capacite_epargne=200, charges_mensuelles=500, tolerance_risque='low',
                       produits_detenus=['Compte Jeune'],
                       projets=['epargne'], priorites=['disponibilite','securite']),
             seg=segments[0], adv=adv_imen),
        dict(email='farid@bankreco.com', username='farid.pme', password='client123',
             cli=dict(situation_familiale='married', situation_pro='self_employed',
                      revenus_net=18000, nb_enfants=2, telephone='0550123412',
                      date_naissance=datetime.date(1975,3,7)),
             prof=dict(capacite_epargne=6000, charges_mensuelles=5000, tolerance_risque='high',
                       produits_detenus=['Credit Pro PME','Portefeuille Diversifie'],
                       projets=['expansion_business','investissement'], priorites=['rendement','croissance']),
             seg=segments[3], adv=adv_karim),
    ]

    for d in new_users:
        if User.objects.filter(email=d['email']).exists():
            user = User.objects.get(email=d['email'])
        else:
            user = User.objects.create_user(
                email=d['email'], username=d['username'],
                password=d['password'], role='client'
            )
        cli, _ = Client.objects.get_or_create(user=user)
        for k, v in d['cli'].items():
            setattr(cli, k, v)
        cli.advisor = d['adv']
        cli.save()
        fp, _ = FinancialProfile.objects.get_or_create(client=cli)
        for k, v in d['prof'].items():
            setattr(fp, k, v)
        fp.segment = d['seg']
        fp.save()
        all_clients.append(cli)
        print(f'  Nouveau client: {user.username}')

    # ── 6. Recommandations avec statuts varies ──
    products = list(BankProduct.objects.filter(is_active=True))

    # Effacer les anciennes reco pour repartir proprement
    Recommendation.objects.all().delete()

    statuses = ['pending', 'accepted', 'rejected']
    scores_map = {
        'accepted': (0.75, 0.98),
        'rejected': (0.30, 0.65),
        'pending':  (0.50, 0.90),
    }

    reco_plans = [
        # (client_email, [(product_name_fragment, statut), ...])
        ('amine@bankreco.com',   [('Compte Jeune','accepted'),('Microcredit','accepted'),('Livret A','pending')]),
        ('sarra@bankreco.com',   [('Livret A','accepted'),('Assurance Vie','accepted'),('Plan Epargne','pending'),('Credit Auto','rejected')]),
        ('mehdi@bankreco.com',   [('Credit Immobilier','accepted'),('Assurance Vie','accepted'),('Plan Retraite','pending'),('Assurance Habitation','accepted')]),
        ('nadia@bankreco.com',   [('PEA','accepted'),('OPCVM Actions','accepted'),('Portefeuille','pending'),('Plan Retraite','pending')]),
        ('youssef@bankreco.com', [('Credit Professionnel','accepted'),('OPCVM','accepted'),('Portefeuille','pending'),('Assurance Deces','rejected')]),
        ('hela@bankreco.com',    [('Livret A','accepted'),('Assurance Deces','accepted'),('Credit Conso','rejected'),('Assurance Habitation','pending')]),
        ('rachid@bankreco.com',  [('Plan Retraite','accepted'),('Rente Viagere','accepted'),('Certificat','accepted'),('Portefeuille','pending')]),
        ('omar@bankreco.com',    [('Rente Viagere','accepted'),('Plan Retraite','accepted'),('Assurance Vie','pending')]),
        ('lina@bankreco.com',    [('PEA','accepted'),('OPCVM Actions','accepted'),('Credit Immobilier','pending'),('Portefeuille','pending')]),
        ('tarek@bankreco.com',   [('Assurance Habitation','accepted'),('Credit Conso','accepted'),('Credit Immobilier','pending'),('Plan Epargne','rejected')]),
        ('sarah@bankreco.com',   [('Compte Jeune','accepted'),('Livret A','pending'),('Microcredit','pending')]),
        ('farid@bankreco.com',   [('Credit Professionnel','accepted'),('Portefeuille','accepted'),('OPCVM Actions','accepted'),('Assurance Vie','pending')]),
    ]

    justifications = {
        'accepted': [
            'Produit parfaitement adapte au profil de risque et aux objectifs du client.',
            'Excellent rapport rendement/securite pour ce profil.',
            'Le client a valide cette recommandation apres analyse de son conseiller.',
        ],
        'rejected': [
            'Le client prefere des produits plus liquides.',
            'Le niveau de risque ne correspond pas aux attentes actuelles du client.',
            'Le client a deja un produit similaire chez un autre etablissement.',
        ],
        'pending': [
            'Recommandation en attente de validation par le client.',
            'Le conseiller attend un retour du client lors du prochain rendez-vous.',
            'Analyse complementaire requise avant decision finale.',
        ],
    }

    total_recos = 0
    for client_email, plans in reco_plans:
        try:
            cli = Client.objects.get(user__email=client_email)
        except Client.DoesNotExist:
            continue
        for prod_frag, statut in plans:
            # trouver le produit
            prod = next((p for p in products if prod_frag.lower() in p.nom.lower()), None)
            if not prod:
                prod = random.choice(products)
            lo, hi = scores_map[statut]
            score = round(random.uniform(lo, hi), 4)
            just = random.choice(justifications[statut])
            rec = Recommendation(
                client=cli, product=prod,
                score_relevance=score,
                justification=just,
                statut=statut,
            )
            if statut in ('accepted','rejected'):
                rec.date_feedback = timezone.now() - datetime.timedelta(days=random.randint(1,30))
                if statut == 'rejected':
                    rec.feedback_comment = random.choice([
                        'Je ne suis pas interesse pour le moment.',
                        'Pas adapte a ma situation actuelle.',
                        'Trop cher pour mon budget.',
                    ])
            rec.save()
            total_recos += 1

    print(f'\nTotal recommandations creees: {total_recos}')
    print(f'Total clients: {Client.objects.count()}')
    print(f'Total users: {User.objects.count()}')
    print('\nDONE!')
