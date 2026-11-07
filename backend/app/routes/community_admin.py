"""Admin moderation for community content: reports queue, hide/restore/remove, resolve, deactivate, challenges."""
from datetime import datetime
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.community import Post, Comment, Report
from app.models.community_event import CleanupEvent
from app.models.community_challenge import Challenge
from app.utils.helpers import success_response, error_response, log_activity

blueprint = Blueprint('community_admin', __name__)
URL_PREFIX = '/api/admin/community'
MODELS = {'post': Post, 'comment': Comment, 'event': CleanupEvent}
ACTIONS = {'hide': 'hidden', 'remove': 'removed'}


def _admin():
    user = User.query.get(int(get_jwt_identity()))
    return user if user and user.role == 'admin' else None


def _item_preview(item_type, item):
    if not item:
        return None
    text = getattr(item, 'body', None) or getattr(item, 'description', None) or ''
    return {'id': item.id, 'title': getattr(item, 'title', None), 'text': text[:300], 'status': item.status,
            'author_id': getattr(item, 'user_id', None) or getattr(item, 'created_by', None)}


@blueprint.route('/reports', methods=['GET'])
@jwt_required()
def list_reports():
    if not _admin():
        return error_response('Admin access required', 403)
    status = request.args.get('status', 'open')
    q = Report.query.order_by(Report.created_at.desc())
    if status in ('open', 'resolved'):
        q = q.filter_by(status=status)
    out = []
    for r in q.limit(200).all():
        item = MODELS.get(r.item_type).query.get(r.item_id) if r.item_type in MODELS else None
        d = r.to_dict()
        d['item'] = _item_preview(r.item_type, item)
        d['report_count'] = Report.query.filter_by(item_type=r.item_type, item_id=r.item_id).count()
        out.append(d)
    return success_response('Reports retrieved', out)


@blueprint.route('/items/<item_type>/<int:item_id>/<action>', methods=['POST'])
@jwt_required()
def moderate(item_type, item_id, action):
    admin = _admin()
    if not admin:
        return error_response('Admin access required', 403)
    if item_type not in MODELS or action not in ('hide', 'remove', 'restore'):
        return error_response('Invalid item type or action', 400)
    item = MODELS[item_type].query.get_or_404(item_id)
    if action == 'restore':
        item.status = 'scheduled' if item_type == 'event' else 'visible'
    else:
        item.status = ACTIONS[action]
    db.session.commit()
    log_activity(admin.id, f'moderation_{action}', item_type, item_id)
    return success_response(f'Item {action}d', _item_preview(item_type, item))


@blueprint.route('/reports/<int:report_id>/resolve', methods=['POST'])
@jwt_required()
def resolve(report_id):
    admin = _admin()
    if not admin:
        return error_response('Admin access required', 403)
    r = Report.query.get_or_404(report_id)
    Report.query.filter_by(item_type=r.item_type, item_id=r.item_id, status='open').update({'status': 'resolved'})
    db.session.commit()
    log_activity(admin.id, 'moderation_resolve', 'report', report_id)
    return success_response('Reports for this item resolved')


@blueprint.route('/users/<int:user_id>/deactivate', methods=['POST'])
@jwt_required()
def deactivate(user_id):
    admin = _admin()
    if not admin:
        return error_response('Admin access required', 403)
    if user_id == admin.id:
        return error_response('You cannot deactivate your own account', 400)
    user = User.query.get_or_404(user_id)
    user.is_active = False
    db.session.commit()
    log_activity(admin.id, 'moderation_deactivate_user', 'user', user_id)
    return success_response('User deactivated')


@blueprint.route('/challenges', methods=['POST'])
@jwt_required()
def create_challenge():
    admin = _admin()
    if not admin:
        return error_response('Admin access required', 403)
    d = request.get_json() or {}
    try:
        start, end = datetime.fromisoformat(d['start_date']), datetime.fromisoformat(d['end_date'])
        target = int(d['target_count'])
    except (KeyError, TypeError, ValueError):
        return error_response('title, start_date, end_date and target_count are required', 422)
    title = (d.get('title') or '').strip()
    if not title or end <= start or target < 1:
        return error_response('Title required, end after start, target at least 1', 422)
    ch = Challenge(created_by=admin.id, title=title[:120], description=(d.get('description') or '')[:2000],
                   target_category=d.get('target_category') or None, target_count=target, start_date=start, end_date=end)
    db.session.add(ch)
    db.session.commit()
    return success_response('Challenge created', ch.to_dict(), 201)


@blueprint.route('/challenges/<int:challenge_id>', methods=['DELETE'])
@jwt_required()
def delete_challenge(challenge_id):
    admin = _admin()
    if not admin:
        return error_response('Admin access required', 403)
    ch = Challenge.query.get_or_404(challenge_id)
    db.session.delete(ch)  # participants cascade via relationship
    db.session.commit()
    log_activity(admin.id, 'delete_challenge', 'community_challenge', challenge_id)
    return success_response('Challenge deleted')
