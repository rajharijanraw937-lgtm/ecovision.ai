"""Core (fast, no-network) system health checks for the admin Health page. Each check returns a dict
{key, name, status: 'ok'|'degraded'|'down'|'not_configured', detail, latency_ms|None}.
No fake data: every check performs a real probe (DB query, file stat, env lookup, etc.).
"""
import os
import shutil
import time
from datetime import datetime, timedelta

from sqlalchemy import text

from app import db

START_TIME = time.time()


def _timed(fn):
    start = time.perf_counter()
    result = fn()
    return result, round((time.perf_counter() - start) * 1000, 1)


def check_api():
    uptime_s = int(time.time() - START_TIME)
    return {'key': 'api', 'name': 'API', 'status': 'ok', 'detail': f'Process responding, uptime {uptime_s}s',
            'latency_ms': None}


def check_database():
    try:
        (_, dialect), latency = _timed(lambda: (db.session.execute(text('SELECT 1')), db.engine.dialect.name))
        return {'key': 'database', 'name': 'Database', 'status': 'ok',
                'detail': f'{dialect} reachable', 'latency_ms': latency}
    except Exception as e:
        return {'key': 'database', 'name': 'Database', 'status': 'down', 'detail': str(e)[:200], 'latency_ms': None}


def check_model_file():
    from app.models.environmental import ModelVersion
    from app.services import prediction_service
    mv = ModelVersion.query.filter_by(is_active=True).order_by(ModelVersion.created_at.desc()).first()
    if not mv or not mv.model_path:
        return {'key': 'model_file', 'name': 'Model file', 'status': 'down',
                'detail': 'No active model version configured', 'latency_ms': None}
    full = mv.model_path if os.path.isabs(mv.model_path) else os.path.join(prediction_service.PROJECT_ROOT, mv.model_path)
    if os.path.exists(full):
        return {'key': 'model_file', 'name': 'Model file', 'status': 'ok',
                'detail': f'v{mv.version} file present ({mv.model_path})', 'latency_ms': None}
    return {'key': 'model_file', 'name': 'Model file', 'status': 'down',
            'detail': f'v{mv.version} file missing ({mv.model_path})', 'latency_ms': None}


def check_model_loaded():
    from app.services import prediction_service
    if prediction_service._model is not None:
        return {'key': 'model_loaded', 'name': 'Model loaded', 'status': 'ok',
                'detail': f'{len(prediction_service.CATEGORIES)} classes loaded in memory', 'latency_ms': None}
    return {'key': 'model_loaded', 'name': 'Model loaded', 'status': 'degraded',
            'detail': 'Not loaded yet (loads on first prediction)', 'latency_ms': None}


def check_ood_detector():
    from app.services import ood_service
    if ood_service.active():
        return {'key': 'ood_detector', 'name': 'Out-of-distribution detector', 'status': 'ok',
                'detail': 'Active, flags unfamiliar objects', 'latency_ms': None}
    return {'key': 'ood_detector', 'name': 'Out-of-distribution detector', 'status': 'not_configured',
            'detail': 'No OOD artefact loaded for the active model', 'latency_ms': None}


def check_thresholds():
    from app.services import prediction_service, settings_service
    conf, margin, source = settings_service.thresholds(*prediction_service.calibrated_thresholds())
    return {'key': 'thresholds', 'name': 'Confidence thresholds', 'status': 'ok',
            'detail': f'confidence={conf:.2f}, margin={margin:.2f} ({source})', 'latency_ms': None}


def check_google_places():
    from app.services import google_places
    if google_places.api_key():
        return {'key': 'google_places', 'name': 'Google Places', 'status': 'ok', 'detail': 'API key configured', 'latency_ms': None}
    return {'key': 'google_places', 'name': 'Google Places', 'status': 'not_configured',
            'detail': 'GOOGLE_PLACES_API_KEY not set; falls back to OpenStreetMap only', 'latency_ms': None}


def check_web_push():
    from app.services import delivery_push
    k = delivery_push.keys()
    if k.get('private') and k.get('public'):
        return {'key': 'web_push', 'name': 'Web push', 'status': 'ok', 'detail': 'VAPID keys available', 'latency_ms': None}
    return {'key': 'web_push', 'name': 'Web push', 'status': 'not_configured', 'detail': 'VAPID keys missing', 'latency_ms': None}


def check_uploads_storage():
    from flask import current_app
    folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
    if not os.path.isabs(folder):
        from app.services import prediction_service
        folder = os.path.join(prediction_service.PROJECT_ROOT, folder)
    try:
        os.makedirs(folder, exist_ok=True)
        probe = os.path.join(folder, '.health_write_test')
        with open(probe, 'w') as f:
            f.write('ok')
        os.remove(probe)
        free_mb = shutil.disk_usage(folder).free / (1024 * 1024)
        if free_mb < 500:
            return {'key': 'uploads_storage', 'name': 'Uploads storage', 'status': 'degraded',
                    'detail': f'Writable, but only {free_mb:.0f} MB free', 'latency_ms': None}
        return {'key': 'uploads_storage', 'name': 'Uploads storage', 'status': 'ok',
                'detail': f'Writable, {free_mb:.0f} MB free', 'latency_ms': None}
    except Exception as e:
        return {'key': 'uploads_storage', 'name': 'Uploads storage', 'status': 'down', 'detail': str(e)[:200], 'latency_ms': None}


def check_recent_errors():
    from app.models.activity_log import ActivityLog
    now = datetime.utcnow()
    count_24h = ActivityLog.query.filter(ActivityLog.action == 'system_error', ActivityLog.created_at >= now - timedelta(hours=24)).count()
    count_7d = ActivityLog.query.filter(ActivityLog.action == 'system_error', ActivityLog.created_at >= now - timedelta(days=7)).count()
    recent = ActivityLog.query.filter(ActivityLog.action == 'system_error').order_by(ActivityLog.created_at.desc()).limit(5).all()
    latest = [{'time': r.created_at.isoformat(), 'path': (r.details or {}).get('path'), 'error': (r.details or {}).get('error')} for r in recent]
    status = 'ok' if count_24h == 0 else ('degraded' if count_24h < 10 else 'down')
    return {'key': 'recent_errors', 'name': 'Recent server errors', 'status': status,
            'detail': f'{count_24h} in last 24h, {count_7d} in last 7d', 'latency_ms': None, 'latest': latest}


BASIC_CHECKS = [check_api, check_database, check_model_file, check_model_loaded, check_ood_detector,
                check_thresholds, check_google_places, check_web_push, check_uploads_storage, check_recent_errors]

OPTIONAL_KEYS = {'google_places', 'web_push'}
