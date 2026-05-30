# Guide de Soutenance Technique — BankReco PFE

> **Document** : antisèche pour la soutenance orale (~20-30 min + questions)
> **Auteur** : Yacin Atallah
> **Année universitaire** : 2025–2026
> **Date** : 17 mai 2026 (recréé après perte fichier original)

---

## 0. Avant la soutenance — Checklist

| Étape | Statut |
|-------|--------|
| Backend Django démarré sur :8000 | `python manage.py runserver` |
| Frontend React démarré sur :5173 | `cd frontend && npm run dev` |
| Base seedée avec 10 comptes démo | `python manage.py seed_demo` |
| Swagger accessible | http://localhost:8000/api/docs/ |
| Diagrammes UML imprimés (use cases, séquence, classes) | dans `les diagr/` |
| Slides ou rapport ouvert (RAPPORT_PFE.md) | OK |
| Talend Open Studio ouvert (mode démo visuel) | optionnel |

---

## 1. Pitch d'introduction (2 min)

> **« BankReco est une application web complète de recommandation bancaire personnalisée. À partir d'un questionnaire financier en 4 étapes, le système segmente le client via K-Means non supervisé, puis lui propose un Top-5 de produits bancaires accompagné de justifications en langage naturel.**
>
> **Le projet répond à une problématique métier réelle : comment automatiser et personnaliser à grande échelle la recommandation de produits financiers, tout en restant explicable au client et au conseiller.**
>
> **Stack : Python + Django REST Framework côté backend, Scikit-learn pour le ML, React 19 + Vite côté frontend. 60 user stories livrées sur 60 prévues, 84 tests automatisés verts, et un moteur ML qui atteint un silhouette de 0.33, une Precision@5 de 0.48 et une latence de 10 ms par client. »**

### Chiffres clés à mémoriser

- **60 user stories** livrées (98%, méthodologie Kanban)
- **84 tests automatisés** verts (Django + Playwright)
- **3 rôles** : Client, Conseiller, Administrateur
- **20 produits** bancaires catalogués
- **6 segments** ML (K-Means k=6)
- **550 clients** synthétiques (après ETL)
- **Silhouette 0.33** (vs 0.18 V1 = **+90%**)
- **Precision@5 = 0.48** (+91% vs aléatoire)
- **Coverage catalogue = 95%**
- **Latence moteur = 10 ms** / client

---

## 2. Architecture (slide à montrer)

```
┌─────────────────────────────────────────────────────┐
│  FRONTEND (React 19 + Vite + Tailwind + Recharts)    │
│  13 pages · 15 composants · JWT auth                  │
└──────────────────────┬───────────────────────────────┘
                       │ HTTPS / JSON / JWT
┌──────────────────────▼───────────────────────────────┐
│  API REST (Django REST Framework + drf-spectacular)  │
│  30 endpoints · pagination · permissions par rôle    │
└──────────────────────┬───────────────────────────────┘
                       │
       ┌───────────────┼────────────────┐
       │               │                │
┌──────▼─────┐  ┌─────▼──────┐  ┌──────▼──────┐
│Django ORM  │  │ ML Pipeline│  │  ETL pandas │
│SQLite/PG   │  │ K-Means    │  │ (3 jobs)    │
│9 modèles   │  │ + cosinus  │  │ Talend-like │
└────────────┘  └────────────┘  └─────────────┘
```

### Points à mettre en avant

1. **Séparation des responsabilités** : 4 couches indépendantes, testables séparément
2. **Singleton ML** : le moteur K-Means + scaler est chargé **1 seule fois** au démarrage (économise ~500 ms / requête)
3. **JWT stateless** : l'API peut scaler horizontalement, le frontend peut être hébergé séparément
4. **Soft-delete BankProduct** : préserve l'historique des recommandations même après désactivation d'un produit

---

## 3. Démo live — Parcours utilisateur (10 min)

### Scénario 1 : Client remplit son questionnaire (3 min)

1. **Login** : `sarra@demo.bankreco.dz / Demo@2026!` (cliente jeune active)
2. **Bouton "Compléter mon profil"** → redirection vers `/client/questionnaire`
3. **4 étapes Wizard** :
   - Étape 1 : Informations personnelles (âge, situation)
   - Étape 2 : Situation financière (revenus, charges)
   - Étape 3 : Projets et priorités
   - Étape 4 : Tolérance au risque + récapitulatif
