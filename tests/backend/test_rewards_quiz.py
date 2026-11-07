"""Rewards: points for new confident images only, duplicate detection, quiz scoring/anti-abuse, leaderboard privacy."""
import io
import json
import numpy as np
import cv2
import pytest
from app import create_app, db
from app.models.quiz import QuizQuestion
import app.routes.predict as predict_routes

CONFIDENT = {'category': 'plastic', 'confidence': 0.95, 'is_confident': True, 'top_predictions': [], 'recycling_tip': ''}


@pytest.fixture
def client(tmp_path, monkeypatch):
    app = create_app('testing')
    app.config['UPLOAD_FOLDER'] = str(tmp_path)
    monkeypatch.setattr(predict_routes, 'classify_image', lambda path: dict(CONFIDENT))
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(client, email='r@t.com'):
    client.post('/api/auth/register', json={'full_name': 'Riya Sharma', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    r = client.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'})
    return {'Authorization': f"Bearer {r.json['data']['token']}"}


def _jpg(seed):
    rng = np.random.default_rng(seed)
    img = (rng.random((64, 64, 3)) * 255).astype(np.uint8)
    return io.BytesIO(cv2.imencode('.jpg', img)[1].tobytes())


def _upload(client, h, buf):
    return client.post('/api/predict/image', headers=h, data={'image': (buf, 'w.jpg')}, content_type='multipart/form-data')


def test_new_image_earns_points_and_duplicate_does_not(client):
    h = _login(client)
    first = _upload(client, h, _jpg(1)).json['data']['reward']
    assert first['points_awarded'] == 10
    dup = _upload(client, h, _jpg(1)).json['data']['reward']
    assert dup['points_awarded'] == 0 and 'Duplicate' in dup['reason']
    assert client.get('/api/rewards/summary', headers=h).json['data']['points'] >= 10


def test_low_confidence_earns_nothing(client, monkeypatch):
    monkeypatch.setattr(predict_routes, 'classify_image', lambda p: {**CONFIDENT, 'confidence': 0.3, 'is_confident': False, 'category': 'uncertain'})
    h = _login(client)
    assert _upload(client, h, _jpg(2)).json['data']['reward']['points_awarded'] == 0


def test_quiz_scores_against_full_set_and_points_once_per_day(client):
    h = _login(client)
    for i in range(3):
        db.session.add(QuizQuestion(question=f'Q{i}', options=['a', 'b'], correct_index=1, explanation='x'))
    db.session.commit()
    qs = client.get('/api/rewards/quiz-questions', headers=h).json['data']
    assert all('correct_index' not in q for q in qs)
    one_answer = client.post('/api/rewards/quiz-attempt', headers=h, json={'answers': {str(qs[0]['id']): 1}}).json['data']
    assert one_answer['attempt']['score'] == 1 and one_answer['attempt']['total_questions'] == 3
    again = client.post('/api/rewards/quiz-attempt', headers=h, json={'answers': {str(q['id']): 1 for q in qs}}).json['data']
    assert again['attempt']['score'] == 3 and again['points_awarded'] == 0
    assert len(client.get('/api/rewards/quiz-history', headers=h).json['data']) == 2


def test_leaderboard_is_opt_in_and_hides_email(client):
    h = _login(client)
    _upload(client, h, _jpg(3))
    assert client.get('/api/rewards/leaderboard?period=all', headers=h).json['data']['entries'] == []
    client.put('/api/rewards/preferences', headers=h, json={'leaderboard_opt_in': True})
    body = client.get('/api/rewards/leaderboard?period=all', headers=h)
    assert body.json['data']['entries'][0]['display_name'] == 'Riya S.'
    assert 'r@t.com' not in json.dumps(body.json)


def test_notifications_are_private(client):
    ha, hb = _login(client, 'a@t.com'), _login(client, 'b@t.com')
    _upload(client, ha, _jpg(4))  # first detection badge -> notification for A
    notes = client.get('/api/notifications/', headers=ha).json['data']['items']
    assert notes, 'badge notification expected'
    nid = notes[0]['id']
    assert client.post(f'/api/notifications/{nid}/read', headers=hb).status_code == 404
    assert client.delete(f'/api/notifications/{nid}', headers=hb).status_code == 404
    assert client.post('/api/notifications/broadcast', headers=hb, json={'title': 'x', 'body': 'y'}).status_code == 403
