import pandas as pd
import numpy as np
import joblib
import json
import os
import sys
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

# Ajout du chemin pour importer preprocessing
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocessing import PreprocessingPipeline

K_OPTIMAL = 6

class SegmentationPipeline:
    def __init__(self):
        self.kmeans = None
        self.segment_labels = {}

    def fit(self, X_scaled, k=K_OPTIMAL):
        self.kmeans = KMeans(n_clusters=k, n_init=10, random_state=42)
        self.kmeans.fit(X_scaled)
        return self

    def predict(self, X_scaled):
        if self.kmeans is None:
            raise ValueError("Le modèle n'est pas entraîné ou chargé.")
        return self.kmeans.predict(X_scaled)

    def predict_with_label(self, X_scaled):
        cluster_ids = self.predict(X_scaled)
        results = []
        for cid in cluster_ids:
            label_info = self.segment_labels.get(str(cid), {"label": "Inconnu", "description": ""})
            results.append({
                "cluster_id": int(cid),
                "label": label_info["label"],
                "description": label_info["description"]
            })
        return results

    def assign_segment_to_client(self, client_dict):
        # On suppose que client_dict contient tous les champs nécessaires
        df_client = pd.DataFrame([client_dict])
        
        # Charger le preprocessing
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        SCALER_PATH = os.path.join(BASE_DIR, 'models', 'scaler.pkl')
        
        preprocessor = PreprocessingPipeline.load(SCALER_PATH)
        X_scaled = preprocessor.transform(df_client)
        
        res = self.predict_with_label(X_scaled)
        return res[0]

    def evaluate(self, X_scaled):
        if self.kmeans is None:
            raise ValueError("Modèle non disponible.")
        labels = self.kmeans.labels_
        score = silhouette_score(X_scaled, labels)
        return {
            "silhouette_score": float(score),
            "inertia": float(self.kmeans.inertia_),
            "n_clusters": int(self.kmeans.n_clusters)
        }

    def save(self, path=None):
        BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        full_path = path if (path and os.path.isabs(path)) else os.path.join(BASE_DIR, 'models', 'kmeans_model.pkl')
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        joblib.dump(self.kmeans, full_path)
        # Sauvegarde également les labels s'ils sont définis
        if self.segment_labels:
            labels_path = os.path.join(os.path.dirname(full_path), 'segment_labels.json')
            with open(labels_path, 'w', encoding='utf-8') as f:
                json.dump(self.segment_labels, f, indent=4, ensure_ascii=False)

    @classmethod
    def load(cls, path='ml/models/kmeans_model.pkl'):
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        full_path = os.path.join(BASE_DIR, 'models', 'kmeans_model.pkl') if not os.path.isabs(path) else path
        LABELS_PATH = os.path.join(BASE_DIR, 'models', 'segment_labels.json')

        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Modèle non trouvé : {full_path}")
        
        instance = cls()
        instance.kmeans = joblib.load(full_path)
        
        if os.path.exists(LABELS_PATH):
            with open(LABELS_PATH, 'r', encoding='utf-8') as f:
                instance.segment_labels = json.load(f)
        
        return instance

if __name__ == '__main__':
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_PATH = os.path.join(BASE_DIR, 'data', 'processed', 'clients_ml_ready.csv')
    SCALER_PATH = os.path.join(BASE_DIR, 'models', 'scaler.pkl')
    
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        preprocessor = PreprocessingPipeline.load(SCALER_PATH)
        X_scaled, _ = preprocessor.fit_transform(df)
        
        seg_pipeline = SegmentationPipeline()
        # Charger les labels s'ils existent déjà (générés par le notebook/script)
        LABELS_PATH = os.path.join(BASE_DIR, 'models', 'segment_labels.json')
        if os.path.exists(LABELS_PATH):
            with open(LABELS_PATH, 'r', encoding='utf-8') as f:
                seg_pipeline.segment_labels = json.load(f)
        
        seg_pipeline.fit(X_scaled)
        
        stats = seg_pipeline.evaluate(X_scaled)
        print(f"Évaluation : {stats}")
        
        # Test 5 exemples
        test_samples = X_scaled[:5]
        preds = seg_pipeline.predict_with_label(test_samples)
        print("\nExemples de prédictions :")
        for i, p in enumerate(preds):
            print(f"Client {i} -> Cluster {p['cluster_id']} : {p['label']}")
            
        # Sauvegarde
        seg_pipeline.save()
        print(f"\nModèle KMeans sauvegardé dans ml/models/kmeans_model.pkl")
    else:
        print("Erreur : CSV introuvable.")