4. **Soumission** → POST `/api/profile/questionnaire/`
5. **Backend** : valide, enregistre, déclenche le moteur ML (singleton)
6. **Redirection automatique** vers le dashboard client
7. **Affichage** : segment ML attribué + Top-5 recommandations avec justifications

> **Point fort à souligner** : tout le pipeline (questionnaire → ML → recos) prend < 1 seconde de bout en bout.

### Scénario 2 : Vue Conseiller (2 min)

1. **Login** : `imen@bankreco.dz / Demo@2026!` (conseillère)
2. Dashboard montre les **clients assignés** + nombre de recommandations en attente
3. Clic sur un client → vue détaillée :
   - Profil financier complet
   - Top-5 recos générées par le ML
   - Historique feedback

### Scénario 3 : Dashboard Admin (3 min)

1. **Login** : `admin@bankreco.dz / Admin@2026!`
2. **Statistiques** (Recharts) :
   - Donut : utilisateurs par rôle
   - BarChart : produits par type
   - Pie : recos par statut
   - Horizontal bar : Top produits recommandés
3. **CRUD utilisateurs** : création avec email auto + mdp temporaire
4. **CRUD produits** : ajout/modif/soft-delete d'un produit du catalogue
5. **Journal d'audit** : trace toutes les actions admin (filtrage par date)

### Scénario 4 : Mode défensif (2 min)

1. **Tentative de connexion avec mauvais mdp 5 fois** → compte verrouillé 15 min
2. **Reset mdp par email** : `/api/auth/password-reset/request/` → email avec token 1h
3. **Forçage changement mdp** à la 1ère connexion (`must_change_password=True`)

---

## 4. Highlights techniques (à mentionner pendant la démo)

### 4.1 Pipeline ML (showpiece)

```python
# Flux end-to-end pour un nouveau client (10 ms total)
client_dict -> PreprocessingPipeline (3 features clés)
            -> KMeans.predict() -> cluster_id (0-5)
            -> SEGMENT_PRODUCT_AFFINITY[cluster_id] (filtrage)
            -> check_eligibility() (règles métier)
            -> ProductScorer (0.6 × cos + 0.4 × seg_match)
            -> Top-5 + justification par template
```

### 4.2 Refonte K-Means en cours de projet

> **Mention honnête** à faire si le jury demande : « Initialement, mon pipeline V1 utilisait 22 features (avec binarisation multi-label des 10 projets) et atteignait seulement un silhouette de 0.18. Après analyse, j'ai réalisé que 3 features (age, revenus, nb_enfants) avec transformations log suffisaient. J'ai aussi comparé K-Means à GMM et Hierarchical : K-Means restait le meilleur. Résultat : silhouette 0.33 (+90%), coverage 95%, latence divisée par 2. »

### 4.3 Sécurité

- **JWT** avec refresh token rotation (durée access 8h, refresh 7j)
- **Lockout** 5 tentatives → 15 min de verrouillage
- **bcrypt** pour le hashage des mdp
- **AuditLog immutable** sur toutes les actions admin sensibles
- **Anti-énumération** sur le password reset (toujours 200)
- **CORS** restreint au frontend en prod

### 4.4 ETL & Données

- **555 clients synthétiques** générés par Faker (5 profils pondérés)
- **3 jobs ETL** équivalents Talend Open Studio (implémentés en pandas pour CI)
- **5 doublons supprimés**, **48 valeurs imputées** (médiane)
- Documentation du mapping Talend ↔ pandas dans `TALEND_EQUIVALENCE.md`

---

## 5. Questions du jury — Réponses anticipées

### Q : Pourquoi K-Means et pas un clustering hiérarchique ou DBSCAN ?

> **R :** J'ai comparé les 3 algorithmes sur k=6. Résultats sauvegardés dans `clustering_comparison.json` :
> - K-Means : silhouette 0.335
> - GMM : silhouette 0.117
> - Hierarchical agglomeratif : silhouette 0.307
>
> K-Means donne le meilleur compromis silhouette + Davies-Bouldin (0.96) + vitesse. DBSCAN n'est pas pertinent ici car on veut un nombre fixe de segments métier.

