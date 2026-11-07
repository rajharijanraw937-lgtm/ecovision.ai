"""Local cleanup events: create, list, RSVP, cancel."""
from datetime import datetime
from flask import Blueprint, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from app import db
from app.models.user import User, UserProfile
from app.models.community_event import CleanupEvent, EventRSVP
from app.utils.helpers import success_response, error_response, log_activity
from app.services.community_moderation import validate_content

blueprint = Blueprint('community_events', __name__)
URL_PREFIX = '/api/community/events'
NOTIFY_CAP = 200


def _parse_dt(value):
    try:
        return datetime.fromisoformat(str(value).replace('Z', ''))
    except (TypeError, ValueError):
        return None


def _notify_city(event):
    try:
        from app.services.notification_service import notify
    except ImportError:
        return
    if not event.city:
        return
    rows = db.session.query(UserProfile.user_id).filter(
        func.lower(UserProfile.city) == event.city.strip().lower(), UserProfile.user_id != event.created_by
    ).limit(NOTIFY_CAP).all()
    for (uid,) in rows:
        try:
            notify(uid, 'event', f'Cleanup event in {event.city}: {event.title}',
                   f"{event.start_at.strftime('%d %b %Y, %H:%M')} — {event.address or event.city}", '/dashboard/community')
        except Exception as exc:  # notifications must never block event creation
            current_app.logger.warning(f'event notify failed: {exc}')


@blueprint.route('/', methods=['GET'])
@jwt_required()
def list_events():
    uid = int(get_jwt_identity())
    viewer = User.query.get(uid)
    q = CleanupEvent.query.filter(CleanupEvent.end_at >= datetime.utcnow())
    if viewer.role != 'admin':
        q = q.filter(CleanupEvent.status != 'hidden')
    city = (request.args.get('city') or '').strip()
    if city:
        q = q.filter(func.lower(CleanupEvent.city) == city.lower())
    events = q.order_by(CleanupEvent.start_at.asc()).limit(100).all()
    return success_response('Events retrieved', [e.to_dict(viewer_id=uid) for e in events])


@blueprint.route('/', methods=['POST'])
@jwt_required()
def create_event():
    uid = int(get_jwt_identity())
    user = User.query.get(uid)
    d = request.get_json() or {}
    title, desc = (d.get('title') or '').strip(), (d.get('description') or '').strip()
    start, end = _parse_dt(d.get('start_at')), _parse_dt(d.get('end_at'))
    if not title or len(title) > 120:
        return error_response('Title is required (max 120 characters)', 422)
    if not (d.get('city') or '').strip():
        return error_response('City is required', 422)
    if not start or not end or end <= start:
        return error_response('Valid start and end date/time are required (end after start)', 422)
    if start < datetime.utcnow():
        return error_response('Event must start in the future', 422)
    problem = validate_content(f'{title} {desc}', user)
    if problem:
        return error_response(problem, 422)
    cap = d.get('max_participants')
    event = CleanupEvent(created_by=uid, title=title, description=desc[:2000], city=d['city'].strip()[:100],
                         address=(d.get('address') or '').strip()[:255], latitude=d.get('latitude'), longitude=d.get('longitude'),
                         start_at=start, end_at=end, max_participants=int(cap) if cap else None)
    db.session.add(event)
    db.session.commit()
    log_activity(uid, 'create_event', 'event', event.id)
    _notify_city(event)
    return success_response('Event created', event.to_dict(viewer_id=uid), 201)


@blueprint.route('/<int:event_id>/rsvp', methods=['POST'])
@jwt_required()
def rsvp(event_id):
    uid = int(get_jwt_identity())
    event = CleanupEvent.query.get_or_404(event_id)
    if event.status != 'scheduled':
        return error_response('This event is not open for RSVPs', 400)
    if event.rsvps.filter_by(user_id=uid).first():
        return error_response('You have already joined this event', 409)
    if event.max_participants and event.rsvps.count() >= event.max_participants:
        return error_response('This event is full', 409)
    db.session.add(EventRSVP(event_id=event_id, user_id=uid))
    db.session.commit()
    return success_response('You have joined the event', event.to_dict(viewer_id=uid))


@blueprint.route('/<int:event_id>/rsvp', methods=['DELETE'])
@jwt_required()
def cancel_rsvp(event_id):
    uid = int(get_jwt_identity())
    event = CleanupEvent.query.get_or_404(event_id)
    r = event.rsvps.filter_by(user_id=uid).first()
    if not r:
        return error_response('You have not joined this event', 404)
    db.session.delete(r)
    db.session.commit()
    return success_response('RSVP cancelled', event.to_dict(viewer_id=uid))


@blueprint.route('/<int:event_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_event(event_id):
    uid = int(get_jwt_identity())
    user = User.query.get(uid)
    event = CleanupEvent.query.get_or_404(event_id)
    if event.created_by != uid and user.role != 'admin':
        return error_response('Only the organiser or an admin can cancel this event', 403)
    event.status = 'cancelled'
    db.session.commit()
    return success_response('Event cancelled', event.to_dict(viewer_id=uid))
