"""Admin settings: AI confidence thresholds (override or calibrated default) and upload size limit."""
from flask import Blueprint, request
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, log_activity
from app.services import settings_service, prediction_service

blueprint = Blueprint('admin_settings', __name__)
URL_PREFIX = '/api/admin/settings'


def _payload():
    conf, margin, source = settings_service.thresholds(*prediction_service.calibrated_thresholds())
    return {
        'settings': settings_service.all_settings(),
        'effective': {'confidence_threshold': conf, 'margin_threshold': margin, 'source': source,
                      'upload_max_mb': settings_service.get('uploads.max_mb') or 16},
        'calibrated': {**dict(zip(('confidence_threshold', 'margin_threshold'), prediction_service.calibrated_thresholds())),
                       'note': 'Calibrated on held-out images so the AI is ~97% accurate when it answers (see Model page). '
                               'These are score cut-offs, not calibrated probabilities.'},
    }


@blueprint.route('', methods=['GET'])
@admin_required
def get_settings(admin):
    return success_response('Settings', _payload())


@blueprint.route('', methods=['PUT'])
@admin_required
def update_settings(admin):
    data = request.get_json(silent=True) or {}
    if not data:
        return error_response('Send at least one setting', 422)
    for key, value in data.items():
        err = settings_service.set_value(key, value, admin.id)
        if err:
            return error_response(err, 422)
    log_activity(admin.id, 'admin_update_settings', 'app_setting', None, {k: data[k] for k in data})
    return success_response('Settings saved', _payload())
