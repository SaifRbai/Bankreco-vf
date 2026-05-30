import json
import os
import datetime
from .recommendation import RecommendationEngine
from .business_rules import SEGMENT_PRODUCT_AFFINITY

def save_artifacts():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    artifacts_dir = os.path.join(base_dir, 'ml', 'models', 'recommendation_artifacts')
    os.makedirs(artifacts_dir, exist_ok=True)

    engine = RecommendationEngine()

    # 1. business_rules_snapshot.json
    with open(os.path.join(artifacts_dir, 'business_rules_snapshot.json'), 'w', encoding='utf-8') as f:
        json.dump({
            "affinity_map": SEGMENT_PRODUCT_AFFINITY,
            "version": "1.0.0",
            "date": str(datetime.date.today())
        }, f, indent=4)

    # 2. scoring_config.json
    with open(os.path.join(artifacts_dir, 'scoring_config.json'), 'w', encoding='utf-8') as f:
        json.dump({
            "weights": {"cosine": 0.6, "segment": 0.4},
            "dimensions": 10,
            "clip_range": [0, 1]
        }, f, indent=4)

    # 3. engine_metadata.json
    with open(os.path.join(artifacts_dir, 'engine_metadata.json'), 'w', encoding='utf-8') as f:
        json.dump({
            "version": "1.0.0",
            "trained_on": "2026-04-28", # Phase 3 date
            "n_products": len(engine.products),
            "n_segments": 6,
            "top_n": engine.top_n
        }, f, indent=4)

    print("✓ Artefacts sauvegardés dans ml/models/recommendation_artifacts/")

if __name__ == '__main__':
    save_artifacts()
