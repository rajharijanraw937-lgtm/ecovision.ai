from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.recycling_centre import RecyclingCentre, CentreMaterial
from app.models.activity_log import SavedCentre
from app.utils.helpers import success_response, error_response, paginate_query
import math

centres_bp = Blueprint('centres', __name__)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

@centres_bp.route('/', methods=['GET'])
def get_centres():
    page = request.args.get('page', 1, type=int)
    city = request.args.get('city', '')
    material = request.args.get('material', '')
    query = RecyclingCentre.query.filter_by(is_verified=True)  # unreviewed suggestions stay private
    if city:
        query = query.filter(RecyclingCentre.city.ilike(f'%{city}%'))
    if material:
        query = query.join(CentreMaterial).filter(CentreMaterial.material_name.ilike(f'%{material}%'))
    result = paginate_query(query, page)
    result['items'] = [c.to_dict() for c in result['items']]
    return success_response('Centres retrieved', result)

@centres_bp.route('/nearby', methods=['GET'])
def get_nearby_centres():
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    radius = request.args.get('radius', 25, type=float)
    material = request.args.get('material', '')
    if lat is None or lon is None:
        return error_response('Latitude and longitude are required')
    lat_delta = radius / 111.0
    lon_delta = radius / (111.0 * math.cos(math.radians(lat)))
    query = RecyclingCentre.query.filter(
        RecyclingCentre.is_verified.is_(True),
        RecyclingCentre.latitude.between(lat - lat_delta, lat + lat_delta),
        RecyclingCentre.longitude.between(lon - lon_delta, lon + lon_delta)
    )
    if material:
        query = query.join(CentreMaterial).filter(CentreMaterial.material_name.ilike(f'%{material}%'))
    centres = query.all()
    result = []
    for c in centres:
        d = c.to_dict()
        d['distance_km'] = round(haversine(lat, lon, c.latitude, c.longitude), 2)
        result.append(d)
    result.sort(key=lambda x: x['distance_km'])
    if not result:
        return success_response('No recycling centres found in this area. Try expanding your search radius or search a different location.', [])
    return success_response('Nearby centres retrieved', result)

@centres_bp.route('/<int:centre_id>', methods=['GET'])
def get_centre(centre_id):
    centre = RecyclingCentre.query.filter_by(id=centre_id, is_verified=True).first()
    if not centre:
        return error_response('Centre not found', 404)
    return success_response('Centre retrieved', centre.to_dict())

@centres_bp.route('/favourites', methods=['POST'])
@jwt_required()
def save_favourite():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    centre_id = data.get('centre_id')
    if not centre_id:
        return error_response('centre_id required')
    existing = SavedCentre.query.filter_by(user_id=user_id, centre_id=centre_id).first()
    if existing:
        return error_response('Already saved', 409)
    saved = SavedCentre(user_id=user_id, centre_id=centre_id)
    db.session.add(saved)
    db.session.commit()
    return success_response('Centre saved to favourites', saved.to_dict(), 201)

@centres_bp.route('/favourites/<int:centre_id>', methods=['DELETE'])
@jwt_required()
def remove_favourite(centre_id):
    user_id = int(get_jwt_identity())
    saved = SavedCentre.query.filter_by(user_id=user_id, centre_id=centre_id).first_or_404()
    db.session.delete(saved)
    db.session.commit()
    return success_response('Removed from favourites')
