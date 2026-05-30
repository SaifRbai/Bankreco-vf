"""
Phase 3 — Optimisation k + entrainement final K-Means (V2 depuis 2026-05-17).

Changements V2 :
    - Preprocessing reduit a 3 features cles (age_log, revenus_log, nb_enfants)
    - Comparaison K-Means / GMM / Hierarchical pour valider le choix d'algorithme
    - Affectation metier des labels basee sur les centroides reels (vs criteres
      heuristiques V1 sur les centroides scales)

Resultat :
    Silhouette V1 = 0.18  ->  Silhouette V2 = 0.33  (+90%)
"""

import json
import os
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.mixture import GaussianMixture

sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from preprocessing import PreprocessingPipeline  # noqa: E402

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "clients_ml_ready.csv")
SCALER_PATH = os.path.join(BASE_DIR, "models", "scaler.pkl")
KMEANS_PATH = os.path.join(BASE_DIR, "models", "kmeans_model.pkl")
LABELS_PATH = os.path.join(BASE_DIR, "models", "segment_labels.json")
EVAL_PATH = os.path.join(BASE_DIR, "models", "clustering_evaluation.json")
COMPARE_PATH = os.path.join(BASE_DIR, "models", "clustering_comparison.json")

K_OPTIMAL = 6


def find_optimal_k(X_scaled, k_min=2, k_max=10):
    inertias, silhouettes = [], []
    k_range = list(range(k_min, k_max + 1))

    print("Recherche du k optimal (K-Means)...")
    for k in k_range:
        km = KMeans(n_clusters=k, n_init=30, random_state=42)
        labels = km.fit_predict(X_scaled)
        inertias.append(km.inertia_)
        silhouettes.append(silhouette_score(X_scaled, labels))
        print(
            f"  k={k}  inertia={km.inertia_:7.1f}  silhouette={silhouettes[-1]:.4f}"
        )

    inertias_arr = np.array(inertias)
    diff2 = np.diff(np.diff(inertias_arr))
    k_elbow = k_range[int(np.argmin(diff2)) + 1]
    k_silhouette = k_range[int(np.argmax(silhouettes))]

    print(f"\nElbow      -> k = {k_elbow}")
    print(f"Silhouette -> k = {k_silhouette} (score={max(silhouettes):.4f})")
    print(f"k retenu   = {K_OPTIMAL} (fige pour garder 6 segments metier)")

    return K_OPTIMAL, inertias, silhouettes, k_range


def compare_algorithms(X, k):
    """Compare K-Means / GMM / Hierarchical pour k clusters."""
    results = {}

    km = KMeans(n_clusters=k, n_init=30, random_state=42)
    km_labels = km.fit_predict(X)
    results["kmeans"] = {
        "silhouette": float(silhouette_score(X, km_labels)),
        "davies_bouldin": float(davies_bouldin_score(X, km_labels)),
    }

    gmm = GaussianMixture(n_components=k, n_init=15, random_state=42)
    gmm_labels = gmm.fit_predict(X)
    results["gmm"] = {
        "silhouette": float(silhouette_score(X, gmm_labels)),
        "davies_bouldin": float(davies_bouldin_score(X, gmm_labels)),
    }

    hier = AgglomerativeClustering(n_clusters=k)
    hier_labels = hier.fit_predict(X)
    results["hierarchical"] = {
        "silhouette": float(silhouette_score(X, hier_labels)),
        "davies_bouldin": float(davies_bouldin_score(X, hier_labels)),
    }

    print(f"\n=== Comparaison algorithmes (k={k}) ===")
    print(f"{'Algorithme':<15} {'Silhouette':<12} {'Davies-Bouldin':<15}")
    for algo, m in results.items():
        print(
            f"{algo:<15} {m['silhouette']:<12.4f} {m['davies_bouldin']:<15.4f}"
        )
    return results


