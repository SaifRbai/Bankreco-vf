"""
Talend Job — Export (équivalent Python/pandas)
Exporte les données nettoyées vers plusieurs formats et prépare l'import Django.

Équivalent Talend : tFileInputDelimited → tMap → tFileOutputDelimited + tMysqlOutput
Input  : ml/data/processed/clients_nettoyes.csv
Output : ml/data/processed/clients_ml_ready.csv  (features pour ML)
         ml/data/processed/clients_stats.json     (statistiques descriptives)
"""

import pandas as pd
import numpy as np
import os
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger('export')

# Features sélectionnées pour le ML (Phase 3)
ML_FEATURES = [
    'id', 'age',
    'revenus_net', 'charges_mensuelles', 'capacite_epargne',
    'taux_epargne', 'ratio_charges', 'score_credit',
    'nb_enfants', 'nb_produits_detenus', 'nb_projets',
    'situation_familiale', 'situation_pro', 'tolerance_risque',
    'produits_detenus', 'projets', 'priorites',
    'profile_type',
]


def export_ml_ready(df: pd.DataFrame, output_path: str):
    """Exporte uniquement les features nécessaires pour le pipeline ML."""
    available = [c for c in ML_FEATURES if c in df.columns]
    df_ml = df[available].copy()
    df_ml.to_csv(output_path, index=False, encoding='utf-8-sig')
    logger.info(f"✓ Dataset ML ({len(df_ml)} lignes, {len(df_ml.columns)} colonnes) → {output_path}")


def export_statistics(df: pd.DataFrame, output_path: str):
    """Génère un fichier JSON de statistiques descriptives."""
    numeric_cols = ['age', 'revenus_net', 'charges_mensuelles', 'capacite_epargne',
                    'score_credit', 'taux_epargne', 'ratio_charges']
    numeric_cols = [c for c in numeric_cols if c in df.columns]

    stats = {
        'total_clients': int(len(df)),
        'generated_at': pd.Timestamp.now().isoformat(),
        'numeric_stats': df[numeric_cols].describe().round(2).to_dict(),
        'distributions': {
            'situation_familiale': df['situation_familiale'].value_counts().to_dict(),
            'situation_pro': df['situation_pro'].value_counts().to_dict(),
            'tolerance_risque': df['tolerance_risque'].value_counts().to_dict(),
            'profile_type': df['profile_type'].value_counts().to_dict() if 'profile_type' in df else {},
        },
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2, default=str)
    logger.info(f"✓ Statistiques → {output_path}")


def run_export(input_path: str, output_dir: str):
    logger.info(f"Lecture: {input_path}")
    df = pd.read_csv(input_path, encoding='utf-8-sig')
    logger.info(f"Lignes reçues: {len(df)}")

    export_ml_ready(df, os.path.join(output_dir, 'clients_ml_ready.csv'))
    export_statistics(df, os.path.join(output_dir, 'clients_stats.json'))

    logger.info("Export terminé.")
    return df


if __name__ == '__main__':
    base = os.path.join(os.path.dirname(__file__), '..', '..', 'ml', 'data')
    run_export(
        input_path=os.path.join(base, 'processed', 'clients_nettoyes.csv'),
        output_dir=os.path.join(base, 'processed'),
    )
