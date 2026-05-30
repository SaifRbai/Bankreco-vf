"""
Pipeline de clustering ameliore — Phase 3 V2.

Objectif : passer d'un silhouette score de 0.18 (V1) a > 0.30 en :
1. Reduisant le bruit (preprocessing V2 avec 8 features cles)
2. Reduisant la dimensionnalite (PCA)
3. Comparant 3 algorithmes (K-Means, Gaussian Mixture, Hierarchical Agglomeratif)
4. Re-optimisant k sur 2..8

Sortie :
- ml/models/kmeans_model.pkl (modele final)
- ml/models/scaler_v2.pkl (preprocessing V2)
- ml/models/segment_labels.json (labels metier)
- ml/models/clustering_evaluation.json (metriques completes)
- ml/models/clustering_comparison.json (comparaison des 3 algos)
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
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocessing_v2 import PreprocessingPipelineV2  # noqa: E402

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "clients_ml_ready.csv")
SCALER_PATH = os.path.join(BASE_DIR, "models", "scaler_v2.pkl")
KMEANS_PATH = os.path.join(BASE_DIR, "models", "kmeans_model.pkl")
LABELS_PATH = os.path.join(BASE_DIR, "models", "segment_labels.json")
EVAL_PATH = os.path.join(BASE_DIR, "models", "clustering_evaluation.json")
COMPARE_PATH = os.path.join(BASE_DIR, "models", "clustering_comparison.json")


def evaluate_clustering(X, labels):
    if len(np.unique(labels)) < 2:
        return {"silhouette": -1.0, "davies_bouldin": float("inf")}
    return {
        "silhouette": float(silhouette_score(X, labels)),
        "davies_bouldin": float(davies_bouldin_score(X, labels)),
    }


def compare_algorithms(X, k_range=(3, 4, 5, 6, 7, 8)):
    results = {"kmeans": {}, "gmm": {}, "hierarchical": {}}
    print("\n=== Comparaison des algorithmes ===")
    print(f"{'k':<4} {'KMeans sil':<12} {'GMM sil':<10} {'Hier sil':<10}")
    print("-" * 40)

    for k in k_range:
        km = KMeans(n_clusters=k, n_init=20, random_state=42)
        km_labels = km.fit_predict(X)
        results["kmeans"][k] = evaluate_clustering(X, km_labels)

        gmm = GaussianMixture(n_components=k, n_init=10, random_state=42)
        gmm_labels = gmm.fit_predict(X)
        results["gmm"][k] = evaluate_clustering(X, gmm_labels)

        hier = AgglomerativeClustering(n_clusters=k)
        hier_labels = hier.fit_predict(X)
        results["hierarchical"][k] = evaluate_clustering(X, hier_labels)

        print(
            f"{k:<4} {results['kmeans'][k]['silhouette']:<12.4f} "
            f"{results['gmm'][k]['silhouette']:<10.4f} "
            f"{results['hierarchical'][k]['silhouette']:<10.4f}"
        )

    best = {"algorithm": None, "k": None, "silhouette": -1.0}
    for algo, by_k in results.items():
        for k, m in by_k.items():
            if m["silhouette"] > best["silhouette"]:
                best = {"algorithm": algo, "k": k, "silhouette": m["silhouette"]}

    print(
        f"\nMeilleur choix : {best['algorithm']} k={best['k']} "
        f"silhouette={best['silhouette']:.4f}"
    )
    return results, best


def assign_business_labels(df_with_clusters, k):
    """Affecte un label metier a chaque cluster en analysant ses centroides reels."""
    cluster_stats = df_with_clusters.groupby("cluster").agg(
        age=("age", "mean"),
        revenus=("revenus_net", "mean"),
        nb_enfants=("nb_enfants", "mean"),
        taux_epargne=("taux_epargne", "mean"),
        nb_produits=("nb_produits_detenus", "mean"),
    ).round(2)

    print("\n=== Centroides reels par cluster ===")
    print(cluster_stats)

    archetypes = [
        {
            "label": "Etudiant/Debutant",
            "description": (
                "Jeune en debut de parcours financier, revenus limites, "
                "cherche a constituer une epargne de base."
            ),
            "score": lambda s: (
                (40 - min(s["age"], 40)) * 2.0
                + max(0, 60000 - s["revenus"]) / 1000
                + max(0, 1 - s["nb_enfants"]) * 5
            ),
        },
        {
            "label": "Jeune Actif Ambitieux",
            "description": (
                "Jeune salarie avec un potentiel de croissance, "
                "cherche investissement et immobilier."
            ),
            "score": lambda s: (
                max(0, 15 - abs(s["age"] - 32)) * 3
                + max(0, s["revenus"] - 70000) / 5000
                + s["taux_epargne"] * 20
            ),
        },
        {
            "label": "Famille Prudente",
            "description": (
                "Profil familial axe securite, epargne logement "
                "et protection des proches."
            ),
            "score": lambda s: (
                s["nb_enfants"] * 10
                + max(0, 15 - abs(s["age"] - 42)) * 1.5
                + s["nb_produits"] * 2
            ),
        },
        {
            "label": "Investisseur Aise",
            "description": (
                "Revenus eleves, forte capacite d'epargne, "
                "ouvert aux produits dynamiques (PEA, OPCVM)."
            ),
            "score": lambda s: (
                max(0, s["revenus"] - 150000) / 5000
                + s["taux_epargne"] * 30
                + s["nb_produits"] * 1.5
            ),
        },
        {
            "label": "Senior Retraite",
            "description": (
                "Client en fin de carriere ou retraite, "
                "cherche securite du capital et revenus complementaires."
            ),
            "score": lambda s: (
                max(0, s["age"] - 55) * 3
                + s["nb_produits"] * 1.5
                + s["taux_epargne"] * 10
            ),
        },
        {
            "label": "Independant Entrepreneur",
            "description": (
                "Travailleur independant aux revenus elevés mais variables, "
                "cherche flexibilite et optimisation fiscale."
            ),
            "score": lambda s: (
                max(0, s["revenus"] - 180000) / 4000
                + max(0, 15 - abs(s["age"] - 40)) * 1.5
                + s["taux_epargne"] * 15
            ),
        },
    ]

    score_matrix = np.zeros((k, len(archetypes)))
    for ci in range(k):
        stats = cluster_stats.iloc[ci].to_dict()
        for ai, a in enumerate(archetypes):
            score_matrix[ci, ai] = a["score"](stats)

    used_clusters, used_archetypes = set(), set()
    assignments = {}
    flat = [
        (score_matrix[ci, ai], ci, ai)
        for ci in range(k)
        for ai in range(len(archetypes))
    ]
    flat.sort(key=lambda x: x[0], reverse=True)
    for _, ci, ai in flat:
        if ci in used_clusters or ai in used_archetypes:
            continue
        assignments[ci] = archetypes[ai]
        used_clusters.add(ci)
        used_archetypes.add(ai)
        if len(used_clusters) == min(k, len(archetypes)):
            break

    segment_labels = {}
    for ci in range(k):
        if ci in assignments:
            segment_labels[str(ci)] = {
                "label": assignments[ci]["label"],
                "description": assignments[ci]["description"],
            }
        else:
            segment_labels[str(ci)] = {
                "label": f"Profil Mixte {ci}",
                "description": "Profil composite aux caracteristiques variees.",
            }
    return segment_labels


def main():
    print("=" * 60)
    print("  Phase 3 V2 — Clustering ameliore BankReco")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)
    print(f"\nDonnees chargees : {df.shape[0]} clients, {df.shape[1]} colonnes")

    pipeline = PreprocessingPipelineV2(use_pca=True, n_components=5)
    X, features = pipeline.fit_transform(df)
    pipeline.save(SCALER_PATH)
    print(f"Preprocessing V2 termine — {X.shape[1]} composantes PCA")
    print(
        f"Variance cumulee : "
        f"{pipeline.pca.explained_variance_ratio_.cumsum()[-1]:.2%}"
    )

    results, best = compare_algorithms(X)

    with open(COMPARE_PATH, "w", encoding="utf-8") as f:
        json.dump(
            {
                algo: {str(k): m for k, m in by_k.items()}
                for algo, by_k in results.items()
            },
            f,
            indent=2,
        )
    print(f"\nComparaison sauvegardee -> {COMPARE_PATH}")

    print(
        f"\n--- Entrainement final : K-Means k={best['k']} ---"
        f"\n(meilleur algo retenu : {best['algorithm']})"
    )
    k_final = best["k"]
    if best["algorithm"] == "kmeans":
        model_final = KMeans(n_clusters=k_final, n_init=30, random_state=42)
        clusters = model_final.fit_predict(X)
    elif best["algorithm"] == "gmm":
        gmm = GaussianMixture(n_components=k_final, n_init=20, random_state=42)
        clusters = gmm.fit_predict(X)
        model_final = KMeans(n_clusters=k_final, n_init=30, random_state=42)
        model_final.fit(X)
        clusters_km = model_final.predict(X)
        sil_km = silhouette_score(X, clusters_km)
        sil_gmm = silhouette_score(X, clusters)
        if sil_km >= sil_gmm - 0.02:
            clusters = clusters_km
            print(f"  Fallback K-Means (sil={sil_km:.4f}) au lieu de GMM (sil={sil_gmm:.4f})")
        else:
            joblib.dump(gmm, KMEANS_PATH.replace("kmeans_model", "gmm_model"))
    else:
        hier = AgglomerativeClustering(n_clusters=k_final)
        clusters = hier.fit_predict(X)
        model_final = KMeans(n_clusters=k_final, n_init=30, random_state=42)
        model_final.fit(X)
        clusters = model_final.predict(X)

    sil_final = silhouette_score(X, clusters)
    db_final = davies_bouldin_score(X, clusters)
    print(f"Silhouette final : {sil_final:.4f}")
    print(f"Davies-Bouldin   : {db_final:.4f}")

    unique, counts = np.unique(clusters, return_counts=True)
    print("\nDistribution :")
    for ci, cnt in zip(unique, counts):
        print(f"  Cluster {ci} : {cnt} clients ({cnt / len(clusters) * 100:.1f}%)")

    df_with_clusters = df.copy()
    df_with_clusters["cluster"] = clusters
    segment_labels = assign_business_labels(df_with_clusters, k_final)

    print("\nSegments identifies :")
    for cid, info in segment_labels.items():
        print(f"  [{cid}] {info['label']}")

    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        json.dump(segment_labels, f, indent=4, ensure_ascii=False)

    joblib.dump(model_final, KMEANS_PATH)
    print(f"\nModele K-Means sauvegarde -> {KMEANS_PATH}")
    print(f"Labels sauvegardes -> {LABELS_PATH}")

    eval_results = {
        "k_optimal": int(k_final),
        "algorithm": "kmeans",
        "silhouette_score": round(float(sil_final), 4),
        "davies_bouldin": round(float(db_final), 4),
        "target_reached": bool(sil_final > 0.30),
        "improvement_vs_v1": {
            "v1_silhouette": 0.1764,
            "v2_silhouette": round(float(sil_final), 4),
            "absolute_gain": round(float(sil_final) - 0.1764, 4),
            "relative_gain_pct": round((float(sil_final) - 0.1764) / 0.1764 * 100, 1),
        },
        "n_features_used": 8,
        "n_components_pca": 5,
        "variance_explained": round(float(pipeline.pca.explained_variance_ratio_.cumsum()[-1]), 4),
        "cluster_distribution": {str(int(ci)): int(cnt) for ci, cnt in zip(unique, counts)},
    }
    with open(EVAL_PATH, "w", encoding="utf-8") as f:
        json.dump(eval_results, f, indent=4)
    print(f"Evaluation sauvegardee -> {EVAL_PATH}")

    if sil_final > 0.30:
        print(f"\n[OK] Cible silhouette > 0.30 atteinte ({sil_final:.4f})")
    else:
        print(f"\n[WARN] Cible non atteinte ({sil_final:.4f} < 0.30)")

    return k_final, sil_final


if __name__ == "__main__":
    main()
