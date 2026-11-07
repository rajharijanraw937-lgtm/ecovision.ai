from app import db
from datetime import datetime

class Prediction(db.Model):
    __tablename__ = 'predictions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    image_filename = db.Column(db.String(255), nullable=False)
    image_path = db.Column(db.String(500))
    predicted_category = db.Column(db.String(50))
    confidence = db.Column(db.Float)
    top_predictions = db.Column(db.JSON)  # [{category, confidence}, ...]
    is_confident = db.Column(db.Boolean, default=True)
    source = db.Column(db.String(20), default='upload')  # 'upload' or 'camera'
    weight_kg = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'image_filename': self.image_filename,
            'predicted_category': self.predicted_category,
            'confidence': round(self.confidence * 100, 2) if self.confidence else None,
            'top_predictions': self.top_predictions,
            'is_confident': self.is_confident,
            'source': self.source,
            'weight_kg': self.weight_kg,
            'created_at': self.created_at.isoformat()
        }
