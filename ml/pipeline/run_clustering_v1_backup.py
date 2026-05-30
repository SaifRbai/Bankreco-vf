"""
Phase 3 — Tâches 3.3 & 3.4
Optimisation du k optimal (Elbow + Silhouette) et nommage unique des segments.
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import joblib
import os
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
from preprocessing import PreprocessingPipeline

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH   = os.path.join(BASE_DIR, 'data', 'processed', 'clients_ml_ready.csv')
SCALER_PATH = os.path.join(BASE_DIR, 'models', 'scaler.pkl')
KMEANS_PATH = os.path.join(BASE_DIR, 'models', 'kmeans_model.pkl')
LABELS_PATH = os.path.join(BASE_DIR, 'models', 'segment_labels.json')
EVAL_PATH   = os.path.join(BASE_DIR, 'models', 'clustering_evaluation.json')


def find_optimal_k(X_scaled, k_min=2, k_max=10):
    """Tâche 3.3 — Méthode Elbow + Silhouette pour trouver k optimal."""
    inertias, silhouettes = [], []
    k_range = range(k_min, k_max + 1)

    print("Recherche du k optimal...")
    for k in k_range:
        km = KMeans(n_clusters=k, n_init=15, random_state=42)
        labels = km.fit_predict(X_scaled)
        inertias.append(km.inertia_)
        silhouettes.append(silhouette_score(X_scaled, labels))
        print(f"  k={k}  inertia={km.inertia_:.1f}  silhouette={silhouettes[-1]:.3f}")

    # Elbow : deuxième dérivée de l'inertie
    inertias_arr = np.array(inertias)
    diff1 = np.diff(inertias_arr)
    diff2 = np.diff(diff1)
    k_elbow = list(k_range)[np.argmin(diff2) + 1]

    # Silhouette maximum
    k_silhouette = list(k_range)[np.argmax(silhouettes)]

    # Décision : privilégier la silhouette sauf si très proche d'un autre k
    k_optimal = k_silhouette
    best_sil  = max(silhouettes)

    print(f"\nElbow      → k = {k_elbow}")
    print(f"Silhouette → k = {k_silhouette}  (score={best_sil:.3f})")
    print(f"k retenu   = {k_optimal}")

    return k_optimal, inertias, silhouettes, list(k_range)


def assign_unique_labels(df_centroids, k_optimal):
    """
    Tâche 3.4 — Nommage des segments garantissant des labels UNIQUES.

    Stratégie : on score chaque cluster sur 6 dimensions-clés,
    puis on attribue chaque archétype au cluster qui lui correspond le mieux.
    Chaque archétype n'est attribué qu'une seule fois (affectation par rang).
    """

    ARCHETYPES = {
        "Étudiant/Débutant": {
            "desc": "Jeune en début de parcours financier, revenus limités, cherche à constituer une épargne de base.",
            "criteria": lambda c: (
                -c.get("age", 50) * 0.4
                - c.get("revenus_net", 100000) / 200000 * 0.3
                - c.get("situation_pro_enc", 2) * 0.3
            ),
        },
        "Jeune Actif Ambitieux": {
            "desc": "Jeune salarié avec un potentiel de croissance, cherche investissement et immobilier.",
            "criteria": lambda c: (
                -(abs(c.get("age", 50) - 30)) * 0.35
                + c.get("situation_pro_enc", 0) / 4 * 0.35
                - c.get("revenus_net", 150000) / 400000 * 0.3
            ),
        },
        "Famille Prudente": {
            "desc": "Profil familial axé sécurité, épargne logement et protection des proches.",
            "criteria": lambda c: (
                c.get("nb_enfants", 0) * 0.4
                + c.get("situation_familiale_enc", 0) / 3 * 0.3
                - c.get("tolerance_risque_enc", 1) * 0.3
            ),
        },
        "Épargnant Équilibré": {
            "desc": "Revenu intermédiaire, taux d'épargne régulier, profil modéré cherchant rendement et sécurité.",
            "criteria": lambda c: (
                c.get("taux_epargne", 0) * 0.4
                + (1 - abs(c.get("tolerance_risque_enc", 1) - 1) / 2) * 0.3
                - abs(c.get("revenus_net", 100000) - 120000) / 400000 * 0.3
            ),
        },
        "Investisseur Aisé": {
            "desc": "Revenus élevés, forte capacité d'épargne, ouvert aux produits dynamiques (PEA, OPCVM).",
            "criteria": lambda c: (
                c.get("revenus_net", 0) / 500000 * 0.4
                + c.get("taux_epargne", 0) * 0.3
                + c.get("tolerance_risque_enc", 0) / 2 * 0.3
            ),
        },
        "Senior Retraité": {
            "desc": "Client en fin de carrière ou retraité, cherche sécurité du capital et revenus complémentaires.",
            "criteria": lambda c: (
                c.get("age", 0) / 80 * 0.5
                + c.get("nb_produits_detenus", 0) / 10 * 0.2
                - c.get("tolerance_risque_enc", 1) * 0.3
            ),
        },
    }

    # Score de chaque archétype pour chaque cluster
    archetype_names = list(ARCHETYPES.keys())
    score_matrix = np.zeros((k_optimal, len(archetype_names)))

    for ci in range(k_optimal):
        c = df_centroids.iloc[ci].to_dict()
        for ai, (aname, ainfo) in enumerate(ARCHETYPES.items()):
            score_matrix[ci, ai] = ainfo["criteria"](c)

    # Affectation unique : algorithme glouton sur le score le plus élevé
    assigned_clusters = {}   # archetype -> cluster_id
    assigned_archetypes = set()
    used_clusters = set()

    flat_scores = []
    for ci in range(k_optimal):
        for ai in range(len(archetype_names)):
            flat_scores.append((score_matrix[ci, ai], ci, ai))

    flat_scores.sort(key=lambda x: x[0], reverse=True)

    for score, ci, ai in flat_scores:
        aname = archetype_names[ai]
        if ci not in used_clusters and aname not in assigned_archetypes:
            assigned_clusters[aname] = ci
            assigned_archetypes.add(aname)
            used_clusters.add(ci)
        if len(used_clusters) == min(k_optimal, len(archetype_names)):
            break

    # Clusters restants (si k > nb archétypes) → labels numérotés
    reverse_map = {ci: aname for aname, ci in assigned_clusters.items()}
    segment_labels = {}
    for ci in range(k_optimal):
        if ci in reverse_map:
            aname = reverse_map[ci]
            segment_labels[str(ci)] = {
                "label": aname,
                "description": ARCHETYPES[aname]["desc"]
            }
        else:
            segment_labels[str(ci)] = {
                "label": f"Profil Mixte {ci}",
                "description": "Profil composite aux caractéristiques variées."
            }

    return segment_labels


def main():
    print("=" * 55)
    print("  Phase 3 — Clustering K-Means BankReco")
    print("=" * 55)

    # Chargement données
    df = pd.read_csv(DATA_PATH)
    print(f"\nDonnées chargées : {df.shape[0]} clients, {df.shape[1]} colonnes")

    # Preprocessing (fit + transform)
    pipeline = PreprocessingPipeline()
    X_scaled, features = pipeline.fit_transform(df)
    pipeline.save(SCALER_PATH)
    print(f"Preprocessing terminé — {X_scaled.shape[1]} features")

    # ── Tâche 3.3 : Trouver k optimal ──────────────────────────────
    print("\n── Tâche 3.3 : Optimisation de k ──")
    k_optimal, inertias, silhouettes, k_range = find_optimal_k(X_scaled)

    # ── Entraîner le modèle final ───────────────────────────────────
    print(f"\n── Entraînement KMeans k={k_optimal} ──")
    kmeans_final = KMeans(n_clusters=k_optimal, n_init=20, random_state=42)
    clusters = kmeans_final.fit_predict(X_scaled)
    final_sil = silhouette_score(X_scaled, clusters)
    print(f"Inertie    : {kmeans_final.inertia_:.2f}")
    print(f"Silhouette : {final_sil:.3f}  {'✓ > 0.40' if final_sil > 0.40 else '⚠ < 0.40'}")

    # Distribution
    unique, counts = np.unique(clusters, return_counts=True)
    print("\nDistribution :")
    for ci, cnt in zip(unique, counts):
        print(f"  Cluster {ci} : {cnt} clients ({cnt/len(clusters)*100:.1f}%)")

    # ── Tâche 3.4 : Nommer les segments (labels uniques) ────────────
    print("\n── Tâche 3.4 : Nommage des segments ──")
    features_names = pipeline.feature_names
    centroids_original = pipeline.scaler.inverse_transform(kmeans_final.cluster_centers_)
    df_centroids = pd.DataFrame(centroids_original, columns=features_names)

    segment_labels = assign_unique_labels(df_centroids, k_optimal)

    print("\nSegments identifiés :")
    for cid, info in segment_labels.items():
        print(f"  [{cid}] {info['label']}")

    # Sauvegarde labels
    with open(LABELS_PATH, 'w', encoding='utf-8') as f:
        json.dump(segment_labels, f, indent=4, ensure_ascii=False)
    print(f"\nLabels sauvegardés → {LABELS_PATH}")

    # Sauvegarde modèle KMeans
    os.makedirs(os.path.dirname(KMEANS_PATH), exist_ok=True)
    joblib.dump(kmeans_final, KMEANS_PATH)
    print(f"Modèle KMeans sauvegardé → {KMEANS_PATH}")

    # Sauvegarde résultats évaluation
    eval_results = {
        "k_optimal": k_optimal,
        "silhouette_score": round(final_sil, 4),
        "inertia": round(float(kmeans_final.inertia_), 2),
        "target_reached": bool(final_sil > 0.40),
        "k_range": k_range,
        "inertias": [round(v, 2) for v in inertias],
        "silhouette_scores": [round(v, 4) for v in silhouettes],
        "cluster_distribution": {str(ci): int(cnt) for ci, cnt in zip(unique, counts)},
    }
    with open(EVAL_PATH, 'w', encoding='utf-8') as f:
        json.dump(eval_results, f, indent=4)
    print(f"Résultats évaluation sauvegardés → {EVAL_PATH}")

    print("\n✓ Phase 3 — Run Clustering terminé avec succès.")
    return k_optimal, final_sil


if __name__ == '__main__':
    main()
