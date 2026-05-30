# Guide PostgreSQL — Bascule SQLite -> PostgreSQL

> Procédure complète pour passer la base de données BankReco de SQLite (dev) à PostgreSQL (prod).
> Dernière mise à jour : 2026-05-17

---

## Contexte

Le projet utilise **SQLite par défaut** en développement (zéro installation), avec une configuration **PostgreSQL prête à l'emploi** dans `bankreco/settings/base.py` (L.67-87). La bascule se fait via une seule variable d'environnement : `USE_POSTGRESQL=True`.

### Pourquoi rester sur SQLite en dev ?

- **Python 3.14 + `psycopg2-binary`** : incompatibilité connue (les wheels précompilés ne sont pas publiés pour Python 3.14). Solution : utiliser **`psycopg[binary]` (psycopg3)** qui supporte Python 3.13+.
- **Reproductibilité** : SQLite ne nécessite aucun service système, idéal pour l'onboarding et la CI.
- **Performance** : sur 550 clients + 20 produits, SQLite est largement suffisant (< 50 ms / requête).

### Pourquoi basculer en prod ?

- Concurrence d'écriture multi-utilisateurs (SQLite verrouille toute la base)
- Réplication / backup à chaud
- Connexion réseau (Django Render, Heroku, AWS RDS, etc.)
- Volume > 100K lignes

---

## A. Procédure de bascule (Windows + Python 3.14)

### Étape 1 — Installer PostgreSQL

1. Télécharger PostgreSQL 16 LTS : https://www.postgresql.org/download/windows/
2. Installer avec les options par défaut, **noter le mot de passe** du super-utilisateur `postgres`
3. Vérifier l'installation :
   ```powershell
   psql --version    # PostgreSQL 16.x
   ```

### Étape 2 — Créer la base de données

```powershell
psql -U postgres
```

Dans psql :
```sql
CREATE DATABASE bankreco_db;
CREATE USER bankreco_user WITH ENCRYPTED PASSWORD 'votre_mot_de_passe_fort';
GRANT ALL PRIVILEGES ON DATABASE bankreco_db TO bankreco_user;
ALTER DATABASE bankreco_db OWNER TO bankreco_user;
\q
```

### Étape 3 — Installer le driver Python (psycopg3 pour Python 3.14)

> **Important :** `psycopg2-binary` ne fournit **pas** de wheels pour Python 3.14.
> Utiliser **`psycopg[binary]` (v3)** à la place. Django 4.2+ le supporte nativement.

```powershell
pip uninstall psycopg2-binary -y
pip install "psycopg[binary]>=3.1"
```

Vérifier :
```powershell
python -c "import psycopg; print(psycopg.__version__)"
```

### Étape 4 — Configurer les variables d'environnement

Éditer le fichier `.env` à la racine du projet :

```env
USE_POSTGRESQL=True
DB_NAME=bankreco_db
DB_USER=bankreco_user
DB_PASSWORD=votre_mot_de_passe_fort
DB_HOST=localhost
DB_PORT=5432
```

### Étape 5 — Exporter les données SQLite (dump)

```powershell
python manage.py dumpdata --natural-foreign --natural-primary `
  --exclude contenttypes --exclude auth.Permission `
  --indent 2 --output backup_sqlite.json
```

Vérifier que `backup_sqlite.json` contient bien : User, Client, BankAdvisor, Administrator, FinancialProfile, BankProduct, Recommendation, ClientSegment, AuditLog, PasswordResetToken.

### Étape 6 — Appliquer les migrations sur PostgreSQL

```powershell
python manage.py migrate
```

Cette étape crée toutes les tables dans la nouvelle base PostgreSQL.

### Étape 7 — Importer les données dans PostgreSQL

```powershell
python manage.py loaddata backup_sqlite.json
```

### Étape 8 — Vérifier la bascule

```powershell
python manage.py shell -c "from apps.products.models import BankProduct; print(BankProduct.objects.count())"
# Doit afficher 20

python manage.py shell -c "from django.db import connection; print(connection.vendor)"
# Doit afficher 'postgresql'
```

### Étape 9 — Lancer les tests

```powershell
python manage.py test
```

Tous les tests (84) doivent passer en PostgreSQL.

---

## B. Procédure dans le sens inverse (PostgreSQL -> SQLite)

Si besoin de revenir à SQLite (debug local) :

```powershell
# 1. Dump PostgreSQL
python manage.py dumpdata --natural-foreign --natural-primary `
  --exclude contenttypes --exclude auth.Permission `
  --indent 2 --output backup_pg.json

# 2. Modifier .env
# USE_POSTGRESQL=False

# 3. Supprimer l'ancien db.sqlite3 si présent
Remove-Item db.sqlite3 -ErrorAction SilentlyContinue

# 4. Recréer le schéma SQLite + charger les données
python manage.py migrate
python manage.py loaddata backup_pg.json
```

