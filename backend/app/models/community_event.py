from app import db
from datetime import datetime


class CleanupEvent(db.Model):
    __tablename__ = 'community_events'
    id = db.Column(db.Integer, primary_key=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    city = db.Column(db.String(100))
    address = db.Column(db.String(255))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    start_at = db.Column(db.DateTime, nullable=False)
    end_at = db.Column(db.DateTime, nullable=False)
    max_participants = db.Column(db.Integer)
    status = db.Column(db.String(20), default='scheduled')  # scheduled | cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    rsvps = db.relationship('EventRSVP', backref='event', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self, viewer_id=None):
        rsvp_count = self.rsvps.count()
        return {
            'id': self.id,
            'created_by': self.created_by,
            'title': self.title,
            'description': self.description,
            'city': self.city,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'start_at': self.start_at.isoformat(),
            'end_at': self.end_at.isoformat(),
            'max_participants': self.max_participants,
            'rsvp_count': rsvp_count,
            'is_full': bool(self.max_participants) and rsvp_count >= self.max_participants,
            'status': self.status,
            'is_mine': viewer_id == self.created_by,
            'rsvped_by_me': self.rsvps.filter_by(user_id=viewer_id).first() is not None if viewer_id else False,
            'created_at': self.created_at.isoformat()
        }


class EventRSVP(db.Model):
    __tablename__ = 'community_event_rsvps'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('community_events.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('event_id', 'user_id'),)
