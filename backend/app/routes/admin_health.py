"""Admin System Health dashboard: runs a set of real checks (DB, model, storage, external services) on demand."""
from datetime import datetime
from flask import Blueprint, request
from app.services import health_checks
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response

blueprint = Blueprint('admin_health', __name__)
URL_PREFIX = '/api/admin/health'


def _run(fn):
    check = fn()
    check['checked_at'] = datetime.utcnow().isoformat()
    check.setdefault('latency_ms', None)
    return check


@blueprint.route('', methods=['GET'])
@admin_required
def health(admin):
    deep = []
    if request.args.get('deep') == '1':  # run first so model_loaded / ood_detector reflect the model the inference test just loaded
        from app.services import health_checks_deep
        deep = [_run(fn) for fn in health_checks_deep.DEEP_CHECKS]
    checks = [_run(fn) for fn in health_checks.BASIC_CHECKS] + deep

    required = [c for c in checks if c['key'] not in health_checks.OPTIONAL_KEYS]
    overall = 'ok' if all(c['status'] == 'ok' for c in required) else 'degraded'
    if any(c['status'] == 'down' for c in required):
        overall = 'down'

    return success_response('System health', {'overall': overall, 'checks': checks})
