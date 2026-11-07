"""Admin settings: validation, override changes the AI decision, reset restores calibrated thresholds, upload size limit."""
import io
import cv2
import numpy as np
import pytest
from app import create_app, db
from app.services import prediction_service


@pytest.fixture
def client(tmp_path, monkeypatch):
    app = create_app('testing')
    app.config['UPLOAD_FOLDER'] = str(tmp_path)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(c, email, admin=False):
    c.post('/api/auth/register', json={'full_name': 'Set User', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    if admin:
        from app.models.user import User
        User.query.filter_by(email=email).first().role = 'admin'
        db.session.commit()
    return {'Authorization': 'Bearer ' + c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}


def test_settings_validation_override_and_reset(client):
    u, a = _login(client, 'u@t.com'), _login(client, 'a@t.com', admin=True)
    assert client.get('/api/admin/settings', headers=u).status_code == 403
    assert client.put('/api/admin/settings', headers=a, json={'ai.confidence_threshold': 1.5}).status_code == 422
    assert client.put('/api/admin/settings', headers=a, json={'nope': 1}).status_code == 422
    r = client.put('/api/admin/settings', headers=a, json={'ai.confidence_threshold': 0.9, 'ai.margin_threshold': 0.5})
    eff = r.json['data']['effective']
    assert (eff['confidence_threshold'], eff['margin_threshold'], eff['source']) == (0.9, 0.5, 'admin override')
    from app.services.settings_service import thresholds
    assert thresholds(0.65, 0.35) == (0.9, 0.5, 'admin override')
    client.put('/api/admin/settings', headers=a, json={'ai.confidence_threshold': '', 'ai.margin_threshold': None})
    assert client.get('/api/admin/settings', headers=a).json['data']['effective']['source'] == 'calibrated'


def test_override_changes_is_confident(monkeypatch):
    """A 0.8 top score with 0.7 margin is confident by default but not with a 0.9 admin threshold."""
    from app.services import settings_service
    monkeypatch.setattr(settings_service, 'get', lambda k: {'ai.confidence_threshold': 0.9, 'ai.margin_threshold': None}.get(k))
    conf, margin, _ = settings_service.thresholds(prediction_service.CONFIDENCE_THRESHOLD, prediction_service.MARGIN_THRESHOLD)
    assert not (0.8 >= conf and 0.7 >= margin)


def test_upload_limit_setting(client):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    client.put('/api/admin/settings', headers=a, json={'uploads.max_mb': 1})
    big = cv2.imencode('.png', (np.random.default_rng(0).random((900, 900, 3)) * 255).astype(np.uint8))[1].tobytes()
    assert len(big) > 1024 * 1024
    r = client.post('/api/predict/image', headers=u, data={'image': (io.BytesIO(big), 'big.png')}, content_type='multipart/form-data')
    assert r.status_code == 400 and '1 MB limit' in r.json['message']
