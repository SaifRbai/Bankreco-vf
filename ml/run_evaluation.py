"""Standalone evaluation script — generates recommendation_evaluation.json"""
import json
import sys
import os
import time
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml.pipeline.recommendation import RecommendationEngine
from ml.pipeline.business_rules import SEGMENT_PRODUCT_AFFINITY


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base, 'ml', 'data', 'processed', 'clients_ml_ready.csv')
    out_path = os.path.join(base, 'ml', 'models', 'recommendation_evaluation.json')

    clients_df = pd.read_csv(csv_path)
    engine = RecommendationEngine()

    results = []
    start = time.time()

    for _, row in clients_df.iterrows():
        c = row.to_dict()
        for col in ('projets', 'produits_detenus', 'priorites'):
            if col in c and isinstance(c[col], str):
                try:
                    c[col] = json.loads(c[col].replace("'", '"'))
                except Exception:
                    c[col] = []

        recos = engine.recommend(c)
        if not recos:
            continue

        res = {
            'client_id': c.get('id'),
            'segment_id': recos[0]['segment_id'],
            'segment_label': recos[0]['segment_label'],
        }
        for i, r in enumerate(recos):
            res[f'top{i+1}_id'] = r['product_id']
            res[f'top{i+1}_score'] = r['score']
            res[f'top{i+1}_type'] = r['product_type']
        results.append(res)

    elapsed = time.time() - start
    df = pd.DataFrame(results)

    all_reco_ids = []
    for i in range(1, 6):
        col = f'top{i}_id'
        if col in df.columns:
            all_reco_ids.extend(df[col].dropna().tolist())
    coverage_pct = len(set(all_reco_ids)) / 20.0 * 100

    avg_top1 = float(df['top1_score'].mean()) if 'top1_score' in df.columns else 0.0

    diversities = []
    for _, row in df.iterrows():
        types = set()
        for i in range(1, 6):
            col = f'top{i}_type'
            if col in df.columns and pd.notna(row.get(col)):
                types.add(row[col])
        diversities.append(len(types))
    avg_diversity = float(sum(diversities) / len(diversities)) if diversities else 0.0

    def precision_at_5(row):
        seg_id = row['segment_id']
        affinity = set(SEGMENT_PRODUCT_AFFINITY.get(seg_id, []))
        if not affinity:
            return 0.0
        recos = []
        for i in range(1, 6):
            col = f'top{i}_id'
            if col in df.columns and pd.notna(row.get(col)):
                recos.append(int(row[col]))
        if not recos:
            return 0.0
        return len(set(recos) & affinity) / 5.0

    df['precision_at_5'] = df.apply(precision_at_5, axis=1)
    avg_precision = float(df['precision_at_5'].mean())

    avg_latency_ms = (elapsed / len(clients_df)) * 1000

    baseline = 5.0 / 20.0
    improvement_pct = (avg_precision - baseline) / baseline * 100 if baseline > 0 else 0

    report = {
        'n_clients_evaluated': int(len(clients_df)),
        'coverage_pct': round(coverage_pct, 2),
        'avg_top1_score': round(avg_top1, 4),
        'avg_diversity_top5': round(avg_diversity, 2),
        'precision_at_5': round(avg_precision, 4),
        'baseline_precision_at_5': round(baseline, 4),
        'improvement_pct': round(improvement_pct, 2),
        'avg_response_time_ms': round(avg_latency_ms, 2),
        'global_ok': bool(coverage_pct >= 80 and avg_top1 >= 0.6 and avg_precision >= 0.6 and avg_latency_ms < 100),
    }

    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4, ensure_ascii=False)

    print('=' * 60)
    print('RAPPORT D\'EVALUATION PHASE 4')
    print('=' * 60)
    for k, v in report.items():
        print(f'  {k:30s} : {v}')
    print('=' * 60)
    print(f'Rapport exporte : {out_path}')


if __name__ == '__main__':
    main()
