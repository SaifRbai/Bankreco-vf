# BankReco — Foire Aux Questions (FAQ)

> Toutes les questions qu'un jury, un professeur ou un développeur pourrait poser sur le projet BankReco PFE 2026.

---

## 🏗️ Questions générales sur le projet

### Q1 — C'est quoi BankReco exactement ?

**R :** BankReco est une application web de **recommandation de produits financiers personnalisés** pour la BH Bank (Banque de l'Habitat, Tunisie). Elle analyse le profil financier de chaque client (revenus, épargne, situation familiale, tolérance au risque) et lui recommande automatiquement les produits bancaires les plus adaptés grâce à un moteur d'intelligence artificielle (K-Means + similarité cosinus).

---

### Q2 — Quel problème concret résout ce projet ?

**R :** Avant BankReco, les conseillers bancaires devaient manuellement analyser le profil de chaque client et proposer des produits de manière subjective. Cela prenait du temps et manquait de cohérence. BankReco automatise cette analyse via le ML, garantit l'objectivité des recommandations, et donne au client un espace autonome pour explorer les produits adaptés à son profil.

---

### Q3 — Quels sont les 3 types d'utilisateurs et leurs rôles ?

**R :**

| Rôle | Accès | Description |
|---|---|---|
| **Admin** | Tableau de bord, utilisateurs, produits, audit | Gère l'ensemble du système |
| **Advisor** (Conseiller) | Portefeuille clients, détail client | Suit ses clients assignés |
| **Client** | Dashboard reco, questionnaire, profil | Consulte ses recommandations |

---

### Q4 — Pourquoi avoir choisi Django + React et pas un framework full-stack comme Next.js ?

**R :** Django a été choisi pour le backend car il dispose d'un ORM puissant, d'un système d'authentification mature, et s'intègre nativement avec les librairies Python de Machine Learning (scikit-learn, pandas). React a été choisi pour le frontend car il offre une expérience utilisateur riche (SPA) sans rechargement de page, et une meilleure séparation des responsabilités entre backend API et frontend UI.

---

### Q5 — Est-ce que le projet est prêt pour la production ?

**R :** Partiellement. Les fondations sont solides (JWT, CORS, hashage des mots de passe, variables d'environnement séparées). Pour une mise en production réelle, il faudrait ajouter : HTTPS (SSL), un serveur Nginx en proxy, une configuration PostgreSQL robuste, du monitoring (Sentry), et du rate limiting sur les APIs.

---

## ⚙️ Questions techniques — Backend

### Q6 — Comment fonctionne l'authentification ?

**R :** BankReco utilise **JWT (JSON Web Token)** via la bibliothèque `djangorestframework-simplejwt`. Lors de la connexion, le backend vérifie l'email + le mot de passe, puis génère deux tokens :
- **Access token** (courte durée) : envoyé dans chaque requête API dans le header `Authorization: Bearer <token>`
- **Refresh token** (longue durée) : utilisé pour obtenir un nouvel access token sans se reconnecter

Les tokens contiennent des **claims personnalisés** : `user_id`, `username`, `role`, `must_change_password`.

---

### Q7 — Comment sont stockés les mots de passe ?

**R :** Jamais en clair. Django utilise l'algorithme **PBKDF2** (Password-Based Key Derivation Function 2) avec SHA-256 et un sel aléatoire. La fonction `set_password()` hash automatiquement le mot de passe. La vérification lors du login utilise `check_password()` qui compare le hash sans jamais décrypter.

---

### Q8 — Qu'est-ce que la protection brute-force et comment fonctionne-t-elle ?

**R :** Après **5 tentatives de connexion échouées**, le compte est verrouillé pendant **15 minutes**. C'est implémenté dans le modèle `User` avec les champs `failed_login_attempts` et `lockout_until`. À chaque tentative réussie, le compteur est remis à zéro. Le backend retourne `403 Forbidden` si le compte est verrouillé, et le frontend affiche une modale d'avertissement.

---

### Q9 — Comment fonctionne le flux "Mot de passe oublié" ?

**R :**
1. L'utilisateur clique "Mot de passe oublié ?" → modale s'ouvre
2. Il saisit son email → `POST /api/auth/forgot-password/`
3. Le backend vérifie si l'email existe
4. Si oui : génère un mot de passe temporaire aléatoire (12 caractères avec majuscule + chiffre + caractère spécial)
5. Hash ce mot de passe et le sauvegarde en DB
6. Met `must_change_password = True` et `temp_password_expires_at = now + 24h`
7. Envoie un email HTML avec le mot de passe temporaire
8. Si le mot de passe expire avant utilisation → connexion refusée avec message d'erreur

---

### Q10 — C'est quoi un serializer Django REST Framework ?

**R :** Un **serializer** est une classe qui convertit un objet Python (modèle Django) en JSON (pour l'envoyer au frontend), et inversement convertit du JSON en objet Python (pour le valider et le sauvegarder en DB). C'est l'équivalent d'un formulaire Django mais pour les APIs. Par exemple, `BankRecoTokenSerializer` personnalise le JWT pour y ajouter le rôle et d'autres infos.

---

### Q11 — Qu'est-ce qu'une migration Django ?

**R :** Une migration est un fichier Python qui décrit un **changement de schéma de base de données** (ajouter une table, ajouter un champ, modifier un type…). Django génère ces fichiers automatiquement avec `manage.py makemigrations` et les applique avec `manage.py migrate`. Cela permet de versionner la structure de la DB avec le code source.

**Exemple :** Le fichier `0006_user_temp_password_expires_at.py` ajoute le champ `temp_password_expires_at` au modèle `User`.

---

### Q12 — Pourquoi avoir deux bases de données (SQLite et PostgreSQL) ?

**R :** SQLite est utilisé en **développement** car il ne nécessite aucune installation — c'est juste un fichier. PostgreSQL est utilisé en **production** car il est plus robuste, supporte la concurrence, les transactions complexes et les performances à grande échelle. La configuration est contrôlée par la variable d'environnement `USE_POSTGRESQL`.

---

### Q13 — Comment fonctionne le système de rôles ?

**R :** Il y a deux niveaux de protection :
1. **Décorateurs** (vues HTML) : `@admin_required`, `@advisor_required`, `@client_required` dans `decorators.py`
2. **Permission classes DRF** (API REST) : chaque vue API vérifie le rôle du user extrait du JWT

Si un client tente d'accéder à `/api/admin/users/`, il reçoit `403 Forbidden`.

---

### Q14 — Qu'est-ce que CORS et pourquoi est-il nécessaire ?

**R :** **CORS** (Cross-Origin Resource Sharing) est un mécanisme de sécurité des navigateurs qui bloque les requêtes HTTP entre deux origines différentes (domaines/ports différents). Comme le frontend React tourne sur le port 5173 et le backend Django sur le port 8000, le navigateur bloquerait les requêtes sans configuration CORS. La bibliothèque `django-cors-headers` configure Django pour autoriser les requêtes venant de `http://localhost:5173`.

---

### Q15 — Comment sont envoyés les emails ?

**R :** Django utilise le **protocole SMTP** via la bibliothèque standard `django.core.mail`. La configuration SMTP (serveur, port, identifiants) est dans les variables d'environnement. En développement, on peut utiliser le backend `console` qui affiche l'email dans le terminal au lieu de l'envoyer. Les emails sont envoyés en HTML (templates dans `backend/templates/email/`).

---

### Q16 — Pourquoi utiliser `python-decouple` pour les variables d'environnement ?

**R :** `python-decouple` lit les variables depuis un fichier `.env` et permet de définir des **valeurs par défaut** et des **types** (int, bool). Cela évite de coder en dur les secrets (clé Django, mots de passe DB, credentials SMTP) dans le code source, ce qui serait un risque de sécurité si le code est partagé sur GitHub.

---

### Q17 — Qu'est-ce que l'ORM Django et pourquoi ne pas écrire du SQL directement ?

**R :** L'**ORM** (Object Relational Mapper) de Django traduit les opérations Python en requêtes SQL automatiquement. Au lieu d'écrire `SELECT * FROM accounts_user WHERE role='admin'`, on écrit `User.objects.filter(role='admin')`. Avantages : protection contre les injections SQL, indépendance du moteur de base de données, et code plus lisible et maintenable.

---

### Q18 — Qu'est-ce que drf-spectacular et pourquoi l'utiliser ?

**R :** `drf-spectacular` génère automatiquement une **documentation API interactive** (Swagger UI et ReDoc) à partir du code Django REST Framework. Elle est accessible à `http://localhost:8000/api/docs/` et permet de tester tous les endpoints directement depuis le navigateur sans outil externe comme Postman.

---

## 🤖 Questions sur le Machine Learning

### Q19 — Comment fonctionne l'algorithme K-Means ?

**R :** K-Means est un algorithme de **clustering non supervisé** qui regroupe des données en `k` groupes (clusters) homogènes. Dans BankReco, `k=6` segments sont définis. L'algorithme :
1. Initialise aléatoirement 6 centroïdes
2. Assigne chaque client au centroïde le plus proche (distance euclidienne)
3. Recalcule les centroïdes comme la moyenne de chaque cluster
4. Répète jusqu'à convergence

Le résultat : chaque client appartient à un segment (ex: "jeune actif à revenus modestes", "retraité avec patrimoine", etc.).

---

### Q20 — Qu'est-ce que la similarité cosinus et comment est-elle utilisée ici ?

**R :** La **similarité cosinus** mesure l'angle entre deux vecteurs dans un espace multi-dimensionnel. Sa valeur est entre 0 (totalement différents) et 1 (parfaitement alignés). Dans BankReco :
- Le profil client est représenté comme un vecteur : `[revenus, épargne, risque, durée_souhaitée, ...]`
- Chaque produit bancaire est aussi représenté comme un vecteur : `[risque_produit, durée_min, taux, ...]`
- La similarité cosinus entre ces deux vecteurs donne le **score de recommandation**
- Les produits avec les scores les plus élevés sont recommandés en premier

---

### Q21 — Pourquoi normaliser les données avant K-Means ?

**R :** Sans normalisation, les variables avec de grandes valeurs numériques (ex: revenus en DT) domineraient le calcul de distance par rapport aux variables de petite échelle (ex: nb d'enfants entre 0 et 5). La normalisation (StandardScaler) ramène toutes les variables à la même échelle (moyenne=0, écart-type=1), rendant la comparaison équitable.

---

### Q22 — Comment le système décide du nombre de clusters k=6 ?

**R :** Le choix de k=6 est basé sur la **méthode du coude** (Elbow Method) : on trace l'inertie (somme des distances aux centroïdes) pour différentes valeurs de k. La valeur où la courbe forme un "coude" indique le nombre optimal de clusters. Pour un portefeuille bancaire typique, 6 segments correspond aux profils standards : conservateur, modéré, dynamique, retraité, entrepreneur, étudiant.

---

## ⚛️ Questions sur le Frontend React

### Q23 — Pourquoi utiliser TypeScript au lieu de JavaScript ?

**R :** TypeScript ajoute un **typage statique** à JavaScript. Cela permet :
- De détecter les erreurs à la compilation (avant l'exécution)
- D'avoir l'autocomplétion dans VS Code
- De documenter implicitement les types de données (ex: `user: { role: 'admin' | 'advisor' | 'client' }`)
- De rendre le code plus maintenable dans un projet multi-fichiers

---

### Q24 — C'est quoi Zustand et pourquoi l'utiliser à la place de Redux ?

**R :** **Zustand** est une bibliothèque de gestion d'état React très légère (environ 1kb). Redux est plus puissant mais nécessite beaucoup de code boilerplate (actions, reducers, store). Zustand simplifie cela avec une API minimaliste. Dans BankReco, Zustand gère deux stores :
- `authStore` : token JWT, infos utilisateur, état de connexion
- `themeStore` : thème dark/light

La persistance dans `localStorage` est gérée avec `persist()` de Zustand.

---

### Q25 — Comment fonctionne la protection des routes React ?

**R :** Un composant `RequireRole` enveloppe les routes protégées. Il lit le rôle de l'utilisateur depuis `authStore`, et si le rôle ne correspond pas, redirige vers la page de connexion. C'est un pattern standard en React Router appelé "Protected Routes" ou "Route Guards".

---

### Q26 — C'est quoi Vite et pourquoi l'utiliser à la place de Create React App ?

**R :** **Vite** est un outil de build moderne basé sur ES Modules natifs du navigateur. Contrairement à Webpack (utilisé par Create React App), Vite ne bundle pas l'ensemble du code au démarrage — il charge les modules à la demande. Résultat : démarrage du serveur de développement quasi-instantané et hot-reload (rechargement à chaud) extrêmement rapide.

---

### Q27 — Pourquoi React Hook Form + Zod pour les formulaires ?

**R :** 
- **React Hook Form** gère les formulaires de manière performante en évitant les re-renders inutiles (utilise des refs au lieu de state)
- **Zod** définit un schéma de validation typé (TypeScript) qui s'intègre directement avec React Hook Form via `zodResolver`
- L'erreur de validation s'affiche automatiquement sous le champ concerné

**Exemple :** `z.string().email('Email invalide').min(1, 'Email requis')` génère la validation ET le type TypeScript en une seule définition.

---

### Q28 — Comment fonctionne l'internationalisation FR/EN ?

**R :** `react-i18next` est configuré avec deux fichiers de traduction (`fr.json` et `en.json`). Dans chaque composant, on utilise `const { t } = useTranslation()` puis `t('clé.de.traduction')`. La langue active est stockée dans `localStorage`. Le changement de langue est instantané (sans rechargement de page) grâce au système réactif de React.

---

### Q29 — Comment fonctionne le mode sombre ?

**R :** TailwindCSS en mode `class` surveille la présence de la classe `dark` sur l'élément `<html>`. Le `themeStore` (Zustand) stocke l'état `isDark` et sa méthode `toggle()` ajoute/retire cette classe. Chaque couleur Tailwind a une variante `dark:`, par exemple `bg-white dark:bg-gray-900`. L'état persiste dans `localStorage`.

---

### Q30 — C'est quoi un intercepteur Axios ?

**R :** Un **intercepteur** est une fonction qui s'exécute automatiquement avant chaque requête HTTP (ou après chaque réponse). Dans BankReco, l'intercepteur de **requête** ajoute automatiquement le header `Authorization: Bearer <token>` à toutes les requêtes API, sans avoir à le faire manuellement à chaque appel. Il y a aussi un intercepteur de **réponse** qui gère le refresh automatique du token si une requête retourne `401 Unauthorized`.

---

### Q31 — Comment React Router gère-t-il la navigation entre pages ?

**R :** React Router est un **client-side router** : il modifie l'URL dans le navigateur sans rechargement de page. Toutes les routes sont définies dans `main.tsx`. Quand l'URL change, React Router monte/démonte les composants correspondants. Les redirections programmatiques utilisent le hook `useNavigate()` (ex: `navigate('/admin/dashboard')` après connexion).

---

## 🎨 Questions sur le Design

### Q32 — Pourquoi TailwindCSS plutôt que Bootstrap ou du CSS classique ?

**R :** TailwindCSS est un framework **utilitaire** : au lieu de composants prédéfinis (comme Bootstrap), il offre des classes de bas niveau (`flex`, `p-4`, `text-red-500`...). Avantages : pas de CSS inutile (purge automatique), personnalisation totale, pas de conflits de styles, et développement plus rapide. La cohérence visuelle BH Bank (rouge `#C8102E`, bleu `#1a2035`, or `#C9A24B`) est définie dans `tailwind.config.js`.

---

### Q33 — Pourquoi Framer Motion pour les animations ?

**R :** **Framer Motion** permet de déclarer les animations directement dans le JSX avec des propriétés comme `initial`, `animate`, `exit`. Cela simplifie les transitions entre pages, les apparitions de modales, et les animations de chargement sans écrire de CSS complexe ou de keyframes manuels.

---

## 🔒 Questions sur la sécurité

### Q34 — Quels mécanismes de sécurité sont en place ?

**R :**

| Mécanisme | Implémentation |
|---|---|
| Mots de passe hashés | PBKDF2 via Django (automatique) |
| Tokens JWT signés | HMAC-SHA256 |
| Protection brute-force | Verrouillage 15min après 5 échecs |
| Expiry token temporaire | Refus de connexion après 24h |
| CORS restrictif | Seul `localhost:5173` autorisé |
| Variables d'environnement | Secrets jamais dans le code source |
| Tokens usage unique | PasswordResetToken marqué `used_at` |
| Contrôle d'accès par rôle | Chaque endpoint vérifie le rôle |

---

### Q35 — Comment le JWT garantit-il que les données ne sont pas falsifiées ?

**R :** Le JWT est signé avec une **clé secrète** (`SECRET_KEY` Django) via HMAC-SHA256. La signature couvre le header ET le payload. Si quelqu'un modifie le payload (ex: change son rôle de `client` à `admin`), la signature ne correspondra plus et le serveur rejettera le token avec `401 Invalid token`. Le payload n'est pas chiffré (encodé en base64) mais il est inviolable.

---

### Q36 — Les mots de passe temporaires sont-ils sécurisés ?

**R :** Oui. Ils sont générés avec `secrets.choice()` (cryptographiquement sûr, contrairement à `random`), contiennent obligatoirement une majuscule, un chiffre et un caractère spécial, sont hashés avant stockage en DB, et expirent après 24 heures. Après utilisation (changement de mot de passe), `temp_password_expires_at` est remis à `null`.

---

## 🚀 Questions sur le déploiement

### Q37 — Comment déployer BankReco en production ?

**R :**
1. **Base de données** : Passer de SQLite à PostgreSQL (`USE_POSTGRESQL=True`)
2. **Serveur** : Gunicorn (WSGI) derrière Nginx
3. **Frontend** : `npm run build` → fichiers statiques servis par Nginx
4. **HTTPS** : Certificat SSL (Let's Encrypt)
5. **Variables d'environnement** : `.env` de production avec `DEBUG=False`
6. **Migrations** : `python manage.py migrate` sur le serveur

---

### Q38 — Pourquoi utiliser SQLite en développement si c'est PostgreSQL en production ?

**R :** SQLite est un fichier local, aucune installation requise, parfait pour développer rapidement. Django ORM abstrait complètement la différence entre SQLite et PostgreSQL — le même code Python fonctionne avec les deux. En production, PostgreSQL est nécessaire pour ses performances, sa robustesse aux accès concurrents, et ses fonctionnalités avancées.

---

## 📊 Questions sur les fonctionnalités

### Q39 — Comment le client obtient ses recommandations ?

**R :**
1. Le client complète le **questionnaire financier** (wizard 4 étapes)
2. Les données sont envoyées au backend via `POST /api/recommendations/generate/`
3. Le backend passe le profil dans le pipeline ML :
   - K-Means → détermine le segment du client
   - Similarité cosinus → calcule le score de chaque produit actif
4. Les N meilleurs produits sont sauvegardés en DB comme `Recommendation`
5. Le client voit ses recommandations dans le dashboard, triées par score

---

### Q40 — Que se passe-t-il quand un client accepte/refuse une recommandation ?

**R :** Le client envoie `POST /api/recommendations/{id}/feedback/` avec `{ statut: 'accepted'|'rejected', comment: '...' }`. Le backend met à jour le champ `statut` et `feedback_comment` de la recommandation. Cette information est visible par le conseiller dans `AdvisorClientDetail`. Elle peut aussi être utilisée pour affiner le modèle ML (amélioration continue).

---

### Q41 — Comment le journal d'audit fonctionne-t-il ?

**R :** Chaque action sensible d'un administrateur (créer un utilisateur, le supprimer, changer son rôle, activer/désactiver un produit) crée automatiquement un enregistrement `AuditLog` avec : l'admin qui a agi, l'action effectuée, la cible, le timestamp. Cela permet de tracer toute l'activité admin et d'identifier les actions malveillantes ou accidentelles.

---

### Q42 — Qu'est-ce que le champ `must_change_password` et quand est-il utilisé ?

**R :** `must_change_password = True` est défini dans deux cas :
1. Quand un **admin crée un utilisateur** (le mot de passe est temporaire)
2. Quand un utilisateur utilise la fonctionnalité **"Mot de passe oublié"**

Lors de la connexion, si ce flag est `True`, le frontend redirige automatiquement vers `/change-password` avant tout accès. Après changement réussi, le flag revient à `False`.

---

## 🔧 Questions sur les fonctionnalités manquantes

### Q43 — Quelles fonctionnalités importantes manquent encore ?

**R :** Les 17 fonctionnalités manquantes identifiées sont :
- **Admin** : Export CSV/Excel, auto-refresh dashboard, filtres date/admin dans l'audit, actions en lot, historique connexions IP
- **Advisor** : Notes CRM, alertes profils incomplets, recommandation manuelle, rapport PDF client
- **Client** : Comparateur produits, simulateur financier, fiche produit PDF, radar chart profil
- **Global** : Emails sur feedback recommandation, 2FA/OTP, PWA

---

### Q44 — Pourquoi ne pas avoir implémenté le 2FA ?

**R :** Le 2FA nécessite une librairie supplémentaire (`pyotp`), un nouveau champ dans le modèle `User` (`otp_secret`), deux nouveaux endpoints API, et une page frontend dédiée. Dans le cadre du PFE, il a été priorisé de livrer les fonctionnalités métier principales et le moteur ML. Le 2FA est identifié comme amélioration future.

---

### Q45 — Pourquoi ne pas avoir utilisé une seule base de code (monorepo) ?

**R :** La séparation frontend/backend offre une **meilleure maintenabilité** : les équipes front et back peuvent travailler indépendamment, déployer séparément, et utiliser des technologies adaptées à chaque couche. Le backend Django peut aussi exposer ses APIs à d'autres clients (application mobile, outils internes) sans modification.

---

## 🧪 Questions sur les tests

### Q46 — Y a-t-il des tests unitaires ou d'intégration ?

**R :** Le projet dispose de la structure pour les tests Django (`manage.py test`) mais les tests n'ont pas été écrits dans le cadre du PFE (manque de temps). Une amélioration future serait d'écrire des tests unitaires pour les vues API, les serializers, et le pipeline ML, ainsi que des tests d'intégration avec `pytest-django`.

---

### Q47 — Comment tester manuellement les APIs ?

**R :** Trois options :
1. **Swagger UI** : `http://localhost:8000/api/docs/` — interface graphique, bouton "Authorize" pour le JWT
2. **Postman** : Créer une collection avec les endpoints, ajouter `Authorization: Bearer <token>`
3. **curl** : `curl -H "Authorization: Bearer <token>" http://localhost:8000/api/products/`

---

## 📚 Questions sur les choix techniques

### Q48 — Pourquoi K-Means et pas un autre algorithme ML ?

**R :** K-Means a été choisi pour sa **simplicité, rapidité d'exécution et interprétabilité**. Les alternatives comme DBSCAN (pas besoin de spécifier k) ou les réseaux de neurones auraient été surdimensionnées pour ce contexte. K-Means produit des clusters clairs et interprétables (chaque segment a un centroïde avec des caractéristiques moyennes explicables).

---

### Q49 — Pourquoi la similarité cosinus et pas la distance euclidienne pour le scoring ?

**R :** La **distance euclidienne** est sensible à la magnitude des vecteurs. Si un produit a des montants en milliers de DT et un profil client a des revenus en centaines, la distance serait biaisée. La **similarité cosinus** ne mesure que l'**angle** entre les vecteurs (la direction, pas la magnitude), ce qui est plus pertinent pour mesurer la compatibilité entre un profil et un produit.

---

### Q50 — Quelles améliorations futur feraient-vous sur le modèle ML ?

**R :**
- **Apprentissage par renforcement** : utiliser les feedbacks (accepté/refusé) pour ré-entraîner le modèle
- **Filtrage collaboratif** : recommander des produits appréciés par des clients similaires
- **Modèle supervisé** : si on dispose de données historiques d'achats, utiliser Random Forest ou XGBoost
- **Explainabilité** : expliquer au client *pourquoi* un produit est recommandé (SHAP values)
- **A/B testing** : comparer différents algorithmes de scoring

---

*FAQ générée le 2026-06-06 · BankReco PFE · BH Bank Tunisie*
