import json
import os

# SEGMENT_PRODUCT_AFFINITY (cluster_id -> list[product_id])
# Mise a jour 2026-05-17 apres re-clustering V2 (silhouette 0.18 -> 0.33).
# Mapping cluster_id -> label (cf. ml/models/segment_labels.json) :
# 0 : "Famille Prudente"          (36 ans, 99K, 2.25 enfants)
# 1 : "Etudiant/Debutant"         (22 ans, 26K, 0 enfants)
# 2 : "Jeune Actif Ambitieux"     (33 ans, 102K, 0.47 enfants)
# 3 : "Senior Retraite"           (57 ans, 125K, 3.52 enfants)
# 4 : "Investisseur Aise"         (41 ans, 232K, 2.14 enfants)
# 5 : "Cadre Etabli"              (56 ans, 121K, 1.3 enfants)

SEGMENT_PRODUCT_AFFINITY = {
    0: [1, 2, 7, 8, 17, 16, 18],          # Famille Prudente : epargne, PEL, assurances, credit conso
    1: [6, 15, 1],                        # Etudiant : microcredit etudiant, compte jeune, livret A
    2: [1, 2, 4, 5, 9, 11, 14, 16],       # Jeune Actif : credit immo/auto, PEA, OPCVM, carte premium
    3: [1, 3, 13, 12, 18, 7],             # Senior Retraite : compte remunere, rente viagere, retraite, assurance vie
    4: [9, 10, 11, 14, 19, 20, 4],        # Investisseur Aise : PEA, OPCVM, portefeuille geres, credit pro
    5: [1, 3, 7, 11, 12, 16, 18],         # Cadre Etabli : epargne disciplinee, OPCVM modere, retraite
}

def check_eligibility(client_dict, product_dict):
    """
    Applique les règles HARD (éliminatoires). 
    Retourne (True, []) si éligible, sinon (False, ["raison1", "raison2"]).
    """
    reasons = []
    # Cible profil est une chaîne de caractères séparée par des virgules ou espaces dans les faits
    # mais selon le prompt 4.1, c'est une liste de tags.
    cible_profil = product_dict.get('cible_profil', '')
    if isinstance(cible_profil, str):
        tags = [t.strip() for t in cible_profil.replace(',', ' ').split() if t.strip()]
    else:
        tags = cible_profil

    age = client_dict.get('age', 0)
    revenus_net = client_dict.get('revenus_net', 0)
    capacite_epargne = client_dict.get('capacite_epargne', 0)
    tolerance_risque = client_dict.get('tolerance_risque', 'medium')
    situation_pro = client_dict.get('situation_pro', 'unemployed')
    situation_familiale = client_dict.get('situation_familiale', 'single')
    projets = client_dict.get('projets', [])
    produits_detenus = client_dict.get('produits_detenus', [])

    for tag in tags:
        # Age rules
        if tag.startswith('age_'):
            if tag == 'age_18_25':
                if not (18 <= age <= 25):
                    reasons.append(f"Âge {age} hors tranche 18-25 ans")
            elif tag == 'age_25_55':
                if not (25 <= age <= 55):
                    reasons.append(f"Âge {age} hors tranche 25-55 ans")
            elif tag == 'age_30_55':
                if not (30 <= age <= 55):
                    reasons.append(f"Âge {age} hors tranche 30-55 ans")
            elif tag == 'age_25_50':
                if not (25 <= age <= 50):
                    reasons.append(f"Âge {age} hors tranche 25-50 ans")
            elif tag == 'age_35_60':
                if not (35 <= age <= 60):
                    reasons.append(f"Âge {age} hors tranche 35-60 ans")
            elif tag == 'age_55_plus':
                if age < 55:
                    reasons.append(f"Âge {age} inférieur à 55 ans")
        
        # Risk rules
        elif tag == 'risk_low':
            if tolerance_risque != 'low':
                reasons.append(f"Tolérance au risque '{tolerance_risque}' trop élevée pour un produit 'low'")
        elif tag == 'risk_medium':
            if tolerance_risque not in ['low', 'medium']:
                reasons.append(f"Tolérance au risque '{tolerance_risque}' trop élevée pour un produit 'medium'")
        elif tag == 'risk_high':
            if tolerance_risque != 'high':
                reasons.append(f"Tolérance au risque '{tolerance_risque}' insuffisante pour un produit 'high'")

        # Professional situation rules
        elif tag == 'employed':
            if situation_pro != 'employed':
                reasons.append(f"Situation professionnelle '{situation_pro}' incompatible (requis: employed)")
        elif tag == 'self_employed':
            if situation_pro != 'self_employed':
                reasons.append(f"Situation professionnelle '{situation_pro}' incompatible (requis: self_employed)")
        elif tag == 'student':
            if situation_pro != 'student':
                reasons.append(f"Situation professionnelle '{situation_pro}' incompatible (requis: student)")
        elif tag == 'senior':
            if age < 55:
                reasons.append(f"Âge {age} insuffisant pour profil senior (requis: 55+)")
        
        # Family situation
        elif tag == 'married':
            if situation_familiale != 'married':
                reasons.append(f"Situation familiale '{situation_familiale}' incompatible (requis: married)")

        # Income rules
        elif tag == 'revenus_high':
            if revenus_net <= 80000:
                reasons.append(f"Revenus {revenus_net} insuffisants (requis: > 80000)")
        elif tag == 'revenus_medium':
            if not (40000 <= revenus_net <= 80000):
                reasons.append(f"Revenus {revenus_net} hors tranche [40000, 80000]")
        elif tag == 'revenus_very_high':
            if revenus_net <= 150000:
                reasons.append(f"Revenus {revenus_net} insuffisants (requis: > 150000)")
        elif tag == 'revenus_stables':
            if situation_pro not in ['employed', 'self_employed']:
                reasons.append(f"Revenus jugés instables pour situation '{situation_pro}'")

        # Saving capacity
        elif tag == 'capacite_epargne_high':
            if capacite_epargne <= 15000:
                reasons.append(f"Capacité d'épargne {capacite_epargne} insuffisante (requis: > 15000)")

        # Projects
        elif tag == 'projet_immobilier':
            if 'achat_immobilier' not in projets:
                reasons.append("Projet immobilier absent")
        elif tag == 'projet_retraite':
            if 'epargne_retraite' not in projets:
                reasons.append("Projet retraite absent")
        
        # Ownership
        elif tag == 'proprietaire':
            if 'achat_immobilier' not in produits_detenus: # "proprietaire" -> 'achat_immobilier' in produits_detenus selon prompt
                reasons.append("Non propriétaire d'un bien immobilier")
        
        # All ages
        elif tag == 'all_ages':
            pass

    return (len(reasons) == 0, reasons)

