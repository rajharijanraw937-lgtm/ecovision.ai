"""Rewards/gamification models: points ledger, image fingerprints, badges, challenges.

Balance is NEVER stored as a mutable counter -- it is always derived as the
sum of PointsLedger.points for a user (see rewards_service.get_balance).
"""
from app import db
from datetime import datetime


class PointsLedger(db.Model):
    __tablename__ = 'points_ledger'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    points = db.Column(db.Integer, nullable=False)
    reason_code = db.Column(db.String(50), nullable=False)  # e.g. 'detection', 'quiz', 'daily_challenge'
    reference_type = db.Column(db.String(30))  # 'prediction', 'quiz_attempt', 'challenge'
    reference_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'points': self.points,
            'reason_code': self.reason_code,
            'reference_type': self.reference_type,
            'reference_id': self.reference_id,
            'created_at': self.created_at.isoformat()
        }


class ImageFingerprint(db.Model):
    """Perceptual hash of uploaded images, used for anti-abuse duplicate detection."""
    __tablename__ = 'image_fingerprints'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id'))
    ahash = db.Column(db.String(16), nullable=False)  # 64-bit hash as hex string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class UserBadge(db.Model):
    __tablename__ = 'user_badges'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    code = db.Column(db.String(50), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('user_id', 'code', name='uq_user_badge'),)

    def to_dict(self):
        from app.services.rewards_badges import BADGES
        meta = BADGES.get(self.code, {})
        return {
            'code': self.code,
            'name': meta.get('name', self.code),
            'description': meta.get('description', ''),
            'icon': meta.get('icon', 'award'),
            'earned_at': self.earned_at.isoformat()
        }


class ChallengeCompletion(db.Model):
    """Records idempotent completion of a daily/weekly challenge for bonus points."""
    __tablename__ = 'challenge_completions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    challenge_code = db.Column(db.String(50), nullable=False)
    period_key = db.Column(db.String(20), nullable=False)  # e.g. '2026-11-04' or '2026-W45'
    awarded_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('user_id', 'challenge_code', 'period_key', name='uq_challenge_period'),)
