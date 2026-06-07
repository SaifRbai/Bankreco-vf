# BankReco — Documentation Technique Complète

> **Version :** 1.0.0 · **Backend :** Django 4.2 + DRF · **Frontend :** React 19 + TypeScript · **Base de données :** SQLite (dev) / PostgreSQL (prod)
> **Projet :** PFE — Recommandation de produits bancaires · BH Bank · 2026

---

## 1. Vue d'ensemble du projet

**BankReco** est une application web complète de **recommandation de produits financiers personnalisés** pour la BH Bank (Banque de l'Habitat, Tunisie). Elle exploite un moteur d'intelligence artificielle (K-Means + similarité cosinus) pour analyser le profil financier des clients et leur recommander les produits bancaires les plus adaptés.

### Capacités principales

| Domaine | Description |
|---|---|
| **Authentification** | JWT (access + refresh tokens), verrouillage brute-force, mot de passe temporaire |
| **Gestion des utilisateurs** | CRUD complet avec 3 rôles : admin / advisor / client |
| **Profil financier** | Questionnaire multi-étapes, segmentation ML automatique |
| **Recommandations** | Génération automatique par IA, feedback client (accepter/refuser) |
| **Espace Admin** | Dashboard KPIs, gestion produits, journal d'audit, statistiques |
| **Espace Conseiller** | Portefeuille clients, détail client, historique recommandations |
| **Espace Client** | Dashboard recommandations, profil, questionnaire, détail produit |
| **Emails transactionnels** | Création de compte, mot de passe oublié, réinitialisation |
| **Internationalisation** | Interface complète en Français et Anglais (react-i18next) |
| **Mode sombre** | Dark/light theme avec persistance localStorage |

---

## 2. Architecture générale

### 2.1 Schéma haut niveau

```
┌─────────────────────────────────────────────────────────┐
│                    NAVIGATEUR WEB                       │
│              React 19 + TypeScript + Vite               │
│         (Port 5173 en développement)                    │
└────────────────────────┬────────────────────────────────┘
                         │  HTTP/REST (JSON)
                         │  JWT dans Authorization header
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  BACKEND DJANGO 4.2                     │
│           Django REST Framework (DRF)                   │
│         (Port 8000 en développement)                    │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  │
│  │  Auth    │  │  API     │  │   ML Pipeline        │  │
│  │  JWT     │  │  Views   │  │ K-Means + Cosinus    │  │
│  └──────────┘  └──────────┘  └──────────────────────┘  │
└────────────────────────┬────────────────────────────────┘
                         │  Django ORM
                         ▼
┌─────────────────────────────────────────────────────────┐
│               BASE DE DONNÉES                           │
│    SQLite (développement) / PostgreSQL (production)     │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Architecture en couches

| Couche | Rôle | Emplacement |
|---|---|---|
| **Routing** | Mappe les URLs vers les vues | `backend/bankreco/urls.py` + `apps/*/urls*.py` |
| **Views / API** | Logique métier, validation, réponses | `backend/apps/*/views*.py` |
| **Serializers** | Conversion modèles ↔ JSON | `backend/apps/*/serializers*.py` |
| **Models** | Structure des données, règles métier | `backend/apps/*/models.py` |
| **Middleware** | CORS, authentification JWT | `settings/base.py` + simplejwt |
| **ML Pipeline** | Segmentation + scoring | `ml/pipeline/` |
| **Frontend Pages** | Interface utilisateur React | `frontend/src/pages/` |
| **Frontend API** | Appels HTTP vers le backend | `frontend/src/api/` |
| **Frontend Store** | État global (Zustand) | `frontend/src/store/` |

---

## 3. Stack technologique

### Backend

| Technologie | Version | Rôle | Fichier clé |
|---|---|---|---|
| **Python** | 3.10+ | Langage de programmation | — |
| **Django** | 4.2.16 | Framework web principal | `backend/bankreco/settings/` |
| **Django REST Framework** | 3.14.0 | Construction des APIs REST | `apps/*/views*.py` |
| **djangorestframework-simplejwt** | 5.3.1 | Authentification JWT | `serializers_jwt.py` |
| **django-cors-headers** | 4.3.1 | Autorisation CORS (React ↔ Django) | `settings/base.py` |
| **drf-spectacular** | ≥0.29 | Documentation API (Swagger/ReDoc) | `urls.py` |
| **python-decouple** | 3.8 | Variables d'environnement (.env) | `settings/base.py` |
| **scikit-learn** | — | Machine Learning (K-Means) | `ml/pipeline/` |
| **pandas** | — | Manipulation de données ML | `ml/pipeline/` |
| **psycopg** | — | Driver PostgreSQL | `settings/base.py` |

### Frontend

| Technologie | Version | Rôle | Fichier clé |
|---|---|---|---|
| **React** | 19 | Framework UI composants | `frontend/src/` |
| **TypeScript** | — | Typage statique de JavaScript | `*.tsx`, `*.ts` |
| **Vite** | — | Bundler ultra-rapide (remplace Webpack) | `frontend/vite.config.ts` |
| **TailwindCSS** | — | Framework CSS utilitaire | `tailwind.config.js` |
| **Framer Motion** | — | Animations fluides | tous les composants |
| **Zustand** | — | Gestion d'état global (léger) | `frontend/src/store/` |
| **React Router DOM** | — | Navigation entre pages | `frontend/src/main.tsx` |
| **Axios** | — | Client HTTP (appels API) | `frontend/src/api/` |
| **React Hook Form** | — | Gestion des formulaires | pages `auth/`, `admin/` |
| **Zod** | — | Validation des schémas de données | pages avec formulaires |
| **react-i18next** | — | Internationalisation FR/EN | `frontend/src/i18n/` |
| **Recharts** | — | Graphiques (bar, pie, radar) | `AdminDashboard.tsx` |
| **Lucide React** | — | Bibliothèque d'icônes | tous les composants |

---

## 4. Structure des fichiers

```
bankReco/
│
├── backend/                          ← Application Django
│   ├── manage.py                     ← Commandes Django (migrate, runserver...)
│   ├── requirements.txt              ← Dépendances Python
│   ├── db.sqlite3                    ← Base de données SQLite (développement)
│   │
│   ├── bankreco/                     ← Configuration principale Django
│   │   ├── settings/
│   │   │   ├── base.py               ← Paramètres communs (DB, JWT, email, CORS)
│   │   │   ├── development.py        ← Paramètres dev (DEBUG=True)
│   │   │   └── production.py         ← Paramètres prod (sécurité renforcée)
│   │   ├── urls.py                   ← Routes principales (point d'entrée URL)
│   │   └── wsgi.py                   ← Interface serveur WSGI (déploiement)
│   │
│   ├── apps/
│   │   ├── accounts/                 ← Gestion utilisateurs et authentification
│   │   │   ├── models.py             ← User, Client, BankAdvisor, PasswordResetToken, AuditLog
│   │   │   ├── views.py              ← Login/logout session (vues HTML classiques)
│   │   │   ├── api_views.py          ← ChangePasswordAPIView (API REST)
│   │   │   ├── views_password_reset.py ← ForgotPasswordView, PasswordResetRequestView
│   │   │   ├── serializers_jwt.py    ← BankRecoTokenSerializer (JWT custom)
│   │   │   ├── utils.py              ← generate_temp_password(), send_account_creation_email()
│   │   │   ├── decorators.py         ← @admin_required, @advisor_required, @client_required
│   │   │   ├── urls.py               ← Routes vues HTML (login, logout, change-password)
│   │   │   ├── urls_password_reset.py← Routes API reset password + forgot password
│   │   │   └── migrations/           ← Historique des changements de schéma DB
│   │   │
│   │   ├── dashboard/                ← KPIs, statistiques, vues advisor/admin
│   │   │   ├── views.py              ← AdminStatsView, AdvisorPortfolioStatsView
│   │   │   ├── admin_urls.py         ← Routes API admin (/api/admin/...)
│   │   │   └── advisor_urls.py       ← Routes API advisor (/api/advisor/...)
│   │   │
│   │   ├── profiles/                 ← Profil financier client
│   │   │   ├── models.py             ← FinancialProfile (épargne, charges, risque...)
│   │   │   ├── views.py              ← API profil (GET/PUT)
│   │   │   └── serializers.py        ← Sérialisation du profil financier
│   │   │
│   │   ├── products/                 ← Catalogue de produits bancaires
│   │   │   ├── models.py             ← Product (nom, type, taux, conditions...)
│   │   │   ├── views.py              ← CRUD produits (admin), liste (client)
│   │   │   └── serializers.py        ← Sérialisation produit
│   │   │
│   │   └── recommendations/          ← Moteur de recommandation IA
│   │       ├── models.py             ← Recommendation, ClientSegment
│   │       ├── views.py              ← Génération + feedback recommandations
│   │       └── serializers.py        ← Sérialisation recommandation
│   │
│   └── templates/
│       └── email/                    ← Templates HTML pour les emails
│           ├── account_created.html  ← Email création de compte
│           ├── forgot_password.html  ← Email mot de passe temporaire
│           └── password_reset.html   ← Email lien réinitialisation
│
├── frontend/                         ← Application React
│   ├── package.json                  ← Dépendances npm
│   ├── vite.config.ts                ← Configuration Vite
│   ├── tailwind.config.js            ← Configuration TailwindCSS
│   ├── tsconfig.json                 ← Configuration TypeScript
│   │
│   └── src/
│       ├── main.tsx                  ← Point d'entrée React + routes React Router
│       ├── api/
│       │   ├── client.ts             ← Instance Axios avec intercepteurs JWT
│       │   ├── auth.ts               ← authApi (login, changePassword, forgotPassword)
│       │   ├── products.ts           ← productsApi (liste, détail, CRUD)
│       │   └── recommendations.ts    ← recommendationsApi (liste, feedback)
│       ├── store/
│       │   ├── authStore.ts          ← État global auth (Zustand + localStorage)
│       │   └── themeStore.ts         ← État global thème dark/light
│       ├── pages/
│       │   ├── auth/
│       │   │   ├── LoginPage.tsx     ← Page de connexion + modal mot de passe oublié
│       │   │   └── ChangePasswordPage.tsx ← Changement de mot de passe obligatoire
│       │   ├── admin/
│       │   │   ├── AdminDashboard.tsx    ← KPIs, graphiques, alertes
│       │   │   ├── UsersListPage.tsx     ← Gestion utilisateurs
│       │   │   ├── CreateUserPage.tsx    ← Formulaire création utilisateur
│       │   │   ├── ProductsPage.tsx      ← Gestion catalogue produits
│       │   │   └── AuditLogsPage.tsx     ← Journal d'audit
│       │   ├── advisor/
│       │   │   ├── AdvisorPortfolio.tsx  ← Liste clients du conseiller
│       │   │   └── AdvisorClientDetail.tsx ← Détail d'un client
│       │   └── client/
│       │       ├── ClientDashboard.tsx   ← Dashboard recommandations
│       │       ├── ProfilePage.tsx       ← Profil personnel
│       │       ├── QuestionnairePage.tsx ← Questionnaire financier (wizard)
│       │       └── ProductDetailPage.tsx ← Fiche détail d'un produit
│       ├── components/
│       │   ├── SidebarLayout.tsx     ← Navigation principale + sidebar
│       │   ├── ConfirmDialog.tsx     ← Modal de confirmation générique
│       │   ├── StatusBadge.tsx       ← Badge statut (accepté/refusé/en attente)
│       │   └── RoleBadge.tsx         ← Badge rôle (admin/advisor/client)
│       ├── i18n/
│       │   ├── index.ts              ← Configuration i18next
│       │   └── locales/
│       │       ├── fr.json           ← Traductions françaises
│       │       └── en.json           ← Traductions anglaises
│       └── styles/
│           └── globals.css           ← Classes CSS personnalisées (Tailwind @apply)
│
├── ml/                               ← Pipeline Machine Learning
│   └── pipeline/                     ← Scripts Python ML
│
├── AUDIT_PROJET.txt                  ← Audit des fonctionnalités (fait/à faire)
├── Admin.md                          ← Tâches manquantes par rôle
└── explication/                      ← Cette documentation
    ├── documentation_fr.md           ← Documentation technique (Français)
    └── documentation_en.md           ← Documentation technique (Anglais)
```

---

## 5. Modèles de données

### 5.1 Diagramme Entité-Relation

```
┌──────────────┐       ┌─────────────────┐       ┌──────────────────┐
│     User     │──────▶│     Client      │──────▶│ FinancialProfile │
│ (auth model) │  1:1  │ (profil client) │  1:1  │ (épargne, risque)│
└──────────────┘       └─────────────────┘       └──────────────────┘
       │ 1:1                    │ N:1
       │                        ▼
┌─────────────┐       ┌──────────────────┐       ┌──────────────┐
│ BankAdvisor │       │ Recommendation   │──────▶│   Product    │
│ (conseiller)│       │ (reco IA)        │  N:1  │ (produit BH) │
└─────────────┘       └──────────────────┘       └──────────────┘
       │ 1:1           ┌──────────────────┐
       │               │  ClientSegment   │
┌──────────────┐       │ (segment ML)     │
│Administrator │       └──────────────────┘
│ (admin)      │
└──────────────┘
       │
┌──────────────────┐   ┌─────────────────────┐
│    AuditLog      │   │ PasswordResetToken  │
│ (journal admin)  │   │ (token reset 1h)    │
└──────────────────┘   └─────────────────────┘
```

### 5.2 Modèle User (Utilisateur)

**Fichier :** `backend/apps/accounts/models.py`

```python
class User(AbstractBaseUser, PermissionsMixin):
    email                    = EmailField(unique=True)         # Identifiant de connexion
    username                 = CharField(max_length=150)       # Nom affiché
    role                     = CharField(choices=['client','advisor','admin'])
    is_active                = BooleanField(default=True)      # Compte actif/inactif
    is_staff                 = BooleanField(default=False)     # Accès Django admin
    must_change_password     = BooleanField(default=False)     # Forcer changement mdp
    failed_login_attempts    = IntegerField(default=0)         # Compteur tentatives échouées
    lockout_until            = DateTimeField(null=True)        # Date de fin de verrouillage
    temp_password_expires_at = DateTimeField(null=True)        # Expiry mot de passe temporaire
    created_at               = DateTimeField(auto_now_add=True)
```

**Règles importantes :**
- Connexion par **email** (pas username) — `USERNAME_FIELD = 'email'`
- Après **5 tentatives échouées** → verrouillage 15 minutes (`lockout_until`)
- Si `must_change_password = True` → l'utilisateur est redirigé vers `/change-password` après login
- Si `temp_password_expires_at` est passé → la connexion avec le mot de passe temporaire est refusée

### 5.3 Modèle Client

**Fichier :** `backend/apps/accounts/models.py`

```python
class Client(models.Model):
    user              = OneToOneField(User)           # Lié à un utilisateur
    date_naissance    = DateField(null=True)
    situation_familiale = CharField(choices=['single','married','divorced','widowed'])
    situation_pro     = CharField(choices=['employed','self_employed','unemployed','retired','student'])
    revenus_net       = DecimalField()                # Revenus mensuels nets
    nb_enfants        = IntegerField(default=0)
    telephone         = CharField(blank=True)
    advisor           = ForeignKey(BankAdvisor)       # Conseiller assigné
```

### 5.4 Modèle Product (Produit bancaire)

**Fichier :** `backend/apps/products/models.py`

```python
class Product(models.Model):
    nom         = CharField()           # Nom du produit
    type        = CharField(choices=['epargne','credit','assurance','investissement','retraite'])
    description = TextField()
    taux        = DecimalField()        # Taux d'intérêt/rendement
    duree_min   = IntegerField()        # Durée minimale en mois
    duree_max   = IntegerField()
    montant_min = DecimalField()        # Montant minimum requis
    is_active   = BooleanField()        # Visible aux clients
    risque      = CharField(choices=['low','medium','high'])
```

### 5.5 Modèle Recommendation

**Fichier :** `backend/apps/recommendations/models.py`

```python
class Recommendation(models.Model):
    client              = ForeignKey(Client)
    product             = ForeignKey(Product)
    score               = FloatField()              # Score de correspondance (0→1)
    statut              = CharField(choices=['pending','accepted','rejected'])
    feedback_comment    = TextField(blank=True)     # Commentaire client
    generated_at        = DateTimeField()
    updated_at          = DateTimeField()
```

### 5.6 Modèle PasswordResetToken

**Fichier :** `backend/apps/accounts/models.py`

```python
class PasswordResetToken(models.Model):
    user       = ForeignKey(User)
    token      = CharField(max_length=64, unique=True)  # Token URL-safe aléatoire
    created_at = DateTimeField(auto_now_add=True)
    expires_at = DateTimeField()                        # Valide 1 heure
    used_at    = DateTimeField(null=True)               # Null = pas encore utilisé
```

**Méthodes :**
- `is_valid()` → retourne True si non utilisé ET non expiré
- `mark_used()` → enregistre la date d'utilisation

### 5.7 Modèle AuditLog (Journal d'audit)

**Fichier :** `backend/apps/accounts/models.py`

```python
class AuditLog(models.Model):
    admin       = ForeignKey(User)       # Admin qui a fait l'action
    action      = CharField(choices=['create_user','delete_user','toggle_active',
                                     'change_role','create_product','update_product','delete_product'])
    target_user = CharField()            # Cible de l'action (username)
    detail      = TextField(blank=True)  # Détails supplémentaires
    timestamp   = DateTimeField(auto_now_add=True)
```

---

## 6. Authentification JWT — Explication complète

### 6.1 Qu'est-ce que JWT ?

**JWT (JSON Web Token)** est un standard ouvert (RFC 7519) pour transmettre des informations de manière sécurisée entre un client et un serveur. Un JWT est composé de **3 parties séparées par des points** :

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9    ← Header (algorithme de signature)
.
eyJ1c2VyX2lkIjoxLCJyb2xlIjoiY2xpZW50In0 ← Payload (données : user_id, role...)
.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c ← Signature (vérification intégrité)
```

**Avantage :** Le serveur n'a pas besoin de stocker les sessions en base de données. Il vérifie juste la signature mathématique du token.

### 6.2 Système Access + Refresh Tokens

BankReco utilise **deux tokens** :

| Token | Durée | Rôle |
|---|---|---|
| **Access Token** | Court (ex: 5 minutes) | Utilisé dans chaque requête API |
| **Refresh Token** | Long (ex: 24 heures) | Sert à obtenir un nouvel access token |

**Pourquoi deux tokens ?**
- L'access token étant de courte durée, s'il est volé, l'attaquant ne peut l'utiliser que peu de temps
- Quand l'access token expire, le refresh token (long) permet d'en obtenir un nouveau sans se reconnecter

### 6.3 Flux d'authentification complet

```
① CONNEXION
   Client                         Backend Django
     │                                │
     │  POST /api/auth/token/          │
     │  { email, password }            │
     │ ──────────────────────────────▶ │
     │                                 │  Vérification email + mot de passe
     │                                 │  Génération access token + refresh token
     │                                 │  Ajout claims: user_id, role, must_change_password
     │ ◀────────────────────────────── │
     │  { access: "...", refresh: "..."}│
     │                                 │
     │  Stockage dans localStorage     │

② UTILISATION DU TOKEN
   Client                         Backend Django
     │                                │
     │  GET /api/products/             │
     │  Authorization: Bearer <access> │
     │ ──────────────────────────────▶ │
     │                                 │  Vérification JWT (signature + expiry)
     │                                 │  Extraction user_id du payload
     │                                 │  Chargement User depuis DB
     │                                 │  Vérification temp_password_expires_at
     │ ◀────────────────────────────── │
     │  { data: [...] }                │

③ RENOUVELLEMENT DU TOKEN
   Client                         Backend Django
     │                                │
     │  POST /api/auth/token/refresh/  │
     │  { refresh: "..." }            │
     │ ──────────────────────────────▶ │
     │                                 │  Vérification du refresh token
     │                                 │  Génération d'un nouvel access token
     │ ◀────────────────────────────── │
     │  { access: "nouveau..." }       │
```

### 6.4 Claims personnalisés dans le JWT

**Fichier :** `backend/apps/accounts/serializers_jwt.py`

```python
class BankRecoTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Ajout de données personnalisées dans le payload JWT
        token['user_id']             = user.id
        token['username']            = user.username
        token['role']                = user.role        # 'admin', 'advisor', 'client'
        token['must_change_password']= user.must_change_password
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        # Vérification expiry mot de passe temporaire
        if user.temp_password_expires_at and timezone.now() > user.temp_password_expires_at:
            raise serializers.ValidationError("Mot de passe temporaire expiré.")
        return data
```

**Ces informations sont lisibles côté frontend** (car le payload JWT est en base64, pas chiffré) :

```typescript
// frontend/src/store/authStore.ts
function decodeToken(token: string) {
  const payload = JSON.parse(atob(token.split('.')[1]))
  return { user_id, username, role, must_change_password }
}
```

### 6.5 Stockage et envoi automatique du token

**Fichier :** `frontend/src/store/authStore.ts`

```typescript
// Stockage persistant dans localStorage
const useAuthStore = create(persist(
  (set, get) => ({
    accessToken: null,
    refreshToken: null,
    user: null,
    login(access, refresh) {
      set({ accessToken: access, refreshToken: refresh, user: decodeToken(access) })
    }
  }),
  { name: 'bankreco_auth' }  // Clé localStorage
))
```

**Fichier :** `frontend/src/api/client.ts` — Intercepteur Axios qui envoie automatiquement le token :

```typescript
apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
```

### 6.6 Protection brute-force

**Fichier :** `backend/apps/accounts/models.py`

```python
def register_failed_attempt(self):
    self.failed_login_attempts += 1
    if self.failed_login_attempts >= 5:
        self.lockout_until = timezone.now() + timedelta(minutes=15)
    self.save()

def is_locked_out(self):
    return self.lockout_until and timezone.now() < self.lockout_until
```

- Si le compte est verrouillé → le backend retourne `403 Forbidden`
- Le frontend affiche une modale d'avertissement (`locked` state dans `LoginPage.tsx`)

---

## 7. Flux "Mot de passe oublié"

**Fichier backend :** `backend/apps/accounts/views_password_reset.py`
**Fichier frontend :** `frontend/src/pages/auth/LoginPage.tsx`

```
Utilisateur clique "Mot de passe oublié ?"
         │
         ▼
Modale s'ouvre → saisie email
         │
         ▼
POST /api/auth/forgot-password/ { email }
         │
         ├── Email introuvable → 404 "Aucun compte associé à cet email."
         │
         └── Email trouvé →
               ① generate_temp_password()     → "Xk9#mP2z" (12 chars aléatoires)
               ② user.set_password(temp_pwd)   → hashé avec PBKDF2 dans la DB
               ③ must_change_password = True   → forcé à changer au prochain login
               ④ temp_password_expires_at = maintenant + 24h
               ⑤ failed_login_attempts = 0    → reset verrou éventuel
               ⑥ send_mail() → email HTML avec le mot de passe temporaire
               ⑦ 200 OK "Un mot de passe temporaire a été envoyé"
```

**Génération du mot de passe temporaire :**

```python
# backend/apps/accounts/utils.py
def generate_temp_password(length=12):
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    password = [
        secrets.choice(string.ascii_uppercase),  # Au moins 1 majuscule
        secrets.choice(string.digits),           # Au moins 1 chiffre
        secrets.choice("!@#$%"),                 # Au moins 1 caractère spécial
    ]
    password += [secrets.choice(alphabet) for _ in range(length - 3)]
    secrets.SystemRandom().shuffle(password)
    return ''.join(password)
```

---

## 8. Référence API complète

### Base URL : `http://localhost:8000`

### 8.1 Authentification

| Méthode | Endpoint | Auth | Description |
|---|---|:---:|---|
| `POST` | `/api/auth/token/` | ❌ | Connexion → retourne access + refresh |
| `POST` | `/api/auth/token/refresh/` | ❌ | Renouveler l'access token |
| `POST` | `/api/auth/token/verify/` | ❌ | Vérifier si un token est valide |
| `POST` | `/api/auth/change-password/` | ✅ | Changer son mot de passe |
| `POST` | `/api/auth/forgot-password/` | ❌ | Envoyer mot de passe temporaire |
| `POST` | `/api/auth/password-reset/request/` | ❌ | Envoyer lien de réinitialisation |
| `POST` | `/api/auth/password-reset/confirm/` | ❌ | Confirmer nouveau mot de passe |

**Exemple de connexion :**
```json
// Requête
POST /api/auth/token/
{ "email": "client@bhbank.tn", "password": "MonMotDePasse1" }

// Réponse
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### 8.2 Admin — Statistiques

| Méthode | Endpoint | Rôle | Description |
|---|---|:---:|---|
| `GET` | `/api/admin/statistics/` | admin | Dashboard KPIs, graphiques, top produits |
| `GET` | `/api/admin/users/` | admin | Liste paginée des utilisateurs |
| `POST` | `/api/admin/users/create/` | admin | Créer un utilisateur + envoyer email |
| `PATCH` | `/api/admin/users/{id}/toggle/` | admin | Activer/désactiver un compte |
| `PATCH` | `/api/admin/users/{id}/role/` | admin | Changer le rôle |
| `DELETE` | `/api/admin/users/{id}/delete/` | admin | Supprimer un utilisateur |
| `GET` | `/api/admin/audit/` | admin | Journal d'audit (filtrable par action) |

### 8.3 Produits

| Méthode | Endpoint | Rôle | Description |
|---|---|:---:|---|
| `GET` | `/api/products/` | tous | Liste produits actifs |
| `GET` | `/api/products/{id}/` | tous | Détail d'un produit |
| `POST` | `/api/products/` | admin | Créer un produit |
| `PUT` | `/api/products/{id}/` | admin | Modifier un produit |
| `DELETE` | `/api/products/{id}/` | admin | Supprimer un produit |

### 8.4 Profil financier

| Méthode | Endpoint | Rôle | Description |
|---|---|:---:|---|
| `GET` | `/api/profile/` | client | Récupérer son profil financier |
| `PUT` | `/api/profile/` | client | Mettre à jour son profil financier |

### 8.5 Recommandations

| Méthode | Endpoint | Rôle | Description |
|---|---|:---:|---|
| `GET` | `/api/recommendations/` | client | Ses recommandations |
| `POST` | `/api/recommendations/generate/` | client | Générer nouvelles recommandations (ML) |
| `POST` | `/api/recommendations/{id}/feedback/` | client | Accepter/refuser une recommandation |

### 8.6 Advisor

| Méthode | Endpoint | Rôle | Description |
|---|---|:---:|---|
| `GET` | `/api/advisor/portfolio/` | advisor | Statistiques portefeuille |
| `GET` | `/api/advisor/clients/` | advisor | Liste ses clients |
| `GET` | `/api/advisor/clients/{id}/` | advisor | Détail client + recommandations |

### 8.7 Documentation interactive

```
http://localhost:8000/api/docs/    ← Swagger UI (tester les endpoints)
http://localhost:8000/api/redoc/   ← ReDoc (documentation lisible)
```

---

## 9. Pipeline Machine Learning

### 9.1 Segmentation K-Means

**Emplacement :** `ml/pipeline/`

L'algorithme **K-Means** regroupe les clients en segments homogènes selon leurs caractéristiques financières. Contrairement aux approches supervisées, il n'a pas besoin d'étiquettes — il trouve lui-même les groupes.

```
Données client
    │
    ▼
Features : [revenus_net, épargne_mensuelle, charges, nb_enfants, âge, risque...]
    │
    ▼
Normalisation (StandardScaler)  ← Important : ramener toutes les valeurs à la même échelle
    │
    ▼
K-Means (k=6 segments)          ← 6 groupes : conservateur, modéré, dynamique...
    │
    ▼
ClientSegment : segment_label, segment_id
```

**Les 6 segments typiques :**
- Segment 0 : Jeunes actifs, revenus modestes, risque faible
- Segment 1 : Familles, revenus moyens, épargne prioritaire
- Segment 2 : Cadres, revenus élevés, investissement
- Segment 3 : Retraités, patrimoine, sécurité
- Segment 4 : Entrepreneurs, irréguliers, dynamique
- Segment 5 : Étudiants, revenus faibles, premier produit

### 9.2 Scoring par Similarité Cosinus

```
Profil client (vecteur)    Chaque produit (vecteur)
[revenus, risque, ...]     [risque_produit, durée, ...]
         │                          │
         └──────────────────────────┘
                    │
                    ▼
         Score = cos(θ) = (A · B) / (|A| × |B|)
                    │
                    ▼
         Score entre 0 et 1 (1 = parfaitement adapté)
```

La **similarité cosinus** mesure l'angle entre deux vecteurs dans un espace multi-dimensionnel. Un score proche de 1 signifie que le profil du client et les caractéristiques du produit sont très alignés.

---

## 10. Gestion d'état Frontend (Zustand)

### Qu'est-ce que Zustand ?

**Zustand** est une bibliothèque de gestion d'état pour React, plus simple que Redux. Elle crée des "stores" (magasins de données) accessibles depuis n'importe quel composant.

### 10.1 AuthStore — État d'authentification

**Fichier :** `frontend/src/store/authStore.ts`

```typescript
interface AuthState {
  user: { user_id, username, role, must_change_password } | null
  accessToken: string | null
  refreshToken: string | null
  login(access, refresh): void    // Connexion : décode le JWT et stocke
  logout(): void                  // Déconnexion : vide le store
  updateTokens(access, refresh): void
}
```

**Persistance :** `persist()` de Zustand sauvegarde automatiquement dans `localStorage` sous la clé `bankreco_auth`. Ainsi, l'utilisateur reste connecté après rechargement de page.

### 10.2 ThemeStore — Thème dark/light

**Fichier :** `frontend/src/store/themeStore.ts`

```typescript
interface ThemeState {
  isDark: boolean
  toggle(): void   // Ajoute/retire la classe 'dark' sur <html>
}
```

TailwindCSS en mode `class` lit la classe `dark` sur l'élément `<html>` pour basculer toutes les couleurs automatiquement.

---

## 11. Routing Frontend (React Router)

**Fichier :** `frontend/src/main.tsx`

```typescript
// Protection des routes par rôle
<Route path="/admin/*"  element={<RequireRole role="admin">...</RequireRole>} />
<Route path="/advisor/*" element={<RequireRole role="advisor">...</RequireRole>} />
<Route path="/client/*" element={<RequireRole role="client">...</RequireRole>} />
```

**Redirection après connexion :**
```typescript
if (user?.must_change_password) navigate('/change-password')
else if (user?.role === 'admin')   navigate('/admin/dashboard')
else if (user?.role === 'advisor') navigate('/advisor/portfolio')
else                               navigate('/client/dashboard')
```

---

## 12. Internationalisation (i18n)

**Bibliothèque :** `react-i18next`

**Fichiers de traduction :**
- `frontend/src/i18n/locales/fr.json` — Textes en français
- `frontend/src/i18n/locales/en.json` — Textes en anglais

**Utilisation dans les composants :**
```typescript
const { t } = useTranslation()
<p>{t('login.form_title')}</p>  // Affiche "Bon retour 👋" en FR ou "Welcome back 👋" en EN
```

**Structure des clés :**
```json
{
  "login": {
    "form_title": "Bon retour 👋",
    "forgot_password": "Mot de passe oublié ?",
    "forgot_modal_title": "Mot de passe oublié ?"
  },
  "admin_dashboard": { ... },
  "common": { ... }
}
```

---

## 13. Configuration email (SMTP)

**Fichier :** `backend/bankreco/settings/base.py`

```python
EMAIL_BACKEND      = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST         = 'smtp.gmail.com'
EMAIL_PORT         = 587
EMAIL_HOST_USER    = 'votre@gmail.com'
EMAIL_HOST_PASSWORD= 'votre-app-password-gmail'
EMAIL_USE_TLS      = True
DEFAULT_FROM_EMAIL = 'BankReco <noreply@bankreco.dz>'
```

**En développement :** Changer `EMAIL_BACKEND` en `django.core.mail.backends.console.EmailBackend` pour afficher les emails dans le terminal sans SMTP.

**Emails envoyés :**

| Événement | Template | Contenu |
|---|---|---|
| Création de compte (admin) | `account_created.html` | Email, rôle, mot de passe temporaire |
| Mot de passe oublié | `forgot_password.html` | Mot de passe temporaire (24h) |
| Réinitialisation (lien) | `password_reset.html` | Lien sécurisé (1h) |

---

## 14. Variables d'environnement

**Fichier :** `backend/.env` (à créer depuis `.env.example`)

```env
# Django
SECRET_KEY=votre-clé-secrète-django
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de données
USE_POSTGRESQL=False    # True pour passer de SQLite à PostgreSQL
DB_NAME=bankreco
DB_USER=postgres
DB_PASSWORD=motdepasse
DB_HOST=localhost
DB_PORT=5432

# JWT
JWT_ACCESS_TOKEN_LIFETIME_MINUTES=60
JWT_REFRESH_TOKEN_LIFETIME_HOURS=24

# Email SMTP
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=votre@gmail.com
EMAIL_HOST_PASSWORD=app-password
EMAIL_USE_TLS=True

# Frontend
FRONTEND_URL=http://localhost:5173
```

---

## 15. Comment lancer le projet

### Backend Django

```bash
# 1. Aller dans le dossier backend
cd backend

# 2. Créer l'environnement virtuel (première fois)
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Créer le fichier .env (copier depuis .env.example)

# 5. Appliquer les migrations (créer les tables en DB)
python manage.py migrate

# 6. Créer un superadmin
python manage.py createsuperuser

# 7. Lancer le serveur
python manage.py runserver
# → Accessible sur http://localhost:8000
```

### Frontend React

```bash
# 1. Aller dans le dossier frontend
cd frontend

# 2. Installer les dépendances npm
npm install

# 3. Lancer le serveur de développement
npm run dev
# → Accessible sur http://localhost:5173
```

---

## 16. Sécurité

| Mécanisme | Implémentation | Fichier |
|---|---|---|
| **Hashage mots de passe** | Django PBKDF2 (algorithme par défaut) | automatique via `set_password()` |
| **JWT sécurisé** | Signature HMAC-SHA256 | `settings/base.py` |
| **Protection brute-force** | Verrouillage 15min après 5 échecs | `accounts/models.py` |
| **CORS** | Autorise uniquement `localhost:5173` | `settings/base.py` |
| **Expiry token temporaire** | mot de passe temp invalide après 24h | `serializers_jwt.py` |
| **Rôles stricts** | Chaque endpoint vérifie le rôle | `decorators.py` + DRF permissions |
| **Tokens usage unique** | PasswordResetToken marqué `used_at` | `models.py` |

---

## 17. Glossaire des notions

| Terme | Définition |
|---|---|
| **JWT** | JSON Web Token — token signé contenant les infos utilisateur, vérifié à chaque requête |
| **API REST** | Interface de communication entre frontend et backend via HTTP (GET, POST, PUT, DELETE) |
| **DRF** | Django REST Framework — bibliothèque qui simplifie la création d'APIs REST avec Django |
| **ORM** | Object Relational Mapper — Django ORM traduit les objets Python en requêtes SQL |
| **Middleware** | Code exécuté automatiquement entre la réception d'une requête et l'envoi de la réponse |
| **Serializer** | Convertit les objets Python (modèles Django) en JSON (et inversement) |
| **Zustand** | Bibliothèque de gestion d'état React, plus simple qu'Redux |
| **Vite** | Outil de compilation frontend ultra-rapide, remplace Webpack |
| **TailwindCSS** | Framework CSS utilitaire — des classes prédéfinies au lieu d'écrire du CSS |
| **Framer Motion** | Bibliothèque d'animations React déclaratives |
| **K-Means** | Algorithme de clustering non supervisé qui regroupe les données en k groupes |
| **Similarité cosinus** | Mesure de similarité entre deux vecteurs, valeur entre 0 (différent) et 1 (identique) |
| **CORS** | Cross-Origin Resource Sharing — mécanisme autorisant le frontend (port 5173) à appeler le backend (port 8000) |
| **PBKDF2** | Algorithme de hashage de mots de passe utilisé par Django (très sécurisé) |
| **Migration** | Fichier Django qui décrit un changement de schéma de base de données |
| **Access Token** | Token JWT de courte durée utilisé pour authentifier les requêtes API |
| **Refresh Token** | Token JWT de longue durée utilisé pour obtenir un nouvel access token |
| **SMTP** | Protocole d'envoi d'emails (Simple Mail Transfer Protocol) |
| **Intercepteur Axios** | Fonction qui s'exécute automatiquement avant chaque requête HTTP |
| **Persistance Zustand** | Sauvegarde automatique du store dans localStorage |
| **i18n** | Internationalisation — système de traduction d'interface (ici FR/EN) |
| **Hot reload** | Rechargement automatique du navigateur quand le code source change |

---

*Documentation générée le 2026-06-06 · BankReco PFE · BH Bank Tunisie*
