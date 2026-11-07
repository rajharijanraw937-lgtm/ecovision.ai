from datetime import datetime
from app import db


class RecyclingGoal(db.Model):
    """A monthly recycling target, e.g. 2 kg of plastic in 2026-11. material=None means all materials."""
    __tablename__ = 'recycling_goals'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    month = db.Column(db.String(7), nullable=False)  # YYYY-MM
    material = db.Column(db.String(30))
    target_kg = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {'id': self.id, 'month': self.month, 'material': self.material, 'target_kg': self.target_kg}
