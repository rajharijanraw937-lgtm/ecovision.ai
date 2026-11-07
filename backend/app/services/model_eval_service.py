"""Record evaluation runs (written by ml/evaluation/calibrate.py as <model>_eval.json) into model_evaluations.

Idempotent: one row per (model version, evaluated_at). The JSON file stays the source; the DB keeps history for reports.
"""
import json
import os
from datetime import datetime
from app import db
from app.models.model_evaluation import ModelEvaluation

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def _eval_path(mv):
    path = mv.model_path or ''
    full = path if os.path.isabs(path) else os.path.join(ROOT, path)
    return (full[:-3] if full.endswith('.h5') else full) + '_eval.json'


def sync(mv):
    """Import the model's eval file if it is new; returns the latest ModelEvaluation for this version or None."""
    try:
        with open(_eval_path(mv)) as f:
            ev = json.load(f)
    except (OSError, ValueError):
        ev = None
    if ev and ev.get('evaluated_at'):
        at = datetime.fromisoformat(ev['evaluated_at']).replace(tzinfo=None)
        if not ModelEvaluation.query.filter_by(model_version_id=mv.id, evaluated_at=at).first():
            macro = ev.get('macro_avg') or {}
            db.session.add(ModelEvaluation(model_version_id=mv.id, evaluated_at=at, test_size=ev['test_size'], accuracy=ev['test_accuracy'],
                                           macro_precision=macro.get('precision'), macro_recall=macro.get('recall'), macro_f1=macro.get('f1'), report=ev))
            db.session.commit()
    return ModelEvaluation.query.filter_by(model_version_id=mv.id).order_by(ModelEvaluation.evaluated_at.desc()).first()
