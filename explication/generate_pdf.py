"""
BankReco — PDF Generator
Convertit les fichiers markdown en PDF stylisés avec ReportLab.
"""
import re
import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white, Color
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether, Flowable
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus.flowables import Preformatted

# ─── Couleurs BH Bank ────────────────────────────────────────────────────────
C_RED       = HexColor('#C8102E')   # Rouge BH Bank
C_BLUE      = HexColor('#1a2035')   # Bleu profond
C_GOLD      = HexColor('#C9A24B')   # Or
C_GRAY_BG   = HexColor('#f8f9fa')   # Fond gris clair
C_GRAY_TEXT = HexColor('#6c757d')   # Texte secondaire
C_BORDER    = HexColor('#dee2e6')   # Bordure
C_CODE_BG   = HexColor('#f1f3f4')   # Fond code
C_CODE_FG   = HexColor('#d63384')   # Texte inline code
C_TABLE_H   = HexColor('#1a2035')   # En-tête de tableau
C_TABLE_ALT = HexColor('#f0f4ff')   # Ligne alternée tableau
C_H2_LINE   = HexColor('#C8102E')   # Ligne sous H2
C_GREEN     = HexColor('#198754')   # Vert (✅)
C_ORANGE    = HexColor('#fd7e14')   # Orange (⚠️)

PAGE_W, PAGE_H = A4
MARGIN = 2.0 * cm


# ─── Styles ──────────────────────────────────────────────────────────────────
def build_styles():
    base = getSampleStyleSheet()

    styles = {
        'h1': ParagraphStyle(
            'H1', fontName='Helvetica-Bold', fontSize=22,
            textColor=C_RED, spaceAfter=4, spaceBefore=20,
            leading=28,
        ),
        'h2': ParagraphStyle(
            'H2', fontName='Helvetica-Bold', fontSize=15,
            textColor=C_BLUE, spaceAfter=6, spaceBefore=16,
            leading=20, borderPadding=(0, 0, 3, 0),
        ),
        'h3': ParagraphStyle(
            'H3', fontName='Helvetica-Bold', fontSize=12,
            textColor=C_GOLD, spaceAfter=4, spaceBefore=10,
            leading=16,
        ),
        'body': ParagraphStyle(
            'Body', fontName='Helvetica', fontSize=10,
            textColor=C_BLUE, leading=15, spaceAfter=6,
            alignment=TA_JUSTIFY,
        ),
        'bullet': ParagraphStyle(
            'Bullet', fontName='Helvetica', fontSize=10,
            textColor=C_BLUE, leading=15, spaceAfter=3,
            leftIndent=16, bulletIndent=4,
        ),
        'bullet2': ParagraphStyle(
            'Bullet2', fontName='Helvetica', fontSize=10,
            textColor=C_BLUE, leading=15, spaceAfter=3,
            leftIndent=32, bulletIndent=20,
        ),
        'code_block': ParagraphStyle(
            'CodeBlock', fontName='Courier', fontSize=8,
            textColor=HexColor('#1a2035'), leading=12,
            backColor=C_CODE_BG, spaceBefore=6, spaceAfter=6,
            leftIndent=8, rightIndent=8, borderPadding=8,
        ),
        'table_header': ParagraphStyle(
            'TH', fontName='Helvetica-Bold', fontSize=9,
            textColor=white, leading=12, alignment=TA_LEFT,
        ),
        'table_cell': ParagraphStyle(
            'TD', fontName='Helvetica', fontSize=9,
            textColor=C_BLUE, leading=12, alignment=TA_LEFT,
        ),
        'caption': ParagraphStyle(
            'Caption', fontName='Helvetica-Oblique', fontSize=8,
            textColor=C_GRAY_TEXT, alignment=TA_CENTER, spaceAfter=4,
        ),
        'hr_line': ParagraphStyle('HR'),
        'blockquote': ParagraphStyle(
            'BQ', fontName='Helvetica-Oblique', fontSize=10,
            textColor=C_GRAY_TEXT, leading=14, spaceAfter=6,
            leftIndent=20, borderPadding=(4, 0, 4, 10),
        ),
    }
    return styles


# ─── Convertir le markdown inline en XML ReportLab ───────────────────────────
def escape_xml(text):
    text = text.replace('&', '&amp;')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    return text

