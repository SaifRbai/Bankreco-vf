"""
Talend Job — Nettoyage (équivalent Python/pandas)
Supprime doublons, impute valeurs manquantes, normalise les formats.

Équivalent Talend : tFileInputDelimited → tDenormalize → tMap → tAggregateRow → tFileOutputDelimited
Input  : ml/data/processed/clients_ingeres.csv
Output : ml/data/processed/clients_nettoyes.csv
"""

import pandas as pd
import numpy as np
import os
import json
import logging
from sklearn.impute import SimpleImputer

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger('cleaning')


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Supprime les lignes dupliquées (garde la première occurrence)."""
    before = len(df)
    df = df.drop_duplicates(subset=['id'], keep='first')
    df = df.drop_duplicates(
        subset=['age', 'situation_familiale', 'situation_pro', 'revenus_net', 'nb_enfants'],
        keep='first'
    )
    after = len(df)
    logger.info(f"Doublons supprimés: {before - after}")
    return df


def impute_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Impute les valeurs manquantes par médiane (numériques)."""
    numeric_cols = ['revenus_net', 'charges_mensuelles', 'capacite_epargne', 'score_credit']

    missing_before = df[numeric_cols].isnull().sum().sum()

    imputer = SimpleImputer(strategy='median')
    df[numeric_cols] = imputer.fit_transform(df[numeric_cols])

    missing_after = df[numeric_cols].isnull().sum().sum()
    logger.info(f"Valeurs imputées: {missing_before - missing_after}")
    return df


def normalize_formats(df: pd.DataFrame) -> pd.DataFrame:
    """Normalise les formats de texte et recalcule les champs dérivés."""
    # Mise en minuscule des champs catégoriels
    for col in ['situation_familiale', 'situation_pro', 'tolerance_risque']:
        df[col] = df[col].str.strip().str.lower()

    # Recalcul taux_epargne
    df['taux_epargne'] = (df['capacite_epargne'] / df['revenus_net']).round(4)
    df['taux_epargne'] = df['taux_epargne'].clip(0, 1)

    # Recalcul ratio_charges
    df['ratio_charges'] = (df['charges_mensuelles'] / df['revenus_net']).round(4)
    df['ratio_charges'] = df['ratio_charges'].clip(0, 1)

    # Compter le nombre de produits détenus
    def count_json_list(val):
        try:
            return len(json.loads(val)) if pd.notnull(val) else 0
        except Exception:
            return 0

    df['nb_produits_detenus'] = df['produits_detenus'].apply(count_json_list)
    df['nb_projets'] = df['projets'].apply(count_json_list)

    logger.info("Champs dérivés calculés: taux_epargne, ratio_charges, nb_produits_detenus, nb_projets")
    return df


def validate_business_rules(df: pd.DataFrame) -> pd.DataFrame:
    """Applique les règles métier de cohérence."""
    # Charges ne peuvent pas dépasser les revenus
    mask = df['charges_mensuelles'] > df['revenus_net']
    df.loc[mask, 'charges_mensuelles'] = df.loc[mask, 'revenus_net'] * 0.95
    if mask.sum() > 0:
        logger.warning(f"{mask.sum()} lignes avec charges > revenus → corrigé")

    # Capacité d'épargne non négative
    df['capacite_epargne'] = df['capacite_epargne'].clip(lower=0)

    # Score crédit entre 300 et 900
    df['score_credit'] = df['score_credit'].clip(lower=300, upper=900)

    # nb_enfants non négatif
    df['nb_enfants'] = df['nb_enfants'].clip(lower=0)

    return df


def run_cleaning(input_path: str, output_path: str):
    logger.info(f"Lecture: {input_path}")
    df = pd.read_csv(input_path, encoding='utf-8-sig')
    logger.info(f"Lignes entrantes: {len(df)}")

    df = remove_duplicates(df)
    df = impute_missing(df)
    df = normalize_formats(df)
    df = validate_business_rules(df)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    logger.info(f"✓ Lignes propres: {len(df)} → {output_path}")
    return df


if __name__ == '__main__':
    base = os.path.join(os.path.dirname(__file__), '..', '..', 'ml', 'data')
    run_cleaning(
        input_path=os.path.join(base, 'processed', 'clients_ingeres.csv'),
        output_path=os.path.join(base, 'processed', 'clients_nettoyes.csv'),
    )
