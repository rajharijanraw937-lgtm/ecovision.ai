"""One recorded evaluation run of a model version (imported from ml/evaluation output, never typed in by hand)."""
from datetime import datetime
from app import db


class ModelEvaluation(db.Model):
    __tablename__ = 'model_evaluations'
    id = db.Column(db.Integer, primary_key=True)
    model_version_id = db.Column(db.Integer, db.ForeignKey('model_versions.id'), nullable=False, index=True)
    evaluated_at = db.Column(db.DateTime, nullable=False)
    test_size = db.Column(db.Integer, nullable=False)
    accuracy = db.Column(db.Float, nullable=False)
    macro_precision = db.Column(db.Float)
    macro_recall = db.Column(db.Float)
    macro_f1 = db.Column(db.Float)
    report = db.Column(db.JSON)  # full eval json: confusion matrix, per-class metrics, method
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('model_version_id', 'evaluated_at', name='uq_eval_run'),)

    def to_dict(self):
        return {'id': self.id, 'model_version_id': self.model_version_id, 'evaluated_at': self.evaluated_at.isoformat(),
                'test_size': self.test_size, 'accuracy': self.accuracy, 'macro_precision': self.macro_precision,
                'macro_recall': self.macro_recall, 'macro_f1': self.macro_f1, 'report': self.report}