def md_inline(text):
    """Convertit le formatage inline markdown en balises XML ReportLab."""
    # D'abord on échappe les caractères XML sauf nos balises
    # (on fait la substitution sur le texte brut puis on réinjecte les balises)
    parts = []
    # Code inline `...` — traité en premier pour ne pas interférer
    segments = re.split(r'(`[^`]+`)', text)
    result = ''
    for seg in segments:
        if seg.startswith('`') and seg.endswith('`'):
            inner = escape_xml(seg[1:-1])
            result += f'<font name="Courier" size="9" color="#d63384">{inner}</font>'
        else:
            s = escape_xml(seg)
            # Gras **...**
            s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
            # Italique *...*
            s = re.sub(r'\*(.+?)\*', r'<i>\1</i>', s)
            # Lien [text](url) → texte seulement
            s = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', s)
            result += s
    return result


# ─── Parser markdown → flowables ReportLab ───────────────────────────────────
def parse_markdown(md_text, styles):
    flowables = []
    lines = md_text.split('\n')
    i = 0
    total = len(lines)

    def add_spacer(h=0.2):
        flowables.append(Spacer(1, h * cm))

    while i < total:
        line = lines[i]
        stripped = line.strip()

        # ── Saut de ligne vide
        if stripped == '':
            i += 1
            continue

        # ── Ligne horizontale --- ou ===
        if re.match(r'^[-=*]{3,}$', stripped):
            flowables.append(HRFlowable(width='100%', color=C_BORDER, thickness=0.5, spaceAfter=6))
            i += 1
            continue

        # ── H1
        if line.startswith('# ') and not line.startswith('## '):
            text = md_inline(line[2:].strip())
            flowables.append(Spacer(1, 0.4 * cm))
            flowables.append(Paragraph(text, styles['h1']))
            flowables.append(HRFlowable(width='100%', color=C_RED, thickness=2, spaceAfter=8))
            i += 1
            continue

        # ── H2
        if line.startswith('## ') and not line.startswith('### '):
            text = md_inline(line[3:].strip())
            flowables.append(Spacer(1, 0.3 * cm))
            flowables.append(Paragraph(text, styles['h2']))
            flowables.append(HRFlowable(width='100%', color=C_GOLD, thickness=1, spaceAfter=4))
            i += 1
            continue

        # ── H3
        if line.startswith('### '):
            text = md_inline(line[4:].strip())
            flowables.append(Spacer(1, 0.2 * cm))
            flowables.append(Paragraph(text, styles['h3']))
            i += 1
            continue

        # ── H4
        if line.startswith('#### '):
            text = md_inline(line[5:].strip())
            p = ParagraphStyle('H4b', parent=styles['body'],
                               fontName='Helvetica-Bold', fontSize=10,
                               textColor=C_BLUE)
            flowables.append(Paragraph(text, p))
            i += 1
            continue

        # ── Bloc de code ```
        if stripped.startswith('```'):
            code_lines = []
            i += 1
            while i < total and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            # Preformatted est splittable (pas besoin de Table)
            code_text = '\n'.join(code_lines) if code_lines else ' '
            flowables.append(HRFlowable(width='100%', color=C_BORDER, thickness=0.5))
            flowables.append(Preformatted(code_text, styles['code_block']))
            flowables.append(HRFlowable(width='100%', color=C_BORDER, thickness=0.5))
            add_spacer(0.2)
            continue

        # ── Tableau markdown |...|...|
        if stripped.startswith('|') and stripped.endswith('|'):
            table_rows_raw = []
            while i < total and lines[i].strip().startswith('|'):
                table_rows_raw.append(lines[i].strip())
                i += 1
            # Filtrer la ligne séparatrice |---|---|
            rows_clean = [r for r in table_rows_raw
                          if not re.match(r'^\|[-| :]+\|$', r)]
            if not rows_clean:
                continue
            table_data = []
            for ri, row in enumerate(rows_clean):
                cells = [c.strip() for c in row.strip('|').split('|')]
                if ri == 0:
                    # En-tête
                    table_data.append([Paragraph(md_inline(c), styles['table_header']) for c in cells])
                else:
                    table_data.append([Paragraph(md_inline(c), styles['table_cell']) for c in cells])
            if not table_data:
                continue
            ncols = max(len(r) for r in table_data)
            avail = PAGE_W - 2 * MARGIN - 0.4 * cm
            col_w = avail / ncols
            col_widths = [col_w] * ncols
            t = Table(table_data, colWidths=col_widths, repeatRows=1)
            ts = TableStyle([
                ('BACKGROUND',    (0, 0), (-1, 0), C_TABLE_H),
                ('TEXTCOLOR',     (0, 0), (-1, 0), white),
                ('FONTNAME',      (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE',      (0, 0), (-1, 0), 9),
                ('GRID',          (0, 0), (-1, -1), 0.3, C_BORDER),
                ('ROWBACKGROUNDS',(0, 1), (-1, -1), [white, C_TABLE_ALT]),
                ('LEFTPADDING',   (0, 0), (-1, -1), 6),
                ('RIGHTPADDING',  (0, 0), (-1, -1), 6),
                ('TOPPADDING',    (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
            ])
            t.setStyle(ts)
            flowables.append(t)
            add_spacer(0.3)
            continue

        # ── Liste à puces - ou *
        if re.match(r'^[-*] ', stripped) or re.match(r'^  [-*] ', line):
            indent = 'bullet' if not line.startswith('  ') else 'bullet2'
            text = md_inline(stripped[2:])
            flowables.append(Paragraph(f'• {text}', styles[indent]))
            i += 1
            continue

        # ── Liste numérotée 1.
        if re.match(r'^\d+\. ', stripped):
            num = re.match(r'^(\d+)\. ', stripped).group(1)
            text = md_inline(re.sub(r'^\d+\. ', '', stripped))
            flowables.append(Paragraph(f'{num}. {text}', styles['bullet']))
            i += 1
            continue

        # ── Blockquote >
        if stripped.startswith('> '):
            text = md_inline(stripped[2:])
            flowables.append(Paragraph(text, styles['blockquote']))
            i += 1
            continue

        # ── Paragraphe normal
        text = md_inline(stripped)
        if text:
            flowables.append(Paragraph(text, styles['body']))
        i += 1

    return flowables


# ─── Page header / footer ─────────────────────────────────────────────────────
def make_page_decorator(title, is_fr=True):
    def decorator(canvas, doc):
        canvas.saveState()
        w, h = A4

        # ── Header
        canvas.setFillColor(C_BLUE)
        canvas.rect(0, h - 1.4 * cm, w, 1.4 * cm, fill=1, stroke=0)
        canvas.setFillColor(C_RED)
        canvas.rect(0, h - 1.4 * cm, 0.6 * cm, 1.4 * cm, fill=1, stroke=0)
        canvas.setFillColor(white)
        canvas.setFont('Helvetica-Bold', 9)
        canvas.drawString(1.0 * cm, h - 0.85 * cm, 'BankReco')
        canvas.setFont('Helvetica', 8)
        canvas.drawRightString(w - 1.0 * cm, h - 0.85 * cm, title)

        # ── Footer
        canvas.setFillColor(C_BORDER)
        canvas.rect(0, 0, w, 0.8 * cm, fill=1, stroke=0)
        canvas.setFillColor(C_GRAY_TEXT)
        canvas.setFont('Helvetica', 7)
        footer_left = 'BH Bank · PFE 2026'
        footer_right = f'Page {doc.page}'
        canvas.drawString(1.0 * cm, 0.27 * cm, footer_left)
        canvas.drawRightString(w - 1.0 * cm, 0.27 * cm, footer_right)

        # ── Bande dorée en bas
        canvas.setFillColor(C_GOLD)
        canvas.rect(0, 0.8 * cm, w, 0.15 * cm, fill=1, stroke=0)

        canvas.restoreState()
    return decorator


# ─── Page de couverture ───────────────────────────────────────────────────────
def build_cover(is_fr=True):
    flowables = []
    lang = 'FR' if is_fr else 'EN'
    title1 = 'Documentation Technique' if is_fr else 'Technical Documentation'
    title2 = 'Complète' if is_fr else 'Complete'
    subtitle = ('Système de Recommandation de Produits Bancaires\nBH Bank · Tunisie'
                if is_fr else
                'Banking Product Recommendation System\nBH Bank · Tunisia')

    # Espace avant
    flowables.append(Spacer(1, 3 * cm))

    # Badge langue
    badge_style = ParagraphStyle(
        'Badge', fontName='Helvetica-Bold', fontSize=11,
        textColor=white, alignment=TA_CENTER,
        backColor=C_RED, borderPadding=6,
    )
    flowables.append(Paragraph(lang, badge_style))
    flowables.append(Spacer(1, 0.8 * cm))

    # Titre principal
    title_style = ParagraphStyle(
        'CoverTitle', fontName='Helvetica-Bold', fontSize=32,
        textColor=C_BLUE, alignment=TA_CENTER, leading=40,
    )
    flowables.append(Paragraph(title1, title_style))
    title2_style = ParagraphStyle(
        'CoverTitle2', fontName='Helvetica-Bold', fontSize=32,
        textColor=C_RED, alignment=TA_CENTER, leading=40,
    )
    flowables.append(Paragraph(title2, title2_style))
    flowables.append(Spacer(1, 0.5 * cm))

    # Ligne décorative
    flowables.append(HRFlowable(width='60%', color=C_GOLD, thickness=3,
                                 hAlign='CENTER', spaceAfter=0.5 * cm))

    # Sous-titre
    sub_style = ParagraphStyle(
        'CoverSub', fontName='Helvetica', fontSize=13,
        textColor=C_GRAY_TEXT, alignment=TA_CENTER, leading=20,
    )
    flowables.append(Paragraph(subtitle.replace('\n', '<br/>'), sub_style))
    flowables.append(Spacer(1, 2 * cm))

    # Boîte d'infos
    info = [
        ['Version', '1.0.0'],
        ['Backend', 'Django 4.2 + DRF'],
        ['Frontend', 'React 19 + TypeScript'],
        ['ML', 'K-Means + Cosine Similarity'],
        ['Date', '2026-06-06'],
    ]
    info_style = ParagraphStyle(
        'InfoCell', fontName='Helvetica', fontSize=10,
        textColor=C_BLUE, leading=14,
    )
    info_bold = ParagraphStyle(
        'InfoBold', fontName='Helvetica-Bold', fontSize=10,
        textColor=white, leading=14,
    )
    tdata = [[Paragraph(k, info_bold), Paragraph(v, info_style)] for k, v in info]
    t = Table(tdata, colWidths=[5 * cm, 9 * cm], hAlign='CENTER')
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (0, -1), C_BLUE),
        ('BACKGROUND',    (1, 0), (1, -1), C_GRAY_BG),
        ('GRID',          (0, 0), (-1, -1), 0.3, C_BORDER),
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('TOPPADDING',    (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('ROWBACKGROUNDS',(1, 0), (1, -1), [white, C_TABLE_ALT]),
    ]))
    flowables.append(t)
    flowables.append(Spacer(1, 2 * cm))

    # PFE mention
    pfe_style = ParagraphStyle(
        'PFE', fontName='Helvetica-Bold', fontSize=10,
        textColor=C_GOLD, alignment=TA_CENTER,
    )
    pfe_text = ('Projet de Fin d\'Études · Licence Informatique'
                if is_fr else
                'Final Year Project · Computer Science Degree')
    flowables.append(Paragraph(pfe_text, pfe_style))

    flowables.append(PageBreak())
    return flowables


# ─── Génération du PDF ────────────────────────────────────────────────────────
def generate_pdf(md_path, pdf_path, is_fr=True):
    title = ('Documentation Technique Complète — BankReco'
             if is_fr else
             'Complete Technical Documentation — BankReco')

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN + 0.8 * cm,
        bottomMargin=MARGIN,
        title=title,
        author='BankReco PFE 2026',
        subject='Documentation technique BankReco',
    )

    styles = build_styles()

    with open(md_path, encoding='utf-8') as f:
        md_text = f.read()

    # Retirer le frontmatter si présent
    if md_text.startswith('---'):
        md_text = re.sub(r'^---.*?---\s*', '', md_text, flags=re.DOTALL)

    story = []

    # Page de couverture
    story.extend(build_cover(is_fr=is_fr))

    # Contenu
    story.extend(parse_markdown(md_text, styles))

    decorator = make_page_decorator(
        'Documentation Technique' if is_fr else 'Technical Documentation',
        is_fr=is_fr,
    )

    doc.build(story, onFirstPage=decorator, onLaterPages=decorator)
    print(f'[OK] PDF generated: {pdf_path}')


# ─── Main ─────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    base = os.path.dirname(os.path.abspath(__file__))

    generate_pdf(
        md_path=os.path.join(base, 'documentation_fr.md'),
        pdf_path=os.path.join(base, 'BankReco_Documentation_FR.pdf'),
        is_fr=True,
    )

    generate_pdf(
        md_path=os.path.join(base, 'documentation_en.md'),
        pdf_path=os.path.join(base, 'BankReco_Documentation_EN.pdf'),
        is_fr=False,
    )

    print('\nDone! Both PDFs are ready in the explication/ folder.')
