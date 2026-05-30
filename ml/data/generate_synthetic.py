"""
Phase 2.1 — Génération de données clients synthétiques
Génère 500+ profils clients bancaires algériens réalistes (CSV)
Output: ml/data/raw/clients_synthetiques.csv
"""

import random
import numpy as np
import pandas as pd
from datetime import datetime, date, timedelta
import json
import os

random.seed(42)
np.random.seed(42)

# ─── Constantes métier ────────────────────────────────────────────────────────

SITUATIONS_FAMILIALES = ['single', 'married', 'divorced', 'widowed']
SITUATIONS_PRO = ['employed', 'self_employed', 'unemployed', 'retired', 'student']
TOLERANCES_RISQUE = ['low', 'medium', 'high']

PRODUITS_DISPONIBLES = [
    'livret_epargne', 'compte_terme', 'plan_epargne_logement',
    'plan_epargne_retraite', 'assurance_vie',
    'credit_immobilier', 'credit_auto', 'credit_consommation',
    'microcredit', 'credit_professionnel',
    'assurance_auto', 'assurance_habitation', 'assurance_sante',
    'sicav_actions', 'sicav_obligataire', 'fonds_placement',
    'compte_titres', 'retraite_complementaire',
]

PROJETS_POSSIBLES = [
    'achat_immobilier', 'renovation_maison', 'achat_vehicule',
    'epargne_retraite', 'education_enfants', 'voyage',
    'creation_entreprise', 'remboursement_dettes',
    'constitution_epargne', 'investissement',
]

PRIORITES_POSSIBLES = [
    'securite_financiere', 'croissance_patrimoine', 'liquidite',
    'reduction_risque', 'revenus_complementaires', 'protection_famille',
]


# ─── Profils types (distributions réalistes) ─────────────────────────────────

def generate_client(client_id: int) -> dict:
    """Génère un profil client cohérent selon un type aléatoire pondéré."""

    # Choisir un type de profil
    profile_type = random.choices(
        ['jeune_actif', 'famille', 'senior', 'etudiant', 'independant'],
        weights=[30, 35, 15, 10, 10],
        k=1
    )[0]

    if profile_type == 'etudiant':
        age = random.randint(18, 26)
        situation_pro = 'student'
        revenus_net = random.randint(15_000, 35_000)
        situation_familiale = random.choices(
            SITUATIONS_FAMILIALES, weights=[85, 10, 3, 2]
        )[0]
        nb_enfants = 0
        tolerance_risque = random.choices(TOLERANCES_RISQUE, weights=[20, 50, 30])[0]
        charges_ratio = random.uniform(0.4, 0.7)
        produits = random.sample(['livret_epargne', 'compte_terme'], k=random.randint(0, 1))
        projets = random.sample(
            ['constitution_epargne', 'voyage', 'achat_vehicule', 'education_enfants'],
            k=random.randint(1, 3)
        )

    elif profile_type == 'jeune_actif':
        age = random.randint(25, 40)
        situation_pro = random.choices(
            ['employed', 'self_employed'], weights=[75, 25]
        )[0]
        revenus_net = random.randint(45_000, 150_000)
        situation_familiale = random.choices(
            SITUATIONS_FAMILIALES, weights=[40, 50, 8, 2]
        )[0]
        nb_enfants = random.choices([0, 1, 2], weights=[40, 35, 25])[0]
        tolerance_risque = random.choices(TOLERANCES_RISQUE, weights=[25, 45, 30])[0]
        charges_ratio = random.uniform(0.35, 0.65)
        produits = random.sample(
            ['livret_epargne', 'credit_auto', 'assurance_auto', 'compte_terme', 'assurance_vie'],
            k=random.randint(1, 3)
        )
        projets = random.sample(
            ['achat_immobilier', 'achat_vehicule', 'constitution_epargne', 'voyage', 'investissement'],
            k=random.randint(1, 3)
        )

    elif profile_type == 'famille':
        age = random.randint(32, 55)
        situation_pro = random.choices(
            ['employed', 'self_employed', 'unemployed'],
            weights=[70, 20, 10]
        )[0]
        revenus_net = random.randint(60_000, 250_000)
        situation_familiale = random.choices(
            SITUATIONS_FAMILIALES, weights=[10, 75, 10, 5]
        )[0]
        nb_enfants = random.choices([1, 2, 3, 4], weights=[25, 40, 25, 10])[0]
        tolerance_risque = random.choices(TOLERANCES_RISQUE, weights=[45, 40, 15])[0]
        charges_ratio = random.uniform(0.5, 0.75)
        produits = random.sample(
            ['credit_immobilier', 'assurance_vie', 'assurance_habitation',
             'plan_epargne_logement', 'credit_consommation', 'livret_epargne'],
            k=random.randint(2, 4)
        )
        projets = random.sample(
            ['achat_immobilier', 'education_enfants', 'renovation_maison',
             'epargne_retraite', 'constitution_epargne'],
            k=random.randint(2, 4)
        )

    elif profile_type == 'senior':
        age = random.randint(52, 72)
        situation_pro = random.choices(
            ['employed', 'retired'], weights=[35, 65]
        )[0]
        revenus_net = random.randint(50_000, 180_000)
        situation_familiale = random.choices(
            SITUATIONS_FAMILIALES, weights=[5, 70, 12, 13]
        )[0]
        nb_enfants = random.choices([0, 1, 2, 3, 4, 5], weights=[15, 15, 30, 25, 10, 5])[0]
        tolerance_risque = random.choices(TOLERANCES_RISQUE, weights=[60, 30, 10])[0]
        charges_ratio = random.uniform(0.3, 0.55)
        produits = random.sample(
            ['plan_epargne_retraite', 'retraite_complementaire', 'assurance_vie',
             'compte_terme', 'livret_epargne', 'assurance_sante'],
            k=random.randint(2, 5)
        )
        projets = random.sample(
            ['epargne_retraite', 'education_enfants', 'constitution_epargne',
             'voyage', 'renovation_maison'],
            k=random.randint(1, 3)
        )

    else:  # independant
        age = random.randint(28, 55)
        situation_pro = 'self_employed'
        revenus_net = random.randint(70_000, 400_000)
        situation_familiale = random.choices(
            SITUATIONS_FAMILIALES, weights=[20, 65, 10, 5]
        )[0]
        nb_enfants = random.choices([0, 1, 2, 3], weights=[25, 30, 30, 15])[0]
        tolerance_risque = random.choices(TOLERANCES_RISQUE, weights=[20, 40, 40])[0]
        charges_ratio = random.uniform(0.3, 0.6)
        produits = random.sample(
            ['credit_professionnel', 'microcredit', 'compte_terme',
             'assurance_vie', 'sicav_actions', 'fonds_placement'],
            k=random.randint(1, 4)
        )
        projets = random.sample(
            ['creation_entreprise', 'investissement', 'achat_immobilier',
             'constitution_epargne', 'achat_vehicule'],
            k=random.randint(1, 3)
        )

    # Calculs dérivés
    charges_mensuelles = round(revenus_net * charges_ratio, 2)
    capacite_epargne = round(max(revenus_net - charges_mensuelles, 0) * random.uniform(0.3, 0.9), 2)

    # Score crédit synthétique (0–1000, simulé)
    score_credit = int(
        300
        + (revenus_net / 500_000) * 200
        + (1 - charges_ratio) * 150
        + random.randint(-80, 80)
    )
    score_credit = max(300, min(900, score_credit))

    # Date de naissance
    naissance = date.today() - timedelta(days=age * 365 + random.randint(0, 364))

    # Priorités financières (3 parmi la liste)
    priorites = random.sample(PRIORITES_POSSIBLES, k=3)

    return {
        'id': client_id,
        'age': age,
        'date_naissance': naissance.isoformat(),
        'situation_familiale': situation_familiale,
        'situation_pro': situation_pro,
        'revenus_net': revenus_net,
        'nb_enfants': nb_enfants,
        'charges_mensuelles': charges_mensuelles,
        'capacite_epargne': capacite_epargne,
        'tolerance_risque': tolerance_risque,
        'score_credit': score_credit,
        'produits_detenus': json.dumps(produits),
        'projets': json.dumps(projets),
        'priorites': json.dumps(priorites),
        'profile_type': profile_type,
    }


