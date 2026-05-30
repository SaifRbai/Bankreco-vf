# Guide d'utilisation de Talend dans le projet BankReco

> Étapes numérotées pour comprendre et exécuter le pipeline ETL Talend du projet.

---

## Contexte

Dans BankReco, **Talend Open Studio** est utilisé pour réaliser l'**ETL** (Extract / Transform / Load) sur les données clients avant de les passer au pipeline Machine Learning.

Le projet implémente **3 jobs Talend équivalents en Python/pandas** dans le dossier `talend/` :

```
talend/
├── job_data_ingestion/ingestion.py   ← Job 1 : Extract + Validate
├── job_data_cleaning/cleaning.py     ← Job 2 : Transform
├── job_data_export/export.py         ← Job 3 : Load (CSV ML-ready)
└── run_etl_pipeline.py               ← Orchestrateur (exécute les 3 jobs)
```

Ces scripts Python **reproduisent fidèlement la logique d'un job Talend Studio** (composants `tFileInputDelimited`, `tSchemaComplianceCheck`, `tMap`, `tFilterRow`, `tAggregateRow`, `tFileOutputDelimited`). Tu peux les exécuter directement OU les **importer dans Talend Open Studio** comme jobs.

---

## A. Utilisation rapide (mode Python — recommandé pour la démo)

### Tâche 1 — Vérifier les prérequis
```powershell
# Active ton venv
.\venv\Scripts\Activate.ps1

# Vérifie pandas + scikit-learn installés
python -c "import pandas, sklearn; print('OK')"
```

### Tâche 2 — Lancer le pipeline ETL complet (1 commande)
```powershell
python talend/run_etl_pipeline.py
```

Cette commande :
1. Génère 555 clients synthétiques (Faker)
2. Lance le **Job 1 — Ingestion** (validation schéma)
3. Lance le **Job 2 — Nettoyage** (doublons + imputation + champs dérivés)
4. Lance le **Job 3 — Export** (CSV ML-ready + stats JSON)

### Tâche 3 — Vérifier les fichiers produits
```powershell
ls ml\data\processed\
```

Tu dois voir 5 fichiers :
- `clients_ingeres.csv` — lignes validées (sortie Job 1)
- `clients_rejetes.csv` — lignes invalides + raison du rejet
- `clients_nettoyes.csv` — données propres (sortie Job 2)
- `clients_ml_ready.csv` — **dataset final 550×18** (sortie Job 3, utilisé par le ML)
- `clients_stats.json` — statistiques descriptives

### Tâche 4 — Lancer un seul job (debug)
```powershell
# Job 1 uniquement
python talend/job_data_ingestion/ingestion.py

# Job 2 uniquement
python talend/job_data_cleaning/cleaning.py

# Job 3 uniquement
python talend/job_data_export/export.py
```

### Tâche 5 — Régénérer les données depuis zéro
```powershell
# Étape 1 : nouveau dataset synthétique (Faker)
python ml/data/generate_synthetic.py

# Étape 2 : relancer l'ETL
python talend/run_etl_pipeline.py
```

---

## B. Utilisation dans Talend Open Studio (mode visuel pour la soutenance)

> Talend Open Studio est l'IDE graphique gratuit. Utile si le jury demande une démo visuelle des jobs.

