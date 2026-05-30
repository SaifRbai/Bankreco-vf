import json
import os
import sys

if __package__ is None or __package__ == '':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from ml.pipeline.recommendation import RecommendationEngine
else:
    from .recommendation import RecommendationEngine

def run_verification():
    print("====================================================")
    print("VERIFICATION DU MOTEUR DE RECOMMANDATION (PHASE 4)")
    print("====================================================\n")

    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # 1. Verification des fichiers
    required_files = [
        'ml/models/scaler.pkl',
        'ml/models/kmeans_model.pkl',
        'ml/models/segment_labels.json',
        'ml/models/recommendation_artifacts/engine_metadata.json',
        'ml/models/recommendation_artifacts/business_rules_snapshot.json',
        'ml/models/recommendation_artifacts/scoring_config.json'
    ]
    
    print("1. Vérification des artefacts :")
    all_files_ok = True
    for f_path in required_files:
        full_path = os.path.join(base_dir, f_path)
        status = "✓ OK" if os.path.exists(full_path) else "✗ MANQUANT"
        print(f"  - {f_path} : {status}")
        if not os.path.exists(full_path):
            all_files_ok = False
    
    if not all_files_ok:
        print("\nERREUR : Certains fichiers sont manquants.")
        return

    # 2. Tests End-to-End
    engine = RecommendationEngine()
    
    test_clients = [
        {
            "id": 1, "name": "Jeune Actif",
            "data": {
                "age": 28, "revenus_net": 95000, "charges_mensuelles": 35000,
                "capacite_epargne": 18000, "taux_epargne": 0.19, "ratio_charges": 0.37,
                "score_credit": 580, "nb_enfants": 0, "nb_produits_detenus": 1, "nb_projets": 2,
                "situation_familiale": "single", "situation_pro": "employed",
                "tolerance_risque": "medium", "produits_detenus": [],
                "projets": ["achat_immobilier", "investissement"]
            }
        },
        {
            "id": 2, "name": "Famille",
            "data": {
                "age": 42, "revenus_net": 75000, "charges_mensuelles": 45000,
                "capacite_epargne": 8000, "taux_epargne": 0.10, "ratio_charges": 0.6,
                "score_credit": 620, "nb_enfants": 2, "nb_produits_detenus": 3, "nb_projets": 2,
                "situation_familiale": "married", "situation_pro": "employed",
                "tolerance_risque": "low", "produits_detenus": ["livret_a"],
                "projets": ["education_enfants", "renovation_maison"]
            }
        },
        {
            "id": 3, "name": "Senior",
            "data": {
                "age": 64, "revenus_net": 60000, "charges_mensuelles": 25000,
                "capacite_epargne": 15000, "taux_epargne": 0.25, "ratio_charges": 0.42,
                "score_credit": 720, "nb_enfants": 0, "nb_produits_detenus": 4, "nb_projets": 1,
                "situation_familiale": "married", "situation_pro": "retired",
                "tolerance_risque": "low", "produits_detenus": ["livret_a", "pel"],
                "projets": ["epargne_retraite"]
            }
        },
        {
            "id": 4, "name": "Étudiant",
            "data": {
                "age": 20, "revenus_net": 5000, "charges_mensuelles": 3000,
                "capacite_epargne": 200, "taux_epargne": 0.04, "ratio_charges": 0.6,
                "score_credit": 350, "nb_enfants": 0, "nb_produits_detenus": 0, "nb_projets": 1,
                "situation_familiale": "single", "situation_pro": "student",
                "tolerance_risque": "low", "produits_detenus": [], "projets": []
            }
        }
    ]

    print("\n2. Tests End-to-End :")
    global_pass = True
    
    for client in test_clients:
        print(f"----------------------------------------------------")
        print(f"Client {client['id']} : {client['name']}")
        try:
            recos = engine.recommend(client['data'])
            
            # Validation des résultats
            if not recos:
                print("  ✗ FAIL : Aucune recommandation retournée")
                global_pass = False
                continue
                
            segment_label = recos[0]['segment_label']
            print(f"  Segment : {segment_label}")
            print(f"  Top-5 Recommandations :")
            
            client_pass = True
            for r in recos:
                score_ok = 0 <= r['score'] <= 1
                justif_ok = len(r['justification']) > 0 and "{" not in r['justification']
                
                status = "✓" if score_ok and justif_ok else "✗"
                print(f"    {status} [{r['score']}] {r['product_name']} | {r['justification'][:50]}...")
                
                if not (score_ok and justif_ok):
                    client_pass = False
                    
            if client_pass:
                print(f"  => PASS")
            else:
                print(f"  => FAIL")
                global_pass = False
                
        except Exception as e:
            print(f"  ✗ CRASH : {str(e)}")
            global_pass = False

    print("\n====================================================")
    if global_pass:
        print("✓ Moteur de recommandation Phase 4 validé — prêt pour Phase 5 (API REST)")
    else:
        print("✗ ÉCHEC de la validation du moteur.")
    print("====================================================")

if __name__ == '__main__':
    run_verification()
