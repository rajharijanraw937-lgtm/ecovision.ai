from app import db
from datetime import datetime


class Challenge(db.Model):
    __tablename__ = 'community_challenges'
    id = db.Column(db.Integer, primary_key=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    target_category = db.Column(db.String(50))  # null = any category
    target_count = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    participants = db.relationship('ChallengeParticipant', backref='challenge', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self, progress=None, participant_count=None, joined=False):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'target_category': self.target_category,
            'target_count': self.target_count,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'participant_count': participant_count if participant_count is not None else self.participants.count(),
            'progress': progress or 0,
            'joined': joined,
            'created_at': self.created_at.isoformat()
        }


class ChallengeParticipant(db.Model):
    __tablename__ = 'community_challenge_participants'
    id = db.Column(db.Integer, primary_key=True)
    challenge_id = db.Column(db.Integer, db.ForeignKey('community_challenges.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('challenge_id', 'user_id'),)
