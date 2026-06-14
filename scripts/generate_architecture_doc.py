# -*- coding: utf-8 -*-
"""Génère docs/Architecture_Technique_BankReco.docx — support de soutenance technique."""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'Architecture_Technique_BankReco.docx')

BLEU = RGBColor(0x1E, 0x3A, 0x5F)      # bleu BH Bank
ROUGE = RGBColor(0xC8, 0x10, 0x2E)
GRIS = RGBColor(0x55, 0x55, 0x55)

doc = Document()

# ---------- styles de base ----------
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

for lvl, size in (('Heading 1', 17), ('Heading 2', 14), ('Heading 3', 12)):
    h = doc.styles[lvl]
    h.font.name = 'Calibri'
    h.font.size = Pt(size)
    h.font.color.rgb = BLEU
    h.font.bold = True


def p(text, bold=False, italic=False, size=11, color=None, align=None, space_after=6):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(space_after)
    if align:
        par.alignment = align
    run = par.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return par


def bullet(text, bold_prefix=None, level=0):
    par = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    par.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r = par.add_run(bold_prefix)
        r.bold = True
    par.add_run(text)
    return par


def code(text):
    """Bloc de code : police mono, fond gris clair."""
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(8)
    par.paragraph_format.left_indent = Inches(0.15)
    run = par.add_run(text)
    run.font.name = 'Consolas'
    run.font.size = Pt(8.5)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    rfonts.set(qn('w:eastAsia'), 'Consolas')
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:fill'), 'F2F2F2')
    par._element.get_or_add_pPr().append(shd)
    return par


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light Grid Accent 1'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htext in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ''
        r = cell.paragraphs[0].add_run(htext)
        r.bold = True
        r.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(str(val))
            r.font.size = Pt(9.5)
    if widths:
        for i, w in enumerate(widths):
            for row_ in t.rows:
                row_.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


# ============================================================
# PAGE DE TITRE
# ============================================================
for _ in range(6):
    doc.add_paragraph()
