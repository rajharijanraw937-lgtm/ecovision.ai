"""Admin model management: versions, evaluation details (metadata/eval/calibration JSON) and live switching."""
import json
import os
from flask import Blueprint
from app import db
from app.models.environmental import ModelVersion
from app.services import prediction_service, settings_service
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, log_activity

blueprint = Blueprint('admin_model', __name__)
URL_PREFIX = '/api/admin/model'
ROOT = prediction_service.PROJECT_ROOT


def _json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _details(mv):
    d = mv.to_dict()
    path = mv.model_path or ''
    full = path if os.path.isabs(path) else os.path.join(ROOT, path)
    base = full[:-3] if full.endswith('.h5') else full
    d.update(model_path=path, file_exists=os.path.exists(full),
             metadata=_json(base + '_metadata.json'), evaluation=_json(base + '_eval.json'),
             calibration=_json(base + '_calibration.json'))
    return d


@blueprint.route('', methods=['GET'])
@admin_required
def versions(admin):
    rows = ModelVersion.query.order_by(ModelVersion.created_at.desc()).all()
    from app.services import model_eval_service
    versions = []
    for m in rows:
        d, latest = _details(m), model_eval_service.sync(m)
        d['latest_evaluation'] = latest.to_dict() if latest else None
        versions.append(d)
    return success_response('Model versions', {
        'versions': versions,
        'thresholds': dict(zip(('confidence', 'margin', 'source'), settings_service.thresholds(*prediction_service.calibrated_thresholds()))),
        'loaded_classes': prediction_service.CATEGORIES,
    })


@blueprint.route('/<int:mid>/activate', methods=['POST'])
@admin_required
def activate(admin, mid):
    mv = ModelVersion.query.get_or_404(mid)
    if not _details(mv)['file_exists']:
        return error_response('Model file not found on the server; cannot activate', 400)
    ModelVersion.query.update({'is_active': False})
    mv.is_active = True
    db.session.commit()
    prediction_service.reset_model()
    log_activity(admin.id, 'admin_activate_model', 'model_version', mid, {'version': mv.version})
    return success_response(f'Model {mv.version} is now live', _details(mv))
