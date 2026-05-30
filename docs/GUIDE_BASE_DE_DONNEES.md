# Guide — Configuration de la base de données

> Projet : **BankReco** (PFE)
> Date : 2026-04-25
> Auteur : Yacine Atallah

Ce document décrit les **deux options** de base de données supportées par le projet et explique comment passer de l'une à l'autre.

Le projet utilise un système de configuration unique contrôlé par la variable d'environnement `USE_POSTGRESQL` (fichier `.env` à la racine).

---

## Sommaire

- [Option 1 — SQLite (développement)](#option-1--sqlite-développement)
- [Option 2 — PostgreSQL (production / PFE)](#option-2--postgresql-production--pfe)
- [Choix recommandé pour le PFE](#choix-recommandé-pour-le-pfe)
- [Procédure de migration SQLite → PostgreSQL](#procédure-de-migration-sqlite--postgresql)
- [Dépannage](#dépannage)

---

## Option 1 — SQLite (développement)

**Avantages**
- Zéro installation : la DB est un simple fichier `db.sqlite3` à la racine
- Aucune configuration réseau, aucun service à démarrer
- Idéal pour développer rapidement et faire des tests locaux

**Inconvénients**
- Mono-utilisateur (pas de concurrence forte)
- Pas adapté à la production
- Moins représentatif d'un environnement bancaire réel

### Configuration

Dans le fichier `.env` à la racine du projet :

```ini
USE_POSTGRESQL=False
```

C'est la valeur **par défaut** du projet, rien d'autre à faire.

### Lancement

```bash
cd E:\yassou\projet\bankreco
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Accès admin : http://127.0.0.1:8000/admin

---

## Option 2 — PostgreSQL (production / PFE)

**Avantages**
- SGBD professionnel et industriel (utilisé en banque)
- Multi-utilisateur, transactions ACID, performant à grande échelle
- Compatible avec les diagrammes UML du PFE (modèle relationnel complet)
- Permet d'intégrer pgAdmin pour la démo en soutenance

**Inconvénients**
- Installation requise (~250 MB)
- Service à démarrer
- Configuration légèrement plus complexe

### Étape 1 — Installer PostgreSQL

1. Télécharge l'installeur officiel : https://www.postgresql.org/download/windows/
2. Lance l'installeur (PostgreSQL 16 recommandé)
3. Pendant l'installation :
   - Composants : coche **PostgreSQL Server**, **pgAdmin 4**, **Command Line Tools**
   - Mot de passe superuser (`postgres`) : choisis-en un et **note-le**
   - Port : laisse `5432`
   - Locale : laisse par défaut
4. Termine l'installation

### Étape 2 — Créer la base de données

**Méthode A — pgAdmin (graphique)**

1. Ouvre **pgAdmin 4**
2. Connecte-toi au serveur local (mot de passe défini à l'étape 1)
3. Clic droit sur **Databases** → **Create** → **Database…**
4. Name : `bankreco_db` → **Save**

**Méthode B — SQL Shell (psql)**

```bash
psql -U postgres
```

Puis tape :

```sql
CREATE DATABASE bankreco_db;
\q
```

### Étape 3 — Configurer `.env`

Édite le fichier `.env` à la racine du projet :

```ini
SECRET_KEY=django-insecure-bankreco-change-this-in-production-2026
DEBUG=True

# Active PostgreSQL
USE_POSTGRESQL=True
DB_NAME=bankreco_db
DB_USER=postgres
DB_PASSWORD=ton_mot_de_passe_postgres
DB_HOST=localhost
DB_PORT=5432

# Email SMTP
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=votre.email@gmail.com
EMAIL_HOST_PASSWORD=votre_mot_de_passe_app
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=BankReco <votre.email@gmail.com>
```

### Étape 4 — Installer le driver Python

```bash
pip install psycopg2-binary
```

### Étape 5 — Appliquer les migrations Django

```bash
cd E:\yassou\projet\bankreco
python manage.py migrate
python manage.py createsuperuser
```

### Étape 6 — Lancer le serveur

```bash
python manage.py runserver
```

Accès :
- **Application** : http://127.0.0.1:8000/
- **Admin Django** : http://127.0.0.1:8000/admin
- **pgAdmin** : http://localhost (port défini à l'install)

---

## Choix recommandé pour le PFE

| Phase du projet | Option recommandée | Raison |
|---|---|---|
| **Phase 0-2** (setup, modèles, ETL) | SQLite | Vitesse, zéro friction |
| **Phase 3-4** (ML, recommandation) | SQLite | Pas d'écriture intensive en DB |
| **Phase 5** (API, dashboard) | **PostgreSQL** | Aligné avec le plan PFE |
| **Soutenance** | **PostgreSQL** | Plus professionnel, démo pgAdmin |

**Pour la soutenance**, bascule sur **PostgreSQL** afin que :
- Les évaluateurs voient un vrai SGBD relationnel
- Tu puisses démontrer les diagrammes UML dans pgAdmin
- Le projet soit prêt pour un déploiement réel

---

## Procédure de migration SQLite → PostgreSQL

Si tu as déjà des données dans `db.sqlite3` et veux les transférer vers PostgreSQL :

### Étape 1 — Exporter les données depuis SQLite

```bash
# Avec USE_POSTGRESQL=False dans .env
python manage.py dumpdata --natural-foreign --natural-primary > backup.json
```

### Étape 2 — Configurer PostgreSQL

Suis les étapes 1 à 4 de l'**Option 2** ci-dessus.

### Étape 3 — Migrer le schéma

```bash
# Avec USE_POSTGRESQL=True dans .env
python manage.py migrate
```

### Étape 4 — Importer les données

```bash
python manage.py loaddata backup.json
```

### Étape 5 — Vérifier

```bash
python manage.py runserver
```

Connecte-toi à l'admin et vérifie que tes utilisateurs/clients sont bien là.

---

## Dépannage

### `psycopg2.OperationalError: could not connect to server`
- Vérifie que le service **postgresql-x64-16** est démarré (services.msc)
- Vérifie le port `5432` dans `.env`
- Test rapide : `psql -U postgres -h localhost -p 5432`

### `password authentication failed for user "postgres"`
- Le `DB_PASSWORD` dans `.env` ne correspond pas
- Réinitialise via pgAdmin : clic droit sur `postgres` → **Properties** → **Definition** → nouveau mot de passe

### `ImportError: No module named psycopg2`
```bash
pip install psycopg2-binary
```

### `database "bankreco_db" does not exist`
- Crée la base via pgAdmin ou `CREATE DATABASE bankreco_db;` dans psql

### Migrations en double / corruption
```bash
python manage.py migrate --fake-initial
```

### Vérifier la base active
```bash
python manage.py dbshell
```
- Si SQLite : tu vois `sqlite>`
- Si PostgreSQL : tu vois `bankreco_db=#`

---

## Aide-mémoire — Commandes utiles

| Action | Commande |
|---|---|
| Appliquer les migrations | `python manage.py migrate` |
| Créer une migration | `python manage.py makemigrations` |
| Créer un superuser | `python manage.py createsuperuser` |
| Console SQL interactive | `python manage.py dbshell` |
| Console Python avec ORM | `python manage.py shell` |
| Exporter les données | `python manage.py dumpdata > backup.json` |
| Importer les données | `python manage.py loaddata backup.json` |
| Lancer le serveur | `python manage.py runserver` |

---

## Configuration technique (référence)

Fichier : `bankreco/settings/base.py` (lignes 66-86)

```python
USE_POSTGRESQL = config('USE_POSTGRESQL', default=False, cast=bool)

if USE_POSTGRESQL:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': config('DB_NAME', default='bankreco_db'),
            'USER': config('DB_USER', default='postgres'),
            'PASSWORD': config('DB_PASSWORD', default=''),
            'HOST': config('DB_HOST', default='localhost'),
            'PORT': config('DB_PORT', default='5432'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
```

Le switch est **automatique** selon la valeur de `USE_POSTGRESQL` dans `.env`.

---

**Pour ton PFE → utilise PostgreSQL.** Suis l'**Option 2** ci-dessus.