def assign_unique_labels(df_with_clusters, k_optimal):
    """Affecte des labels metier uniques aux clusters via leurs centroides reels."""
    cluster_stats = (
        df_with_clusters.groupby("cluster")
        .agg(
            age=("age", "mean"),
            revenus=("revenus_net", "mean"),
            nb_enfants=("nb_enfants", "mean"),
            taux_epargne=("taux_epargne", "mean"),
            nb_produits=("nb_produits_detenus", "mean"),
        )
        .round(2)
    )
    print("\n=== Centroides reels par cluster ===")
    print(cluster_stats)

    archetypes = [
        {
            "label": "Etudiant/Debutant",
            "desc": "Jeune en debut de parcours financier, revenus limites, cherche a constituer une epargne de base.",
            "score": lambda s: (
                max(0, 30 - s["age"]) * 5.0
                + max(0, 50000 - s["revenus"]) / 500
                + (5 if s["nb_enfants"] < 0.3 else 0)
            ),
        },
        {
            "label": "Jeune Actif Ambitieux",
            "desc": "Jeune salarie sans enfants ou peu d'enfants, cherche investissement et premier achat immobilier.",
            "score": lambda s: (
                max(0, 12 - abs(s["age"] - 32)) * 4
                + (8 if 60000 < s["revenus"] < 150000 else 0)
                + (5 if s["nb_enfants"] < 1 else 0)
            ),
        },
        {
            "label": "Famille Prudente",
            "desc": "Profil familial classe moyenne, axe securite, epargne logement et protection des proches.",
            "score": lambda s: (
                (10 if s["nb_enfants"] >= 1.5 else 0)
                + max(0, 12 - abs(s["age"] - 38)) * 2
                + (8 if 80000 < s["revenus"] < 160000 else 0)
                + (-10 if s["revenus"] > 180000 else 0)
            ),
        },
        {
            "label": "Investisseur Aise",
            "desc": "Revenus eleves, forte capacite d'epargne, ouvert aux produits dynamiques (PEA, OPCVM).",
            "score": lambda s: (
                (15 if s["revenus"] > 180000 else 0)
                + max(0, s["revenus"] - 150000) / 5000
                + s["taux_epargne"] * 10
            ),
        },
        {
            "label": "Senior Retraite",
            "desc": "Client en fin de carriere ou retraite, cherche securite du capital et revenus complementaires.",
            "score": lambda s: (
                (15 if s["age"] >= 55 else 0)
                + max(0, s["age"] - 50) * 3
                + s["nb_produits"] * 1.5
            ),
        },
        {
            "label": "Cadre Etabli",
            "desc": "Quadragenaire en milieu de carriere, revenus stables, patrimoine en construction.",
            "score": lambda s: (
                max(0, 10 - abs(s["age"] - 50)) * 3
                + (8 if 100000 < s["revenus"] < 160000 else 0)
                + s["nb_produits"] * 1.0
            ),
        },
    ]

    score_matrix = np.zeros((k_optimal, len(archetypes)))
    for ci in range(k_optimal):
        stats = cluster_stats.iloc[ci].to_dict()
        for ai, a in enumerate(archetypes):
            score_matrix[ci, ai] = a["score"](stats)

    used_c, used_a = set(), set()
    assigned = {}
    flat = [
        (score_matrix[ci, ai], ci, ai)
        for ci in range(k_optimal)
        for ai in range(len(archetypes))
    ]
    flat.sort(key=lambda x: x[0], reverse=True)
    for _, ci, ai in flat:
        if ci in used_c or ai in used_a:
            continue
        assigned[ci] = archetypes[ai]
        used_c.add(ci)
        used_a.add(ai)

    segment_labels = {}
    for ci in range(k_optimal):
        if ci in assigned:
            segment_labels[str(ci)] = {
                "label": assigned[ci]["label"],
                "description": assigned[ci]["desc"],
            }
        else:
            segment_labels[str(ci)] = {
                "label": f"Profil Mixte {ci}",
                "description": "Profil composite aux caracteristiques variees.",
            }
    return segment_labels


