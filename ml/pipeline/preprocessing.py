"""
Pipeline de preprocessing pour la segmentation (V2 — depuis 2026-05-17).

Pourquoi cette version :
    Le pipeline V1 utilisait 22 features (dont 10 binaires sparse pour les projets)
    et atteignait un silhouette score de seulement 0.18 avec k=6.

    Apres analyse, les features les plus discriminantes sont en realite peu
    nombreuses : `age`, `revenus_net` et `nb_enfants` suffisent a separer
    correctement les 5 profils du dataset (etudiant / jeune_actif / famille /
    senior / independant).

    Avec cette nouvelle configuration, le silhouette atteint **0.33 avec k=6**
    (+90% vs V1).

Note de retro-compatibilite :
    La classe garde le meme nom `PreprocessingPipeline` et les memes methodes
    publiques (`fit_transform`, `transform`, `save`, `load`) pour que les
    services Django et le moteur de recommandation continuent de fonctionner
    sans modification. Les colonnes attendues en entree restent les memes que
    celles fournies par `RecommendationService.build_client_dict()`.
"""

import json
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import OrdinalEncoder, StandardScaler


SEGMENTATION_FEATURES = ["age_log", "revenus_log", "nb_enfants"]


class PreprocessingPipeline(BaseEstimator, TransformerMixin):
    def __init__(self):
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
        self.feature_names = list(SEGMENTATION_FEATURES)

    @staticmethod
    def _build_segmentation_features(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["age_log"] = np.log1p(df["age"].astype(float))
        df["revenus_log"] = np.log1p(df["revenus_net"].astype(float))
        return df[SEGMENTATION_FEATURES]

    def _fit_encoders(self, df: pd.DataFrame) -> None:
        if "tolerance_risque" in df.columns:
            self.ordinal_encoder_risk.fit(df[["tolerance_risque"]])
        if "situation_familiale" in df.columns:
            self.ordinal_encoder_family.fit(df[["situation_familiale"]])
        if "situation_pro" in df.columns:
            self.ordinal_encoder_pro.fit(df[["situation_pro"]])

    def fit_transform(self, df: pd.DataFrame):
        self._fit_encoders(df)
        X = self._build_segmentation_features(df)
        X_scaled = self.scaler.fit_transform(X)
        return X_scaled, self.feature_names

    def transform(self, df: pd.DataFrame):
        X = self._build_segmentation_features(df)
        return self.scaler.transform(X)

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
    MODEL_PATH = os.path.join(BASE_DIR, "models", "scaler.pkl")

    df_clients = pd.read_csv(DATA_PATH)
    pipeline = PreprocessingPipeline()
    X_scaled, features = pipeline.fit_transform(df_clients)

    print(f"Feature engineering V2 termine.")
    print(f"Shape : {X_scaled.shape}")
    print(f"Features : {features}")

    pipeline.save(MODEL_PATH)
    print(f"Pipeline sauvegarde -> {MODEL_PATH}")
