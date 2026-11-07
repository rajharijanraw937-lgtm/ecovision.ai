"""Serve the built React app (frontend/dist) from Flask, so one port gives the website + /api (production-style deploy).

Only active when frontend/dist exists (run `npm run build` in frontend/). API paths are never swallowed: unknown /api/* stays a JSON 404.
"""
import os
from flask import Blueprint, send_from_directory, abort

DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'frontend', 'dist'))
blueprint = Blueprint('spa', __name__)
URL_PREFIX = ''


@blueprint.route('/', defaults={'path': ''})
@blueprint.route('/<path:path>')
def spa(path):
    if path.startswith('api/') or not os.path.isfile(os.path.join(DIST, 'index.html')):
        abort(404)
    full = os.path.join(DIST, path)
    if path and os.path.isfile(full) and os.path.commonpath([DIST, os.path.abspath(full)]) == DIST:
        return send_from_directory(DIST, path)  # hashed JS/CSS/images
    return send_from_directory(DIST, 'index.html')  # client-side routes: /login, /admin/login, /dashboard/...
