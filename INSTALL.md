# BankReco - First-Time Installation Guide (English)

This guide walks you through installing and running the BankReco project on a fresh PC, from zero to working app. Estimated time: 5-10 minutes once the prerequisites are installed.

> Already familiar with Django + React + venv + npm? Jump to the [one-shot block](#one-shot-block-experienced-users).

---

## Table of contents

1. [What you need to install first](#1-what-you-need-to-install-first)
2. [Get the project files onto the new PC](#2-get-the-project-files-onto-the-new-pc)
3. [Open a PowerShell terminal at the project root](#3-open-a-powershell-terminal-at-the-project-root)
4. [Set up the backend (Django)](#4-set-up-the-backend-django)
5. [Set up the frontend (React)](#5-set-up-the-frontend-react)
6. [Launch the full application](#6-launch-the-full-application)
7. [Log in with a demo account](#7-log-in-with-a-demo-account)
8. [Useful URLs](#8-useful-urls)
9. [Run the test suites](#9-run-the-test-suites)
10. [Optional: retrain the ML models](#10-optional-retrain-the-ml-models)
11. [Optional: switch to PostgreSQL](#11-optional-switch-to-postgresql)
12. [Troubleshooting](#12-troubleshooting)
13. [One-shot block (experienced users)](#one-shot-block-experienced-users)

---

## 1. What you need to install first

Install these tools **before** copying the project:

| Tool | Minimum version | Download | Verify with |
|------|-----------------|----------|-------------|
| **Python** | 3.10+ (tested up to 3.14) | https://www.python.org/downloads/ | `python --version` |
| **Node.js** | 18+ (tested with 22 LTS) | https://nodejs.org/ | `node --version` |
| **npm** | Bundled with Node.js | (included) | `npm --version` |
| **Git** | Any recent | https://git-scm.com/downloads | `git --version` |
| **PostgreSQL** *(optional)* | 15+ | https://www.postgresql.org/download/ | `psql --version` |

> **On Windows**, when installing Python, tick the **"Add Python to PATH"** checkbox - otherwise the `python` command won't be found from PowerShell.
>
> **On Windows**, use **Windows PowerShell** (not `cmd.exe`) for the commands below.

---

## 2. Get the project files onto the new PC

Pick whichever transfer method you have available:

- **USB stick / external drive**: copy the whole `yacine_VFinal` folder over.
- **Cloud (Drive/Dropbox/OneDrive)**: zip the folder, upload, download on the new PC, unzip.
- **Git remote** (if you created one):
  ```powershell
  cd C:\Users\YourName\Documents
  git clone <your-repo-url> yacine_VFinal
  ```

The end state must be a folder like `C:\Users\YourName\Documents\yacine_VFinal\` containing `backend/`, `frontend/`, `ml/`, `talend/`, `docs/`, `scripts/`, `README.md`, `INSTALL.md`.

---

## 3. Open a PowerShell terminal at the project root

```powershell
cd C:\Users\YourName\Documents\yacine_VFinal
```

Replace the path with wherever you placed the folder. Every step below assumes this is your working directory unless told otherwise.

If PowerShell ever refuses to run `Activate.ps1`, run this once (per Windows user account):

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

---

## 4. Set up the backend (Django)

### Option A - automated (recommended)

```powershell
scripts\setup.bat
```

This single batch script does **all** of the following inside `backend/`:

1. Creates a Python virtual environment (`backend\venv\`).
2. Copies `.env.example` to `backend\.env` if missing.
3. Installs every dependency from `requirements.txt`.
4. Applies database migrations (creates `backend\db.sqlite3`).
5. Loads the 20-product banking catalog fixture.
6. Seeds 10 demo accounts with realistic profiles and ML recommendations.

Wait for **"Setup complete."** at the end.

### Option B - manual (useful for debugging)

```powershell
cd backend

# 4.1 Create + activate venv
python -m venv venv
.\venv\Scripts\Activate.ps1

# 4.2 Install Python dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4.3 Create .env from the template
Copy-Item ..\.env.example .env
# (Optional) open .env in Notepad to change SECRET_KEY, SMTP, etc.
# notepad .env

# 4.4 Database
python manage.py migrate
python manage.py loaddata apps/products/fixtures/products_initial.json

# 4.5 Demo data (creates 10 accounts + ML recommendations)
python manage.py seed_demo

cd ..
```

> The `.env` file lives in `backend\.env` because `python-decouple` reads it from the current working directory, and Django commands run from `backend/`. The root-level `.env.example` is just the template.

---

## 5. Set up the frontend (React)

### Option A - automated

```powershell
scripts\setup_frontend.bat
```

### Option B - manual

```powershell
cd frontend
npm install
cd ..
```

The first `npm install` typically takes 1-2 minutes.

---

## 6. Launch the full application

### Option A - one click (Windows)

```powershell
scripts\start.bat
```

This opens two PowerShell windows (one per server) and launches your default browser on `http://localhost:5173`.

### Option B - two terminals (recommended for debugging)

**Terminal 1 - Backend** (from project root):
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py runserver
```
Backend is now at http://localhost:8000.

**Terminal 2 - Frontend** (from project root):
```powershell
cd frontend
npm run dev
```
Frontend is now at http://localhost:5173.

Open http://localhost:5173 in Chrome / Edge / Firefox.

---

## 7. Log in with a demo account

Created by `python manage.py seed_demo`.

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

After login you are redirected to the dashboard matching your role.

---

## 8. Useful URLs

| URL | Purpose |
|-----|---------|
| http://localhost:5173/login | Login page (React frontend) |
| http://localhost:5173/admin/dashboard | Admin dashboard (statistics + charts) |
| http://localhost:5173/client/dashboard | Client dashboard (Top-5 recommendations) |
| http://localhost:5173/advisor/portfolio | Advisor portfolio |
| http://localhost:8000/api/docs/ | **Swagger UI** - interactive API docs |
| http://localhost:8000/api/redoc/ | Redoc - readable API docs |
| http://localhost:8000/api/schema/ | Raw OpenAPI schema (JSON / YAML) |
| http://localhost:8000/django-admin/ | Django native admin UI |

---

## 9. Run the test suites

```powershell
# Backend - all 84 tests
cd backend
.\venv\Scripts\Activate.ps1
python manage.py test

# Backend - ML pipeline only (25 tests)
python manage.py test apps.recommendations.test_ml_pipeline

# Frontend E2E (Playwright)
cd ..\frontend
npm run test:e2e:headed
```

---

## 10. Optional: retrain the ML models

The pre-trained artifacts are shipped under `ml/models/` so you can skip this step. To retrain from scratch (from project root):

```powershell
# 1. Generate 555 synthetic clients
python ml\data\generate_synthetic.py

# 2. ETL: ingestion -> cleaning -> export
python talend\run_etl_pipeline.py

# 3. Retrain preprocessing + segmentation
python ml\pipeline\preprocessing.py
python ml\pipeline\segmentation.py

# 4. Evaluate the recommendation engine
python ml\run_evaluation.py
```

The retraining scripts overwrite `ml/models/*.pkl` and `ml/models/*.json` in place.

---

## 11. Optional: switch to PostgreSQL

By default the project runs on SQLite (zero configuration). To use PostgreSQL:

1. Create the database:
   ```sql
   CREATE DATABASE bankreco_db;
   CREATE USER bankreco_user WITH PASSWORD 'a_strong_password';
   GRANT ALL PRIVILEGES ON DATABASE bankreco_db TO bankreco_user;
   ```

2. Edit `backend\.env`:
   ```env
   USE_POSTGRESQL=True
   DB_NAME=bankreco_db
   DB_USER=bankreco_user
   DB_PASSWORD=a_strong_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

3. Re-run migrations and seeding:
   ```powershell
   cd backend
   python manage.py migrate
   python manage.py loaddata apps/products/fixtures/products_initial.json
   python manage.py seed_demo
   ```

---

## 12. Troubleshooting

### `pip install` fails on `psycopg2-binary`
You are not using PostgreSQL. The `requirements.txt` actually pulls `psycopg[binary]` on Python 3.13+; if you still see the error, you are probably on an older `requirements.txt`. Comment out the line and re-run `pip install -r requirements.txt`.

### `python manage.py runserver` raises `ModuleNotFoundError`
The virtual environment is not activated. Re-run `.\venv\Scripts\Activate.ps1` in `backend/`. The prompt should show `(venv)` at the start.

### The frontend shows "Network Error"
The backend is not running. Start `python manage.py runserver` in another terminal or run `scripts\start.bat`.

### Login: "Invalid credentials"
`seed_demo` was not run. Run:
```powershell
cd backend
python manage.py seed_demo
```

### The ML engine returns 0 recommendations
The `ml/models/*.pkl` files are missing. Either:
- Copy them from the previous machine (they ship inside `yacine_VFinal/ml/models/`), or
- Retrain (see [section 10](#10-optional-retrain-the-ml-models)).

### PowerShell: "Cannot execute Activate.ps1"
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```
Then re-open PowerShell.

### Port 8000 or 5173 already in use
```powershell
# Find the offending process
netstat -ano | findstr :8000
# Kill it (replace PID with the number you found)
taskkill /PID <PID> /F
```

### Playwright: "Browser not installed"
```powershell
cd frontend
npx playwright install chromium
```

### `npm run build` fails with TypeScript errors
Use the default `npm run build` (skips strict tsc, runs Vite alone). For full type-check use `npm run typecheck`.

### "Cannot find the .env file" or settings raise `UndefinedValueError`
`backend\.env` is missing. Run:
```powershell
Copy-Item .env.example backend\.env
```
from the project root.

---

## One-shot block (experienced users)

For a single copy-paste install from a clean `yacine_VFinal/` folder:

```powershell
# From project root
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item ..\.env.example .env
python manage.py migrate
python manage.py loaddata apps/products/fixtures/products_initial.json
python manage.py seed_demo
cd ..\frontend
npm install
cd ..

# Launch (opens two terminals + browser)
scripts\start.bat
```

That is the entire path from zero to running app.

---

*Last updated: 2026-05-24*
