"""Fans a notification out to the user's opted-in external channels (email, browser push).

Data is snapshotted in the request thread; network sends run on a small background pool so a slow SMTP
server or push service never delays the API response. Set NOTIFY_SYNC=True (tests) to send inline.
"""
import logging
from concurrent.futures import ThreadPoolExecutor
from flask import current_app
from app import db
from app.models.user import User
from app.models.preference import UserPreference
from app.models.push_subscription import PushSubscription
from app.services import delivery_email, delivery_push, delivery_sms

log = logging.getLogger(__name__)
_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix='notify')


def _jobs(user_id, title, body, link):
    pref = UserPreference.get_or_create(user_id)
    jobs = []
    smtp = delivery_email.settings()
    user = User.query.get(user_id)
    if not user or not user.is_active:
        return []
    if pref.email_enabled and smtp:
        jobs.append(('email', (smtp, pref.notify_email or user.email, title, body, link)))
    if pref.sms_enabled and delivery_sms.provider() and user.profile and user.profile.phone:
        jobs.append(('sms', (user.profile.phone, title, body)))
    if pref.push_enabled:
        for sub in PushSubscription.query.filter_by(user_id=user_id).all():
            jobs.append(('push', (sub.info(), title, body, link)))
    return jobs


def _run(app, jobs):
    results = []
    for kind, args in jobs:
        try:
            if kind == 'email':
                delivery_email.send_email(*args)
                results.append(('email', 'ok'))
            elif kind == 'sms':
                results.append(('sms', delivery_sms.send_sms(*args)))
            else:
                outcome = delivery_push.send_push(*args)
                results.append(('push', outcome))
                if outcome == 'gone':
                    with app.app_context():
                        PushSubscription.query.filter_by(endpoint=args[0]['endpoint']).delete()
                        db.session.commit()
        except Exception as exc:  # delivery failures are logged, never raised into the app
            log.warning('notification %s delivery failed: %s', kind, exc)
            results.append((kind, f'error: {exc}'))
    return results


def dispatch(user_id, title, body=None, link=None):
    jobs = _jobs(user_id, title, body, link)
    if not jobs:
        return []
    app = current_app._get_current_object()
    if app.config.get('NOTIFY_SYNC'):
        return _run(app, jobs)
    _pool.submit(_run, app, jobs)
    return [(kind, 'queued') for kind, _ in jobs]
