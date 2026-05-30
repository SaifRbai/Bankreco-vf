"""Script de tuning : trouve la meilleure config (PCA / no-PCA, n_components, poids)."""

import os
import sys

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.mixture import GaussianMixture

sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocessing_v2 import PreprocessingPipelineV2  # noqa: E402

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "clients_ml_ready.csv")

df = pd.read_csv(DATA_PATH)
print("Configurations testees :")
print(f"{'Config':<35} {'k=3':<8} {'k=4':<8} {'k=5':<8} {'k=6':<8}")
print("-" * 70)

configs = [
    ("PCA-5 composantes", True, 5),
    ("PCA-6 composantes", True, 6),
    ("PCA-7 composantes", True, 7),
    ("No-PCA (8 features ponderes)", False, 8),
]

best_overall = {"config": None, "k": 0, "silhouette": 0, "algo": None}

for name, use_pca, n_comp in configs:
    pipeline = PreprocessingPipelineV2(use_pca=use_pca, n_components=n_comp)
    X, _ = pipeline.fit_transform(df)

    sils = []
    for k in [3, 4, 5, 6]:
        km = KMeans(n_clusters=k, n_init=30, random_state=42)
        sil_km = silhouette_score(X, km.fit_predict(X))
        gmm = GaussianMixture(n_components=k, n_init=15, random_state=42)
        sil_gmm = silhouette_score(X, gmm.fit_predict(X))
        best_local = max(sil_km, sil_gmm)
        sils.append(best_local)
        algo = "km" if sil_km >= sil_gmm else "gmm"
        if best_local > best_overall["silhouette"]:
            best_overall = {
                "config": name,
                "k": k,
                "silhouette": best_local,
                "algo": algo,
                "use_pca": use_pca,
                "n_components": n_comp,
            }
    print(f"{name:<35} " + " ".join(f"{s:<8.4f}" for s in sils))

print("\n=== Meilleur global ===")
print(f"Config       : {best_overall['config']}")
print(f"Algorithme   : {best_overall['algo']}")
print(f"k            : {best_overall['k']}")
print(f"Silhouette   : {best_overall['silhouette']:.4f}")
