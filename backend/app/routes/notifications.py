"""In-app notifications API: list, unread count, mark read, delete, admin broadcast."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.notification import Notification
from app.models.user import User
from app.utils.helpers import success_response, error_response, paginate_query
from app.services.notification_service import broadcast_info

blueprint = Blueprint('notifications', __name__)
URL_PREFIX = '/api/notifications'


def _require_admin(user_id):
    user = User.query.get(user_id)
    if not user or user.role != 'admin':
        return error_response('Admin access required', 403)
    return None


@blueprint.route('/', methods=['GET'])
@jwt_required()
def list_notifications():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    query = Notification.query.filter_by(user_id=user_id)
    kind = request.args.get('type')
    if kind:  # admin panel inbox asks for type=admin; the user app hides those
        query = query.filter(Notification.type == kind)
    elif request.args.get('exclude') == 'admin':
        query = query.filter(Notification.type != 'admin')
    query = query.order_by(Notification.created_at.desc())
    result = paginate_query(query, page)
    result['items'] = [n.to_dict() for n in result['items']]
    result['unread_count'] = query.filter(Notification.is_read.is_(False)).order_by(None).count()
    return success_response('Notifications', result)


@blueprint.route('/unread-count', methods=['GET'])
@jwt_required()
def unread_count():
    user_id = int(get_jwt_identity())
    count = Notification.query.filter_by(user_id=user_id, is_read=False).filter(Notification.type != 'admin').count()
    return success_response('Unread count', {'unread_count': count})


@blueprint.route('/<int:notification_id>/read', methods=['POST'])
@jwt_required()
def mark_read(notification_id):
    user_id = int(get_jwt_identity())
    notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if not notification:
        return error_response('Notification not found', 404)
    notification.is_read = True
    db.session.commit()
    return success_response('Notification marked read', notification.to_dict())


@blueprint.route('/read-all', methods=['POST'])
@jwt_required()
def mark_all_read():
    user_id = int(get_jwt_identity())
    q = Notification.query.filter_by(user_id=user_id, is_read=False)
    kind = request.args.get('type')
    q = q.filter(Notification.type == kind) if kind else q.filter(Notification.type != 'admin')
    q.update({'is_read': True}, synchronize_session=False)
    db.session.commit()
    return success_response('All notifications marked read')


@blueprint.route('/<int:notification_id>', methods=['DELETE'])
@jwt_required()
def delete_notification(notification_id):
    user_id = int(get_jwt_identity())
    notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if not notification:
        return error_response('Notification not found', 404)
    db.session.delete(notification)
    db.session.commit()
    return success_response('Notification deleted')


@blueprint.route('/broadcast', methods=['POST'])
@jwt_required()
def broadcast():
    user_id = int(get_jwt_identity())
    err = _require_admin(user_id)
    if err:
        return err
    data = request.get_json() or {}
    title = data.get('title')
    body = data.get('body')
    link = data.get('link')
    if not title:
        return error_response('title is required')
    count = broadcast_info(title, body, link)
    return success_response('Broadcast sent', {'notified': count}, 201)
