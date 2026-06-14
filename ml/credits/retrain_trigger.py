"""
Retrain trigger for the credit offers ML model.
Called after every new CreditApplication is saved.
Retraining runs in a daemon background thread so the HTTP response is never blocked.
"""

import os
import json
import logging
import threading

log = logging.getLogger('ml.credits.retrain')

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
LAST_RETRAIN_PATH = os.path.join(MODEL_DIR, 'last_retrain.json')
MIN_NEW_APPS = 10

_retrain_lock = threading.Lock()


def _load_last_count() -> int:
    try:
        with open(LAST_RETRAIN_PATH) as f:
            return int(json.load(f).get('n_applications', 0))
    except (FileNotFoundError, ValueError, KeyError):
        return 0


def should_retrain() -> bool:
    try:
        from apps.credits.models import CreditApplication
        current = CreditApplication.objects.count()
        last = _load_last_count()
        return (current - last) >= MIN_NEW_APPS
    except Exception as e:
        log.error(f'should_retrain check failed: {e}')
        return False


def _run_training():
    if not _retrain_lock.acquire(blocking=False):
        log.info('Retrain already in progress — skipping.')
        return
    try:
        log.info('Starting background retraining...')
        from ml.credits.train_model import train
        train()
        # Invalidate in-process model cache so next prediction reloads the new model
        from ml.credits.predict import invalidate_cache
        invalidate_cache()
        log.info('Background retraining complete.')
    except Exception as e:
        log.error(f'Background retraining failed: {e}')
    finally:
        _retrain_lock.release()


def retrain_if_needed():
    """
    Non-blocking. Spawns a daemon thread if retraining is due.
    Safe to call on every POST /apply — fast path exits immediately if not needed.
    """
    if not should_retrain():
        return
    t = threading.Thread(target=_run_training, daemon=True, name='credit-retrain')
    t.start()
    log.info('Retrain thread started.')
