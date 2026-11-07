"""Avatar upload validation: fake images, oversize files, valid PNG round-trip."""
import io
import pytest
from PIL import Image
from app import create_app, db


@pytest.fixture
def client(tmp_path):
    app = create_app('testing')
    app.config['UPLOAD_FOLDER'] = str(tmp_path)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


@pytest.fixture
def auth(client):
    client.post('/api/auth/register', json={'full_name': 'Avatar User', 'email': 'av@t.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    r = client.post('/api/auth/login', json={'email': 'av@t.com', 'password': 'Test@1234'})
    return {'Authorization': f"Bearer {r.json['data']['token']}"}


def _png(size=(64, 64)):
    buf = io.BytesIO()
    Image.new('RGB', size, (20, 120, 60)).save(buf, format='PNG')
    buf.seek(0)
    return buf


def test_rejects_non_image_renamed_png(client, auth):
    r = client.post('/api/auth/avatar', headers=auth, data={'avatar': (io.BytesIO(b'<?php echo 1; ?>'), 'evil.png')}, content_type='multipart/form-data')
    assert r.status_code == 422


def test_rejects_oversize(client, auth):
    big = io.BytesIO(b'\x89PNG' + b'0' * (2 * 1024 * 1024 + 10))
    r = client.post('/api/auth/avatar', headers=auth, data={'avatar': (big, 'big.png')}, content_type='multipart/form-data')
    assert r.status_code == 413


def test_accepts_valid_png_and_serves_it(client, auth):
    r = client.post('/api/auth/avatar', headers=auth, data={'avatar': (_png(), 'me.png')}, content_type='multipart/form-data')
    assert r.status_code == 200
    url = r.json['data']['profile']['avatar_url']
    got = client.get(url, headers=auth)
    assert got.status_code == 200 and got.data[:4] == b'\x89PNG'
    assert client.get(url).status_code == 401
