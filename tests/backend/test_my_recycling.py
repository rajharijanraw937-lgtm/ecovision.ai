"""I Recycled This log, monthly goals with progress, my corrections list, monthly report (JSON + PDF)."""
from datetime import datetime, timedelta
import pytest
from app import create_app, db
from app.models.user import User
from app.models.prediction import Prediction

MONTH = datetime.utcnow().strftime('%Y-%m')
TODAY = datetime.utcnow().strftime('%Y-%m-%d')


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(c, email='u@t.com', admin=False):
    c.post('/api/auth/register', json={'full_name': 'T P', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': 'Pune'})
    if admin:
        User.query.filter_by(email=email).first().role = 'admin'
        db.session.commit()
    return {'Authorization': 'Bearer ' + c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}


def test_log_validation_and_fields(client):
    h = _login(client)
    ok = client.post('/api/environmental/records', headers=h, json={'category': 'plastic', 'weight_kg': 1.5, 'quantity': 6, 'method': 'scrap_dealer', 'disposed_on': TODAY})
    assert ok.status_code == 201 and ok.json['data']['method'] == 'scrap_dealer' and ok.json['data']['quantity'] == 6
    future = (datetime.utcnow() + timedelta(days=2)).strftime('%Y-%m-%d')
    for bad in ({'method': 'burned'}, {'disposed_on': future}, {'quantity': 0}, {'disposed_on': 'yesterday'}):
        assert client.post('/api/environmental/records', headers=h, json={'category': 'plastic', 'weight_kg': 1, **bad}).status_code == 422


def test_goal_progress_counts_only_that_material_and_month(client):
    h = _login(client)
    g = client.post('/api/goals', headers=h, json={'month': MONTH, 'material': 'plastic', 'target_kg': 2}).json['data']
    assert g['done_kg'] == 0 and not g['achieved']
    client.post('/api/environmental/records', headers=h, json={'category': 'plastic', 'weight_kg': 1.5})
    client.post('/api/environmental/records', headers=h, json={'category': 'glass', 'weight_kg': 5})
    client.post('/api/goals', headers=h, json={'month': MONTH, 'target_kg': 4})  # all materials
    goals = client.get(f'/api/goals?month={MONTH}', headers=h).json['data']['goals']
    assert [(x['material'], x['done_kg'], x['percent']) for x in goals] == [('plastic', 1.5, 75), (None, 6.5, 100)]
    assert client.post('/api/goals', headers=h, json={'month': '2026-13', 'target_kg': 1}).status_code == 422
    assert client.post('/api/goals', headers=h, json={'month': MONTH, 'material': 'gold', 'target_kg': 1}).status_code == 422
    other = _login(client, 'o@t.com')
    assert client.delete(f"/api/goals/{g['id']}", headers=other).status_code == 404  # owner only
    assert client.delete(f"/api/goals/{g['id']}", headers=h).status_code == 200


def test_my_corrections_list(client):
    h = _login(client)
    p = Prediction(user_id=User.query.filter_by(email='u@t.com').first().id, image_filename='x.jpg', image_path='/nonexistent',
                   predicted_category='plastic', confidence=0.9, is_confident=True)
    db.session.add(p); db.session.commit()
    client.post('/api/feedback', headers=h, json={'prediction_id': p.id, 'correct_category': 'rubber'})
    rows = client.get('/api/feedback/mine', headers=h).json['data']
    assert [(r['predicted_category'], r['correct_category'], r['status']) for r in rows] == [('plastic', 'rubber', 'new')]
    assert client.get('/api/feedback/mine', headers=_login(client, 'o@t.com')).json['data'] == []


def test_monthly_report_json_pdf_and_admin_blocked(client):
    h = _login(client)
    client.post('/api/environmental/records', headers=h, json={'category': 'paper', 'weight_kg': 2, 'quantity': 3, 'method': 'recycling_centre'})
    r = client.get(f'/api/my-report?month={MONTH}', headers=h).json['data']
    assert r['recycled']['total_kg'] == 2 and r['recycled']['by_method'] == {'recycling_centre': 1} and r['impact']['basis_kg'] == 2
    pdf = client.get(f'/api/my-report/pdf?month={MONTH}', headers=h)
    assert pdf.status_code == 200 and pdf.data[:4] == b'%PDF'
    assert client.get('/api/my-report?month=bad', headers=h).status_code == 422
    assert client.get('/api/my-report', headers=_login(client, 'a@t.com', admin=True)).status_code == 403
