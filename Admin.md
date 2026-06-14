# BankReco — Tâches Manquantes

---

## Admin

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 1 | Export CSV / Excel | ✅ Complet | AdminUsersExportView + URL + bouton "Export CSV" dans UsersListPage.tsx (respecte les filtres actifs) |
| 2 | Tableau de bord temps réel | ✅ Complet | Polling 30 s dans AdminDashboard.tsx (toggle "Temps réel" + heure de dernière MAJ) + cache backend réduit à 30 s |
| 3 | Filtres avancés Audit Logs | ✅ Complet | Filtres par action, date_from, date_to et admin tous implémentés dans AuditLogsPage.tsx |
| 4 | Gestion produits par lot | ❌ Manquant | Sélection multiple + activer/désactiver en masse |
| 5 | Historique connexions par user | ✅ Complet | LoginHistory avec ip_address + AdminUserLoginHistoryView + getUserLoginHistory() dans admin.ts |

---

## Advisor (Conseiller)

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 6 | Notes CRM sur les clients | ✅ Complet | ClientNote model + AdvisorClientNoteListCreateView + UI add/delete dans AdvisorClientDetail.tsx |
| 7 | Alertes profils incomplets | ✅ Complet | completion_pct dans ClientSummarySerializer + badge ⚠️ + KPI "Profils incomplets" dans AdvisorPortfolio.tsx |
| 8 | Comparaison de segments | ✅ Complet | Modèle SegmentHistory + enregistrement auto dans RecommendationService + endpoint segment-history + timeline dans AdvisorClientDetail.tsx |
| 9 | Recommandation manuelle | ✅ Complet | AdvisorManualRecommendationView + URL + section UI dans AdvisorClientDetail.tsx (select produit + justification) |
| 10 | Rapport client PDF | ✅ Complet | Bouton "Télécharger PDF" (window.print) + règles @media print dans globals.css (masque sidebar/nav/boutons) |

---

## Client

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 11 | Comparateur de produits | ✅ Complet | CompareBar sticky + CompareModal côte à côte dans CreditOffersPage.tsx (max 3 offres, bouton +/− sur chaque carte) |
| 12 | Simulateur de produit | ✅ Complet | SimulationPanel dans CreditOffersPage.tsx — sliders montant/durée, calcul mensualités et coût total |
| 13 | Téléchargement fiche produit PDF | ❌ Manquant | Bouton "Télécharger" dans la page détail produit |
| 14 | Radar chart profil financier | ✅ Complet | RadarChart (recharts) dans ProfilePage.tsx — 6 axes : risque, épargne, stabilité, complétion, diversité, projets |

---

## Transversal (tous les rôles)

| # | Tâche | État | Détail |
|---|-------|------|--------|
| 15 | Notifications email feedback | ✅ Complet | send_recommendation_feedback_email() + templates HTML/TXT + hook dans RecommendationFeedbackView (fail_silently) |
| 16 | 2FA / OTP | ❌ Manquant | Pas de double authentification (utile pour admin et advisor) |
| 17 | PWA | ✅ Complet | manifest.webmanifest + sw.js (network-first navigation, cache-first assets, API exclue) + icônes 192/512 + enregistrement en prod dans main.tsx |

---

## Récapitulatif

- ✅ **Complet** (14 tâches) — 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 17
- ❌ **Manquant** (3 tâches) — 4, 13, 16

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
