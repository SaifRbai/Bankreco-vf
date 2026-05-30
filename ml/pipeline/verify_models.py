import os
import joblib
import json
import sys
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

# Chemins
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, 'models')
SCALER_PATH = os.path.join(MODELS_DIR, 'scaler.pkl')
KMEANS_PATH = os.path.join(MODELS_DIR, 'kmeans_model.pkl')
LABELS_PATH = os.path.join(MODELS_DIR, 'segment_labels.json')

# Ajout du chemin pour les imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocessing import PreprocessingPipeline
from segmentation import SegmentationPipeline

def verify():
    print("=== VÉRIFICATION DES MODÈLES PHASE 3 ===\n")
    
    # 1. Vérification des fichiers
    files = [SCALER_PATH, KMEANS_PATH, LABELS_PATH]
    all_exists = True
    for f in files:
        status = "✓" if os.path.exists(f) else "✗"
        print(f"[{status}] {os.path.basename(f)}")
        if not os.path.exists(f): all_exists = False
    
    if not all_exists:
        print("\nERREUR : Certains fichiers sont manquants.")
        return

    # 2. Chargement et inspection
    print("\n--- Inspection des objets ---")
    
    scaler = PreprocessingPipeline.load(SCALER_PATH)
    print(f"Scaler : {type(scaler)}")
    print(f"Features in ({len(scaler.feature_names)}) : {', '.join(scaler.feature_names[:5])}...")
    
    kmeans = joblib.load(KMEANS_PATH)
    print(f"KMeans : n_clusters={kmeans.n_clusters}, inertia={kmeans.inertia_:.2f}")
    print(f"Labels (10 premiers) : {kmeans.labels_[:10]}")
    
    with open(LABELS_PATH, 'r', encoding='utf-8') as f:
        labels_dict = json.load(f)
    print(f"Labels JSON : {len(labels_dict)} segments chargés.")

    # 3. Test End-to-End
    print("\n--- Test End-to-End (Client Fictif) ---")
    client_test = {
        "age": 28,
        "revenus_net": 85000.0,
        "charges_mensuelles": 35000.0,
        "capacite_epargne": 18000.0,
        "taux_epargne": 0.21,
        "ratio_charges": 0.41,
        "score_credit": 520.0,
        "nb_enfants": 0,
        "nb_produits_detenus": 1,
        "nb_projets": 2,
        "situation_familiale": "single",
        "situation_pro": "employed",
        "tolerance_risque": "medium",
        "projets": ["achat_immobilier", "investissement"]
    }
    
    try:
        seg_pipeline = SegmentationPipeline.load()
        result = seg_pipeline.assign_segment_to_client(client_test)
        print(f"Résultat : Cluster {result['cluster_id']} -> {result['label']}")
        print(f"Description : {result['description']}")
        print("\n✓ Modèles Phase 3 validés — prêts pour Phase 4 (Recommandation)")
    except Exception as e:
        print(f"\n✗ ERREUR lors du test E2E : {e}")

if __name__ == '__main__':
    verify()
