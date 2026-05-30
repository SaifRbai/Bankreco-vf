# BankReco

Personalized banking-product recommendation system powered by machine learning (K-Means 6-cluster segmentation + weighted cosine similarity). Final-year project (PFE) built for BH Bank.

> **First time on this machine?** Read **[INSTALL.md](INSTALL.md)** end-to-end.

## Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 4.2 + Django REST Framework + SimpleJWT |
| Frontend | React 19 + Vite + TailwindCSS + Framer Motion + Recharts |
| ML | scikit-learn (K-Means 6 clusters, cosine scoring) |
| ETL | Talend-style Python jobs |
| Database | SQLite (dev) / PostgreSQL (production-ready) |
| API docs | drf-spectacular (Swagger UI + Redoc) |

## Project layout

```
yacine_VFinal/
├── backend/          Django project (apps/, bankreco/, manage.py, requirements.txt)
├── frontend/         React + Vite application
├── ml/               Standalone ML pipeline (preprocessing, segmentation, scoring, training)
├── talend/           ETL jobs (ingestion -> cleaning -> export)
├── docs/             Project documentation, technical reports, legacy guides
├── scripts/          Helper batch scripts (setup, start, demo-account reset)
├── .env.example      Template for backend/.env (secrets, DB, SMTP)
├── .gitignore
├── README.md         This file
└── INSTALL.md        First-time setup guide (English)
```

## Quick start (after [INSTALL.md](INSTALL.md))

```powershell
# From the project root
scripts\start.bat
```

Backend on http://localhost:8000, frontend on http://localhost:5173. The browser opens automatically.

## Demo accounts

Created by `python manage.py seed_demo` (run during setup).

| Role | Email | Password |
|------|-------|----------|
| Administrator | `admin@bankreco.dz` | `Admin@2026!` |
| Advisor (Tunis-Centre) | `imen@bankreco.dz` | `Demo@2026!` |
| Advisor (Sfax) | `karim@bankreco.dz` | `Demo@2026!` |
| Client (student) | `amine@demo.bankreco.dz` | `Demo@2026!` |
| Client (young professional) | `sarra@demo.bankreco.dz` | `Demo@2026!` |
| Client (family) | `mehdi@demo.bankreco.dz` | `Demo@2026!` |
| Client (executive) | `nadia@demo.bankreco.dz` | `Demo@2026!` |
| Client (self-employed) | `youssef@demo.bankreco.dz` | `Demo@2026!` |
| Client (divorced) | `hela@demo.bankreco.dz` | `Demo@2026!` |
| Client (retired) | `rachid@demo.bankreco.dz` | `Demo@2026!` |

## Architecture overview

```
HTTP (DRF JSON / React)
    |
    v
backend/apps/                      Django apps: accounts, profiles, products, recommendations, dashboard
    |
    v
backend/apps/recommendations/services.py    Gateway -> RecommendationService
    |
    v
ml/pipeline/recommendation.py     RecommendationEngine: segmentation -> filter -> score -> rank -> justify
    |
    v
ml/models/                         Trained artifacts: scaler.pkl, kmeans_model.pkl, segment_labels.json
```

## Main API endpoints

| Method | URL | Audience |
|--------|-----|----------|
| POST | `/api/auth/token/` | Public (login) |
| PUT | `/api/auth/change-password/` | Authenticated |
| POST | `/api/auth/password-reset/request/` | Public |
| POST | `/api/auth/password-reset/confirm/` | Public |
| GET / PUT | `/api/profile/me/` | Client |
| POST | `/api/profile/questionnaire/` | Client (triggers ML) |
| GET | `/api/recommendations/` | Client |
| POST | `/api/recommendations/{id}/feedback/` | Client |
| GET | `/api/recommendations/segment/me/` | Client |
| CRUD | `/api/products/` | Public read / Admin write |
| GET | `/api/advisor/portfolio/` | Advisor |
| GET | `/api/admin/statistics/` | Admin |
| CRUD | `/api/admin/users/` | Admin |
| GET | `/api/admin/audit-logs/` | Admin |

Interactive Swagger UI lives at `http://localhost:8000/api/docs/` once the backend is running.

## Tests

```powershell
# Backend (84 tests: 25 ML + 59 API)
cd backend
python manage.py test

# ML only (25 tests)
python manage.py test apps.recommendations.test_ml_pipeline

# ML smoke test
cd ..
python ml/pipeline/verify_recommendation.py

# ML evaluation on 550 synthetic clients
python ml/run_evaluation.py
```

## ML pipeline

Trained artifacts (`scaler.pkl`, `kmeans_model.pkl`, `segment_labels.json`) are shipped under `ml/models/`. To retrain from scratch:

```powershell
# 1. Generate 555 synthetic clients
python ml/data/generate_synthetic.py

# 2. ETL pipeline (ingestion -> cleaning -> export)
python talend/run_etl_pipeline.py

# 3. Retrain preprocessing + segmentation
python ml/pipeline/preprocessing.py
python ml/pipeline/segmentation.py

# 4. Evaluate
python ml/run_evaluation.py
```

Current metrics (`ml/models/recommendation_evaluation.json`):
- Catalog coverage: 70%
- Mean Top-1 score: 0.85
- Precision@5: 0.44 (+74% vs random baseline)
- Engine latency: 21 ms

## Documentation index

All documents live under `docs/`:

- `DOCUMENTATION_TECHNIQUE.md` - technical documentation
- `GUIDE_BASE_DE_DONNEES.md` - database guide
- `GUIDE_POSTGRESQL.md` - PostgreSQL migration guide
- `GUIDE_TALEND.md` - Talend / ETL guide
- `GUIDE_DEMO.md` - demo walkthrough
- `RAPPORT_PFE.md` - final-project report
- `RAPPORT_CONFORMITE.md` - compliance report
- `SOUTENANCE_TECHNIQUE.md` - defense notes
- `SUIVI_TACHES.md` - 60-task tracker
- `TALEND_EQUIVALENCE.md` - Talend / Python mapping
- `COMPTES_BHBANK.md` - BH Bank account notes
- `README_LEGACY_FR.md` / `INSTALLATION_LEGACY_FR.md` - original French docs

## License

Academic project (PFE). All rights reserved.
