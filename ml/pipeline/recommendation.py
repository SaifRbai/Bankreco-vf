import json
import os
import random
import numpy as np
from .preprocessing import PreprocessingPipeline
from .segmentation import SegmentationPipeline
from .business_rules import get_eligible_products, SEGMENT_PRODUCT_AFFINITY
from .scoring import ProductScorer

class RecommendationEngine:
    """
    Intègre segmentation + filtrage + scoring + ranking + justification.
    """

    JUSTIFICATION_TEMPLATES = {
        "epargne": [
            "Ce produit d'épargne est adapté à votre profil {segment} grâce à {raison}.",
            "Pour sécuriser votre capital, ce {produit} offre {avantage}."
        ],
        "credit": [
            "Avec votre situation {situation_pro} et des revenus de {revenus} DZD, ce crédit est accessible.",
            "Ce financement répond à votre projet {projet} avec un taux attractif."
        ],
        "investissement": [
            "Votre tolérance au risque {risque} vous permet d'envisager ce placement.",
            "À {age} ans, avec une capacité d'épargne de {epargne} DZD, ce produit dynamique est cohérent."
        ],
        "retraite": [
            "À {age} ans, anticiper la retraite est judicieux. Ce produit propose {avantage}.",
            "Pour compléter votre future pension, ce plan offre {avantage}."
        ],
        "assurance": [
            "Votre situation familiale ({situation_fam}) justifie une protection adaptée.",
            "Cette assurance protège votre famille en cas d'imprévu, important pour le segment {segment}."
        ]
    }

    def __init__(self,
                 kmeans_path='ml/models/kmeans_model.pkl',
                 scaler_path='ml/models/scaler.pkl',
                 products_path='backend/apps/products/fixtures/products_initial.json',
                 top_n=5):

        # Chemins relatifs a la racine du projet (yacine_VFinal/)
        # __file__ = ml/pipeline/recommendation.py -> trois dirnames remontent a la racine
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        full_kmeans_path = os.path.join(base_dir, kmeans_path)
        full_scaler_path = os.path.join(base_dir, scaler_path)
        full_products_path = os.path.join(base_dir, products_path)

        self.segmentation = SegmentationPipeline.load(full_kmeans_path)
        self.preprocessing = PreprocessingPipeline.load(full_scaler_path)
        
        with open(full_products_path, 'r', encoding='utf-8') as f:
            raw_products = json.load(f)
        
        # Aplatir le format Django fixtures et filtrer les produits actifs
        self.products = []
        for p in raw_products:
            fields = p['fields']
            if fields.get('is_active', True):
                p_flat = fields.copy()
                p_flat['id'] = p['pk']
                self.products.append(p_flat)
        
        self.scorer = ProductScorer()
        self.top_n = top_n

    def recommend(self, client_dict):
        """
        Pipeline complet de recommandation.
        """
        # 1. Segmentation
        segment = self.segmentation.assign_segment_to_client(client_dict)
        
        # 2. Filtrage
        eligible = get_eligible_products(client_dict, self.products, segment["cluster_id"])
        
        # 3. Fallback si vide
        if not eligible:
            eligible = [p for p in self.products if 'all_ages' in p.get('cible_profil', '') or 'risk_low' in p.get('cible_profil', '')][:3]
        
        # 4. Scoring
        scored = self.scorer.score_all_products(client_dict, eligible, segment["cluster_id"], SEGMENT_PRODUCT_AFFINITY)
        
        # 5. Ranking
        top = scored[:self.top_n]
        
        # 6. Justification
        results = []
        for i, item in enumerate(top):
            p = item['product']
            justification = self.generate_justification(client_dict, p, segment['label'], item['score'])
            results.append({
                "product_id": item['product_id'],
                "product_name": p['nom'],
                "product_type": p['type'],
                "score": item['score'],
                "segment_label": segment['label'],
                "segment_id": segment['cluster_id'],
                "justification": justification,
                "rank": i + 1
            })
            
        return results

    def _pick_template(self, product_type, client_dict, product_dict, segment_label):
        """
        Choisit et remplit un template de justification.
        """
        templates = self.JUSTIFICATION_TEMPLATES.get(product_type, ["Produit adapté à votre profil."])
        
        # Reproductibilité par produit
        random.seed(product_dict.get('id', 0))
        template = random.choice(templates)
        
        # Remplissage des placeholders
        # {segment}, {raison}, {produit}, {avantage}, {situation_pro}, {revenus}, {projet}, {risque}, {age}, {epargne}, {situation_fam}
        
        # Détermination d'une raison/avantage par défaut si non spécifié
        avantage = "une gestion simplifiée"
        if product_type == 'epargne': avantage = "un taux garanti"
        elif product_type == 'credit': avantage = "un remboursement flexible"
        elif product_type == 'investissement': avantage = "un potentiel de rendement"
        elif product_type == 'retraite': avantage = "une sérénité future"
        elif product_type == 'assurance': avantage = "une protection optimale"

        raison = "la pertinence de nos critères"
        if product_dict.get('id') == 1: raison = "sa grande liquidité" # Livret A
        
        projets = client_dict.get('projets', [])
        projet_str = projets[0] if projets else "votre avenir"
        
        filled = template.format(
            segment=segment_label,
            raison=raison,
            produit=product_dict.get('nom', 'produit'),
            avantage=avantage,
            situation_pro=client_dict.get('situation_pro', 'stable'),
            revenus=client_dict.get('revenus_net', 0),
            projet=projet_str,
            risque=client_dict.get('tolerance_risque', 'modérée'),
            age=client_dict.get('age', 30),
            epargne=client_dict.get('capacite_epargne', 0),
            situation_fam=client_dict.get('situation_familiale', 'célibataire')
        )
        return filled

    def generate_justification(self, client_dict, product_dict, segment_label, score) -> str:
        """
        Génère un texte explicatif complet.
        """
        p_type = product_dict.get('type', 'epargne')
        
        # Phrase 1 & 2 via template
        main_text = self._pick_template(p_type, client_dict, product_dict, segment_label)
        
        # Phrase 3 : Score
        score_text = f"Pertinence évaluée à {int(score * 100)}%."
        
        return f"{main_text} {score_text}"

    def recommend_for_db(self, client_dict, client_id) -> list[dict]:
        """
        Format prêt pour bulk_create Django.
        """
        recos = self.recommend(client_dict)
        db_recos = []
        for r in recos:
            db_recos.append({
                "client_id": client_id,
                "product_id": r['product_id'],
                "score_relevance": r['score'],
                "justification": r['justification'],
                "statut": "pending"
            })
        return db_recos

    def save(self, path='ml/models/recommendation_engine_config.json'):
        """
        Sauvegarde la config en JSON.
        """
        config = {
            "version": "1.0.0",
            "top_n": self.top_n,
            "last_updated": "2026-05-05",
            "features_dimension": 10
        }
        
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        full_path = os.path.join(base_dir, path)
        
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4)
        print(f"Config sauvegardée à {path}")

