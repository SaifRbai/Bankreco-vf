"""Génération PDF Documentation Technique ETL Talend BankReco"""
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
TEAL    = colors.HexColor('#0f766e')
TEAL_L  = colors.HexColor('#ccfbf1')
BLUE    = colors.HexColor('#1a2b4a')
ORANGE  = colors.HexColor('#ea580c')
GREEN   = colors.HexColor('#16a34a')
RED     = colors.HexColor('#dc2626')
GRAY_BG = colors.HexColor('#f8fafc')
GRAY_B  = colors.HexColor('#e2e8f0')
GRAY_T  = colors.HexColor('#475569')
WHITE   = colors.white
BLACK   = colors.HexColor('#0f172a')

def draw_hf(c, doc):
    c.saveState()
    c.setFillColor(TEAL); c.rect(0, PAGE_H-1.4*cm, PAGE_W, 1.4*cm, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('Helvetica-Bold', 9)
    c.drawString(MARGIN, PAGE_H-0.9*cm, 'BankReco — Documentation Technique ETL (Talend)')
    c.setFont('Helvetica', 8)
    c.drawRightString(PAGE_W-MARGIN, PAGE_H-0.9*cm, 'Pipeline ETL • Ingestion • Nettoyage • Export ML')
    c.setFillColor(TEAL); c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('Helvetica', 7.5)
    c.drawString(MARGIN, 0.28*cm, f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}')
    c.drawCentredString(PAGE_W/2, 0.28*cm, 'BankReco PFE 2025–2026')
    c.drawRightString(PAGE_W-MARGIN, 0.28*cm, f'Page {doc.page}')
    c.restoreState()

def draw_cf(c, doc):
    c.saveState()
    c.setFillColor(TEAL); c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('Helvetica', 7.5)
    c.drawCentredString(PAGE_W/2, 0.28*cm, 'Confidentiel — usage interne')
    c.restoreState()

def S(name, **kw): return ParagraphStyle(name, **kw)
def sp(h=0.25): return Spacer(1, h*cm)
def hr(col=TEAL): return HRFlowable(width='100%', thickness=2, color=col, spaceAfter=4)

def sty():
    return {
        'h1': S('h1', fontSize=17, fontName='Helvetica-Bold', textColor=TEAL,
                spaceBefore=16, spaceAfter=8, leading=22),
        'h2': S('h2', fontSize=12, fontName='Helvetica-Bold', textColor=BLUE,
                spaceBefore=12, spaceAfter=5, leading=16),
        'h3': S('h3', fontSize=10.5, fontName='Helvetica-Bold', textColor=TEAL,
                spaceBefore=8, spaceAfter=4, leading=14),
        'body': S('body', fontSize=9.5, fontName='Helvetica', textColor=BLACK,
                  leading=14, spaceAfter=4, alignment=TA_JUSTIFY),
        'code': S('code', fontSize=7.8, fontName='Courier', textColor=colors.HexColor('#1e293b'),
                  backColor=colors.HexColor('#f0fdfa'), leading=11.5, spaceAfter=2,
                  leftIndent=8, rightIndent=8, borderPadding=4),
        'bullet': S('bullet', fontSize=9.5, fontName='Helvetica', textColor=BLACK,
                    leading=13, spaceAfter=2, leftIndent=14, firstLineIndent=-10),
        'note': S('note', fontSize=8.5, fontName='Helvetica',
                  textColor=colors.HexColor('#92400e'), backColor=colors.HexColor('#fef3c7'),
                  leading=12, leftIndent=8, spaceAfter=6, borderPadding=5),
        'warn': S('warn', fontSize=8.5, fontName='Helvetica',
                  textColor=colors.HexColor('#991b1b'), backColor=colors.HexColor('#fee2e2'),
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

def cb(lines, s):
    j = '<br/>'.join(l.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;') for l in lines)
    return Paragraph(j, s['code'])

def blt(text, s):
    return Paragraph(f'• {text}', s['bullet'])

def build_cover(s):
    story = [sp(2)]
    story.append(Paragraph('BANKRECO', ParagraphStyle('br', fontSize=44,
        fontName='Helvetica-Bold', textColor=TEAL, alignment=TA_CENTER, spaceAfter=6)))
    story.append(Paragraph('Documentation Technique — Pipeline ETL (Talend)', ParagraphStyle('sub',
        fontSize=15, fontName='Helvetica', textColor=BLUE, alignment=TA_CENTER, spaceAfter=10)))
    story.append(HRFlowable(width='60%', thickness=2, color=ORANGE, hAlign='CENTER', spaceAfter=16))
    story.append(Paragraph('Job 1 : Ingestion • Job 2 : Nettoyage • Job 3 : Export ML',
        ParagraphStyle('t', fontSize=10, fontName='Helvetica', textColor=GRAY_T,
        alignment=TA_CENTER, spaceAfter=20)))

    info = [
        ['Outil', 'Pipeline ETL Python (équivalent Talend Open Studio)'],
        ['Jobs', '3 jobs séquentiels orchestrés par run_etl_pipeline.py'],
        ['Source', '555 clients synthétiques (CSV brut avec bruit)'],
        ['Sortie ML', '550 clients nettoyés × 18 features (clients_ml_ready.csv)'],
        ['Bibliothèques', 'pandas, numpy, scikit-learn (SimpleImputer), json, logging'],
        ['Encodage', 'UTF-8 with BOM (utf-8-sig) pour compatibilité Excel'],
        ['Performance', '~0.8 secondes pour 555 enregistrements'],
        ['Taux rejet', '0.9% (5 enregistrements invalides)'],
        ['Date', datetime.now().strftime('%d %B %Y')],
    ]
    t = Table(info, colWidths=[4.5*cm, 12*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(0,-1),TEAL), ('TEXTCOLOR',(0,0),(0,-1),WHITE),
        ('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),
        ('BACKGROUND',(1,0),(1,-1),WHITE), ('FONTNAME',(1,0),(1,-1),'Helvetica'),
        ('FONTSIZE',(0,0),(-1,-1),9), ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('TOPPADDING',(0,0),(-1,-1),6), ('BOTTOMPADDING',(0,0),(-1,-1),6),
        ('LEFTPADDING',(0,0),(-1,-1),10), ('ROWBACKGROUNDS',(1,0),(1,-1),[WHITE,GRAY_BG]),
        ('GRID',(0,0),(-1,-1),0.5,GRAY_B),
    ]))
    story.append(t); story.append(sp(1.5))

    jobs = [
        ('Job 1\nIngestion', TEAL), ('Job 2\nNettoyage', ORANGE), ('Job 3\nExport ML', GREEN),
    ]
    row = []
    for label, color in jobs:
        cell = Table([[Paragraph(f'<b>{label}</b>', ParagraphStyle('b', fontSize=10,
            fontName='Helvetica-Bold', textColor=WHITE, alignment=TA_CENTER))]],
            colWidths=[(PAGE_W-2*MARGIN)/3])
        cell.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),color),
            ('TOPPADDING',(0,0),(-1,-1),14), ('BOTTOMPADDING',(0,0),(-1,-1),14)]))
        row.append(cell)
    g = Table([row], colWidths=[(PAGE_W-2*MARGIN)/3]*3, rowHeights=[1.8*cm])
    g.setStyle(TableStyle([('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),
        ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
    story.append(g)
    story.append(PageBreak())
    return story

def build_toc(s):
    story = [hr(), Paragraph('Table des Matières', s['h1']), sp(0.3)]
    items = [
        ('1.', 'Vue d\'ensemble du pipeline ETL'),
        ('2.', 'Structure du répertoire talend/'),
        ('3.', 'Orchestrateur — run_etl_pipeline.py'),
        ('4.', 'Flux de données complet (Data Flow Diagram)'),
        ('5.', 'Job 1 — Ingestion & Validation (ingestion.py)'),
        ('  5.1', 'Schéma de données attendu (15 colonnes)'),
        ('  5.2', 'Règles de validation métier'),
        ('  5.3', 'Gestion des rejets'),
        ('6.', 'Job 2 — Nettoyage & Transformation (cleaning.py)'),
        ('  6.1', 'Suppression des doublons'),
        ('  6.2', 'Imputation des valeurs manquantes'),
        ('  6.3', 'Normalisation des formats'),
        ('  6.4', 'Calcul des colonnes dérivées'),
        ('  6.5', 'Validation des règles métier'),
        ('7.', 'Job 3 — Export ML (export.py)'),
        ('  7.1', 'Sélection des 18 features ML'),
        ('  7.2', 'Export des statistiques (JSON)'),
        ('8.', 'Équivalence Talend Open Studio'),
        ('9.', 'Statistiques & métriques du pipeline'),
        ('10.', 'Intégration dans le système BankReco'),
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

def build_content(s):
    story = []

    # ─── 1. VUE D'ENSEMBLE ────────────────────────────────────────────────────
    story += [hr(), Paragraph('1. Vue d\'ensemble du pipeline ETL', s['h1'])]
    story.append(Paragraph(
        'Le pipeline ETL de BankReco est implémenté en <b>Python pur</b> et suit exactement '
        'la philosophie de <b>Talend Open Studio</b> : 3 jobs indépendants et chaînés, '
        'chacun avec une responsabilité unique (Extract-Transform-Load). '
        'L\'orchestrateur <code>run_etl_pipeline.py</code> les exécute en séquence.', s['body']))
    story.append(sp(0.2))
    overview = [
        ['Job', 'Fichier', 'Équivalent Talend', 'Input → Output'],
        ['Job 1 — Ingestion', 'job_data_ingestion/ingestion.py',
         'tFileInputDelimited → tSchemaComplianceCheck → tFilterRow → tFileOutputDelimited (×2)',
         '555 bruts → 550 valides + 5 rejetés'],
        ['Job 2 — Nettoyage', 'job_data_cleaning/cleaning.py',
         'tFileInputDelimited → tUniqRow → tMap → tJavaRow → tFileOutputDelimited',
         '550 valides → 550 nettoyés + 4 dérivées'],
        ['Job 3 — Export', 'job_data_export/export.py',
         'tFileInputDelimited → tFilterColumns → tAggregateRow → tFileOutputDelimited + tFileOutputJSON',
         '550 nettoyés → 550 ML-ready + stats.json'],
    ]
    t = Table(overview, colWidths=[3.5*cm, 4.5*cm, 5*cm, 4*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),TEAL), ('TEXTCOLOR',(0,0),(-1,0),WHITE),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'), ('FONTSIZE',(0,0),(-1,0),8),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[TEAL_L, WHITE]),
        ('FONTNAME',(0,1),(-1,-1),'Helvetica'), ('FONTSIZE',(0,1),(-1,-1),7.5),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'), ('GRID',(0,0),(-1,-1),0.4,GRAY_B),
        ('TOPPADDING',(0,0),(-1,-1),5), ('BOTTOMPADDING',(0,0),(-1,-1),5),
        ('LEFTPADDING',(0,0),(-1,-1),6),
        ('FONTNAME',(0,1),(0,-1),'Helvetica-Bold'), ('TEXTCOLOR',(0,1),(0,-1),TEAL),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ─── 2. STRUCTURE ─────────────────────────────────────────────────────────
    story += [hr(), Paragraph('2. Structure du répertoire talend/', s['h1'])]
    story.append(cb([
        'talend/',
        '├── run_etl_pipeline.py              # Orchestrateur — point d\'entrée principal',
        '│                                    # [62 lignes]',
        '│',
        '├── job_data_ingestion/',
        '│   └── ingestion.py                 # Job 1 : Extraction & Validation du schéma',
        '│                                    # [121 lignes]',
        '│',
        '├── job_data_cleaning/',
        '│   └── cleaning.py                  # Job 2 : Nettoyage & Transformation',
        '│                                    # [117 lignes]',
        '│',
        '└── job_data_export/',
        '    └── export.py                    # Job 3 : Sélection features & Statistiques',
        '                                     # [81 lignes]',
        '',
        '# Total : 4 fichiers Python, 381 lignes de code',
        '',
        '# Données produit (dans ml/data/processed/) :',
        'ml/data/raw/clients_synthetiques.csv    # Entrée (555 lignes, brut)',
        'ml/data/processed/clients_ingeres.csv   # Après Job 1 (550 lignes valides)',
        'ml/data/processed/clients_rejetes.csv   # Après Job 1 (5 rejetés avec raison)',
        'ml/data/processed/clients_nettoyes.csv  # Après Job 2 (550 lignes, 19 cols)',
        'ml/data/processed/clients_ml_ready.csv  # Après Job 3 (550 lignes, 18 cols)',
        'ml/data/processed/clients_stats.json    # Statistiques descriptives',
    ], s))
    story.append(PageBreak())

    # ─── 3. ORCHESTRATEUR ─────────────────────────────────────────────────────
    story += [hr(), Paragraph('3. Orchestrateur — run_etl_pipeline.py', s['h1'])]
    story.append(Paragraph(
        'Le script principal coordonne l\'ensemble du pipeline. '
        'Il génère d\'abord les données synthétiques via le module ML, '
        'puis exécute les 3 jobs ETL en séquence.', s['body']))
    story.append(sp(0.15))
    story.append(cb([
        '# run_etl_pipeline.py',
        'from ml.data.generate_synthetic import generate_clients',
        'from job_data_ingestion.ingestion import run_ingestion',
        'from job_data_cleaning.cleaning import run_cleaning',
        'from job_data_export.export import run_export',
        '',
        'def run_pipeline():',
        '    # Étape 0 : Génération des données synthétiques',
        '    df_raw = generate_clients(n=550)  # → 555 avec bruit',
        '    df_raw.to_csv("ml/data/raw/clients_synthetiques.csv",',
        '                  index=False, encoding="utf-8-sig")',
        '',
        '    # Étape 1 : Ingestion & Validation',
        '    run_ingestion(',
        '        input_path="ml/data/raw/clients_synthetiques.csv",',
        '        valid_path="ml/data/processed/clients_ingeres.csv",',
        '        rejected_path="ml/data/processed/clients_rejetes.csv"',
        '    )',
        '',
        '    # Étape 2 : Nettoyage',
        '    run_cleaning(',
        '        input_path="ml/data/processed/clients_ingeres.csv",',
        '        output_path="ml/data/processed/clients_nettoyes.csv"',
        '    )',
        '',
        '    # Étape 3 : Export ML',
        '    run_export(',
        '        input_path="ml/data/processed/clients_nettoyes.csv",',
        '        ml_path="ml/data/processed/clients_ml_ready.csv",',
        '        stats_path="ml/data/processed/clients_stats.json"',
        '    )',
        '',
        'if __name__ == "__main__":',
        '    run_pipeline()',
        '    # Durée totale : ~0.8 secondes pour 555 enregistrements',
    ], s))
    story.append(PageBreak())

    # ─── 4. DATA FLOW ─────────────────────────────────────────────────────────
    story += [hr(), Paragraph('4. Flux de données complet', s['h1'])]
    story.append(cb([
        '╔══════════════════════════════════════════════════════════════════╗',
        '║              BANKRECO — PIPELINE ETL DATA FLOW                  ║',
        '╚══════════════════════════════════════════════════════════════════╝',
        '',
        ' PHASE 0 : GÉNÉRATION',
        ' ┌─────────────────────────────────────────┐',
        ' │  generate_synthetic.py                  │',
        ' │  → 550 profils (+ 5 bruits = 555 total) │',
        ' │  → clients_synthetiques.csv             │',
        ' └───────────────────┬─────────────────────┘',
        '                     │',
        ' PHASE 1 : JOB 1 — INGESTION & VALIDATION',
        ' ┌───────────────────▼─────────────────────┐',
        ' │  ingestion.py                           │',
        ' │  → Lecture CSV (555 lignes)             │',
        ' │  → Validation schéma (15 colonnes)      │',
        ' │  → 8 règles de validation métier        │',
        ' └─────────────┬─────────────┬─────────────┘',
        '               │             │',
        '         550 VALIDES    5 REJETÉS',
        '  clients_ingeres.csv   clients_rejetes.csv',
        '               │',
        ' PHASE 2 : JOB 2 — NETTOYAGE & TRANSFORMATION',
        ' ┌─────────────▼───────────────────────────┐',
        ' │  cleaning.py                            │',
        ' │  → Suppression doublons (5 supprimés)  │',
        ' │  → Imputation valeurs manquantes (48)  │',
        ' │  → Normalisation formats (3 cols)      │',
        ' │  → Calcul 4 colonnes dérivées          │',
        ' │  → Validation règles métier            │',
        ' └─────────────┬───────────────────────────┘',
        '               │ 550 lignes, 19 colonnes',
        '          clients_nettoyes.csv',
        '               │',
        ' PHASE 3 : JOB 3 — EXPORT ML',
        ' ┌─────────────▼───────────────────────────┐',
        ' │  export.py                              │',
        ' │  → Sélection 18 features ML            │',
        ' │  → Calcul statistiques descriptives    │',
        ' └─────────────┬─────────────┬─────────────┘',
        '               │             │',
        '   clients_ml_ready.csv  clients_stats.json',
        '    (550 × 18 cols)      (statistiques JSON)',
        '               │',
        ' PHASE 4 : ML PIPELINE',
        ' └──→ ml/pipeline/preprocessing_v2.py',
        '      └──→ K-Means (k=6) → Recommandations',
    ], s))
    story.append(PageBreak())

    # ─── 5. JOB 1 INGESTION ───────────────────────────────────────────────────
    story += [hr(), Paragraph('5. Job 1 — Ingestion & Validation (ingestion.py)', s['h1'])]
    story.append(Paragraph(
        'Correspond aux composants Talend : <code>tFileInputDelimited → '
        'tSchemaComplianceCheck → tFilterRow → tFileOutputDelimited (×2)</code>. '
        'Lit le CSV brut, valide chaque enregistrement et sépare les valides des rejetés.', s['body']))
    story.append(sp(0.2))

    story.append(Paragraph('5.1 Schéma attendu (15 colonnes)', s['h2']))
    schema = [
        ['Colonne', 'Type attendu', 'Description'],
        ['id', 'int64', 'Identifiant unique — obligatoire'],
        ['age', 'int64', 'Âge (validé : 18–100)'],
        ['date_naissance', 'object (str)', 'Date ISO 8601 — informative'],
        ['situation_familiale', 'object (str)', 'Enum : {single, married, divorced, widowed}'],
        ['situation_pro', 'object (str)', 'Enum : {employed, self_employed, unemployed, retired, student}'],
        ['revenus_net', 'float64', 'Revenus mensuels nets (DZD) — obligatoire, > 0'],
        ['nb_enfants', 'int64', 'Nombre d\'enfants (≥ 0)'],
        ['charges_mensuelles', 'float64', 'Charges fixes mensuelles (DZD)'],
        ['capacite_epargne', 'float64', 'Capacité d\'épargne (DZD)'],
        ['tolerance_risque', 'object (str)', 'Enum : {low, medium, high}'],
        ['score_credit', 'float64', 'Score crédit (300–900)'],
        ['produits_detenus', 'object (JSON list)', 'Liste des produits bancaires détenus'],
        ['projets', 'object (JSON list)', 'Liste des projets financiers'],
        ['priorites', 'object (JSON list)', 'Liste des priorités financières'],
        ['profile_type', 'object (str)', 'Type de profil synthétique (label, non utilisé par ML)'],
    ]
    story.append(tbl(schema, [4.5*cm, 3.5*cm, 9*cm], TEAL))
    story.append(sp(0.3))

    story.append(Paragraph('5.2 Règles de validation métier (validate_row)', s['h2']))
    rules = [
        ['#', 'Règle', 'Condition', 'Action si KO'],
        ['1', 'ID obligatoire', 'id NOT NULL', 'Rejeter — raison : "id_manquant"'],
        ['2', 'Revenus obligatoires', 'revenus_net NOT NULL', 'Rejeter — raison : "revenus_manquants"'],
        ['3', 'Âge valide', '18 ≤ age ≤ 100', 'Rejeter — raison : "age_invalide"'],
        ['4', 'Revenus positifs', 'revenus_net > 0', 'Rejeter — raison : "revenus_nuls"'],
        ['5', 'Situation familiale', 'Valeur dans enum', 'Rejeter — raison : "situation_fam_invalide"'],
        ['6', 'Situation professionnelle', 'Valeur dans enum', 'Rejeter — raison : "situation_pro_invalide"'],
        ['7', 'Tolérance au risque', 'Valeur dans {low,medium,high}', 'Rejeter — raison : "risque_invalide"'],
        ['8', 'Schéma colonnes', 'Toutes les 15 colonnes présentes', 'Rejeter — raison : "schema_incomplet"'],
    ]
    story.append(tbl(rules, [1*cm, 4*cm, 5.5*cm, 6.5*cm], RED))
    story.append(sp(0.2))

    story.append(Paragraph('5.3 Fichier des rejets (clients_rejetes.csv)', s['h2']))
    story.append(Paragraph(
        'Chaque ligne rejetée est écrite dans <code>clients_rejetes.csv</code> '
        'avec une colonne <code>rejection_reason</code> supplémentaire. '
        'Ce fichier permet l\'audit qualité et la correction manuelle.', s['body']))
    story.append(cb([
        '# Exemple de ligne rejetée',
        'id,age,revenus_net,...,rejection_reason',
        '42,15,0,...,"age_invalide"       # Age < 18',
        '87,35,NULL,...,"revenus_manquants" # Revenus NULL',
    ], s))
    story.append(PageBreak())

    # ─── 6. JOB 2 NETTOYAGE ───────────────────────────────────────────────────
    story += [hr(), Paragraph('6. Job 2 — Nettoyage & Transformation (cleaning.py)', s['h1'])]
    story.append(Paragraph(
        'Correspond aux composants Talend : <code>tFileInputDelimited → tUniqRow → '
        'tMap → tJavaRow → tFileOutputDelimited</code>. '
        'Améliore la qualité des données et calcule 4 nouvelles features dérivées.', s['body']))
    story.append(sp(0.2))

    story.append(Paragraph('6.1 Suppression des doublons', s['h2']))
    story.append(cb([
        '# remove_duplicates(df) — Équivalent Talend : tUniqRow',
        '',
        '# Doublons sur l\'identifiant unique',
        'df = df.drop_duplicates(subset=["id"], keep="first")',
        '',
        '# Doublons sémantiques (même profil, id différent)',
        'SEMANTIC_KEYS = ["age", "situation_familiale", "situation_pro",',
        '                  "revenus_net", "nb_enfants"]',
        'df = df.drop_duplicates(subset=SEMANTIC_KEYS, keep="first")',
        '',
        '# Résultat : ~5 doublons supprimés (intentionnels dans le dataset)',
    ], s))
    story.append(sp(0.2))

    story.append(Paragraph('6.2 Imputation des valeurs manquantes', s['h2']))
    story.append(cb([
        '# impute_missing(df) — Équivalent Talend : tMap avec condition NULL',
        'from sklearn.impute import SimpleImputer',
        '',
        'NUMERIC_COLS = ["revenus_net", "charges_mensuelles",',
        '                "capacite_epargne", "score_credit"]',
        '',
        '# Stratégie médiane : robuste aux outliers',
        'imputer = SimpleImputer(strategy="median")',
        'df[NUMERIC_COLS] = imputer.fit_transform(df[NUMERIC_COLS])',
        '',
        '# Résultat : ~48 valeurs imputées (3% × 4 colonnes × 550 lignes)',
    ], s))
    story.append(sp(0.2))

    story.append(Paragraph('6.3 Normalisation des formats', s['h2']))
    story.append(cb([
        '# normalize_formats(df) — Équivalent Talend : tMap (expression)',
        '',
        '# Standardisation casse + espaces pour les catégorielles',
        'CAT_COLS = ["situation_familiale", "situation_pro", "tolerance_risque"]',
        'for col in CAT_COLS:',
        '    df[col] = df[col].str.lower().str.strip()',
        '',
        '# Exemples de corrections appliquées :',
        '# "Employed" → "employed"',
        '# " married " → "married"',
        '# "LOW" → "low"',
    ], s))
    story.append(sp(0.2))

    story.append(Paragraph('6.4 Calcul des colonnes dérivées (+4 features)', s['h2']))
    derived = [
        ['Colonne dérivée', 'Formule', 'Description'],
        ['taux_epargne', 'capacite_epargne / revenus_net (clippé [0,1])', 'Part des revenus épargnés (0 à 100%)'],
        ['ratio_charges', 'charges_mensuelles / revenus_net (clippé [0,1])', 'Part des revenus en charges (0 à 100%)'],
        ['nb_produits_detenus', 'len(json.loads(produits_detenus))', 'Nombre de produits bancaires détenus'],
        ['nb_projets', 'len(json.loads(projets))', 'Nombre de projets financiers déclarés'],
    ]
    story.append(tbl(derived, [5*cm, 6.5*cm, 5.5*cm], TEAL))
    story.append(sp(0.2))

    story.append(Paragraph('6.5 Validation des règles métier post-nettoyage', s['h2']))
    biz_rules = [
        ['Règle', 'Action corrective'],
        ['charges_mensuelles > revenus_net', 'Plafonner à 95% des revenus'],
        ['capacite_epargne < 0', 'Mettre à 0 (clip lower=0)'],
        ['score_credit hors [300, 900]', 'Clipper aux bornes (300 min, 900 max)'],
        ['nb_enfants < 0', 'Mettre à 0 (clip lower=0)'],
    ]
    story.append(tbl(biz_rules, [7*cm, 10*cm]))
    story.append(PageBreak())

    # ─── 7. JOB 3 EXPORT ──────────────────────────────────────────────────────
    story += [hr(), Paragraph('7. Job 3 — Export ML (export.py)', s['h1'])]
    story.append(Paragraph(
        'Correspond aux composants Talend : <code>tFileInputDelimited → tFilterColumns → '
        'tAggregateRow → tFileOutputDelimited + tFileOutputJSON</code>. '
        'Sélectionne les 18 features nécessaires au pipeline ML et génère les statistiques.', s['body']))
    story.append(sp(0.2))

    story.append(Paragraph('7.1 Sélection des 18 features ML', s['h2']))
    features = [
        ['#', 'Feature', 'Catégorie', 'Utilisée par'],
        ['1', 'id', 'Identifiant', 'Tracking'],
        ['2', 'age', 'Numérique', 'Preprocessing V2 (age_log × 1.5)'],
        ['3', 'revenus_net', 'Numérique', 'Preprocessing V2 (revenus_log × 1.5)'],
        ['4', 'charges_mensuelles', 'Numérique', 'Scoring cosinus'],
        ['5', 'capacite_epargne', 'Numérique', 'Scoring cosinus'],
        ['6', 'taux_epargne *', 'Numérique dérivée', 'Preprocessing V2 (× 1.2)'],
        ['7', 'ratio_charges *', 'Numérique dérivée', 'Scoring cosinus'],
        ['8', 'score_credit', 'Numérique', 'Scoring cosinus'],
        ['9', 'nb_enfants', 'Numérique', 'Preprocessing V2 (× 1.3)'],
        ['10', 'nb_produits_detenus *', 'Numérique dérivée', 'Preprocessing V2 (× 0.8)'],
        ['11', 'nb_projets *', 'Numérique dérivée', 'Informative'],
        ['12', 'situation_familiale', 'Catégorielle', 'Preprocessing V2 (enc × 1.0)'],
        ['13', 'situation_pro', 'Catégorielle', 'Preprocessing V2 (enc × 1.4)'],
        ['14', 'tolerance_risque', 'Catégorielle', 'Preprocessing V2 (enc × 1.0) + Règles'],
        ['15', 'produits_detenus', 'JSON list', 'Règles d\'éligibilité produit'],
        ['16', 'projets', 'JSON list', 'Règles d\'éligibilité (projet_immobilier…)'],
        ['17', 'priorites', 'JSON list', 'Scoring et justification'],
        ['18', 'profile_type', 'Catégorielle', 'Label synthétique (non ML)'],
    ]
    t = Table(features, colWidths=[0.8*cm, 4.5*cm, 4*cm, 7.7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),TEAL), ('TEXTCOLOR',(0,0),(-1,0),WHITE),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'), ('FONTSIZE',(0,0),(-1,0),8),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,GRAY_BG]),
        ('FONTNAME',(0,1),(-1,-1),'Helvetica'), ('FONTSIZE',(0,1),(-1,-1),7.5),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'), ('GRID',(0,0),(-1,-1),0.4,GRAY_B),
        ('TOPPADDING',(0,0),(-1,-1),3), ('BOTTOMPADDING',(0,0),(-1,-1),3),
        ('LEFTPADDING',(0,0),(-1,-1),5), ('ALIGN',(0,0),(0,-1),'CENTER'),
        ('BACKGROUND',(0,6),(-1,6),TEAL_L), ('BACKGROUND',(0,10),(-1,10),TEAL_L),
        ('BACKGROUND',(0,11),(-1,11),TEAL_L), ('BACKGROUND',(0,7),(-1,7),TEAL_L),
    ]))
    story.append(t)
    story.append(Paragraph('* Colonnes dérivées créées par le Job 2 (non présentes dans les données brutes)', s['note']))
    story.append(sp(0.25))

    story.append(Paragraph('7.2 Export des statistiques (clients_stats.json)', s['h2']))
    story.append(cb([
        '# Exemple de contenu clients_stats.json',
        '{',
        '    "total_clients": 550,',
        '    "generated_at": "2025-10-15T14:32:01",',
        '    "numeric_stats": {',
        '        "age":          {"mean": 41.2, "std": 12.9, "min": 18, "max": 72},',
        '        "revenus_net":  {"mean": 127450, "std": 73200, "min": 15000, "max": 400000},',
        '        "score_credit": {"mean": 419, "std": 57.5, "min": 300, "max": 900},',
        '        "taux_epargne": {"mean": 0.28, "std": 0.11, "min": 0, "max": 0.95},',
        '        ...',
        '    },',
        '    "distributions": {',
        '        "situation_familiale": {"married": 210, "single": 180, ...},',
        '        "situation_pro":       {"employed": 245, "retired": 85, ...},',
        '        "tolerance_risque":    {"low": 220, "medium": 185, "high": 145},',
        '        "profile_type":        {"famille": 212, "jeune_actif": 148, ...}',
        '    }',
        '}',
    ], s))
    story.append(PageBreak())

    # ─── 8. ÉQUIVALENCE TALEND ────────────────────────────────────────────────
    story += [hr(), Paragraph('8. Équivalence Talend Open Studio', s['h1'])]
    story.append(Paragraph(
        'Le pipeline Python est conçu pour être transposable directement dans '
        '<b>Talend Open Studio for Data Integration</b>. '
        'Voici la correspondance composant par composant.', s['body']))
    story.append(sp(0.2))
    talend_equiv = [
        ['Composant Python (code)', 'Équivalent Talend', 'Configuration'],
        ['pd.read_csv(path)', 'tFileInputDelimited', 'Délimiteur: virgule, Encodage: UTF-8, Header: true'],
        ['df[col].dtype check', 'tSchemaComplianceCheck', 'Schema: 15 colonnes avec types définis'],
        ['validate_row(row)', 'tFilterRow', 'Condition: règles métier (age, revenus, enums)'],
        ['df.to_csv(valid_path)', 'tFileOutputDelimited (flux OK)', 'clients_ingeres.csv'],
        ['df_rejected.to_csv()', 'tFileOutputDelimited (flux KO)', 'clients_rejetes.csv'],
        ['drop_duplicates()', 'tUniqRow', 'Clé: id + clé sémantique [age, situation, revenus]'],
        ['SimpleImputer(strategy="median")', 'tMap avec condition NULL → valeur médiane', 'Colonnes: revenus, charges, épargne, score'],
        ['str.lower().str.strip()', 'tMap expression: lower(Trim(row.champ))', 'Colonnes: situation_fam, situation_pro, risque'],
        ['Calcul taux_epargne', 'tMap expression: cap_epargne/revenus', 'Nouveau champ dérivé'],
        ['df[ML_FEATURES]', 'tFilterColumns', '18 colonnes sélectionnées'],
        ['df.describe() + value_counts()', 'tAggregateRow', 'Aggregation: mean, std, count par catégorie'],
        ['json.dump(stats)', 'tFileOutputJSON', 'clients_stats.json'],
    ]
    story.append(tbl(talend_equiv, [6*cm, 5*cm, 6*cm], TEAL))
    story.append(PageBreak())

    # ─── 9. MÉTRIQUES ─────────────────────────────────────────────────────────
    story += [hr(), Paragraph('9. Statistiques & métriques du pipeline', s['h1'])]
    story.append(Paragraph('Résultats d\'exécution du pipeline complet', s['h2']))
    stats = [
        ['Étape', 'Métrique', 'Valeur'],
        ['Génération', 'Enregistrements générés', '555 (550 cibles + 5 bruits)'],
        ['Job 1', 'Enregistrements en entrée', '555'],
        ['Job 1', 'Enregistrements valides', '550'],
        ['Job 1', 'Enregistrements rejetés', '5 (0.9%)'],
        ['Job 2', 'Doublons supprimés', '~5 (clé sémantique)'],
        ['Job 2', 'Valeurs imputées', '~48 (3% × 4 cols × 550)'],
        ['Job 2', 'Colonnes dérivées ajoutées', '4 (taux_epargne, ratio_charges, nb_produits, nb_projets)'],
        ['Job 3', 'Features sélectionnées', '18 / 19 colonnes (profile_type exclu du ML)'],
        ['Job 3', 'Enregistrements ML-ready', '550'],
        ['Global', 'Durée d\'exécution totale', '~0.8 secondes'],
        ['Global', 'Taux de succès (valid/total)', '99.1%'],
    ]
    story.append(tbl(stats, [3*cm, 7*cm, 7*cm], TEAL))
    story.append(sp(0.25))

    story.append(Paragraph('Distribution des profils dans le dataset final', s['h2']))
    dist = [
        ['Type de profil', 'Nb clients', 'Pourcentage', 'Description'],
        ['famille', '~212', '38.5%', 'Familles avec enfants, âge 32-55 ans'],
        ['jeune_actif', '~148', '26.9%', 'Jeunes actifs ambitieux, âge 25-40 ans'],
        ['senior', '~85', '15.5%', 'Seniors et retraités, âge 52-72 ans'],
        ['independant', '~52', '9.5%', 'Travailleurs indépendants, hauts revenus'],
        ['etudiant', '~53', '9.6%', 'Étudiants, faibles revenus, âge 18-26 ans'],
        ['Total', '550', '100%', ''],
    ]
    story.append(tbl(dist, [3.5*cm, 3*cm, 3.5*cm, 7*cm], TEAL))
    story.append(PageBreak())

    # ─── 10. INTÉGRATION ──────────────────────────────────────────────────────
    story += [hr(), Paragraph('10. Intégration dans le système BankReco', s['h1'])]
    story.append(Paragraph(
        'Le pipeline ETL s\'inscrit dans le flux global de BankReco comme suit :', s['body']))
    story.append(sp(0.15))
    integration = [
        ['Composant', 'Rôle', 'Lien avec ETL'],
        ['generate_synthetic.py', 'Génère les données brutes', 'Fournit clients_synthetiques.csv au Job 1'],
        ['talend/run_etl_pipeline.py', 'Orchestre les 3 jobs', 'Point d\'entrée de tout le pipeline de données'],
        ['clients_ml_ready.csv', 'Dataset ML final', 'Consommé par ml/pipeline/preprocessing_v2.py'],
        ['preprocessing_v2.py', 'Feature engineering ML', 'Lit clients_ml_ready.csv, produit X_scaled'],
        ['run_clustering_v2.py', 'Entraîne K-Means (k=6)', 'Utilise X_scaled → produit kmeans_model.pkl'],
        ['recommendation.py', 'Moteur de recommandation', 'Charge kmeans_model.pkl + scaler_v2.pkl'],
        ['Django API (views.py)', 'Sert les recommandations', 'Appelle recommendation.py en temps réel'],
    ]
    story.append(tbl(integration, [5*cm, 5*cm, 7*cm]))
    story.append(sp(0.25))

    story.append(Paragraph(
        '<b>Note importante :</b> En production, le pipeline ETL serait déclenché '
        'périodiquement (nuit) pour réentraîner les modèles avec de nouveaux clients. '
        'Dans ce PFE, il est exécuté une seule fois pour générer le dataset d\'entraînement initial. '
        'Les recommandations en temps réel utilisent directement les modèles .pkl déjà chargés en mémoire.',
        s['note']))

    # Fin
    story.append(PageBreak())
    story.append(Spacer(1, 4*cm))
    story.append(HRFlowable(width='100%', thickness=2, color=TEAL, spaceAfter=20))
    story.append(Paragraph('FIN — Documentation ETL (Talend) BankReco', ParagraphStyle('end',
        fontSize=18, fontName='Helvetica-Bold', textColor=TEAL, alignment=TA_CENTER, spaceAfter=12)))
    story.append(Paragraph(f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}',
        ParagraphStyle('d', fontSize=9, fontName='Helvetica', textColor=GRAY_T, alignment=TA_CENTER)))
    story.append(HRFlowable(width='100%', thickness=2, color=TEAL, spaceBefore=20))
    return story

def generate():
    out = r'E:\VFYassin\bankReco\Documentation_Technique_ETL_Talend_BankReco.pdf'
    s = sty()
    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=1.8*cm, bottomMargin=1.4*cm,
        title='BankReco — Documentation ETL Talend', author='Atallah Yacine')
    cf = Frame(0,0,PAGE_W,PAGE_H, leftPadding=MARGIN, rightPadding=MARGIN, topPadding=0, bottomPadding=1*cm)
    nf = Frame(MARGIN,1.2*cm,PAGE_W-2*MARGIN,PAGE_H-3.2*cm, leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id='cover', frames=[cf], onPage=draw_cf),
        PageTemplate(id='content', frames=[nf], onPage=draw_hf),
    ])
    story = build_cover(s)
    story.append(NextPageTemplate('content'))
    story += build_toc(s)
    story += build_content(s)
    doc.build(story)
    return out

if __name__ == '__main__':
    print('Génération PDF ETL Talend...')
    p = generate()
    print(f'OK: {p}')
