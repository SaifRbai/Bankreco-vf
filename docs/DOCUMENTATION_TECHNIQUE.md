# Documentation Technique Complète — BankReco
## Phases 0 & 1 : Initialisation + Modèles + Authentification + Gestion Utilisateurs

> **Projet :** BankReco — Application de recommandation bancaire personnalisée
> **Stack :** Python 3.14 · Django 4.2 · SQLite (dev) / PostgreSQL (prod)
> **Date :** 2026-04-22

---

## TABLE DES MATIÈRES

1. [Vue d'ensemble de l'architecture des fichiers créés](#1-vue-densemble)
2. [Fichiers de configuration](#2-fichiers-de-configuration)
   - [manage.py](#21-managepy)
   - [requirements.txt](#22-requirementstxt)
   - [.env](#23-env)
   - [bankreco/settings/base.py](#24-bankrecosettingsbasepy)
   - [bankreco/settings/dev.py](#25-bankrecosettingsdevpy)
   - [bankreco/urls.py](#26-bankreco-urlspy)
   - [bankreco/wsgi.py & asgi.py](#27-bankrecowsgipy--asgipy)
3. [Application accounts — Gestion des utilisateurs](#3-application-accounts)
   - [models.py](#31-accountsmodelspy)
   - [forms.py](#32-accountsformspy)
   - [utils.py](#33-accountsutilspy)
   - [decorators.py](#34-accountsdecoratorspy)
   - [views.py](#35-accountsviewspy)
   - [urls.py](#36-accountsurlspy)
   - [admin.py](#37-accountsadminpy)
   - [management/commands/create_admin.py](#38-management-command-create_adminpy)
4. [Application profiles — Profils financiers](#4-application-profiles)
   - [models.py](#41-profilesmodelspy)
5. [Application products — Produits bancaires](#5-application-products)
   - [models.py](#51-productsmodelspy)
   - [fixtures/products_initial.json](#52-fixtures)
6. [Application recommendations — Recommandations ML](#6-application-recommendations)
   - [models.py](#61-recommendationsmodelspy)
7. [Application dashboard — Tableaux de bord](#7-application-dashboard)
   - [views.py](#71-dashboardviewspy)
   - [urls.py](#72-dashboardurlspy)
8. [Templates HTML](#8-templates-html)
   - [base.html](#81-basehtml)
   - [auth/login.html](#82-authloginhtml)
   - [auth/change_password.html](#83-authchange_passwordhtml)
   - [admin/dashboard.html](#84-admindashboardhtml)
   - [admin/users_list.html](#85-adminusers_listhtml)
   - [admin/create_user.html](#86-admincreate_userhtml)
   - [email/account_created.html & .txt](#87-emailaccount_createdhtml--txt)
9. [Flux complet — Création d'un utilisateur par l'admin](#9-flux-complet)
10. [Bibliothèques et modules Python utilisés](#10-bibliothèques-utilisées)
11. [Base de données — Schéma des tables](#11-base-de-données)
12. [Commandes de démarrage](#12-commandes-de-démarrage)

---

## 1. VUE D'ENSEMBLE

Voici l'arbre complet des fichiers créés :

```
bankreco/
│
├── manage.py                          ← Point d'entrée Django (lancement serveur, migrations...)
├── requirements.txt                   ← Liste des dépendances Python
├── .env                               ← Variables d'environnement (secrets, DB, email)
├── .gitignore                         ← Fichiers à exclure de Git
├── setup.bat                          ← Script Windows d'installation automatique
│
├── bankreco/                          ← Configuration principale Django
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py                    ← Paramètres communs (DB, apps, email, JWT...)
│   │   └── dev.py                     ← Surcharge pour développement local
│   ├── urls.py                        ← Routage principal (toutes les URLs)
│   ├── wsgi.py                        ← Interface serveur synchrone (production)
│   └── asgi.py                        ← Interface serveur asynchrone
│
├── apps/
│   ├── accounts/                      ← Gestion des utilisateurs & authentification
│   │   ├── models.py                  ← User, Client, BankAdvisor, Administrator
│   │   ├── forms.py                   ← Formulaires login, création user, changement mdp
│   │   ├── utils.py                   ← Génération mdp temporaire + envoi email
│   │   ├── decorators.py              ← @admin_required, @client_required, @advisor_required
│   │   ├── views.py                   ← Vues login, logout, création user, gestion admin
│   │   ├── urls.py                    ← URLs /auth/*  et /auth/admin/users/*
│   │   ├── urls_root.py               ← Redirection / → /auth/login/
│   │   ├── admin.py                   ← Enregistrement dans l'interface Django Admin
│   │   ├── apps.py                    ← Configuration de l'application
│   │   └── management/
│   │       └── commands/
│   │           └── create_admin.py    ← Commande : python manage.py create_admin
│   │
│   ├── profiles/                      ← Profil financier du client
│   │   ├── models.py                  ← FinancialProfile
│   │   ├── admin.py
│   │   ├── apps.py
│   │   └── urls.py
│   │
│   ├── products/                      ← Catalogue produits bancaires
│   │   ├── models.py                  ← BankProduct
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── urls.py
│   │   └── fixtures/
│   │       └── products_initial.json  ← 20 produits bancaires prêts à charger
│   │
│   ├── recommendations/               ← Moteur de recommandation (Phase 3-4)
│   │   ├── models.py                  ← ClientSegment, Recommendation
│   │   ├── admin.py
│   │   ├── apps.py
│   │   └── urls.py
│   │
│   └── dashboard/                     ← Tableaux de bord par rôle
│       ├── views.py                   ← Redirection selon le rôle de l'utilisateur
│       ├── urls.py
│       └── apps.py
│
└── templates/
    ├── base.html                      ← Template parent (navbar, sidebar, messages)
    ├── auth/
    │   ├── login.html                 ← Page de connexion
    │   └── change_password.html       ← Page changement mot de passe obligatoire
    ├── admin/
    │   ├── dashboard.html             ← Tableau de bord administrateur
    │   ├── users_list.html            ← Liste de tous les utilisateurs
    │   ├── create_user.html           ← Formulaire de création d'utilisateur
    │   └── confirm_delete_user.html   ← Confirmation de suppression
    ├── client/
    │   └── dashboard.html             ← Tableau de bord client
    ├── advisor/
    │   └── dashboard.html             ← Tableau de bord conseiller
    └── email/
        ├── account_created.html       ← Email HTML envoyé au nouvel utilisateur
        └── account_created.txt        ← Version texte de l'email
```

---

## 2. FICHIERS DE CONFIGURATION

### 2.1 `manage.py`

**Rôle :** Point d'entrée de toutes les commandes Django.

```python
import os
import sys

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankreco.settings.dev')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
```

**Explication ligne par ligne :**

| Élément | Explication |
|---------|-------------|
| `import os` | Module standard Python — accès aux variables d'environnement système |
| `import sys` | Module standard Python — accès aux arguments de la ligne de commande (`sys.argv`) |
| `os.environ.setdefault(...)` | Définit la variable d'environnement `DJANGO_SETTINGS_MODULE` si elle n'existe pas encore. Pointe vers `bankreco/settings/dev.py` |
| `execute_from_command_line(sys.argv)` | Fonction Django qui lit `sys.argv[1]` (ex: `runserver`, `migrate`, `makemigrations`) et exécute la commande correspondante |

**Commandes utilisées avec ce fichier :**
```bash
python manage.py runserver          # Démarrer le serveur de développement
python manage.py makemigrations     # Créer les fichiers de migration
python manage.py migrate            # Appliquer les migrations en base de données
python manage.py create_admin       # Commande personnalisée (créer l'admin)
python manage.py loaddata ...       # Charger des données depuis un fichier JSON
python manage.py shell              # Ouvrir un shell Python interactif Django
```

---

### 2.2 `requirements.txt`

**Rôle :** Liste toutes les bibliothèques tierces nécessaires au projet.

```
Django==4.2.16
djangorestframework==3.14.0
djangorestframework-simplejwt==5.3.1
psycopg2-binary==2.9.9
python-decouple==3.8
django-cors-headers==4.3.1
```

**Détail de chaque dépendance :**

| Bibliothèque | Version | Rôle dans le projet |
|--------------|---------|---------------------|
| `Django` | 4.2.16 LTS | Framework web principal. Fournit ORM, vues, templates, auth, admin, migrations |
| `djangorestframework` | 3.14.0 | Ajout d'une couche API REST à Django. Sérialisation JSON, vues API, permissions |
| `djangorestframework-simplejwt` | 5.3.1 | Authentification par tokens JWT (JSON Web Token) pour les API |
| `psycopg2-binary` | 2.9.9 | Adaptateur PostgreSQL pour Python. Permet à Django de parler à PostgreSQL |
| `python-decouple` | 3.8 | Lit les variables depuis le fichier `.env`. Sépare la configuration du code |
| `django-cors-headers` | 4.3.1 | Ajoute les headers CORS (Cross-Origin Resource Sharing) pour les requêtes frontend |

**Installation :**
```bash
pip install -r requirements.txt
```

---

### 2.3 `.env`

**Rôle :** Fichier de configuration sensible — jamais versionné avec Git.

```ini
SECRET_KEY=django-insecure-bankreco-...
DEBUG=True
USE_POSTGRESQL=False

DB_NAME=bankreco_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=votre.email@gmail.com
EMAIL_HOST_PASSWORD=votre_mot_de_passe_app
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=BankReco <votre.email@gmail.com>
```

**Explication de chaque variable :**

| Variable | Valeur exemple | Rôle |
|----------|----------------|------|
| `SECRET_KEY` | chaîne aléatoire | Clé secrète Django — signe les cookies, tokens CSRF. NE JAMAIS partager |
| `DEBUG` | `True` / `False` | Mode debug : affiche les erreurs détaillées. Mettre `False` en production |
| `USE_POSTGRESQL` | `False` | Bascule entre SQLite (dev) et PostgreSQL (prod) |
| `DB_NAME` | `bankreco_db` | Nom de la base de données PostgreSQL |
| `DB_USER` | `postgres` | Utilisateur PostgreSQL |
| `DB_PASSWORD` | `...` | Mot de passe PostgreSQL |
| `EMAIL_HOST` | `smtp.gmail.com` | Serveur SMTP pour l'envoi d'emails |
| `EMAIL_PORT` | `587` | Port SMTP avec chiffrement TLS |
| `EMAIL_HOST_USER` | adresse Gmail | Adresse qui envoie les emails |
| `EMAIL_HOST_PASSWORD` | mot de passe app | Mot de passe d'application Gmail (pas le mdp principal) |
| `EMAIL_USE_TLS` | `True` | Chiffrement TLS activé pour la connexion SMTP |

> **Comment lire ces variables dans Python ?**
> `python-decouple` est utilisé : `config('NOM_VARIABLE', default='valeur_par_defaut')`

---

### 2.4 `bankreco/settings/base.py`

**Rôle :** Configuration centrale Django partagée entre tous les environnements.

**Bibliothèques importées :**
```python
from pathlib import Path      # Module standard — chemins de fichiers multiplateformes
from decouple import config   # python-decouple — lecture du fichier .env
from datetime import timedelta # Module standard — durées pour les tokens JWT
```

---

#### Section INSTALLED_APPS

```python
DJANGO_APPS = [
    'django.contrib.admin',        # Interface d'administration Django
    'django.contrib.auth',         # Système d'authentification (User, Permission, Group)
    'django.contrib.contenttypes', # Liens génériques entre modèles
    'django.contrib.sessions',     # Gestion des sessions utilisateur côté serveur
    'django.contrib.messages',     # Système de messages flash (success, error, warning)
    'django.contrib.staticfiles',  # Gestion des fichiers statiques (CSS, JS, images)
]

THIRD_PARTY_APPS = [
    'rest_framework',              # Django REST Framework — API JSON
    'rest_framework_simplejwt',    # JWT Authentication
    'corsheaders',                 # Gestion des requêtes CORS
]

LOCAL_APPS = [
    'apps.accounts',               # Notre app gestion utilisateurs
    'apps.profiles',               # Notre app profils financiers
    'apps.recommendations',        # Notre app recommandations ML
    'apps.products',               # Notre app catalogue produits
    'apps.dashboard',              # Notre app tableaux de bord
]
```

**Pourquoi séparer les apps ?**
C'est une bonne pratique : séparer les apps Django natives, les libs tierces, et les apps maison rend la configuration lisible et maintenable.

---

#### Section MIDDLEWARE

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # Ajoute des en-têtes HTTP de sécurité (HSTS, XSS protection...)

    'django.contrib.sessions.middleware.SessionMiddleware',
    # Charge les données de session depuis la base de données à chaque requête

    'corsheaders.middleware.CorsMiddleware',
    # Ajoute les en-têtes CORS (doit être avant CommonMiddleware)

    'django.middleware.common.CommonMiddleware',
    # Normalise les URLs (ajoute /), gère les requêtes conditionnelles

    'django.middleware.csrf.CsrfViewMiddleware',
    # Protection CSRF : vérifie le token dans les formulaires POST

    'django.contrib.auth.middleware.AuthenticationMiddleware',
    # Associe l'utilisateur connecté (request.user) à chaque requête

    'django.contrib.messages.middleware.MessageMiddleware',
    # Permet d'utiliser messages.success(), messages.error() dans les vues

    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Empêche le clickjacking en interdisant les iframes (X-Frame-Options: DENY)
]
```

**Concept Middleware :** C'est une couche qui intercepte chaque requête HTTP avant qu'elle atteigne la vue, et chaque réponse avant qu'elle soit envoyée au client. Ils forment une "pile" exécutée dans l'ordre.

---

#### Section AUTH_USER_MODEL

```python
AUTH_USER_MODEL = 'accounts.User'
```

**Explication :** Indique à Django d'utiliser notre modèle `User` personnalisé (dans `apps/accounts/models.py`) au lieu du modèle `User` par défaut de Django. **Cette ligne doit être définie AVANT la première migration**, sinon Django utilise son modèle par défaut et les migrations deviennent incompatibles.

---

#### Section SIMPLE_JWT

```python
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=8),
    # Le token d'accès expire après 8 heures. Après, l'utilisateur doit se reconnecter.

    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    # Le token de rafraîchissement expire après 7 jours.
    # Permet d'obtenir un nouveau access_token sans se reconnecter.

    'ROTATE_REFRESH_TOKENS': True,
    # À chaque utilisation du refresh token, un nouveau est généré (sécurité renforcée).

    'AUTH_HEADER_TYPES': ('Bearer',),
    # Le token JWT doit être envoyé dans l'en-tête HTTP :
    # Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
}
```

---

#### Section EMAIL

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# Utilise un vrai serveur SMTP pour envoyer les emails (en production)

EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='BankReco <noreply@bankreco.dz>')
```

**`cast=int` et `cast=bool`** : `python-decouple` lit tout comme des chaînes depuis `.env`. Le paramètre `cast` convertit automatiquement : `"587"` → `587`, `"True"` → `True`.

---

#### Section DATABASE

```python
USE_POSTGRESQL = config('USE_POSTGRESQL', default=False, cast=bool)

if USE_POSTGRESQL:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            # Pilote Django pour PostgreSQL (utilise psycopg2 en interne)
            ...
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            # SQLite : base de données fichier unique, parfaite pour le développement.
            # Aucune installation requise, intégrée à Python.
            'NAME': BASE_DIR / 'db.sqlite3',
            # Chemin vers le fichier db.sqlite3 à la racine du projet
        }
    }
```

**Pourquoi SQLite en dev ?** Python 3.14 n'a pas encore de wheel `psycopg2-binary` compilé. SQLite est inclus nativement dans Python, ne nécessite aucune installation, et Django le supporte parfaitement pour le développement.

---

### 2.5 `bankreco/settings/dev.py`

```python
from .base import *
# Importe TOUS les paramètres de base.py (héritage de configuration)

DEBUG = True
# Réactive le mode debug (affiche les tracebacks complets dans le navigateur)

ALLOWED_HOSTS = ['localhost', '127.0.0.1']
# Seules ces adresses peuvent accéder au serveur de développement

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
# TRÈS IMPORTANT : En développement, les emails ne sont PAS envoyés par SMTP.
# Ils sont affichés dans la console du terminal.
# Permet de tester sans serveur SMTP réel.

CORS_ALLOW_ALL_ORIGINS = True
# Autorise toutes les origines CORS en développement (pratique pour tester)
```

**Le `from .base import *`** est le mécanisme d'héritage de configuration Django. `dev.py` contient uniquement les différences par rapport à `base.py`. Ce qui n'est pas redéfini dans `dev.py` garde la valeur de `base.py`.

---

### 2.6 `bankreco/urls.py`

**Rôle :** Routeur principal — associe chaque préfixe d'URL à une application.

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('django-admin/', admin.site.urls),
    # Interface d'administration native Django (http://localhost:8000/django-admin/)

    path('auth/', include('apps.accounts.urls')),
    # Toutes les URLs commençant par /auth/ sont gérées par apps/accounts/urls.py
    # Ex: /auth/login/, /auth/logout/, /auth/admin/users/

    path('dashboard/', include('apps.dashboard.urls')),
    # Toutes les URLs commençant par /dashboard/ → apps/dashboard/urls.py

    path('api/profile/', include('apps.profiles.urls')),
    path('api/products/', include('apps.products.urls')),
    path('api/recommendations/', include('apps.recommendations.urls')),

    path('', include('apps.accounts.urls_root')),
    # La racine / redirige vers /auth/login/
]
```

**Fonction `include()`** : Délègue le routage à un autre fichier `urls.py`. C'est le mécanisme de modularité des URLs Django. Sans `include()`, tout serait dans un seul fichier immense.

**Fonction `path()`** : Définit une route URL. Syntaxe : `path('chemin/', vue_ou_include, name='nom')`

---

### 2.7 `bankreco/wsgi.py` & `asgi.py`

```python
# wsgi.py
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankreco.settings.dev')
application = get_wsgi_application()
```

**WSGI** (Web Server Gateway Interface) : Standard Python qui permet à un serveur web (Apache, Nginx, Gunicorn) de communiquer avec une application Django. Utilisé pour le déploiement en production.

**ASGI** (Asynchronous Server Gateway Interface) : Version asynchrone de WSGI. Permet WebSockets et les requêtes HTTP/2. Utilisé avec `uvicorn` ou `daphne`.

Pour le développement, `python manage.py runserver` n'utilise ni l'un ni l'autre — il a son propre serveur intégré.

---

## 3. APPLICATION ACCOUNTS

### 3.1 `apps/accounts/models.py`

**Rôle :** Définit les tables de la base de données pour la gestion des utilisateurs.

**Bibliothèques importées :**
```python
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
# AbstractBaseUser : classe de base Django pour créer un modèle User personnalisé
# BaseUserManager : classe de base pour le gestionnaire de création d'utilisateurs
# PermissionsMixin : ajoute le système de permissions Django (groups, user_permissions, is_superuser)

from django.db import models
# Module principal de l'ORM Django — définit tous les types de champs
```

---

#### Classe `UserManager`

```python
class UserManager(BaseUserManager):
    # Hérite de BaseUserManager pour créer notre gestionnaire personnalisé

    def create_user(self, email, username, password=None, **extra_fields):
        # Méthode standard pour créer un utilisateur normal
        if not email:
            raise ValueError("L'adresse email est obligatoire")
        email = self.normalize_email(email)
        # normalize_email() : convertit la partie domaine en minuscules
        # Ex: "User@GMAIL.COM" → "User@gmail.com"

        user = self.model(email=email, username=username, **extra_fields)
        # self.model fait référence au modèle User associé à ce manager

        user.set_password(password)
        # NE JAMAIS stocker les mots de passe en clair !
        # set_password() hache le mot de passe avec PBKDF2-SHA256 (algorithme Django par défaut)
        # Stocké sous la forme : "pbkdf2_sha256$600000$sel$hash"

        user.save(using=self._db)
        # Sauvegarde dans la base de données
        # using=self._db : utilise la base de données configurée dans settings.py

        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        # Méthode pour créer un superutilisateur (administrateur complet)
        extra_fields.setdefault('role', 'admin')
        extra_fields.setdefault('is_staff', True)      # Accès à /django-admin/
        extra_fields.setdefault('is_superuser', True)   # Toutes les permissions
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, username, password, **extra_fields)
```

---

#### Modèle `User`

```python
class User(AbstractBaseUser, PermissionsMixin):
    # Hérite de AbstractBaseUser pour personnaliser le modèle utilisateur
    # Hérite de PermissionsMixin pour le système de permissions Django

    ROLE_CHOICES = [
        ('client', 'Client'),
        ('advisor', 'Conseiller Bancaire'),
        ('admin', 'Administrateur'),
    ]
    # Liste de tuples (valeur_en_db, affichage_humain)
    # Utilisé par CharField avec choices= pour valider et afficher les rôles

    email = models.EmailField(unique=True)
    # EmailField : valide le format email + crée un index UNIQUE en base
    # unique=True : deux utilisateurs ne peuvent pas avoir le même email

    username = models.CharField(max_length=150, unique=True)
    # CharField : chaîne de caractères avec longueur maximale

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    # choices= : Django valide que la valeur appartient à la liste

    is_active = models.BooleanField(default=True)
    # Requis par AbstractBaseUser. Si False, l'utilisateur ne peut pas se connecter.
    # Préférable à la suppression : garde l'historique.

    is_staff = models.BooleanField(default=False)
    # Requis par Django Admin. Si True, accès à /django-admin/

    must_change_password = models.BooleanField(default=False)
    # Champ PERSONNALISÉ. Si True, l'utilisateur est forcé de changer son mdp
    # après sa première connexion (car il a reçu un mdp temporaire par email).

    created_at = models.DateTimeField(auto_now_add=True)
    # auto_now_add=True : rempli automatiquement avec la date/heure actuelle
    # lors de la création. Ne peut plus être modifié ensuite.

    USERNAME_FIELD = 'email'
    # Indique à Django que l'identifiant de connexion est l'email (pas username)

    REQUIRED_FIELDS = ['username']
    # Champs demandés en plus de USERNAME_FIELD lors de create_superuser

    objects = UserManager()
    # Associe notre manager personnalisé au modèle

    @property
    def is_client(self):
        return self.role == 'client'
    # @property : permet d'appeler user.is_client comme un attribut (sans parenthèses)
    # Utilisé dans les templates : {% if user.is_client %}
```

---

#### Modèle `Client`

```python
class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    # OneToOneField : relation 1-1. Un User ne peut avoir qu'un seul Client.
    # on_delete=CASCADE : si le User est supprimé, le Client est aussi supprimé.
    # related_name='client_profile' : permet d'accéder au client depuis user :
    #   user.client_profile.revenus_net

    date_naissance = models.DateField(null=True, blank=True)
    # null=True : la colonne SQL peut contenir NULL
    # blank=True : Django autorise le champ vide dans les formulaires

    situation_familiale = models.CharField(max_length=20, choices=SITUATION_FAMILIALE, default='single')
    situation_pro = models.CharField(max_length=20, choices=SITUATION_PRO, default='employed')

    revenus_net = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # DecimalField : nombres décimaux précis (pas de problèmes d'arrondi comme avec float)
    # Utilisé pour les montants financiers.
    # max_digits=12 : jusqu'à 12 chiffres au total
    # decimal_places=2 : 2 chiffres après la virgule (ex: 85000.50)

    nb_enfants = models.IntegerField(default=0)
    telephone = models.CharField(max_length=20, blank=True)
```

---

#### Modèles `BankAdvisor` et `Administrator`

```python
class BankAdvisor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='advisor_profile')
    matricule = models.CharField(max_length=50, unique=True)
    # unique=True : chaque conseiller a un matricule unique
    branch = models.CharField(max_length=100)  # Nom de l'agence bancaire

class Administrator(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    # Modèle simple : l'administrateur n'a pas d'infos supplémentaires pour l'instant
    # La table existe pour la cohérence et l'évolutivité future
```

**Concept ORM :** Ces classes Python correspondent directement à des tables SQL. Django génère automatiquement le SQL lors des migrations. On ne code jamais de SQL manuellement.

---

### 3.2 `apps/accounts/forms.py`

**Rôle :** Définit les formulaires HTML (avec validation côté serveur).

**Bibliothèques importées :**
```python
from django import forms
# Module de formulaires Django

from django.contrib.auth.forms import AuthenticationForm
# Formulaire de connexion intégré Django. Gère déjà la vérification email/mot de passe.

from .models import User, Client, BankAdvisor
# Importation de nos modèles
```

---

#### Classe `LoginForm`

```python
class LoginForm(AuthenticationForm):
    # Hérite du formulaire d'authentification Django
    # On personnalise seulement les widgets pour Bootstrap

    username = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'}),
        # widget : contrôle le rendu HTML du champ
        # attrs : attributs HTML ajoutés à l'élément <input>
        # 'class': 'form-control' : classe Bootstrap pour le style
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'}),
        # PasswordInput : type="password" → les caractères sont masqués
    )
```

**Pourquoi hériter de `AuthenticationForm` ?** Ce formulaire gère déjà :
- La vérification que l'email existe en base
- La comparaison du mot de passe (hashé vs. saisi)
- Le blocage si l'utilisateur est inactif
- La méthode `get_user()` pour récupérer l'objet User

---

#### Classe `CreateUserForm`

```python
class CreateUserForm(forms.ModelForm):
    # ModelForm : formulaire basé sur un modèle Django
    # Génère automatiquement les champs à partir des champs du modèle

    role = forms.ChoiceField(
        choices=[('client', 'Client'), ('advisor', 'Conseiller Bancaire')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        # ChoiceField + Select : génère un <select> HTML avec les options
    )

    # Champs supplémentaires non présents dans le modèle User
    # (mais nécessaires pour créer Client ou BankAdvisor)
    telephone = forms.CharField(max_length=20, required=False, ...)
    matricule = forms.CharField(max_length=50, required=False, ...)
    branch = forms.CharField(max_length=100, required=False, ...)

    class Meta:
        model = User
        fields = ['email', 'username', 'role']
        # Seuls ces champs du modèle User sont inclus dans le formulaire

    def clean(self):
        # Méthode de validation globale appelée après la validation de chaque champ
        cleaned = super().clean()
        # super().clean() : appelle la validation du parent (ModelForm)

        role = cleaned.get('role')
        if role == 'advisor':
            if not cleaned.get('matricule'):
                self.add_error('matricule', "Le matricule est obligatoire pour un conseiller.")
            # add_error() : ajoute une erreur à un champ spécifique
            # Le formulaire sera considéré invalide (form.is_valid() retournera False)
        return cleaned
```

---

#### Classe `ChangePasswordForm`

```python
class ChangePasswordForm(forms.Form):
    # forms.Form : formulaire simple sans modèle associé

    new_password = forms.CharField(
        min_length=8,
        # min_length : validation automatique — Django rejette si < 8 caractères
        widget=forms.PasswordInput(...),
    )

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('new_password')
        p2 = cleaned.get('confirm_password')
        if p1 and p2 and p1 != p2:
            self.add_error('confirm_password', "Les mots de passe ne correspondent pas.")
        return cleaned
```

---

### 3.3 `apps/accounts/utils.py`

**Rôle :** Fonctions utilitaires — génération de mot de passe sécurisé et envoi d'email.

**Bibliothèques importées :**
```python
import secrets
# Module standard Python pour la génération de valeurs aléatoires SÉCURISÉES
# DIFFÉRENT de random : secrets utilise le générateur aléatoire cryptographique
# du système d'exploitation. Utilisé pour les mots de passe, tokens, OTP.

import string
# Module standard Python — constantes de chaînes de caractères :
# string.ascii_letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
# string.digits = "0123456789"
# string.ascii_uppercase = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

from django.core.mail import send_mail
# Fonction Django pour envoyer un email. Utilise le backend configuré dans settings.py.
# En dev (console backend) : affiche dans le terminal.
# En prod (smtp backend) : envoie via Gmail/SMTP.

from django.template.loader import render_to_string
# Charge un template HTML/texte et le rend avec un contexte (variables).
# Retourne la chaîne HTML rendue.

from django.conf import settings
# Accès aux paramètres Django (settings.py). Ex: settings.DEFAULT_FROM_EMAIL
```

---

#### Fonction `generate_temp_password()`

```python
def generate_temp_password(length=12):
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    # Jeu de caractères : lettres (min+maj) + chiffres + caractères spéciaux
    # Exemple alphabet : "abcABC...xyzXYZ...0123456789!@#$%"

    password = [
        secrets.choice(string.ascii_uppercase),  # Au moins 1 majuscule
        secrets.choice(string.digits),            # Au moins 1 chiffre
        secrets.choice("!@#$%"),                  # Au moins 1 caractère spécial
    ]
    # secrets.choice() : choisit UN élément aléatoire dans une séquence
    # SÉCURISÉ : contrairement à random.choice(), utilise /dev/urandom

    password += [secrets.choice(alphabet) for _ in range(length - 3)]
    # Complète jusqu'à la longueur souhaitée (12 par défaut)
    # "for _ in range(9)" : boucle 9 fois (on a déjà 3 caractères)

    secrets.SystemRandom().shuffle(password)
    # secrets.SystemRandom() : générateur aléatoire sécurisé
    # shuffle() : mélange la liste en place pour que les caractères obligatoires
    # ne soient pas toujours en début de mot de passe

    return ''.join(password)
    # join() : convertit la liste ['A', '3', '!', 'x', ...] en chaîne "A3!x..."
```

**Exemple de résultat :** `"Xk!8mR#2pL9@"` (12 caractères, imprévisible)

**Pourquoi `secrets` et pas `random` ?**
- `random` utilise le Mersenne Twister : déterministe, prédictible si on connaît l'état
- `secrets` utilise `/dev/urandom` (Linux/Mac) ou `CryptGenRandom` (Windows) : entropie hardware imprévisible
- Pour les mots de passe, **toujours** utiliser `secrets`

---

#### Fonction `send_account_creation_email()`

```python
def send_account_creation_email(user, temp_password):
    subject = "Votre compte BankReco a été créé"

    context = {
        'username': user.username,
        'email': user.email,
        'temp_password': temp_password,
        'role': user.get_role_display(),
        # get_role_display() : retourne la valeur lisible du choices
        # Ex: role='advisor' → "Conseiller Bancaire"
        'login_url': 'http://127.0.0.1:8000/auth/login/',
    }

    html_message = render_to_string('email/account_created.html', context)
    # render_to_string() : charge templates/email/account_created.html
    # et remplace {{ username }}, {{ temp_password }} etc. par les valeurs du context
    # Retourne une chaîne HTML complète

    plain_message = render_to_string('email/account_created.txt', context)
    # Version texte brut de l'email (fallback pour les clients email qui n'affichent pas HTML)

    send_mail(
        subject=subject,
        message=plain_message,         # Corps texte (obligatoire)
        from_email=settings.DEFAULT_FROM_EMAIL,  # Expéditeur depuis .env
        recipient_list=[user.email],   # Liste des destinataires
        html_message=html_message,     # Corps HTML (optionnel mais moderne)
        fail_silently=False,
        # fail_silently=False : si l'envoi échoue, une exception est levée
        # (attrapée dans views.py avec try/except)
    )
```

**Concept multipart email :** Un email moderne contient deux parties :
1. `message` (texte brut) : affiché par les vieux clients email ou lecteurs d'écran
2. `html_message` (HTML) : affiché par Gmail, Outlook, Thunderbird

Django envoie les deux et le client email choisit lequel afficher.

---

### 3.4 `apps/accounts/decorators.py`

**Rôle :** Décorateurs de contrôle d'accès basés sur le rôle.

**Bibliothèques importées :**
```python
from functools import wraps
# wraps() : préserve les métadonnées (nom, docstring) de la fonction décorée
# Sans wraps, toutes les vues décorées auraient le nom "wrapper"

from django.shortcuts import redirect
# redirect() : retourne une réponse HTTP 302 (redirection)

from django.contrib import messages
# Système de messages flash Django (affiché une seule fois, stocké en session)
```

---

#### Décorateur `@admin_required`

```python
def admin_required(view_func):
    # Prend en paramètre la fonction vue à décorer

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Nouvelle fonction qui entoure la vue originale
        # *args, **kwargs : transmet tous les arguments de l'URL (ex: user_id)

        if not request.user.is_authenticated or request.user.role != 'admin':
            messages.error(request, "Accès réservé aux administrateurs.")
            return redirect('dashboard:home')
            # Si pas admin → message d'erreur + redirection

        return view_func(request, *args, **kwargs)
        # Si admin → exécute la vue normale

    return wrapper
```

**Utilisation dans views.py :**
```python
@login_required          # D'abord vérifie que l'utilisateur est connecté (Django built-in)
@admin_required          # Ensuite vérifie qu'il est admin
def admin_create_user(request):
    ...
```

**L'ordre des décorateurs compte !** Les décorateurs s'exécutent de bas en haut (le plus proche de la fonction s'exécute en premier).

---

### 3.5 `apps/accounts/views.py`

**Rôle :** Logique métier des pages — traitement des formulaires, création utilisateur, envoi email.

**Bibliothèques importées :**
```python
from django.shortcuts import render, redirect, get_object_or_404
# render() : charge un template HTML avec un contexte et retourne une HttpResponse
# redirect() : retourne une réponse HTTP 302 vers une URL ou un nom de vue
# get_object_or_404() : récupère un objet en base ou retourne une page 404

from django.contrib.auth import authenticate, login, logout
# authenticate() : vérifie email + mot de passe. Retourne User ou None.
# login() : crée la session de l'utilisateur (stocke son ID en session)
# logout() : détruit la session de l'utilisateur

from django.contrib.auth.decorators import login_required
# @login_required : redirige vers /auth/login/ si l'utilisateur n'est pas connecté

from django.contrib import messages
# messages.success(), messages.error(), messages.warning() : messages flash
# Stockés en session, affichés une fois puis supprimés

from django.views.decorators.http import require_http_methods
# @require_http_methods(['POST']) : la vue ne répond qu'aux méthodes HTTP spécifiées
```

---

#### Vue `login_view()`

```python
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    # Si déjà connecté → rediriger. Évite la double connexion.

    form = LoginForm(request, data=request.POST or None)
    # request.POST : données soumises via formulaire (méthode POST)
    # request.POST or None : si la méthode est GET, data=None → formulaire vide
    # Si méthode POST, data=request.POST → formulaire pré-rempli avec les données

    if request.method == 'POST' and form.is_valid():
        # form.is_valid() : déclenche la validation (clean()) et vérifie email/mdp
        user = form.get_user()
        # get_user() : méthode de AuthenticationForm qui retourne l'objet User authentifié

        login(request, user)
        # Crée la session Django :
        # - Génère un session_id unique
        # - Stocke le user.pk en base (table django_session)
        # - Envoie un cookie sessionid au navigateur

        if user.must_change_password:
            return redirect('accounts:change_password')
        # Si mot de passe temporaire → forcer le changement avant de continuer

        return redirect('dashboard:home')

    return render(request, 'auth/login.html', {'form': form})
    # render() → Django cherche templates/auth/login.html
    # {'form': form} : le formulaire est accessible dans le template via {{ form }}
```

---

#### Vue `admin_create_user()`

```python
@login_required
@admin_required
def admin_create_user(request):
    form = CreateUserForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        # cleaned_data : dictionnaire des données validées et nettoyées
        # Ex: {'email': 'jean@example.com', 'username': 'jean', 'role': 'client', ...}

        temp_password = generate_temp_password()
        # Génère un mot de passe aléatoire sécurisé de 12 caractères

        user = User.objects.create_user(
            email=data['email'],
            username=data['username'],
            password=temp_password,   # Sera haché par set_password() dans create_user
            role=data['role'],
            must_change_password=True, # Force le changement à la première connexion
        )
        # User.objects : accès au UserManager
        # create_user() : méthode de notre UserManager (normalise email, hache mdp, sauvegarde)

        if data['role'] == 'client':
            Client.objects.create(
                user=user,
                telephone=data.get('telephone', ''),
            )
            # Crée le profil Client lié (table accounts_client en base)
            # .get('telephone', '') : retourne '' si 'telephone' absent du dict

        elif data['role'] == 'advisor':
            BankAdvisor.objects.create(
                user=user,
                matricule=data['matricule'],
                branch=data['branch'],
            )

        try:
            send_account_creation_email(user, temp_password)
            # Envoie l'email avec identifiants au nouvel utilisateur
            messages.success(request, f"Compte créé. Email envoyé à {user.email}.")
        except Exception as e:
            messages.warning(request, f"Compte créé mais email échoué : {e}")
            # Si l'envoi échoue (pas de connexion, mdp Gmail incorrect...)
            # On affiche le mdp en clair dans le message d'avertissement
            # (solution de repli pour que l'admin puisse communiquer le mdp manuellement)

        return redirect('accounts:admin_users_list')

    return render(request, 'admin/create_user.html', {'form': form})
```

**Flux de traitement :**
```
GET /auth/admin/users/create/
  → Affiche le formulaire vide

POST /auth/admin/users/create/
  → Validation formulaire
  → Génération mdp temporaire
  → Création User en base (mdp haché)
  → Création Client ou BankAdvisor en base
  → Envoi email (mdp en clair uniquement dans l'email)
  → Redirection vers la liste
```

---

#### Vue `admin_toggle_user()`

```python
@login_required
@admin_required
def admin_toggle_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    # get_object_or_404() : équivalent à User.objects.get(id=user_id)
    # Mais si user n'existe pas → page 404 automatique au lieu d'une exception

    user.is_active = not user.is_active
    # Inverse l'état : True → False, False → True
    user.save()
    # save() : UPDATE SQL en base de données

    status = "activé" if user.is_active else "désactivé"
    messages.success(request, f"L'utilisateur {user.username} a été {status}.")
    return redirect('accounts:admin_users_list')
```

---

### 3.6 `apps/accounts/urls.py`

```python
from django.urls import path
from . import views

app_name = 'accounts'
# app_name : espace de noms pour les URLs
# Permet d'utiliser {% url 'accounts:login' %} dans les templates
# et reverse('accounts:login') dans les vues

urlpatterns = [
    path('login/', views.login_view, name='login'),
    # URL : /auth/login/  (le préfixe /auth/ vient de bankreco/urls.py)
    # Vue : views.login_view
    # Nom : 'login' → accessible via {% url 'accounts:login' %}

    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.change_password_view, name='change_password'),

    # URLs admin
    path('admin/users/', views.admin_users_list, name='admin_users_list'),
    # URL finale : /auth/admin/users/

    path('admin/users/create/', views.admin_create_user, name='admin_create_user'),
    # URL finale : /auth/admin/users/create/

    path('admin/users/<int:user_id>/toggle/', views.admin_toggle_user, name='admin_toggle_user'),
    # <int:user_id> : capture un entier dans l'URL et le passe en paramètre à la vue
    # Ex: /auth/admin/users/5/toggle/ → user_id=5

    path('admin/users/<int:user_id>/delete/', views.admin_delete_user, name='admin_delete_user'),
]
```

**Convertisseurs d'URL :**
| Syntaxe | Type | Exemple |
|---------|------|---------|
| `<int:id>` | Entier | `/users/5/` → `id=5` |
| `<str:slug>` | Chaîne | `/tags/python/` → `slug="python"` |
| `<uuid:uid>` | UUID | `/tokens/abc123.../` |
| `<path:filepath>` | Chemin avec `/` | `/files/docs/rapport.pdf` |

---

### 3.7 `apps/accounts/admin.py`

**Rôle :** Configure l'interface d'administration Django pour les modèles accounts.

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
# BaseUserAdmin : classe Admin Django optimisée pour les modèles User
# Gère déjà l'affichage/édition des mots de passe hashés

from .models import User, Client, BankAdvisor, Administrator

@admin.register(User)
# Décorateur équivalent à : admin.site.register(User, UserAdmin)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'role', 'is_active', 'must_change_password', 'created_at')
    # list_display : colonnes affichées dans la liste des utilisateurs

    list_filter = ('role', 'is_active', 'must_change_password')
    # list_filter : filtres sur la droite de la liste

    search_fields = ('email', 'username')
    # search_fields : barre de recherche qui cherche dans ces champs

    ordering = ('-created_at',)
    # ordering : tri par défaut. '-created_at' = du plus récent au plus ancien

    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Rôle & Statut', {'fields': ('role', 'is_active', 'is_staff', 'must_change_password')}),
        ('Permissions', {'fields': ('groups', 'user_permissions')}),
    )
    # fieldsets : organise les champs en sections dans la page de détail

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'role', 'password1', 'password2'),
        }),
    )
    # add_fieldsets : champs affichés lors de la CRÉATION d'un utilisateur
    # (différent de l'édition — password1/password2 pour la confirmation)
```

---

### 3.8 Management Command `create_admin.py`

**Rôle :** Commande personnalisée `python manage.py create_admin` pour créer l'admin initial.

**Bibliothèques :**
```python
from django.core.management.base import BaseCommand
# BaseCommand : classe de base pour créer des commandes de gestion Django
# Toute commande doit hériter de cette classe

from django.contrib.auth import get_user_model
# get_user_model() : retourne le modèle User défini dans AUTH_USER_MODEL
# Préférable à import direct : fonctionnel même si le modèle change
```

```python
class Command(BaseCommand):
    help = "Crée le compte administrateur initial de BankReco"
    # help : description affichée par python manage.py help create_admin

    def add_arguments(self, parser):
        parser.add_argument('--email', default='admin@bankreco.dz')
        parser.add_argument('--username', default='admin')
        parser.add_argument('--password', default='Admin@2026!')
        # add_argument() : argparse — permet de passer des paramètres en ligne de commande
        # Ex: python manage.py create_admin --email=chef@banque.dz --password=Secret123

    def handle(self, *args, **options):
        # handle() : méthode principale exécutée quand la commande est appelée
        email = options['email']  # Valeur de --email (ou la default)

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f"Admin déjà existant."))
            # self.style.WARNING : colore le texte en jaune dans le terminal
            return  # Arrête l'exécution sans erreur

        user = User.objects.create_superuser(...)
        Administrator.objects.get_or_create(user=user)
        # get_or_create() : crée si n'existe pas, récupère si existe
        # Retourne un tuple (objet, created) où created=True si créé

        self.stdout.write(self.style.SUCCESS(f"Admin créé !"))
        # self.style.SUCCESS : colore en vert
```

**Pourquoi une commande de gestion ?** Permet d'initialiser la base de données de façon reproductible, scriptable, sans interface graphique. Idéal pour le déploiement initial et les tests.

---

## 4. APPLICATION PROFILES

### 4.1 `apps/profiles/models.py`

```python
from django.db import models
from apps.accounts.models import Client
# Import direct du modèle Client de l'app accounts

class FinancialProfile(models.Model):
    TOLERANCE_RISQUE = [
        ('low', 'Faible'),
        ('medium', 'Modéré'),
        ('high', 'Élevé'),
    ]

    client = models.OneToOneField(Client, on_delete=models.CASCADE, related_name='financial_profile')
    # Un Client → exactement un FinancialProfile

    capacite_epargne = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Montant que le client peut épargner par mois

    charges_mensuelles = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    tolerance_risque = models.CharField(max_length=10, choices=TOLERANCE_RISQUE, default='low')
    # low=conservateur, medium=équilibré, high=dynamique

    produits_detenus = models.JSONField(default=list)
    # JSONField : stocke des données JSON en base (liste, dict...)
    # default=list : valeur par défaut = liste vide []
    # Ex: ["livret_a", "pea", "assurance_vie"]

    projets = models.JSONField(default=list)
    # Ex: ["achat_immobilier", "retraite", "etudes_enfants"]

    priorites = models.JSONField(default=list)
    # Ex: ["securite", "rendement", "liquidite"]

    segment = models.ForeignKey(
        'recommendations.ClientSegment', null=True, blank=True, on_delete=models.SET_NULL
    )
    # ForeignKey : plusieurs clients peuvent appartenir au même segment
    # 'recommendations.ClientSegment' : référence par chaîne pour éviter les imports circulaires
    # on_delete=SET_NULL : si le segment est supprimé, le champ devient NULL (pas de cascade)
    # null=True : valeur NULL autorisée (le segment n'est assigné qu'après l'analyse ML)

    updated_at = models.DateTimeField(auto_now=True)
    # auto_now=True : mis à jour AUTOMATIQUEMENT à chaque save() du modèle
    # Différent de auto_now_add : celui-ci se met à jour à chaque modification
```

---

## 5. APPLICATION PRODUCTS

### 5.1 `apps/products/models.py`

```python
class BankProduct(models.Model):
    TYPE_CHOICES = [
        ('epargne', 'Épargne'),
        ('credit', 'Crédit'),
        ('assurance', 'Assurance'),
        ('investissement', 'Investissement'),
        ('retraite', 'Retraite'),
    ]

    nom = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    taux_interet = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    # null=True : certains produits n'ont pas de taux (ex: assurance, OPCVM)

    conditions = models.TextField()
    # TextField : texte long, sans limite de taille (contrairement à CharField)

    cible_profil = models.CharField(max_length=200)
    # Chaîne décrivant le profil cible : "risk_low, age_30_55, employed"
    # Sera parsée par le moteur ML en Phase 4

    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

---

### 5.2 Fixtures `products_initial.json`

**Format JSON des fixtures Django :**
```json
[
  {
    "model": "products.bankproduct",
    "pk": 1,
    "fields": {
      "nom": "Livret A",
      "type": "epargne",
      "taux_interet": "3.00",
      ...
    }
  }
]
```

**Explication :**
- `"model"` : `"app_name.ModelName"` — identifie le modèle cible
- `"pk"` : clé primaire de l'objet à créer
- `"fields"` : dictionnaire des valeurs de chaque champ

**Chargement :**
```bash
python manage.py loaddata apps/products/fixtures/products_initial.json
```

**20 produits créés couvrant 5 catégories :**

| Catégorie | Produits inclus |
|-----------|-----------------|
| Épargne | Livret A, PEL, Compte Rémunéré, Certificat de Dépôt, Compte Jeune |
| Crédit | Immobilier, Auto, Consommation, Étudiant, PME, Carte Premium |
| Assurance | Vie Épargne, Décès-Invalidité, Habitation |
| Investissement | PEA, OPCVM Actions, OPCVM Obligataire, Portefeuille Géré |
| Retraite | Plan Complémentaire, Rente Viagère |

---

## 6. APPLICATION RECOMMENDATIONS

### 6.1 `apps/recommendations/models.py`

```python
class ClientSegment(models.Model):
    label = models.CharField(max_length=100)
    # Ex: "Jeune Actif Ambitieux", "Famille Prudente", "Épargnant Aisé", "Senior Retraite"

    description = models.TextField()
    # Description textuelle du segment

    centroid = models.JSONField(default=dict)
    # Le vecteur centroïde du cluster K-Means (sera rempli en Phase 3 par le ML)
    # Ex: {"age": 32, "taux_epargne": 0.25, "tolerance_risque": 1, ...}

class Recommendation(models.Model):
    STATUT_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Acceptée'),
        ('rejected', 'Refusée'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='recommendations')
    # ForeignKey : un client peut avoir plusieurs recommandations (1-N)
    # related_name : permet client.recommendations.all()

    product = models.ForeignKey('products.BankProduct', on_delete=models.CASCADE)

    score_relevance = models.FloatField(default=0.0)
    # Score de pertinence calculé par le moteur ML (similarité cosinus)
    # Valeur entre 0.0 (pas pertinent) et 1.0 (très pertinent)

    justification = models.TextField()
    # Explication textuelle générée automatiquement :
    # "Ce produit correspond à votre profil d'épargnant prudent avec un taux de..."

    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='pending')
    # Feedback de l'utilisateur : a-t-il accepté ou rejeté la recommandation ?

    class Meta:
        ordering = ['-score_relevance']
        # Tri par défaut : du score le plus élevé au plus faible
        # Les meilleures recommandations apparaissent en premier
```

---

## 7. APPLICATION DASHBOARD

### 7.1 `apps/dashboard/views.py`

```python
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from apps.accounts.models import User, Client, BankAdvisor

@login_required
def home(request):
    user = request.user
    # request.user : objet User injecté par AuthenticationMiddleware
    # (lit le session_id du cookie, trouve le user en base)

    if user.must_change_password:
        return redirect('accounts:change_password')
    # Vérification prioritaire avant tout accès au dashboard

    if user.role == 'admin':
        return redirect('dashboard:admin_dashboard')
    elif user.role == 'advisor':
        return redirect('dashboard:advisor_dashboard')
    else:
        return redirect('dashboard:client_dashboard')
    # Routage selon le rôle : chaque rôle a son propre dashboard

@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('dashboard:home')

    context = {
        'total_users': User.objects.count(),
        # .count() : COUNT(*) SQL — plus efficace que len(queryset)

        'total_clients': Client.objects.count(),
        'total_advisors': BankAdvisor.objects.count(),

        'recent_users': User.objects.order_by('-created_at')[:5],
        # order_by('-created_at') : ORDER BY created_at DESC
        # [:5] : LIMIT 5 — les 5 derniers utilisateurs créés
    }
    return render(request, 'admin/dashboard.html', context)
```

---

## 8. TEMPLATES HTML

### 8.1 `templates/base.html`

**Rôle :** Template parent dont tous les autres héritent. Définit la structure commune.

**Technologies frontend :**
- **Bootstrap 5.3** : framework CSS (chargé via CDN) — grille responsive, composants UI
- **Bootstrap Icons 1.11** : bibliothèque d'icônes SVG (chargée via CDN)

**Mécanisme d'héritage Django :**
```html
<!-- base.html définit des blocs -->
{% block title %}BankReco{% endblock %}
{% block content %}{% endblock %}
{% block extra_css %}{% endblock %}
{% block extra_js %}{% endblock %}
```

```html
<!-- login.html hérite et surcharge les blocs -->
{% extends 'base.html' %}          ← Hérite de base.html
{% block title %}Connexion{% endblock %}   ← Surcharge le titre
{% block content %}
  <div>Contenu de la page login...</div>
{% endblock %}
```

**Logique conditionnelle dans base.html :**
```html
{% if user.is_authenticated %}
<!-- Navbar + sidebar affichés seulement si connecté -->
{% endif %}

{% if user.role == 'admin' %}
<!-- Menu admin : Utilisateurs, Créer utilisateur -->
{% elif user.role == 'client' %}
<!-- Menu client : Mon tableau de bord -->
{% endif %}

<!-- Affichage des messages flash -->
{% for msg in messages %}
<div class="alert alert-{{ msg.tags }}">{{ msg }}</div>
{% endfor %}
```

**Tags Django Templates utilisés :**
| Tag | Rôle |
|-----|------|
| `{% extends %}` | Hériter d'un template parent |
| `{% block %}` | Définir/surcharger une zone |
| `{% if %}` | Condition |
| `{% for %}` | Boucle |
| `{% url 'name' %}` | Génère une URL depuis son nom |
| `{{ variable }}` | Affiche une variable |
| `{{ var\|date:"d/m/Y" }}` | Filtre sur une variable |
| `{% csrf_token %}` | Token de sécurité pour les formulaires POST |
| `{% load static %}` | Charge les fichiers statiques |

---

### 8.2 `templates/auth/login.html`

```html
{% extends 'base.html' %}
{% block content %}
<form method="post" novalidate>
    {% csrf_token %}
    <!-- csrf_token : génère un champ caché <input type="hidden" name="csrfmiddlewaretoken">
         Protection contre les attaques CSRF (Cross-Site Request Forgery) -->

    {{ form.username }}
    <!-- Rend le champ avec ses attributs Bootstrap (class="form-control") -->

    {% if form.username.errors %}
    <div class="text-danger">{{ form.username.errors.0 }}</div>
    <!-- .errors.0 : premier message d'erreur du champ -->
    {% endif %}

    {% if form.non_field_errors %}
    <div class="alert alert-danger">{{ form.non_field_errors.0 }}</div>
    <!-- non_field_errors : erreurs globales (ex: "Email ou mot de passe incorrect") -->
    {% endif %}
</form>
{% endblock %}
```

---

### 8.3 `templates/admin/create_user.html`

**Fonctionnalité JavaScript inline :**
```javascript
const roleSelect = document.getElementById('id_role');
// id_role : Django génère automatiquement les IDs des champs formulaire
// sous la forme "id_<nom_du_champ>"

const advisorFields = document.getElementById('advisorFields');

function toggleAdvisorFields() {
    advisorFields.style.display = roleSelect.value === 'advisor' ? 'block' : 'none';
    // Affiche la section "Matricule / Agence" seulement si le rôle est "advisor"
    // Opérateur ternaire : condition ? valeur_si_vrai : valeur_si_faux
}

roleSelect.addEventListener('change', toggleAdvisorFields);
// addEventListener : écoute l'événement 'change' sur le select
// Chaque fois que l'utilisateur change le rôle, toggleAdvisorFields() est appelé

toggleAdvisorFields(); // Appel initial pour l'état de départ
```

---

### 8.4 `templates/email/account_created.html`

**Email HTML :** Rendu par `render_to_string()` dans `utils.py`.

```html
<!-- Variables Django remplacées lors du rendu -->
<h2>Bienvenue, {{ username }} !</h2>
<p>Rôle : {{ role }}</p>
<p>Email : {{ email }}</p>
<code>{{ temp_password }}</code>
<a href="{{ login_url }}">Se connecter</a>
```

**Remarque :** Les emails HTML doivent utiliser du CSS inline (`style="..."`) car la plupart des clients email (Gmail, Outlook) ignorent les feuilles de style `<link>` et `<style>`. C'est pourquoi le CSS est directement dans les balises HTML de ce template.

---

## 9. FLUX COMPLET — CRÉATION D'UN UTILISATEUR PAR L'ADMIN

```
ADMIN                      SERVEUR DJANGO                    BASE DE DONNÉES    EMAIL
  │                              │                                 │               │
  │──GET /auth/admin/users/create/──▶│                            │               │
  │                              │──requête non soumise──▶render()│               │
  │◀──Formulaire vide────────────│                                 │               │
  │                              │                                 │               │
  │──POST (email, username, role)──▶│                             │               │
  │                              │──form.is_valid() ?             │               │
  │                              │──generate_temp_password()      │               │
  │                              │──User.objects.create_user()───▶│INSERT users   │
  │                              │──Client.objects.create()──────▶│INSERT clients │
  │                              │──send_account_creation_email()──────────────────▶│
  │                              │                                 │  Email HTML + TXT
  │                              │──messages.success()            │               │
  │◀──302 Redirect vers /users/──│                                 │               │
  │                              │                                 │               │
                                                           NOUVEAU USER REÇOIT :
                                                           Email: jean@exemple.com
                                                           MDP temporaire: Xk!8mR#2pL9@
  │                              │
  │  [L'utilisateur se connecte] │
  │──POST /auth/login/───────────▶│
  │                              │──authenticate() → User trouvé
  │                              │──login() → session créée
  │                              │──user.must_change_password → True
  │◀──302 /auth/change-password/─│
  │                              │
  │──POST nouveau mot de passe───▶│
  │                              │──user.set_password(new_pwd) → hachage
  │                              │──user.must_change_password = False
  │                              │──user.save()
  │                              │──logout() → session détruite
  │◀──302 /auth/login/───────────│
  │  (Reconnexion avec new mdp)  │
```

---

## 10. BIBLIOTHÈQUES UTILISÉES

### Bibliothèques Python Standard (intégrées à Python, pas besoin d'installer)

| Module | Utilisé dans | Rôle |
|--------|-------------|------|
| `os` | `manage.py`, `settings` | Variables d'environnement, chemins |
| `sys` | `manage.py` | Arguments ligne de commande |
| `secrets` | `accounts/utils.py` | Génération aléatoire cryptographique sécurisée |
| `string` | `accounts/utils.py` | Constantes de chaînes (lettres, chiffres) |
| `functools` | `accounts/decorators.py` | `@wraps` pour les décorateurs |
| `pathlib` | `settings/base.py` | Chemins de fichiers orientés objet |
| `datetime` | `settings/base.py` | `timedelta` pour les durées JWT |

### Bibliothèques Django (intégrées à Django, pas besoin d'installer séparément)

| Module Django | Utilisé dans | Rôle |
|---------------|-------------|------|
| `django.db.models` | Tous les `models.py` | ORM, types de champs, relations |
| `django.contrib.auth` | `views.py`, `models.py` | `AbstractBaseUser`, `login()`, `logout()` |
| `django.shortcuts` | `views.py` | `render()`, `redirect()`, `get_object_or_404()` |
| `django.contrib.messages` | `views.py` | Messages flash (success, error, warning) |
| `django.core.mail` | `utils.py` | `send_mail()` — envoi d'emails |
| `django.template.loader` | `utils.py` | `render_to_string()` — rendu de templates |
| `django.urls` | `urls.py` | `path()`, `include()` |
| `django.contrib.admin` | `admin.py` | Interface d'administration |
| `django.core.management` | `create_admin.py` | `BaseCommand` — commandes personnalisées |

### Bibliothèques Tierces Installées

| Bibliothèque | Installée via | Modules utilisés |
|--------------|--------------|-----------------|
| `python-decouple` | `pip` | `config()` — lecture du `.env` |
| `djangorestframework` | `pip` | `rest_framework` — API REST (configuré pour les phases futures) |
| `djangorestframework-simplejwt` | `pip` | `JWTAuthentication` — tokens JWT |
| `django-cors-headers` | `pip` | `CorsMiddleware` — en-têtes CORS |

---

## 11. BASE DE DONNÉES — SCHÉMA DES TABLES

Après `python manage.py migrate`, les tables suivantes sont créées :

### Tables créées par nos apps

| Table SQL | Modèle Django | Colonnes principales |
|-----------|--------------|---------------------|
| `accounts_user` | `User` | id, email, username, password, role, is_active, must_change_password, created_at |
| `accounts_client` | `Client` | id, user_id, date_naissance, situation_familiale, situation_pro, revenus_net, nb_enfants, telephone |
| `accounts_bankadvisor` | `BankAdvisor` | id, user_id, matricule, branch |
| `accounts_administrator` | `Administrator` | id, user_id |
| `profiles_financialprofile` | `FinancialProfile` | id, client_id, capacite_epargne, charges_mensuelles, tolerance_risque, produits_detenus, projets, priorites, segment_id, updated_at |
| `products_bankproduct` | `BankProduct` | id, nom, type, taux_interet, conditions, cible_profil, description, is_active, created_at |
| `recommendations_clientsegment` | `ClientSegment` | id, label, description, centroid |
| `recommendations_recommendation` | `Recommendation` | id, client_id, product_id, score_relevance, justification, date_generation, statut |

### Tables Django natives (créées automatiquement)

| Table | Rôle |
|-------|------|
| `django_session` | Sessions utilisateurs (cookie sessionid → données) |
| `django_admin_log` | Journal des actions dans l'interface admin |
| `auth_permission` | Liste des permissions Django |
| `auth_group` | Groupes d'utilisateurs |
| `django_content_type` | Types de contenu pour les permissions génériques |

---

## 12. COMMANDES DE DÉMARRAGE

```bash
# === INSTALLATION PREMIÈRE FOIS ===

# 1. Créer l'environnement virtuel (isole les dépendances du projet)
python -m venv venv

# 2. Activer l'environnement virtuel
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux/Mac

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Créer les tables en base de données
python manage.py makemigrations    # Génère les fichiers de migration
python manage.py migrate           # Applique les migrations (crée les tables SQL)

# 5. Créer l'administrateur
python manage.py create_admin
# → Crée : admin@bankreco.dz / Admin@2026!

# 6. Charger les produits bancaires (20 produits)
python manage.py loaddata apps/products/fixtures/products_initial.json

# 7. Lancer le serveur
python manage.py runserver
# → Accès : http://127.0.0.1:8000/auth/login/


# === PARAMÈTRES PERSONNALISÉS ===

# Créer un admin avec des identifiants différents
python manage.py create_admin --email=chef@mabanque.dz --password=MonMdp@2026

# Vérifier la configuration
python manage.py check

# Ouvrir le shell Django (pour tester le code)
python manage.py shell


# === CONFIGURER LES EMAILS RÉELS (Gmail) ===
# Dans .env, mettre :
# EMAIL_HOST_USER=votre.adresse@gmail.com
# EMAIL_HOST_PASSWORD=xxxx xxxx xxxx xxxx   ← Mot de passe d'application Gmail
#
# Pour générer un mot de passe d'app Gmail :
# Mon compte Google → Sécurité → Validation en 2 étapes → Mots de passe des applications
#
# Dans bankreco/settings/dev.py, commenter la ligne :
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
# (Pour utiliser le vrai SMTP défini dans base.py)
```

---

## RÉCAPITULATIF — CE QUE FONT LES PHASES 0 & 1

| Phase | Tâche | Fichier(s) créé(s) | Status |
|-------|-------|---------------------|--------|
| 0.1 | Structure Django | `manage.py`, tous les `__init__.py` | ✅ |
| 0.2 | Configuration settings | `settings/base.py`, `settings/dev.py` | ✅ |
| 0.3 | Base de données | SQLite (défaut) + config PostgreSQL optionnelle | ✅ |
| 0.4 | Variables d'environnement | `.env`, `.gitignore` | ✅ |
| 0.5 | Dépendances | `requirements.txt` | ✅ |
| 0.6 | Routing principal | `bankreco/urls.py` | ✅ |
| 1.1 | Modèle User personnalisé | `accounts/models.py` — `User`, `UserManager` | ✅ |
| 1.2 | Modèles Client, Advisor, Admin | `accounts/models.py` | ✅ |
| 1.3 | Modèle FinancialProfile | `profiles/models.py` | ✅ |
| 1.4 | Modèles Products | `products/models.py` | ✅ |
| 1.5 | Modèles Recommendations | `recommendations/models.py` | ✅ |
| 1.6 | Migrations & tables SQL | `migrations/0001_initial.py` dans chaque app | ✅ |
| 1.7 | Système Auth Django | `forms.py`, `views.py`, `decorators.py` | ✅ |
| 1.8 | **Admin crée user + email MDP** | `utils.py`, `views.py`, `templates/email/` | ✅ |
| 1.9 | Interface Admin Django | Tous les `admin.py` | ✅ |
| 1.10 | 20 produits bancaires fixtures | `products/fixtures/products_initial.json` | ✅ |
| 1.11 | Templates HTML Bootstrap 5 | `base.html`, login, dashboard, create_user... | ✅ |
| 1.12 | Commande `create_admin` | `management/commands/create_admin.py` | ✅ |

---

*Documentation générée le 2026-04-22 — BankReco PFE*
