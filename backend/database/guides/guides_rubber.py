"""Recycling guide content: rubber (tyres, tubes, slippers, gloves, erasers, rubber bands)."""

GUIDES_DATA = {
    'rubber': {
        'material_type': 'Rubber Items and Waste Tyres',
        'is_recyclable': True,
        'items_included': ['tyres and tubes', 'rubber slippers / chappals', 'rubber gloves', 'rubber bands', 'erasers', 'rubber mats', 'hoses'],
        'preparation_steps': [
            'Separate rubber from other materials (remove metal rims, fabric linings, plastic parts where possible)',
            'Keep rubber dry and free of oil, food and chemicals',
            'Reuse first: worn tyres for planters or retreading, old tubes for straps and repairs',
            'Take tyres and tubes to a tyre dealer, retreader, puncture shop or tyre recycler',
            'Small rubber items (bands, erasers, gloves): put in general/reject waste unless your city collects rubber separately',
        ],
        'can_recycle': ['Car, bike and truck tyres (dealers, retreaders, tyre recyclers)', 'Inner tubes', 'Large clean rubber mats and hoses at rubber scrap buyers'],
        'cannot_recycle': ['Rubber in the dry-plastic stream — it is a different material', 'Oily or chemically contaminated rubber gloves', 'Burning rubber (toxic smoke, illegal in many places)'],
        'what_to_avoid': [
            'Burning tyres or rubber — releases toxic smoke',
            'Dumping tyres in open land or drains; they collect water and breed mosquitoes',
            'Mixing rubber with plastic recyclables',
        ],
        'common_mistakes': ['Treating rubber slippers as plastic', 'Throwing old tyres in the municipal bin instead of returning them to a dealer'],
        'disposal_locations': ['Tyre dealer / retreader / puncture shop', 'Authorised tyre recycler', 'Kabadiwala (some buy tyres and tubes)', 'General (reject) waste for small items'],
        'where_to_recycle': 'Tyres and tubes: tyre dealers, retreaders and authorised tyre recyclers. Small rubber items usually go to general waste.',
        'recycled_products': ['Crumb rubber for playground and sports surfaces', 'Rubberised road material', 'Rubber mats and flooring', 'Retreaded tyres'],
        'environmental_benefits': 'Reusing and recycling rubber keeps bulky, long-lasting tyres out of landfills and open dumps, reduces the risk of tyre fires and mosquito breeding, and recovers material for new products.',
        'region_notes': {
            'general': 'Rubber recycling is mostly organised around tyres; small household rubber items rarely have a separate collection.',
            'IN': 'India introduced Extended Producer Responsibility (EPR) for waste tyres under the Hazardous and Other Wastes (Management and Transboundary Movement) Amendment Rules, 2022 — tyre producers must arrange collection and recycling, so dealers and authorised recyclers take back old tyres. Open burning of tyres is prohibited.',
            'AU': 'Tyre retailers usually accept old tyres for a small fee and pass them to accredited recyclers (Tyre Stewardship Australia).',
        },
        'sources': ['India: Hazardous and Other Wastes (Management and Transboundary Movement) Amendment Rules, 2022 — EPR for waste tyres (MoEFCC)'],
    },
}
