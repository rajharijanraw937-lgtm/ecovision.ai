"""Per-user privacy/notification preferences."""
from app import db
from datetime import datetime


class UserPreference(db.Model):
    __tablename__ = 'user_preferences'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True, index=True)
    leaderboard_opt_in = db.Column(db.Boolean, default=False, nullable=False)
    notify_daily_reminder = db.Column(db.Boolean, default=True, nullable=False)
    notify_challenges = db.Column(db.Boolean, default=True, nullable=False)
    notify_achievements = db.Column(db.Boolean, default=True, nullable=False)
    notify_events = db.Column(db.Boolean, default=True, nullable=False)
    notify_info = db.Column(db.Boolean, default=True, nullable=False)
    email_enabled = db.Column(db.Boolean, default=False, nullable=False, server_default=db.false())  # opt-in channel
    push_enabled = db.Column(db.Boolean, default=False, nullable=False, server_default=db.false())
    sms_enabled = db.Column(db.Boolean, default=False, nullable=False, server_default=db.false())
    notify_email = db.Column(db.String(120))  # optional: send email notifications here instead of the login email
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'leaderboard_opt_in': self.leaderboard_opt_in,
            'notify_daily_reminder': self.notify_daily_reminder,
            'notify_challenges': self.notify_challenges,
            'notify_achievements': self.notify_achievements,
            'notify_events': self.notify_events,
            'notify_info': self.notify_info,
            'email_enabled': self.email_enabled,
            'push_enabled': self.push_enabled,
            'sms_enabled': self.sms_enabled,
            'notify_email': self.notify_email,
        }

    @staticmethod
    def get_or_create(user_id):
        pref = UserPreference.query.filter_by(user_id=user_id).first()
        if pref:
            return pref
        # Several components request preferences at once on page load; if another request created the
        # row first, the unique constraint fires — roll back and use that row instead of returning a 500.
        from sqlalchemy.exc import IntegrityError
        try:
            pref = UserPreference(user_id=user_id)
            db.session.add(pref)
            db.session.commit()
            return pref
        except IntegrityError:
            db.session.rollback()
            return UserPreference.query.filter_by(user_id=user_id).first()
