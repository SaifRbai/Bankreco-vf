"""
Script de génération du document technique PDF pour BankReco Backend.
Exécuter : python generate_doc_technique.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate
from datetime import datetime
import os

# ─── Palette couleurs BankReco ────────────────────────────────────────────────
BLUE_DARK   = colors.HexColor('#1a2b4a')
BLUE_MID    = colors.HexColor('#2563eb')
BLUE_LIGHT  = colors.HexColor('#dbeafe')
ACCENT      = colors.HexColor('#0ea5e9')
GREEN       = colors.HexColor('#16a34a')
ORANGE      = colors.HexColor('#ea580c')
GRAY_BG     = colors.HexColor('#f8fafc')
GRAY_BORDER = colors.HexColor('#e2e8f0')
GRAY_TEXT   = colors.HexColor('#475569')
WHITE       = colors.white
BLACK       = colors.HexColor('#0f172a')

PAGE_W, PAGE_H = A4
MARGIN = 2 * cm

# ─── En-tête / pied de page ──────────────────────────────────────────────────
def draw_header_footer(c, doc):
    c.saveState()
    # Bande bleue en haut
    c.setFillColor(BLUE_DARK)
    c.rect(0, PAGE_H - 1.4*cm, PAGE_W, 1.4*cm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 9)
    c.drawString(MARGIN, PAGE_H - 0.9*cm, 'BankReco — Documentation Technique Backend')
    c.setFont('Helvetica', 8)
    c.drawRightString(PAGE_W - MARGIN, PAGE_H - 0.9*cm, f'PFE 2025–2026')

    # Pied de page
    c.setFillColor(BLUE_DARK)
    c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont('Helvetica', 7.5)
    c.drawString(MARGIN, 0.28*cm, f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}')
    c.drawCentredString(PAGE_W / 2, 0.28*cm, 'Confidentiel — usage interne')
    c.drawRightString(PAGE_W - MARGIN, 0.28*cm, f'Page {doc.page}')
    c.restoreState()

def draw_cover_footer(c, doc):
    c.saveState()
    c.setFillColor(BLUE_DARK)
    c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont('Helvetica', 7.5)
    c.drawCentredString(PAGE_W / 2, 0.28*cm, 'Confidentiel — usage interne')
    c.restoreState()

# ─── Styles ──────────────────────────────────────────────────────────────────
def build_styles():
    base = getSampleStyleSheet()

    def S(name, **kw):
        return ParagraphStyle(name, **kw)

    styles = {
        'title_cover': S('title_cover',
            fontSize=32, fontName='Helvetica-Bold',
            textColor=WHITE, alignment=TA_CENTER,
            spaceAfter=6, leading=38),

        'subtitle_cover': S('subtitle_cover',
            fontSize=14, fontName='Helvetica',
            textColor=colors.HexColor('#bfdbfe'),
            alignment=TA_CENTER, spaceAfter=4),

        'h1': S('h1',
            fontSize=17, fontName='Helvetica-Bold',
            textColor=BLUE_DARK, spaceBefore=18, spaceAfter=8,
            leading=22, borderPadding=(0, 0, 4, 0)),

        'h2': S('h2',
            fontSize=13, fontName='Helvetica-Bold',
            textColor=BLUE_MID, spaceBefore=14, spaceAfter=6, leading=17),

        'h3': S('h3',
            fontSize=11, fontName='Helvetica-Bold',
            textColor=BLUE_DARK, spaceBefore=10, spaceAfter=4, leading=14),

        'body': S('body',
            fontSize=9.5, fontName='Helvetica',
            textColor=BLACK, leading=14, spaceAfter=4,
            alignment=TA_JUSTIFY),

        'body_small': S('body_small',
            fontSize=8.5, fontName='Helvetica',
            textColor=GRAY_TEXT, leading=12, spaceAfter=3),

        'code': S('code',
            fontSize=7.8, fontName='Courier',
            textColor=colors.HexColor('#1e293b'),
            backColor=colors.HexColor('#f1f5f9'),
            leading=11.5, spaceAfter=2,
            leftIndent=8, rightIndent=8,
            borderPadding=4),

        'bullet': S('bullet',
            fontSize=9.5, fontName='Helvetica',
            textColor=BLACK, leading=13, spaceAfter=2,
            leftIndent=14, firstLineIndent=-10),

        'caption': S('caption',
            fontSize=8, fontName='Helvetica-Oblique',
            textColor=GRAY_TEXT, alignment=TA_CENTER, spaceAfter=6),

        'note': S('note',
            fontSize=8.5, fontName='Helvetica',
            textColor=colors.HexColor('#92400e'),
            backColor=colors.HexColor('#fef3c7'),
            leading=12, leftIndent=8, spaceAfter=6,
            borderPadding=5),

        'toc_h1': S('toc_h1',
            fontSize=10, fontName='Helvetica-Bold',
            textColor=BLUE_DARK, leading=14, spaceAfter=2),
        'toc_h2': S('toc_h2',
            fontSize=9, fontName='Helvetica',
            textColor=GRAY_TEXT, leading=13, leftIndent=12, spaceAfter=1),
    }
    return styles

# ─── Helpers ─────────────────────────────────────────────────────────────────
def section_title(text, styles):
    """H1 avec ligne décorative bleue."""
    return [
        HRFlowable(width='100%', thickness=3, color=BLUE_MID, spaceAfter=4),
        Paragraph(text, styles['h1']),
    ]

def sub_title(text, styles):
    return Paragraph(text, styles['h2'])

def sub_sub_title(text, styles):
    return Paragraph(text, styles['h3'])

def body(text, styles):
    return Paragraph(text, styles['body'])

def bullet(text, styles):
    return Paragraph(f'• {text}', styles['bullet'])

def code_block(lines, styles):
    """Bloc de code monospace avec fond gris."""
    joined = '<br/>'.join(
        line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        for line in lines
    )
    return Paragraph(joined, styles['code'])

def info_table(rows, col_widths=None, header=True):
    """Table générique bi-colonne."""
    if col_widths is None:
        col_widths = [5.5*cm, 12*cm]
    t = Table(rows, colWidths=col_widths, repeatRows=1 if header else 0)
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), BLUE_DARK),
        ('TEXTCOLOR',  (0, 0), (-1, 0), WHITE),
        ('FONTNAME',   (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0, 0), (-1, 0), 8.5),
        ('ALIGN',      (0, 0), (-1, 0), 'CENTER'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, GRAY_BG]),
        ('FONTNAME',   (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',   (0, 1), (-1, -1), 8),
        ('VALIGN',     (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID',       (0, 0), (-1, -1), 0.4, GRAY_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING',   (0, 0), (-1, -1), 7),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 7),
    ]
    t.setStyle(TableStyle(style))
    return t

def api_table(rows):
    """Table API avec colonne méthode colorée."""
    method_colors = {
        'GET':    colors.HexColor('#dcfce7'),
        'POST':   colors.HexColor('#dbeafe'),
        'PATCH':  colors.HexColor('#fef9c3'),
        'PUT':    colors.HexColor('#fef9c3'),
        'DELETE': colors.HexColor('#fee2e2'),
    }
    col_widths = [1.6*cm, 6.8*cm, 2.2*cm, 6.4*cm]
    t = Table(rows, colWidths=col_widths, repeatRows=1)
    style = [
        ('BACKGROUND',    (0, 0), (-1, 0), BLUE_DARK),
        ('TEXTCOLOR',     (0, 0), (-1, 0), WHITE),
        ('FONTNAME',      (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, 0), 8),
        ('ALIGN',         (0, 0), (-1, 0), 'CENTER'),
        ('ROWBACKGROUNDS',(0, 1), (-1, -1), [WHITE, GRAY_BG]),
        ('FONTNAME',      (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',      (0, 1), (-1, -1), 7.5),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID',          (0, 0), (-1, -1), 0.4, GRAY_BORDER),
        ('TOPPADDING',    (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING',   (0, 0), (-1, -1), 6),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 6),
        ('FONTNAME',      (0, 1), (0, -1), 'Courier-Bold'),
        ('ALIGN',         (0, 1), (0, -1), 'CENTER'),
        ('ALIGN',         (2, 1), (2, -1), 'CENTER'),
    ]
    for i, row in enumerate(rows[1:], start=1):
        method = row[0] if isinstance(row[0], str) else ''
        if method in method_colors:
            style.append(('BACKGROUND', (0, i), (0, i), method_colors[method]))
    t.setStyle(TableStyle(style))
    return t

def badge_table(items, cols=3):
    """Grille de badges colorés (pour afficher une liste de technos)."""
    rows = []
    row = []
    for i, (label, color) in enumerate(items):
        row.append(Paragraph(f'<b>{label}</b>', ParagraphStyle(
            'badge', fontSize=8, fontName='Helvetica-Bold',
            textColor=WHITE, alignment=TA_CENTER)))
        if len(row) == cols:
            rows.append(row)
            row = []
    if row:
        while len(row) < cols:
            row.append('')
        rows.append(row)

    col_w = (PAGE_W - 2*MARGIN) / cols
    t = Table(rows, colWidths=[col_w]*cols)
    style_cmds = [
        ('FONTSIZE',      (0, 0), (-1, -1), 8),
        ('ALIGN',         (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ROUNDEDCORNERS', [4, 4, 4, 4]),
    ]
    for i, (label, color) in enumerate(items):
        r, c = divmod(i, cols)
        style_cmds.append(('BACKGROUND', (c, r), (c, r), color))
        style_cmds.append(('TEXTCOLOR',  (c, r), (c, r), WHITE))
    t.setStyle(TableStyle(style_cmds))
    return t

# ─── PAGE DE COUVERTURE ──────────────────────────────────────────────────────
def build_cover(styles):
    story = []

    # Fond bleu haut
    cover_bg = Table([['']],
        colWidths=[PAGE_W], rowHeights=[12*cm])
    cover_bg.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BLUE_DARK),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))

    cover_content = [
        Spacer(1, 2.5*cm),
        Paragraph('BANKRECO', ParagraphStyle('brand',
            fontSize=44, fontName='Helvetica-Bold',
            textColor=WHITE, alignment=TA_CENTER, spaceAfter=4)),
        Paragraph('Documentation Technique — Backend', ParagraphStyle('subbrand',
            fontSize=16, fontName='Helvetica',
            textColor=colors.HexColor('#93c5fd'), alignment=TA_CENTER, spaceAfter=8)),
        HRFlowable(width='60%', thickness=1.5, color=ACCENT,
                   hAlign='CENTER', spaceAfter=12),
        Paragraph('Architecture • Modèles • API • Sécurité • Pipeline ML', ParagraphStyle('desc',
            fontSize=11, fontName='Helvetica',
            textColor=colors.HexColor('#bfdbfe'), alignment=TA_CENTER)),
        Spacer(1, 1.5*cm),
    ]

    # Bloc infos
    info_data = [
        ['Projet', 'BankReco — Système de Recommandation Bancaire'],
        ['Version', '1.0 — Production Ready'],
        ['Framework', 'Django 4.2 + Django REST Framework 3.14'],
        ['Base de données', 'SQLite (dev) / PostgreSQL (prod)'],
        ['Authentification', 'JWT — SimpleJWT 5.3.1'],
        ['Module ML', 'scikit-learn 1.4 + pandas 2.2 + numpy 1.26'],
        ['Date', datetime.now().strftime('%d %B %Y')],
        ['Auteur', 'Atallah Yacine'],
    ]
    info_t = Table(info_data, colWidths=[4.5*cm, 11*cm])
    info_t.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (0, -1), colors.HexColor('#1e3a5f')),
        ('BACKGROUND',    (1, 0), (1, -1), WHITE),
        ('TEXTCOLOR',     (0, 0), (0, -1), colors.HexColor('#93c5fd')),
        ('TEXTCOLOR',     (1, 0), (1, -1), BLUE_DARK),
        ('FONTNAME',      (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME',      (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE',      (0, 0), (-1, -1), 9),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('GRID',          (0, 0), (-1, -1), 0.5, GRAY_BORDER),
        ('ROWBACKGROUNDS',(0, 0), (0, -1), [colors.HexColor('#1e3a5f')]),
        ('ROWBACKGROUNDS',(1, 0), (1, -1), [WHITE, GRAY_BG]),
    ]))

    story += cover_content
    story.append(info_t)
    story.append(Spacer(1, 1.2*cm))

    # Badges technos
    techs = [
        ('Python 3.14', BLUE_DARK),
        ('Django 4.2', colors.HexColor('#092e20')),
        ('DRF 3.14', BLUE_MID),
        ('SimpleJWT', colors.HexColor('#7c3aed')),
        ('PostgreSQL', colors.HexColor('#336791')),
        ('scikit-learn', colors.HexColor('#f7931e')),
        ('pandas', colors.HexColor('#150458')),
        ('CORS', colors.HexColor('#0f766e')),
        ('Swagger', colors.HexColor('#85ea2d').clone()),
    ]
    # Fix swagger color
    techs[-1] = ('Swagger / OpenAPI', colors.HexColor('#49cc90'))

    tech_rows = []
    tech_row = []
    for i, (label, color) in enumerate(techs):
        cell_t = Table([[Paragraph(f'<b>{label}</b>', ParagraphStyle('b',
            fontSize=8, fontName='Helvetica-Bold', textColor=WHITE,
            alignment=TA_CENTER))]],
            colWidths=[(PAGE_W - 2*MARGIN)/3])
        cell_t.setStyle(TableStyle([
            ('BACKGROUND',    (0,0), (-1,-1), color),
            ('TOPPADDING',    (0,0), (-1,-1), 7),
            ('BOTTOMPADDING', (0,0), (-1,-1), 7),
            ('LEFTPADDING',   (0,0), (-1,-1), 4),
            ('RIGHTPADDING',  (0,0), (-1,-1), 4),
        ]))
        tech_row.append(cell_t)
        if len(tech_row) == 3:
            tech_rows.append(tech_row[:])
            tech_row = []
    if tech_row:
        while len(tech_row) < 3:
            tech_row.append('')
        tech_rows.append(tech_row)

    grid = Table(tech_rows, colWidths=[(PAGE_W - 2*MARGIN)/3]*3,
                 rowHeights=[1*cm]*len(tech_rows))
    grid.setStyle(TableStyle([
        ('LEFTPADDING',   (0,0), (-1,-1), 3),
        ('RIGHTPADDING',  (0,0), (-1,-1), 3),
        ('TOPPADDING',    (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(grid)
    story.append(PageBreak())
    return story

# ─── TABLE DES MATIÈRES ──────────────────────────────────────────────────────
def build_toc(styles):
    story = []
    story += section_title('Table des Matières', styles)
    story.append(Spacer(1, 0.3*cm))

    toc_items = [
        ('1.', 'Vue d\'ensemble du projet', None),
        ('2.', 'Stack technique & dépendances', None),
        ('3.', 'Architecture du projet', None),
        ('4.', 'Modèles de données (Models)', None),
        ('  4.1', 'Module accounts — Utilisateurs & Sécurité', None),
        ('  4.2', 'Module profiles — Profil Financier', None),
        ('  4.3', 'Module products — Catalogue Produits', None),
        ('  4.4', 'Module recommendations — Recommandations ML', None),
        ('  4.5', 'Module credits — Offres de Crédit', None),
        ('5.', 'Système d\'authentification & sécurité', None),
        ('6.', 'API REST — Référence des Endpoints', None),
        ('  6.1', 'Authentification & Comptes', None),
        ('  6.2', 'Profil Client & Questionnaire', None),
        ('  6.3', 'Produits Bancaires', None),
        ('  6.4', 'Recommandations', None),
        ('  6.5', 'Crédits PME', None),
        ('  6.6', 'Dashboard Conseiller', None),
        ('  6.7', 'Dashboard Administrateur', None),
        ('7.', 'Pipeline ML — Moteur de Recommandation', None),
        ('8.', 'Middleware & Configuration Django', None),
        ('9.', 'Système d\'emails', None),
        ('10.', 'Gestion de la base de données', None),
        ('11.', 'Décisions techniques clés', None),
        ('12.', 'Variables d\'environnement (.env)', None),
    ]

    for num, title, _ in toc_items:
        is_sub = num.strip().startswith(' ') or '.' in num[2:]
        style_name = 'toc_h2' if is_sub else 'toc_h1'
        story.append(Paragraph(f'{num}  {title}', styles[style_name]))

    story.append(PageBreak())
    return story

# ─── CONTENU PRINCIPAL ───────────────────────────────────────────────────────
def build_content(styles):
    story = []
    sp = lambda h=0.25: Spacer(1, h*cm)

    # ── 1. VUE D'ENSEMBLE ─────────────────────────────────────────────────────
    story += section_title('1. Vue d\'ensemble du projet', styles)
    story.append(body(
        '<b>BankReco</b> est une plateforme de recommandation bancaire intelligente développée '
        'dans le cadre d\'un Projet de Fin d\'Études (PFE). Elle permet à une banque de '
        'proposer automatiquement des produits financiers personnalisés à ses clients, '
        'en s\'appuyant sur un moteur de Machine Learning (K-Means + scoring de pertinence) '
        'et un système de gestion des rôles (client individuel, client entreprise, conseiller, administrateur).',
        styles))
    story.append(sp(0.3))

    overview_data = [
        ['Composant', 'Rôle', 'Technologie'],
        ['Backend API', 'Logique métier, API REST, sécurité', 'Django 4.2 + DRF 3.14'],
        ['Authentification', 'JWT stateless, RBAC, lockout', 'SimpleJWT 5.3.1'],
        ['Base de données', 'Persistance relationnelle', 'SQLite / PostgreSQL'],
        ['Machine Learning', 'Segmentation & recommandation', 'scikit-learn + pandas'],
        ['Documentation API', 'OpenAPI 3.0 auto-générée', 'drf-spectacular'],
        ['Email', 'Notifications, reset mot de passe', 'SMTP Django + templates HTML'],
        ['CORS', 'Accès cross-origin sécurisé', 'django-cors-headers'],
    ]
    t = Table(overview_data, colWidths=[4*cm, 7*cm, 6*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 7),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ── 2. STACK TECHNIQUE ────────────────────────────────────────────────────
    story += section_title('2. Stack technique & dépendances', styles)
    story.append(body(
        'Le backend utilise <b>Python 3.14</b> avec <b>Django 4.2</b> comme framework principal '
        'et <b>Django REST Framework</b> pour l\'exposition des API REST. '
        'Voici l\'ensemble des dépendances définies dans <b>requirements.txt</b> :', styles))
    story.append(sp(0.2))

    deps_data = [
        ['Package', 'Version', 'Rôle'],
        ['Django', '4.2.16', 'Framework web Python — ORM, routing, middleware, admin'],
        ['djangorestframework', '3.14.0', 'Toolkit API REST (serializers, views, auth, pagination)'],
        ['djangorestframework-simplejwt', '5.3.1', 'Authentification JWT stateless avec refresh tokens'],
        ['psycopg[binary]', '≥ 3.1', 'Driver PostgreSQL pour Python 3.13+ (remplace psycopg2)'],
        ['python-decouple', '3.8', 'Gestion des variables d\'environnement via fichier .env'],
        ['Pillow', '≥ 11.0.0', 'Traitement d\'images (avatars, pièces jointes)'],
        ['scikit-learn', '≥ 1.4.0', 'Algorithmes ML — K-Means, clustering, classification'],
        ['pandas', '≥ 2.2.0', 'Manipulation de données tabulaires pour le pipeline ML'],
        ['numpy', '≥ 1.26.4', 'Calcul numérique matriciel (base de scikit-learn)'],
        ['joblib', '≥ 1.3.2', 'Sérialisation/désérialisation des modèles ML (.pkl)'],
        ['django-cors-headers', '4.3.1', 'Middleware CORS pour autoriser le frontend Vue.js'],
        ['drf-spectacular', '≥ 0.29.0', 'Génération auto de schéma OpenAPI 3.0 + Swagger UI'],
    ]
    t = Table(deps_data, colWidths=[4.5*cm, 2.5*cm, 10*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier-Bold'),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ── 3. ARCHITECTURE ───────────────────────────────────────────────────────
    story += section_title('3. Architecture du projet', styles)
    story.append(body(
        'Le projet suit l\'architecture <b>MVT (Model-View-Template)</b> de Django, '
        'étendue avec les patterns de <b>DRF</b> : chaque fonctionnalité est encapsulée '
        'dans une <b>application Django</b> indépendante sous le dossier <code>apps/</code>. '
        'Les API REST et les vues traditionnelles coexistent (JWT pour les API, sessions pour les dashboards HTML).', styles))
    story.append(sp(0.3))

    story.append(sub_title('Structure des répertoires', styles))
    story.append(code_block([
        'backend/',
        '├── bankreco/                    # Projet Django principal',
        '│   ├── settings/',
        '│   │   ├── base.py              # Configuration partagée (prod-ready)',
        '│   │   └── dev.py               # Surcharge développement (CORS ouvert)',
        '│   ├── urls.py                  # Routeur racine — toutes les URLs',
        '│   ├── wsgi.py                  # Point d\'entrée WSGI (Gunicorn/uWSGI)',
        '│   └── asgi.py                  # Point d\'entrée ASGI (Daphne/Uvicorn)',
        '│',
        '├── apps/',
        '│   ├── accounts/               # Utilisateurs, auth, audit, CRM notes',
        '│   │   ├── models.py           # User, Client, BankAdvisor, Administrator',
        '│   │   │                       #   AuditLog, LoginHistory, PasswordResetToken',
        '│   │   │                       #   ClientNote',
        '│   │   ├── serializers.py      # Sérialisation des entités utilisateurs',
        '│   │   ├── serializers_jwt.py  # Personnalisation du payload JWT',
        '│   │   ├── api_views.py        # RegisterAPIView, ChangePasswordAPIView',
        '│   │   ├── views.py            # Vues sessions (login, gestion utilisateurs)',
        '│   │   ├── views_password_reset.py  # Flux reset mot de passe',
        '│   │   ├── urls.py             # Routes auth (sessions)',
        '│   │   ├── urls_password_reset.py   # Routes reset password',
        '│   │   ├── forms.py            # LoginForm, CreateUserForm, ChangePasswordForm',
        '│   │   ├── decorators.py       # @admin_required, @advisor_required, @client_required',
        '│   │   └── utils.py            # generate_temp_password(), send_*_email()',
        '│   │',
        '│   ├── profiles/               # Profil financier client',
        '│   │   ├── models.py           # FinancialProfile',
        '│   │   ├── serializers.py      # FinancialProfileSerializer, QuestionnaireSerializer',
        '│   │   └── views.py            # ProfileMeView, QuestionnaireView (déclenche ML)',
        '│   │',
        '│   ├── products/               # Catalogue de produits bancaires',
        '│   │   ├── models.py           # BankProduct',
        '│   │   ├── serializers.py      # BankProductSerializer',
        '│   │   ├── views.py            # CRUD produits + soft-delete',
        '│   │   └── permissions.py      # IsAdminRole permission class',
        '│   │',
        '│   ├── recommendations/        # Moteur de recommandation ML',
        '│   │   ├── models.py           # Recommendation, ClientSegment, SegmentHistory',
        '│   │   ├── serializers.py      # RecommendationSerializer, FeedbackSerializer',
        '│   │   ├── services.py         # RecommendationService (intégration ML engine)',
        '│   │   └── views.py            # Liste, feedback, segment client',
        '│   │',
        '│   ├── credits/                # Offres de crédit PME',
        '│   │   ├── models.py           # Sector, CreditOffer, OfferSector, CreditApplication',
        '│   │   ├── serializers.py      # CreditOfferSerializer, CreditApplicationSerializer',
        '│   │   └── views.py            # Offres, simulation, dépôt de dossier',
        '│   │',
        '│   └── dashboard/              # Tableaux de bord admin & conseiller',
        '│       ├── views.py            # AdminStatsView, AdvisorPortfolioView...',
        '│       ├── advisor_urls.py     # Routes API conseiller',
        '│       └── admin_urls.py       # Routes API administrateur',
        '│',
        '├── ml/                         # Moteur ML (externe au package Django)',
        '│   ├── pipeline/               # recommendation.py — K-Means + scoring',
        '│   └── credits/                # predict.py, retrain_trigger.py',
        '│',
        '├── templates/                  # Templates HTML (email, dashboards)',
        '│   └── email/                  # account_created, password_reset...',
        '├── manage.py                   # CLI Django',
        '├── seed_data.py                # Données de démonstration',
        '├── requirements.txt            # Dépendances Python',
        '└── .env                        # Variables d\'environnement (non versionné)',
    ], styles))
    story.append(sp(0.3))

    story.append(sub_title('Flux de requête HTTP', styles))
    story.append(body(
        'Chaque requête traverse la chaîne suivante avant d\'atteindre la vue :', styles))
    flow_data = [
        ['Étape', 'Composant', 'Rôle'],
        ['1', 'SecurityMiddleware', 'HTTPS redirect, HSTS, clickjacking protection'],
        ['2', 'CorsMiddleware', 'Ajoute les headers CORS (Access-Control-Allow-Origin)'],
        ['3', 'CsrfViewMiddleware', 'Protection CSRF pour les vues session-based'],
        ['4', 'JWTAuthentication', 'Décode le Bearer token et charge l\'utilisateur'],
        ['5', 'IsAuthenticated (DRF)', 'Vérifie que l\'utilisateur est authentifié'],
        ['6', 'Permission class', 'Vérifie le rôle (IsAdminRole, IsAdvisorRole…)'],
        ['7', 'Serializer validation', 'Valide et désérialise le corps de la requête'],
        ['8', 'View / ViewSet', 'Exécute la logique métier'],
        ['9', 'Response', 'Sérialise et retourne la réponse JSON'],
    ]
    t = Table(flow_data, colWidths=[1.2*cm, 5.5*cm, 10.3*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('ALIGN',         (0,0), (0,-1), 'CENTER'),
        ('BACKGROUND',    (0,1), (0,-1), BLUE_LIGHT),
        ('FONTNAME',      (0,1), (0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR',     (0,1), (0,-1), BLUE_DARK),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ── 4. MODÈLES ────────────────────────────────────────────────────────────
    story += section_title('4. Modèles de données', styles)
    story.append(body(
        'Les modèles sont organisés par application. Django gère automatiquement le schéma '
        'de la base de données via les <b>migrations</b>. Toutes les relations utilisent '
        'les FK Django avec des comportements <code>on_delete</code> explicites.', styles))

    # 4.1 accounts
    story.append(sub_title('4.1 Module accounts — Utilisateurs & Sécurité', styles))

    story.append(sub_sub_title('Modèle User (modèle d\'authentification personnalisé)', styles))
    story.append(body(
        'Étend <code>AbstractBaseUser</code> et <code>PermissionsMixin</code> de Django. '
        'Le champ d\'identification principal est <code>email</code> (pas username). '
        'Le système de rôles est implémenté via un champ <code>CharField</code> à choix.', styles))
    story.append(sp(0.15))
    user_fields = [
        ['Champ', 'Type', 'Description'],
        ['email', 'EmailField (unique)', 'Identifiant principal de connexion'],
        ['username', 'CharField (unique, max=150)', 'Nom d\'affichage'],
        ['role', 'CharField (choices)', 'client | client_societe | advisor | admin'],
        ['is_active', 'BooleanField', 'Activation/désactivation du compte'],
        ['is_staff', 'BooleanField', 'Accès à l\'interface admin Django'],
        ['must_change_password', 'BooleanField', 'Force le changement au prochain login'],
        ['failed_login_attempts', 'IntegerField', 'Compteur tentatives échouées (lockout à 5)'],
        ['lockout_until', 'DateTimeField (nullable)', 'Fin du verrouillage automatique (15 min)'],
        ['temp_password_expires_at', 'DateTimeField (nullable)', 'Expiration mot de passe temporaire (24h)'],
        ['created_at', 'DateTimeField (auto_now_add)', 'Date de création du compte'],
    ]
    t = Table(user_fields, colWidths=[4.5*cm, 5.5*cm, 7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_MID),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(sub_sub_title('Méthodes de sécurité du modèle User', styles))
    story.append(code_block([
        'def is_locked_out(self):',
        '    # Retourne True si le compte est verrouillé (trop de tentatives)',
        '    if self.lockout_until and timezone.now() < self.lockout_until:',
        '        return True',
        '    return False',
        '',
        'def register_failed_attempt(self):',
        '    # Incrémente le compteur; verrouille 15 min si >= 5 échecs',
        '    self.failed_login_attempts += 1',
        '    if self.failed_login_attempts >= 5:',
        '        self.lockout_until = timezone.now() + timedelta(minutes=15)',
        '    self.save(update_fields=["failed_login_attempts", "lockout_until"])',
        '',
        'def reset_failed_attempts(self):',
        '    # Réinitialise après un login réussi',
        '    self.failed_login_attempts = 0',
        '    self.lockout_until = None',
        '    self.save(update_fields=["failed_login_attempts", "lockout_until"])',
    ], styles))
    story.append(sp(0.3))

    story.append(sub_sub_title('Modèle Client', styles))
    story.append(body(
        'Profil étendu lié en OneToOne à User. Contient deux ensembles de champs : '
        'profil individuel (particulier) et profil entreprise (PME). '
        'Les champs entreprise sont <code>nullable</code> pour rester compatibles avec les clients existants.', styles))
    client_fields = [
        ['Champ', 'Type', 'Description'],
        ['user', 'OneToOneField → User', 'Lien vers le compte utilisateur'],
        ['date_naissance', 'DateField (nullable)', 'Date de naissance'],
        ['situation_familiale', 'CharField (choices)', 'single | married | divorced | widowed'],
        ['situation_pro', 'CharField (choices)', 'employed | self_employed | unemployed | retired | student'],
        ['revenus_net', 'DecimalField (12,2)', 'Revenus nets mensuels en DA'],
        ['nb_enfants', 'IntegerField', 'Nombre d\'enfants à charge'],
        ['telephone', 'CharField (max=20)', 'Numéro de téléphone'],
        ['advisor', 'ForeignKey → BankAdvisor (nullable)', 'Conseiller assigné'],
        ['address', 'CharField (max=255)', 'Adresse postale'],
        ['sector', 'ForeignKey → credits.Sector (nullable)', 'Secteur d\'activité (entreprise)'],
        ['company_age_years', 'IntegerField (nullable)', 'Ancienneté de l\'entreprise'],
        ['annual_revenue', 'DecimalField (14,2) (nullable)', 'Chiffre d\'affaires annuel'],
        ['employee_count', 'IntegerField (nullable)', 'Nombre d\'employés'],
        ['primary_need', 'CharField (choices, nullable)', 'investissement|trésorerie|équipement|immobilier|export'],
    ]
    t = Table(client_fields, colWidths=[4.5*cm, 5.5*cm, 7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_MID),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING',   (0,0), (-1,-1), 5),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(sub_sub_title('Modèles BankAdvisor, Administrator, AuditLog, LoginHistory', styles))
    other_models = [
        ['Modèle', 'Champs clés', 'Description'],
        ['BankAdvisor', 'user (OneToOne), matricule (unique), branch', 'Profil du conseiller bancaire avec code matricule et agence'],
        ['Administrator', 'user (OneToOne)', 'Profil administrateur — extension minimale de User'],
        ['AuditLog', 'admin (FK), action (choices), target_user, detail, timestamp', 'Journal immuable de toutes les actions admin (création, suppression, changement rôle, produits)'],
        ['LoginHistory', 'user (FK), ip_address, user_agent, timestamp, success', 'Historique complet de connexions (succès et échecs) avec IP et User-Agent'],
        ['PasswordResetToken', 'user (FK), token (unique), expires_at, used_at', 'Token à usage unique pour reset email (expire dans 1h)'],
        ['ClientNote', 'advisor (FK), client (FK), content, created_at, updated_at', 'Notes CRM du conseiller sur ses clients'],
    ]
    t = Table(other_models, colWidths=[4*cm, 6.5*cm, 6.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier-Bold'),
    ]))
    story.append(t)
    story.append(PageBreak())

    # 4.2 profiles
    story.append(sub_title('4.2 Module profiles — Profil Financier', styles))
    story.append(body(
        'Le <b>FinancialProfile</b> est séparé du Client pour découpler les données '
        'démographiques de la capacité financière. C\'est ce modèle qui alimente '
        'directement le moteur ML lors du questionnaire.', styles))
    story.append(sp(0.15))
    profile_fields = [
        ['Champ', 'Type', 'Description'],
        ['client', 'OneToOneField → Client', 'Lien vers le client propriétaire'],
        ['capacite_epargne', 'DecimalField (10,2)', 'Capacité d\'épargne mensuelle estimée (DA)'],
        ['charges_mensuelles', 'DecimalField (10,2)', 'Total des charges fixes mensuelles (DA)'],
        ['tolerance_risque', 'CharField (choices)', 'Tolérance au risque : low | medium | high'],
        ['produits_detenus', 'JSONField (list)', 'Liste des produits bancaires actuels (ex: ["compte_courant", "livret"])'],
        ['projets', 'JSONField (list)', 'Projets financiers (ex: ["achat_immobilier", "retraite"])'],
        ['priorites', 'JSONField (list)', 'Priorités du client (ex: ["sécurité", "rendement"])'],
        ['segment', 'ForeignKey → ClientSegment (nullable)', 'Segment ML assigné après clustering K-Means'],
        ['updated_at', 'DateTimeField (auto_now)', 'Dernière mise à jour du profil'],
    ]
    t = Table(profile_fields, colWidths=[4.5*cm, 5.5*cm, 7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_MID),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    # 4.3 products
    story.append(sub_title('4.3 Module products — Catalogue Produits', styles))
    prod_fields = [
        ['Champ', 'Type', 'Description'],
        ['nom', 'CharField (max=200)', 'Nom commercial du produit'],
        ['type', 'CharField (choices)', 'epargne | credit | assurance | investissement | retraite'],
        ['taux_interet', 'DecimalField (5,2) nullable', 'Taux d\'intérêt annuel (%)'],
        ['conditions', 'TextField', 'Conditions d\'éligibilité et contractuelles'],
        ['cible_profil', 'CharField (max=200)', 'Description de la cible client (ex: "revenus > 50K, risque faible")'],
        ['description', 'TextField', 'Description marketing complète'],
        ['is_active', 'BooleanField', 'Soft-delete : False = produit retiré sans suppression physique'],
        ['created_at', 'DateTimeField', 'Date de création'],
    ]
    t = Table(prod_fields, colWidths=[4.5*cm, 5.5*cm, 7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_MID),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.2))
    story.append(Paragraph(
        '<b>Note :</b> Le soft-delete (<code>is_active=False</code>) préserve l\'historique '
        'des recommandations passées. Les produits inactifs ne sont pas retournés par défaut '
        'mais restent accessibles pour les admins via le paramètre '
        '<code>?include_inactive=true</code>.',
        styles['note']))
    story.append(sp(0.3))

    # 4.4 recommendations
    story.append(sub_title('4.4 Module recommendations — Recommandations ML', styles))
    rec_fields = [
        ['Modèle', 'Champ', 'Type', 'Description'],
        ['Recommendation', 'client', 'FK → Client', 'Client destinataire'],
        ['Recommendation', 'product', 'FK → BankProduct', 'Produit recommandé'],
        ['Recommendation', 'score_relevance', 'FloatField [0-1]', 'Score de pertinence calculé par le ML'],
        ['Recommendation', 'justification', 'TextField', 'Explication textuelle générée par le moteur'],
        ['Recommendation', 'statut', 'CharField', 'pending | accepted | rejected'],
        ['Recommendation', 'date_generation', 'DateTimeField', 'Horodatage de génération'],
        ['Recommendation', 'date_feedback', 'DateTimeField', 'Horodatage du feedback client'],
        ['Recommendation', 'feedback_comment', 'TextField', 'Commentaire optionnel du client'],
        ['ClientSegment', 'label', 'CharField', 'Nom du segment (ex: "Épargnant prudent")'],
        ['ClientSegment', 'description', 'TextField', 'Caractéristiques du segment'],
        ['ClientSegment', 'centroid', 'JSONField', 'Centroïde K-Means (valeurs moyennes des features)'],
        ['SegmentHistory', 'client', 'FK → Client', 'Client concerné'],
        ['SegmentHistory', 'previous_segment', 'FK → ClientSegment', 'Segment précédent'],
        ['SegmentHistory', 'new_segment', 'FK → ClientSegment', 'Nouveau segment assigné'],
        ['SegmentHistory', 'changed_at', 'DateTimeField', 'Horodatage du changement de segment'],
    ]
    t = Table(rec_fields, colWidths=[3.5*cm, 4*cm, 4*cm, 5.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier-Bold'),
        ('FONTNAME',      (0,1), (1,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    # 4.5 credits
    story.append(sub_title('4.5 Module credits — Offres de Crédit PME', styles))
    cred_fields = [
        ['Modèle', 'Champ', 'Description'],
        ['Sector', 'name, code', 'Secteur d\'activité (Agriculture, BTP, Tech…)'],
        ['CreditOffer', 'title, description', 'Titre et description de l\'offre de crédit'],
        ['CreditOffer', 'min_amount / max_amount', 'Fourchette de montant empruntable (DA)'],
        ['CreditOffer', 'min/max_duration_months', 'Durée de remboursement (mois)'],
        ['CreditOffer', 'interest_rate', 'Taux d\'intérêt annuel (%)'],
        ['CreditOffer', 'target_need', 'Besoin ciblé (investissement, trésorerie…)'],
        ['CreditOffer', 'min_company_age_years', 'Ancienneté minimale requise (filtrage)'],
        ['OfferSector', 'offer (FK), sector (FK)', 'Association M2M entre offres et secteurs éligibles'],
        ['CreditApplication', 'client (FK), offer (FK)', 'Dossier de demande de crédit PME'],
        ['CreditApplication', 'requested_amount / duration', 'Montant et durée demandés'],
        ['CreditApplication', 'status', 'pending | approved | rejected'],
        ['CreditApplication', 'message', 'Message/commentaire du client lors du dépôt'],
    ]
    t = Table(cred_fields, colWidths=[3.5*cm, 5*cm, 8.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_MID),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier-Bold'),
        ('FONTNAME',      (0,1), (1,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ── 5. AUTHENTIFICATION ───────────────────────────────────────────────────
    story += section_title('5. Système d\'authentification & sécurité', styles)
    story.append(body(
        'BankReco implémente une authentification <b>JWT stateless</b> via '
        '<code>djangorestframework-simplejwt</code>. Les API REST utilisent les tokens JWT '
        'tandis que les vues HTML Django utilisent les sessions (les deux coexistent).', styles))
    story.append(sp(0.2))

    story.append(sub_title('Cycle de vie des tokens JWT', styles))
    jwt_data = [
        ['Paramètre', 'Valeur', 'Description'],
        ['ACCESS_TOKEN_LIFETIME', '8 heures', 'Durée de validité du token d\'accès'],
        ['REFRESH_TOKEN_LIFETIME', '7 jours', 'Durée de validité du refresh token'],
        ['ROTATE_REFRESH_TOKENS', 'True', 'Un nouveau refresh token est émis à chaque usage'],
        ['AUTH_HEADER_TYPES', '("Bearer",)', 'Préfixe du header Authorization'],
        ['USER_ID_FIELD', 'id', 'Champ PK inclus dans le payload'],
        ['TOKEN_OBTAIN_SERIALIZER', 'BankRecoTokenObtainPairSerializer', 'Sérialiseur custom (ajoute role, must_change_password)'],
    ]
    t = Table(jwt_data, colWidths=[6*cm, 4*cm, 7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(sub_title('Payload JWT personnalisé', styles))
    story.append(body('Le serializer <code>BankRecoTokenObtainPairSerializer</code> enrichit le payload :', styles))
    story.append(code_block([
        '# Payload JWT retourné à la connexion :',
        '{',
        '    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",',
        '    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",',
        '    "user_id": 42,',
        '    "username": "client_demo",',
        '    "role": "client",               // client | advisor | admin | client_societe',
        '    "must_change_password": false   // true si mot de passe temporaire',
        '}',
    ], styles))
    story.append(sp(0.3))

    story.append(sub_title('Contrôle d\'accès basé sur les rôles (RBAC)', styles))
    rbac_data = [
        ['Rôle', 'Accès API', 'Permissions spéciales'],
        ['admin', 'Toutes les routes', 'CRUD utilisateurs, produits, audit logs, crédit'],
        ['advisor', 'API portfolio, clients, notes, recommandations manuelles', 'Voir les clients assignés uniquement'],
        ['client', 'Profil, questionnaire, recommandations, produits (lecture)', 'Uniquement ses propres données'],
        ['client_societe', 'Idem client + profil entreprise, crédits PME', 'Simulation et dépôt de dossiers crédit'],
    ]
    t = Table(rbac_data, colWidths=[3.5*cm, 7.5*cm, 6*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('BACKGROUND',    (0,1), (0,1), colors.HexColor('#fee2e2')),
        ('BACKGROUND',    (0,2), (0,2), colors.HexColor('#dbeafe')),
        ('BACKGROUND',    (0,3), (0,3), colors.HexColor('#dcfce7')),
        ('BACKGROUND',    (0,4), (0,4), colors.HexColor('#fef9c3')),
        ('FONTNAME',      (0,1), (0,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(sub_title('Mesures de sécurité implémentées', styles))
    security_items = [
        ('Hachage des mots de passe', 'PBKDF2-SHA256 (Django par défaut) — non réversible'),
        ('Protection CSRF', 'Activée pour toutes les vues à base de sessions Django'),
        ('Verrouillage de compte', '5 tentatives échouées → verrouillage automatique 15 minutes'),
        ('Anti-énumération', 'Reset password toujours 200 OK — empêche de deviner les emails valides'),
        ('Tokens à usage unique', 'PasswordResetToken marqué "used_at" après utilisation'),
        ('Expiration des tokens', 'Access 8h | Refresh 7j | Temp password 24h | Reset email 1h'),
        ('Journal d\'audit', 'Toutes les actions admin sont enregistrées avec timestamp et IP'),
        ('Historique connexions', 'Chaque tentative (succès/échec) enregistrée avec IP & User-Agent'),
        ('CORS restrictif', 'Origins autorisées configurables par environnement (dev vs prod)'),
        ('Validation des entrées', 'Tous les champs validés par les serializers DRF avant traitement'),
    ]
    sec_data = [['Mesure', 'Détail']] + [[k, v] for k, v in security_items]
    t = Table(sec_data, colWidths=[5.5*cm, 11.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), colors.HexColor('#dc2626')),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, colors.HexColor('#fff1f2')]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR',     (0,1), (0,-1), colors.HexColor('#991b1b')),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(sub_title('Flux de réinitialisation de mot de passe', styles))
    story.append(body('Deux mécanismes distincts sont disponibles :', styles))
    story.append(bullet('<b>Mot de passe oublié (Forgot Password)</b> : L\'admin ou l\'utilisateur '
        'demande via <code>POST /api/auth/forgot-password/</code>. Un mot de passe temporaire '
        'est généré, stocké haché, et envoyé par email. Il expire dans 24h et force le changement '
        'à la prochaine connexion (<code>must_change_password=True</code>).', styles))
    story.append(bullet('<b>Reset via token</b> : <code>POST /api/auth/password-reset/request/</code> '
        'génère un token aléatoire de 64 caractères (UUID-like), stocké en base avec expiration 1h. '
        'Le lien envoyé par email pointe vers le frontend qui soumet le token à '
        '<code>POST /api/auth/password-reset/confirm/</code>. Le token est invalidé immédiatement '
        'après usage (<code>used_at</code> renseigné).', styles))
    story.append(PageBreak())

    # ── 6. API ENDPOINTS ──────────────────────────────────────────────────────
    story += section_title('6. API REST — Référence des Endpoints', styles)
    story.append(body(
        'Toutes les routes sont préfixées par <b>/api/</b> sauf indication contraire. '
        'L\'authentification JWT est requise par défaut (<code>IsAuthenticated</code>). '
        'La documentation Swagger interactive est accessible à <code>/api/docs/</code>.', styles))
    story.append(sp(0.2))

    story.append(sub_title('6.1 Authentification & Comptes', styles))
    auth_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['POST', '/api/auth/token/', 'Public', 'Connexion — retourne access + refresh JWT'],
        ['POST', '/api/auth/token/refresh/', 'Public', 'Renouvelle l\'access token via refresh token'],
        ['POST', '/api/auth/token/verify/', 'Public', 'Vérifie la validité d\'un token'],
        ['POST', '/api/auth/register/', 'Public', 'Auto-inscription (client / advisor / entreprise)'],
        ['POST', '/api/auth/change-password/', 'JWT requis', 'Change le mot de passe de l\'utilisateur connecté'],
        ['POST', '/api/auth/forgot-password/', 'Public', 'Envoie un mot de passe temporaire par email'],
        ['POST', '/api/auth/password-reset/request/', 'Public', 'Génère et envoie un token de reset (1h)'],
        ['POST', '/api/auth/password-reset/confirm/', 'Public', 'Confirme le reset avec token + nouveau mot de passe'],
    ]
    story.append(api_table(auth_rows))
    story.append(sp(0.3))

    story.append(sub_title('6.2 Profil Client & Questionnaire', styles))
    profile_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['GET', '/api/profile/me/', 'Client', 'Récupère le profil financier du client connecté'],
        ['PATCH', '/api/profile/me/', 'Client', 'Met à jour partiellement le profil financier'],
        ['POST', '/api/profile/questionnaire/', 'Client', 'Soumet le questionnaire complet → déclenche le pipeline ML'],
    ]
    story.append(api_table(profile_rows))
    story.append(sp(0.15))
    story.append(body(
        'Le <b>questionnaire</b> est l\'endpoint central du système ML. Son traitement atomique '
        '(transaction Django) réalise : mise à jour Client + FinancialProfile → appel ML engine '
        '→ mise à jour ClientSegment → enregistrement SegmentHistory → suppression anciennes '
        'recommandations pending → bulk-création des 5 nouvelles recommandations.', styles))
    story.append(sp(0.3))

    story.append(sub_title('6.3 Produits Bancaires', styles))
    prod_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['GET', '/api/products/', 'JWT', 'Liste les produits actifs (filtres: type, include_inactive)'],
        ['GET', '/api/products/<id>/', 'JWT', 'Détail d\'un produit'],
        ['POST', '/api/products/create/', 'Admin', 'Crée un nouveau produit bancaire'],
        ['PATCH', '/api/products/<id>/update/', 'Admin', 'Met à jour un produit + AuditLog automatique'],
        ['DELETE', '/api/products/<id>/delete/', 'Admin', 'Soft-delete (is_active=False) + AuditLog'],
    ]
    story.append(api_table(prod_rows))
    story.append(sp(0.3))

    story.append(sub_title('6.4 Recommandations', styles))
    rec_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['GET', '/api/recommendations/', 'Client', 'Liste les recommandations (paginé, filtre: statut)'],
        ['GET', '/api/recommendations/<id>/', 'Client', 'Détail d\'une recommandation'],
        ['POST', '/api/recommendations/<id>/feedback/', 'Client', 'Soumet un feedback (accept/reject + commentaire)'],
        ['GET', '/api/recommendations/segment/me/', 'Client', 'Segment ML actuellement assigné au client'],
    ]
    story.append(api_table(rec_rows))
    story.append(sp(0.3))

    story.append(sub_title('6.5 Crédits PME', styles))
    cred_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['GET', '/api/sectors/', 'JWT', 'Liste des secteurs d\'activité'],
        ['GET', '/api/credits/company-profile/', 'Société', 'Récupère le profil entreprise du client'],
        ['PATCH', '/api/credits/company-profile/', 'Société', 'Met à jour le profil entreprise'],
        ['GET', '/api/credit-offers/recommended', 'Société', 'Offres recommandées (ML si > 20 dossiers, sinon règles)'],
        ['GET', '/api/credit-offers/<id>/simulate', 'Société', 'Simulation de remboursement (tableau d\'amortissement)'],
        ['POST', '/api/credit-offers/<id>/apply', 'Société', 'Dépose un dossier de crédit'],
    ]
    story.append(api_table(cred_rows))
    story.append(sp(0.3))

    story.append(sub_title('6.6 Dashboard Conseiller', styles))
    adv_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['GET', '/api/advisor/portfolio/', 'Advisor', 'Liste des clients du conseiller avec KPIs'],
        ['GET', '/api/advisor/stats/', 'Advisor', 'Statistiques du portefeuille (segments, risque, recs)'],
        ['GET', '/api/advisor/clients/<id>/', 'Advisor', 'Profil complet + recommandations d\'un client'],
        ['GET', '/api/advisor/clients/<id>/notes/', 'Advisor', 'Récupère les notes CRM sur un client'],
        ['POST', '/api/advisor/clients/<id>/notes/', 'Advisor', 'Crée une note CRM'],
        ['DELETE', '/api/advisor/clients/<id>/notes/<nid>/', 'Advisor', 'Supprime une note CRM'],
        ['POST', '/api/advisor/clients/<id>/recommend/', 'Advisor', 'Pousse une recommandation manuelle'],
        ['GET', '/api/advisor/clients/<id>/segment-history/', 'Advisor', 'Historique des changements de segment ML'],
    ]
    story.append(api_table(adv_rows))
    story.append(sp(0.3))

    story.append(sub_title('6.7 Dashboard Administrateur', styles))
    adm_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['GET', '/api/admin/statistics/', 'Admin', 'KPIs système (mis en cache 30s)'],
        ['GET', '/api/admin/users/', 'Admin', 'Liste paginée avec filtres (role/search/is_active)'],
        ['GET', '/api/admin/users/export/csv/', 'Admin', 'Export CSV de la liste des utilisateurs filtrés'],
        ['POST', '/api/admin/users/create/', 'Admin', 'Crée un utilisateur (individuel ou entreprise)'],
        ['GET', '/api/admin/users/<id>/', 'Admin', 'Détail complet d\'un utilisateur'],
        ['PATCH', '/api/admin/users/<id>/update/', 'Admin', 'Met à jour un utilisateur'],
        ['POST', '/api/admin/users/<id>/toggle/', 'Admin', 'Active / désactive le compte'],
        ['DELETE', '/api/admin/users/<id>/delete/', 'Admin', 'Supprime un utilisateur + AuditLog'],
        ['POST', '/api/admin/users/<id>/change-role/', 'Admin', 'Change le rôle + AuditLog'],
        ['POST', '/api/admin/users/<id>/assign-advisor/', 'Admin', 'Assigne/désassigne un conseiller'],
        ['GET', '/api/admin/users/<id>/login-history/', 'Admin', 'Historique connexions (50 dernières)'],
        ['GET', '/api/admin/advisors/', 'Admin', 'Liste compacte des conseillers (pour UI d\'assignation)'],
        ['GET', '/api/admin/audit-logs/', 'Admin', 'Journal d\'audit filtrable (action/date/admin)'],
        ['GET', '/api/admin/credit-applications/', 'Admin', 'Dossiers de crédit (filtre: status)'],
        ['PATCH', '/api/admin/credit-applications/<id>/', 'Admin', 'Approuve ou rejette un dossier'],
        ['GET/POST', '/api/admin/credit-offers/', 'Admin', 'Liste et création d\'offres de crédit'],
        ['GET/PATCH/DELETE', '/api/admin/credit-offers/<id>/', 'Admin', 'Détail, mise à jour, suppression d\'offre'],
        ['GET/POST', '/api/admin/sectors/', 'Admin', 'Gestion des secteurs d\'activité'],
    ]
    story.append(api_table(adm_rows))
    story.append(sp(0.3))

    story.append(sub_title('Documentation OpenAPI', styles))
    openapi_rows = [
        ['Méthode', 'Endpoint', 'Auth', 'Description'],
        ['GET', '/api/schema/', 'Public', 'Schéma OpenAPI 3.0 (YAML/JSON) auto-généré'],
        ['GET', '/api/docs/', 'Public', 'Interface Swagger UI interactive'],
        ['GET', '/api/redoc/', 'Public', 'Documentation ReDoc (mode lecture)'],
    ]
    story.append(api_table(openapi_rows))
    story.append(PageBreak())

    # ── 7. PIPELINE ML ────────────────────────────────────────────────────────
    story += section_title('7. Pipeline ML — Moteur de Recommandation', styles)
    story.append(body(
        'Le moteur ML est un module externe (<code>ml/</code>) chargé en mémoire par '
        '<code>RecommendationService</code> via un pattern <b>Singleton</b>. '
        'Il implémente deux pipelines distincts : un pour la recommandation individuelle, '
        'un pour le scoring crédit PME.', styles))
    story.append(sp(0.2))

    story.append(sub_title('7.1 Pipeline de recommandation individuelle', styles))
    story.append(body(
        'Déclenché par <code>POST /api/profile/questionnaire/</code>. '
        'Le moteur reçoit un dictionnaire de features client et retourne les 5 produits '
        'les plus pertinents avec score et justification.', styles))
    story.append(sp(0.15))

    story.append(code_block([
        '# Entrée du moteur ML (feature vector)',
        'client_data = {',
        '    "age": 35,',
        '    "revenus_net": 85000,',
        '    "capacite_epargne": 15000,',
        '    "tolerance_risque": "medium",  # low=0, medium=1, high=2',
        '    "nb_enfants": 2,',
        '    "situation_pro": "employed",',
        '    "produits_detenus": ["compte_courant", "livret"],',
        '    "projets": ["achat_immobilier", "education_enfants"],',
        '    "priorites": ["securite", "rendement"],',
        '}',
        '',
        '# Sortie du moteur ML (Top-5 recommandations)',
        '[',
        '    {',
        '        "product_id": 7,',
        '        "score": 0.87,',
        '        "justification": "Votre capacité d\'épargne et votre tolérance...",',
        '        "segment_label": "Épargnant prudent",',
        '    },',
        '    ...',
        ']',
    ], styles))
    story.append(sp(0.3))

    ml_flow = [
        ['Étape', 'Action', 'Composant'],
        ['1', 'Client soumet le questionnaire', 'POST /api/profile/questionnaire/'],
        ['2', 'Validation et désérialisation des données', 'QuestionnaireSerializer (DRF)'],
        ['3', 'Mise à jour atomique (transaction)', 'Client + FinancialProfile (Django ORM)'],
        ['4', 'Construction du vecteur de features', 'views.py — build_client_features()'],
        ['5', 'Chargement du moteur ML (singleton)', 'RecommendationService.get_engine()'],
        ['6', 'Prédiction K-Means + scoring pertinence', 'ml/pipeline/recommendation.py'],
        ['7', 'Mise à jour ClientSegment + SegmentHistory', 'Django ORM (transaction)'],
        ['8', 'Suppression recommandations pending', 'Recommendation.objects.filter(statut="pending").delete()'],
        ['9', 'Bulk-création 5 nouvelles recommandations', 'Recommendation.objects.bulk_create([...])'],
        ['10', 'Retour JSON au frontend', 'Response avec serializer'],
    ]
    t = Table(ml_flow, colWidths=[1.2*cm, 7*cm, 8.8*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), colors.HexColor('#7c3aed')),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, colors.HexColor('#f5f3ff')]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('ALIGN',         (0,0), (0,-1), 'CENTER'),
        ('BACKGROUND',    (0,1), (0,-1), colors.HexColor('#ede9fe')),
        ('FONTNAME',      (0,1), (0,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(sub_title('7.2 Pipeline de crédit PME (ML adaptatif)', styles))
    story.append(body(
        'Le module crédit utilise un système de <b>ML progressif</b> : il commence en mode '
        'règles métier, puis bascule automatiquement vers le ML une fois un seuil de données atteint.', styles))
    story.append(sp(0.15))

    credit_ml = [
        ['Phase', 'Condition', 'Mécanisme', 'Description'],
        ['Phase 1\n(Démarrage)', '< 20 dossiers', 'Règles métier', 'Filtrage par secteur, besoin, ancienneté entreprise'],
        ['Phase 2\n(ML actif)', '≥ 20 dossiers\n+ modèle .pkl', 'ML predict', 'predict.get_recommended_offers() — scoring supervisé'],
        ['Retraining', 'Déclenché async', 'retrain_trigger', 'Réentraînement en arrière-plan à chaque nouveau dossier'],
    ]
    t = Table(credit_ml, colWidths=[2.8*cm, 3*cm, 3.5*cm, 7.7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), colors.HexColor('#ea580c')),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, colors.HexColor('#fff7ed')]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR',     (0,1), (0,-1), ORANGE),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ── 8. MIDDLEWARE & CONFIG ─────────────────────────────────────────────────
    story += section_title('8. Middleware & Configuration Django', styles)
    story.append(body(
        'La configuration Django est splitée en deux fichiers : <code>base.py</code> '
        'contient les paramètres partagés (prod-ready), <code>dev.py</code> surcharge '
        'uniquement ce qui change en développement (<code>DEBUG=True</code>, CORS ouvert).', styles))
    story.append(sp(0.2))

    story.append(sub_title('Stack middleware (dans l\'ordre d\'exécution)', styles))
    mw_data = [
        ['Ordre', 'Middleware', 'Rôle'],
        ['1', 'SecurityMiddleware', 'HSTS, redirect HTTPS, X-Frame-Options, Content-Security-Policy'],
        ['2', 'SessionMiddleware', 'Gestion des sessions (cookies Django)'],
        ['3', 'CorsMiddleware', 'Headers CORS (django-cors-headers) — doit être avant CommonMiddleware'],
        ['4', 'CommonMiddleware', 'URL trailing-slash redirect, Content-Length'],
        ['5', 'CsrfViewMiddleware', 'Validation du token CSRF (vues sessions)'],
        ['6', 'AuthenticationMiddleware', 'Associe request.user à la session courante'],
        ['7', 'MessageMiddleware', 'Flash messages Django (vues HTML)'],
        ['8', 'XFrameOptionsMiddleware', 'Header X-Frame-Options (clickjacking)'],
    ]
    t = Table(mw_data, colWidths=[1.5*cm, 6*cm, 9.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('ALIGN',         (0,0), (0,-1), 'CENTER'),
        ('BACKGROUND',    (0,1), (0,-1), BLUE_LIGHT),
        ('FONTNAME',      (0,1), (0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR',     (0,1), (0,-1), BLUE_DARK),
        ('FONTNAME',      (0,1), (1,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.3))

    story.append(sub_title('Configuration DRF (REST_FRAMEWORK)', styles))
    drf_data = [
        ['Paramètre', 'Valeur', 'Description'],
        ['DEFAULT_AUTHENTICATION_CLASSES', 'JWTAuthentication\nSessionAuthentication', 'Les deux méthodes d\'auth coexistent'],
        ['DEFAULT_PERMISSION_CLASSES', 'IsAuthenticated', 'JWT obligatoire par défaut sur toutes les vues'],
        ['DEFAULT_PAGINATION_CLASS', 'PageNumberPagination', 'Pagination par numéro de page'],
        ['PAGE_SIZE', '20', 'Éléments par page'],
        ['DEFAULT_SCHEMA_CLASS', 'AutoSchema (drf-spectacular)', 'Génération auto OpenAPI 3.0'],
    ]
    t = Table(drf_data, colWidths=[5.5*cm, 5*cm, 6.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ── 9. EMAILS ─────────────────────────────────────────────────────────────
    story += section_title('9. Système d\'emails', styles)
    story.append(body(
        'Le système d\'emails utilise le backend SMTP Django. '
        'En développement, les emails sont affichés dans la console (backend console). '
        'Les templates sont disponibles en versions texte et HTML.', styles))
    story.append(sp(0.2))

    email_data = [
        ['Template', 'Déclencheur', 'Destinataire', 'Contenu'],
        ['account_created.html', 'Admin crée un compte', 'Nouvel utilisateur', 'Identifiants + mot de passe temporaire'],
        ['password_reset.html', 'Demande de reset token', 'Utilisateur', 'Lien de reset (expire 1h) vers le frontend'],
        ['forgot_password.html', 'Mot de passe oublié', 'Utilisateur', 'Nouveau mot de passe temporaire (expire 24h)'],
        ['recommendation_feedback.html', 'Client accepte/rejette une rec.', 'Conseiller assigné', 'Notification avec détail du feedback'],
    ]
    t = Table(email_data, colWidths=[5*cm, 4.5*cm, 3*cm, 4.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
    ]))
    story.append(t)
    story.append(sp(0.2))
    story.append(code_block([
        '# Configuration email (settings/base.py)',
        'EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"',
        'EMAIL_HOST    = config("EMAIL_HOST", default="smtp.gmail.com")',
        'EMAIL_PORT    = config("EMAIL_PORT", default=587, cast=int)',
        'EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)',
        'EMAIL_HOST_USER     = config("EMAIL_HOST_USER")',
        'EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD")',
        'DEFAULT_FROM_EMAIL  = config("DEFAULT_FROM_EMAIL")',
        '',
        '# En développement (settings/dev.py — à activer si besoin) :',
        '# EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"',
    ], styles))
    story.append(PageBreak())

    # ── 10. BASE DE DONNÉES ────────────────────────────────────────────────────
    story += section_title('10. Gestion de la base de données', styles)
    story.append(sub_title('Options de base de données', styles))
    db_data = [
        ['Environnement', 'Engine', 'Configuration', 'Utilisation recommandée'],
        ['Développement', 'SQLite', 'Aucune config (fichier db.sqlite3)', 'Tests locaux, démo PFE'],
        ['Production', 'PostgreSQL 14+', 'Variables .env (DB_NAME, DB_USER…)', 'Déploiement réel, haute charge'],
    ]
    t = Table(db_data, colWidths=[3.5*cm, 3*cm, 5*cm, 5.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
    ]))
    story.append(t)
    story.append(sp(0.25))

    story.append(sub_title('Migrations Django', styles))
    story.append(body(
        'Django gère l\'évolution du schéma via les migrations. '
        'Chaque application possède son dossier <code>migrations/</code>. '
        'Les migrations sont versionnées et chainées (numérotées 0001, 0002…).', styles))
    story.append(code_block([
        '# Commandes migrations',
        'python manage.py makemigrations   # Génère les fichiers de migration',
        'python manage.py migrate          # Applique les migrations en attente',
        'python manage.py showmigrations   # Affiche l\'état de toutes les migrations',
        '',
        '# Migrations existantes par app :',
        'accounts  : 0001_initial → 0002_lockout → 0003_client_advisor → 0004_pwd_reset → 0005_alter',
        'products  : 0001_initial → 0002_alter_options',
        'profiles  : 0001_initial',
        'recommendations : 0001_initial → 0002_feedback_fields',
        'credits   : 0001_initial',
    ], styles))
    story.append(sp(0.25))

    story.append(sub_title('Données de démo (Seeding)', styles))
    story.append(body(
        'Le script <code>seed_data.py</code> peuple la base avec des données réalistes '
        'pour les démonstrations. Il crée : utilisateurs (admin, conseillers, clients), '
        'profils financiers, segments ML, produits bancaires et recommandations variées.', styles))
    story.append(code_block([
        '# Exécution du seed',
        'python seed_data.py',
        '',
        '# Commandes de gestion disponibles',
        'python manage.py create_admin     # Crée un admin par défaut',
        'python manage.py seed_demo        # Crée des données de démo',
    ], styles))
    story.append(PageBreak())

    # ── 11. DÉCISIONS TECHNIQUES ──────────────────────────────────────────────
    story += section_title('11. Décisions techniques clés', styles)
    story.append(body(
        'Cette section documente les choix architecturaux et les compromis effectués '
        'lors de la conception du backend.', styles))
    story.append(sp(0.2))

    decisions = [
        ('Modèle User personnalisé',
         'Django recommande de définir un modèle User custom dès le début. '
         'BankReco utilise <code>email</code> comme identifiant principal (pas username) '
         'et intègre nativement le système de rôles via un <code>CharField</code> plutôt '
         'que les groupes Django — plus simple pour un système à 4 rôles fixes.'),
        ('Séparation Client / FinancialProfile',
         'Les données démographiques (Client) et financières (FinancialProfile) '
         'sont découplées. Cela permet de mettre à jour le profil financier '
         'indépendamment des infos de base, et de charger uniquement ce dont le ML a besoin.'),
        ('Questionnaire comme déclencheur ML',
         'Le ML n\'est déclenché que lorsque le profil est complet (questionnaire soumis). '
         'Cela garantit un vecteur de features complet et évite des recommandations '
         'incohérentes sur des profils partiels.'),
        ('Soft-delete pour les produits',
         '<code>is_active=False</code> au lieu de <code>DELETE</code> SQL. '
         'Préserve l\'intégrité référentielle : les recommandations historiques '
         'restent valides même si le produit est retiré du catalogue.'),
        ('Audit Log immuable',
         'Le modèle AuditLog n\'expose pas d\'endpoint de modification ou suppression. '
         'Toutes les actions admin sensibles (création, suppression, changement rôle) '
         'y sont enregistrées automatiquement via des signaux ou appels explicites.'),
        ('ML adaptatif pour les crédits',
         'Le module crédit démarre en mode règles métier (pas besoin de données historiques) '
         'et bascule automatiquement vers le ML quand ≥ 20 dossiers existent. '
         'Le réentraînement se fait en arrière-plan (fire-and-forget) pour ne pas '
         'bloquer la requête utilisateur.'),
        ('SegmentHistory pour l\'audit ML',
         'Chaque changement de segment K-Means est tracé dans SegmentHistory. '
         'Permet aux conseillers de voir l\'évolution du profil client dans le temps '
         'et de justifier les changements de recommandations.'),
        ('Caching 30s des statistiques admin',
         'Les KPIs du dashboard admin sont des agrégats coûteux. '
         'Un cache TTL de 30 secondes réduit la charge DB pour les admins '
         'qui actualisent fréquemment le dashboard.'),
        ('JSONField pour les listes variables',
         '<code>produits_detenus</code>, <code>projets</code> et <code>priorites</code> '
         'sont des JSONField plutôt que des tables Many-to-Many. '
         'La liste de valeurs est ouverte et évolutive — le JSONField évite '
         'la prolifération de tables de jonction pour ce cas d\'usage.'),
        ('JWT + Sessions en coexistence',
         'Les API React utilisent JWT, les dashboards HTML Django utilisent les sessions. '
         'Les deux mécanismes sont configurés en parallèle dans DRF '
         '(<code>DEFAULT_AUTHENTICATION_CLASSES</code>), sans conflit.'),
    ]

    for i, (title, desc) in enumerate(decisions):
        color = BLUE_LIGHT if i % 2 == 0 else colors.HexColor('#f0fdf4')
        block = Table(
            [[Paragraph(f'<b>{i+1}. {title}</b>', ParagraphStyle('dt',
                fontSize=9, fontName='Helvetica-Bold', textColor=BLUE_DARK))],
             [Paragraph(desc, ParagraphStyle('dd',
                fontSize=8.5, fontName='Helvetica', textColor=BLACK, leading=12))]],
            colWidths=[PAGE_W - 2*MARGIN])
        block.setStyle(TableStyle([
            ('BACKGROUND',    (0,0), (-1,0), color),
            ('BACKGROUND',    (0,1), (-1,1), WHITE),
            ('TOPPADDING',    (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING',   (0,0), (-1,-1), 10),
            ('RIGHTPADDING',  (0,0), (-1,-1), 10),
            ('BOX',           (0,0), (-1,-1), 0.5, BLUE_MID),
        ]))
        story.append(block)
        story.append(sp(0.15))

    story.append(PageBreak())

    # ── 12. ENV ────────────────────────────────────────────────────────────────
    story += section_title('12. Variables d\'environnement (.env)', styles)
    story.append(body(
        'Le fichier <code>.env</code> (non versionné) centralise toute la configuration '
        'sensible. Le module <code>python-decouple</code> le charge automatiquement '
        'au démarrage via <code>config()</code>.', styles))
    story.append(sp(0.2))

    env_data = [
        ['Variable', 'Valeur par défaut', 'Description'],
        ['SECRET_KEY', '— (obligatoire)', 'Clé secrète Django — minimum 50 caractères aléatoires en prod'],
        ['DEBUG', 'True', 'Mode debug — DOIT être False en production'],
        ['ALLOWED_HOSTS', 'localhost,127.0.0.1', 'Domaines autorisés (liste séparée par virgules)'],
        ['USE_POSTGRESQL', 'False', 'False=SQLite, True=PostgreSQL'],
        ['DB_NAME', 'bankreco_db', 'Nom de la base de données PostgreSQL'],
        ['DB_USER', 'postgres', 'Utilisateur PostgreSQL'],
        ['DB_PASSWORD', '— (obligatoire)', 'Mot de passe PostgreSQL'],
        ['DB_HOST', 'localhost', 'Hôte du serveur PostgreSQL'],
        ['DB_PORT', '5432', 'Port PostgreSQL'],
        ['EMAIL_HOST', 'smtp.gmail.com', 'Serveur SMTP pour l\'envoi des emails'],
        ['EMAIL_PORT', '587', 'Port SMTP (587=TLS, 465=SSL, 25=sans chiffrement)'],
        ['EMAIL_HOST_USER', '— (obligatoire)', 'Adresse email expéditrice (ex: noreply@banque.dz)'],
        ['EMAIL_HOST_PASSWORD', '— (obligatoire)', 'Mot de passe SMTP ou App Password Google'],
        ['EMAIL_USE_TLS', 'True', 'Activation TLS (recommandé)'],
        ['DEFAULT_FROM_EMAIL', 'EMAIL_HOST_USER', 'Adresse d\'expédition par défaut'],
        ['FRONTEND_URL', 'http://localhost:5173', 'URL du frontend (incluse dans les liens de reset)'],
    ]
    t = Table(env_data, colWidths=[5*cm, 4.5*cm, 7.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE_DARK),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('FONTNAME',      (0,1), (0,-1), 'Courier'),
        ('BACKGROUND',    (0,2), (-1,2), colors.HexColor('#fef2f2')),  # DEBUG=False warning
        ('BACKGROUND',    (0,8), (-1,8), colors.HexColor('#fef2f2')),  # DB_PASSWORD warning
        ('BACKGROUND',    (0,11), (-1,11), colors.HexColor('#fef2f2')),  # EMAIL_HOST_PASSWORD warning
    ]))
    story.append(t)
    story.append(sp(0.25))

    story.append(code_block([
        '# Exemple de fichier .env complet (développement)',
        'SECRET_KEY=django-insecure-changeme-in-production-use-50-random-chars',
        'DEBUG=True',
        'ALLOWED_HOSTS=localhost,127.0.0.1',
        'USE_POSTGRESQL=False',
        '',
        '# PostgreSQL (décommenter pour la prod)',
        '# USE_POSTGRESQL=True',
        '# DB_NAME=bankreco_db',
        '# DB_USER=bankreco_user',
        '# DB_PASSWORD=strongpassword123',
        '# DB_HOST=localhost',
        '# DB_PORT=5432',
        '',
        '# Email SMTP (Gmail)',
        'EMAIL_HOST=smtp.gmail.com',
        'EMAIL_PORT=587',
        'EMAIL_HOST_USER=votre-email@gmail.com',
        'EMAIL_HOST_PASSWORD=votre-app-password-gmail',
        'EMAIL_USE_TLS=True',
        'DEFAULT_FROM_EMAIL=votre-email@gmail.com',
        '',
        '# Frontend URL (pour les liens dans les emails)',
        'FRONTEND_URL=http://localhost:5173',
    ], styles))

    # Page finale
    story.append(PageBreak())
    story.append(Spacer(1, 4*cm))
    story.append(HRFlowable(width='100%', thickness=2, color=BLUE_MID, spaceAfter=20))
    story.append(Paragraph('FIN DU DOCUMENT TECHNIQUE', ParagraphStyle('end',
        fontSize=18, fontName='Helvetica-Bold',
        textColor=BLUE_DARK, alignment=TA_CENTER, spaceAfter=12)))
    story.append(Paragraph(
        'BankReco — Système de Recommandation Bancaire par Intelligence Artificielle',
        ParagraphStyle('endsub', fontSize=11, fontName='Helvetica',
        textColor=GRAY_TEXT, alignment=TA_CENTER, spaceAfter=8)))
    story.append(Paragraph(
        f'Document généré automatiquement le {datetime.now().strftime("%d/%m/%Y à %H:%M")}',
        ParagraphStyle('enddate', fontSize=9, fontName='Helvetica',
        textColor=GRAY_TEXT, alignment=TA_CENTER)))
    story.append(HRFlowable(width='100%', thickness=2, color=BLUE_MID, spaceBefore=20))

    return story

# ─── ASSEMBLAGE ──────────────────────────────────────────────────────────────
def generate_pdf():
    output_path = r'E:\VFYassin\bankReco\Documentation_Technique_Backend_BankReco.pdf'
    styles = build_styles()

    doc = BaseDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=1.8*cm,
        bottomMargin=1.4*cm,
        title='BankReco — Documentation Technique Backend',
        author='Atallah Yacine',
        subject='Architecture Django REST Framework + ML',
        creator='BankReco PDF Generator',
    )

    # Page de couverture sans header/footer standard
    cover_frame = Frame(0, 0, PAGE_W, PAGE_H, leftPadding=MARGIN, rightPadding=MARGIN,
                        topPadding=0, bottomPadding=1*cm)
    cover_template = PageTemplate(id='cover', frames=[cover_frame],
                                  onPage=draw_cover_footer)

    # Pages intérieures avec header/footer
    content_frame = Frame(MARGIN, 1.2*cm, PAGE_W - 2*MARGIN, PAGE_H - 3.2*cm,
                          leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    content_template = PageTemplate(id='content', frames=[content_frame],
                                    onPage=draw_header_footer)

    doc.addPageTemplates([cover_template, content_template])

    story = []
    story += build_cover(styles)

    # Basculer vers le template avec header/footer
    from reportlab.platypus import NextPageTemplate
    story.append(NextPageTemplate('content'))
    story += build_toc(styles)
    story += build_content(styles)

    doc.build(story)
    return output_path

if __name__ == '__main__':
    print('Génération du PDF en cours...')
    path = generate_pdf()
    print(f'PDF généré avec succès : {path}')
