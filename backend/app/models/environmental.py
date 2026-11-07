from app import db
from datetime import datetime

class EnvironmentalRecord(db.Model):
    __tablename__ = 'environmental_records'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    category = db.Column(db.String(50))
    weight_kg = db.Column(db.Float, default=0.0)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    # "I Recycled This" disposal log (separate from AI detections; prediction_id only links where it came from)
    method = db.Column(db.String(30))
    quantity = db.Column(db.Integer)
    prediction_id = db.Column(db.Integer)

    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'weight_kg': self.weight_kg,
            'recorded_at': self.recorded_at.isoformat(),
            'method': self.method, 'quantity': self.quantity, 'prediction_id': self.prediction_id, 'notes': self.notes,
        }

class ModelVersion(db.Model):
    __tablename__ = 'model_versions'
    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.String(20), nullable=False)
    accuracy = db.Column(db.Float)
    dataset_name = db.Column(db.String(100))
    dataset_size = db.Column(db.Integer)
    training_epochs = db.Column(db.Integer)
    architecture = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    model_path = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'version': self.version,
            'accuracy': self.accuracy,
            'dataset_name': self.dataset_name,
            'dataset_size': self.dataset_size,
            'training_epochs': self.training_epochs,
            'architecture': self.architecture,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }
