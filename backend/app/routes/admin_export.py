from app.utils.timefmt import utc
from app.utils.timefmt import to_ist
"""Admin CSV reports: predictions in a range (default last N days) and the bucketed analytics series — real DB rows."""
import csv
import io
from datetime import datetime, timedelta
from flask import Blueprint, Response, request
from app.models.prediction import Prediction
from app.services import analytics_service as svc
from app.utils.admin_auth import admin_required
from app.utils.helpers import error_response, log_activity

blueprint = Blueprint('admin_export', __name__)
URL_PREFIX = '/api/admin/export'


def _predictions_range(args):
    """from/to (YYYY-MM-DD) take priority over days; default days=30 window if neither is given."""
    if args.get('from') or args.get('to'):
        start, end = svc.parse_range(args.get('from'), args.get('to'))
        return utc(start), utc(end)
    days = max(1, min(args.get('days', 30, type=int), 365))
    end = datetime.utcnow()
    return end - timedelta(days=days), end


@blueprint.route('/predictions.csv', methods=['GET'])
@admin_required
def predictions_csv(admin):
    try:
        start, end = _predictions_range(request.args)
    except ValueError as e:
        return error_response(str(e), 422)
    rows = Prediction.query.filter(Prediction.created_at >= start, Prediction.created_at < end).order_by(Prediction.created_at).all()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['id', 'created_at_ist', 'user_id', 'source', 'predicted_category', 'confidence_pct', 'is_confident', 'weight_kg'])
    for p in rows:
        w.writerow([p.id, to_ist(p.created_at).isoformat(timespec='seconds'), p.user_id, p.source, p.predicted_category, round(p.confidence * 100, 2) if p.confidence is not None else '', p.is_confident, p.weight_kg])
    log_activity(admin.id, 'admin_export_predictions', 'prediction', None, {'from': start.isoformat(), 'to': end.isoformat(), 'rows': len(rows)})
    return Response(buf.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=ecovision_predictions.csv'})


@blueprint.route('/analytics.csv', methods=['GET'])
@admin_required
def analytics_csv(admin):
    try:
        start, end = svc.parse_range(request.args.get('from'), request.args.get('to'))
        granularity = svc.parse_granularity(request.args.get('granularity'))
    except ValueError as e:
        return error_response(str(e), 422)
    series = svc.build_series(start, end, granularity)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['period', 'predictions', 'uncertain', 'signups', 'recycled_kg'])
    for s in series:
        w.writerow([s['period'], s['predictions'], s['uncertain'], s['signups'], s['recycled_kg']])
    log_activity(admin.id, 'admin_export_analytics', 'analytics', None, {'from': start.isoformat(), 'to': end.isoformat(), 'granularity': granularity})
    return Response(buf.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=ecovision_analytics.csv'})
