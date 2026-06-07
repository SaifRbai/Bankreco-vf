# BankReco — Complete Technical Documentation

> **Version:** 1.0.0 · **Backend:** Django 4.2 + DRF · **Frontend:** React 19 + TypeScript · **Database:** SQLite (dev) / PostgreSQL (prod)
> **Project:** Final Year Project — Banking Product Recommendation · BH Bank · 2026

---

## 1. Project Overview

**BankReco** is a full-stack web application for **personalized financial product recommendation** at BH Bank (Banque de l'Habitat, Tunisia). It uses an artificial intelligence engine (K-Means clustering + cosine similarity) to analyze each client's financial profile and recommend the most suitable banking products.

### Core Capabilities

| Domain | Description |
|---|---|
| **Authentication** | JWT (access + refresh tokens), brute-force lockout, temporary password |
| **User Management** | Full CRUD with 3 roles: admin / advisor / client |
| **Financial Profile** | Multi-step questionnaire, automatic ML segmentation |
| **Recommendations** | AI-generated recommendations, client feedback (accept/reject) |
| **Admin Space** | KPI dashboard, product management, audit log, statistics |
| **Advisor Space** | Client portfolio, client detail view, recommendation history |
| **Client Space** | Recommendation dashboard, profile, questionnaire, product detail |
| **Transactional Emails** | Account creation, forgot password, password reset link |
| **Internationalization** | Full FR/EN interface (react-i18next) |
| **Dark Mode** | Dark/light theme with localStorage persistence |

---

## 2. General Architecture

### 2.1 High-Level Diagram

```
┌─────────────────────────────────────────────────────────┐
│                      WEB BROWSER                        │
│              React 19 + TypeScript + Vite               │
│           (Port 5173 in development)                    │
└────────────────────────┬────────────────────────────────┘
                         │  HTTP/REST (JSON)
                         │  JWT in Authorization header
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  DJANGO 4.2 BACKEND                     │
│           Django REST Framework (DRF)                   │
│           (Port 8000 in development)                    │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  │
│  │  Auth    │  │  API     │  │   ML Pipeline        │  │
│  │  JWT     │  │  Views   │  │ K-Means + Cosine     │  │
│  └──────────┘  └──────────┘  └──────────────────────┘  │
└────────────────────────┬────────────────────────────────┘
                         │  Django ORM
                         ▼
┌─────────────────────────────────────────────────────────┐
│                     DATABASE                            │
│    SQLite (development) / PostgreSQL (production)       │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Layered Architecture

| Layer | Role | Location |
|---|---|---|
| **Routing** | Maps URLs to views | `backend/bankreco/urls.py` + `apps/*/urls*.py` |
| **Views / API** | Business logic, validation, responses | `backend/apps/*/views*.py` |
| **Serializers** | Models ↔ JSON conversion | `backend/apps/*/serializers*.py` |
| **Models** | Data structure, business rules | `backend/apps/*/models.py` |
| **Middleware** | CORS, JWT authentication | `settings/base.py` + simplejwt |
| **ML Pipeline** | Segmentation + scoring | `ml/pipeline/` |
| **Frontend Pages** | React user interface | `frontend/src/pages/` |
| **Frontend API** | HTTP calls to the backend | `frontend/src/api/` |
| **Frontend Store** | Global state (Zustand) | `frontend/src/store/` |

---

## 3. Technology Stack

### Backend

| Technology | Version | Role | Key File |
|---|---|---|---|
| **Python** | 3.10+ | Programming language | — |
| **Django** | 4.2.16 | Main web framework | `backend/bankreco/settings/` |
| **Django REST Framework** | 3.14.0 | REST API construction | `apps/*/views*.py` |
| **djangorestframework-simplejwt** | 5.3.1 | JWT authentication | `serializers_jwt.py` |
| **django-cors-headers** | 4.3.1 | CORS (React ↔ Django) | `settings/base.py` |
| **drf-spectacular** | ≥0.29 | API docs (Swagger/ReDoc) | `urls.py` |
| **python-decouple** | 3.8 | Environment variables (.env) | `settings/base.py` |
| **scikit-learn** | — | Machine Learning (K-Means) | `ml/pipeline/` |
| **pandas** | — | ML data manipulation | `ml/pipeline/` |
| **psycopg** | — | PostgreSQL driver | `settings/base.py` |

### Frontend

| Technology | Version | Role | Key File |
|---|---|---|---|
| **React** | 19 | UI component framework | `frontend/src/` |
| **TypeScript** | — | Static typing for JavaScript | `*.tsx`, `*.ts` |
| **Vite** | — | Ultra-fast bundler (replaces Webpack) | `frontend/vite.config.ts` |
| **TailwindCSS** | — | Utility-first CSS framework | `tailwind.config.js` |
| **Framer Motion** | — | Smooth animations | all components |
| **Zustand** | — | Lightweight global state management | `frontend/src/store/` |
| **React Router DOM** | — | Page navigation | `frontend/src/main.tsx` |
| **Axios** | — | HTTP client (API calls) | `frontend/src/api/` |
| **React Hook Form** | — | Form management | `auth/`, `admin/` pages |
| **Zod** | — | Data schema validation | pages with forms |
| **react-i18next** | — | Internationalization FR/EN | `frontend/src/i18n/` |
| **Recharts** | — | Charts (bar, pie, radar) | `AdminDashboard.tsx` |
| **Lucide React** | — | Icon library | all components |

---

## 4. File Structure

```
bankReco/
│
├── backend/                          ← Django Application
│   ├── manage.py                     ← Django commands (migrate, runserver...)
│   ├── requirements.txt              ← Python dependencies
│   ├── db.sqlite3                    ← SQLite database (development)
│   │
│   ├── bankreco/                     ← Main Django configuration
│   │   ├── settings/
│   │   │   ├── base.py               ← Common settings (DB, JWT, email, CORS)
│   │   │   ├── development.py        ← Dev settings (DEBUG=True)
│   │   │   └── production.py         ← Prod settings (enhanced security)
│   │   ├── urls.py                   ← Main routes (URL entry point)
│   │   └── wsgi.py                   ← WSGI server interface (deployment)
│   │
│   ├── apps/
│   │   ├── accounts/                 ← User management and authentication
│   │   │   ├── models.py             ← User, Client, BankAdvisor, PasswordResetToken, AuditLog
│   │   │   ├── views.py              ← Session-based login/logout (HTML views)
│   │   │   ├── api_views.py          ← ChangePasswordAPIView (REST API)
│   │   │   ├── views_password_reset.py ← ForgotPasswordView, PasswordResetRequestView
│   │   │   ├── serializers_jwt.py    ← BankRecoTokenSerializer (custom JWT)
│   │   │   ├── utils.py              ← generate_temp_password(), send_account_creation_email()
│   │   │   ├── decorators.py         ← @admin_required, @advisor_required, @client_required
│   │   │   ├── urls.py               ← HTML view routes (login, logout, change-password)
│   │   │   ├── urls_password_reset.py← API routes reset password + forgot password
│   │   │   └── migrations/           ← DB schema change history
│   │   │
│   │   ├── dashboard/                ← KPIs, statistics, advisor/admin views
│   │   │   ├── views.py              ← AdminStatsView, AdvisorPortfolioStatsView
│   │   │   ├── admin_urls.py         ← Admin API routes (/api/admin/...)
│   │   │   └── advisor_urls.py       ← Advisor API routes (/api/advisor/...)
│   │   │
│   │   ├── profiles/                 ← Client financial profile
│   │   │   ├── models.py             ← FinancialProfile (savings, expenses, risk...)
│   │   │   ├── views.py              ← Profile API (GET/PUT)
│   │   │   └── serializers.py        ← Financial profile serialization
│   │   │
│   │   ├── products/                 ← Banking product catalog
│   │   │   ├── models.py             ← Product (name, type, rate, conditions...)
│   │   │   ├── views.py              ← CRUD products (admin), list (client)
│   │   │   └── serializers.py        ← Product serialization
│   │   │
│   │   └── recommendations/          ← AI recommendation engine
│   │       ├── models.py             ← Recommendation, ClientSegment
│   │       ├── views.py              ← Generation + feedback recommendations
│   │       └── serializers.py        ← Recommendation serialization
│   │
│   └── templates/
│       └── email/                    ← HTML templates for emails
│           ├── account_created.html  ← Account creation email
│           ├── forgot_password.html  ← Temporary password email
│           └── password_reset.html   ← Password reset link email
│
├── frontend/                         ← React Application
│   ├── package.json                  ← npm dependencies
│   ├── vite.config.ts                ← Vite configuration
│   ├── tailwind.config.js            ← TailwindCSS configuration
│   ├── tsconfig.json                 ← TypeScript configuration
│   │
│   └── src/
│       ├── main.tsx                  ← React entry point + React Router routes
│       ├── api/
│       │   ├── client.ts             ← Axios instance with JWT interceptors
│       │   ├── auth.ts               ← authApi (login, changePassword, forgotPassword)
│       │   ├── products.ts           ← productsApi (list, detail, CRUD)
│       │   └── recommendations.ts    ← recommendationsApi (list, feedback)
│       ├── store/
│       │   ├── authStore.ts          ← Global auth state (Zustand + localStorage)
│       │   └── themeStore.ts         ← Global dark/light theme state
│       ├── pages/
│       │   ├── auth/
│       │   │   ├── LoginPage.tsx     ← Login page + forgot password modal
│       │   │   └── ChangePasswordPage.tsx ← Mandatory password change
│       │   ├── admin/
│       │   │   ├── AdminDashboard.tsx    ← KPIs, charts, alerts
│       │   │   ├── UsersListPage.tsx     ← User management
│       │   │   ├── CreateUserPage.tsx    ← User creation form
│       │   │   ├── ProductsPage.tsx      ← Product catalog management
│       │   │   └── AuditLogsPage.tsx     ← Audit log
│       │   ├── advisor/
│       │   │   ├── AdvisorPortfolio.tsx  ← Advisor's client list
│       │   │   └── AdvisorClientDetail.tsx ← Client detail view
│       │   └── client/
│       │       ├── ClientDashboard.tsx   ← Recommendation dashboard
│       │       ├── ProfilePage.tsx       ← Personal profile
│       │       ├── QuestionnairePage.tsx ← Financial questionnaire (wizard)
│       │       └── ProductDetailPage.tsx ← Product detail sheet
│       ├── components/
│       │   ├── SidebarLayout.tsx     ← Main navigation + sidebar
│       │   ├── ConfirmDialog.tsx     ← Generic confirmation modal
│       │   ├── StatusBadge.tsx       ← Status badge (accepted/rejected/pending)
│       │   └── RoleBadge.tsx         ← Role badge (admin/advisor/client)
│       ├── i18n/
│       │   ├── index.ts              ← i18next configuration
│       │   └── locales/
│       │       ├── fr.json           ← French translations
│       │       └── en.json           ← English translations
│       └── styles/
│           └── globals.css           ← Custom CSS classes (Tailwind @apply)
│
├── ml/                               ← Machine Learning pipeline
│   └── pipeline/                     ← ML Python scripts
│
├── AUDIT_PROJET.txt                  ← Feature audit (done/to-do)
├── Admin.md                          ← Missing tasks by role
└── explication/                      ← This documentation
    ├── documentation_fr.md           ← Technical documentation (French)
    └── documentation_en.md           ← Technical documentation (English)
```

---

## 5. Data Models

### 5.1 Entity-Relationship Diagram

```
┌──────────────┐       ┌─────────────────┐       ┌──────────────────┐
│     User     │──────▶│     Client      │──────▶│ FinancialProfile │
│ (auth model) │  1:1  │ (client profile)│  1:1  │ (savings, risk)  │
└──────────────┘       └─────────────────┘       └──────────────────┘
       │ 1:1                    │ N:1
       │                        ▼
┌─────────────┐       ┌──────────────────┐       ┌──────────────┐
│ BankAdvisor │       │ Recommendation   │──────▶│   Product    │
│ (advisor)   │       │ (AI reco)        │  N:1  │ (BH product) │
└─────────────┘       └──────────────────┘       └──────────────┘
       │ 1:1           ┌──────────────────┐
       │               │  ClientSegment   │
┌──────────────┐       │  (ML segment)    │
│Administrator │       └──────────────────┘
│ (admin)      │
└──────────────┘
       │
┌──────────────────┐   ┌─────────────────────┐
│    AuditLog      │   │ PasswordResetToken  │
│ (admin journal)  │   │ (reset token 1h)    │
└──────────────────┘   └─────────────────────┘
```

### 5.2 User Model

**File:** `backend/apps/accounts/models.py`

```python
class User(AbstractBaseUser, PermissionsMixin):
    email                    = EmailField(unique=True)         # Login identifier
    username                 = CharField(max_length=150)       # Display name
    role                     = CharField(choices=['client','advisor','admin'])
    is_active                = BooleanField(default=True)      # Account enabled/disabled
    is_staff                 = BooleanField(default=False)     # Django admin access
    must_change_password     = BooleanField(default=False)     # Force password change
    failed_login_attempts    = IntegerField(default=0)         # Failed attempts counter
    lockout_until            = DateTimeField(null=True)        # Lockout end datetime
    temp_password_expires_at = DateTimeField(null=True)        # Temp password expiry
    created_at               = DateTimeField(auto_now_add=True)
```

**Key rules:**
- Login uses **email** (not username) — `USERNAME_FIELD = 'email'`
- After **5 failed attempts** → 15-minute lockout (`lockout_until`)
- If `must_change_password = True` → user is redirected to `/change-password` after login
- If `temp_password_expires_at` has passed → login with the temporary password is rejected

### 5.3 Client Model

**File:** `backend/apps/accounts/models.py`

```python
class Client(models.Model):
    user               = OneToOneField(User)          # Linked to a User
    date_naissance     = DateField(null=True)
    situation_familiale= CharField(choices=['single','married','divorced','widowed'])
    situation_pro      = CharField(choices=['employed','self_employed','unemployed','retired','student'])
    revenus_net        = DecimalField()               # Monthly net income
    nb_enfants         = IntegerField(default=0)
    telephone          = CharField(blank=True)
    advisor            = ForeignKey(BankAdvisor)      # Assigned advisor
```

### 5.4 Product Model (Banking Product)

**File:** `backend/apps/products/models.py`

```python
class Product(models.Model):
    nom         = CharField()           # Product name
    type        = CharField(choices=['epargne','credit','assurance','investissement','retraite'])
    description = TextField()
    taux        = DecimalField()        # Interest/yield rate
    duree_min   = IntegerField()        # Minimum duration in months
    duree_max   = IntegerField()
    montant_min = DecimalField()        # Minimum required amount
    is_active   = BooleanField()        # Visible to clients
    risque      = CharField(choices=['low','medium','high'])
```

### 5.5 Recommendation Model

**File:** `backend/apps/recommendations/models.py`

```python
class Recommendation(models.Model):
    client           = ForeignKey(Client)
    product          = ForeignKey(Product)
    score            = FloatField()              # Match score (0→1)
    statut           = CharField(choices=['pending','accepted','rejected'])
    feedback_comment = TextField(blank=True)     # Client comment
    generated_at     = DateTimeField()
    updated_at       = DateTimeField()
```

### 5.6 PasswordResetToken Model

**File:** `backend/apps/accounts/models.py`

```python
class PasswordResetToken(models.Model):
    user       = ForeignKey(User)
    token      = CharField(max_length=64, unique=True)  # Random URL-safe token
    created_at = DateTimeField(auto_now_add=True)
    expires_at = DateTimeField()                        # Valid for 1 hour
    used_at    = DateTimeField(null=True)               # Null = not yet used
```

**Methods:**
- `is_valid()` → returns True if not used AND not expired
- `mark_used()` → records the usage datetime

### 5.7 AuditLog Model (Audit Journal)

**File:** `backend/apps/accounts/models.py`

```python
class AuditLog(models.Model):
    admin       = ForeignKey(User)       # Admin who performed the action
    action      = CharField(choices=['create_user','delete_user','toggle_active',
                                     'change_role','create_product','update_product','delete_product'])
    target_user = CharField()            # Action target (username)
    detail      = TextField(blank=True)  # Additional details
    timestamp   = DateTimeField(auto_now_add=True)
```

---

## 6. JWT Authentication — Complete Explanation

### 6.1 What is JWT?

**JWT (JSON Web Token)** is an open standard (RFC 7519) for securely transmitting information between a client and a server. A JWT consists of **3 parts separated by dots**:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9    ← Header (signature algorithm)
.
eyJ1c2VyX2lkIjoxLCJyb2xlIjoiY2xpZW50In0 ← Payload (data: user_id, role...)
.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c ← Signature (integrity verification)
```

**Advantage:** The server doesn't need to store sessions in a database. It just verifies the mathematical signature of the token.

### 6.2 Access + Refresh Token System

BankReco uses **two tokens**:

| Token | Duration | Role |
|---|---|---|
| **Access Token** | Short (e.g., 60 minutes) | Used in every API request |
| **Refresh Token** | Long (e.g., 24 hours) | Used to obtain a new access token |

**Why two tokens?**
- The short-lived access token limits the damage if stolen — the attacker can only use it briefly
- When the access token expires, the long-lived refresh token allows getting a new one without re-logging in

### 6.3 Complete Authentication Flow

```
① LOGIN
   Client                          Django Backend
     │                                 │
     │  POST /api/auth/token/           │
     │  { email, password }             │
     │ ───────────────────────────────▶ │
     │                                  │  Verifies email + password
     │                                  │  Generates access token + refresh token
     │                                  │  Adds claims: user_id, role, must_change_password
     │ ◀─────────────────────────────── │
     │  { access: "...", refresh: "..."}│
     │                                  │
     │  Stored in localStorage          │

② TOKEN USAGE
   Client                          Django Backend
     │                                 │
     │  GET /api/products/              │
     │  Authorization: Bearer <access>  │
     │ ───────────────────────────────▶ │
     │                                  │  Verifies JWT (signature + expiry)
     │                                  │  Extracts user_id from payload
     │                                  │  Loads User from DB
     │                                  │  Checks temp_password_expires_at
     │ ◀─────────────────────────────── │
     │  { data: [...] }                 │

③ TOKEN RENEWAL
   Client                          Django Backend
     │                                 │
     │  POST /api/auth/token/refresh/   │
     │  { refresh: "..." }             │
     │ ───────────────────────────────▶ │
     │                                  │  Verifies the refresh token
     │                                  │  Generates a new access token
     │ ◀─────────────────────────────── │
     │  { access: "new..." }            │
```

### 6.4 Custom Claims in the JWT

**File:** `backend/apps/accounts/serializers_jwt.py`

```python
class BankRecoTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom data to the JWT payload
        token['user_id']              = user.id
        token['username']             = user.username
        token['role']                 = user.role        # 'admin', 'advisor', 'client'
        token['must_change_password'] = user.must_change_password
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        # Check temporary password expiry
        if user.temp_password_expires_at and timezone.now() > user.temp_password_expires_at:
            raise serializers.ValidationError("Temporary password has expired.")
        return data
```

**These claims are readable on the frontend** (JWT payload is base64-encoded, not encrypted):

```typescript
// frontend/src/store/authStore.ts
function decodeToken(token: string) {
  const payload = JSON.parse(atob(token.split('.')[1]))
  return { user_id, username, role, must_change_password }
}
```

### 6.5 Token Storage and Automatic Sending

**File:** `frontend/src/store/authStore.ts`

```typescript
// Persistent storage in localStorage
const useAuthStore = create(persist(
  (set, get) => ({
    accessToken: null,
    refreshToken: null,
    user: null,
    login(access, refresh) {
      set({ accessToken: access, refreshToken: refresh, user: decodeToken(access) })
    }
  }),
  { name: 'bankreco_auth' }  // localStorage key
))
```

**File:** `frontend/src/api/client.ts` — Axios interceptor that automatically sends the token:

```typescript
apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
```

### 6.6 Brute-Force Protection

**File:** `backend/apps/accounts/models.py`

```python
def register_failed_attempt(self):
    self.failed_login_attempts += 1
    if self.failed_login_attempts >= 5:
        self.lockout_until = timezone.now() + timedelta(minutes=15)
    self.save()

def is_locked_out(self):
    return self.lockout_until and timezone.now() < self.lockout_until
```

- If the account is locked → backend returns `403 Forbidden`
- Frontend displays a warning modal (`locked` state in `LoginPage.tsx`)

---

## 7. "Forgot Password" Flow

**Backend file:** `backend/apps/accounts/views_password_reset.py`
**Frontend file:** `frontend/src/pages/auth/LoginPage.tsx`

```
User clicks "Forgot password?"
         │
         ▼
Modal opens → enter email
         │
         ▼
POST /api/auth/forgot-password/ { email }
         │
         ├── Email not found → 404 "No account associated with this email."
         │
         └── Email found →
               ① generate_temp_password()     → "Xk9#mP2z" (12 random chars)
               ② user.set_password(temp_pwd)   → hashed with PBKDF2 in the DB
               ③ must_change_password = True   → forced to change at next login
               ④ temp_password_expires_at = now + 24h
               ⑤ failed_login_attempts = 0    → reset any lockout
               ⑥ send_mail() → HTML email with the temporary password
               ⑦ 200 OK "A temporary password has been sent to your email"
```

**Temporary password generation:**

```python
# backend/apps/accounts/utils.py
def generate_temp_password(length=12):
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    password = [
        secrets.choice(string.ascii_uppercase),  # At least 1 uppercase
        secrets.choice(string.digits),           # At least 1 digit
        secrets.choice("!@#$%"),                 # At least 1 special character
    ]
    password += [secrets.choice(alphabet) for _ in range(length - 3)]
    secrets.SystemRandom().shuffle(password)
    return ''.join(password)
```

---

## 8. Complete API Reference

### Base URL: `http://localhost:8000`

### 8.1 Authentication

| Method | Endpoint | Auth | Description |
|---|---|:---:|---|
| `POST` | `/api/auth/token/` | ❌ | Login → returns access + refresh |
| `POST` | `/api/auth/token/refresh/` | ❌ | Renew the access token |
| `POST` | `/api/auth/token/verify/` | ❌ | Check if a token is valid |
| `POST` | `/api/auth/change-password/` | ✅ | Change own password |
| `POST` | `/api/auth/forgot-password/` | ❌ | Send temporary password |
| `POST` | `/api/auth/password-reset/request/` | ❌ | Send reset link |
| `POST` | `/api/auth/password-reset/confirm/` | ❌ | Confirm new password |

**Login example:**
```json
// Request
POST /api/auth/token/
{ "email": "client@bhbank.tn", "password": "MyPassword1" }

// Response
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### 8.2 Admin — Statistics

| Method | Endpoint | Role | Description |
|---|---|:---:|---|
| `GET` | `/api/admin/statistics/` | admin | Dashboard KPIs, charts, top products |
| `GET` | `/api/admin/users/` | admin | Paginated user list |
| `POST` | `/api/admin/users/create/` | admin | Create user + send email |
| `PATCH` | `/api/admin/users/{id}/toggle/` | admin | Enable/disable account |
| `PATCH` | `/api/admin/users/{id}/role/` | admin | Change role |
| `DELETE` | `/api/admin/users/{id}/delete/` | admin | Delete user |
| `GET` | `/api/admin/audit/` | admin | Audit log (filterable by action) |

### 8.3 Products

| Method | Endpoint | Role | Description |
|---|---|:---:|---|
| `GET` | `/api/products/` | all | List active products |
| `GET` | `/api/products/{id}/` | all | Product detail |
| `POST` | `/api/products/` | admin | Create a product |
| `PUT` | `/api/products/{id}/` | admin | Update a product |
| `DELETE` | `/api/products/{id}/` | admin | Delete a product |

### 8.4 Financial Profile

| Method | Endpoint | Role | Description |
|---|---|:---:|---|
| `GET` | `/api/profile/` | client | Get own financial profile |
| `PUT` | `/api/profile/` | client | Update own financial profile |

### 8.5 Recommendations

| Method | Endpoint | Role | Description |
|---|---|:---:|---|
| `GET` | `/api/recommendations/` | client | Own recommendations |
| `POST` | `/api/recommendations/generate/` | client | Generate new recommendations (ML) |
| `POST` | `/api/recommendations/{id}/feedback/` | client | Accept/reject a recommendation |

### 8.6 Advisor

| Method | Endpoint | Role | Description |
|---|---|:---:|---|
| `GET` | `/api/advisor/portfolio/` | advisor | Portfolio statistics |
| `GET` | `/api/advisor/clients/` | advisor | List of assigned clients |
| `GET` | `/api/advisor/clients/{id}/` | advisor | Client detail + recommendations |

### 8.7 Interactive Documentation

```
http://localhost:8000/api/docs/    ← Swagger UI (test endpoints)
http://localhost:8000/api/redoc/   ← ReDoc (readable documentation)
```

---

## 9. Machine Learning Pipeline

### 9.1 K-Means Clustering (Segmentation)

**Location:** `ml/pipeline/`

The **K-Means** algorithm groups clients into homogeneous segments based on their financial characteristics. Unlike supervised approaches, it doesn't need labels — it finds the groups itself.

```
Client data
    │
    ▼
Features: [net_income, monthly_savings, expenses, children, age, risk...]
    │
    ▼
Normalization (StandardScaler) ← Critical: brings all values to the same scale
    │
    ▼
K-Means (k=6 segments)         ← 6 groups: conservative, moderate, dynamic...
    │
    ▼
ClientSegment: segment_label, segment_id
```

**The 6 typical segments:**
- Segment 0: Young workers, modest income, low risk
- Segment 1: Families, average income, savings priority
- Segment 2: Executives, high income, investment-oriented
- Segment 3: Retirees, assets, security-focused
- Segment 4: Entrepreneurs, irregular income, dynamic
- Segment 5: Students, low income, first product

### 9.2 Cosine Similarity Scoring

```
Client profile (vector)    Each product (vector)
[income, risk, ...]        [product_risk, duration, ...]
         │                          │
         └──────────────────────────┘
                    │
                    ▼
         Score = cos(θ) = (A · B) / (|A| × |B|)
                    │
                    ▼
         Score between 0 and 1 (1 = perfectly matched)
```

**Cosine similarity** measures the angle between two vectors in a multi-dimensional space. A score close to 1 means the client's profile and the product's characteristics are very well aligned.

---

## 10. Frontend State Management (Zustand)

### What is Zustand?

**Zustand** is a state management library for React, simpler than Redux. It creates "stores" (data repositories) accessible from any component.

### 10.1 AuthStore — Authentication State

**File:** `frontend/src/store/authStore.ts`

```typescript
interface AuthState {
  user: { user_id, username, role, must_change_password } | null
  accessToken: string | null
  refreshToken: string | null
  login(access, refresh): void    // Login: decodes JWT and stores data
  logout(): void                  // Logout: clears the store
  updateTokens(access, refresh): void
}
```

**Persistence:** Zustand's `persist()` automatically saves to `localStorage` under the key `bankreco_auth`. The user stays logged in after page refresh.

### 10.2 ThemeStore — Dark/Light Theme

**File:** `frontend/src/store/themeStore.ts`

```typescript
interface ThemeState {
  isDark: boolean
  toggle(): void   // Adds/removes the 'dark' class on <html>
}
```

TailwindCSS in `class` mode reads the `dark` class on the `<html>` element to switch all colors automatically.

---

## 11. Frontend Routing (React Router)

**File:** `frontend/src/main.tsx`

```typescript
// Route protection by role
<Route path="/admin/*"   element={<RequireRole role="admin">...</RequireRole>} />
<Route path="/advisor/*" element={<RequireRole role="advisor">...</RequireRole>} />
<Route path="/client/*"  element={<RequireRole role="client">...</RequireRole>} />
```

**Redirect after login:**
```typescript
if (user?.must_change_password) navigate('/change-password')
else if (user?.role === 'admin')   navigate('/admin/dashboard')
else if (user?.role === 'advisor') navigate('/advisor/portfolio')
else                               navigate('/client/dashboard')
```

---

## 12. Internationalization (i18n)

**Library:** `react-i18next`

**Translation files:**
- `frontend/src/i18n/locales/fr.json` — French texts
- `frontend/src/i18n/locales/en.json` — English texts

**Usage in components:**
```typescript
const { t } = useTranslation()
<p>{t('login.form_title')}</p>  // Displays "Welcome back 👋" in EN or "Bon retour 👋" in FR
```

**Key structure:**
```json
{
  "login": {
    "form_title": "Welcome back 👋",
    "forgot_password": "Forgot password?",
    "forgot_modal_title": "Forgot password?"
  },
  "admin_dashboard": { ... },
  "common": { ... }
}
```

---

## 13. Email Configuration (SMTP)

**File:** `backend/bankreco/settings/base.py`

```python
EMAIL_BACKEND       = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST          = 'smtp.gmail.com'
EMAIL_PORT          = 587
EMAIL_HOST_USER     = 'your@gmail.com'
EMAIL_HOST_PASSWORD = 'your-gmail-app-password'
EMAIL_USE_TLS       = True
DEFAULT_FROM_EMAIL  = 'BankReco <noreply@bankreco.dz>'
```

**In development:** Change `EMAIL_BACKEND` to `django.core.mail.backends.console.EmailBackend` to print emails to the terminal without SMTP.

**Emails sent:**

| Event | Template | Content |
|---|---|---|
| Account creation (admin) | `account_created.html` | Email, role, temporary password |
| Forgot password | `forgot_password.html` | Temporary password (24h) |
| Password reset (link) | `password_reset.html` | Secure link (1h) |

---

## 14. Environment Variables

**File:** `backend/.env` (create from `.env.example`)

```env
# Django
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
USE_POSTGRESQL=False    # True to switch from SQLite to PostgreSQL
DB_NAME=bankreco
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# JWT
JWT_ACCESS_TOKEN_LIFETIME_MINUTES=60
JWT_REFRESH_TOKEN_LIFETIME_HOURS=24

# Email SMTP
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your@gmail.com
EMAIL_HOST_PASSWORD=app-password
EMAIL_USE_TLS=True

# Frontend
FRONTEND_URL=http://localhost:5173
```

---

## 15. How to Run the Project

### Django Backend

```bash
# 1. Go to the backend directory
cd backend

# 2. Create virtual environment (first time)
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file (copy from .env.example)

# 5. Apply migrations (create DB tables)
python manage.py migrate

# 6. Create a superadmin
python manage.py createsuperuser

# 7. Start the server
python manage.py runserver
# → Available at http://localhost:8000
```

### React Frontend

```bash
# 1. Go to the frontend directory
cd frontend

# 2. Install npm dependencies
npm install

# 3. Start the development server
npm run dev
# → Available at http://localhost:5173
```

---

## 16. Security

| Mechanism | Implementation | File |
|---|---|---|
| **Password hashing** | Django PBKDF2 (default algorithm) | automatic via `set_password()` |
| **Secure JWT** | HMAC-SHA256 signature | `settings/base.py` |
| **Brute-force protection** | 15min lockout after 5 failures | `accounts/models.py` |
| **CORS** | Allows only `localhost:5173` | `settings/base.py` |
| **Temp token expiry** | Temp password invalid after 24h | `serializers_jwt.py` |
| **Strict roles** | Each endpoint checks the role | `decorators.py` + DRF permissions |
| **One-time tokens** | PasswordResetToken marked `used_at` | `models.py` |

---

## 17. Role-Based Access Control

| Feature | Client | Advisor | Admin |
|---|:---:|:---:|:---:|
| Login / Change password | ✅ | ✅ | ✅ |
| View own recommendations | ✅ | ❌ | ❌ |
| Fill questionnaire | ✅ | ❌ | ❌ |
| View own portfolio clients | ❌ | ✅ | ❌ |
| View all users | ❌ | ❌ | ✅ |
| Create/delete users | ❌ | ❌ | ✅ |
| Manage products | ❌ | ❌ | ✅ |
| View audit log | ❌ | ❌ | ✅ |
| View dashboard KPIs | ❌ | ✅ (own) | ✅ (all) |

---

## 18. Glossary of Concepts

| Term | Definition |
|---|---|
| **JWT** | JSON Web Token — a signed token containing user information, verified on every request |
| **REST API** | Communication interface between frontend and backend via HTTP (GET, POST, PUT, DELETE) |
| **DRF** | Django REST Framework — library simplifying REST API creation with Django |
| **ORM** | Object Relational Mapper — Django ORM translates Python objects into SQL queries |
| **Middleware** | Code executed automatically between receiving a request and sending the response |
| **Serializer** | Converts Python objects (Django models) to JSON (and vice versa) |
| **Zustand** | React state management library, simpler than Redux |
| **Vite** | Ultra-fast frontend build tool, replaces Webpack |
| **TailwindCSS** | Utility-first CSS framework — predefined classes instead of writing raw CSS |
| **Framer Motion** | Declarative React animation library |
| **K-Means** | Unsupervised clustering algorithm that groups data into k clusters |
| **Cosine Similarity** | Similarity measure between two vectors, value between 0 (different) and 1 (identical) |
| **CORS** | Cross-Origin Resource Sharing — mechanism allowing the frontend (port 5173) to call the backend (port 8000) |
| **PBKDF2** | Password hashing algorithm used by Django (very secure) |
| **Migration** | Django file describing a database schema change |
| **Access Token** | Short-lived JWT token used to authenticate API requests |
| **Refresh Token** | Long-lived JWT token used to obtain a new access token |
| **SMTP** | Simple Mail Transfer Protocol — email sending protocol |
| **Axios Interceptor** | Function that runs automatically before every HTTP request |
| **Zustand Persist** | Automatic store saving to localStorage |
| **i18n** | Internationalization — interface translation system (here FR/EN) |
| **Hot Reload** | Automatic browser refresh when source code changes |
| **Payload** | The middle part of a JWT containing the encoded data (user_id, role...) |
| **Claims** | Custom fields added to a JWT payload (here: user_id, username, role) |
| **Hashing** | One-way transformation of a password into an unreadable string (cannot be reversed) |

---

*Documentation generated on 2026-06-06 · BankReco Final Year Project · BH Bank Tunisia*