def get_eligible_products(client_dict, all_products, segment_id):
    """
    Filtre all_products par SEGMENT_PRODUCT_AFFINITY[segment_id]
    Puis applique check_eligibility.
    """
    affinity_ids = SEGMENT_PRODUCT_AFFINITY.get(segment_id, [])
    eligible_products = []
    
    for product in all_products:
        p_id = product.get('id') or product.get('pk')
        if p_id in affinity_ids:
            # Si c'est un format fixture Django, les données sont dans 'fields'
            p_data = product.get('fields', product)
            is_eligible, _ = check_eligibility(client_dict, p_data)
            if is_eligible:
                # On s'assure que l'id est présent dans l'objet retourné
                p_copy = p_data.copy()
                p_copy['id'] = p_id
                p_copy['rejection_reasons'] = []
                eligible_products.append(p_copy)
                
    return eligible_products

if __name__ == '__main__':
    # Tests de validation
    client_test = {
        "age": 28, 
        "revenus_net": 85000, 
        "capacite_epargne": 18000,
        "tolerance_risque": "medium", 
        "situation_pro": "employed",
        "situation_familiale": "single", 
        "projets": ["achat_immobilier"],
        "produits_detenus": []
    }

    # Simulation chargement fixtures
    fixtures_path = os.path.join('projet', 'bankreco', 'apps', 'products', 'fixtures', 'products_initial.json')
    if os.path.exists(fixtures_path):
        with open(fixtures_path, 'r', encoding='utf-8') as f:
            raw_products = json.load(f)
        
        # Normalisation pour le test (pk -> id)
        products = []
        for p in raw_products:
            p_flat = p['fields'].copy()
            p_flat['id'] = p['pk']
            products.append(p_flat)

        print(f"Test pour un client de {client_test['age']} ans (Segment 1 supposé)")
        eligible = get_eligible_products(client_test, products, 1)
        
        print(f"Nombre de produits éligibles: {len(eligible)}")
        for p in eligible:
            print(f"- {p['id']}: {p['nom']} ({p['type']})")
    else:
        print(f"Erreur: Fixture introuvable à {fixtures_path}")

    # Tests spécifiques de règles
    print("\nTests spécifiques des règles:")
    
    # Test age_18_25
    p_jeune = {"nom": "Compte Jeune", "cible_profil": "age_18_25"}
    res, reasons = check_eligibility({"age": 20}, p_jeune)
    print(f"Age 20 vs age_18_25: {res} {reasons}")
    res, reasons = check_eligibility({"age": 30}, p_jeune)
    print(f"Age 30 vs age_18_25: {res} {reasons}")

    # Test revenus_high
    p_premium = {"nom": "Carte Premium", "cible_profil": "revenus_high"}
    res, reasons = check_eligibility({"revenus_net": 90000}, p_premium)
    print(f"Revenus 90k vs revenus_high: {res} {reasons}")
    res, reasons = check_eligibility({"revenus_net": 50000}, p_premium)
    print(f"Revenus 50k vs revenus_high: {res} {reasons}")
