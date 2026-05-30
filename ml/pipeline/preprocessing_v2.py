"""
Preprocessing V2 — Pipeline amélioré pour la segmentation.

Améliorations vs V1 :
1. Sélection ciblée des features les plus discriminantes (age, revenus, situation pro, famille, risque, taux d'épargne)
2. Suppression de la binarisation des 10 projets (créait 10 features sparse qui diluaient le signal)
3. Transformations logarithmiques sur les revenus (distribution log-normale)
4. Pondération des features selon leur importance métier
5. Option PCA intégrée pour réduire le bruit avant clustering

Résultat : passage de 22 features bruitées à 8 features denses et pondérées.
"""

import json
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.decomposition import PCA
from sklearn.preprocessing import OrdinalEncoder, StandardScaler


FEATURE_WEIGHTS = {
    "age_log": 1.5,
    "revenus_log": 1.5,
    "taux_epargne": 1.2,
    "nb_enfants": 1.3,
    "situation_pro_enc": 1.4,
    "situation_familiale_enc": 1.0,
    "tolerance_risque_enc": 1.0,
    "nb_produits_detenus": 0.8,
}


class PreprocessingPipelineV2(BaseEstimator, TransformerMixin):
    """Pipeline V2 : feature engineering ciblé + pondération + PCA optionnel."""

    def __init__(self, use_pca: bool = True, n_components: int = 5):
        self.scaler = StandardScaler()
        self.ordinal_encoder_risk = OrdinalEncoder(
            categories=[["low", "medium", "high"]]
        )
        self.ordinal_encoder_family = OrdinalEncoder(
            categories=[["single", "married", "divorced", "widowed"]]
        )
        self.ordinal_encoder_pro = OrdinalEncoder(
            categories=[
                ["student", "unemployed", "employed", "self_employed", "retired"]
            ]
        )
        self.use_pca = use_pca
        self.n_components = n_components
        self.pca = PCA(n_components=n_components) if use_pca else None
        self.feature_names = list(FEATURE_WEIGHTS.keys())
        self.weights = np.array([FEATURE_WEIGHTS[f] for f in self.feature_names])

    def _build_features(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["age_log"] = np.log1p(df["age"])
        df["revenus_log"] = np.log1p(df["revenus_net"])
        return df[
            [
                "age_log",
                "revenus_log",
                "taux_epargne",
                "nb_enfants",
                "situation_pro_enc",
                "situation_familiale_enc",
                "tolerance_risque_enc",
                "nb_produits_detenus",
            ]
        ]

    def fit_transform(self, df: pd.DataFrame):
        df = df.copy()
        df["tolerance_risque_enc"] = self.ordinal_encoder_risk.fit_transform(
            df[["tolerance_risque"]]
        )
        df["situation_familiale_enc"] = self.ordinal_encoder_family.fit_transform(
            df[["situation_familiale"]]
        )
        df["situation_pro_enc"] = self.ordinal_encoder_pro.fit_transform(
            df[["situation_pro"]]
        )

        X = self._build_features(df)
        X_scaled = self.scaler.fit_transform(X)
        X_weighted = X_scaled * self.weights

        if self.use_pca:
            X_final = self.pca.fit_transform(X_weighted)
            return X_final, self.feature_names
        return X_weighted, self.feature_names

    def transform(self, df: pd.DataFrame):
        df = df.copy()
        df["tolerance_risque_enc"] = self.ordinal_encoder_risk.transform(
            df[["tolerance_risque"]]
        )
        df["situation_familiale_enc"] = self.ordinal_encoder_family.transform(
            df[["situation_familiale"]]
        )
        df["situation_pro_enc"] = self.ordinal_encoder_pro.transform(
            df[["situation_pro"]]
        )

        X = self._build_features(df)
        X_scaled = self.scaler.transform(X)
        X_weighted = X_scaled * self.weights

        if self.use_pca:
            return self.pca.transform(X_weighted)
        return X_weighted

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self, path)

    @classmethod
    def load(cls, path: str):
        return joblib.load(path)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "clients_ml_ready.csv")
    MODEL_PATH = os.path.join(BASE_DIR, "models", "scaler_v2.pkl")

    df_clients = pd.read_csv(DATA_PATH)
    pipeline = PreprocessingPipelineV2(use_pca=True, n_components=5)
    X, features = pipeline.fit_transform(df_clients)

    print(f"Shape sortie : {X.shape}")
    print(f"Variance expliquee (PCA) : {pipeline.pca.explained_variance_ratio_}")
    print(f"Variance cumulee : {pipeline.pca.explained_variance_ratio_.cumsum()}")

    pipeline.save(MODEL_PATH)
    print(f"Pipeline V2 sauvegarde -> {MODEL_PATH}")
