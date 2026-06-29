"""Génération PDF Documentation Technique Frontend BankReco"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, BaseDocTemplate, Frame, PageTemplate, NextPageTemplate
)
from datetime import datetime

PAGE_W, PAGE_H = A4
MARGIN = 2 * cm

BLUE_DARK   = colors.HexColor('#1a2b4a')
BLUE_MID    = colors.HexColor('#2563eb')
BLUE_LIGHT  = colors.HexColor('#dbeafe')
RED_BH      = colors.HexColor('#C8102E')
GOLD        = colors.HexColor('#C9A24B')
GRAY_BG     = colors.HexColor('#f8fafc')
GRAY_BORDER = colors.HexColor('#e2e8f0')
GRAY_TEXT   = colors.HexColor('#475569')
WHITE       = colors.white
BLACK       = colors.HexColor('#0f172a')

def draw_hf(c, doc):
    c.saveState()
    c.setFillColor(RED_BH)
    c.rect(0, PAGE_H - 1.4*cm, PAGE_W, 1.4*cm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 9)
    c.drawString(MARGIN, PAGE_H - 0.9*cm, 'BankReco — Documentation Technique Frontend')
    c.setFont('Helvetica', 8)
    c.drawRightString(PAGE_W - MARGIN, PAGE_H - 0.9*cm, 'React 19 + TypeScript + Vite')
    c.setFillColor(RED_BH)
    c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont('Helvetica', 7.5)
    c.drawString(MARGIN, 0.28*cm, f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}')
    c.drawCentredString(PAGE_W/2, 0.28*cm, 'BH Bank Tunisia — PFE 2025–2026')
    c.drawRightString(PAGE_W - MARGIN, 0.28*cm, f'Page {doc.page}')
    c.restoreState()

def draw_cover_f(c, doc):
    c.saveState()
    c.setFillColor(RED_BH)
    c.rect(0, 0, PAGE_W, 0.9*cm, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont('Helvetica', 7.5)
    c.drawCentredString(PAGE_W/2, 0.28*cm, 'Confidentiel — usage interne')
    c.restoreState()

def S(name, **kw): return ParagraphStyle(name, **kw)

def styles():
    return {
        'h1': S('h1', fontSize=17, fontName='Helvetica-Bold', textColor=RED_BH,
                spaceBefore=16, spaceAfter=8, leading=22),
        'h2': S('h2', fontSize=12, fontName='Helvetica-Bold', textColor=BLUE_DARK,
                spaceBefore=12, spaceAfter=5, leading=16),
        'h3': S('h3', fontSize=10.5, fontName='Helvetica-Bold', textColor=RED_BH,
                spaceBefore=8, spaceAfter=4, leading=14),
        'body': S('body', fontSize=9.5, fontName='Helvetica', textColor=BLACK,
                  leading=14, spaceAfter=4, alignment=TA_JUSTIFY),
        'code': S('code', fontSize=7.8, fontName='Courier', textColor=colors.HexColor('#1e293b'),
                  backColor=colors.HexColor('#f1f5f9'), leading=11.5, spaceAfter=2,
                  leftIndent=8, rightIndent=8, borderPadding=4),
        'bullet': S('bullet', fontSize=9.5, fontName='Helvetica', textColor=BLACK,
                    leading=13, spaceAfter=2, leftIndent=14, firstLineIndent=-10),
        'note': S('note', fontSize=8.5, fontName='Helvetica',
                  textColor=colors.HexColor('#92400e'), backColor=colors.HexColor('#fef3c7'),
                  leading=12, leftIndent=8, spaceAfter=6, borderPadding=5),
        'caption': S('caption', fontSize=8, fontName='Helvetica-Oblique',
                     textColor=GRAY_TEXT, alignment=TA_CENTER, spaceAfter=4),
    }

def sp(h=0.25): return Spacer(1, h*cm)

def hr(color=RED_BH): return HRFlowable(width='100%', thickness=2, color=color, spaceAfter=4)

def tbl(rows, widths, header_color=BLUE_DARK):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), header_color),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,0), 8),
        ('ALIGN',         (0,0), (-1,0), 'CENTER'),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, GRAY_BG]),
        ('FONTNAME',      (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE',      (0,1), (-1,-1), 7.8),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('GRID',          (0,0), (-1,-1), 0.4, GRAY_BORDER),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
    ]))
    return t

def api_tbl(rows):
    mc = {'GET': colors.HexColor('#dcfce7'), 'POST': colors.HexColor('#dbeafe'),
          'PATCH': colors.HexColor('#fef9c3'), 'DELETE': colors.HexColor('#fee2e2'),
          'PUT': colors.HexColor('#fef9c3')}
    widths = [1.6*cm, 7.5*cm, 2.5*cm, 5.4*cm]
    t = Table(rows, colWidths=widths)
    style = [
        ('BACKGROUND',(0,0),(-1,0),BLUE_DARK), ('TEXTCOLOR',(0,0),(-1,0),WHITE),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'), ('FONTSIZE',(0,0),(-1,0),8),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,GRAY_BG]),
        ('FONTNAME',(0,1),(-1,-1),'Helvetica'), ('FONTSIZE',(0,1),(-1,-1),7.5),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'), ('GRID',(0,0),(-1,-1),0.4,GRAY_BORDER),
        ('TOPPADDING',(0,0),(-1,-1),4), ('BOTTOMPADDING',(0,0),(-1,-1),4),
        ('LEFTPADDING',(0,0),(-1,-1),6), ('FONTNAME',(0,1),(0,-1),'Courier-Bold'),
        ('ALIGN',(0,1),(0,-1),'CENTER'),
    ]
    for i, row in enumerate(rows[1:], 1):
        m = row[0] if isinstance(row[0], str) else ''
        if m in mc:
            style.append(('BACKGROUND',(0,i),(0,i),mc[m]))
    t.setStyle(TableStyle(style))
    return t

def code(lines, st):
    joined = '<br/>'.join(
        l.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;') for l in lines)
    return Paragraph(joined, st['code'])

def bullet(text, st):
    return Paragraph(f'• {text}', st['bullet'])

def build_cover(st):
    story = []
    story.append(Spacer(1, 2*cm))
    story.append(Paragraph('BANKRECO', ParagraphStyle('br', fontSize=44,
        fontName='Helvetica-Bold', textColor=RED_BH, alignment=TA_CENTER, spaceAfter=6)))
    story.append(Paragraph('Documentation Technique — Frontend', ParagraphStyle('sub',
        fontSize=16, fontName='Helvetica', textColor=BLUE_DARK, alignment=TA_CENTER, spaceAfter=10)))
    story.append(HRFlowable(width='60%', thickness=2, color=GOLD, hAlign='CENTER', spaceAfter=16))
    story.append(Paragraph('React 19 • TypeScript • Vite • Zustand • React Query • Framer Motion',
        ParagraphStyle('tech', fontSize=10, fontName='Helvetica', textColor=GRAY_TEXT,
        alignment=TA_CENTER, spaceAfter=20)))

    info = [
        ['Projet', 'BankReco — Frontend SPA'],
        ['Framework', 'React 19.2.6 + TypeScript 6.0.2'],
        ['Build Tool', 'Vite 8.0.12 (code splitting manuel)'],
        ['State', 'Zustand 5.0.13 (persistance localStorage)'],
        ['Routing', 'React Router 7.15.0'],
        ['API Client', 'Axios 1.16.0 + React Query 5.100'],
        ['UI', 'Tailwind CSS 3.4.19 + Framer Motion 12'],
        ['Tests E2E', 'Playwright (auth, all_features, demo_flow)'],
        ['i18n', 'i18next 26 — FR (défaut) / EN'],
        ['Date', datetime.now().strftime('%d %B %Y')],
    ]
    t = Table(info, colWidths=[4.5*cm, 12*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(0,-1),RED_BH), ('TEXTCOLOR',(0,0),(0,-1),WHITE),
        ('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),
        ('BACKGROUND',(1,0),(1,-1),WHITE), ('TEXTCOLOR',(1,0),(1,-1),BLUE_DARK),
        ('FONTNAME',(1,0),(1,-1),'Helvetica'),
        ('FONTSIZE',(0,0),(-1,-1),9), ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('TOPPADDING',(0,0),(-1,-1),6), ('BOTTOMPADDING',(0,0),(-1,-1),6),
        ('LEFTPADDING',(0,0),(-1,-1),10),
        ('ROWBACKGROUNDS',(1,0),(1,-1),[WHITE, GRAY_BG]),
        ('GRID',(0,0),(-1,-1),0.5,GRAY_BORDER),
    ]))
    story.append(t)
    story.append(sp(1.2))

    techs = [
        ('React 19', RED_BH), ('TypeScript 6', BLUE_DARK), ('Vite 8', colors.HexColor('#646cff')),
        ('Zustand 5', colors.HexColor('#433e38')), ('React Query', colors.HexColor('#ff4154')),
        ('Tailwind CSS', colors.HexColor('#0ea5e9')), ('Framer Motion', colors.HexColor('#7c3aed')),
        ('React Router', colors.HexColor('#ca4c00')), ('Zod + RHF', colors.HexColor('#16a34a')),
    ]
    rows = []
    row = []
    for i, (label, color) in enumerate(techs):
        cell = Table([[Paragraph(f'<b>{label}</b>', ParagraphStyle('b', fontSize=8,
            fontName='Helvetica-Bold', textColor=WHITE, alignment=TA_CENTER))]],
            colWidths=[(PAGE_W-2*MARGIN)/3])
        cell.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),color),
            ('TOPPADDING',(0,0),(-1,-1),7), ('BOTTOMPADDING',(0,0),(-1,-1),7)]))
        row.append(cell)
        if len(row)==3:
            rows.append(row[:])
            row = []
    if row:
        while len(row)<3: row.append('')
        rows.append(row)
    g = Table(rows, colWidths=[(PAGE_W-2*MARGIN)/3]*3, rowHeights=[1*cm]*len(rows))
    g.setStyle(TableStyle([('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),
        ('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
    story.append(g)
    story.append(PageBreak())
    return story

def build_toc(st):
    story = [hr(), Paragraph('Table des Matières', st['h1']), sp(0.3)]
    items = [
        ('1.', 'Vue d\'ensemble & Stack technique'),
        ('2.', 'Structure du projet'),
        ('3.', 'Gestion de l\'état — Zustand Stores'),
        ('4.', 'Système d\'authentification & routing protégé'),
        ('5.', 'Couche API — Axios + React Query'),
        ('6.', 'Pages & Composants par rôle'),
        ('  6.1', 'Pages d\'authentification'),
        ('  6.2', 'Pages Client individuel'),
        ('  6.3', 'Pages Client Société'),
        ('  6.4', 'Pages Conseiller (Advisor)'),
        ('  6.5', 'Pages Administrateur'),
        ('7.', 'Composants réutilisables'),
        ('8.', 'Internationalisation (i18n)'),
        ('9.', 'Thème & Design System (Tailwind)'),
        ('10.', 'Formulaires — React Hook Form + Zod'),
        ('11.', 'Animations — Framer Motion'),
        ('12.', 'Tests E2E — Playwright'),
        ('13.', 'Build & optimisations de performance'),
    ]
    for num, title in items:
        is_sub = num.strip().startswith(' ')
        p = ParagraphStyle('ti', fontSize=9 if is_sub else 10,
            fontName='Helvetica' if is_sub else 'Helvetica-Bold',
            textColor=GRAY_TEXT if is_sub else BLUE_DARK,
            leading=14 if is_sub else 15, spaceAfter=2,
            leftIndent=14 if is_sub else 0)
        story.append(Paragraph(f'{num}  {title}', p))
    story.append(PageBreak())
    return story

def build_content(st):
    story = []

    # ─── 1. VUE D'ENSEMBLE ────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('1. Vue d\'ensemble & Stack technique', st['h1'])]
    story.append(Paragraph(
        '<b>BankReco Frontend</b> est une SPA (Single Page Application) en <b>React 19</b> '
        'avec <b>TypeScript</b>, conçue pour BH Bank Tunisia. Elle expose 4 espaces distincts '
        '(client, client société, conseiller, administrateur) avec routing protégé par rôle, '
        'recommandations IA, et gestion complète des utilisateurs.', st['body']))
    story.append(sp(0.2))
    stack = [
        ['Catégorie', 'Technologie', 'Version', 'Rôle'],
        ['Framework', 'React', '19.2.6', 'UI déclarative basée sur les composants'],
        ['Langage', 'TypeScript', '6.0.2', 'Typage statique, interfaces, généricité'],
        ['Build', 'Vite', '8.0.12', 'Dev server HMR + build optimisé (code splitting)'],
        ['Style', 'Tailwind CSS', '3.4.19', 'Utility-first CSS + dark mode + thème custom'],
        ['State', 'Zustand', '5.0.13', 'Store global (auth + thème) avec persistance'],
        ['Routing', 'React Router', '7.15.0', 'SPA routing + ProtectedRoute par rôle'],
        ['HTTP', 'Axios', '1.16.0', 'Client HTTP + intercepteurs JWT auto-refresh'],
        ['Cache', 'React Query', '5.100.10', 'Mise en cache des requêtes (staleTime 5min)'],
        ['Formulaires', 'React Hook Form', '7.75.0', 'Gestion formulaires performante (uncontrolled)'],
        ['Validation', 'Zod', '4.4.3', 'Schémas de validation TypeScript-first'],
        ['Animations', 'Framer Motion', '12.38.0', 'Animations déclaratives (fade, slide, scale)'],
        ['Graphiques', 'Recharts', '3.8.1', 'Charts (line, bar, pie, radar) pour dashboards'],
        ['Icônes', 'Lucide React', '1.14.0', 'Bibliothèque d\'icônes SVG'],
        ['i18n', 'i18next', '26.3.1', 'Internationalisation FR/EN (784 clés)'],
        ['Tests', 'Playwright', 'dernière', 'Tests E2E (auth, features, demo flow)'],
    ]
    story.append(tbl(stack, [2.5*cm, 3.5*cm, 2.5*cm, 8.5*cm]))
    story.append(PageBreak())

    # ─── 2. STRUCTURE ─────────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('2. Structure du projet', st['h1'])]
    story.append(code([
        'frontend/',
        '├── src/',
        '│   ├── api/                    # Couche d\'intégration API',
        '│   │   ├── client.ts           # Instance Axios (baseURL, intercepteurs JWT)',
        '│   │   ├── auth.ts             # login(), register(), forgotPassword(), changePassword()',
        '│   │   ├── profile.ts          # getMe(), updateMe(), submitQuestionnaire()',
        '│   │   ├── products.ts         # list(), detail(), create(), update(), delete()',
        '│   │   ├── recommendations.ts  # list(), detail(), feedback(), segmentMe()',
        '│   │   ├── credits.ts          # getSectors(), getCompanyProfile(), simulate(), apply()',
        '│   │   └── admin.ts            # Gestion users, audit, credit-offers, sectors',
        '│   │',
        '│   ├── components/             # Composants réutilisables',
        '│   │   ├── SidebarLayout.tsx   # Layout principal (sidebar + topbar)',
        '│   │   ├── Toast.tsx           # Notifications (success/error/warning/info)',
        '│   │   ├── ErrorBoundary.tsx   # Capture d\'erreurs React',
        '│   │   ├── ConfirmDialog.tsx   # Modal de confirmation',
        '│   │   ├── StepWizard.tsx      # Formulaire multi-étapes avec barre de progression',
        '│   │   ├── PageTransition.tsx  # Transition fade-in entre pages',
        '│   │   ├── KPICard.tsx         # Carte KPI avec icône, tendance, animation',
        '│   │   ├── StatusBadge.tsx     # Badge de statut coloré',
        '│   │   ├── RoleBadge.tsx       # Badge de rôle',
        '│   │   ├── ScoreBar.tsx        # Barre de score animée (0-100%)',
        '│   │   ├── AnimatedCounter.tsx # Compteur animé au scroll',
        '│   │   ├── EmptyState.tsx      # État vide avec icône + action',
        '│   │   ├── SkeletonLoader.tsx  # Placeholder de chargement',
        '│   │   └── ProductTypeIcon.tsx # Icône par type de produit',
        '│   │',
        '│   ├── pages/                  # Pages par espace',
        '│   │   ├── auth/              # LoginPage, RegisterPage, ChangePasswordPage',
        '│   │   ├── client/            # Dashboard, Questionnaire, Profile, ProductDetail, CreditOffers',
        '│   │   ├── advisor/           # AdvisorPortfolio, AdvisorClientDetail',
        '│   │   └── admin/             # AdminDashboard, Users, Products, Credits, AuditLogs',
        '│   │',
        '│   ├── router/',
        '│   │   ├── index.tsx           # Définition de toutes les routes',
        '│   │   └── ProtectedRoute.tsx  # HOC de protection par rôle + expiration JWT',
        '│   │',
        '│   ├── store/',
        '│   │   ├── authStore.ts        # Store auth (user, tokens, login, logout)',
        '│   │   └── themeStore.ts       # Store thème (isDark, toggle)',
        '│   │',
        '│   ├── i18n/',
        '│   │   ├── index.ts            # Config i18next (FR défaut, EN)',
        '│   │   └── locales/',
        '│   │       ├── fr.json         # 784 clés FR',
        '│   │       └── en.json         # 784 clés EN',
        '│   │',
        '│   ├── utils/',
        '│   │   ├── jwt.ts              # decodeToken(), isTokenExpired()',
        '│   │   ├── format.ts           # formatDT(), formatDateFR(), getInitials()',
        '│   │   └── animations.ts       # Variants Framer Motion',
        '│   │',
        '│   ├── styles/',
        '│   │   └── globals.css         # Tailwind directives + classes custom',
        '│   │',
        '│   ├── App.tsx                 # Racine: RouterProvider + QueryClient + Toast + ErrorBoundary',
        '│   └── main.tsx                # Point d\'entrée + enregistrement PWA service worker',
        '│',
        '├── e2e/                        # Tests Playwright',
        '│   ├── auth.spec.ts',
        '│   ├── demo_flow.spec.ts',
        '│   └── all_features.spec.ts',
        '│',
        '├── public/                     # Assets statiques',
        '├── vite.config.ts              # Chunking manuel (charts/motion/router/react)',
        '├── tailwind.config.js          # Palette BH Bank + animations custom',
        '├── tsconfig.json               # ES2023, strict null checks',
        '└── package.json                # Scripts + dépendances',
    ], st))
    story.append(PageBreak())

    # ─── 3. ZUSTAND STORES ────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('3. Gestion de l\'état — Zustand Stores', st['h1'])]
    story.append(Paragraph(
        '<b>Zustand</b> est utilisé pour les deux états globaux : authentification et thème. '
        'Les deux stores sont persistés dans <code>localStorage</code> via le middleware '
        '<code>persist</code> de Zustand.', st['body']))
    story.append(sp(0.2))

    story.append(Paragraph('authStore.ts — Store d\'authentification', st['h2']))
    story.append(code([
        '// Interface AuthUser (payload JWT décodé)',
        'interface AuthUser {',
        '  id: number',
        '  username: string',
        '  role: "client" | "client_societe" | "advisor" | "admin"',
        '  must_change_password: boolean',
        '}',
        '',
        '// État persisté sous la clé "bankreco_auth"',
        'interface AuthState {',
        '  user: AuthUser | null',
        '  accessToken: string | null',
        '  refreshToken: string | null',
        '  login(access: string, refresh: string): void  // décode le JWT + stocke',
        '  logout(): void                                 // vide le store',
        '  updateTokens(access: string, refresh: string): void  // après refresh',
        '  setMustChangePassword(v: boolean): void',
        '}',
    ], st))
    story.append(sp(0.2))

    story.append(Paragraph('themeStore.ts — Store de thème', st['h2']))
    story.append(code([
        '// Persisté sous la clé "bankreco_theme"',
        'interface ThemeState {',
        '  isDark: boolean',
        '  toggle(): void  // applique/retire la classe "dark" sur document.documentElement',
        '}',
    ], st))
    story.append(PageBreak())

    # ─── 4. AUTH & ROUTING ────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('4. Authentification & routing protégé', st['h1'])]
    story.append(Paragraph(
        'L\'authentification est <b>JWT stateless</b>. Le <b>ProtectedRoute</b> valide '
        'le token et le rôle avant chaque rendu de page. '
        'Un intercepteur Axios gère le <b>refresh automatique</b> sur erreur 401.', st['body']))
    story.append(sp(0.2))

    story.append(Paragraph('Flux d\'authentification complet', st['h2']))
    flow = [
        ['Étape', 'Action', 'Composant / Fichier'],
        ['1', 'L\'utilisateur soumet email + password', 'LoginPage.tsx → api/auth.ts login()'],
        ['2', 'POST /api/auth/token/ → {access, refresh}', 'Axios → Django SimpleJWT'],
        ['3', 'Décode le payload JWT (user_id, role, exp…)', 'utils/jwt.ts decodeToken()'],
        ['4', 'Stocke les tokens + user dans Zustand', 'authStore.login()'],
        ['5', 'React Router redirige selon le rôle', 'router/index.tsx → /client ou /admin'],
        ['6', 'Chaque requête API envoie Bearer token', 'api/client.ts intercepteur request'],
        ['7', 'Sur 401 → tente refresh automatique', 'api/client.ts intercepteur response'],
        ['8', 'Si refresh échoue → logout + redirect /login', 'authStore.logout()'],
    ]
    story.append(tbl(flow, [1.2*cm, 6*cm, 9.8*cm], RED_BH))
    story.append(sp(0.3))

    story.append(Paragraph('Routes protégées par rôle', st['h2']))
    routes = [
        ['Rôle', 'Routes accessibles', 'Redirect depuis /'],
        ['client', '/client/dashboard, /client/questionnaire, /client/profile,\n/client/products/:id, /client/credit-offers', '/client/dashboard'],
        ['client_societe', '/client/dashboard, /client/company-questionnaire,\n/client/profile, /client/credit-offers', '/client/dashboard'],
        ['advisor', '/advisor/portfolio, /advisor/clients/:id', '/advisor/portfolio'],
        ['admin', '/admin/dashboard, /admin/users, /admin/users/create,\n/admin/products, /admin/credit-applications,\n/admin/credit-offers, /admin/audit-logs', '/admin/dashboard'],
        ['— (public)', '/login, /register, /change-password, /403, /404', '/login'],
    ]
    t = Table(routes, colWidths=[3*cm, 10.5*cm, 3.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),BLUE_DARK), ('TEXTCOLOR',(0,0),(-1,0),WHITE),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'), ('FONTSIZE',(0,0),(-1,0),8),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,GRAY_BG]),
        ('FONTNAME',(0,1),(-1,-1),'Helvetica'), ('FONTSIZE',(0,1),(-1,-1),7.8),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'), ('GRID',(0,0),(-1,-1),0.4,GRAY_BORDER),
        ('TOPPADDING',(0,0),(-1,-1),5), ('BOTTOMPADDING',(0,0),(-1,-1),5),
        ('LEFTPADDING',(0,0),(-1,-1),7),
        ('FONTNAME',(0,1),(0,-1),'Helvetica-Bold'),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ─── 5. API ───────────────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('5. Couche API — Axios + React Query', st['h1'])]
    story.append(Paragraph(
        'Toutes les requêtes HTTP passent par <code>src/api/client.ts</code> — '
        'une instance Axios préconfigurée avec l\'URL de base Django (<code>http://localhost:8000</code>) '
        'et deux intercepteurs.', st['body']))
    story.append(sp(0.15))
    story.append(code([
        '// api/client.ts — instance Axios configurée',
        'const api = axios.create({ baseURL: "http://localhost:8000" })',
        '',
        '// Intercepteur REQUEST : attache le Bearer token',
        'api.interceptors.request.use(config => {',
        '  const token = useAuthStore.getState().accessToken',
        '  if (token) config.headers.Authorization = `Bearer ${token}`',
        '  return config',
        '})',
        '',
        '// Intercepteur RESPONSE : refresh automatique sur 401',
        'api.interceptors.response.use(',
        '  res => res,',
        '  async err => {',
        '    if (err.response?.status === 401 && !err.config._retry) {',
        '      err.config._retry = true',
        '      try {',
        '        const refresh = useAuthStore.getState().refreshToken',
        '        const { data } = await axios.post("/api/auth/token/refresh/", { refresh })',
        '        useAuthStore.getState().updateTokens(data.access, data.refresh)',
        '        err.config.headers.Authorization = `Bearer ${data.access}`',
        '        return api(err.config)  // Rejoue la requête originale',
        '      } catch { useAuthStore.getState().logout() }',
        '    }',
        '    return Promise.reject(err)',
        '  }',
        ')',
    ], st))
    story.append(sp(0.25))

    story.append(Paragraph('Modules API disponibles', st['h2']))
    api_mods = [
        ['Module', 'Fichier', 'Fonctions principales'],
        ['Auth', 'api/auth.ts', 'login(email,pwd) | register(data) | forgotPassword(email) | changePassword(old,new)'],
        ['Profil', 'api/profile.ts', 'getMe() | updateMe(data) | submitQuestionnaire(data)'],
        ['Produits', 'api/products.ts', 'list(params) | detail(id) | create(data) | update(id,data) | delete(id)'],
        ['Recs', 'api/recommendations.ts', 'list(params) | detail(id) | feedback(id,action,comment) | segmentMe()'],
        ['Crédits', 'api/credits.ts', 'getSectors() | getCompanyProfile() | getRecommended() | simulate(id,data) | apply(id,data)'],
        ['Admin', 'api/admin.ts', 'getStats() | listUsers(params) | createUser(data) | toggleUser(id) | deleteUser(id) | changeRole(id,role) | getAuditLogs() | ...'],
    ]
    story.append(tbl(api_mods, [2.5*cm, 3.5*cm, 11*cm]))
    story.append(sp(0.2))
    story.append(Paragraph(
        '<b>React Query</b> est utilisé pour la mise en cache des données avec <code>staleTime: 5 minutes</code> '
        'et <code>retry: 1</code>. Les mutations (POST/PATCH/DELETE) invalident automatiquement le cache '
        'correspondant via <code>queryClient.invalidateQueries()</code>.', st['body']))
    story.append(PageBreak())

    # ─── 6. PAGES ─────────────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('6. Pages & Composants par rôle', st['h1'])]

    story.append(Paragraph('6.1 Pages d\'authentification', st['h2']))
    auth_pages = [
        ['Page / Fichier', 'Fonctionnalités'],
        ['LoginPage.tsx', 'Formulaire email+password, modal "mot de passe oublié", détection verrouillage compte (403), branding BH Bank, animation Framer Motion'],
        ['RegisterPage.tsx', 'Wizard multi-étapes : sélection du rôle → formulaire dynamique (individuel/entreprise/conseiller), validation Zod'],
        ['ChangePasswordPage.tsx', 'Changement sécurisé avec affichage des exigences de complexité (8 car, maj, chiffre)'],
    ]
    story.append(tbl(auth_pages, [4.5*cm, 12.5*cm]))
    story.append(sp(0.3))

    story.append(Paragraph('6.2 Pages Client individuel', st['h2']))
    client_pages = [
        ['Page / Fichier', 'Fonctionnalités'],
        ['ClientDashboard.tsx', 'Salutation personnalisée, résumé profil, segment IA affiché, top 3 recommandations, KPIs (épargne, risque, complétion profil)'],
        ['QuestionnairePage.tsx', 'Wizard 4 étapes : démographie → finances → projets → priorités. Déclenche le pipeline ML au submit.'],
        ['ProfilePage.tsx', 'Affichage complet du profil + édition inline de la capacité d\'épargne, charges et tolérance au risque'],
        ['ProductDetailPage.tsx', 'Détail produit + score de recommandation affiché via ScoreBar + boutons Accepter/Rejeter avec commentaire'],
        ['CreditOffersPage.tsx', 'Browse des offres de crédit filtrables, simulation de remboursement intégrée'],
    ]
    story.append(tbl(client_pages, [4.5*cm, 12.5*cm]))
    story.append(sp(0.3))

    story.append(Paragraph('6.3 Pages Client Société', st['h2']))
    soc_pages = [
        ['Page / Fichier', 'Fonctionnalités'],
        ['CompanyQuestionnairePage.tsx', 'Questionnaire entreprise : secteur, besoin principal, CA, effectif, ancienneté. Recommande des offres de crédit PME.'],
        ['CreditOffersPage.tsx (shared)', 'Offres crédit recommandées par ML ou règles métier. Simulation d\'amortissement et dépôt de dossier en ligne.'],
    ]
    story.append(tbl(soc_pages, [5*cm, 12*cm]))
    story.append(sp(0.3))

    story.append(Paragraph('6.4 Pages Conseiller (Advisor)', st['h2']))
    adv_pages = [
        ['Page / Fichier', 'Fonctionnalités'],
        ['AdvisorPortfolio.tsx', 'Liste des clients du portefeuille, statistiques (segments, risque), graphique de distribution Recharts, accès rapide aux fiches clients'],
        ['AdvisorClientDetail.tsx', 'Fiche client complète : profil, profil financier, recommandations, historique de segment ML, notes CRM (CRUD), poussée manuelle de recommandation'],
    ]
    story.append(tbl(adv_pages, [5*cm, 12*cm]))
    story.append(sp(0.3))

    story.append(Paragraph('6.5 Pages Administrateur', st['h2']))
    adm_pages = [
        ['Page / Fichier', 'Fonctionnalités'],
        ['AdminDashboard.tsx', 'KPIs système, distribution des rôles (PieChart), types de produits (BarChart), statuts des recommandations, top produits (Recharts)'],
        ['UsersListPage.tsx', 'Gestion complète des utilisateurs : recherche, filtres rôle/statut, pagination, activation, changement rôle, assignation conseiller, export CSV'],
        ['CreateUserPage.tsx', 'Wizard de création : type de compte (individuel/entreprise/conseiller) → formulaire dynamique → envoi email avec mot de passe temporaire'],
        ['ProductsPage.tsx', 'CRUD catalogue produits : création, modification, activation/désactivation (soft-delete), filtres par type'],
        ['CreditOffersAdminPage.tsx', 'Gestion des offres de crédit et des secteurs d\'activité (CRUD complet)'],
        ['CreditApplicationsPage.tsx', 'Révision des dossiers PME : filtres par statut, approbation/rejet avec commentaire'],
        ['AuditLogsPage.tsx', 'Journal d\'audit filtrables par action/date/admin, affichage chronologique avec horodatage'],
    ]
    story.append(tbl(adm_pages, [4.5*cm, 12.5*cm]))
    story.append(PageBreak())

    # ─── 7. COMPOSANTS ────────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('7. Composants réutilisables', st['h1'])]
    comps = [
        ['Composant', 'Props clés', 'Description'],
        ['SidebarLayout', 'children, title', 'Layout principal : sidebar collapsible (desktop/mobile), topbar avec notifications, toggle langue, toggle dark mode'],
        ['Toast', 'message, type, duration', 'Notification auto-disparaissante (success/error/warning/info), positionnée en haut à droite'],
        ['ErrorBoundary', 'fallback', 'Class component React capturant les erreurs enfants avec UI de repli'],
        ['ConfirmDialog', 'isOpen, title, message, onConfirm, onCancel', 'Modal de confirmation avec deux boutons, bloque l\'interaction en arrière-plan'],
        ['StepWizard', 'steps[], currentStep, onNext, onPrev', 'Formulaire multi-étapes avec barre de progression et validation par étape'],
        ['PageTransition', 'children', 'Enveloppe Framer Motion : fade-in de 0.3s à l\'entrée de chaque page'],
        ['KPICard', 'title, value, icon, trend, color', 'Carte métrique avec icône Lucide, tendance haussière/baissière, animation au hover'],
        ['StatusBadge', 'status: pending|accepted|rejected|active|inactive', 'Badge coloré selon le statut (jaune/vert/rouge/vert/gris)'],
        ['RoleBadge', 'role: client|advisor|admin|client_societe', 'Badge coloré par rôle avec label traduit via i18n'],
        ['ScoreBar', 'score: number (0-100)', 'Barre de progression avec dégradé rouge→vert, pourcentage affiché, animation d\'entrée'],
        ['AnimatedCounter', 'target, duration', 'Compteur qui s\'incrémente jusqu\'à la valeur cible lors du scroll (IntersectionObserver)'],
        ['EmptyState', 'icon, title, description, action?', 'État vide illustré avec icône, message et bouton d\'action optionnel'],
        ['SkeletonLoader', 'variant: card|table|text|profile', 'Placeholder de chargement animé (shimmer) selon le type de contenu'],
        ['ProductTypeIcon', 'type: epargne|credit|assurance|investissement|retraite', 'Icône + label coloré par type de produit bancaire'],
    ]
    story.append(tbl(comps, [4*cm, 5.5*cm, 7.5*cm]))
    story.append(PageBreak())

    # ─── 8. i18n ──────────────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('8. Internationalisation (i18n)', st['h1'])]
    story.append(Paragraph(
        'i18next avec le plugin <code>react-i18next</code>. Langue par défaut : <b>Français</b>. '
        'Langue alternative : <b>Anglais</b>. La préférence est persistée sous la clé '
        '<code>bankreco_lang</code> dans localStorage.', st['body']))
    story.append(sp(0.2))
    i18n_sections = [
        ['Namespace / Section', 'Contenu', 'Nb clés approx.'],
        ['common', 'Boutons, labels génériques (save, cancel, loading…)', '~40'],
        ['roles', 'Noms des rôles traduits', '4'],
        ['status', 'Statuts (pending, accepted, rejected…)', '6'],
        ['family_status / job_status', 'Situation familiale et professionnelle', '9'],
        ['risk_levels', 'Tolérance au risque (Faible, Modéré, Élevé)', '3'],
        ['product_types', 'Types de produits bancaires', '5'],
        ['nav', 'Libellés du menu de navigation', '~15'],
        ['login / register', 'Pages d\'authentification', '~60'],
        ['admin_dashboard', 'Dashboard administrateur (KPIs, labels)', '~80'],
        ['client_dashboard', 'Dashboard client (recommandations, segments)', '~60'],
        ['advisor_portfolio', 'Portefeuille conseiller', '~40'],
        ['users_page', 'Gestion utilisateurs', '~50'],
        ['products_page', 'Catalogue produits', '~30'],
        ['audit_page', 'Journal d\'audit', '~20'],
        ['questionnaire', 'Questionnaire client (questions, options)', '~100'],
        ['Total', '784 clés de traduction (FR + EN)', '784'],
    ]
    story.append(tbl(i18n_sections, [5.5*cm, 8.5*cm, 3*cm]))
    story.append(sp(0.2))
    story.append(code([
        '// Utilisation dans les composants',
        'import { useTranslation } from "react-i18next"',
        '',
        'const { t, i18n } = useTranslation()',
        't("common.save")                    // → "Enregistrer" / "Save"',
        't("roles.advisor")                  // → "Conseiller" / "Advisor"',
        't("status.pending")                 // → "En attente" / "Pending"',
        '',
        '// Changement de langue',
        'i18n.changeLanguage("en")  // bascule vers l\'anglais',
    ], st))
    story.append(PageBreak())

    # ─── 9. DESIGN SYSTEM ─────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('9. Thème & Design System (Tailwind)', st['h1'])]
    story.append(Paragraph(
        'Le Design System est défini dans <code>tailwind.config.js</code> avec la palette '
        'de couleurs de <b>BH Bank Tunisia</b>. Le dark mode est géré par la classe CSS '
        '<code>dark</code> appliquée sur <code>document.documentElement</code>.', st['body']))
    story.append(sp(0.2))

    palette = [
        ['Token', 'Hex', 'Usage'],
        ['primary (red)', '#C8102E', 'Couleur de marque BH Bank — boutons primaires, badges actifs, accents'],
        ['deep-blue', '#1E3A5F', 'Sidebar, headers, éléments structurants'],
        ['gold', '#C9A24B', 'Accents premium, lignes décoratives, highlights'],
        ['surface-1', '#F7F8FB', 'Fond de page principal'],
        ['surface-2', '#EEF1F6', 'Cartes, sections surélevées'],
        ['surface-3', '#FBFBFD', 'Fond modal, overlay clair'],
    ]
    story.append(tbl(palette, [3*cm, 3*cm, 11*cm], RED_BH))
    story.append(sp(0.2))

    story.append(Paragraph('Classes utilitaires custom définies dans globals.css', st['h2']))
    classes = [
        ['Classe', 'Description'],
        ['.btn-primary', 'Bouton rouge BH Bank avec hover + focus ring'],
        ['.btn-outline', 'Bouton bordure avec hover fill rouge'],
        ['.glass', 'Effet verre frosted (backdrop-blur, bg-white/70)'],
        ['.glass-dark', 'Variante dark mode du glass'],
        ['.skeleton', 'Placeholder animé shimmer (gradient animé)'],
        ['.sidebar-link', 'Lien de navigation sidebar avec états active/hover'],
        ['.card-hover', 'Ombre + léger translateY(-2px) au hover'],
        ['.gradient-primary', 'Dégradé rouge → rouge foncé (boutons premium)'],
        ['.glow-red', 'Box-shadow rouge lumineux pour éléments actifs'],
    ]
    story.append(tbl(classes, [4*cm, 13*cm]))
    story.append(sp(0.2))

    story.append(Paragraph('Animations Tailwind personnalisées', st['h2']))
    anims = [
        ['Animation', 'Durée', 'Usage'],
        ['shimmer', '1.5s infinite', 'Skeleton loader (background-position animé)'],
        ['float', '3s ease-in-out infinite', 'Éléments flottants (illustrations)'],
        ['pulse-glow', '2s ease-in-out infinite', 'Indicateurs d\'état actif'],
        ['fade-up', '0.5s ease-out', 'Entrée de section avec montée'],
        ['fade-in', '0.3s ease-out', 'Apparition douce de composants'],
        ['slide-in-right', '0.4s ease-out', 'Sidesheets, panneaux latéraux'],
        ['gradient-x', '3s ease infinite', 'Dégradés animés en arrière-plan'],
    ]
    story.append(tbl(anims, [4*cm, 4*cm, 9*cm]))
    story.append(PageBreak())

    # ─── 10. FORMULAIRES ──────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('10. Formulaires — React Hook Form + Zod', st['h1'])]
    story.append(Paragraph(
        'Tous les formulaires utilisent <b>React Hook Form</b> (mode uncontrolled pour la performance) '
        'avec validation <b>Zod</b> via <code>@hookform/resolvers/zod</code>.', st['body']))
    story.append(sp(0.2))
    story.append(code([
        '// Pattern standard dans les composants',
        'import { useForm } from "react-hook-form"',
        'import { zodResolver } from "@hookform/resolvers/zod"',
        'import { z } from "zod"',
        '',
        '// 1. Définir le schéma Zod',
        'const loginSchema = z.object({',
        '  email: z.string().email("Email invalide"),',
        '  password: z.string().min(8, "Minimum 8 caractères"),',
        '})',
        'type LoginForm = z.infer<typeof loginSchema>',
        '',
        '// 2. Initialiser le formulaire',
        'const { register, handleSubmit, formState: { errors, isSubmitting } }',
        '  = useForm<LoginForm>({ resolver: zodResolver(loginSchema) })',
        '',
        '// 3. Soumission typée',
        'const onSubmit = async (data: LoginForm) => {',
        '  await api.auth.login(data.email, data.password)',
        '}',
        '',
        '// 4. Affichage des erreurs',
        '{errors.email && <p className="text-red-500">{errors.email.message}</p>}',
    ], st))
    story.append(sp(0.25))

    story.append(Paragraph('Formulaires complexes du projet', st['h2']))
    forms = [
        ['Formulaire', 'Validation', 'Complexité'],
        ['LoginPage', 'email valide, password requis', 'Simple (2 champs)'],
        ['RegisterPage', 'Selon rôle : champs conditionnels, confirmPassword', 'Wizard multi-étapes'],
        ['QuestionnairePage', 'Données démographiques + financières + JSON arrays', 'Wizard 4 étapes'],
        ['CompanyQuestionnairePage', 'Secteur obligatoire, CA > 0, ancienneté ≥ 0', 'Wizard 3 étapes'],
        ['CreateUserPage (admin)', 'Selon type : individuel/entreprise/conseiller', 'Wizard dynamique'],
        ['ChangePasswordPage', 'old ≠ new, new == confirm, min 8 car + maj + chiffre', 'Simple (3 champs, règles fortes)'],
    ]
    story.append(tbl(forms, [4.5*cm, 7*cm, 5.5*cm]))
    story.append(PageBreak())

    # ─── 11. ANIMATIONS ───────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('11. Animations — Framer Motion', st['h1'])]
    story.append(code([
        '// utils/animations.ts — Variants réutilisables',
        '',
        'export const fadeUp = {',
        '  hidden: { opacity: 0, y: 20 },',
        '  visible: { opacity: 1, y: 0, transition: { duration: 0.4 } }',
        '}',
        '',
        'export const staggerContainer = {',
        '  hidden: {}, visible: { transition: { staggerChildren: 0.1 } }',
        '}',
        '',
        'export const scaleIn = {',
        '  hidden: { opacity: 0, scale: 0.95 },',
        '  visible: { opacity: 1, scale: 1, transition: { duration: 0.3 } }',
        '}',
        '',
        '// Utilisation dans les pages',
        '<motion.div variants={fadeUp} initial="hidden" animate="visible">',
        '  <KPICard ... />',
        '</motion.div>',
        '',
        '// Transition de page',
        '<PageTransition>  // wraps chaque page avec fade-in 0.3s',
        '  <ClientDashboard />',
        '</PageTransition>',
    ], st))
    story.append(PageBreak())

    # ─── 12. TESTS E2E ────────────────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('12. Tests E2E — Playwright', st['h1'])]
    story.append(Paragraph(
        'Playwright est utilisé pour les tests de bout en bout. '
        'Les tests couvrent les flux critiques de l\'application.', st['body']))
    story.append(sp(0.2))
    tests = [
        ['Fichier', 'Couverture'],
        ['e2e/auth.spec.ts', 'Login valide, login invalide, verrouillage compte, déconnexion, redirect par rôle'],
        ['e2e/demo_flow.spec.ts', 'Flux complet client : login → questionnaire → recommandations → feedback'],
        ['e2e/all_features.spec.ts', 'Toutes les fonctionnalités par rôle : client, advisor, admin'],
    ]
    story.append(tbl(tests, [5*cm, 12*cm]))
    story.append(sp(0.2))
    story.append(code([
        '# Commandes d\'exécution',
        'npm run test:e2e           # Headless (CI)',
        'npm run test:e2e:ui        # Mode UI Playwright (débogage)',
        'npm run test:e2e:headed    # Mode headed (navigateur visible)',
    ], st))
    story.append(PageBreak())

    # ─── 13. BUILD & PERFORMANCE ──────────────────────────────────────────────
    story += [hr(RED_BH), Paragraph('13. Build & optimisations de performance', st['h1'])]
    story.append(Paragraph(
        'Vite génère des chunks séparés pour optimiser le chargement initial et exploiter '
        'le cache navigateur. Les dépendances volumineuses sont isolées.', st['body']))
    story.append(sp(0.2))
    chunks = [
        ['Chunk', 'Contenu', 'Raison'],
        ['charts', 'recharts + d3', 'Uniquement sur les pages avec graphiques'],
        ['motion', 'framer-motion', 'Isolé car volumineux (~150KB)'],
        ['router', 'react-router-dom', 'Séparé pour mise en cache indépendante'],
        ['react-vendor', 'react + react-dom + scheduler', 'Stable entre versions, mise en cache longue'],
        ['vendor', 'Reste des node_modules', 'Bundle de dépendances tierces'],
        ['index', 'Code applicatif (src/)', 'Bundle principal minimal'],
    ]
    story.append(tbl(chunks, [3*cm, 5.5*cm, 8.5*cm]))
    story.append(sp(0.2))
    scripts = [
        ['Script', 'Commande', 'Description'],
        ['dev', 'npm run dev', 'Serveur Vite avec HMR (Hot Module Replacement)'],
        ['build', 'npm run build', 'TypeScript check + build optimisé → dist/'],
        ['build:strict', 'npm run build:strict', 'Type-check complet avant build (strict mode)'],
        ['preview', 'npm run preview', 'Prévisualisation locale du bundle de prod'],
        ['lint', 'npm run lint', 'ESLint sur tout le code TypeScript'],
        ['test:e2e', 'npm run test:e2e', 'Tests Playwright headless'],
    ]
    story.append(tbl(scripts, [3*cm, 4*cm, 10*cm]))
    story.append(sp(0.3))

    # Page finale
    story.append(PageBreak())
    story.append(Spacer(1, 4*cm))
    story.append(HRFlowable(width='100%', thickness=2, color=RED_BH, spaceAfter=20))
    story.append(Paragraph('FIN DU DOCUMENT TECHNIQUE — FRONTEND', ParagraphStyle('end',
        fontSize=18, fontName='Helvetica-Bold', textColor=RED_BH, alignment=TA_CENTER, spaceAfter=12)))
    story.append(Paragraph('React 19 + TypeScript + Vite + Tailwind + Zustand',
        ParagraphStyle('endsub', fontSize=11, fontName='Helvetica',
        textColor=GRAY_TEXT, alignment=TA_CENTER, spaceAfter=8)))
    story.append(Paragraph(f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}',
        ParagraphStyle('enddate', fontSize=9, fontName='Helvetica',
        textColor=GRAY_TEXT, alignment=TA_CENTER)))
    story.append(HRFlowable(width='100%', thickness=2, color=RED_BH, spaceBefore=20))
    return story

def generate():
    out = r'E:\VFYassin\bankReco\Documentation_Technique_Frontend_BankReco.pdf'
    st = styles()
    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=1.8*cm, bottomMargin=1.4*cm,
        title='BankReco — Documentation Technique Frontend', author='Atallah Yacine')
    cover_frame = Frame(0, 0, PAGE_W, PAGE_H, leftPadding=MARGIN, rightPadding=MARGIN,
                        topPadding=0, bottomPadding=1*cm)
    content_frame = Frame(MARGIN, 1.2*cm, PAGE_W-2*MARGIN, PAGE_H-3.2*cm,
                          leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id='cover', frames=[cover_frame], onPage=draw_cover_f),
        PageTemplate(id='content', frames=[content_frame], onPage=draw_hf),
    ])
    story = build_cover(st)
    story.append(NextPageTemplate('content'))
    story += build_toc(st)
    story += build_content(st)
    doc.build(story)
    return out

if __name__ == '__main__':
    print('Génération PDF Frontend...')
    p = generate()
    print(f'OK: {p}')
