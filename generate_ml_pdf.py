"""Génération PDF Documentation Technique ML BankReco"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle, PageBreak,
    HRFlowable, BaseDocTemplate, Frame, PageTemplate, NextPageTemplate
)
from datetime import datetime

PAGE_W, PAGE_H = A4
MARGIN = 2 * cm
PUR     = colors.HexColor('#7c3aed')
PUR_L   = colors.HexColor('#ede9fe')
BLUE    = colors.HexColor('#1a2b4a')
BLUE_M  = colors.HexColor('#2563eb')
GREEN   = colors.HexColor('#16a34a')
ORANGE  = colors.HexColor('#ea580c')
GRAY_BG = colors.HexColor('#f8fafc')
GRAY_B  = colors.HexColor('#e2e8f0')
GRAY_T  = colors.HexColor('#475569')
WHITE   = colors.white
BLACK   = colors.HexColor('#0f172a')

def draw_hf(c, doc):
    c.saveState()
    c.setFillColor(PUR); c.rect(0, PAGE_H-1.4*cm, PAGE_W, 1.4*cm, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('Helvetica-Bold', 9)
    c.drawString(MARGIN, PAGE_H-0.9*cm, 'BankReco — Documentation Technique ML & IA')
    c.setFont('Helvetica', 8)
    c.drawRightString(PAGE_W-MARGIN, PAGE_H-0.9*cm, 'scikit-learn • K-Means • RandomForest • Cosine Similarity')
    c.setFillColor(PUR); c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('Helvetica', 7.5)
    c.drawString(MARGIN, 0.28*cm, f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}')
    c.drawCentredString(PAGE_W/2, 0.28*cm, 'BankReco PFE 2025–2026')
    c.drawRightString(PAGE_W-MARGIN, 0.28*cm, f'Page {doc.page}')
    c.restoreState()

def draw_cf(c, doc):
    c.saveState()
    c.setFillColor(PUR); c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('Helvetica', 7.5)
    c.drawCentredString(PAGE_W/2, 0.28*cm, 'Confidentiel — usage interne')
    c.restoreState()

def S(name, **kw): return ParagraphStyle(name, **kw)
def sp(h=0.25): return Spacer(1, h*cm)
def hr(col=PUR): return HRFlowable(width='100%', thickness=2, color=col, spaceAfter=4)

def st():
    return {
        'h1': S('h1', fontSize=17, fontName='Helvetica-Bold', textColor=PUR,
                spaceBefore=16, spaceAfter=8, leading=22),
        'h2': S('h2', fontSize=12, fontName='Helvetica-Bold', textColor=BLUE,
                spaceBefore=12, spaceAfter=5, leading=16),
        'h3': S('h3', fontSize=10.5, fontName='Helvetica-Bold', textColor=PUR,
                spaceBefore=8, spaceAfter=4, leading=14),
        'body': S('body', fontSize=9.5, fontName='Helvetica', textColor=BLACK,
                  leading=14, spaceAfter=4, alignment=TA_JUSTIFY),
        'code': S('code', fontSize=7.8, fontName='Courier', textColor=colors.HexColor('#1e293b'),
                  backColor=colors.HexColor('#f5f3ff'), leading=11.5, spaceAfter=2,
                  leftIndent=8, rightIndent=8, borderPadding=4),
        'bullet': S('bullet', fontSize=9.5, fontName='Helvetica', textColor=BLACK,
                    leading=13, spaceAfter=2, leftIndent=14, firstLineIndent=-10),
        'note': S('note', fontSize=8.5, fontName='Helvetica',
                  textColor=colors.HexColor('#92400e'), backColor=colors.HexColor('#fef3c7'),
                  leading=12, leftIndent=8, spaceAfter=6, borderPadding=5),
    }

def tbl(rows, widths, hc=BLUE):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),hc), ('TEXTCOLOR',(0,0),(-1,0),WHITE),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'), ('FONTSIZE',(0,0),(-1,0),8),
        ('ALIGN',(0,0),(-1,0),'CENTER'),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,GRAY_BG]),
        ('FONTNAME',(0,1),(-1,-1),'Helvetica'), ('FONTSIZE',(0,1),(-1,-1),7.8),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'), ('GRID',(0,0),(-1,-1),0.4,GRAY_B),
        ('TOPPADDING',(0,0),(-1,-1),4), ('BOTTOMPADDING',(0,0),(-1,-1),4),
        ('LEFTPADDING',(0,0),(-1,-1),6),
    ]))
    return t

def code_b(lines, s):
    j = '<br/>'.join(l.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;') for l in lines)
    return Paragraph(j, s['code'])

def blt(text, s):
    return Paragraph(f'• {text}', s['bullet'])

def cover(s):
    story = [sp(2)]
    story.append(Paragraph('BANKRECO', ParagraphStyle('br', fontSize=44,
        fontName='Helvetica-Bold', textColor=PUR, alignment=TA_CENTER, spaceAfter=6)))
    story.append(Paragraph('Documentation Technique — Module ML & IA', ParagraphStyle('sub',
        fontSize=15, fontName='Helvetica', textColor=BLUE, alignment=TA_CENTER, spaceAfter=10)))
    story.append(HRFlowable(width='60%', thickness=2, color=GREEN, hAlign='CENTER', spaceAfter=16))
    story.append(Paragraph('K-Means • RandomForest • Cosine Similarity • Pipeline ETL • 550 clients',
        ParagraphStyle('t', fontSize=10, fontName='Helvetica', textColor=GRAY_T,
        alignment=TA_CENTER, spaceAfter=20)))

    info = [
        ['Module', 'BankReco ML — Recommandation & Crédit PME'],
        ['Algorithmes', 'K-Means (k=6), RandomForest, Cosine Similarity'],
        ['Bibliothèques', 'scikit-learn 1.4, pandas 2.2, numpy 1.26, joblib 1.3'],
        ['Dataset', '550 clients synthétiques, 18 features'],
        ['Performance', 'Silhouette 0.33 | Précision@5 47.7% | Latence 9.74ms'],
        ['Couverture', '95% du catalogue (19/20 produits recommandés)'],
        ['Date', datetime.now().strftime('%d %B %Y')],
    ]
    t = Table(info, colWidths=[4.5*cm, 12*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(0,-1),PUR), ('TEXTCOLOR',(0,0),(0,-1),WHITE),
        ('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),
        ('BACKGROUND',(1,0),(1,-1),WHITE), ('FONTNAME',(1,0),(1,-1),'Helvetica'),
        ('FONTSIZE',(0,0),(-1,-1),9), ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('TOPPADDING',(0,0),(-1,-1),6), ('BOTTOMPADDING',(0,0),(-1,-1),6),
        ('LEFTPADDING',(0,0),(-1,-1),10), ('ROWBACKGROUNDS',(1,0),(1,-1),[WHITE,GRAY_BG]),
        ('GRID',(0,0),(-1,-1),0.5,GRAY_B),
    ]))
    story.append(t); story.append(sp(1.5))
    techs = [
        ('scikit-learn', colors.HexColor('#f7931e')), ('pandas', colors.HexColor('#150458')),
        ('numpy', colors.HexColor('#4c72b0')), ('K-Means', PUR),
        ('RandomForest', GREEN), ('Cosine Similarity', BLUE),
        ('joblib', ORANGE), ('StandardScaler', colors.HexColor('#0f766e')),
        ('PCA', colors.HexColor('#dc2626')),
    ]
    rows, row = [], []
    for i, (label, color) in enumerate(techs):
        cell = Table([[Paragraph(f'<b>{label}</b>', ParagraphStyle('b', fontSize=8,
            fontName='Helvetica-Bold', textColor=WHITE, alignment=TA_CENTER))]],
            colWidths=[(PAGE_W-2*MARGIN)/3])
        cell.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),color),
            ('TOPPADDING',(0,0),(-1,-1),7), ('BOTTOMPADDING',(0,0),(-1,-1),7)]))
        row.append(cell)
        if len(row)==3: rows.append(row[:]); row=[]
    if row:
        while len(row)<3: row.append('')
        rows.append(row)
    g = Table(rows, colWidths=[(PAGE_W-2*MARGIN)/3]*3, rowHeights=[1*cm]*len(rows))
    g.setStyle(TableStyle([('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),
        ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
    story.append(g); story.append(PageBreak())
    return story

def toc(s):
    story = [hr(), Paragraph('Table des Matières', s['h1']), sp(0.3)]
    items = [
        ('1.', 'Vue d\'ensemble du pipeline ML'),
        ('2.', 'Structure du répertoire ml/'),
        ('3.', 'Génération des données synthétiques'),
        ('4.', 'Phase 1 — Prétraitement des données (preprocessing)'),
        ('  4.1', 'Preprocessing V1 (3 features)'),
        ('  4.2', 'Preprocessing V2 amélioré (8 features pondérées + PCA)'),
        ('5.', 'Phase 2 — Segmentation (Clustering K-Means)'),
        ('  5.1', 'Sélection de k et métriques'),
        ('  5.2', 'Comparaison des algorithmes'),
        ('  5.3', 'Les 6 segments identifiés'),
        ('6.', 'Phase 3 — Moteur de recommandation'),
        ('  6.1', 'Architecture du pipeline recommendation.py'),
        ('  6.2', 'Scoring par similarité cosinus'),
        ('  6.3', 'Règles métier et affinités segment-produit'),
        ('  6.4', 'Génération des justifications'),
        ('7.', 'Module Crédit PME — RandomForest'),
        ('  7.1', 'Entraînement (train_model.py)'),
        ('  7.2', 'Prédiction (predict.py)'),
        ('  7.3', 'Réentraînement adaptatif (retrain_trigger.py)'),
        ('8.', 'Évaluation des modèles'),
        ('9.', 'Notebooks d\'exploration (EDA & validation)'),
        ('10.', 'Intégration avec le backend Django'),
        ('11.', 'Artefacts ML sauvegardés'),
    ]
    for num, title in items:
        is_sub = '  ' in num
        p = ParagraphStyle('ti', fontSize=9 if is_sub else 10,
            fontName='Helvetica' if is_sub else 'Helvetica-Bold',
            textColor=GRAY_T if is_sub else BLUE, leading=14, spaceAfter=2,
            leftIndent=14 if is_sub else 0)
        story.append(Paragraph(f'{num}  {title}', p))
    story.append(PageBreak())
    return story

def content(s):
    story = []

    # ─── 1. VUE D'ENSEMBLE ────────────────────────────────────────────────────
    story += [hr(), Paragraph('1. Vue d\'ensemble du pipeline ML', s['h1'])]
    story.append(Paragraph(
        'Le module ML de BankReco implémente un pipeline complet en 4 phases : '
        '<b>génération de données → ETL → segmentation → recommandation</b>. '
        'Deux moteurs distincts coexistent : un pour les clients individuels '
        '(K-Means + Cosine Similarity) et un pour les PME (RandomForest adaptatif).', s['body']))
    story.append(sp(0.2))
    overview = [
        ['Phase', 'Module', 'Algorithme', 'Output'],
        ['Données', 'ml/data/generate_synthetic.py', 'Distribution pondérée', '550 clients synthétiques (18 features)'],
        ['ETL', 'talend/ (3 jobs)', 'Pandas + SimpleImputer', 'clients_ml_ready.csv (propre, 18 cols)'],
        ['Segmentation', 'ml/pipeline/run_clustering_v2.py', 'K-Means (k=6)', 'kmeans_model.pkl + scaler_v2.pkl'],
        ['Recommandation', 'ml/pipeline/recommendation.py', 'Cosine Similarity + règles', 'Top-5 produits avec scores [0-1]'],
        ['Crédit PME', 'ml/credits/train_model.py', 'RandomForest (100 arbres)', 'credit_rf_model.pkl (classif. supervisée)'],
    ]
    story.append(tbl(overview, [2.5*cm, 5.5*cm, 4.5*cm, 4.5*cm], PUR))
    story.append(PageBreak())

    # ─── 2. STRUCTURE ─────────────────────────────────────────────────────────
    story += [hr(), Paragraph('2. Structure du répertoire ml/', s['h1'])]
    story.append(code_b([
        'ml/',
        '├── data/',
        '│   ├── generate_synthetic.py        # Génère 550 profils clients (5 types)',
        '│   └── processed/',
        '│       ├── clients_synthetiques.csv  # Données brutes (555 lignes + bruit)',
        '│       ├── clients_ingeres.csv       # Après validation schéma (ETL Job 1)',
        '│       ├── clients_nettoyes.csv      # Après nettoyage (ETL Job 2)',
        '│       ├── clients_ml_ready.csv      # Prêt pour ML — 550 lignes × 18 cols',
        '│       ├── clients_rejetes.csv       # Lignes rejetées (5 enregistrements)',
        '│       └── clients_stats.json        # Statistiques descriptives',
        '│',
        '├── pipeline/',
        '│   ├── preprocessing.py             # V1 : 3 features (age_log, revenus_log, nb_enfants)',
        '│   ├── preprocessing_v2.py          # V2 : 8 features pondérées + option PCA',
        '│   ├── segmentation.py              # Wrapper K-Means + assignation de cluster',
        '│   ├── run_clustering.py            # Phase 3 V1 — silhouette 0.18',
        '│   ├── run_clustering_v2.py         # Phase 3 V2 — silhouette 0.33 ✓',
        '│   ├── tune_clustering.py           # Hyperparameter tuning (k, PCA variants)',
        '│   ├── tune_features.py             # Optimisation des features par importance',
        '│   ├── business_rules.py            # Affinités segment-produit + règles éligibilité',
        '│   ├── recommendation.py            # Moteur complet : segment → filtre → score → rank',
        '│   ├── scoring.py                   # ProductScorer — similarité cosinus (10-dim)',
        '│   ├── evaluation.py                # Silhouette, Davies-Bouldin, Inertie',
        '│   ├── verify_models.py             # Validation Phase 3',
        '│   └── verify_recommendation.py     # Validation Phase 4',
        '│',
        '├── models/',
        '│   ├── kmeans_model.pkl             # Modèle K-Means entraîné (k=6)',
        '│   ├── gmm_model.pkl                # GMM (alternative, non utilisée en prod)',
        '│   ├── scaler.pkl                   # StandardScaler V1',
        '│   ├── scaler_v2.pkl                # StandardScaler V2 (8 features pondérées)',
        '│   ├── segment_labels.json          # Descriptions des 6 segments business',
        '│   ├── evaluation_report.json       # Métriques Phase 3',
        '│   ├── clustering_comparison.json   # K-Means vs GMM vs Hiérarchique',
        '│   └── recommendation_artifacts/',
        '│       ├── business_rules_snapshot.json  # Affinités segment-produit',
        '│       ├── scoring_config.json            # Poids de scoring',
        '│       └── engine_metadata.json           # Version 1.0.0, top_n=5',
        '│',
        '├── credits/',
        '│   ├── train_model.py               # Entraînement RandomForest crédit',
        '│   ├── predict.py                   # Prédiction offres crédit PME',
        '│   ├── retrain_trigger.py           # Déclenchement async réentraînement',
        '│   └── models/',
        '│       ├── credit_rf_model.pkl      # RandomForest entraîné',
        '│       ├── credit_encoders.pkl      # LabelEncoder + MinMaxScaler',
        '│       └── last_retrain.json        # Horodatage dernier entraînement',
        '│',
        '├── notebooks/',
        '│   ├── 01_eda.ipynb                 # Analyse exploratoire (550 clients)',
        '│   ├── 02_clustering.ipynb          # Validation K-Means + visualisations',
        '│   └── 03_recommendation.ipynb      # Prototype moteur de recommandation',
        '│',
        '└── run_evaluation.py               # Runner standalone Phase 4 (métriques)',
    ], s))
    story.append(PageBreak())

    # ─── 3. DONNÉES SYNTHÉTIQUES ──────────────────────────────────────────────
    story += [hr(), Paragraph('3. Génération des données synthétiques', s['h1'])]
    story.append(Paragraph(
        '<code>generate_synthetic.py</code> crée <b>550 profils clients</b> représentatifs '
        'de la clientèle bancaire algérienne avec des distributions réalistes et des '
        'corrélations cohérentes entre les variables.', s['body']))
    story.append(sp(0.2))
    profiles = [
        ['Type de profil', 'Poids', 'Âge', 'Situation pro', 'Revenus (DZD/mois)'],
        ['jeune_actif', '30%', '25–40 ans', 'employed / self_employed', '45 000 – 150 000'],
        ['famille', '35%', '32–55 ans', 'employed (marié(e), 1-4 enfants)', '60 000 – 250 000'],
        ['senior', '15%', '52–72 ans', 'retired / employed', '50 000 – 180 000'],
        ['etudiant', '10%', '18–26 ans', 'student', '15 000 – 35 000'],
        ['independant', '10%', '28–55 ans', 'self_employed', '70 000 – 400 000'],
    ]
    story.append(tbl(profiles, [4*cm, 2*cm, 3*cm, 4.5*cm, 3.5*cm], PUR))
    story.append(sp(0.25))

    story.append(Paragraph('Features générées (18 colonnes)', s['h2']))
    features = [
        ['Feature', 'Type', 'Description'],
        ['id', 'int', 'Identifiant unique'],
        ['age', 'int', 'Âge (corrélé au type de profil)'],
        ['date_naissance', 'str', 'Date ISO déduite de l\'âge'],
        ['situation_familiale', 'cat', 'single | married | divorced | widowed'],
        ['situation_pro', 'cat', 'employed | self_employed | unemployed | retired | student'],
        ['revenus_net', 'float', 'Revenus nets mensuels (DZD) — distribution log-normale'],
        ['nb_enfants', 'int', 'Nombre d\'enfants (corrélé à l\'âge et situation familiale)'],
        ['charges_mensuelles', 'float', '40-70% des revenus selon profil'],
        ['capacite_epargne', 'float', 'Différence revenus - charges (≥ 0)'],
        ['tolerance_risque', 'cat', 'low | medium | high (corrélé à l\'âge et revenus)'],
        ['score_credit', 'float', 'Score 300-900 (distribution normale, μ=419)'],
        ['produits_detenus', 'JSON', 'Liste de 18 produits possibles (0-5 détenus)'],
        ['projets', 'JSON', 'Liste de 7 projets possibles (1-3 projets)'],
        ['priorites', 'JSON', 'Liste de 6 priorités (1-3 choisies)'],
        ['profile_type', 'cat', 'Type de profil synthétique (label)'],
        ['taux_epargne*', 'float', 'Calculé : capacite_epargne / revenus_net'],
        ['ratio_charges*', 'float', 'Calculé : charges_mensuelles / revenus_net'],
        ['nb_produits_detenus*', 'int', 'Calculé : len(produits_detenus)'],
    ]
    story.append(tbl(features, [4.5*cm, 1.5*cm, 11*cm]))
    story.append(Paragraph(
        '* Colonnes dérivées ajoutées lors de l\'étape ETL (Job 2 — Cleaning)', s['note']))
    story.append(sp(0.2))
    story.append(Paragraph('Bruit intentionnel pour tester l\'ETL', s['h2']))
    story.append(blt('3% de valeurs manquantes (nulls) sur les colonnes numériques', s))
    story.append(blt('5 doublons intentionnels (même profil, id différent)', s))
    story.append(blt('Quelques âges hors-limites (< 18 ou > 100) pour tester la validation', s))
    story.append(PageBreak())

    # ─── 4. PREPROCESSING ─────────────────────────────────────────────────────
    story += [hr(), Paragraph('4. Prétraitement des données (preprocessing)', s['h1'])]

    story.append(Paragraph('4.1 Preprocessing V1 — 3 features', s['h2']))
    story.append(Paragraph(
        'Version initiale utilisant seulement 3 features numériques. '
        'Silhouette obtenue : <b>0.18</b> (insuffisant).', s['body']))
    story.append(code_b([
        '# preprocessing.py — Pipeline V1',
        'features_utilisées = ["age", "revenus_net", "nb_enfants"]',
        '',
        '# Transformation log pour corriger la distribution asymétrique',
        'df["age_log"]     = np.log1p(df["age"])',
        'df["revenus_log"] = np.log1p(df["revenus_net"])',
        '',
        '# Encodage ordinal des catégorielles',
        'OrdinalEncoder → [tolerance_risque, situation_familiale, situation_pro]',
        '',
        '# Normalisation finale',
        'X_scaled = StandardScaler().fit_transform(X)',
        '# Résultat : matrice 550 × 3  → Silhouette = 0.18',
    ], s))
    story.append(sp(0.3))

    story.append(Paragraph('4.2 Preprocessing V2 — 8 features pondérées + PCA', s['h2']))
    story.append(Paragraph(
        'Version améliorée avec 8 features pondérées et option PCA. '
        'Silhouette obtenue : <b>0.33</b> (+83% vs V1). Version utilisée en production.', s['body']))
    story.append(code_b([
        '# preprocessing_v2.py — Pondération des features',
        'FEATURE_WEIGHTS = {',
        '    "age_log":               1.5,   # Très discriminant entre profils',
        '    "revenus_log":           1.5,   # Très discriminant',
        '    "nb_enfants":            1.3,   # Corrélé aux besoins familiaux',
        '    "situation_pro_enc":     1.4,   # Statut professionnel important',
        '    "taux_epargne":          1.2,   # Capacité financière',
        '    "situation_familiale_enc": 1.0, # Situation familiale',
        '    "tolerance_risque_enc":  1.0,   # Appétit au risque',
        '    "nb_produits_detenus":   0.8,   # Maturité bancaire (moins important)',
        '}',
        '',
        '# Application : X_weighted = X_scaled * sqrt(weight)',
        'for feat, w in FEATURE_WEIGHTS.items():',
        '    X_weighted[:, i] *= np.sqrt(w)',
        '',
        '# Option PCA (n_components=5) — capture 95% de la variance',
        'if use_pca:',
        '    pca = PCA(n_components=5)',
        '    X_final = pca.fit_transform(X_weighted)  # 550 × 5',
        'else:',
        '    X_final = X_weighted  # 550 × 8',
    ], s))
    story.append(PageBreak())

    # ─── 5. SEGMENTATION ──────────────────────────────────────────────────────
    story += [hr(), Paragraph('5. Segmentation — Clustering K-Means', s['h1'])]

    story.append(Paragraph('5.1 Sélection de k et métriques', s['h2']))
    story.append(Paragraph(
        'La valeur optimale de k a été déterminée par combinaison de la méthode '
        'du coude (Elbow) et du score de Silhouette sur k ∈ {2, 3, 4, 5, 6, 7, 8, 9, 10}.', s['body']))
    story.append(sp(0.15))
    k_data = [
        ['k', 'Silhouette', 'Davies-Bouldin', 'Inertie', 'Sélectionné'],
        ['3', '0.28', '1.42', '9820', 'Non'],
        ['4', '0.31', '1.21', '8750', 'Non'],
        ['5', '0.32', '1.12', '7890', 'Non'],
        ['6', '0.33', '1.05', '7107', 'OUI ✓'],
        ['7', '0.31', '1.18', '6540', 'Non'],
        ['8', '0.29', '1.31', '6120', 'Non'],
    ]
    t = Table(k_data, colWidths=[1.5*cm, 3.5*cm, 4*cm, 3.5*cm, 4.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),PUR), ('TEXTCOLOR',(0,0),(-1,0),WHITE),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'), ('FONTSIZE',(0,0),(-1,0),8),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,GRAY_BG]),
        ('FONTNAME',(0,1),(-1,-1),'Helvetica'), ('FONTSIZE',(0,1),(-1,-1),8),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'), ('GRID',(0,0),(-1,-1),0.4,GRAY_B),
        ('TOPPADDING',(0,0),(-1,-1),4), ('BOTTOMPADDING',(0,0),(-1,-1),4),
        ('LEFTPADDING',(0,0),(-1,-1),6), ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('BACKGROUND',(0,4),(-1,4),colors.HexColor('#dcfce7')),
        ('FONTNAME',(0,4),(-1,4),'Helvetica-Bold'),
        ('TEXTCOLOR',(4,4),(4,4),GREEN),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(Paragraph('5.2 Comparaison des algorithmes (k=6)', s['h2']))
    algo = [
        ['Algorithme', 'Silhouette', 'Davies-Bouldin', 'Remarques'],
        ['K-Means', '0.3300', '1.0543', 'Meilleur compromis — sélectionné ✓'],
        ['GMM (Gaussian Mixture)', '0.2841', '1.4782', 'Flexible mais moins séparé'],
        ['Hiérarchique (Ward)', '0.2756', '1.6234', 'Lent sur 550 clients, moins performant'],
    ]
    story.append(tbl(algo, [4*cm, 3.5*cm, 4*cm, 5.5*cm], PUR))
    story.append(sp(0.3))

    story.append(Paragraph('5.3 Les 6 segments identifiés', s['h2']))
    segments = [
        ['ID', 'Label', 'Âge moyen', 'Revenus', 'Enfants', 'Taille', '%'],
        ['0', 'Famille Prudente', '36 ans', '99 000 DZD', '2.25', '89', '16.2%'],
        ['1', 'Étudiant / Débutant', '22 ans', '26 000 DZD', '0.00', '53', '9.6%'],
        ['2', 'Jeune Actif Ambitieux', '33 ans', '102 000 DZD', '0.47', '152', '27.6%'],
        ['3', 'Senior Retraité', '57 ans', '125 000 DZD', '3.52', '202', '36.7%'],
        ['4', 'Investisseur Aisé', '41 ans', '232 000 DZD', '2.14', '31', '5.6%'],
        ['5', 'Cadre Établi', '56 ans', '121 000 DZD', '1.30', '23', '4.2%'],
    ]
    t = Table(segments, colWidths=[1.2*cm, 4.8*cm, 2.5*cm, 4*cm, 2.5*cm, 1.8*cm, 2.2*cm])
    seg_colors = [PUR_L, colors.HexColor('#fef9c3'), colors.HexColor('#dbeafe'),
                  colors.HexColor('#dcfce7'), colors.HexColor('#fee2e2'), colors.HexColor('#f3e8ff')]
    style = [
        ('BACKGROUND',(0,0),(-1,0),PUR), ('TEXTCOLOR',(0,0),(-1,0),WHITE),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'), ('FONTSIZE',(0,0),(-1,0),8),
        ('FONTNAME',(0,1),(-1,-1),'Helvetica'), ('FONTSIZE',(0,1),(-1,-1),7.8),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'), ('GRID',(0,0),(-1,-1),0.4,GRAY_B),
        ('TOPPADDING',(0,0),(-1,-1),4), ('BOTTOMPADDING',(0,0),(-1,-1),4),
        ('LEFTPADDING',(0,0),(-1,-1),6), ('ALIGN',(0,0),(0,-1),'CENTER'),
        ('FONTNAME',(0,1),(0,-1),'Helvetica-Bold'),
    ]
    for i, c in enumerate(seg_colors):
        style.append(('BACKGROUND',(0,i+1),(-1,i+1),c))
    t.setStyle(TableStyle(style))
    story.append(t)
    story.append(PageBreak())

    # ─── 6. RECOMMANDATION ────────────────────────────────────────────────────
    story += [hr(), Paragraph('6. Moteur de recommandation (Phase 4)', s['h1'])]

    story.append(Paragraph('6.1 Architecture du pipeline recommendation.py', s['h2']))
    story.append(code_b([
        '# recommendation.py — Pipeline complet',
        '',
        'class RecommendationEngine:',
        '    def recommend(self, client_dict: dict) -> list[dict]:',
        '        # 1. SEGMENTATION : assigne le cluster K-Means',
        '        segment_id = self.segmenter.predict(client_dict)',
        '        segment_label = self.segment_labels[segment_id]',
        '',
        '        # 2. FILTRAGE : produits éligibles par affinité + règles',
        '        candidate_ids = SEGMENT_PRODUCT_AFFINITY[segment_id]',
        '        eligible = [p for p in products',
        '                    if p.id in candidate_ids',
        '                    and check_eligibility(client_dict, p)]',
        '',
        '        # 3. SCORING : similarité cosinus (10 dimensions)',
        '        scores = self.scorer.score_all_products(client_dict, eligible)',
        '',
        '        # 4. CLASSEMENT : top-5 par score décroissant',
        '        ranked = sorted(scores, key=lambda x: x["score"], reverse=True)[:5]',
        '',
        '        # 5. JUSTIFICATION : texte explicatif par type de produit',
        '        for rec in ranked:',
        '            rec["justification"] = self.generate_justification(client_dict, rec)',
        '            rec["segment_label"] = segment_label',
        '',
        '        return ranked  # Liste de 5 dicts {product_id, score, justification, segment_label}',
    ], s))
    story.append(sp(0.3))

    story.append(Paragraph('6.2 Scoring par similarité cosinus (scoring.py)', s['h2']))
    story.append(code_b([
        '# scoring.py — Vecteur client 10-dimensionnel',
        'def build_client_vector(client: dict) -> np.ndarray:',
        '    return np.array([',
        '        normalize(client["age"], 18, 80),          # [0-1]',
        '        normalize(client["revenus_net"], 0, 500000),',
        '        normalize(client["capacite_epargne"], 0, 100000),',
        '        client.get("taux_epargne", 0),',
        '        normalize(client.get("score_credit", 500), 300, 900),',
        '        {"low":0.33,"medium":0.66,"high":1.0}[client["tolerance_risque"]],',
        '        1.0 if client["situation_pro"] == "employed" else 0.0,',
        '        1.0 if client["situation_pro"] == "self_employed" else 0.0,',
        '        1.0 if client["age"] > 55 else 0.0,',
        '        1.0 if client["age"] < 30 else 0.0,',
        '    ])',
        '',
        '# Score final : 60% cosinus + 40% bonus segment',
        'final_score = 0.6 * cosine_sim + 0.4 * segment_bonus',
        'final_score = np.clip(final_score, 0, 1)  # → [0.0 à 1.0]',
    ], s))
    story.append(sp(0.3))

    story.append(Paragraph('6.3 Affinités segment → produits (business_rules.py)', s['h2']))
    affinity = [
        ['Segment', 'IDs Produits recommandés', 'Nb'],
        ['0 — Famille Prudente', '1, 2, 7, 8, 16, 17, 18', '7'],
        ['1 — Étudiant / Débutant', '1, 6, 15', '3'],
        ['2 — Jeune Actif Ambitieux', '1, 2, 4, 5, 9, 11, 14, 16', '8'],
        ['3 — Senior Retraité', '1, 3, 7, 12, 13, 18', '6'],
        ['4 — Investisseur Aisé', '4, 9, 10, 11, 14, 19, 20', '7'],
        ['5 — Cadre Établi', '1, 3, 7, 11, 12, 16, 18', '7'],
    ]
    story.append(tbl(affinity, [4.5*cm, 8*cm, 1.5*cm]))
    story.append(sp(0.2))
    story.append(Paragraph('Règles d\'éligibilité dures (check_eligibility)', s['h2']))
    elig = [
        ['Tag produit (cible_profil)', 'Condition client requise'],
        ['age_18_25', 'client["age"] entre 18 et 25'],
        ['age_25_55', 'client["age"] entre 25 et 55'],
        ['age_55_plus', 'client["age"] > 55'],
        ['risk_low', 'tolerance_risque == "low"'],
        ['risk_high', 'tolerance_risque == "high"'],
        ['revenus_medium', '40 000 ≤ revenus_net ≤ 80 000 DZD'],
        ['revenus_high', 'revenus_net > 80 000 DZD'],
        ['revenus_very_high', 'revenus_net > 150 000 DZD'],
        ['employed', 'situation_pro == "employed"'],
        ['student', 'situation_pro == "student"'],
        ['senior', 'situation_pro == "retired" OR age > 55'],
        ['married', 'situation_familiale == "married"'],
        ['capacite_epargne_high', 'capacite_epargne > 15 000 DZD'],
        ['projet_immobilier', '"achat_immobilier" in projets'],
    ]
    story.append(tbl(elig, [5*cm, 12*cm]))
    story.append(PageBreak())

    # ─── 7. MODULE CRÉDIT ─────────────────────────────────────────────────────
    story += [hr(), Paragraph('7. Module Crédit PME — RandomForest', s['h1'])]
    story.append(Paragraph(
        'Un module de scoring crédit distinct utilise un <b>RandomForestClassifier</b> '
        'pour prédire les offres adaptées aux PME. Il est adaptatif : '
        'règles métier en phase de démarrage, ML automatiquement à partir de 20 dossiers.', s['body']))
    story.append(sp(0.2))

    story.append(Paragraph('7.1 Entraînement — train_model.py', s['h2']))
    story.append(code_b([
        '# Algorithme : RandomForestClassifier',
        'rf = RandomForestClassifier(',
        '    n_estimators=100,',
        '    class_weight="balanced",  # compense le déséquilibre approved/rejected',
        '    random_state=42',
        ')',
        '',
        '# 14 features d\'entraînement :',
        '# Encodées  : sector_id, primary_need, target_need  (LabelEncoder)',
        '# Normalisées : annual_revenue, employee_count,     (MinMaxScaler)',
        '#               min/max_amount',
        '# Brutes    : company_age_years, interest_rate,',
        '#             min/max_duration_months',
        '# Binaires  : sector_match, need_match,',
        '#             revenue_in_range, age_eligible',
        '',
        '# Évaluation : cross-validation ROC AUC + Accuracy',
        '# Output : credit_rf_model.pkl + credit_encoders.pkl',
    ], s))
    story.append(sp(0.2))

    story.append(Paragraph('7.2 Prédiction — predict.py', s['h2']))
    story.append(code_b([
        '# Entrée : profil entreprise + liste d\'offres disponibles',
        'def get_recommended_offers(company_profile: dict,',
        '                           offers: list[CreditOffer]) -> list[dict]:',
        '    ...',
        '    # Score pour chaque offre : probabilité ML [0-1]',
        '    # → normalisé en score [0-100]',
        '    # → badge : "Idéal pour vous" | "Recommandé" | "Disponible" | "Offre générale"',
        '    # → compatibility_reason : texte explicatif',
        '',
        '# Chargement paresseux (singleton) : modèle en cache mémoire',
        '# Rechargement automatique si invalidate_cache() appelé',
    ], s))
    story.append(sp(0.2))

    story.append(Paragraph('7.3 Réentraînement adaptatif — retrain_trigger.py', s['h2']))
    adapt = [
        ['Phase', 'Condition', 'Mécanisme'],
        ['Démarrage (< 20 dossiers)', 'Pas assez de données', 'Règles métier : secteur, besoin, ancienneté'],
        ['ML actif (≥ 20 dossiers)', 'Modèle .pkl disponible', 'predict.get_recommended_offers() — RandomForest'],
        ['Réentraînement', '+10 nouveaux dossiers depuis dernier entraînement', 'Thread daemon (non bloquant) — fire-and-forget'],
    ]
    story.append(tbl(adapt, [4.5*cm, 6*cm, 6.5*cm], ORANGE))
    story.append(PageBreak())

    # ─── 8. ÉVALUATION ────────────────────────────────────────────────────────
    story += [hr(), Paragraph('8. Évaluation des modèles', s['h1'])]
    story.append(Paragraph('Métriques Phase 3 — Clustering', s['h2']))
    phase3 = [
        ['Métrique', 'Valeur', 'Seuil cible', 'Statut'],
        ['Silhouette Score (global)', '0.3300', '> 0.30', 'OK ✓'],
        ['Davies-Bouldin Index', '1.0543', '< 1.5', 'OK ✓'],
        ['Inertie', '7107.26', 'Minimum relatif', 'OK ✓'],
        ['Silhouette min par cluster', '0.11 (cluster 0)', '> 0.05', 'OK ✓'],
        ['Amélioration vs V1', '+83%', 'positif', 'OK ✓'],
    ]
    story.append(tbl(phase3, [6*cm, 3.5*cm, 3.5*cm, 4*cm], GREEN))
    story.append(sp(0.25))

    story.append(Paragraph('Métriques Phase 4 — Recommandation (run_evaluation.py)', s['h2']))
    phase4 = [
        ['Métrique', 'Valeur', 'Seuil cible', 'Statut'],
        ['Coverage@5 (% catalogue recommandé)', '95.0%', '≥ 80%', 'OK ✓'],
        ['Avg Top-1 Score', '0.8861', '≥ 0.60', 'OK ✓'],
        ['Avg Response Time', '9.74 ms', '< 100 ms', 'OK ✓'],
        ['Precision@5 (vs affinité segment)', '47.71%', '≥ 60%', 'À améliorer ⚠'],
        ['Avg Diversity Top-5', '1.64 types', '≥ 2.0', 'À améliorer ⚠'],
        ['Amélioration vs baseline (random)', '+90.84%', 'positif', 'OK ✓'],
    ]
    story.append(tbl(phase4, [7*cm, 3*cm, 3*cm, 4*cm], PUR))
    story.append(PageBreak())

    # ─── 9. NOTEBOOKS ─────────────────────────────────────────────────────────
    story += [hr(), Paragraph('9. Notebooks d\'exploration', s['h1'])]
    notebooks = [
        ['Notebook', 'Contenu'],
        ['01_eda.ipynb', 'EDA complète : 550 clients, distributions (âge μ=41.2, revenus μ=127k), '
         'corrélations (revenus↔épargne=0.82, âge↔enfants=0.71), top projets/produits'],
        ['02_clustering.ipynb', 'Prototype K-Means : scatter PCA 2D, courbe du coude, '
         'diagrammes Silhouette, radar charts par cluster, analyse des centroïdes'],
        ['03_recommendation.ipynb', 'Prototype moteur : 50 clients test + 4 cas limites '
         '(étudiant, senior fortuné, entrepreneur), validation scores [0,1], '
         'vérification justifications non-nulles'],
    ]
    story.append(tbl(notebooks, [4*cm, 13*cm]))
    story.append(PageBreak())

    # ─── 10. INTÉGRATION DJANGO ───────────────────────────────────────────────
    story += [hr(), Paragraph('10. Intégration avec le backend Django', s['h1'])]
    story.append(code_b([
        '# apps/recommendations/services.py',
        'from ml.pipeline.recommendation import RecommendationEngine',
        '',
        'class RecommendationService:',
        '    _engine = None  # Pattern Singleton',
        '',
        '    @classmethod',
        '    def get_engine(cls):',
        '        if cls._engine is None:',
        '            cls._engine = RecommendationEngine()',
        '            cls._engine.load_models()  # charge .pkl une seule fois',
        '        return cls._engine',
        '',
        '    @classmethod',
        '    def generate(cls, client) -> list:',
        '        engine = cls.get_engine()',
        '        client_dict = cls.build_client_dict(client)  # ORM → dict',
        '        return engine.recommend(client_dict)          # Top-5',
        '',
        '# apps/credits/views.py (logique ML crédit)',
        'from ml.credits.predict import get_recommended_offers',
        'from ml.credits.retrain_trigger import retrain_if_needed',
        '',
        'if CreditApplication.objects.count() >= 20 and model_exists():',
        '    offers = get_recommended_offers(company_profile, all_offers)',
        'else:',
        '    offers = rule_based_filter(company_profile, all_offers)',
        '',
        'retrain_if_needed()  # Fire-and-forget en arrière-plan',
    ], s))
    story.append(sp(0.3))

    story.append(Paragraph('11. Artefacts ML sauvegardés', s['h1']))
    artifacts = [
        ['Fichier', 'Contenu', 'Utilisé par'],
        ['kmeans_model.pkl', 'Modèle K-Means (k=6) sérialisé avec joblib', 'recommendation.py (segmentation)'],
        ['scaler_v2.pkl', 'StandardScaler V2 (8 features pondérées) ajusté sur 550 clients', 'preprocessing_v2.py'],
        ['segment_labels.json', '6 définitions métier des segments (label + description)', 'recommendation.py'],
        ['business_rules_snapshot.json', 'Affinités segment→produit + règles d\'éligibilité', 'business_rules.py'],
        ['scoring_config.json', 'Poids cosinus (0.6) et segment_bonus (0.4)', 'scoring.py'],
        ['evaluation_report.json', 'Métriques Phase 3 : silhouette, DB, inertie par cluster', 'Monitoring'],
        ['recommendation_evaluation.json', 'Métriques Phase 4 : coverage, precision@5, latence', 'Monitoring'],
        ['credit_rf_model.pkl', 'RandomForestClassifier entraîné sur dossiers crédit', 'predict.py'],
        ['credit_encoders.pkl', 'LabelEncoder + MinMaxScaler pour features crédit', 'predict.py + train.py'],
        ['last_retrain.json', 'Timestamp dernier entraînement + nb dossiers à ce moment', 'retrain_trigger.py'],
    ]
    story.append(tbl(artifacts, [5*cm, 7*cm, 5*cm]))

    # Fin
    story.append(PageBreak())
    story.append(Spacer(1, 4*cm))
    story.append(HRFlowable(width='100%', thickness=2, color=PUR, spaceAfter=20))
    story.append(Paragraph('FIN — Documentation ML & IA BankReco', ParagraphStyle('end',
        fontSize=18, fontName='Helvetica-Bold', textColor=PUR, alignment=TA_CENTER, spaceAfter=12)))
    story.append(Paragraph(f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}',
        ParagraphStyle('d', fontSize=9, fontName='Helvetica', textColor=GRAY_T, alignment=TA_CENTER)))
    story.append(HRFlowable(width='100%', thickness=2, color=PUR, spaceBefore=20))
    return story

def generate():
    out = r'E:\VFYassin\bankReco\Documentation_Technique_ML_BankReco.pdf'
    s = st()
    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=1.8*cm, bottomMargin=1.4*cm,
        title='BankReco — Documentation Technique ML', author='Atallah Yacine')
    cf = Frame(0,0,PAGE_W,PAGE_H, leftPadding=MARGIN, rightPadding=MARGIN, topPadding=0, bottomPadding=1*cm)
    nf = Frame(MARGIN,1.2*cm,PAGE_W-2*MARGIN,PAGE_H-3.2*cm, leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id='cover', frames=[cf], onPage=draw_cf),
        PageTemplate(id='content', frames=[nf], onPage=draw_hf),
    ])
    story = cover(s)
    story.append(NextPageTemplate('content'))
    story += toc(s)
    story += content(s)
    doc.build(story)
    return out

if __name__ == '__main__':
    print('Génération PDF ML...')
    p = generate()
    print(f'OK: {p}')
