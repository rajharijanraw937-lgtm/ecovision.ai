"""Recycling guide content: e-waste and batteries."""

GUIDES_DATA = {
    'e_waste': {
        'material_type': 'Electronic Waste',
        'is_recyclable': True,
        'items_included': ['old phones', 'laptops', 'chargers', 'cables', 'CFL/LED bulbs', 'tube lights', 'small appliances'],
        'preparation_steps': [
            'Back up and wipe personal data from phones/laptops before disposal',
            'Remove any batteries and dispose of them via the battery stream separately if possible',
            'Keep devices intact — do not dismantle casings at home (may contain hazardous parts)',
            'Take devices to an authorised e-waste collection centre or producer take-back point',
            'For bulk business e-waste, use a registered e-waste recycler/collection agency',
        ],
        'can_recycle': ['Phones, laptops, chargers and cables via authorised e-waste channels', 'CFL/LED bulbs and tube lights via bulb take-back/collection'],
        'cannot_recycle': ['E-waste in the general waste bin', 'E-waste in regular dry recycling (it needs specialised handling)'],
        'what_to_avoid': [
            'Throwing phones, chargers or bulbs into the general waste or dry recycling bin',
            'Dismantling devices yourself to extract parts (hazardous materials inside)',
            'Selling data-bearing devices without wiping personal data first',
        ],
        'common_mistakes': ['Storing old electronics indefinitely instead of recycling them', 'Mixing e-waste with scrap metal collection'],
        'disposal_locations': ['Authorised e-waste collection centre', 'Manufacturer/retailer take-back (EPR) point', 'Registered e-waste recycler'],
        'where_to_recycle': 'Authorised e-waste collection centres or manufacturer take-back programs — never the household general waste bin.',
        'recycled_products': ['Recovered metals (copper, gold, aluminium)', 'Reusable components', 'Refurbished devices'],
        'environmental_benefits': 'Proper e-waste recycling recovers valuable metals and prevents toxic substances such as lead and mercury from leaching into soil and water.',
        'region_notes': {
            'general': 'E-waste must be handled through specialised channels, not household bins.',
            'IN': 'Under the E-Waste (Management) Rules, 2022, e-waste must be deposited with authorised collection centres/recyclers or returned via producer Extended Producer Responsibility (EPR) take-back schemes, not mixed with household waste.',
            'AU': 'Most councils and many retailers offer dedicated e-waste drop-off points; some states ban e-waste from landfill.',
        },
        'sources': ['India: E-Waste (Management) Rules, 2022 (MoEFCC)'],
    },
    'battery': {
        'material_type': 'Household and Portable Batteries',
        'is_recyclable': True,
        'items_included': ['AA/AAA batteries', 'phone batteries', 'power banks', 'laptop batteries', 'button cells', 'car/e-bike batteries'],
        'preparation_steps': [
            'Do not puncture, crush or burn batteries',
            'Tape the terminals of single-use batteries to prevent short-circuiting in storage',
            'Store used batteries in a cool, dry container away from metal objects',
            'Take them to a battery collection point, electronics retailer, or dealer take-back counter',
            'For swollen, damaged or lithium batteries, handle with extra care and dispose only at an authorised point',
        ],
        'can_recycle': ['All household battery types via collection points (never landfill)'],
        'cannot_recycle': ['Batteries in general household waste bins', 'Batteries in dry/mixed recycling bins'],
        'what_to_avoid': [
            'Putting any battery type in household general waste or recycling bins (fire risk from short-circuiting)',
            'Puncturing, crushing or incinerating batteries',
            'Storing many loose batteries together without insulating terminals',
        ],
        'common_mistakes': ['Throwing dead batteries in the regular bin out of convenience', 'Not realising power banks and e-bike batteries count as batteries too'],
        'disposal_locations': ['Battery collection bin at electronics/retail stores', 'Dealer/producer take-back counter', 'Municipal hazardous-waste collection point'],
        'where_to_recycle': 'Dedicated battery collection points or retailer/dealer take-back — never the household bin, due to fire risk.',
        'recycled_products': ['Recovered metals (lead, lithium, cobalt, nickel)', 'New battery materials'],
        'environmental_benefits': 'Battery recycling recovers reusable metals and prevents toxic heavy metals and fire risks associated with landfill disposal.',
        'region_notes': {
            'general': 'Never put batteries in general or recycling bins — always use a collection point.',
            'IN': 'Under the Battery Waste Management Rules, 2022, batteries must not be disposed of in landfills; they must be returned to designated collection points or dealers under producer EPR obligations.',
            'AU': 'Councils and retailers (e.g. Battery World, Woolworths, Bunnings) run dedicated battery recycling drop-off points.',
        },
        'sources': ['India: Battery Waste Management Rules, 2022 (MoEFCC)'],
    },
}
