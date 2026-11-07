"""Email / browser-push channel setup: status, push subscribe/unsubscribe, and a 'send me a test' button."""
from flask import Blueprint, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.preference import UserPreference
from app.models.push_subscription import PushSubscription
from app.utils.helpers import success_response, error_response
from app.services import delivery_email, delivery_push, delivery_sms
from app.models.user import User
from app.services.delivery import _jobs, _run

blueprint = Blueprint('notification_channels', __name__)
URL_PREFIX = '/api/notifications/channels'


def _uid():
    return int(get_jwt_identity())


@blueprint.route('', methods=['GET'])
@jwt_required()
def status():
    uid = _uid()
    pref = UserPreference.get_or_create(uid)
    return success_response('Channels', {
        'in_app': True,
        'email': {'available': delivery_email.settings() is not None, 'enabled': pref.email_enabled,
                  'address': pref.notify_email or User.query.get(uid).email, 'custom_address': pref.notify_email},
        'sms': {'available': delivery_sms.provider() is not None, 'enabled': pref.sms_enabled,
                'phone': (User.query.get(uid).profile.phone if User.query.get(uid).profile else None)},
        'push': {'available': True, 'enabled': pref.push_enabled, 'public_key': delivery_push.keys()['public'],
                 'devices': PushSubscription.query.filter_by(user_id=uid).count()},
    })


@blueprint.route('/push/subscribe', methods=['POST'])
@jwt_required()
def subscribe():
    uid = _uid()
    sub = request.get_json() or {}
    keys = sub.get('keys') or {}
    endpoint = sub.get('endpoint') or ''
    if not endpoint.startswith('https://') or not keys.get('p256dh') or not keys.get('auth') or len(endpoint) > 500:
        return error_response('Invalid push subscription', 422)
    row = PushSubscription.query.filter_by(endpoint=endpoint).first() or PushSubscription(endpoint=endpoint)
    row.user_id, row.p256dh, row.auth = uid, keys['p256dh'], keys['auth']
    row.user_agent = (request.headers.get('User-Agent') or '')[:255]
    db.session.add(row)
    UserPreference.get_or_create(uid).push_enabled = True
    db.session.commit()
    return success_response('Browser notifications enabled on this device', row.to_dict(), 201)


@blueprint.route('/push/unsubscribe', methods=['POST'])
@jwt_required()
def unsubscribe():
    uid = _uid()
    endpoint = (request.get_json() or {}).get('endpoint')
    q = PushSubscription.query.filter_by(user_id=uid)
    (q.filter_by(endpoint=endpoint) if endpoint else q).delete()
    if not PushSubscription.query.filter_by(user_id=uid).count():
        UserPreference.get_or_create(uid).push_enabled = False
    db.session.commit()
    return success_response('Browser notifications disabled')


@blueprint.route('/test', methods=['POST'])
@jwt_required()
def test_send():
    """Sends synchronously so the user sees real delivery results for each channel."""
    uid = _uid()
    title, body, link = 'Test notification', 'Notifications from EcoVision AI are working.', '/dashboard/notifications'
    from app.models.notification import Notification
    db.session.add(Notification(user_id=uid, type='info', title=title, body=body, link=link))
    db.session.commit()
    results = [{'channel': c, 'result': r} for c, r in _run(current_app._get_current_object(), _jobs(uid, title, body, link))]
    pref, user = UserPreference.get_or_create(uid), User.query.get(uid)
    sent = {r['channel'] for r in results}
    if 'email' not in sent:
        results.append({'channel': 'email', 'result': 'not sent: email server (SMTP) not configured by admin' if pref.email_enabled else 'off'})
    if 'sms' not in sent:
        phone = user.profile.phone if user.profile else None
        why = 'no phone in profile' if not phone else 'SMS provider not configured by admin'
        results.append({'channel': 'sms', 'result': f'not sent: {why}' if pref.sms_enabled else 'off'})
    if 'push' not in sent:
        results.append({'channel': 'push', 'result': 'off (no browser subscribed)'})
    return success_response('Test sent', [{'channel': 'in_app', 'result': 'ok'}] + results)
