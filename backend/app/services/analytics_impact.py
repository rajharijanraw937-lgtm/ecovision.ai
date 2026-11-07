"""Platform-wide impact estimate and model evaluation lookup for the admin Analytics & Reports feature."""
import json
import os
from collections import defaultdict
from app.models.environmental import ModelVersion
from app.services.impact_factors import estimate_impact_for_weight
from app.services import prediction_service
from app.services.analytics_service import _weight_rows


def impact_estimate(start, end):
    by_mat = defaultdict(float)
    for mat, kg, _ in _weight_rows(start, end):
        by_mat[mat] += kg
    materials = [estimate_impact_for_weight(m, kg) for m, kg in sorted(by_mat.items())]
    included = [m for m in materials if not m['excluded']]
    return {
        'materials': materials,
        'total_kg': round(sum(by_mat.values()), 3),
        'co2e_kg': round(sum(m['co2e_kg'] for m in included), 3),
        'excluded_materials': [m['material'] for m in materials if m['excluded']],
        'methodology': 'Estimates only, based on US EPA WARM v16 factors; actual local savings will differ. '
                       'Materials without a verified factor are excluded from the CO2e total.',
    }


def _json_file(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def model_evaluation_summary():
    """Latest evaluation for the active model: prefer the model_evaluations table, fall back to the <model>_eval.json file."""
    mv = ModelVersion.query.filter_by(is_active=True).order_by(ModelVersion.created_at.desc()).first()
    if not mv:
        return None

    from app.models.model_evaluation import ModelEvaluation
    row = ModelEvaluation.query.filter_by(model_version_id=mv.id).order_by(ModelEvaluation.evaluated_at.desc()).first()
    if row:
        return {'version': mv.version, 'accuracy': row.accuracy, 'macro_precision': row.macro_precision,
                'macro_recall': row.macro_recall, 'macro_f1': row.macro_f1, 'test_size': row.test_size,
                'evaluated_at': row.evaluated_at.isoformat(), 'source': 'model_evaluations'}

    path = mv.model_path or ''
    full = path if os.path.isabs(path) else os.path.join(prediction_service.PROJECT_ROOT, path)
    base = full[:-3] if full.endswith('.h5') else full
    data = _json_file(base + '_eval.json')
    if not data:
        return None
    return {'version': mv.version, 'accuracy': data.get('accuracy', data.get('test_accuracy')),
            'macro_precision': data.get('macro_precision'), 'macro_recall': data.get('macro_recall'),
            'macro_f1': data.get('macro_f1'), 'test_size': data.get('test_size'),
            'evaluated_at': data.get('evaluated_at'), 'source': 'eval_json'}
