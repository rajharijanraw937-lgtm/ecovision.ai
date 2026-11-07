"""Admin broadcast: send an announcement to all users or one city (in-app + each user's opted-in email/SMS/push)."""
from flask import Blueprint, request
from sqlalchemy import func
from app.models.user import User, UserProfile
from app.models.activity_log import ActivityLog
from app.services.notification_service import notify
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, log_activity

blueprint = Blueprint('admin_broadcast', __name__)
URL_PREFIX = '/api/admin/broadcast'
MAX_RECIPIENTS = 5000


def _recipients(city):
    q = User.query.filter_by(is_active=True)
    if city:
        q = q.join(UserProfile).filter(func.lower(UserProfile.city) == city.strip().lower())
    return q.limit(MAX_RECIPIENTS).all()


@blueprint.route('/preview', methods=['GET'])
@admin_required
def preview(admin):
    return success_response('Recipients', {'count': len(_recipients(request.args.get('city')))})


@blueprint.route('', methods=['POST'])
@admin_required
def send(admin):
    d = request.get_json() or {}
    title, body = (d.get('title') or '').strip(), (d.get('body') or '').strip()
    link = (d.get('link') or '').strip() or None
    if not 3 <= len(title) <= 120 or len(body) > 1000:
        return error_response('Title (3-120 characters) is required; message max 1000 characters', 422)
    if link and not link.startswith('/'):
        return error_response('Link must be an in-app path such as /dashboard/community', 422)
    users = _recipients(d.get('city'))
    delivered = sum(1 for u in users if notify(u.id, 'info', title, body, link))
    log_activity(admin.id, 'admin_broadcast', 'notification', None, {'title': title, 'city': d.get('city') or 'all', 'recipients': len(users), 'delivered': delivered})
    return success_response(f'Sent to {delivered} of {len(users)} users (others turned off announcements)', {'recipients': len(users), 'delivered': delivered})


@blueprint.route('/history', methods=['GET'])
@admin_required
def history(admin):
    rows = ActivityLog.query.filter_by(action='admin_broadcast').order_by(ActivityLog.created_at.desc()).limit(30).all()
    return success_response('Broadcast history', [{'id': r.id, 'created_at': r.created_at.isoformat(), **(r.details or {})} for r in rows])
