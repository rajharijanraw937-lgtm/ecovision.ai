"""EcoVision's own centres (admin-added or user-suggested, admin-verified) in the shared place shape."""
from app.models.recycling_centre import RecyclingCentre
from app.services.osm_normalize import haversine_km

TYPE_MATERIALS = {
    'scrap': ('scrap', 'metal', 'kabad'), 'ewaste': ('e-waste', 'electronic', 'battery'), 'battery': ('battery',),
    'plastic': ('plastic',), 'paper': ('paper', 'cardboard'), 'metal': ('metal', 'scrap'), 'glass': ('glass',),
    'collection': ('collection', 'general', 'organic', 'wet'),
}


def _hours(value):
    if isinstance(value, dict):
        return '; '.join(f'{k}: {v}' for k, v in value.items())
    return value or None


def _matches(materials, facility_type):
    if facility_type == 'all':
        return True
    keys = TYPE_MATERIALS.get(facility_type, ())
    return any(k in m.lower() for m in materials for k in keys)


def centres_nearby(lat, lon, radius_km, facility_type='all'):
    """Only verified centres are public; unreviewed user suggestions stay hidden until an admin verifies them."""
    places = []
    for c in RecyclingCentre.query.filter_by(is_verified=True).all():
        if c.latitude is None or c.longitude is None:
            continue
        distance = haversine_km(lat, lon, c.latitude, c.longitude)
        materials = [m.material_name for m in c.materials]
        if distance > radius_km or not _matches(materials, facility_type):
            continue
        suggested = (c.data_source or '').startswith('user_suggestion')
        places.append({
            'id': f'db:{c.id}', 'name': c.name, 'name_missing': False, 'lat': c.latitude, 'lon': c.longitude,
            'distance_km': round(distance, 2), 'address': c.address, 'phone': c.phone,
            'opening_hours': _hours(c.opening_hours), 'website': c.website, 'accepted_materials': materials,
            'facility_type': 'scrap' if any('scrap' in m.lower() or 'kabad' in m.lower() for m in materials) else 'recycling',
            'osm_url': None, 'source': 'Community suggestion (verified)' if suggested else 'EcoVision admin', 'verified': True,
        })
    return places