### Tâche 6 — Installer Talend Open Studio
1. Télécharger depuis : https://www.talend.com/products/talend-open-studio/
2. Choisir **Talend Open Studio for Data Integration** (free, ~1 GB)
3. Installer (Java 11 requis, fourni avec l'installateur)

### Tâche 7 — Créer un nouveau projet Talend
1. Lancer Talend Open Studio
2. **Create new project** → nom : `BankReco_ETL`
3. Sélectionner le workspace : `E:/yassou/projet/bankreco/talend_studio/` (à créer)
4. Cliquer **Finish**

### Tâche 8 — Créer le Job 1 (Ingestion)
1. Dans le Repository : clic droit sur **Job Designs** → **Create job**
2. Nom : `job_data_ingestion`, Description : "Lit le CSV brut + valide le schéma"
3. Glisser-déposer les composants suivants depuis la **Palette** (à droite) :
   - `tFileInputDelimited` — pour lire `clients_synthetiques.csv`
   - `tSchemaComplianceCheck` — pour valider les types
   - `tFilterRow` — pour appliquer les règles métier (age 18-100, revenus > 0…)
   - `tLogRow` — pour afficher dans la console
   - 2 × `tFileOutputDelimited` — un pour les valides, un pour les rejetés
4. Relier les composants avec **Row → Main** et **Row → Rejects**
5. Configurer le `tFileInputDelimited` :
   - File Name : `../ml/data/raw/clients_synthetiques.csv`
   - Encoding : `UTF-8`
   - Separator : `,`
   - CSV options : Header → 1
6. Configurer le schéma (15 colonnes — voir `talend/job_data_ingestion/ingestion.py` ligne 22-38)

### Tâche 9 — Créer le Job 2 (Nettoyage)
1. Nouveau job : `job_data_cleaning`
2. Composants :
   - `tFileInputDelimited` (lit `clients_ingeres.csv`)
   - `tUniqRow` — supprime les doublons (clé : `id` + `email`)
   - `tMap` — impute les valeurs manquantes (médiane via `tStatCatcher`)
   - `tJavaRow` ou `tMap` — calcule `taux_epargne`, `ratio_charges`, `nb_produits_detenus`
   - `tFileOutputDelimited` (écrit `clients_nettoyes.csv`)
3. Tester avec **Run Job** (F6)

### Tâche 10 — Créer le Job 3 (Export)
1. Nouveau job : `job_data_export`
2. Composants :
   - `tFileInputDelimited` (lit `clients_nettoyes.csv`)
   - `tFilterColumns` — sélectionne les 18 colonnes ML
   - `tFileOutputDelimited` → `clients_ml_ready.csv`
   - `tFileOutputJSON` ou `tFileOutputDelimited` → `clients_stats.json` via `tAggregateRow`
3. Sauvegarder + Run

### Tâche 11 — Créer un Master Job (orchestration)
1. Nouveau job : `master_etl_pipeline`
2. Glisser les 3 jobs précédents (depuis Repository) dans le canvas
3. Relier avec **OnSubjobOk** (flèche verte) pour exécution séquentielle :
   `job_data_ingestion` → `job_data_cleaning` → `job_data_export`
4. Run → tu obtiens un pipeline ETL complet visuel

### Tâche 12 — Exporter un job comme script autonome (optionnel)
1. Clic droit sur le job → **Build Job**
2. Type : **Autonomous Job** ou **Standalone job**
3. Format : `.zip` (contient un `.bat`/`.sh` exécutable)
4. Le job peut désormais être lancé sans Talend Studio :
   ```powershell
   master_etl_pipeline_run.bat
   ```

---

## C. Comprendre la correspondance Python ↔ Talend

| Composant Talend | Équivalent Python (pandas) | Fichier projet |
|------------------|----------------------------|----------------|
| `tFileInputDelimited` | `pd.read_csv()` | tous les 3 jobs |
| `tSchemaComplianceCheck` | `for col, dtype in SCHEMA: pd.to_numeric(df[col])` | `ingestion.py` |
| `tFilterRow` | `df[df['age'].between(18, 100)]` | `ingestion.py` (validate_row) |
| `tUniqRow` | `df.drop_duplicates(subset=['id'])` | `cleaning.py` |
| `tMap` | `df['new_col'] = df['a'] / df['b']` | `cleaning.py` (normalize_formats) |
| `tFilterColumns` | `df[['col1', 'col2', ...]]` | `export.py` (ML_FEATURES) |
| `tAggregateRow` | `df.describe()`, `df.value_counts()` | `export.py` (export_statistics) |
| `tFileOutputDelimited` | `df.to_csv()` | tous les 3 jobs |
| `tFileOutputJSON` | `json.dump()` | `export.py` |
| `tLogRow` | `print()` / `logger.info()` | tous |

---

## D. Démo dans la soutenance (5 minutes)

### Tâche 13 — Préparer la démo
1. Ouvrir un terminal PowerShell dans `E:/yassou/projet/bankreco/`
2. Activer le venv : `.\venv\Scripts\Activate.ps1`
3. (Optionnel) Ouvrir Talend Open Studio en parallèle pour montrer la version visuelle

### Tâche 14 — Présenter le pipeline (oral)
1. **Expliquer l'objectif** : "On part de données brutes CSV, on les valide, on les nettoie, on les exporte pour le ML"
2. **Montrer l'arborescence** : `tree talend/` (3 dossiers + 1 orchestrateur)
3. **Lancer la commande** :
   ```powershell
   python talend/run_etl_pipeline.py
   ```
4. **Commenter en direct** la sortie console :
   - "[1/4] 555 clients générés"
   - "[2/4] Validation : 550 valides, 5 rejetés"
   - "[3/4] Nettoyage : 5 doublons supprimés, 48 valeurs imputées"
   - "[4/4] Export : dataset 550×18 prêt pour le ML"
5. **Ouvrir le résultat** :
   ```powershell
   notepad ml/data/processed/clients_stats.json
   ```

### Tâche 15 — Si Talend Studio est ouvert (bonus visuel)
1. Ouvrir le Master Job dans Talend Studio
2. Cliquer **Run** (F6)
3. Montrer les flèches qui s'allument séquentiellement (Job 1 → 2 → 3)
4. Conclure : "L'avantage des deux versions : la version Python s'exécute en CI/CD, la version Talend Studio est utilisée pour le développement visuel et la maintenance par des non-développeurs"

---

## E. Troubleshooting Talend

### Tâche 16 — Erreur : `ModuleNotFoundError: No module named 'sklearn'`
```powershell
pip install scikit-learn
```

### Tâche 17 — Erreur : `FileNotFoundError: clients_synthetiques.csv`
Le fichier source manque. Régénérer :
```powershell
python ml/data/generate_synthetic.py
```

### Tâche 18 — Erreur : `UnicodeDecodeError`
Le CSV n'est pas en UTF-8. Tous les scripts utilisent `encoding='utf-8-sig'`. Si tu modifies le CSV avec Excel, sauvegarde-le en **CSV UTF-8** (pas CSV simple).

### Tâche 19 — Talend Studio ne démarre pas
Java 11+ requis. Vérifier :
```powershell
java -version
```
Si manquant : télécharger Adoptium JDK 11 → installer → relancer Talend.

### Tâche 20 — Job Talend Studio plante au run
Vérifier que les **chemins absolus** des fichiers d'entrée/sortie correspondent à ton arborescence locale (ils sont hardcodés dans les `tFileInputDelimited`).

---

## F. Pour aller plus loin

### Tâche 21 — Connecter Talend à PostgreSQL (au lieu de CSV)
Dans `job_data_export` :
1. Remplacer le `tFileOutputDelimited` par un `tPostgresqlOutput`
2. Configurer la connexion (host, port, user, password — voir `.env`)
3. Mapper les colonnes vers la table `accounts_client`
4. Activer **Action on table : insert** ou **upsert**

### Tâche 22 — Planifier l'ETL automatiquement
Sous Windows :
1. Ouvrir le **Planificateur de tâches**
2. Créer une tâche : Action → `python E:/yassou/projet/bankreco/talend/run_etl_pipeline.py`
3. Déclencheur : `tous les jours à 02:00`

### Tâche 23 — Versionner les jobs Talend
1. Dans Talend Studio : **File → Export Items** (export des jobs en `.zip`)
2. Versionner le `.zip` dans `talend/exports/`
3. Les autres développeurs peuvent **Import Items** dans leur Talend Studio

---

## Récapitulatif rapide

| Tâche | Commande | Résultat |
|-------|----------|----------|
| Tout faire d'un coup | `python talend/run_etl_pipeline.py` | 5 fichiers dans `ml/data/processed/` |
| Job ingestion seul | `python talend/job_data_ingestion/ingestion.py` | `clients_ingeres.csv` + `clients_rejetes.csv` |
| Job nettoyage seul | `python talend/job_data_cleaning/cleaning.py` | `clients_nettoyes.csv` |
| Job export seul | `python talend/job_data_export/export.py` | `clients_ml_ready.csv` + `clients_stats.json` |
| Régénérer données | `python ml/data/generate_synthetic.py` | `clients_synthetiques.csv` |

---

*Dernière mise à jour : 2026-05-16*
