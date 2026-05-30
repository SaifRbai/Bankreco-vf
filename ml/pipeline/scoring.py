import numpy as np
import json
import os

class ProductScorer:
    """
    Implémente le scoring de pertinence d'un produit pour un client par similarité cosinus.
    """

    def __init__(self):
        # FEATURES_VECTOR (10 dimensions) :
        # [age_normalisé, revenus_normalisé, capacite_epargne_norm, taux_epargne,
        #  score_credit_norm, risk_score, employed_flag, self_employed_flag,
        #  senior_flag, jeune_flag]
        pass

    def encode_client(self, client_dict):
        """
        Construit le vecteur client à partir du dict.
        """
        age = client_dict.get('age', 0)
        revenus_net = client_dict.get('revenus_net', 0)
        capacite_epargne = client_dict.get('capacite_epargne', 0)
        taux_epargne = client_dict.get('taux_epargne', 0)
        score_credit = client_dict.get('score_credit', 0)
        tolerance_risque = client_dict.get('tolerance_risque', 'medium')
        situation_pro = client_dict.get('situation_pro', 'unemployed')

        age_norm = age / 80
        revenus_norm = min(revenus_net / 200000, 1.0)
        cap_epargne_norm = min(capacite_epargne / 50000, 1.0)
        score_credit_norm = score_credit / 1000
        
        risk_map = {'low': 0.2, 'medium': 0.5, 'high': 0.9}
        risk_score = risk_map.get(tolerance_risque, 0.5)

        employed_flag = 1.0 if situation_pro == 'employed' else 0.0
        self_employed_flag = 1.0 if situation_pro == 'self_employed' else 0.0
        senior_flag = 1.0 if age >= 55 else 0.0
        jeune_flag = 1.0 if age <= 30 else 0.0

        return np.array([
            age_norm, revenus_norm, cap_epargne_norm, taux_epargne,
            score_credit_norm, risk_score, employed_flag, self_employed_flag,
            senior_flag, jeune_flag
        ], dtype=float)

    def encode_product(self, product_dict):
        """
        Construit le vecteur "cible idéale" du produit en parsant product_dict["cible_profil"].
        """
        cible_profil = product_dict.get('cible_profil', '')
        if isinstance(cible_profil, str):
            tags = [t.strip() for t in cible_profil.replace(',', ' ').split() if t.strip()]
        else:
            tags = cible_profil

        # Valeurs par défaut (neutre = 0.5)
        vec = np.full(10, 0.5)

        # Mapping spécifique selon les tags
        for tag in tags:
            # Age
            if tag == 'age_18_25': vec[0] = 0.27; vec[9] = 1.0
            elif tag == 'age_25_55': vec[0] = 0.5
            elif tag == 'age_30_55': vec[0] = 0.55
            elif tag == 'age_25_50': vec[0] = 0.45
            elif tag == 'age_35_60': vec[0] = 0.6
            elif tag == 'age_55_plus': vec[0] = 0.75; vec[8] = 1.0
            
            # Revenus
            elif tag == 'revenus_high': vec[1] = 0.6
            elif tag == 'revenus_very_high': vec[1] = 0.85
            elif tag == 'revenus_medium': vec[1] = 0.4
            
            # Risque
            elif tag == 'risk_low': vec[5] = 0.2
            elif tag == 'risk_medium': vec[5] = 0.5
            elif tag == 'risk_high': vec[5] = 0.9
            
            # Situation Pro
            elif tag == 'employed': vec[6] = 1.0
            elif tag == 'self_employed': vec[7] = 1.0
            elif tag == 'senior': vec[0] = 0.75; vec[8] = 1.0
            elif tag == 'student': vec[9] = 1.0
            
            # Epargne
            elif tag == 'capacite_epargne_high': vec[2] = 0.6

        return vec

    def cosine_similarity(self, vec_a, vec_b):
        """
        Implémentation : dot(a, b) / (norm(a) * norm(b))
        """
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return np.dot(vec_a, vec_b) / (norm_a * norm_b)

    def compute_score(self, client_dict, product_dict, segment_match=False):
        """
        Combine cosinus similarity et bonus de segment.
        """
        vec_client = self.encode_client(client_dict)
        vec_product = self.encode_product(product_dict)
        
        cos_sim = self.cosine_similarity(vec_client, vec_product)
        segment_bonus = 1.0 if segment_match else 0.5
        
        # score = 0.6 × cosinus + 0.4 × match_segment
        score = 0.6 * cos_sim + 0.4 * segment_bonus
        
        return round(float(np.clip(score, 0, 1)), 4)

    def score_all_products(self, client_dict, eligible_products, segment_id, affinity_map):
        """
        Pour chaque produit éligible, calcule le score et trie.
        """
        results = []
        affinity_ids = affinity_map.get(segment_id, [])
        
        for product in eligible_products:
            p_id = product.get('id') or product.get('pk')
            segment_match = p_id in affinity_ids
            
            score = self.compute_score(client_dict, product, segment_match)
            
            results.append({
                "product_id": p_id,
                "product": product,
                "score": score,
                "segment_match": segment_match
            })
            
        # Tri par score décroissant
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

if __name__ == '__main__':
    # Tests de validation
    client_test = {
        "age": 28, 
        "revenus_net": 85000, 
        "capacite_epargne": 18000,
        "taux_epargne": 0.21,
        "score_credit": 650,
        "tolerance_risque": "medium", 
        "situation_pro": "employed",
        "situation_familiale": "single", 
        "projets": ["achat_immobilier"],
        "produits_detenus": []
    }

    scorer = ProductScorer()
    
    # Simulation chargement fixtures
    fixtures_path = os.path.join('projet', 'bankreco', 'apps', 'products', 'fixtures', 'products_initial.json')
    if os.path.exists(fixtures_path):
        with open(fixtures_path, 'r', encoding='utf-8') as f:
            raw_products = json.load(f)
        
        products = []
        for p in raw_products:
            p_flat = p['fields'].copy()
            p_flat['id'] = p['pk']
            products.append(p_flat)

        from business_rules import SEGMENT_PRODUCT_AFFINITY, get_eligible_products
        
        segment_id = 1 # Jeune Actif Ambitieux
        eligible = get_eligible_products(client_test, products, segment_id)
        
        scored = scorer.score_all_products(client_test, eligible, segment_id, SEGMENT_PRODUCT_AFFINITY)
        
        print(f"Top produits pour client de {client_test['age']} ans (Segment {segment_id}):")
        for item in scored:
            print(f"- [{item['score']}] {item['product']['nom']} (Match segment: {item['segment_match']})")
    else:
        print(f"Erreur: Fixture introuvable à {fixtures_path}")
