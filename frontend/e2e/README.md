# Tests E2E — Playwright

## Prérequis

```bash
# Installation (déjà faite si le projet a été récupéré avec npm install)
npm install -D @playwright/test
npx playwright install chromium
```

> **Note** : si l'installation `chromium-headless-shell` échoue (souci réseau),
> utilisez `npm run test:e2e:headed` qui passe par le Chromium plein (déjà installé).
> Pour relancer juste le headless shell : `npx playwright install chromium-headless-shell`.

## Données nécessaires

Les tests utilisent les comptes générés par la commande `seed_demo` côté backend :

```bash
python manage.py seed_demo --reset
```

Comptes utilisés par les tests :
- Admin : `admin@bankreco.dz` / `Admin@2026!`
- Client : `mehdi@demo.bankreco.dz` / `Demo@2026!`
- Conseiller : `imen@bankreco.dz` / `Demo@2026!`

## Lancer les tests

```bash
# Avant : démarrer backend (port 8000) et frontend (port 5173) dans 2 terminaux séparés
# Terminal 1
python manage.py runserver

# Terminal 2
cd frontend && npm run dev

# Terminal 3 (les tests)
cd frontend
npm run test:e2e            # headless
npm run test:e2e:headed     # avec navigateur visible
npm run test:e2e:ui         # mode interactif Playwright
```

Le rapport HTML est généré dans `playwright-report/`.

## Scénarios couverts

`auth.spec.ts` :
1. Affichage du formulaire de login
2. Refus d'identifiants invalides (message d'erreur)
3. Login client → redirection `/client/dashboard`
4. Login admin → redirection `/admin/dashboard`
5. Login conseiller → redirection `/advisor/portfolio`
6. Dashboard client : rechargement sans erreur 5xx

## À ajouter (prochains scénarios)

- Soumission complète du questionnaire 4 étapes → vérifier que les recommandations apparaissent
- Feedback (accepter/refuser) sur une recommandation
- CRUD produits côté admin
- Assignation d'un conseiller à un client
- Reset password (request → email → confirm)