p('BankReco', bold=True, size=36, color=BLEU, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
p('Système de recommandation de produits bancaires par Machine Learning',
  size=15, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
p('Document d’architecture technique', bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER)
p('Support de soutenance — Projet de Fin d’Études', size=13, color=GRIS,
  align=WD_ALIGN_PARAGRAPH.CENTER)
for _ in range(8):
    doc.add_paragraph()
p('Stack : Django REST Framework  ·  React + TypeScript  ·  scikit-learn (K-Means)',
  size=11, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ============================================================
# 1. VUE D'ENSEMBLE
# ============================================================
doc.add_heading('1. Vue d’ensemble du projet', level=1)
p('BankReco est une application web bancaire qui recommande automatiquement des produits '
  '(épargne, crédit, assurance, investissement, retraite) aux clients d’une banque, '
  'en s’appuyant sur un modèle de Machine Learning non supervisé (clustering K-Means). '
  'Elle gère également les demandes de crédit des entreprises (clients société).')
p('L’application distingue 4 rôles, chacun avec son espace dédié :')
table(
    ['Rôle', 'Espace', 'Fonctions principales'],
    [
        ['Client (particulier)', '/client/*', 'Questionnaire financier, recommandations personnalisées, profil avec radar chart, comparateur et simulateur de produits'],
        ['Client société', '/client/*', 'Questionnaire entreprise, offres de crédit ciblées, demandes de crédit'],
        ['Conseiller (advisor)', '/advisor/*', 'Portefeuille de clients, fiche client 360°, notes CRM, recommandation manuelle, suivi des segments ML'],
        ['Administrateur', '/admin/*', 'Dashboard temps réel, gestion des utilisateurs, produits, offres de crédit, journal d’audit, export CSV'],
    ],
    widths=[1.5, 1.1, 4.0],
)

# ============================================================
# 2. ARCHITECTURE GLOBALE
# ============================================================
doc.add_heading('2. Architecture globale', level=1)
doc.add_heading('2.1. Schéma général (3 tiers)', level=2)
code(
"""+--------------------------------------------------------------+
|                    NAVIGATEUR  (PWA installable)               |
|   React 19 + TypeScript (SPA)  --  Vite  --  TailwindCSS      |
|   Router / Pages par role / Zustand (etat) / Axios / i18next  |
+------------------------------+-------------------------------+
                               |  HTTPS - JSON
                               |  JWT (access + refresh)
+------------------------------v-------------------------------+
|                 API REST  -  Django 4.2 + DRF                 |
|  apps/accounts   : utilisateurs, roles, JWT, audit, lockout  |
|  apps/profiles   : profil financier du client                |
|  apps/products   : catalogue de produits bancaires           |
|  apps/recommendations : recos ML + segments + historique     |
|  apps/credits    : offres et demandes de credit (societes)   |
|  apps/dashboard  : endpoints admin & conseiller (KPIs...)    |
+----------+----------------------------------+----------------+
           |                                  |
+----------v-----------+        +-------------v----------------+
|   Base de donnees    |        |        Module ML (ml/)       |
| SQLite (dev) /       |        |  K-Means + StandardScaler    |
| PostgreSQL (prod)    |        |  regles metier + scoring     |
| ORM Django           |        |  artefacts .pkl (joblib)     |
+----------------------+        +------------------------------+""")

doc.add_heading('2.2. Pourquoi cette architecture ?', level=2)
p('Le projet suit une architecture client-serveur découplée : une SPA (Single Page '
  'Application) React qui consomme une API REST Django. Les raisons de ce choix :')
bullet('le frontend et le backend évoluent et se déploient indépendamment ; '
       'l’API peut servir demain une application mobile sans aucune modification.',
       bold_prefix='Séparation des responsabilités : ')
bullet('l’authentification JWT ne stocke aucune session côté serveur, ce qui '
       'simplifie la montée en charge (plusieurs instances derrière un load balancer).',
       bold_prefix='API stateless : ')
bullet('Django impose un découpage en « apps » thématiques ; chaque domaine '
       'métier (comptes, produits, crédits…) est isolé, testable et réutilisable.',
       bold_prefix='Modularité : ')
bullet('le pipeline de Machine Learning vit dans un dossier ml/ séparé du backend. '
       'Les data scientists peuvent ré-entraîner les modèles sans toucher à l’API ; '
       'le backend ne fait que charger les artefacts (.pkl).',
       bold_prefix='ML découplé : ')
bullet('Django (ORM, admin, sécurité intégrée) + DRF (sérialisation, permissions) '
       'et React (écosystème riche, composants réutilisables) sont des standards '
       'industriels avec une grande communauté — un choix pragmatique pour un PFE '
       'comme pour une mise en production.',
       bold_prefix='Maturité des outils : ')
bullet('Python est le langage naturel du ML (scikit-learn, pandas) : utiliser Django côté '
       'serveur permet d’appeler le modèle K-Means dans le même processus, '
       'sans microservice supplémentaire ni latence réseau.',
       bold_prefix='Un seul langage pour API + ML : ')

doc.add_heading('2.3. Stack technique', level=2)
table(
    ['Couche', 'Technologie', 'Rôle'],
    [
        ['Backend', 'Django 4.2 + Django REST Framework 3.14', 'API REST, ORM, admin intégré'],
        ['Auth', 'djangorestframework-simplejwt', 'Tokens JWT access/refresh'],
        ['Documentation API', 'drf-spectacular', 'Schéma OpenAPI + Swagger UI (/api/docs/)'],
        ['ML', 'scikit-learn, pandas, numpy, joblib', 'K-Means, normalisation, persistance des modèles'],
        ['Base de données', 'SQLite (dev) / PostgreSQL (prod)', 'Persistance ; le pilote est le seul changement'],
        ['Frontend', 'React 19 + TypeScript + Vite', 'SPA typée, build rapide, HMR'],
        ['UI', 'TailwindCSS, framer-motion, lucide-react, recharts', 'Styles utilitaires, animations, icônes, graphiques'],
        ['État & formulaires', 'Zustand, react-hook-form + zod', 'État global léger, validation de formulaires'],
        ['i18n', 'i18next / react-i18next', 'Interface bilingue français / anglais'],
        ['Tests', 'Django TestCase (58 tests), Playwright (E2E)', 'Tests unitaires API + parcours complets navigateur'],
        ['PWA', 'manifest.webmanifest + service worker', 'Application installable, repli hors-ligne'],
    ],
    widths=[1.3, 2.6, 2.7],
)
doc.add_page_break()

# ============================================================
# 3. BACKEND
# ============================================================
doc.add_heading('3. Architecture du backend (Django + DRF)', level=1)

doc.add_heading('3.1. Arborescence', level=2)
code(
"""backend/
|-- manage.py                  # point d'entree des commandes Django
|-- requirements.txt           # dependances Python
|-- db.sqlite3                 # base de donnees de developpement
|-- seed_data.py               # script de peuplement de demo
|-- bankreco/                  # << projet Django (configuration) >>
|   |-- settings/
|   |   |-- base.py            # config commune (apps, JWT, CORS, email...)
|   |   `-- dev.py             # surcharges developpement (DEBUG...)
|   |-- urls.py                # routage racine : monte chaque app sous /api/...
|   |-- wsgi.py / asgi.py      # points d'entree serveur (gunicorn / uvicorn)
|-- templates/email/           # gabarits HTML/TXT des emails transactionnels
`-- apps/                      # << apps metier (une par domaine) >>
    |-- accounts/              # utilisateurs, roles, securite
    |-- profiles/              # profil financier du client
    |-- products/              # catalogue de produits bancaires
    |-- recommendations/       # moteur de recos ML + segments
    |-- credits/               # offres & demandes de credit societes
    `-- dashboard/             # endpoints admin et conseiller""")

p('Chaque app Django suit la même convention interne — c’est le point '
  'important à expliquer au jury :')
table(
    ['Fichier', 'Rôle dans chaque app'],
    [
        ['models.py', 'Définition des tables (ORM). Chaque classe = une table SQL, générée par migration.'],
        ['serializers.py', 'Conversion modèles ↔ JSON + validation des données entrantes (DRF).'],
        ['views.py', 'Logique des endpoints (APIView / generics). Reçoit la requête, applique les permissions, répond en JSON.'],
        ['urls.py', 'Routage : associe chaque URL à sa vue.'],
        ['admin.py', 'Enregistrement des modèles dans l’admin Django (back-office gratuit).'],
        ['migrations/', 'Historique versionné du schéma de base de données.'],
        ['tests.py', 'Tests unitaires de l’app (API client de test DRF).'],
    ],
    widths=[1.4, 5.2],
)

doc.add_heading('3.2. Détail des apps', level=2)

doc.add_heading('apps/accounts — identité et sécurité', level=3)
p('C’est l’app la plus riche. Modèles principaux :')
bullet('User personnalisé (AbstractBaseUser) : connexion par email, champ role '
       '(client / client_societe / advisor / admin), verrouillage après 5 échecs de '
       'connexion (lockout 15 min), mot de passe temporaire à changer à la première connexion.')
bullet('Client, BankAdvisor, Administrator : profils liés au User en OneToOne '
       '(pattern « profil par rôle »). Client porte les données socio-financières '
       '(revenus, situation familiale…) et les champs entreprise (secteur, CA, effectif).')
bullet('AuditLog : journal d’audit de toutes les actions sensibles des admins '
       '(création/suppression d’utilisateur, changement de rôle…).')
bullet('LoginHistory : historique des connexions (IP, user-agent, succès/échec).')
bullet('PasswordResetToken : réinitialisation par email avec token à durée de vie 1 h.')
bullet('ClientNote : notes CRM prises par le conseiller sur ses clients.')
p('Fichiers notables : serializers_jwt.py (personnalisation du token JWT pour embarquer '
  'le rôle et gérer le lockout), utils.py (génération de mots de passe temporaires, '
  'envoi d’emails), api_views.py (inscription, changement de mot de passe).')

doc.add_heading('apps/profiles — profil financier', level=3)
p('Modèle FinancialProfile (OneToOne avec Client) : capacité d’épargne, charges '
  'mensuelles, tolérance au risque, produits détenus, projets et priorités (champs JSON), '
  'et la clé étrangère segment vers le segment K-Means attribué par le ML. '
  'C’est ce profil, rempli via le questionnaire, qui alimente le modèle de recommandation.')

doc.add_heading('apps/products — catalogue', level=3)
p('Modèle BankProduct : nom, type (épargne, crédit, assurance, investissement, retraite), '
  'description, critères d’éligibilité, statut actif/inactif. '
  'permissions.py définit IsAdminRole, réutilisé par les autres apps.')

doc.add_heading('apps/recommendations — cœur ML', level=3)
bullet('ClientSegment : segments découverts par K-Means (label, description, centroïde).')
bullet('Recommendation : une recommandation produit pour un client, avec score de pertinence, '
       'justification générée, statut (pending / accepted / rejected) et feedback.')
bullet('SegmentHistory : trace chaque changement de segment d’un client dans le temps '
       '(ancien segment → nouveau segment, daté) pour le suivi par le conseiller.')
bullet('services.py : RecommendationService — la passerelle entre Django et le module ml/ '
       '(voir extrait de code §6.1).')

doc.add_heading('apps/credits — financement des sociétés', level=3)
p('Modèles : Sector (secteur d’activité), CreditOffer (offre de crédit : montants min/max, '
  'durée, taux, besoin ciblé, secteurs éligibles via table de liaison OfferSector), '
  'CreditApplication (demande d’un client société sur une offre, statut pending/approved/rejected). '
  'Le matching offre ↔ entreprise tient compte du secteur, de l’ancienneté et du besoin principal.')

doc.add_heading('apps/dashboard — endpoints admin & conseiller', level=3)
p('App sans modèles propres : elle agrège les autres apps pour exposer les écrans métier. '
  'admin_urls.py (monté sur /api/admin/) : statistiques avec cache 30 s, CRUD utilisateurs, '
  'export CSV, journal d’audit filtrable, gestion des offres de crédit. '
  'advisor_urls.py (monté sur /api/advisor/) : portefeuille, fiche client 360°, notes CRM, '
  'recommandation manuelle, historique de segments.')

doc.add_heading('3.3. Routage racine (bankreco/urls.py)', level=2)
table(
    ['Préfixe URL', 'App', 'Contenu'],
    [
        ['/api/auth/', 'accounts', 'JWT (token, refresh, verify), inscription, mot de passe'],
        ['/api/profile/', 'profiles', 'Profil financier du client connecté'],
        ['/api/products/', 'products', 'Catalogue des produits'],
        ['/api/recommendations/', 'recommendations', 'Génération et feedback des recos'],
        ['/api/ (credits)', 'credits', 'Offres et demandes de crédit'],
        ['/api/advisor/', 'dashboard', 'Espace conseiller'],
        ['/api/admin/', 'dashboard', 'Espace administrateur'],
        ['/api/docs/', 'drf-spectacular', 'Swagger UI (documentation interactive)'],
        ['/django-admin/', 'Django', 'Back-office natif'],
    ],
    widths=[1.7, 1.3, 3.6],
)
doc.add_page_break()

# ============================================================
# 4. MODULE ML
# ============================================================
doc.add_heading('4. Module Machine Learning (ml/)', level=1)
doc.add_heading('4.1. Arborescence', level=2)
code(
"""ml/
|-- data/generate_synthetic.py   # generation du dataset synthetique de clients
|-- models/                      # artefacts entraines (kmeans_model.pkl, scaler.pkl)
|-- notebooks/01_eda.ipynb       # analyse exploratoire des donnees
|-- pipeline/
|   |-- preprocessing.py         # nettoyage + features + StandardScaler
|   |-- segmentation.py          # K-Means : entrainement & affectation d'un client
|   |-- business_rules.py        # filtrage d'eligibilite + affinites segment/produit
|   |-- scoring.py               # score de pertinence par produit
|   |-- recommendation.py        # RecommendationEngine : orchestre tout
|   |-- run_clustering.py        # script d'entrainement complet
|   |-- tune_clustering.py       # recherche du meilleur k (silhouette, coude)
|   `-- evaluation.py            # metriques de qualite du clustering
`-- credits/
    |-- train_model.py           # modele de scoring des demandes de credit
    `-- predict.py               # prediction utilisee par l'app credits""")

doc.add_heading('4.2. Pipeline de recommandation (5 étapes)', level=2)
code(
"""profil client (dict)
   |  1. PREPROCESSING   : encodage + normalisation (StandardScaler)
   v
   |  2. SEGMENTATION    : K-Means assigne un cluster -> segment_label
   v
   |  3. FILTRAGE METIER : business_rules.get_eligible_products()
   |                       (age, revenus, produits deja detenus...)
   v
   |  4. SCORING         : ProductScorer note chaque produit eligible
   |                       (affinite segment x produit + criteres profil)
   v
   |  5. JUSTIFICATION   : phrase explicative generee par gabarits
   v
top-N recommandations [{product_id, score, justification, segment_label}]""")
p('Pourquoi K-Means (non supervisé) ? Parce qu’il n’existe pas d’historique '
  'labellisé « ce client a aimé ce produit » au démarrage (problème du cold start). '
  'Le clustering découvre des familles de clients similaires (jeunes actifs, '
  'familles épargnantes, seniors patrimoniaux…) auxquelles on associe des affinités '
  'produit via des règles métier. Le feedback accepté/refusé collecté par '
  'l’application permettra à terme de passer à un modèle supervisé.')
p('Le choix du nombre de clusters k est justifié par tune_clustering.py '
  '(méthode du coude + score de silhouette). Les modèles sont persistés avec joblib '
  'et chargés une seule fois par le backend (lazy singleton).')

# ============================================================
# 5. FRONTEND
# ============================================================
doc.add_heading('5. Architecture du frontend (React + TypeScript)', level=1)
doc.add_heading('5.1. Arborescence', level=2)
code(
"""frontend/
|-- index.html                 # coquille HTML, manifest PWA, fonts
|-- vite.config.ts             # build : code-splitting des vendors (charts, motion...)
|-- tailwind.config.js         # theme graphique (couleurs BH Bank)
|-- playwright.config.ts       # configuration des tests E2E
|-- e2e/                       # scenarios Playwright (parcours complets)
|-- public/
|   |-- manifest.webmanifest   # PWA : nom, icones, couleurs, mode standalone
|   |-- sw.js                  # service worker (cache + hors-ligne)
|   `-- pwa-icon-192/512.png   # icones d'installation
`-- src/
    |-- main.tsx               # point d'entree : monte <App/>, enregistre le SW
    |-- App.tsx                # providers globaux + RouterProvider
    |-- api/                   # << couche d'acces a l'API >>
    |   |-- client.ts          # instance Axios + intercepteurs JWT
    |   |-- auth.ts, admin.ts, products.ts, credits.ts,
    |   |-- profile.ts, recommendations.ts
    |-- store/                 # etat global (Zustand)
    |   |-- authStore.ts       # session : tokens, user, role, login/logout
    |   `-- themeStore.ts
    |-- router/
    |   |-- index.tsx          # toutes les routes de l'application
    |   `-- ProtectedRoute.tsx # garde d'acces par role
    |-- pages/                 # << un dossier par espace/role >>
    |   |-- auth/      (Login, Register, ChangePassword)
    |   |-- client/    (Dashboard, Questionnaire, Profil, Offres credit...)
    |   |-- advisor/   (Portfolio, ClientDetail)
    |   `-- admin/     (Dashboard, Users, AuditLogs, CreditOffers...)
    |-- components/            # composants reutilisables
    |   (SidebarLayout, KPICard, Toast, ConfirmDialog, ScoreBar,
    |    StatusBadge, StepWizard, SkeletonLoader, ErrorBoundary...)
    |-- i18n/                  # traductions fr.json / en.json
    |-- styles/globals.css     # Tailwind + regles @media print (rapport PDF)
    `-- utils/                 # format.ts (dates, monnaie), jwt.ts (decodage)""")

doc.add_heading('5.2. Principes d’organisation', level=2)
bullet('les pages ne contiennent jamais d’URL d’API en dur. Toute requête passe par '
       'src/api/, qui centralise l’instance Axios : un intercepteur joint automatiquement '
       'le token JWT à chaque requête et rafraîchit le token expiré de manière transparente.',
       bold_prefix='Couche API isolée : ')
bullet('le store Zustand authStore conserve l’utilisateur connecté et ses tokens '
       '(persistés en localStorage) ; tout composant peut lire le rôle sans prop drilling.',
       bold_prefix='État global minimal : ')
bullet('ProtectedRoute vérifie l’authentification ET le rôle requis avant de rendre '
       'la page ; un client qui tape /admin/users est redirigé. La sécurité réelle reste '
       'côté backend (permissions DRF) — le front ne fait que l’ergonomie.',
       bold_prefix='Routage par rôle : ')
bullet('chaque dossier de pages correspond à un espace métier ; les éléments partagés '
       '(layout avec sidebar, cartes KPI, badges, toasts) vivent dans components/.',
       bold_prefix='Pages par rôle, composants partagés : ')
bullet('tous les libellés passent par i18next (fr.json / en.json) ; le changement de '
       'langue est instantané sans rechargement.',
       bold_prefix='Internationalisation : ')
bullet('manifest + service worker rendent l’application installable ; les requêtes /api/ '
       'ne sont jamais mises en cache (données bancaires sensibles), seuls les assets '
       'statiques le sont.',
       bold_prefix='PWA : ')

# ============================================================
# 6. EXTRAITS DE CODE COMMENTES
# ============================================================
doc.add_page_break()
doc.add_heading('6. Extraits de code commentés (pour la démonstration)', level=1)

doc.add_heading('6.1. Pont Django ↔ ML : RecommendationService', level=2)
p('backend/apps/recommendations/services.py — c’est LE fichier à montrer au jury : '
  'il fait le lien entre la base de données et le moteur ML.')
code(
"""class RecommendationService:
    _engine = None                      # singleton : le modele .pkl n'est
                                        # charge qu'une seule fois en memoire
    @classmethod
    def get_engine(cls):
        if cls._engine is None:
            from ml.pipeline.recommendation import RecommendationEngine
            cls._engine = RecommendationEngine()   # charge kmeans + scaler
        return cls._engine

    @classmethod
    @transaction.atomic                 # tout reussit ou tout est annule
    def generate_for_client(cls, client) -> list:
        client_dict = cls.build_client_dict(client)   # ORM -> dict de features
        recommendations_data = engine.recommend(client_dict)  # appel ML

        # mise a jour du segment + tracabilite du changement
        previous_segment = profile.segment
        if previous_segment != segment:
            SegmentHistory.objects.create(client=client,
                previous_segment=previous_segment, new_segment=segment)
        profile.segment = segment

        # remplace les anciennes recos en attente par les nouvelles
        Recommendation.objects.filter(client=client, statut='pending').delete()
        return Recommendation.objects.bulk_create(reco_objects)""")
p('Points à souligner : le pattern singleton évite de recharger le modèle à chaque '
  'requête (coûteux) ; @transaction.atomic garantit la cohérence ; bulk_create fait '
  'une seule requête SQL pour N recommandations.')

doc.add_heading('6.2. Sécurité : permissions par rôle côté API', level=2)
code(
"""class IsAdvisorRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and \\
               getattr(request.user, 'role', None) == 'advisor'

class AdvisorClientDetailView(APIView):
    permission_classes = [IsAdvisorRole]
    def get(self, request, client_id):
        advisor = request.user.advisor_profile
        # 404 si le client n'appartient PAS a ce conseiller :
        client = get_object_or_404(Client, id=client_id, advisor=advisor)""")
p('Double protection : la permission vérifie le rôle, et la requête filtre par '
  'advisor=advisor — un conseiller ne peut donc jamais consulter le client d’un '
  'autre conseiller, même en devinant l’identifiant (protection IDOR).')

doc.add_heading('6.3. Verrouillage de compte (anti force brute)', level=2)
code(
"""def register_failed_attempt(self):           # modele User
    self.failed_login_attempts += 1
    if self.failed_login_attempts >= 5:
        self.lockout_until = timezone.now() + timedelta(minutes=15)
    self.save(update_fields=['failed_login_attempts', 'lockout_until'])""")

doc.add_heading('6.4. Frontend : garde de routes par rôle', level=2)
code(
"""// router/ProtectedRoute.tsx (principe)
// 1. pas de token valide  -> redirection /login
// 2. must_change_password -> redirection /change-password
// 3. role non autorise    -> redirection vers le dashboard de SON role
<Route element={<ProtectedRoute allow={['admin']} />}>
  <Route path="/admin" element={<AdminDashboard />} />
</Route>""")

doc.add_heading('6.5. Dashboard temps réel (polling 30 s)', level=2)
code(
"""// AdminDashboard.tsx — rafraichissement automatique des KPIs
useEffect(() => {
  if (!autoRefresh) return
  const intervalId = setInterval(() => fetchStats(false, true), 30_000)
  return () => clearInterval(intervalId)   // nettoyage au demontage
}, [autoRefresh])

# cote backend : cache de 30 s pour proteger la base
cache.set("admin_dashboard_stats", stats, 30)""")
p('Choix technique : le polling (30 s) a été préféré aux WebSockets car les KPIs '
  'tolèrent une latence de quelques secondes ; cela évite d’introduire Django Channels '
  'et Redis pour un gain marginal. Le cache côté serveur absorbe la charge si '
  'plusieurs admins sont connectés.')

# ============================================================
# 7. MODELE DE DONNEES
# ============================================================
doc.add_page_break()
doc.add_heading('7. Modèle de données (tables principales)', level=1)
table(
    ['Table', 'Relations clés', 'Description'],
    [
        ['User', '—', 'Compte de connexion (email, rôle, lockout, audit)'],
        ['Client', 'OneToOne → User ; FK → BankAdvisor, Sector', 'Données socio-financières + champs entreprise'],
        ['BankAdvisor', 'OneToOne → User', 'Conseiller (matricule, agence) ; possède des clients'],
        ['FinancialProfile', 'OneToOne → Client ; FK → ClientSegment', 'Épargne, charges, risque, projets (JSON), segment ML'],
        ['BankProduct', '—', 'Produit bancaire du catalogue (type, éligibilité, actif)'],
        ['Recommendation', 'FK → Client, BankProduct', 'Reco ML ou manuelle : score, justification, statut, feedback'],
        ['ClientSegment', '—', 'Segment K-Means (label, centroïde)'],
        ['SegmentHistory', 'FK → Client, ClientSegment (x2)', 'Trace datée de chaque changement de segment'],
        ['CreditOffer', 'M2M → Sector (via OfferSector)', 'Offre de crédit pour sociétés (montants, taux, besoin)'],
        ['CreditApplication', 'FK → Client, CreditOffer', 'Demande de crédit (statut pending/approved/rejected)'],
        ['AuditLog / LoginHistory / ClientNote / PasswordResetToken', 'FK → User / Client', 'Traçabilité, sécurité, CRM'],
    ],
    widths=[1.7, 2.0, 2.9],
)

# ============================================================
# 8. SECURITE
# ============================================================
doc.add_heading('8. Sécurité — synthèse', level=1)
bullet('Authentification JWT (access court + refresh), rôle embarqué dans le token.')
bullet('Permissions DRF par rôle sur chaque endpoint (IsAdminRole, IsAdvisorRole) '
       '+ filtrage des requêtes par propriétaire (anti-IDOR).')
bullet('Verrouillage de compte après 5 échecs (15 min) + historique des connexions avec IP.')
bullet('Mot de passe temporaire à expiration + changement forcé à la première connexion.')
bullet('Journal d’audit immuable de toutes les actions d’administration.')
bullet('Réinitialisation par email avec token à usage unique (1 h).')
bullet('CORS restreint au domaine du frontend ; mots de passe hachés (PBKDF2, natif Django).')
bullet('Le service worker PWA exclut explicitement /api/ du cache.')

# ============================================================
# 9. TESTS & QUALITE
# ============================================================
doc.add_heading('9. Tests et qualité', level=1)
bullet('58 tests backend (Django TestCase) couvrant accounts, products, profiles, '
       'dashboard, recommendations — y compris un test d’intégration du pipeline ML complet.')
bullet('Tests E2E Playwright (frontend/e2e/) : parcours réels dans le navigateur '
       '(connexion, questionnaire, génération de recos, administration) avec captures d’écran.')
bullet('TypeScript en mode strict + ESLint côté frontend.')
bullet('Documentation API auto-générée (Swagger) : utile pour démontrer l’API en soutenance.')

# ============================================================
# 10. QUESTIONS PROBABLES DU JURY
# ============================================================
doc.add_heading('10. Questions probables du jury — réponses préparées', level=1)
qa = [
    ('Pourquoi Django plutôt que Node.js / Spring ?',
     'Python unifie API et ML dans un même processus ; Django apporte ORM, migrations, '
     'admin et sécurité éprouvée « batteries incluses », ce qui accélère un projet solo.'),
    ('Pourquoi le ML n’est-il pas un microservice séparé ?',
     'Volume d’appels faible et modèle léger (K-Means) : un import Python suffit. '
     'Le code est déjà isolé dans ml/, donc l’extraire en service REST plus tard serait trivial.'),
    ('Pourquoi K-Means et pas un système de recommandation collaboratif ?',
     'Pas d’historique d’interactions au départ (cold start). Le clustering + règles '
     'métier donne des recos explicables dès le premier jour ; le feedback collecté '
     'permettra ensuite un modèle supervisé.'),
    ('Comment l’application monte-t-elle en charge ?',
     'API stateless (JWT) → réplication horizontale simple ; cache serveur sur les stats ; '
     'PostgreSQL en production ; assets frontend découpés en chunks cachables (Vite).'),
    ('Comment garantissez-vous qu’un conseiller ne voit que SES clients ?',
     'Toutes les requêtes advisor filtrent par advisor=request.user.advisor_profile '
     '(vérifié par les tests) — la sécurité est dans la requête SQL, pas dans le front.'),
    ('Que se passe-t-il si le modèle ML est indisponible ?',
     'Le chargement est encapsulé dans un try/except loggé ; l’API renvoie une erreur '
     'propre et le reste de l’application (produits, crédits, admin) reste fonctionnel.'),
]
for q, a in qa:
    bullet(a, bold_prefix=q + ' — ')

doc.add_paragraph()
p('Document généré automatiquement à partir du code source du projet BankReco.',
  italic=True, size=9, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print('OK ->', OUT)
