"""Reports and stats endpoints for the community module."""
from datetime import datetime, timedelta
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from app import db
from app.models.user import User
from app.models.prediction import Prediction
from app.models.community import Post, Comment, Report
from app.models.community_event import CleanupEvent
from app.utils.helpers import success_response, error_response
from app.services.community_moderation import check_report_threshold

blueprint = Blueprint('community_meta', __name__)
URL_PREFIX = '/api/community'

REPORT_REASONS = ('spam', 'offensive', 'misinformation', 'other')
REPORTABLE_MODELS = {'post': Post, 'comment': Comment, 'event': CleanupEvent}


@blueprint.route('/reports', methods=['POST'])
@jwt_required()
def create_report():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    item_type = data.get('item_type')
    item_id = data.get('item_id')
    reason = data.get('reason')
    if item_type not in REPORTABLE_MODELS or reason not in REPORT_REASONS or not item_id:
        return error_response('Invalid report payload')
    if Report.query.filter_by(reporter_id=user_id, item_type=item_type, item_id=item_id).first():
        return error_response('You already reported this item', 409)

    item = REPORTABLE_MODELS[item_type].query.get_or_404(item_id)
    report = Report(reporter_id=user_id, item_type=item_type, item_id=item_id,
                     reason=reason, details=(data.get('details') or '')[:500])
    db.session.add(report)
    db.session.commit()
    from app.services.notification_service import notify_admins
    notify_admins(f'Community content reported ({reason})', f'{item_type} #{item_id}', '/admin/moderation')

    report_count = Report.query.filter_by(item_type=item_type, item_id=item_id, status='open').count()
    if check_report_threshold(report_count) and getattr(item, 'status', None) not in ('hidden', 'removed', 'cancelled'):
        item.status = 'cancelled' if item_type == 'event' else 'hidden'
        db.session.commit()
    return success_response('Report submitted', report.to_dict(), 201)


@blueprint.route('/stats', methods=['GET'])
@jwt_required(optional=True)
def community_stats():
    total_members = User.query.count()
    total_detections = Prediction.query.filter_by(is_confident=True).count()
    by_category = db.session.query(Prediction.predicted_category, func.count(Prediction.id)) \
        .filter(Prediction.is_confident == True).group_by(Prediction.predicted_category).all()
    since = datetime.utcnow() - timedelta(days=30)
    last_30 = Prediction.query.filter(Prediction.is_confident == True, Prediction.created_at >= since).count()
    posts_count = Post.query.filter(Post.status == 'visible').count()
    upcoming_events = CleanupEvent.query.filter(
        CleanupEvent.status == 'scheduled', CleanupEvent.start_at >= datetime.utcnow()
    ).count()
    return success_response('Stats retrieved', {
        'total_members': total_members,
        'total_detections': total_detections,
        'by_category': [{'category': c or 'unknown', 'count': n} for c, n in by_category],
        'last_30_days_detections': last_30,
        'posts_count': posts_count,
        'upcoming_events_count': upcoming_events
    })
