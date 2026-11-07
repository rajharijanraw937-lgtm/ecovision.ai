"""Recycling status + short disposal instruction per AI category (full guides live in recycling_guides)."""

NON_RECYCLABLE = {'trash', 'uncertain', 'unknown', None}
SPECIAL = {'battery', 'e_waste'}

DISPOSAL = {
    'plastic': 'Empty and rinse, keep dry, then put in dry waste / recycling or sell clean bottles to a scrap dealer.',
    'paper': 'Keep clean and dry. Sell to a kabadiwala or put in dry waste. Soiled paper goes to wet/general waste.',
    'cardboard': 'Flatten, keep dry, remove tape and food. Kabadiwalas usually buy clean cardboard.',
    'metal': 'Rinse cans and containers. Metal scrap is bought by scrap dealers; never bin empty aerosols under pressure.',
    'glass': 'Rinse bottles and jars; wrap any broken glass in paper and label it before disposal.',
    'organic': 'Wet waste: compost at home or give to municipal wet-waste collection. Keep out of dry recyclables.',
    'textile': 'Donate wearable items; worn-out textiles go to textile recycling or collection drives.',
    'battery': 'Hazardous: never in household bins. Tape terminals and take to a battery / e-waste collection point.',
    'e_waste': 'Take to an authorised e-waste collection centre or brand take-back programme. Delete data first.',
    'rubber': 'Rubber, not plastic: tyres/tubes to a tyre dealer or recycler; small rubber items to general waste.',
    'trash': 'Not recyclable in normal streams: dispose in general (reject) waste. Check the guide before binning.',
}


def recycling_status(category):
    if category in SPECIAL:
        return 'special'
    if category in NON_RECYCLABLE:
        return 'non_recyclable'
    return 'recyclable'


def disposal_text(category):
    return DISPOSAL.get(category, 'Could not classify confidently. Upload a clearer photo or check the Recycling Guide.')
