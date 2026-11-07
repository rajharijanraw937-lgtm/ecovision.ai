"""Turn raw OpenStreetMap elements into EcoVision place dicts. Pure functions, no network."""
import math


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    return r * 2 * math.asin(math.sqrt(a))


def _materials_from_tags(tags):
    materials = []
    mapping = {
        'recycling:plastic': 'Plastic', 'recycling:plastic_bottles': 'Plastic',
        'recycling:plastic_packaging': 'Plastic', 'recycling:paper': 'Paper',
        'recycling:cardboard': 'Cardboard', 'recycling:glass': 'Glass',
        'recycling:glass_bottles': 'Glass', 'recycling:scrap_metal': 'Metal',
        'recycling:cans': 'Metal', 'recycling:batteries': 'Batteries',
        'recycling:electrical_appliances': 'E-waste', 'recycling:electronics': 'E-waste',
    }
    for tag, label in mapping.items():
        if tags.get(tag) == 'yes' and label not in materials:
            materials.append(label)
    if tags.get('shop') == 'scrap_yard' or tags.get('industrial') == 'scrap_yard':
        if 'Scrap metal' not in materials:
            materials.append('Scrap metal')
    return materials


def _address_from_tags(tags):
    parts = []
    for key in ('addr:housenumber', 'addr:street', 'addr:suburb', 'addr:city', 'addr:postcode'):
        if tags.get(key):
            parts.append(tags[key])
    return ', '.join(parts) if parts else None


def normalize_element(element, user_lat, user_lon):
    tags = element.get('tags', {}) or {}
    if element['type'] == 'node':
        lat, lon = element.get('lat'), element.get('lon')
    else:
        center = element.get('center') or {}
        lat, lon = center.get('lat'), center.get('lon')
    if lat is None or lon is None:
        return None
    name = tags.get('name')
    name_missing = not bool(name)
    display_name = name or 'Recycling point (unnamed)'
    facility_type = 'recycling'
    if tags.get('shop') == 'scrap_yard' or tags.get('industrial') == 'scrap_yard':
        facility_type = 'scrap'
    elif tags.get('amenity') == 'waste_transfer_station' or tags.get('amenity') == 'waste_disposal':
        facility_type = 'collection'
    elif tags.get('amenity') == 'recycling':
        facility_type = tags.get('recycling_type', 'recycling')
    return {
        'id': f"osm:{element['type']}/{element['id']}",
        'name': display_name,
        'name_missing': name_missing,
        'lat': lat,
        'lon': lon,
        'distance_km': round(haversine_km(user_lat, user_lon, lat, lon), 2),
        'address': _address_from_tags(tags),
        'phone': tags.get('phone') or tags.get('contact:phone'),
        'opening_hours': tags.get('opening_hours'),
        'website': tags.get('website') or tags.get('contact:website'),
        'accepted_materials': _materials_from_tags(tags),
        'facility_type': facility_type,
        'osm_url': f"https://www.openstreetmap.org/{element['type']}/{element['id']}",
        'source': 'OpenStreetMap',
        'verified': False,
    }
