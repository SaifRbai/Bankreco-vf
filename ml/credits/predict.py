"""
Credit offers ML prediction.
Loaded lazily inside Django views — Django is already configured when called.
"""

import os
import logging
import pandas as pd
import joblib

log = logging.getLogger('ml.credits.predict')

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'credit_rf_model.pkl')
ENCODERS_PATH = os.path.join(MODEL_DIR, 'credit_encoders.pkl')

FEATURE_COLS = [
    'sector_id_enc', 'primary_need_enc',
    'company_age_years', 'annual_revenue_norm', 'employee_count_norm',
    'target_need_enc',
    'min_amount_norm', 'max_amount_norm',
    'interest_rate', 'min_duration_months', 'max_duration_months',
    'sector_match', 'need_match', 'revenue_in_range', 'age_eligible',
]

# Module-level cache so model/encoders are loaded once per worker process
_model = None
_encoders = None


def _load_artifacts():
    global _model, _encoders
    if _model is None:
        _model = joblib.load(MODEL_PATH)
        _encoders = joblib.load(ENCODERS_PATH)
    return _model, _encoders


def _confidence_label(score: float) -> str:
    if score >= 0.80:
        return 'Idéal pour vous'
    if score >= 0.50:
        return 'Recommandé'
    if score >= 0.20:
        return 'Disponible'
    return 'Offre générale'


def _compatibility_reason(score: float) -> str:
    if score >= 0.80:
        return 'Parfait pour votre secteur et votre besoin'
    if score >= 0.55:
        return 'Correspond à votre secteur, besoin partiellement aligné'
    if score >= 0.20:
        return 'Disponible pour votre profil, conditions à vérifier'
    return 'Offre générale, peut convenir selon votre situation'


def _safe_transform(le, values):
    known = set(le.classes_)
    mapped = [v if v in known else le.classes_[0] for v in values]
    return le.transform(mapped)


def _build_feature_rows(company_profile: dict, offers: list, encoders: dict) -> pd.DataFrame:
    sector_id = company_profile.get('sector_id') or 0
    primary_need = company_profile.get('primary_need') or 'none'
    age = float(company_profile.get('company_age_years') or 0)
    revenue = float(company_profile.get('annual_revenue') or 0)
    employee_count = float(company_profile.get('employee_count') or 0)

    rows = []
    for offer in offers:
        offer_sector_ids = set(offer.sectors.values_list('id', flat=True))
        sector_match = int(sector_id != 0 and sector_id in offer_sector_ids)
        need_match = int(bool(primary_need) and primary_need != 'none' and primary_need == offer.target_need)
        revenue_in_range = int(revenue >= float(offer.min_amount))
        age_eligible = int(age >= offer.min_company_age_years)

        rows.append({
            'sector_id_raw': str(sector_id),
            'primary_need_raw': primary_need,
            'company_age_years': age,
            'annual_revenue': revenue,
            'employee_count': employee_count,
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
        })

    df = pd.DataFrame(rows)

    df['sector_id_enc'] = _safe_transform(encoders['sector_le'], df['sector_id_raw'])
    df['primary_need_enc'] = _safe_transform(encoders['need_le'], df['primary_need_raw'])
    df['target_need_enc'] = _safe_transform(encoders['target_need_le'], df['target_need_raw'])

    scaled = encoders['scaler'].transform(
        df[['annual_revenue', 'employee_count', 'min_amount', 'max_amount']]
    )
    df['annual_revenue_norm'] = scaled[:, 0]
    df['employee_count_norm'] = scaled[:, 1]
    df['min_amount_norm'] = scaled[:, 2]
    df['max_amount_norm'] = scaled[:, 3]

    return df


def get_recommended_offers(company_profile: dict, offers: list) -> list:
    """
    Parameters
    ----------
    company_profile : dict
        Keys: sector_id, primary_need, company_age_years, annual_revenue, employee_count
    offers : list
        List of CreditOffer model instances (prefetch_related('sectors') already called)

    Returns
    -------
    list of dicts — serialized offer data enriched with:
        score          (float 0-100, same scale as rule-based for frontend compat)
        ml_score       (float 0-1, raw probability)
        badge_label    (str)
        compatibility_reason (str)
    Sorted descending by ml_score. All offers always included.
    """
    if not offers:
        return []

    model, encoders = _load_artifacts()

    df = _build_feature_rows(company_profile, offers, encoders)
    X = df[FEATURE_COLS].values
    proba = model.predict_proba(X)[:, 1]

    from apps.credits.serializers import CreditOfferSerializer

    results = []
    for offer, raw_score in zip(offers, proba):
        data = CreditOfferSerializer(offer).data
        data['ml_score'] = round(float(raw_score), 4)
        data['score'] = round(float(raw_score) * 100, 1)
        data['badge_label'] = _confidence_label(raw_score)
        data['compatibility_reason'] = _compatibility_reason(raw_score)
        results.append(data)

    results.sort(key=lambda x: x['ml_score'], reverse=True)
    return results


def model_exists() -> bool:
    return os.path.exists(MODEL_PATH) and os.path.exists(ENCODERS_PATH)


def invalidate_cache():
    """Call after retraining so the next request reloads the new model."""
    global _model, _encoders
    _model = None
    _encoders = None
