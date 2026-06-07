# BankReco — Tâches Manquantes

---

## Admin

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 1 | Export CSV / Excel | ❌ Manquant | Exporter utilisateurs, produits, recommandations, logs d'audit |
| 2 | Tableau de bord temps réel | ❌ Manquant | Auto-refresh des KPIs (polling ou WebSocket) — seul le refresh manuel existe |
| 3 | Filtres avancés Audit Logs | ⚠️ Incomplet | Filtre par action existe — manque filtre par **date** et par **admin** |
| 4 | Gestion produits par lot | ❌ Manquant | Sélection multiple + activer/désactiver en masse |
| 5 | Historique connexions par user | ⚠️ Incomplet | Dernière connexion existe — manque **tracking IP** et historique par utilisateur |

---

## Advisor (Conseiller)

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 6 | Notes CRM sur les clients | ⚠️ Incomplet | Historique recommandations visible — manque les **notes/commentaires** du conseiller |
| 7 | Alertes profils incomplets | ❌ Manquant | Aucune alerte si un client a un profil < 80% de complétion |
| 8 | Comparaison de segments | ❌ Manquant | Pas de suivi des changements de segment ML d'un client dans le temps |
| 9 | Recommandation manuelle | ❌ Manquant | Le conseiller ne peut pas pousser un produit manuellement (tout est généré par le ML) |
| 10 | Rapport client PDF | ❌ Manquant | Aucune génération de PDF (profil + recommandations) |

---

## Client

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 11 | Comparateur de produits | ❌ Manquant | Sélectionner 2–3 produits et les comparer côte à côte |
| 12 | Simulateur de produit | ❌ Manquant | Calculateur interactif (ex : "je place X DT → je gagne Y en Z mois") |
| 13 | Téléchargement fiche produit PDF | ❌ Manquant | Bouton "Télécharger" dans la page détail produit |
| 14 | Radar chart profil financier | ⚠️ Incomplet | % complétion existe — manque la **visualisation radar** multi-axes (risque, revenus, épargne…) |

---

## Transversal (tous les rôles)

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 15 | Notifications email feedback | ❌ Manquant | Aucun email envoyé quand un client accepte/refuse une recommandation |
| 16 | 2FA / OTP | ❌ Manquant | Pas de double authentification (utile pour admin et advisor) |
| 17 | PWA | ❌ Manquant | Pas de manifest.json ni service worker — l'app n'est pas installable |

---

## Récapitulatif

- ❌ **Manquant** (13 tâches) — fonctionnalité absente du projet
- ⚠️ **Incomplet** (4 tâches) — fonctionnalité partiellement implémentée

## Priorité recommandée (PFE)

1. `[7]`  Alertes profils incomplets — **Facile + très visible**
2. `[15]` Emails feedback recommandation — **Facile + valeur métier**
3. `[12]` Simulateur de produit — **Facile + impact UX**
4. `[14]` Radar chart profil financier — **Facile + visuel pour démo**
5. `[1]`  Export CSV/Excel — **Attendu dans tout SI bancaire**
6. `[6]`  Notes CRM conseiller — **Différencie le produit**
7. `[11]` Comparateur de produits — **Fort impact UX client**
8. `[9]`  Recommandation manuelle — **Fonctionnalité métier clé**
9. `[10]` Rapport PDF client — **Professionnel pour démo**
10. `[3]` Filtres avancés audit — **Complète la feature existante**
