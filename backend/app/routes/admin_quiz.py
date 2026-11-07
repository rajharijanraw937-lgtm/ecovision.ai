"""Admin quiz-question management (the quiz serves the first 10 questions by id)."""
from flask import Blueprint, request
from app import db
from app.models.quiz import QuizQuestion
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, log_activity

blueprint = Blueprint('admin_quiz', __name__)
URL_PREFIX = '/api/admin/quiz'


def _validate(d):
    options = [str(o).strip() for o in (d.get('options') or []) if str(o).strip()]
    q = (d.get('question') or '').strip()
    try:
        correct = int(d.get('correct_index'))
    except (TypeError, ValueError):
        correct = -1
    if not q or len(options) < 2 or not 0 <= correct < len(options):
        return None, 'A question, at least 2 options and a valid correct answer are required'
    return {'question': q, 'options': options, 'correct_index': correct, 'explanation': (d.get('explanation') or '').strip() or None,
            'category': (d.get('category') or '').strip() or None, 'difficulty': d.get('difficulty') if d.get('difficulty') in ('easy', 'medium', 'hard') else 'medium'}, None


@blueprint.route('', methods=['GET'])
@admin_required
def list_questions(admin):
    return success_response('Questions', [q.to_dict(include_answer=True) for q in QuizQuestion.query.order_by(QuizQuestion.id).all()])


@blueprint.route('', methods=['POST'])
@admin_required
def create(admin):
    data, err = _validate(request.get_json() or {})
    if err:
        return error_response(err, 422)
    q = QuizQuestion(**data)
    db.session.add(q)
    db.session.commit()
    log_activity(admin.id, 'admin_create_quiz_question', 'quiz_question', q.id)
    return success_response('Question added', q.to_dict(include_answer=True), 201)


@blueprint.route('/<int:qid>', methods=['PUT'])
@admin_required
def update(admin, qid):
    q = QuizQuestion.query.get_or_404(qid)
    data, err = _validate(request.get_json() or {})
    if err:
        return error_response(err, 422)
    for k, v in data.items():
        setattr(q, k, v)
    db.session.commit()
    return success_response('Question updated', q.to_dict(include_answer=True))


@blueprint.route('/<int:qid>', methods=['DELETE'])
@admin_required
def delete(admin, qid):
    q = QuizQuestion.query.get_or_404(qid)
    db.session.delete(q)
    db.session.commit()
    log_activity(admin.id, 'admin_delete_quiz_question', 'quiz_question', qid)
    return success_response('Question deleted')
