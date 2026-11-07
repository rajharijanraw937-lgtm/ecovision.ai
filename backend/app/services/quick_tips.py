"""One-line recycling tips shown with a confident AI result (full guides live in recycling_guides)."""


def get_quick_tip(category):
    tips = {
        'plastic': 'Rinse and dry before recycling. Check local recycling rules for plastic types.',
        'paper': 'Keep dry and clean. Remove staples and plastic windows from envelopes.',
        'metal': 'Rinse food containers. Aluminium cans are highly recyclable.',
        'glass': 'Rinse thoroughly. Separate by color if required locally.',
        'cardboard': 'Flatten boxes. Remove tape and packaging fillers.',
        'organic': 'Compost food scraps and garden waste.',
        'textile': 'Donate wearable clothes. Use textile recycling bins for worn items.',
        'trash': 'This item may not be recyclable in standard streams. Check local guidelines.',
        'battery': 'Never put batteries in household bins. Take them to a battery or e-waste collection point.',
        'rubber': 'Rubber (tyres, slippers, erasers) is not accepted in normal dry waste in most cities. Tyres go to tyre dealers/recyclers; small rubber items to general waste unless a rubber collection exists.'
    }
    return tips.get(category, 'Follow local recycling guidelines.')
