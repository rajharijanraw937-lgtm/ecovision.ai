"""Web Push (VAPID) channel. Keys come from env VAPID_PRIVATE_KEY/VAPID_PUBLIC_KEY, or are generated once into
backend/instance/vapid.json for local development (that folder is git-ignored; never commit private keys)."""
import base64
import json
import os
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

KEY_FILE = os.path.join(os.path.dirname(__file__), '..', '..', 'instance', 'vapid.json')
_keys = {}


def _b64url(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b'=').decode()


def _generate():
    private = ec.generate_private_key(ec.SECP256R1())
    priv_raw = private.private_numbers().private_value.to_bytes(32, 'big')
    pub_raw = private.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    return {'private': _b64url(priv_raw), 'public': _b64url(pub_raw)}


def keys():
    if _keys:
        return _keys
    if os.environ.get('VAPID_PRIVATE_KEY') and os.environ.get('VAPID_PUBLIC_KEY'):
        _keys.update(private=os.environ['VAPID_PRIVATE_KEY'], public=os.environ['VAPID_PUBLIC_KEY'])
        return _keys
    path = os.path.abspath(KEY_FILE)
    if os.path.exists(path):
        with open(path) as f:
            _keys.update(json.load(f))
    else:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        _keys.update(_generate())
        with open(path, 'w') as f:
            json.dump(_keys, f)
        os.chmod(path, 0o600)
    return _keys


def subject():
    return os.environ.get('VAPID_SUBJECT', 'mailto:admin@ecovision.ai')


def send_push(subscription_info, title, body, link=None):
    """Returns 'ok', 'gone' (subscription expired → delete it) or raises on other errors."""
    from pywebpush import webpush, WebPushException
    payload = json.dumps({'title': title, 'body': body or '', 'url': link or '/dashboard/notifications'})
    try:
        webpush(subscription_info=subscription_info, data=payload, vapid_private_key=keys()['private'],
                vapid_claims={'sub': subject()}, ttl=86400, timeout=15)
        return 'ok'
    except WebPushException as exc:
        status = getattr(exc.response, 'status_code', None)
        if status in (404, 410):
            return 'gone'
        raise
