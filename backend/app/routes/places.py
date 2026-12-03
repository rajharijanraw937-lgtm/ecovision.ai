from datetime import datetime
from flask import Blueprint, request
from app.services import osm_service, google_places
from app.services.osm_service import OverpassError, VALID_TYPES
from app.services.places_db import centres_nearby
from app.utils.helpers import success_response, error_response

blueprint = Blueprint('places', __name__)
URL_PREFIX = '/api/places'

MAX_RADIUS_KM = 25
DEFAULT_RADIUS_KM = 5


def _db_centres_nearby(lat, lon, radius_km, facility_type='all'):
    return centres_nearby(lat, lon, radius_km, facility_type)


@blueprint.route('/sources', methods=['GET'])
def sources():
    return success_response('Place sources', {
        'openstreetmap': True, 'ecovision': True, 'google_places': bool(google_places.api_key()),
    })


def _gather(lat, lon, radius_km, facility_type):
    warnings, used, stale_note = [], ['OpenStreetMap (ODbL)', 'EcoVision verified centres'], None
    try:
        osm_places = osm_service.search_nearby(lat, lon, radius_km, facility_type)
    except OverpassError as exc:
        if exc.stale:  # public server busy: better to show the last good result than an empty map
            osm_places, age = exc.stale
            when = f'{age // 1440} day(s) ago' if age >= 1440 else f'{age} min ago'
            used.append(f'saved OpenStreetMap results ({when})')
            stale_note = f'The public map server is busy, so these are saved OpenStreetMap results from {when}.'
        else:
            osm_places = []
            warnings.append('OpenStreetMap (Overpass) did not respond in time. Please try again shortly.')

    google = []
    if google_places.api_key():
        used.append('Google Maps')
        try:
            google = google_places.search_nearby(lat, lon, radius_km, facility_type)
        except Exception as exc:  # a Google outage/quota error must not hide the other sources
            warnings.append(f'Google Places unavailable: {str(exc)[:120]}')

    db_places = _db_centres_nearby(lat, lon, radius_km, facility_type)
    all_places = sorted(osm_places + google + db_places, key=lambda p: p['distance_km'])
    return all_places, warnings, used, stale_note


MATERIALS = ('plastic', 'paper', 'metal', 'glass')


def _widen(lat, lon, radius_km, facility_type):
    """Larger radius first; for a material filter, then general recycling centres and scrap dealers (kabadiwalas buy most dry waste)."""
    steps = [(r, facility_type) for r in (10, MAX_RADIUS_KM) if r > radius_km]
    if facility_type in MATERIALS:
        steps += [(r, 'all') for r in (radius_km, 10, MAX_RADIUS_KM) if r >= radius_km]
    found = None
    for r, t in steps:
        places = _gather(lat, lon, r, t)[0]
        if places:
            found = (places, r, t)
        if len(places) >= 3:  # enough to choose from; otherwise keep widening but remember this result
            break
    if found:
        places, r, t = found
        what = 'places' if t == facility_type else f'general recycling centres and scrap dealers (none on the map are tagged for {facility_type} specifically — call to confirm they accept it)'
        return places, r, f'Nothing within {radius_km:g} km, so showing {what} within {r:g} km.'
    return [], radius_km, None


@blueprint.route('/nearby', methods=['GET'])
def nearby():
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    radius_km = request.args.get('radius_km', DEFAULT_RADIUS_KM, type=float)
    facility_type = request.args.get('type', 'all')

    if lat is None or lon is None:
        return error_response('lat and lon query parameters are required')
    if facility_type not in VALID_TYPES:
        return error_response(f"Invalid type. Must be one of: {', '.join(VALID_TYPES)}")
    radius_km = max(0.1, min(radius_km, MAX_RADIUS_KM))

    all_places, warnings, used, stale_note = _gather(lat, lon, radius_km, facility_type)
    if warnings and not all_places and len(warnings) == (2 if google_places.api_key() else 1):
        return error_response(' '.join(warnings), 502)
    if not all_places and not warnings:  # OSM is sparse in Indian cities: widen honestly instead of showing an empty map
        all_places, radius_km, note = _widen(lat, lon, radius_km, facility_type)
        if note:
            warnings.append(note)
    shown_km = radius_km
    message = 'Nearby facilities retrieved'
    if not all_places:
        message = (f'No recycling facilities found within {radius_km} km. Try a larger radius or another area. '
                   'Know a local kabadiwala or centre? Use "Suggest a place" to add it.')
    return success_response(message, {
        'places': all_places,
        'radius_km': shown_km,  # may be wider than requested after _widen
        'source': ' + '.join(used),
        'fetched_at': datetime.utcnow().isoformat(),
        'providers': {'openstreetmap': True, 'google_places': bool(google_places.api_key()), 'verified_centres': True},
        'warning': ' '.join(warnings + [stale_note] if stale_note else warnings) or None,
    })


@blueprint.route('/geocode', methods=['GET'])
def geocode_endpoint():
    q = request.args.get('q', '').strip()
    if not q:
        return error_response('q query parameter is required')
    try:
        results = osm_service.geocode(q)
    except Exception as exc:
        return error_response(f'Could not reach geocoding service. Please try again shortly. ({exc})', 502)
    return success_response('Geocoding results', results)
