"""Curated daily eco/recycling tips. General good practice only - no statistics."""

DAILY_TIPS = [
    "Rinse food containers before recycling to avoid contaminating the batch.",
    "Flatten cardboard boxes so they take up less space in the recycling bin.",
    "Keep plastic bags out of kerbside recycling - they jam sorting machines.",
    "Remove bottle caps before recycling, or check local rules first.",
    "Compost fruit and vegetable scraps instead of sending them to landfill.",
    "Donate used clothing and textiles rather than throwing them away.",
    "Take old batteries to a dedicated e-waste or battery drop-off point.",
    "Buy products with minimal or recyclable packaging when possible.",
    "Reuse glass jars for storage before recycling them.",
    "Avoid single-use plastic cutlery - carry a reusable set instead.",
    "Break down pizza boxes and remove greasy liners before recycling.",
    "Store recyclables dry - wet paper and cardboard can't be recycled.",
    "Separate wet and dry waste at the source, as required under SWM Rules 2016.",
    "Repair appliances before replacing them when it's safe and practical.",
    "Use a reusable water bottle to cut down on single-use plastic.",
    "Check your local municipality's guidelines - accepted materials vary by area.",
    "Unplug chargers and devices when not in use to save energy.",
    "Choose rechargeable batteries over disposable ones where possible.",
    "Take reusable bags when shopping to avoid single-use plastic bags.",
    "Recycle e-waste only through authorised collection centres.",
    "Avoid mixing hazardous waste (chemicals, paint) with regular trash.",
    "Shred confidential paper before recycling, if your centre accepts it.",
    "Buy in bulk to reduce packaging waste over time.",
    "Label bins clearly at home to make sorting waste easier for everyone.",
    "Compost garden trimmings instead of bagging them for landfill.",
    "Choose glass or metal containers over plastic when shopping.",
    "Turn off lights and appliances when leaving a room to save energy.",
    "Fix leaky taps promptly to conserve water.",
    "Take metal cans to recycling after rinsing out food residue.",
    "Avoid contaminating recycling with items that can't be recycled locally.",
    "Use cloth napkins and towels instead of disposable paper ones.",
    "Properly dispose of medical and sharps waste through designated channels.",
    "Consider a home composting bin for organic kitchen waste.",
    "Check appliance energy ratings before buying new electronics.",
    "Share or borrow rarely used tools instead of buying new ones.",
    "Report illegal dumping of waste to local authorities.",
    "Use digital receipts and documents to reduce paper waste.",
    "Keep a small recycling bin near your desk to build good habits.",
    "Learn your local centre's rules for plastic film and bags.",
    "Support products made from recycled materials to close the loop.",
]


def get_tip_for_date(date_obj):
    """Deterministic tip selection based on calendar date (ordinal day)."""
    idx = date_obj.toordinal() % len(DAILY_TIPS)
    return DAILY_TIPS[idx]