def generate_dataset(n: int = 550) -> pd.DataFrame:
    """Génère n clients synthétiques et retourne un DataFrame."""
    clients = [generate_client(i + 1) for i in range(n)]
    return pd.DataFrame(clients)


def add_noise(df: pd.DataFrame, missing_rate: float = 0.03) -> pd.DataFrame:
    """Introduit quelques valeurs manquantes réalistes pour tester le nettoyage ETL."""
    df_noisy = df.copy()
    nullable_cols = ['capacite_epargne', 'score_credit', 'charges_mensuelles']
    for col in nullable_cols:
        mask = np.random.random(len(df_noisy)) < missing_rate
        df_noisy.loc[mask, col] = np.nan

    # Quelques doublons (5 lignes dupliquées)
    duplicates = df_noisy.sample(5, random_state=42)
    df_noisy = pd.concat([df_noisy, duplicates], ignore_index=True)

    return df_noisy


if __name__ == '__main__':
    output_dir = os.path.join(os.path.dirname(__file__), 'raw')
    os.makedirs(output_dir, exist_ok=True)

    print("Génération des données synthétiques...")
    df = generate_dataset(n=550)
    df_noisy = add_noise(df, missing_rate=0.03)

    output_path = os.path.join(output_dir, 'clients_synthetiques.csv')
    df_noisy.to_csv(output_path, index=False, encoding='utf-8-sig')

    print(f"OK {len(df_noisy)} clients generes -> {output_path}")
    print(f"\nDistribution des profils:")
    print(df['profile_type'].value_counts())
    print(f"\nStatistiques revenus (DZD):")
    print(df['revenus_net'].describe().apply(lambda x: f"{x:,.0f}"))
    print(f"\nValeurs manquantes introduites: {df_noisy.isnull().sum().sum()}")
    print(f"Doublons introduits: {df_noisy.duplicated().sum()}")
