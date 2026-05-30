"""
Pipeline ETL complet — Lance les 3 jobs Talend dans l'ordre.
Usage: python talend/run_etl_pipeline.py
"""

import sys
import os

# Ajouter le dossier racine au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml.data.generate_synthetic import generate_dataset, add_noise
from talend.job_data_ingestion.ingestion import run_ingestion
from talend.job_data_cleaning.cleaning import run_cleaning
from talend.job_data_export.export import run_export
import pandas as pd

BASE_DATA = os.path.join(os.path.dirname(__file__), '..', 'ml', 'data')
RAW_DIR = os.path.join(BASE_DATA, 'raw')
PROCESSED_DIR = os.path.join(BASE_DATA, 'processed')


def run_pipeline():
    print("=" * 60)
    print("PIPELINE ETL — BankReco Phase 2")
    print("=" * 60)

    # Étape 0 : Génération des données synthétiques
    print("\n[1/4] Génération des données synthétiques...")
    os.makedirs(RAW_DIR, exist_ok=True)
    df = generate_dataset(n=550)
    df_noisy = add_noise(df, missing_rate=0.03)
    raw_path = os.path.join(RAW_DIR, 'clients_synthetiques.csv')
    df_noisy.to_csv(raw_path, index=False, encoding='utf-8-sig')
    print(f"    OK {len(df_noisy)} clients -> {raw_path}")

    # Étape 1 : Ingestion & validation
    print("\n[2/4] Ingestion & validation du schéma...")
    run_ingestion(raw_path, PROCESSED_DIR)

    # Étape 2 : Nettoyage
    print("\n[3/4] Nettoyage des données...")
    ingested_path = os.path.join(PROCESSED_DIR, 'clients_ingeres.csv')
    cleaned_path  = os.path.join(PROCESSED_DIR, 'clients_nettoyes.csv')
    run_cleaning(ingested_path, cleaned_path)

    # Étape 3 : Export
    print("\n[4/4] Export des données finales...")
    run_export(cleaned_path, PROCESSED_DIR)

    print("\n" + "=" * 60)
    print("ETL TERMINE -- fichiers dans ml/data/processed/")
    print("  - clients_ingeres.csv")
    print("  - clients_rejetes.csv")
    print("  - clients_nettoyes.csv")
    print("  - clients_ml_ready.csv   (utilise par Phase 3 ML)")
    print("  - clients_stats.json")
    print("=" * 60)


if __name__ == '__main__':
    run_pipeline()
