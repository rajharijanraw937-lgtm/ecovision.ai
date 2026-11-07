"""Notification creation service.

`notify(user_id, type, title, body, link=None)` is the single entry point
other engineers should import to create a notification, e.g. the Community
engineer calling this for "nearby collection event" notifications:

    from app.services.notification_service import notify
    notify(user_id, 'event', 'New collection event nearby', 'A drive starts Saturday', '/dashboard/community')

It respects the user's notification preferences (UserPreference) -- if the
relevant preference is off, no notification row is created and None is
returned.
"""
from datetime import datetime, timedelta
from app import db
from app.models.notification import Notification
from app.models.preference import UserPreference
from app.models.prediction import Prediction

_PREF_FIELD = {
    'reminder': 'notify_daily_reminder',
    'challenge': 'notify_challenges',
    'achievement': 'notify_achievements',
    'event': 'notify_events',
    'info': 'notify_info',
}


def notify(user_id, type, title, body=None, link=None):
    pref = UserPreference.get_or_create(user_id)
    field = _PREF_FIELD.get(type, 'notify_info')
    if not getattr(pref, field, True):
        return None
    n = Notification(user_id=user_id, type=type, title=title, body=body, link=link)
    db.session.add(n)
    db.session.commit()
    try:  # external channels (email / browser push) are best-effort; the in-app notification is already saved
        from app.services.delivery import dispatch
        dispatch(user_id, title, body, link)
    except Exception:
        pass
    return n


def maybe_create_daily_reminder(user_id):
    """Lazily create at most one 'reminder' notification per UTC day, only if
    the user hasn't made a detection today and has the pref enabled."""
    pref = UserPreference.get_or_create(user_id)
    if not pref.notify_daily_reminder:
        return None
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    detected_today = Prediction.query.filter(
        Prediction.user_id == user_id, Prediction.created_at >= today_start).first()
    if detected_today:
        return None
    already_sent = Notification.query.filter(
        Notification.user_id == user_id, Notification.type == 'reminder',
        Notification.created_at >= today_start).first()
    if already_sent:
        return None
    return notify(user_id, 'reminder', "Don't break your streak!",
                  "You haven't detected any waste items today. Scan something to keep your streak alive.",
                  '/dashboard/detect')


def broadcast_info(title, body, link=None):
    """Admin-only broadcast: send an 'info' notification to every user."""
    from app.models.user import User
    count = 0
    for user in User.query.all():
        if notify(user.id, 'info', title, body, link):
            count += 1
    return count


def notify_admins(title, body=None, link='/admin'):
    """Alert every active admin in the admin panel inbox (type 'admin'; not emailed/SMSed). Never raises into the caller."""
    from app.models.user import User
    try:
        for admin in User.query.filter_by(role='admin', is_active=True).all():
            db.session.add(Notification(user_id=admin.id, type='admin', title=title, body=body, link=link))
        db.session.commit()
    except Exception:
        db.session.rollback()
