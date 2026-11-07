"""Recycling guide content: textile and general waste (trash)."""

GUIDES_DATA = {
    'textile': {
        'material_type': 'Clothing, Linen and Fabric Items',
        'is_recyclable': True,
        'items_included': ['clothes', 'shoes', 'towels', 'bedsheets', 'bags'],
        'preparation_steps': [
            'Sort items: wearable/clean for reuse, worn-out for textile recycling',
            'Wash and dry items before donating',
            'Pair shoes together and bag items to keep them clean and dry',
            'Donate wearable clothing to a charity shop, clothing bin or local collection drive',
            'Take damaged or worn textiles to a textile recycler or take-back program',
        ],
        'can_recycle': ['Clean wearable clothing and shoes (donate)', 'Worn/torn fabric (textile recycling)'],
        'cannot_recycle': ['Clothes/fabric in the regular dry recycling bin', 'Wet, mouldy or heavily soiled items'],
        'what_to_avoid': [
            'Putting clothes or fabric in the kerbside dry-recycling bin — textiles jam sorting machinery',
            'Donating wet, mouldy or heavily soiled items (these usually end up in landfill)',
            'Leaving bags beside full donation bins exposed to rain',
        ],
        'common_mistakes': ['Treating clothing bins as a dumping ground for damaged items', 'Mixing textiles with dry recyclables'],
        'disposal_locations': ['Charity shop / clothing donation bin', 'Textile recycling collection point', 'Raddi/kabadiwala (cloth buyer, India)'],
        'where_to_recycle': 'Charity shops and donation bins for wearable items; dedicated textile recycling points for worn-out fabric.',
        'recycled_products': ['Second-hand clothing', 'Cleaning rags', 'Insulation and padding', 'Recycled fibre for new yarn'],
        'environmental_benefits': 'Reusing clothing extends its life and avoids the water, energy and chemicals needed to make new garments; recycling worn textiles keeps them out of landfill.',
        'region_notes': {
            'general': 'Prefer donation/reuse over disposal wherever an item is still wearable.',
            'IN': 'Old clothes are commonly sold by weight to kabadiwalas/raddiwalas, exchanged for utensils, or donated directly to those in need; some NGOs run dedicated clothing collection drives.',
            'AU': 'Charity bins (e.g. Salvos, Vinnies) and some retailer take-back programs accept clothing for reuse or recycling.',
        },
        'sources': [],
    },
    'trash': {
        'material_type': 'General / Residual Waste',
        'is_recyclable': False,
        'items_included': ['diapers', 'sanitary pads', 'broken ceramics', 'cigarette butts', 'multi-layer wrappers', 'medicine strips'],
        'preparation_steps': [
            'Double-check whether any part of the item is recyclable and separate it first',
            'Bag general waste securely to prevent litter',
            'Place in the general waste bin',
            'Take hazardous items (batteries, chemicals, paint, e-waste) to a dedicated drop-off instead',
        ],
        'can_recycle': [],
        'cannot_recycle': ['Diapers and sanitary waste', 'Multi-layer/laminated wrappers', 'Broken ceramics and mixed-material items'],
        'what_to_avoid': [
            'Putting batteries or electronics in the general waste bin (fire and toxic-leak risk)',
            '"Wish-cycling" — putting non-recyclable items in the recycling bin, which contaminates the whole load',
            'Disposing of chemicals, paint or medical sharps in household bins',
        ],
        'common_mistakes': ['Wish-cycling non-recyclable items hoping they get sorted out', 'Mixing sanitary/medical waste with dry recyclables'],
        'disposal_locations': ['General/residual waste bin', 'Household hazardous waste collection point for chemicals, paint and sharps'],
        'where_to_recycle': 'General waste bin. Hazardous items should go to a dedicated collection point, not the household bin.',
        'recycled_products': [],
        'environmental_benefits': 'This category is generally not recyclable. Reducing use of mixed-material and single-use items is the most effective way to cut residual waste.',
        'region_notes': {
            'general': 'When in doubt about an item, check locally rather than guessing — incorrect sorting contaminates recycling streams.',
            'IN': 'Sanitary and diaper waste should be wrapped separately and marked, and handed over as part of "domestic hazardous waste" where municipal rules distinguish it, rather than mixed with wet or dry waste.',
            'AU': 'Goes in the red-lid general waste bin; household chemical collection events handle hazardous residual items.',
        },
        'sources': [],
    },
}
