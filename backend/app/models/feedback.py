"""User corrections of AI predictions ("this is actually rubber") — approved/rejected by admins; approved ones can be copied to a curated dataset for a future, manual retraining."""
from datetime import datetime
from app import db


class PredictionFeedback(db.Model):
    __tablename__ = 'prediction_feedback'
    id = db.Column(db.Integer, primary_key=True)
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id'), nullable=False, unique=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    predicted_category = db.Column(db.String(50))
    correct_category = db.Column(db.String(50), nullable=False)
    note = db.Column(db.String(300))
    status = db.Column(db.String(20), default='new', nullable=False, index=True)  # new | approved | rejected
    review_note = db.Column(db.String(500))
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    reviewed_at = db.Column(db.DateTime)
    in_dataset = db.Column(db.Boolean, default=False, nullable=False)  # copied into ml/datasets/curated after approval
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            'id': self.id, 'prediction_id': self.prediction_id, 'user_id': self.user_id,
            'predicted_category': self.predicted_category, 'correct_category': self.correct_category,
            'note': self.note, 'status': self.status, 'created_at': self.created_at.isoformat(),
            'review_note': self.review_note, 'reviewed_by': self.reviewed_by, 'in_dataset': self.in_dataset,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
        }