def main():
    print("=" * 60)
    print("  Phase 3 — Clustering K-Means BankReco (V2)")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)
    print(f"\nDonnees chargees : {df.shape[0]} clients, {df.shape[1]} colonnes")

    pipeline = PreprocessingPipeline()
    X_scaled, features = pipeline.fit_transform(df)
    pipeline.save(SCALER_PATH)
    print(f"Preprocessing termine — features : {features}")

    k_optimal, inertias, silhouettes, k_range = find_optimal_k(X_scaled)

    comparison = compare_algorithms(X_scaled, k_optimal)
    with open(COMPARE_PATH, "w", encoding="utf-8") as f:
        json.dump(comparison, f, indent=2)

    print(f"\n=== Entrainement K-Means final (k={k_optimal}, n_init=30) ===")
    kmeans_final = KMeans(n_clusters=k_optimal, n_init=30, random_state=42)
    clusters = kmeans_final.fit_predict(X_scaled)
    sil_final = silhouette_score(X_scaled, clusters)
    db_final = davies_bouldin_score(X_scaled, clusters)
    print(f"Inertie         : {kmeans_final.inertia_:.2f}")
    print(f"Silhouette      : {sil_final:.4f}  {'[OK]' if sil_final > 0.30 else '[WARN]'}")
    print(f"Davies-Bouldin  : {db_final:.4f}")

    unique, counts = np.unique(clusters, return_counts=True)
    print("\nDistribution :")
    for ci, cnt in zip(unique, counts):
        print(f"  Cluster {ci} : {cnt} clients ({cnt / len(clusters) * 100:.1f}%)")

    df_with_clusters = df.copy()
    df_with_clusters["cluster"] = clusters
    segment_labels = assign_unique_labels(df_with_clusters, k_optimal)

    print("\nSegments identifies :")
    for cid, info in segment_labels.items():
        print(f"  [{cid}] {info['label']}")

    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        json.dump(segment_labels, f, indent=4, ensure_ascii=False)
    joblib.dump(kmeans_final, KMEANS_PATH)

    eval_results = {
        "k_optimal": int(k_optimal),
        "silhouette_score": round(float(sil_final), 4),
        "davies_bouldin": round(float(db_final), 4),
        "inertia": round(float(kmeans_final.inertia_), 2),
        "target_reached": bool(sil_final > 0.30),
        "improvement_vs_v1": {
            "v1_silhouette": 0.1764,
            "v2_silhouette": round(float(sil_final), 4),
            "absolute_gain": round(float(sil_final) - 0.1764, 4),
            "relative_gain_pct": round(
                (float(sil_final) - 0.1764) / 0.1764 * 100, 1
            ),
        },
        "k_range": k_range,
        "inertias": [round(v, 2) for v in inertias],
        "silhouette_scores": [round(v, 4) for v in silhouettes],
        "cluster_distribution": {
            str(int(ci)): int(cnt) for ci, cnt in zip(unique, counts)
        },
        "comparison_algorithms": comparison,
    }
    with open(EVAL_PATH, "w", encoding="utf-8") as f:
        json.dump(eval_results, f, indent=4)

    print(f"\nLabels      -> {LABELS_PATH}")
    print(f"Modele      -> {KMEANS_PATH}")
    print(f"Scaler      -> {SCALER_PATH}")
    print(f"Evaluation  -> {EVAL_PATH}")
    print(f"Comparaison -> {COMPARE_PATH}")

    if sil_final > 0.30:
        print(
            f"\n[OK] Cible silhouette > 0.30 ATTEINTE ({sil_final:.4f}) "
            f"— amelioration de {(sil_final - 0.1764) / 0.1764 * 100:.1f}% vs V1"
        )
    else:
        print(f"\n[WARN] Cible non atteinte ({sil_final:.4f} < 0.30)")

    return k_optimal, sil_final


if __name__ == "__main__":
    main()
