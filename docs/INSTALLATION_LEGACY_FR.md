# Guide d'installation et de lancement — BankReco

> Comment installer et lancer le projet BankReco sur votre PC actuel ou sur un PC neuf, étape par étape, sans rien oublier.

---

## Table des matières

1. [Prérequis logiciels](#1-prérequis-logiciels)
2. [Récupérer le code](#2-récupérer-le-code)
3. [Configurer l'environnement Python](#3-configurer-lenvironnement-python)
4. [Installer les dépendances backend](#4-installer-les-dépendances-backend)
5. [Configurer le fichier `.env`](#5-configurer-le-fichier-env)
6. [Initialiser la base de données](#6-initialiser-la-base-de-données)
7. [Charger les données de démonstration](#7-charger-les-données-de-démonstration)
8. [Installer et lancer le frontend](#8-installer-et-lancer-le-frontend)
9. [Lancer l'application complète](#9-lancer-lapplication-complète)
10. [Comptes de connexion](#10-comptes-de-connexion)
11. [URLs utiles](#11-urls-utiles)
12. [Tests](#12-tests)
13. [Réentraîner le modèle ML (optionnel)](#13-réentraîner-le-modèle-ml-optionnel)
14. [Passer en PostgreSQL (optionnel)](#14-passer-en-postgresql-optionnel)
15. [Résolution des problèmes courants](#15-résolution-des-problèmes-courants)

---

## 1. Prérequis logiciels

À installer **avant** de cloner le projet :

| Logiciel | Version min | Lien | Vérification |
|----------|-------------|------|--------------|
| **Python** | 3.10+ (testé 3.14) | https://www.python.org/downloads/ | `python --version` |
| **Node.js** | 18+ (testé 22) | https://nodejs.org/ | `node --version` |
| **npm** | livré avec Node.js | — | `npm --version` |
| **Git** | n'importe | https://git-scm.com/downloads | `git --version` |
| **PostgreSQL** _(optionnel)_ | 15+ | https://www.postgresql.org/download/ | `psql --version` |

> ⚠️ **Sous Windows**, lors de l'installation Python, cochez la case **"Add Python to PATH"**.
> ⚠️ **Sous Windows**, ouvrez **PowerShell** (pas cmd.exe) pour exécuter les commandes ci-dessous.

---

## 2. Récupérer le code

```powershell
# Sur votre PC actuel : le projet est déjà à E:\yassou\projet\bankreco

# Sur un nouveau PC :
cd C:\Users\VotreNom\Documents
git clone <URL-DU-REPO> bankreco
cd bankreco
```

> Si vous n'avez pas de remote git, **copiez simplement le dossier `bankreco/`** sur le nouveau PC via clé USB, NAS, ou ZIP.

---

## 3. Configurer l'environnement Python

Créer un environnement virtuel isolé (recommandé pour ne pas polluer le Python système) :

```powershell
# Dans le dossier bankreco/
python -m venv venv

# Activer l'environnement (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Si PowerShell bloque le script :
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
# puis réessayer

# Vérifier que vous êtes bien dans le venv (le prompt commence par (venv))
where python   # doit pointer vers ...\bankreco\venv\Scripts\python.exe
```

> Sur Linux/Mac : `source venv/bin/activate`

---

## 4. Installer les dépendances backend

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

Cette étape installe Django 4.2, Django REST Framework, scikit-learn, pandas, numpy, joblib, JWT, CORS, drf-spectacular, Pillow, psycopg2.

---

## 5. Configurer le fichier `.env`

Le fichier `.env` contient les secrets — il **n'est pas dans git**. Sur un nouveau PC, il faut le créer :

```powershell
# Copier le template
Copy-Item .env.example .env

# Éditer .env avec votre éditeur favori (VS Code, Notepad, Notepad++)
notepad .env
```

**Variables à adapter au minimum :**

```env
SECRET_KEY=mettez-50-caracteres-aleatoires-ici
DEBUG=True
USE_POSTGRESQL=False              # garder False pour démarrer rapidement (SQLite)
EMAIL_HOST_USER=votre@email.com   # optionnel en dev (emails affichés dans le terminal)
EMAIL_HOST_PASSWORD=...
```

> En mode développement, les emails sont **affichés dans la console** (pas envoyés). Vous n'avez **pas besoin** de SMTP pour démarrer.

---

## 6. Initialiser la base de données

```powershell
# Créer les tables
python manage.py migrate

# Charger les 20 produits bancaires
python manage.py loaddata apps/products/fixtures/products_initial.json
```

---

## 7. Charger les données de démonstration

Une seule commande crée **10 comptes prêts à l'emploi** avec profils financiers et recommandations ML déjà générées :

```powershell
python manage.py seed_demo
```

Si vous voulez tout recréer depuis zéro :

```powershell
python manage.py seed_demo --reset
```

---

## 8. Installer et lancer le frontend

```powershell
cd frontend
npm install         # première installation uniquement (peut prendre 1-2 min)
cd ..
```

---

## 9. Lancer l'application complète

### Option A — Script automatique (Windows)

Double-clic sur `start.bat` à la racine. Il ouvre :
- Une fenêtre PowerShell pour le **backend Django** (port 8000)
- Une fenêtre PowerShell pour le **frontend Vite** (port 5173)
- Le navigateur sur http://localhost:5173

### Option B — Manuel (recommandé pour debug)

**Terminal 1 — Backend** (depuis le dossier `bankreco/`, venv activé) :
```powershell
python manage.py runserver
# → http://localhost:8000
```

**Terminal 2 — Frontend** (depuis le dossier `bankreco/`) :
```powershell
cd frontend
npm run dev
# → http://localhost:5173
```

Ouvrir http://localhost:5173 dans Chrome/Edge/Firefox.

---

## 10. Comptes de connexion

Générés par `python manage.py seed_demo`.

| Rôle | Email | Mot de passe |
|------|-------|--------------|
| 🛡️ Administrateur | `admin@bankreco.dz` | `Admin@2026!` |
| 👔 Conseiller (Tunis-Centre) | `imen@bankreco.dz` | `Demo@2026!` |
| 👔 Conseiller (Sfax) | `karim@bankreco.dz` | `Demo@2026!` |
| 👤 Client étudiant | `amine@demo.bankreco.dz` | `Demo@2026!` |
| 👤 Client jeune actif | `sarra@demo.bankreco.dz` | `Demo@2026!` |
| 👤 Client famille | `mehdi@demo.bankreco.dz` | `Demo@2026!` |
| 👤 Client cadre | `nadia@demo.bankreco.dz` | `Demo@2026!` |
| 👤 Client indépendant | `youssef@demo.bankreco.dz` | `Demo@2026!` |
| 👤 Client divorcée | `hela@demo.bankreco.dz` | `Demo@2026!` |
| 👤 Client senior retraité | `rachid@demo.bankreco.dz` | `Demo@2026!` |

Après connexion, vous êtes automatiquement redirigé vers le dashboard correspondant à votre rôle.

---

## 11. URLs utiles

| URL | Description |
|-----|-------------|
| http://localhost:5173/login | Page de connexion (frontend React) |
| http://localhost:5173/admin/dashboard | Dashboard admin (stats + graphes) |
| http://localhost:5173/client/dashboard | Dashboard client (recommandations Top-5) |
| http://localhost:5173/advisor/portfolio | Portefeuille conseiller |
| http://localhost:8000/api/docs/ | **Swagger UI** — documentation interactive de l'API |
| http://localhost:8000/api/redoc/ | Redoc — documentation lisible de l'API |
| http://localhost:8000/api/schema/ | Schéma OpenAPI brut (JSON/YAML) |
| http://localhost:8000/django-admin/ | Interface admin native de Django |

---

## 12. Tests

```powershell
# Tests backend (84 tests : 25 ML + 59 API)
python manage.py test

# Tests ML seulement (25 tests)
python manage.py test apps.recommendations.test_ml_pipeline

# Tests E2E (Playwright) — voir frontend/e2e/README.md
cd frontend
npm run test:e2e:headed
```

---

## 13. Réentraîner le modèle ML (optionnel)

Les artefacts ML (`scaler.pkl`, `kmeans_model.pkl`, `segment_labels.json`) sont fournis. Pour réentraîner :

```powershell
# 1. Générer 555 clients synthétiques
python ml/data/generate_synthetic.py

# 2. Pipeline ETL (ingestion → nettoyage → export)
python talend/run_etl_pipeline.py

# 3. Réentraîner preprocessing + segmentation
python ml/pipeline/preprocessing.py
python ml/pipeline/segmentation.py

# 4. Évaluer
python ml/run_evaluation.py
```

---

## 14. Passer en PostgreSQL (optionnel)

Par défaut SQLite (zéro configuration). Pour PostgreSQL :

1. Créer la DB :
```sql
CREATE DATABASE bankreco_db;
CREATE USER bankreco_user WITH PASSWORD 'mot_de_passe_fort';
GRANT ALL PRIVILEGES ON DATABASE bankreco_db TO bankreco_user;
```

2. Éditer `.env` :
```env
USE_POSTGRESQL=True
DB_NAME=bankreco_db
DB_USER=bankreco_user
DB_PASSWORD=mot_de_passe_fort
DB_HOST=localhost
DB_PORT=5432
```

3. Relancer `python manage.py migrate` + `seed_demo`.

---

## 15. Résolution des problèmes courants

### `pip install` échoue sur `psycopg2-binary`
Vous n'utilisez pas PostgreSQL. Solution : commenter cette ligne dans `requirements.txt` et relancer `pip install -r requirements.txt`.

### `python manage.py runserver` : `ModuleNotFoundError`
Le venv n'est pas activé. Refaire `.\venv\Scripts\Activate.ps1`.

### Le frontend affiche "Network Error"
Le backend Django n'est pas lancé. Démarrer `python manage.py runserver` dans un autre terminal.

### Login : "Identifiants invalides"
Les comptes n'ont pas été créés. Lancer `python manage.py seed_demo`.

### Le moteur ML retourne 0 reco
Les fichiers `ml/models/*.pkl` sont manquants. Soit :
- Récupérer les artefacts (les `.pkl` sont gitignored) depuis le PC d'origine
- Soit réentraîner (section 13)

### PowerShell : "Impossible d'exécuter Activate.ps1"
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### Port 8000 ou 5173 déjà utilisé
```powershell
# Trouver le process qui occupe le port
netstat -ano | findstr :8000
# Tuer (remplacer PID par l'ID trouvé)
taskkill /PID <PID> /F
```

### Tests E2E : "Browser not installed"
```powershell
cd frontend
npx playwright install chromium
# Si le download échoue, utiliser :
npm run test:e2e:headed
```

### Frontend `npm run build` plante avec erreurs TypeScript
Utilisez `npm run build` (qui skip tsc strict, utilise Vite seul) — c'est le script par défaut. Pour le type-check strict utilisez `npm run typecheck`.

---

## Récapitulatif : commandes pour un nouveau PC en 1 bloc

```powershell
# Cloner et entrer dans le projet
git clone <URL> bankreco
cd bankreco

# Backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# (éditer .env si besoin)
python manage.py migrate
python manage.py loaddata apps/products/fixtures/products_initial.json
python manage.py seed_demo

# Frontend (dans un autre terminal)
cd frontend
npm install
cd ..

# Lancer
.\start.bat    # ou les deux commandes manuelles ci-dessus
```

Total : ~5-10 minutes selon vitesse réseau.

---

*Dernière mise à jour : 2026-05-16*
