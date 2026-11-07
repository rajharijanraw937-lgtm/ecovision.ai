"""Feedback review workflow: approve/reject, user notifications, curated dataset copy, summary."""
import os
import pytest
from app import create_app, db
from app.models.user import User
from app.models.prediction import Prediction
from app.models.feedback import PredictionFeedback


@pytest.fixture
def client(tmp_path, monkeypatch):
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        from app.routes import feedback_admin
        monkeypatch.setattr(feedback_admin, 'CURATED_ROOT', str(tmp_path / 'curated'))
        yield app.test_client()
        db.drop_all()


def _login(c, email, admin=False):
    c.post('/api/auth/register', json={'full_name': 'Test Person', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': 'Pune'})
    if admin:
        User.query.filter_by(email=email).first().role = 'admin'
        db.session.commit()
    return {'Authorization': 'Bearer ' + c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}


def _uid(email):
    return User.query.filter_by(email=email).first().id


def _make_feedback(client, user_headers, tmp_path, category='plastic', correct='rubber'):
    img = tmp_path / 'img.jpg'
    img.write_bytes(b'fakejpegbytes')
    p = Prediction(user_id=_uid('u@t.com'), image_filename='img.jpg', image_path=str(img),
                    predicted_category=category, confidence=0.91, is_confident=True)
    db.session.add(p); db.session.commit()
    client.post('/api/feedback', headers=user_headers, json={'prediction_id': p.id, 'correct_category': correct, 'note': 'looks like rubber'})
    fb = PredictionFeedback.query.filter_by(prediction_id=p.id).first()
    return p, fb


def test_approve_flow_notifies_user_and_sets_fields(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _, fb = _make_feedback(client, u, tmp_path)
    r = client.post(f'/api/feedback/admin/{fb.id}/review', headers=a, json={'decision': 'approve', 'note': 'Agreed'})
    assert r.status_code == 200
    data = r.json['data']
    assert data['status'] == 'approved' and data['review_note'] == 'Agreed' and data['reviewed_by'] == _uid('a@t.com')
    assert data['reviewed_at'] is not None
    titles = [n['title'] for n in client.get('/api/notifications/', headers=u).json['data']['items']]
    assert 'Your correction was approved' in titles


def test_reject_requires_note(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _, fb = _make_feedback(client, u, tmp_path)
    r = client.post(f'/api/feedback/admin/{fb.id}/review', headers=a, json={'decision': 'reject'})
    assert r.status_code == 422
    r2 = client.post(f'/api/feedback/admin/{fb.id}/review', headers=a, json={'decision': 'reject', 'note': 'Not matching'})
    assert r2.status_code == 200 and r2.json['data']['status'] == 'rejected'
    titles = [n['title'] for n in client.get('/api/notifications/', headers=u).json['data']['items']]
    assert 'Your correction was not approved' in titles


def test_review_requires_decision(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _, fb = _make_feedback(client, u, tmp_path)
    assert client.post(f'/api/feedback/admin/{fb.id}/review', headers=a, json={}).status_code == 422


def test_non_admin_forbidden(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _, fb = _make_feedback(client, u, tmp_path)
    assert client.post(f'/api/feedback/admin/{fb.id}/review', headers=u, json={'decision': 'approve'}).status_code == 403
    assert client.get('/api/feedback/admin', headers=u).status_code == 403
    assert client.get('/api/feedback/admin/dataset-summary', headers=u).status_code == 403


def test_dataset_add_only_after_approval_and_is_idempotent(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _, fb = _make_feedback(client, u, tmp_path, category='plastic', correct='rubber')
    assert client.post(f'/api/feedback/admin/{fb.id}/dataset', headers=a).status_code == 409
    client.post(f'/api/feedback/admin/{fb.id}/review', headers=a, json={'decision': 'approve'})
    r = client.post(f'/api/feedback/admin/{fb.id}/dataset', headers=a)
    assert r.status_code == 200 and r.json['data']['in_dataset'] is True
    from app.routes import feedback_admin
    dest = os.path.join(feedback_admin.CURATED_ROOT, 'rubber')
    assert os.path.isdir(dest) and len(os.listdir(dest)) == 1
    r2 = client.post(f'/api/feedback/admin/{fb.id}/dataset', headers=a)
    assert r2.status_code == 200 and len(os.listdir(dest)) == 1


def test_dataset_add_404_when_image_missing(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    p, fb = _make_feedback(client, u, tmp_path)
    client.post(f'/api/feedback/admin/{fb.id}/review', headers=a, json={'decision': 'approve'})
    os.remove(p.image_path)
    assert client.post(f'/api/feedback/admin/{fb.id}/dataset', headers=a).status_code == 404


def test_dataset_summary_counts(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _, fb = _make_feedback(client, u, tmp_path, category='plastic', correct='rubber')
    client.post(f'/api/feedback/admin/{fb.id}/review', headers=a, json={'decision': 'approve'})
    client.post(f'/api/feedback/admin/{fb.id}/dataset', headers=a)
    r = client.get('/api/feedback/admin/dataset-summary', headers=a)
    assert r.status_code == 200
    assert r.json['data']['counts'] == {'rubber': 1} and r.json['data']['total'] == 1
    assert 'manual' in r.json['data']['note'].lower()


def test_admin_list_includes_review_context(client, tmp_path):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _, fb = _make_feedback(client, u, tmp_path)
    item = client.get('/api/feedback/admin', headers=a).json['data']['items'][0]
    assert item['user_email'] == 'u@t.com' and item['confidence'] == 91.0 and item['note'] == 'looks like rubber'
