"""Tuning final : trouver la meilleure combinaison de features."""

import os
import sys

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import OrdinalEncoder, StandardScaler

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "clients_ml_ready.csv")

df = pd.read_csv(DATA_PATH)

risk_enc = OrdinalEncoder(categories=[["low", "medium", "high"]])
family_enc = OrdinalEncoder(categories=[["single", "married", "divorced", "widowed"]])
pro_enc = OrdinalEncoder(
    categories=[["student", "unemployed", "employed", "self_employed", "retired"]]
)

df["age_log"] = np.log1p(df["age"])
df["revenus_log"] = np.log1p(df["revenus_net"])
df["risque_enc"] = risk_enc.fit_transform(df[["tolerance_risque"]])
df["famille_enc"] = family_enc.fit_transform(df[["situation_familiale"]])
df["pro_enc"] = pro_enc.fit_transform(df[["situation_pro"]])

feature_sets = {
    "3 features (age, revenus, enfants)": ["age_log", "revenus_log", "nb_enfants"],
    "4 features (+ taux_epargne)": ["age_log", "revenus_log", "nb_enfants", "taux_epargne"],
    "4 features (+ pro)": ["age_log", "revenus_log", "nb_enfants", "pro_enc"],
    "5 features (+ pro + risque)": [
        "age_log", "revenus_log", "nb_enfants", "pro_enc", "risque_enc",
    ],
    "6 features": [
        "age_log", "revenus_log", "nb_enfants", "taux_epargne", "pro_enc", "risque_enc",
    ],
}

print(f"{'Configuration':<45} {'k=3':<10} {'k=4':<10} {'k=5':<10} {'k=6':<10}")
print("-" * 90)

results_summary = []
for name, feats in feature_sets.items():
    X = df[feats].values
    X_scaled = StandardScaler().fit_transform(X)
    line_results = []
    for k in [3, 4, 5, 6]:
        km = KMeans(n_clusters=k, n_init=30, random_state=42)
        sil_km = silhouette_score(X_scaled, km.fit_predict(X_scaled))
        gmm = GaussianMixture(n_components=k, n_init=15, random_state=42)
        sil_gmm = silhouette_score(X_scaled, gmm.fit_predict(X_scaled))
        best = max(sil_km, sil_gmm)
        algo = "km" if sil_km >= sil_gmm else "gmm"
        line_results.append((best, algo, k))
    print(
        f"{name:<45} "
        + " ".join(f"{r[0]:<10.4f}" for r in line_results)
    )
    for sil, algo, k in line_results:
        results_summary.append((sil, name, algo, k, feats))

print("\n=== Top 5 configurations ===")
results_summary.sort(reverse=True)
for sil, name, algo, k, feats in results_summary[:5]:
    print(f"  silhouette={sil:.4f}  k={k}  algo={algo}  config='{name}'")
