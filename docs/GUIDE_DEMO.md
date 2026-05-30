# Guide complet — Démarrer et démontrer BankReco

> Tout ce qu'il faut savoir pour lancer le projet et montrer la partie ML, dans un seul fichier.
>
> Dernière mise à jour : 2026-05-24

---

## Sommaire

1. [Prérequis](#1-prérequis)
2. [Démarrer le projet](#2-démarrer-le-projet)
3. [Vérifier que tout tourne](#3-vérifier-que-tout-tourne)
4. [Se connecter — comptes de démonstration](#4-se-connecter--comptes-de-démonstration)
5. [URLs principales](#5-urls-principales)
6. [Montrer la partie ML — 5 façons](#6-montrer-la-partie-ml--5-façons)
7. [Scénario de soutenance (5 min chrono)](#7-scénario-de-soutenance-5-min-chrono)
8. [Dépannage rapide](#8-dépannage-rapide)
9. [Architecture en une page](#9-architecture-en-une-page)
10. [Annexes](#10-annexes)

---

## 1. Prérequis

| Outil | Version requise | Vérification |
|---|---|---|
| Python | 3.10+ (testé 3.14) | `python --version` |
| Node.js | 18+ | `node --version` |
| npm | 9+ | `npm --version` |
| PostgreSQL | 16+ (déjà installé) | service `postgresql-x64-16` actif |
| pgAdmin 4 | optionnel mais utile | dans le menu Démarrer |

**Vérifier que PostgreSQL tourne :**
```powershell
Get-Service postgresql-x64-16
```
Doit afficher `Status = Running`.

**Variables d'environnement (`.env`) — déjà configuré :**
```env
USE_POSTGRESQL=True
DB_NAME=bankreco_db
DB_USER=postgres
DB_PASSWORD=0000
DB_HOST=localhost
DB_PORT=5432
```

---

## 2. Démarrer le projet

### Option A — Démarrage rapide (Windows, recommandé)

```powershell
cd E:\yassou\projet\bankreco
.\start.bat
```

Ce script ouvre deux fenêtres :
- Backend Django sur **port 8000**
- Frontend Vite sur **port 5173**

### Option B — Manuel (deux terminaux)

**Terminal 1 — Backend**
```powershell
cd E:\yassou\projet\bankreco
python manage.py runserver
```
Tu dois voir :
```
Starting development server at http://127.0.0.1:8000/
```

**Terminal 2 — Frontend**
```powershell
cd E:\yassou\projet\bankreco\frontend
npm run dev
```
Tu dois voir :
```
VITE v... ready in ... ms
  ➜  Local:   http://localhost:5173/
```

### Première installation (à faire une seule fois)

Si c'est la première fois sur cette machine :
```powershell
cd E:\yassou\projet\bankreco
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo

cd frontend
npm install
```

---

## 3. Vérifier que tout tourne

Test rapide en une commande PowerShell :
```powershell
curl.exe -s -o NUL -w "Backend: %{http_code}`n" http://127.0.0.1:8000/api/products/
curl.exe -s -o NUL -w "Frontend: %{http_code}`n" http://localhost:5173/
```

Attendu :
- Backend : **401** (normal, refus sans token)
- Frontend : **200**

---

## 4. Se connecter — comptes de démonstration

Tous les mots de passe BH Bank sont `BhBank@2026!` (sauf l'admin).

### Admin (accès total)
| Email | Mot de passe |
|---|---|
| `BhBank@gmail.com` | `Admin@2026!` |

### Conseillers
| Email | Mot de passe | Note |
|---|---|---|
| `karim.trabelsi@bhbank.tn` | `BhBank@2026!` | Accès direct (Sfax) |
| `imen.benali@bhbank.tn` | `BhBank@2026!` | Doit changer le mdp au 1er login (Tunis Centre) |

### Clients
| Email | Mot de passe | Note |
|---|---|---|
| `sarra.bouzid@bhbank.tn` | `BhBank@2026!` | **Accès direct — utiliser pour les démos client** |
| `mehdi.gharbi@bhbank.tn` | `BhBank@2026!` | Doit changer le mdp au 1er login |
| `amine.khalfaoui@bhbank.tn` | `BhBank@2026!` | Doit changer le mdp au 1er login |

### Comportements à connaître
- **Lockout :** après 5 échecs de mot de passe, le compte est verrouillé 15 minutes.
- **must_change_password :** les comptes avec ce flag sont redirigés vers la page de changement de mdp à la 1ère connexion.
- **Reset par email :** la page « Mot de passe oublié » envoie un lien valable 1h (email visible dans la console Django en dev).

---

## 5. URLs principales

| Quoi | URL |
|---|---|
| 🌐 **Application web** (interface React) | http://localhost:5173 |
| ⚙️ Administration Django | http://localhost:8000/django-admin/ |
| 📚 **Swagger UI** (API interactive) | http://localhost:8000/api/docs/ |
| 📖 Redoc (API lecture) | http://localhost:8000/api/redoc/ |
| 📄 OpenAPI schema brut | http://localhost:8000/api/schema/ |
| 🗄️ pgAdmin (PostgreSQL) | s'ouvre dans le navigateur au lancement |

### URLs internes de l'app web (après login)
- `/client/dashboard` — dashboard client (segment + Top-5)
- `/client/profile` — profil financier éditable
- `/client/questionnaire` — questionnaire 4 étapes (déclenche le ML)
- `/advisor/portfolio` — portefeuille du conseiller
- `/admin/dashboard` — KPIs globaux
- `/admin/users` — gestion des utilisateurs
- `/admin/products` — catalogue produits (CRUD)
- `/admin/audit-logs` — journal d'audit

---

## 6. Montrer la partie ML — 5 façons

### 🎬 Façon 1 — Dans l'app (le plus visuel)

**Côté client** — login avec `sarra.bouzid@bhbank.tn` :
- Dashboard affiche le **segment K-Means** assigné (ex: « Affluent Investor »)
- Le **Top-5** avec **scores de confiance** et **justifications textuelles** générés par le moteur ML
- Bouton « Refaire le questionnaire » → re-déclenche le pipeline en temps réel

**Côté admin** — login avec `BhBank@gmail.com` :
- Dashboard admin → **Pie chart de répartition des 6 segments** sur 550 clients
- Bar chart des **Top-5 produits les plus recommandés** (agrégation du moteur)

### 📓 Façon 2 — Les notebooks Jupyter (le plus pédagogique)

```powershell
cd E:\yassou\projet\bankreco
jupyter notebook ml/notebooks/
```

4 notebooks à parcourir dans l'ordre :

| # | Notebook | Contenu |
|---|---|---|
| 1 | `01_eda.ipynb` | EDA sur 550 clients : distributions, corrélations, heatmaps |
| 2 | `02_clustering.ipynb` | Choix de K : Elbow method + silhouette ; comparaison K-Means vs Hierarchical vs GMM ; visualisation PCA 2D |
| 3 | `03_recommendation.ipynb` | Construction du scoring cosinus (vecteur 10D), business rules, justifications |
| 4 | `04_evaluation.ipynb` | Évaluation finale : Precision@5, coverage, diversity |

### ⚙️ Façon 3 — Pipeline ML standalone (sans Django)

```powershell
cd E:\yassou\projet\bankreco
python ml/pipeline/verify_recommendation.py
```

Démontre le pipeline complet sur un client de test :
1. **Preprocessing** : encodage des features + normalisation
2. **Segmentation K-Means** : assignation à un des 6 clusters
3. **Filtrage business rules** : éligibilité par âge/situation
4. **Scoring cosinus** : ranking de tous les produits éligibles
5. **Top-5 + justifications** : sortie finale formatée

### 📊 Façon 4 — Évaluation quantitative (les chiffres du rapport)

```powershell
python ml/run_evaluation.py
```

Exécute le moteur sur les **550 profils** et écrit dans `ml/models/recommendation_evaluation.json` :

| Métrique | Valeur | Interprétation |
|---|---|---|
| Clients évalués | 550 | Dataset synthétique complet |
| **Coverage @ 5** | **95.0%** | 19/20 produits apparaissent au moins une fois dans un Top-5 |
| **Top-1 score moyen** | **0.886** | Confiance du premier produit recommandé |
| Diversity @ 5 | 1.64 | Nombre moyen de familles distinctes par Top-5 |
| **Precision@5** | **0.477** | vs baseline rule-only à 0.250 → **+90.8%** |
| **Latence moteur** | **9.74 ms** | Par client (end-to-end) |

### 🧪 Façon 5 — Tests automatisés ML (25 tests verts)

```powershell
python manage.py test apps.recommendations.test_ml_pipeline
```

Couvre :
- `BusinessRulesTests` — éligibilité par âge, affinité segment×produit
- `PreprocessingPipelineTests` — chargement et transformation des features
- `ProductScorerTests` — encodage 10D du client/produit, mapping risk, cosine similarity
- `SegmentationPipelineTests` — wrapper K-Means, prédiction de cluster
- `RecommendationEngineTests` — pipeline complet sur cas extrêmes (étudiant 22 ans, retraité 65 ans)

Résultat attendu : `Ran 25 tests in X.Xs — OK`

---

## 7. Scénario de soutenance (5 min chrono)

| Temps | Action | Cible |
|---|---|---|
| 0:00 | Lance `.\start.bat` (déjà fait avant la soutenance) | — |
| 0:00 → 0:45 | Login client `sarra.bouzid` → **montre dashboard avec segment + Top-5 + justifications** | Visuel UI |
| 0:45 → 1:45 | Ouvre `02_clustering.ipynb` → cellule **Elbow + silhouette** → explique pourquoi K=6 | Choix méthodologique |
| 1:45 → 2:45 | Ouvre `03_recommendation.ipynb` → cellule **encode_client / encode_product / cosine** sur 1 exemple | Cœur algorithmique |
| 2:45 → 3:45 | Terminal : lance `python ml/run_evaluation.py` en live → métriques s'affichent | Rigueur quantitative |
| 3:45 → 4:30 | Login admin `BhBank@gmail.com` → dashboard → **camembert des 6 segments sur 550 clients** | Vision globale |
| 4:30 → 5:00 | Ouvre Swagger `http://localhost:8000/api/docs/` → montre les endpoints groupés par tag | Qualité API |

---

## 8. Dépannage rapide

### Le runserver ne démarre pas
```powershell
# Vérifier que rien n'écoute déjà sur 8000
Get-NetTCPConnection -LocalPort 8000 -State Listen
# Tuer si besoin :
Stop-Process -Id <PID> -Force
```

### Erreur de connexion PostgreSQL
```powershell
# Vérifier que le service tourne
Get-Service postgresql-x64-16
# Tester la connexion
$env:PGPASSWORD="0000"
& "C:\Program Files\PostgreSQL\16\bin\psql.exe" -U postgres -h localhost -d bankreco_db -c "\dt"
```

### Le frontend Vite ne charge pas (5173 -> 000)
Vite peut binder sur IPv6 uniquement. Utilise toujours `http://localhost:5173/` (pas `127.0.0.1:5173`).

### Compte verrouillé (5 échecs)
```powershell
cd E:\yassou\projet\bankreco
python manage.py shell -c "from django.contrib.auth import get_user_model; U=get_user_model(); u=U.objects.get(email='EMAIL_ICI'); u.reset_failed_attempts(); print('unlocked')"
```

### Mot de passe oublié pour un compte
```powershell
python manage.py shell -c "from django.contrib.auth import get_user_model; U=get_user_model(); u=U.objects.get(email='EMAIL_ICI'); u.set_password('NOUVEAU_MDP'); u.must_change_password=False; u.save(); print('reset OK')"
```

### Repartir d'une base PostgreSQL vide
```powershell
# Supprime toutes les données et recrée le schéma
python manage.py flush --no-input
python manage.py migrate
python manage.py seed_demo
```

### Revenir à SQLite (mode démo portable)
Dans `.env` :
```env
USE_POSTGRESQL=False
```
Puis redémarrer le runserver. La base `db.sqlite3` est utilisée (filet de sécurité `db.sqlite3.bak` existe).

---

## 9. Architecture en une page

```
┌───────────────────────────────────────────────────────────────────────┐
│  NAVIGATEUR (utilisateur)                                             │
│  http://localhost:5173                                                │
└───────────────────────────────────────────────────────────────────────┘
                                  │ HTTP (REST + JWT)
                                  ▼
┌───────────────────────────────────────────────────────────────────────┐
│  FRONTEND  —  React 19 + Vite + Tailwind + Framer Motion + Recharts   │
│  - 13 pages, 15 composants                                            │
│  - Axios avec refresh JWT automatique                                 │
│  - Pages par rôle : client / advisor / admin                          │
└───────────────────────────────────────────────────────────────────────┘
                                  │ /api/*
                                  ▼
┌───────────────────────────────────────────────────────────────────────┐
│  BACKEND  —  Django 4.2 + DRF + SimpleJWT                             │
│                                                                       │
│  apps/                                                                │
│   ├── accounts/         User custom, JWT, lockout, audit log          │
│   ├── profiles/         FinancialProfile, questionnaire               │
│   ├── products/         BankProduct CRUD + soft delete                │
│   ├── recommendations/  Recommendation, ClientSegment, feedback       │
│   └── dashboard/        Stats admin, portfolio advisor                │
│                                                                       │
│  apps/recommendations/services.py   ◄── gateway vers le ML            │
└───────────────────────────────────────────────────────────────────────┘
                                  │ appel direct (in-process)
                                  ▼
┌───────────────────────────────────────────────────────────────────────┐
│  ML PIPELINE  —  Scikit-learn (K-Means 6 clusters + cosine scoring)   │
│                                                                       │
│  ml/pipeline/                                                         │
│   ├── preprocessing.py    encodage + StandardScaler                   │
│   ├── segmentation.py     K-Means wrapper (load/predict)              │
│   ├── business_rules.py   matrice 6 segments × 20 produits            │
│   ├── scoring.py          vecteur 10D + cosine pondéré                │
│   └── recommendation.py   orchestrateur Top-5 + justifications        │
│                                                                       │
│  ml/models/              scaler.pkl, kmeans_model.pkl, labels JSON    │
└───────────────────────────────────────────────────────────────────────┘
                                  │ ORM Django
                                  ▼
┌───────────────────────────────────────────────────────────────────────┐
│  DATABASE  —  PostgreSQL 16  (bankreco_db, port 5432)                 │
│  19 tables : users, products, recos, segments, audit_logs, ...        │
└───────────────────────────────────────────────────────────────────────┘
```

---

## 10. Annexes

### Documentation existante dans le repo
- `README.md` — quick start
- `INSTALLATION.md` — installation détaillée
- `DOCUMENTATION_TECHNIQUE.md` — architecture technique
- `GUIDE_POSTGRESQL.md` — détails PostgreSQL
- `GUIDE_BASE_DE_DONNEES.md` — schéma BD
- `GUIDE_TALEND.md` — ETL Talend
- `SUIVI_TACHES.md` — avancement des 60 tâches PFE
- `frontend/SUIVI_FRONTEND.md` — avancement frontend
- `RAPPORT_PFE.md` — rapport markdown brut
- `Rapport/latex/main.pdf` — **rapport PFE final (119 pages, avec annexe screenshots + comptes)**

### Endpoints API à connaître
| Méthode | Endpoint | Rôle |
|---|---|---|
| POST | `/api/auth/token/` | Login (public) |
| POST | `/api/auth/token/refresh/` | Refresh JWT |
| PUT | `/api/auth/change-password/` | Auth |
| POST | `/api/auth/password-reset/request/` | Reset mdp (public) |
| GET/PUT | `/api/profile/me/` | Client |
| POST | `/api/profile/questionnaire/` | Client (déclenche le ML) |
| GET | `/api/recommendations/` | Client |
| POST | `/api/recommendations/{id}/feedback/` | Client (accept/reject) |
| GET | `/api/recommendations/segment/me/` | Client |
| CRUD | `/api/products/` | Lecture publique, écriture admin |
| GET | `/api/advisor/portfolio/` | Conseiller |
| GET | `/api/admin/statistics/` | Admin |
| CRUD | `/api/admin/users/` | Admin |
| GET | `/api/admin/audit-logs/` | Admin |
| GET | `/api/admin/advisors/` | Admin |
| POST | `/api/admin/users/{id}/assign-advisor/` | Admin |

### Tests
```powershell
# Toute la suite (84 tests)
python manage.py test

# ML uniquement (25 tests)
python manage.py test apps.recommendations.test_ml_pipeline

# Une seule app
python manage.py test apps.dashboard
```

### Commandes Django utiles
```powershell
python manage.py seed_demo          # créer / mettre à jour les comptes démo + recos
python manage.py seed_demo --reset  # supprime puis recrée les comptes démo
python manage.py seed_demo --skip-ml  # crée les comptes sans lancer le ML
python manage.py create_admin       # créer l'admin initial
python manage.py shell              # shell Django interactif
python manage.py dbshell            # shell SQL direct sur la base
python manage.py showmigrations     # voir l'état des migrations
```

### Régénérer les artefacts ML (re-training)
```powershell
# Données synthétiques
python ml/data/generate_synthetic.py

# ETL Talend (3 jobs : ingestion → nettoyage → export)
python talend/run_etl_pipeline.py

# Pipeline ML
python ml/pipeline/preprocessing.py
python ml/pipeline/segmentation.py
python ml/run_evaluation.py
```

---

**Tu es prêt pour la soutenance. Bonne chance !** 🎯