if __name__ == '__main__':
    # Tests de validation
    engine = RecommendationEngine()
    
    clients_test = [
        {
            "name": "Jeune Actif",
            "data": {
                "age": 28, "revenus_net": 95000, "capacite_epargne": 18000,
                "taux_epargne": 0.19, "ratio_charges": 0.35, "score_credit": 580,
                "nb_enfants": 0, "nb_produits_detenus": 1, "nb_projets": 1,
                "tolerance_risque": "medium", "situation_pro": "employed", 
                "situation_familiale": "single",
                "projets": ["achat_immobilier"], "produits_detenus": []
            }
        },
        {
            "name": "Famille",
            "data": {
                "age": 42, "revenus_net": 75000, "capacite_epargne": 8000,
                "taux_epargne": 0.10, "ratio_charges": 0.6, "score_credit": 620,
                "nb_enfants": 2, "nb_produits_detenus": 3, "nb_projets": 2,
                "tolerance_risque": "low", "situation_pro": "employed", 
                "situation_familiale": "married",
                "projets": ["education_enfants"], "produits_detenus": ["livret_a"]
            }
        },
        {
            "name": "Senior",
            "data": {
                "age": 64, "revenus_net": 60000, "capacite_epargne": 15000,
                "taux_epargne": 0.25, "ratio_charges": 0.4, "score_credit": 720,
                "nb_enfants": 0, "nb_produits_detenus": 4, "nb_projets": 1,
                "tolerance_risque": "low", "situation_pro": "retired", 
                "situation_familiale": "married",
                "projets": ["epargne_retraite"], "produits_detenus": ["livret_a", "pel"]
            }
        }
    ]

    for c in clients_test:
        print(f"\n==== Recommandations pour {c['name']} ====")
        recos = engine.recommend(c['data'])
        for r in recos:
            print(f"[{r['rank']}] {r['product_name']} (Score: {r['score']})")
            print(f"    Justification: {r['justification']}")
            
    engine.save()
