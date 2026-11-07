from app import db
from datetime import datetime


class ImpactGoal(db.Model):
    """Per-user monthly recycling weight goal (kg), auto-imported model."""
    __tablename__ = 'impact_goals'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    monthly_kg_goal = db.Column(db.Float, default=10.0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'monthly_kg_goal': self.monthly_kg_goal,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
