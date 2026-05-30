"""
Phase 3 — Tâche 3.7 : Évaluation de la segmentation
Silhouette Score, Davies-Bouldin, distribution + export JSON
"""

import pandas as pd
import numpy as np
import json
import joblib
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
from sklearn.metrics import silhouette_score, silhouette_samples, davies_bouldin_score

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from preprocessing import PreprocessingPipeline
from segmentation import SegmentationPipeline

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABELS_PATH = os.path.join(BASE_DIR, 'models', 'segment_labels.json')
REPORT_PATH = os.path.join(BASE_DIR, 'models', 'evaluation_report.json')
SCALER_PATH = os.path.join(BASE_DIR, 'models', 'scaler.pkl')


def evaluate_segmentation(X_scaled, labels, export_path=None):
    """
    Tâche 3.7 — Évaluation complète de la segmentation.
    Retourne un dict et affiche le rapport.
    """
    print("=" * 55)
    print("  RAPPORT D'ÉVALUATION — PHASE 3")
    print("=" * 55)

    n_samples = len(labels)
    k = len(np.unique(labels))

    # ── 1. Silhouette Score global ─────────────────────────────────
    score_sil = silhouette_score(X_scaled, labels)
    sil_status = (
        "EXCELLENT ✓" if score_sil > 0.55 else
        "BON ✓"       if score_sil > 0.40 else
        "ACCEPTABLE"  if score_sil > 0.25 else
        "INSUFFISANT ✗"
    )
    print(f"\n[1] Silhouette Score  : {score_sil:.4f}  [{sil_status}]")
    print(f"    Cible > 0.40       : {'ATTEINTE ✓' if score_sil > 0.40 else 'NON ATTEINTE ⚠'}")

    # ── 2. Silhouette par cluster ──────────────────────────────────
    sample_sil = silhouette_samples(X_scaled, labels)
    cluster_sil = {}
    print(f"\n[2] Silhouette par cluster :")
    print(f"    {'Cluster':<10} {'Taille':>8} {'%':>7} {'Silhouette':>12}")
    print("    " + "-" * 42)

    for i in range(k):
        ith = sample_sil[labels == i]
        avg = float(np.mean(ith))
        nb  = int(np.sum(labels == i))
        pct = nb / n_samples * 100
        flag = " ⚠ trop petit" if pct < 5 else ""
        cluster_sil[i] = avg
        print(f"    C{i:<9} {nb:>8} {pct:>6.1f}% {avg:>12.4f}{flag}")

    worst_c  = min(cluster_sil, key=cluster_sil.get)
    best_c   = max(cluster_sil, key=cluster_sil.get)
    print(f"\n    Meilleur  cluster : C{best_c} ({cluster_sil[best_c]:.4f})")
    print(f"    Pire      cluster : C{worst_c} ({cluster_sil[worst_c]:.4f})")

    # ── 3. Davies-Bouldin ─────────────────────────────────────────
    db_score = davies_bouldin_score(X_scaled, labels)
    db_status = (
        "EXCELLENT ✓" if db_score < 0.7 else
        "BON ✓"       if db_score < 1.0 else
        "ACCEPTABLE"  if db_score < 1.5 else
        "À AMÉLIORER ✗"
    )
    print(f"\n[3] Davies-Bouldin    : {db_score:.4f}  [{db_status}]")

    # ── 4. Inertie (KMeans spécifique) ────────────────────────────
    try:
        kmeans = joblib.load(os.path.join(BASE_DIR, 'models', 'kmeans_model.pkl'))
        inertia = float(kmeans.inertia_)
        print(f"\n[4] Inertie KMeans    : {inertia:.2f}")
    except Exception:
        inertia = None
        print(f"\n[4] Inertie KMeans    : non disponible")

    # ── 5. Bilan global ───────────────────────────────────────────
    global_ok = (score_sil > 0.25) and all(
        np.sum(labels == i) / n_samples >= 0.05 for i in range(k)
    )

    print(f"\n[5] BILAN GLOBAL      : {'✓ SEGMENTATION VALIDE' if global_ok else '⚠ À REVOIR'}")

    if not global_ok:
        print("\n    Suggestions :")
        if score_sil <= 0.25:
            print("    - Score Silhouette trop bas → tester k-1 ou k+1")
        for i in range(k):
            pct = np.sum(labels == i) / n_samples * 100
            if pct < 5:
                print(f"    - Cluster {i} trop petit ({pct:.1f}%) → réduire k")

    # ── 6. Labels des segments ────────────────────────────────────
    if os.path.exists(LABELS_PATH):
        with open(LABELS_PATH, 'r', encoding='utf-8') as f:
            segment_labels = json.load(f)
        print(f"\n[6] Segments nommés :")
        for cid, info in segment_labels.items():
            nb  = int(np.sum(labels == int(cid)))
            pct = nb / n_samples * 100
            sil = cluster_sil.get(int(cid), 0)
            print(f"    C{cid}: {info['label']:<28} {nb:>4} clients ({pct:.1f}%)  sil={sil:.3f}")

    print("\n" + "=" * 55)

    # ── Export JSON ───────────────────────────────────────────────
    report = {
        "k": k,
        "n_samples": n_samples,
        "silhouette_score": round(score_sil, 4),
        "silhouette_status": sil_status,
        "target_040_reached": bool(score_sil > 0.40),
        "davies_bouldin": round(db_score, 4),
        "inertia": round(inertia, 2) if inertia else None,
        "global_ok": global_ok,
        "per_cluster": {
            str(i): {
                "silhouette": round(cluster_sil[i], 4),
                "n_samples":  int(np.sum(labels == i)),
                "pct":        round(float(np.sum(labels == i)) / n_samples * 100, 1),
            }
            for i in range(k)
        },
    }

    save_path = export_path or REPORT_PATH
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4, ensure_ascii=False)
    print(f"  Rapport exporté → {save_path}")

    return report


if __name__ == '__main__':
    DATA_PATH = os.path.join(BASE_DIR, 'data', 'processed', 'clients_ml_ready.csv')

    if not os.path.exists(DATA_PATH):
        print(f"Erreur : CSV introuvable — {DATA_PATH}")
        sys.exit(1)

    df = pd.read_csv(DATA_PATH)

    try:
        seg_pipeline  = SegmentationPipeline.load()
        preprocessor  = PreprocessingPipeline.load(SCALER_PATH)
        X_scaled      = preprocessor.transform(df)
        labels        = seg_pipeline.predict(X_scaled)
        results       = evaluate_segmentation(X_scaled, labels)
    except FileNotFoundError as e:
        print(f"\nErreur : {e}")
        print("Lancez d'abord : python run_clustering.py")
