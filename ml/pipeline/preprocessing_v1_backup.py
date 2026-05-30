import pandas as pd
import numpy as np
import joblib
import json
import os
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, MultiLabelBinarizer
from sklearn.base import BaseEstimator, TransformerMixin

class PreprocessingPipeline(BaseEstimator, TransformerMixin):
    def __init__(self):
        self.scaler = StandardScaler()
        self.ordinal_encoder_risk = OrdinalEncoder(categories=[['low', 'medium', 'high']])
        self.ordinal_encoder_family = OrdinalEncoder(categories=[['single', 'married', 'divorced', 'widowed']])
        self.ordinal_encoder_pro = OrdinalEncoder(categories=[['student', 'unemployed', 'employed', 'self_employed', 'retired']])
        self.mlb_projects = MultiLabelBinarizer(classes=[
            'achat_immobilier', 'renovation_maison', 'achat_vehicule', 'epargne_retraite',
            'education_enfants', 'voyage', 'creation_entreprise', 'remboursement_dettes',
            'constitution_epargne', 'investissement'
        ])
        self.feature_names = []

    def _parse_json_column(self, col):
        if isinstance(col, str):
            try:
                return json.loads(col.replace("'", '"'))
            except:
                return []
        return col if isinstance(col, list) else []

    def fit_transform(self, df):
        df = df.copy()
        
        # Encodage Ordinal
        df['tolerance_risque_enc'] = self.ordinal_encoder_risk.fit_transform(df[['tolerance_risque']])
        df['situation_familiale_enc'] = self.ordinal_encoder_family.fit_transform(df[['situation_familiale']])
        df['situation_pro_enc'] = self.ordinal_encoder_pro.fit_transform(df[['situation_pro']])
        
        # Binarisation des projets (multi-label)
        projects_parsed = df['projets'].apply(self._parse_json_column)
        projects_bin = self.mlb_projects.fit_transform(projects_parsed)
        projects_df = pd.DataFrame(projects_bin, columns=self.mlb_projects.classes_, index=df.index)
        
        # Sélection des features
        base_features = [
            'age', 'revenus_net', 'capacite_epargne', 'taux_epargne', 'ratio_charges',
            'score_credit', 'nb_enfants', 'nb_produits_detenus', 'nb_projets',
            'tolerance_risque_enc', 'situation_familiale_enc', 'situation_pro_enc'
        ]
        
        X = pd.concat([df[base_features], projects_df], axis=1)
        self.feature_names = list(X.columns)
        
        # Scaling
        X_scaled = self.scaler.fit_transform(X)
        return X_scaled, self.feature_names

    def transform(self, df):
        df = df.copy()
        
        # Encodage Ordinal
        df['tolerance_risque_enc'] = self.ordinal_encoder_risk.transform(df[['tolerance_risque']])
        df['situation_familiale_enc'] = self.ordinal_encoder_family.transform(df[['situation_familiale']])
        df['situation_pro_enc'] = self.ordinal_encoder_pro.transform(df[['situation_pro']])
        
        # Binarisation des projets
        projects_parsed = df['projets'].apply(self._parse_json_column)
        projects_bin = self.mlb_projects.transform(projects_parsed)
        projects_df = pd.DataFrame(projects_bin, columns=self.mlb_projects.classes_, index=df.index)
        
        # Sélection des features
        base_features = [
            'age', 'revenus_net', 'capacite_epargne', 'taux_epargne', 'ratio_charges',
            'score_credit', 'nb_enfants', 'nb_produits_detenus', 'nb_projets',
            'tolerance_risque_enc', 'situation_familiale_enc', 'situation_pro_enc'
        ]
        
        X = pd.concat([df[base_features], projects_df], axis=1)
        return self.scaler.transform(X)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self, path)

    @classmethod
    def load(cls, path):
        return joblib.load(path)

if __name__ == '__main__':
    # Chemins
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_PATH = os.path.join(BASE_DIR, 'data', 'processed', 'clients_ml_ready.csv')
    MODEL_PATH = os.path.join(BASE_DIR, 'models', 'scaler.pkl')
    
    # Chargement
    if os.path.exists(DATA_PATH):
        df_clients = pd.read_csv(DATA_PATH)
        pipeline = PreprocessingPipeline()
        X_scaled, features = pipeline.fit_transform(df_clients)
        
        print(f"Feature engineering terminé.")
        print(f"Shape du résultat : {X_scaled.shape}")
        print(f"Features ({len(features)}) : {', '.join(features[:5])}...")
        
        # Sauvegarde
        pipeline.save(MODEL_PATH)
        print(f"Pipeline sauvegardé dans {MODEL_PATH}")
    else:
        print(f"Erreur : Fichier non trouvé à {DATA_PATH}")
