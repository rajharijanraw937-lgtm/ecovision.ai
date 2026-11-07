from app import db
from datetime import datetime

class QuizQuestion(db.Model):
    __tablename__ = 'quiz_questions'
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    options = db.Column(db.JSON)  # list of option strings
    correct_index = db.Column(db.Integer)
    explanation = db.Column(db.Text)
    category = db.Column(db.String(50))
    difficulty = db.Column(db.String(20), default='medium')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, include_answer=False):
        d = {
            'id': self.id,
            'question': self.question,
            'options': self.options,
            'category': self.category,
            'difficulty': self.difficulty
        }
        if include_answer:
            d['correct_index'] = self.correct_index
            d['explanation'] = self.explanation
        return d

class QuizAttempt(db.Model):
    __tablename__ = 'quiz_attempts'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    score = db.Column(db.Integer)
    total_questions = db.Column(db.Integer)
    answers = db.Column(db.JSON)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'score': self.score,
            'total_questions': self.total_questions,
            'percentage': round((self.score / self.total_questions) * 100, 1) if self.total_questions else 0,
            'completed_at': self.completed_at.isoformat()
        }
