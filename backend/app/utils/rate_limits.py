"""Rate-limit keys. Requests arrive through a reverse proxy, so the client IP comes from X-Forwarded-For (ProxyFix in app factory)."""
from flask import request
from flask_limiter.util import get_remote_address

LOGIN = '15 per minute'      # per client IP + email: slows password guessing without hurting real users
REGISTER = '30 per hour'     # per client IP: stops mass account creation
PREDICT = '60 per minute'    # per client IP: inference is the most expensive endpoint


def login_key():
    email = ((request.get_json(silent=True) or {}).get('email') or '').strip().lower()[:120]
    return f'{get_remote_address()}|{email}'
