"""Browser Web Push subscriptions (one row per browser/device)."""
from datetime import datetime
from app import db


class PushSubscription(db.Model):
    __tablename__ = 'push_subscriptions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    endpoint = db.Column(db.String(500), nullable=False, unique=True)
    p256dh = db.Column(db.String(255), nullable=False)
    auth = db.Column(db.String(255), nullable=False)
    user_agent = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def info(self):
        # pywebpush expects the browser's PushSubscription.toJSON() shape: keys nested under 'keys'
        return {'endpoint': self.endpoint, 'keys': {'p256dh': self.p256dh, 'auth': self.auth}}

    def to_dict(self):
        return {'id': self.id, 'user_agent': self.user_agent, 'created_at': self.created_at.isoformat()}
