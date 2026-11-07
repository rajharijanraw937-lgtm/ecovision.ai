"""Admin-configurable settings with validated types and safe defaults.

AI thresholds: when no override is stored, the model's calibrated values (<model>_calibration.json) are used.
"""
from app import db
from app.models.app_setting import AppSetting

SPECS = {
    # key: (type, min, max, description)
    'ai.confidence_threshold': (float, 0.3, 0.99, 'Minimum top-class score before the AI gives an answer'),
    'ai.margin_threshold': (float, 0.0, 0.9, 'Minimum gap between the top two classes'),
    'uploads.max_mb': (int, 1, 16, 'Largest image a user may upload (MB)'),
}


def get(key):
    row = db.session.get(AppSetting, key)
    return SPECS[key][0](row.value) if row else None


def all_settings():
    return {k: {'value': get(k), 'type': t.__name__, 'min': lo, 'max': hi, 'description': d} for k, (t, lo, hi, d) in SPECS.items()}


def set_value(key, raw, admin_id):
    """Store a validated value, or clear the override when raw is None/''. Returns error text or None."""
    if key not in SPECS:
        return f'Unknown setting {key}'
    row = db.session.get(AppSetting, key)
    if raw in (None, ''):
        if row:
            db.session.delete(row)
        db.session.commit()
        return None
    typ, lo, hi, _ = SPECS[key]
    try:
        val = typ(raw)
    except (TypeError, ValueError):
        return f'{key} must be a {typ.__name__}'
    if not lo <= val <= hi:
        return f'{key} must be between {lo} and {hi}'
    if row:
        row.value, row.updated_by = str(val), admin_id
    else:
        db.session.add(AppSetting(key=key, value=str(val), updated_by=admin_id))
    db.session.commit()
    return None


def thresholds(calibrated_conf, calibrated_margin):
    """(confidence, margin, source) actually used for a prediction."""
    c, m = get('ai.confidence_threshold'), get('ai.margin_threshold')
    return (c if c is not None else calibrated_conf, m if m is not None else calibrated_margin,
            'admin override' if c is not None or m is not None else 'calibrated')