### Q : Pourquoi un silhouette de 0.33 et pas plus haut ?

> **R :** Sur des données réelles bancaires, un silhouette entre 0.3 et 0.5 est considéré comme honnête (Rousseeuw 1987). 0.33 indique des clusters identifiables mais pas parfaitement séparés — ce qui est attendu sur 5-6 profils socio-économiques qui se chevauchent naturellement (un jeune actif et un cadre établi partagent des caractéristiques). À k=2 j'atteins 0.37 mais on perd la granularité métier (banque ne peut pas faire que 2 segments).

### Q : Pourquoi du content-based pur et pas du filtrage collaboratif ?

> **R :** Trois raisons :
> 1. Pas d'historique d'interactions disponible (projet en démarrage, pas de matrice user × item de clics)
> 2. Cold start : le client doit recevoir une reco dès sa première inscription
> 3. Explicabilité : le secteur bancaire exige qu'on puisse expliquer pourquoi tel produit est recommandé. Le content-based + règles métier permet une traçabilité parfaite (cf. justifications générées).

### Q : Pourquoi Python pour l'ETL et pas Talend GUI ?

> **R :** Le code Python est versionnable, exécutable en CI/CD et intégré au pipeline ML — pas de dépendance JVM. Mais l'équivalence fonctionnelle avec Talend est totale, documentée dans `TALEND_EQUIVALENCE.md` (mapping composant par composant). Le `GUIDE_TALEND.md` explique comment recréer visuellement les jobs dans Talend Open Studio si nécessaire.

### Q : Pourquoi React et pas Django Templates ?

> **R :** Découplage frontend/backend pour permettre :
> - Une future app mobile native (même API)
> - L'hébergement séparé (Netlify pour le front, VPS pour le back)
> - Une UX premium avec animations (Framer Motion) difficile à faire en Django Templates
>
> Le frontend communique via les mêmes endpoints DRF documentés en Swagger.

### Q : Comment gérez-vous le scaling si la base passe de 550 à 1 million de clients ?

> **R :** Plusieurs leviers :
> 1. **Singleton ML** déjà en place (chargement unique des modèles)
> 2. **Pagination** activée sur tous les endpoints list (page_size=20)
> 3. **PostgreSQL** prêt en prod (config switchable via `USE_POSTGRESQL=True`)
> 4. **CONN_MAX_AGE** + index secondaires sur les FK fréquemment requêtées
> 5. **Cache** Django (5 min sur les stats admin)
> 6. À très grande échelle : passer le ML en service séparé (FastAPI + Redis cache)

### Q : Tests ? Couverture ?

> **R :** 84 tests Django + 6 tests E2E Playwright (3 connexions par rôle + redirections + dashboard healthcheck). Couverture estimée à ~75% (mesure formelle reportée). Détail :
> - **accounts** : 18 (JWT, lockout, change-password)
> - **dashboard** : 28 (stats, users CRUD, audit, advisor)
> - **products** : 4 (CRUD + permissions)
> - **profiles** : 4 (questionnaire + déclenchement ML)
> - **recommendations** : 5 (list/detail/feedback)
> - **ML pipeline** : 25 (scoring, business rules, preprocessing, segmentation, end-to-end)

### Q : Quelle est la limite la plus gênante du projet ?

> **R :** Le fait de fonctionner uniquement sur des données synthétiques. Les distributions générées par Faker sont réalistes mais ne reflètent pas tous les biais et corrélations réelles d'une base client bancaire. La Precision@5 de 0.48 mesurée vis-à-vis des règles métier ne préjuge pas de la **pertinence réelle perçue par les clients**, qui devrait être mesurée par A/B testing en production.

---

## 6. Commandes utiles pour le live

```bash
# Backend
python manage.py runserver
python manage.py test                 # 84 tests verts en ~3 min
python manage.py seed_demo            # recharger 10 comptes démo

# ML
python ml/pipeline/run_clustering.py   # re-entraîner K-Means
python ml/run_evaluation.py            # re-mesurer Coverage / Precision@5

# ETL
python talend/run_etl_pipeline.py      # pipeline complet (0.8s)

# Frontend
cd frontend
npm run dev                            # http://localhost:5173
npm run test:e2e                       # Playwright

# Swagger
http://localhost:8000/api/docs/
```

