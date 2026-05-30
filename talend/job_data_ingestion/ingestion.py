"""
Talend Job — Ingestion (équivalent Python/pandas)
Lit le CSV brut, valide les colonnes et les types, rejette les lignes invalides.

Équivalent Talend : tFileInputDelimited → tSchemaComplianceCheck → tFileOutputDelimited
Input  : ml/data/raw/clients_synthetiques.csv
Output : ml/data/processed/clients_ingeres.csv
Rejet  : ml/data/processed/clients_rejetes.csv
"""

import pandas as pd
import numpy as np
import os
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger('ingestion')

# ─── Schéma attendu ──────────────────────────────────────────────────────────

SCHEMA = {
    'id':                   'int64',
    'age':                  'int64',
    'date_naissance':       'object',   # string ISO
    'situation_familiale':  'object',
    'situation_pro':        'object',
    'revenus_net':          'float64',
    'nb_enfants':           'int64',
    'charges_mensuelles':   'float64',
    'capacite_epargne':     'float64',
    'tolerance_risque':     'object',
    'score_credit':         'float64',
    'produits_detenus':     'object',
    'projets':              'object',
    'priorites':            'object',
    'profile_type':         'object',
}

VALID_SITUATIONS_FAM  = {'single', 'married', 'divorced', 'widowed'}
VALID_SITUATIONS_PRO  = {'employed', 'self_employed', 'unemployed', 'retired', 'student'}
VALID_TOLERANCES      = {'low', 'medium', 'high'}


def validate_row(row: pd.Series) -> tuple[bool, str]:
    """Valide une ligne. Retourne (is_valid, reason)."""
    if pd.isnull(row.get('id')) or pd.isnull(row.get('revenus_net')):
        return False, "champ obligatoire manquant (id ou revenus_net)"

    if not (18 <= row.get('age', 0) <= 100):
        return False, f"age hors plage: {row.get('age')}"

    if row.get('revenus_net', 0) <= 0:
        return False, f"revenus_net négatif ou nul: {row.get('revenus_net')}"

    if row.get('situation_familiale') not in VALID_SITUATIONS_FAM:
        return False, f"situation_familiale invalide: {row.get('situation_familiale')}"

    if row.get('situation_pro') not in VALID_SITUATIONS_PRO:
        return False, f"situation_pro invalide: {row.get('situation_pro')}"

    if row.get('tolerance_risque') not in VALID_TOLERANCES:
        return False, f"tolerance_risque invalide: {row.get('tolerance_risque')}"

    return True, ""


def run_ingestion(input_path: str, output_dir: str):
    logger.info(f"Lecture du fichier source: {input_path}")
    df = pd.read_csv(input_path, encoding='utf-8-sig')
    total = len(df)
    logger.info(f"Lignes lues: {total}")

    # Vérification colonnes
    missing_cols = set(SCHEMA.keys()) - set(df.columns)
    if missing_cols:
        raise ValueError(f"Colonnes manquantes dans le CSV: {missing_cols}")

    # Cast des types
    for col, dtype in SCHEMA.items():
        if col in df.columns:
            try:
                if dtype == 'int64':
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                elif dtype == 'float64':
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            except Exception:
                pass

    # Validation ligne par ligne
    valid_rows = []
    rejected_rows = []

    for _, row in df.iterrows():
        is_valid, reason = validate_row(row)
        if is_valid:
            valid_rows.append(row)
        else:
            row_copy = row.copy()
            row_copy['rejet_raison'] = reason
            rejected_rows.append(row_copy)

    df_valid    = pd.DataFrame(valid_rows)
    df_rejected = pd.DataFrame(rejected_rows)

    os.makedirs(output_dir, exist_ok=True)
    df_valid.to_csv(os.path.join(output_dir, 'clients_ingeres.csv'), index=False, encoding='utf-8-sig')
    df_rejected.to_csv(os.path.join(output_dir, 'clients_rejetes.csv'), index=False, encoding='utf-8-sig')

    logger.info(f"Lignes valides  : {len(df_valid):>5} ({len(df_valid)/total*100:.1f}%)")
    logger.info(f"Lignes rejetées : {len(df_rejected):>5} ({len(df_rejected)/total*100:.1f}%)")
    logger.info(f"Output → {output_dir}")
    return df_valid


if __name__ == '__main__':
    base = os.path.join(os.path.dirname(__file__), '..', '..', 'ml', 'data')
    run_ingestion(
        input_path=os.path.join(base, 'raw', 'clients_synthetiques.csv'),
        output_dir=os.path.join(base, 'processed'),
    )
