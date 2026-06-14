"""
Credit offers ML training script.
Builds a RandomForest classifier from (company, offer) application history.

Usage:
    python ml/credits/train_model.py
"""

import os
import sys
import json
import logging

# ── Django bootstrap ──────────────────────────────────────────────────────────
_BACKEND = os.path.join(os.path.dirname(__file__), '..', '..', 'backend')
if _BACKEND not in sys.path:
    sys.path.insert(0, os.path.abspath(_BACKEND))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankreco.settings.dev')
import django
django.setup()
# ─────────────────────────────────────────────────────────────────────────────

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
import joblib

from apps.credits.models import CreditOffer, CreditApplication
from apps.accounts.models import Client

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
log = logging.getLogger('ml.credits.train')

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'credit_rf_model.pkl')
ENCODERS_PATH = os.path.join(MODEL_DIR, 'credit_encoders.pkl')
LAST_RETRAIN_PATH = os.path.join(MODEL_DIR, 'last_retrain.json')

FEATURE_COLS = [
    'sector_id_enc', 'primary_need_enc',
    'company_age_years', 'annual_revenue_norm', 'employee_count_norm',
    'target_need_enc',
    'min_amount_norm', 'max_amount_norm',
    'interest_rate', 'min_duration_months', 'max_duration_months',
    'sector_match', 'need_match', 'revenue_in_range', 'age_eligible',
]


def _build_dataset():
    clients = list(Client.objects.filter(sector__isnull=False))
    offers = list(CreditOffer.objects.prefetch_related('sectors').all())
    applications = CreditApplication.objects.values('company_id', 'offer_id')
    applied_pairs = {(a['company_id'], a['offer_id']) for a in applications}

    rows = []
    for client in clients:
        for offer in offers:
            offer_sector_ids = set(offer.sectors.values_list('id', flat=True))
            sector_match = int(client.sector_id is not None and client.sector_id in offer_sector_ids)
            need_match = int(bool(client.primary_need) and client.primary_need == offer.target_need)
            revenue = float(client.annual_revenue or 0)
            age = client.company_age_years or 0
            revenue_in_range = int(revenue >= float(offer.min_amount))
            age_eligible = int(age >= offer.min_company_age_years)

            rows.append({
                'sector_id_raw': client.sector_id or 0,
                'primary_need_raw': client.primary_need or 'none',
                'company_age_years': float(age),
                'annual_revenue': revenue,
                'employee_count': float(client.employee_count or 0),
                'target_need_raw': offer.target_need,
                'min_amount': float(offer.min_amount),
                'max_amount': float(offer.max_amount),
                'interest_rate': float(offer.interest_rate),
                'min_duration_months': float(offer.min_duration_months),
                'max_duration_months': float(offer.max_duration_months),
                'sector_match': sector_match,
                'need_match': need_match,
                'revenue_in_range': revenue_in_range,
                'age_eligible': age_eligible,
                'label': int((client.id, offer.id) in applied_pairs),
            })

    return pd.DataFrame(rows)


def _fit_encoders(df):
    sector_le = LabelEncoder().fit(df['sector_id_raw'].astype(str))
    need_le = LabelEncoder().fit(df['primary_need_raw'])
    target_need_le = LabelEncoder().fit(df['target_need_raw'])

    scaler = MinMaxScaler()
    scaler.fit(df[['annual_revenue', 'employee_count', 'min_amount', 'max_amount']])

    return {
        'sector_le': sector_le,
        'need_le': need_le,
        'target_need_le': target_need_le,
        'scaler': scaler,
    }


def _apply_encoders(df, encoders):
    out = df.copy()

    def _safe_transform(le, values):
        known = set(le.classes_)
        mapped = [v if v in known else le.classes_[0] for v in values]
        return le.transform(mapped)

    out['sector_id_enc'] = _safe_transform(encoders['sector_le'], df['sector_id_raw'].astype(str))
    out['primary_need_enc'] = _safe_transform(encoders['need_le'], df['primary_need_raw'])
    out['target_need_enc'] = _safe_transform(encoders['target_need_le'], df['target_need_raw'])

    scaled = encoders['scaler'].transform(
        out[['annual_revenue', 'employee_count', 'min_amount', 'max_amount']]
    )
    out['annual_revenue_norm'] = scaled[:, 0]
    out['employee_count_norm'] = scaled[:, 1]
    out['min_amount_norm'] = scaled[:, 2]
    out['max_amount_norm'] = scaled[:, 3]

    return out


def train():
    log.info('Building dataset from DB...')
    df = _build_dataset()

    if df.empty or len(df) < 10:
        log.warning('Not enough data to train (< 10 rows). Skipping.')
        return

    n_positive = int(df['label'].sum())
    if n_positive == 0:
        log.warning('No positive labels (0 applications in DB). Skipping.')
        return

    log.info(f'Dataset: {len(df)} rows, {n_positive} positives, {len(df) - n_positive} negatives.')

    encoders = _fit_encoders(df)
    df_enc = _apply_encoders(df, encoders)

    X = df_enc[FEATURE_COLS].values
    y = df_enc['label'].values

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight='balanced',
    )

    # Cross-validation (guard against too few positive samples)
    n_folds = min(5, n_positive)
    if n_folds >= 2:
        cv_scores = cross_val_score(model, X, y, cv=n_folds, scoring='roc_auc')
        log.info(f'Cross-val ROC AUC: {cv_scores.mean():.3f} +/- {cv_scores.std():.3f}')
        acc_scores = cross_val_score(model, X, y, cv=n_folds, scoring='accuracy')
        log.info(f'Cross-val Accuracy: {acc_scores.mean():.3f} +/- {acc_scores.std():.3f}')
    else:
        log.warning('Too few positive samples for cross-validation — skipping CV.')

    # Final fit on all data
    model.fit(X, y)

    # Save
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(encoders, ENCODERS_PATH)

    n_apps = CreditApplication.objects.count()
    with open(LAST_RETRAIN_PATH, 'w') as f:
        json.dump({'n_applications': n_apps}, f)

    log.info(f'Model saved to {MODEL_PATH}')
    log.info(f'Encoders saved to {ENCODERS_PATH}')
    log.info('Training complete.')


if __name__ == '__main__':
    train()
