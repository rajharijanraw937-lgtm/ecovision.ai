"""Environmental impact factors per kg of material recycled (or composted) instead of landfilled.

Source: US EPA Waste Reduction Model (WARM) v16, Dec 2023 — "Documentation Chapters for Greenhouse Gas
Emission, Energy and Economic Factors Used in WARM", net-emissions summary exhibits (MTCO2E per short ton),
fetched 2026-11-06 from https://www.epa.gov/waste-reduction-model/documentation-chapters-emissions-energy-and-economic-factors-used-waste

Formula: co2e avoided (kg per kg) = (landfilling EF - recycling/composting EF) [MTCO2E/short ton] * 1000 / 907.18474
(1 short ton = 907.18474 kg). WARM reflects US conditions; values for India will differ — shown as estimates only.
Energy and water factors were not taken from WARM here, so they are None and the UI reports "not available".
Materials without a verified factor (textile, battery, trash) are excluded from totals, never guessed.
"""
KG_PER_SHORT_TON = 907.18474
WARM_CONTAINERS = ('EPA WARM v16 (Dec 2023), Containers, Packaging & Non-Durable Goods chapter',
                   'https://www.epa.gov/system/files/documents/2023-12/warm_containers_packaging_and_non-durable_goods_materials_v16_dec.pdf')
WARM_ORGANICS = ('EPA WARM v16 (Dec 2023), Organic Materials chapter',
                 'https://www.epa.gov/system/files/documents/2023-12/warm_organic_materials_v16_dec.pdf')
WARM_TIRES = ('EPA WARM v16 (Dec 2023), Tires chapter',
              'https://www.epa.gov/system/files/documents/2023-12/warm_tires_v16_dec.pdf')
UNVERIFIED_NOTE = 'No verified factor in the EPA WARM chapters used; excluded from estimates.'


def _avoided(landfill, recycle):
    return round((landfill - recycle) * 1000 / KG_PER_SHORT_TON, 4)


def _f(material, landfill, recycle, src, basis):
    return {'material': material, 'co2e_kg_per_kg': _avoided(landfill, recycle), 'energy_kwh_per_kg': None,
            'water_l_per_kg': None, 'source': f'{src[0]} — {src[1]}',
            'notes': f'{basis}: landfilling {landfill} vs recycling/composting {recycle} MTCO2E/short ton.'}


def _none(material):
    return {'material': material, 'co2e_kg_per_kg': None, 'energy_kwh_per_kg': None,
            'water_l_per_kg': None, 'source': None, 'notes': UNVERIFIED_NOTE}


IMPACT_FACTORS = {
    'glass': _f('glass', 0.02, -0.28, WARM_CONTAINERS, 'Exhibit 1-4 Glass'),
    'metal': _f('metal', 0.02, -4.39, WARM_CONTAINERS, 'Exhibit 2-7 Mixed Metals'),
    'paper': _f('paper', 0.07, -3.55, WARM_CONTAINERS, 'Exhibit 3-7 Mixed Paper (general)'),
    'cardboard': _f('cardboard', 0.18, -3.14, WARM_CONTAINERS, 'Exhibit 3-7 Corrugated Containers'),
    'plastic': _f('plastic', 0.02, -0.93, WARM_CONTAINERS, 'Exhibit 5-3 Mixed Plastics'),
    'organic': _f('organic', 0.50, -0.15, WARM_ORGANICS, 'Exhibit 1-10 Food Waste, composting vs landfilling'),
    'rubber': _f('rubber', 0.02, -0.38, WARM_TIRES, 'Exhibit 1-4 Tires (applies to tyre rubber; other rubber items may differ)'),
    'textile': _none('textile'),
    'battery': _none('battery'),
    'trash': _none('trash'),
}

RECYCLABLE_CATEGORIES = {'cardboard', 'glass', 'metal', 'organic', 'paper', 'plastic', 'textile', 'rubber'}
SPECIAL_HANDLING_CATEGORIES = {'battery', 'e_waste'}
NON_RECYCLABLE_CATEGORIES = {'trash', 'uncertain', 'unknown'}


def classify_category(category):
    """Return 'recyclable' | 'special' | 'non_recyclable' for a predicted category."""
    cat = (category or 'unknown').lower()
    if cat in SPECIAL_HANDLING_CATEGORIES:
        return 'special'
    if cat in NON_RECYCLABLE_CATEGORIES:
        return 'non_recyclable'
    return 'recyclable'


def get_factor(material):
    return IMPACT_FACTORS.get((material or '').lower())


def estimate_impact_for_weight(material, weight_kg):
    """CO2e/energy/water estimate for a weight; None values + excluded=True when no verified factor exists."""
    factor = get_factor(material) or {}
    co2e, energy, water = factor.get('co2e_kg_per_kg'), factor.get('energy_kwh_per_kg'), factor.get('water_l_per_kg')
    return {
        'material': material,
        'weight_kg': round(weight_kg, 3),
        'co2e_kg': round(co2e * weight_kg, 3) if co2e is not None else None,
        'energy_kwh': round(energy * weight_kg, 3) if energy is not None else None,
        'water_l': round(water * weight_kg, 3) if water is not None else None,
        'factor_source': factor.get('source'),
        'excluded': co2e is None,
    }
