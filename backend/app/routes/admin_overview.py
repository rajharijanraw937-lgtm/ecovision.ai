"""Admin overview: platform KPIs, 30-day activity series, work queues and system health — all from the database."""
from app.utils.timefmt import local, utc, local_now, local_midnight
from collections import Counter
from datetime import datetime, timedelta
from app.models.user import User
from app.models.notification import Notification
from app.models.prediction import Prediction
from app.models.recycling_centre import RecyclingCentre
from app.models.community import Post, Report
from app.models.feedback import PredictionFeedback
from app.models.activity_log import ActivityLog
from app.models.environmental import ModelVersion
from app.models.push_subscription import PushSubscription
from app.services import delivery_email, google_places
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response
from flask import Blueprint

blueprint = Blueprint('admin_overview', __name__)
URL_PREFIX = '/api/admin/overview'


def _daily(rows, days, attr='created_at'):
    start = (local_now() - timedelta(days=days - 1)).date()
    counts = Counter(local(getattr(r, attr)).date() for r in rows)
    return [{'date': (start + timedelta(days=i)).isoformat(), 'count': counts.get(start + timedelta(days=i), 0)} for i in range(days)]


@blueprint.route('', methods=['GET'])
@admin_required
def overview(admin):
    now = datetime.utcnow()
    since30, since7, today = now - timedelta(days=30), now - timedelta(days=7), utc(local_midnight())
    preds30 = Prediction.query.filter(Prediction.created_at >= since30).all()
    users30 = User.query.filter(User.created_at >= since30).all()
    active7 = {p.user_id for p in Prediction.query.filter(Prediction.created_at >= since7).all()}
    model = ModelVersion.query.filter_by(is_active=True).order_by(ModelVersion.created_at.desc()).first()
    confident = [p for p in preds30 if p.is_confident]
    return success_response('Overview', {
        'kpis': {
            'users': User.query.count(), 'new_users_30d': len(users30), 'active_users_7d': len(active7),
            'deactivated_users': User.query.filter_by(is_active=False).count(),
            'predictions': Prediction.query.count(), 'predictions_today': Prediction.query.filter(Prediction.created_at >= today).count(),
            'uncertain_rate_30d': round(100 * (1 - len(confident) / len(preds30)), 1) if preds30 else 0,
            'centres_verified': RecyclingCentre.query.filter_by(is_verified=True).count(),
            'posts': Post.query.count(),
        },
        'queues': {
            'admin_unread': Notification.query.filter_by(user_id=admin.id, type='admin', is_read=False).count(),
            'pending_places': RecyclingCentre.query.filter_by(is_verified=False).count(),
            'open_reports': Report.query.filter_by(status='open').count(),
            'new_corrections': PredictionFeedback.query.filter_by(status='new').count(),
        },
        'series': {
            'predictions_30d': _daily(preds30, 30), 'signups_30d': _daily(users30, 30),
            'uncertain_30d': _daily([p for p in preds30 if not p.is_confident], 30),
            'categories_30d': [{'category': c, 'count': n} for c, n in Counter(p.predicted_category for p in confident).most_common()],
            'sources_30d': [{'source': s, 'count': n} for s, n in Counter(p.source for p in preds30).items()],
        },
        'health': {
            'model': model.to_dict() if model else None,
            'email_configured': delivery_email.settings() is not None,
            'google_places_configured': bool(google_places.api_key()),
            'push_devices': PushSubscription.query.count(),
            'errors_7d': ActivityLog.query.filter(ActivityLog.action == 'system_error', ActivityLog.created_at >= since7).count(),
        },
        'recent_activity': [l.to_dict() for l in ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(12)],
    })
