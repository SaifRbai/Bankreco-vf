# BankReco

Système de recommandation bancaire personnalisée basé sur le machine learning (K-Means + similarité cosinus). Projet de Fin d'Études (PFE) — stack Django REST + React + Scikit-learn + Talend.

## Stack

| Couche | Technologie |
|--------|------------|
| Backend | Django 4.2 + DRF 3.14 + SimpleJWT |
| Frontend | React 19 + Vite + Tailwind + Framer Motion + Recharts |
| ML | Scikit-learn (K-Means 6 clusters, scoring cosinus) |
| ETL | Talend (jobs Python) |
| DB | SQLite (dev) / PostgreSQL (prod-ready) |
| API Docs | drf-spectacular (Swagger UI + Redoc) |

## Démarrage rapide

### Prérequis
- Python 3.10+ (testé 3.14)
- Node.js 18+
- pip + npm

### Backend (port 8000)

```bash
cd bankreco
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo     # crée 10 comptes démo + recos ML
python manage.py runserver
```

### Frontend (port 5173)

```bash
cd frontend
npm install
npm run dev
```

### Tout en un (Windows)

```bash
start.bat
```

→ Backend http://localhost:8000 — Frontend http://localhost:5173

## Comptes de démonstration

| Rôle | Email | Password |
|------|-------|----------|
| Admin | `admin@bankreco.dz` | `Admin@2026!` |
| Conseiller | `imen@bankreco.dz` | `Demo@2026!` |
| Client | `mehdi@demo.bankreco.dz` | `Demo@2026!` |

Voir `python manage.py seed_demo` pour la liste complète (7 clients + 2 conseillers + 1 admin).

## Documentation

- **HOW_TO_RUN.md** — guide d'installation/lancement détaillé
- **CLAUDE.md** — instructions pour Claude Code
- **SUIVI_TACHES.md** — avancement des 60 tâches du PFE
- **frontend/SUIVI_FRONTEND.md** — avancement frontend
- **/api/docs/** — Swagger UI (interface interactive)
- **/api/redoc/** — Redoc (documentation lisible)
- **/api/schema/** — schéma OpenAPI brut

## Architecture

```
HTTP (DRF JSON / React)
    ↓
apps/                ← Django apps (accounts, profiles, products, recommendations, dashboard)
    ↓
apps/recommendations/services.py    ← Gateway ML (RecommendationService)
    ↓
ml/pipeline/         ← Pipeline standalone (preprocessing → segmentation → scoring)
    ↓
ml/models/           ← Artefacts entraînés (scaler.pkl, kmeans_model.pkl, segment_labels.json)
```

Le moteur ML segmente le client (K-Means 6 clusters), filtre les produits par règles métier, score par similarité cosinus pondérée, et retourne le Top-5 avec justifications.

## Endpoints API principaux

| Méthode | Endpoint | Rôle |
|---------|----------|------|
| POST | `/api/auth/token/` | Public (login) |
| PUT | `/api/auth/change-password/` | Auth |
| POST | `/api/auth/password-reset/request/` | Public |
| POST | `/api/auth/password-reset/confirm/` | Public |
| GET/PUT | `/api/profile/me/` | Client |
| POST | `/api/profile/questionnaire/` | Client (déclenche le ML) |
| GET | `/api/recommendations/` | Client |
| POST | `/api/recommendations/{id}/feedback/` | Client |
| GET | `/api/recommendations/segment/me/` | Client |
| CRUD | `/api/products/` | Public lecture / Admin écriture |
| GET | `/api/advisor/portfolio/` | Conseiller |
| GET | `/api/admin/statistics/` | Admin |
| CRUD | `/api/admin/users/` | Admin |
| GET | `/api/admin/audit-logs/` | Admin |
| GET | `/api/admin/advisors/` | Admin |
| POST | `/api/admin/users/{id}/assign-advisor/` | Admin |

Documentation interactive complète sur `/api/docs/` après lancement.

## Tests

```bash
# Backend (84 tests)
python manage.py test

# Backend — ML uniquement (25 tests)
python manage.py test apps.recommendations.test_ml_pipeline

# Pipeline ML — smoke test
python ml/pipeline/verify_recommendation.py

# Évaluation ML sur 550 clients
python ml/run_evaluation.py
```

## Pipeline ML

Les artefacts sont déjà entraînés dans `ml/models/`. Pour réentraîner :

```bash
# ETL
python ml/data/generate_synthetic.py
python talend/run_etl_pipeline.py

# Segmentation
python ml/pipeline/preprocessing.py
python ml/pipeline/segmentation.py

# Évaluation
python ml/run_evaluation.py
```

Métriques actuelles (rapport `ml/models/recommendation_evaluation.json`) :
- Coverage catalogue : 70%
- Top-1 score moyen : 0.85
- Precision@5 : 0.44 (+74% vs aléatoire)
- Latence moteur : 21 ms

## Variables d'environnement (`.env`)

```env
SECRET_KEY=...
DEBUG=True
USE_POSTGRESQL=False
DB_NAME=bankreco_db
DB_USER=postgres
DB_PASSWORD=...
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=...
EMAIL_HOST_PASSWORD=...
DEFAULT_FROM_EMAIL=BankReco <noreply@bankreco.dz>
```

En dev, les emails passent par le backend console (visibles dans le terminal `runserver`).

## Structure du projet

```
bankreco/
├── apps/                   ← Django apps (accounts, profiles, products, recommendations, dashboard)
├── bankreco/               ← Settings + URLs racine
├── frontend/               ← Application React (13 pages + 15 composants)
├── ml/                     ← Pipeline ML (pipeline/, models/, notebooks/, data/)
├── talend/                 ← Jobs ETL Python
├── templates/              ← Templates Django (login HTML + emails)
├── static/
├── manage.py
├── requirements.txt
├── start.bat               ← Lance backend + frontend simultanément
└── README.md               ← ce fichier
```

## Licence

Projet académique (PFE). Tous droits réservés.