---

## C. Vérifications de production

### Étape 10 — Pooling de connexions (recommandé pour la prod)

Ajouter dans `bankreco/settings/base.py` après le bloc `DATABASES` :

```python
if USE_POSTGRESQL:
    DATABASES['default']['CONN_MAX_AGE'] = 60  # Connexion persistante 60s
    DATABASES['default']['OPTIONS'] = {
        'connect_timeout': 10,
    }
```

### Étape 11 — Index supplémentaires (optionnel)

Pour optimiser les requêtes fréquentes :

```sql
CREATE INDEX idx_recommendations_client ON recommendations_recommendation(client_id);
CREATE INDEX idx_recommendations_statut ON recommendations_recommendation(statut);
CREATE INDEX idx_auditlog_timestamp ON accounts_auditlog(timestamp DESC);
```

### Étape 12 — Sauvegarde automatique

Script `backup_postgres.bat` :
```batch
@echo off
set TIMESTAMP=%date:~10,4%%date:~7,2%%date:~4,2%
pg_dump -U bankreco_user -h localhost bankreco_db > backup_%TIMESTAMP%.sql
```

Planifier dans le Planificateur de tâches Windows (quotidien à 02:00).

---

## D. Troubleshooting

### Erreur : `FATAL: password authentication failed for user "bankreco_user"`
Vérifier :
1. Le mot de passe dans `.env` correspond à celui défini dans `CREATE USER`
2. Le fichier `pg_hba.conf` autorise les connexions locales (par défaut : `host all all 127.0.0.1/32 md5`)

### Erreur : `django.db.utils.OperationalError: connection refused`
Le service PostgreSQL n'est pas démarré. Lancer :
```powershell
Get-Service postgresql*
Start-Service postgresql-x64-16
```

### Erreur : `ImportError: cannot import name 'psycopg2' from 'django.db.backends.postgresql'`
Django 4.2+ détecte automatiquement psycopg3. Si l'erreur persiste, forcer le backend :
```python
# settings/base.py
DATABASES['default']['ENGINE'] = 'django.db.backends.postgresql'
```
(et non `django.db.backends.postgresql_psycopg2`)

### Erreur : encodage caractères français à l'import (loaddata)
S'assurer que la base PostgreSQL est en UTF-8 :
```sql
SELECT pg_encoding_to_char(encoding) FROM pg_database WHERE datname = 'bankreco_db';
-- Doit retourner UTF8
```

Si ce n'est pas UTF-8, recréer la base avec :
```sql
CREATE DATABASE bankreco_db ENCODING 'UTF8' LC_COLLATE 'fr_FR.UTF-8' LC_CTYPE 'fr_FR.UTF-8' TEMPLATE template0;
```

---

## E. Section à inclure dans le rapport PFE

> ### Choix de la base de données
>
> Le projet supporte deux backends configurables via la variable d'environnement `USE_POSTGRESQL` :
>
> - **SQLite (par défaut, dev)** : zéro installation, idéal pour l'onboarding et la CI. Suffisant pour le volume du projet (550 clients, 20 produits).
> - **PostgreSQL (prod)** : recommandé pour le déploiement réel — concurrence multi-utilisateurs, réplication, backup à chaud.
>
> La bascule s'effectue en 4 étapes (cf. `GUIDE_POSTGRESQL.md`) :
> 1. Installation du driver `psycopg[binary]>=3.1` (psycopg3, compatible Python 3.14)
> 2. Création de la base et de l'utilisateur PostgreSQL
> 3. Renseignement des variables `DB_*` dans `.env`
> 4. Export SQLite (`dumpdata`) -> migration -> import PostgreSQL (`loaddata`)
>
> **Choix de psycopg3 plutôt que psycopg2** : Python 3.14 (utilisé dans ce projet) n'a pas de wheels précompilées pour `psycopg2-binary`. `psycopg[binary]` v3 supporte Python 3.13+ et est nativement reconnu par Django 4.2+.

---

## F. Récapitulatif des commandes

| Action | Commande |
|--------|----------|
| Créer la base | `psql -U postgres -c "CREATE DATABASE bankreco_db;"` |
| Installer le driver | `pip install "psycopg[binary]>=3.1"` |
| Activer PostgreSQL | Éditer `.env` : `USE_POSTGRESQL=True` |
| Exporter SQLite | `python manage.py dumpdata > backup.json` |
| Migrer | `python manage.py migrate` |
| Importer | `python manage.py loaddata backup.json` |
| Vérifier | `python manage.py shell -c "from django.db import connection; print(connection.vendor)"` |

---

*Voir aussi : `bankreco/settings/base.py` (L.67-87) — configuration DATABASES conditionnelle.*