---

## 7. Comptes démo (10 comptes seed)

| Rôle | Email | Password | Cas d'usage |
|------|-------|----------|-------------|
| Admin | `admin@bankreco.dz` | `Admin@2026!` | Stats globales, CRUD users/produits |
| Conseiller 1 | `imen@bankreco.dz` | `Demo@2026!` | Portefeuille clients Tunis-Centre |
| Conseiller 2 | `karim@bankreco.dz` | `Demo@2026!` | Portefeuille clients Sfax |
| Client étudiant | `amine@demo.bankreco.dz` | `Demo@2026!` | Segment "Etudiant/Debutant" |
| Client jeune actif | `sarra@demo.bankreco.dz` | `Demo@2026!` | Segment "Jeune Actif Ambitieux" |
| Client famille | `mehdi@demo.bankreco.dz` | `Demo@2026!` | Segment "Famille Prudente" |
| Client cadre | `nadia@demo.bankreco.dz` | `Demo@2026!` | Segment "Cadre Etabli" |
| Client indépendant | `youssef@demo.bankreco.dz` | `Demo@2026!` | Segment "Investisseur Aise" |
| Client divorcée | `hela@demo.bankreco.dz` | `Demo@2026!` | Cas de séparation conjugale |
| Client senior | `rachid@demo.bankreco.dz` | `Demo@2026!` | Segment "Senior Retraite" |

> **Astuce démo** : commencer par `sarra@` qui n'a pas encore rempli son questionnaire → permet de montrer le flow complet questionnaire → ML → dashboard en direct.

---

## 8. Diagrammes à présenter

Tous dans le dossier `les diagr/` :

| Type | Fichier | Quand le montrer |
|------|---------|------------------|
| Use Cases | `usecaseGlobal.png` | Slide d'introduction (acteurs) |
| Diagramme de classes | `diag de classe.png` | Slide "Conception" |
| Séquence Auth | `sequences/Authenticate.png` | Question sur sécurité |
| Séquence ML | `sequences/AI-Powered Recommendation Generation.png` | Slide moteur ML |
| Séquence Questionnaire | `sequences/Multi-Step Financial Questionnaire (4 Steps).png` | Pendant la démo |
| Activité Admin | `Diagrammes d'activites/User & Role Management (Admin).png` | Question gestion users |

---

## 9. Pièges à éviter pendant la soutenance

1. **Ne pas oublier que le frontend est en React, pas Django Templates** — c'est une décision d'archi à expliquer si le sujet liste Django.
2. **Ne pas survendre le K-Means** : silhouette 0.33 est honnête, pas exceptionnel.
3. **Ne pas dire "Talend"** seul sans préciser « équivalence pandas pour la CI ». Si la question vient, sortir le `TALEND_EQUIVALENCE.md`.
4. **Ne pas confondre Précision@5 et Recall@5** : ici c'est Précision (combien des 5 recommandés sont pertinents selon les règles métier).
5. **Si le terminal plante en démo** : avoir une vidéo de fallback du parcours (à enregistrer 1 jour avant).

---

## 10. Si on me demande "Et la suite ?"

**Court terme (1-3 mois) :**
- Déploiement réel sur un VPS (gunicorn + nginx + PostgreSQL prod)
- Couverture de tests formelle avec pytest-cov
- Tests E2E étendus (questionnaire complet, feedback, CRUD admin)

**Moyen terme (3-12 mois) :**
- **Online learning** : matrix factorization pour adapter le scoring aux feedbacks accept/reject
- **A/B testing** des justifications (mesurer l'impact sur la conversion)
- **Application mobile** React Native (réutilise l'API actuelle)
- **Multi-langue** (arabe + anglais)

**Long terme :**
- Intégration core banking via API partenaire
- **Deep learning** : embeddings clients/produits via transformers
- **Explicabilité avancée** SHAP/LIME pour les conseillers
- **Conformité GDPR** complète + consentement granulaire

---

*Document recréé le 17 mai 2026 après perte du fichier original lors du nettoyage des fichiers redondants. Pour le contenu de référence détaillé, voir `RAPPORT_PFE.md` (1200+ lignes).*
