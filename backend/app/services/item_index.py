"""Curated item -> category index with simple fuzzy/substring matching
and a few common Hindi-English synonyms, for the recycling item search."""

ITEM_INDEX = [
    # Rubber
    ('tyre', 'rubber', 'Return to a tyre dealer, retreader or authorised tyre recycler — never burn or dump.'),
    ('tire', 'rubber', 'Return to a tyre dealer, retreader or authorised tyre recycler — never burn or dump.'),
    ('tube', 'rubber', 'Inner tubes go to puncture shops / tyre recyclers or can be reused as straps.'),
    ('rubber slipper', 'rubber', 'Rubber, not plastic — reuse/repair, otherwise general waste unless rubber is collected.'),
    ('chappal', 'rubber', 'Rubber chappals are not plastic — repair or put in general waste.'),
    ('rubber glove', 'rubber', 'Clean gloves: general waste. Chemical-soiled gloves: follow hazardous-waste rules.'),
    ('rubber band', 'rubber', 'Reuse; otherwise general waste.'),
    ('eraser', 'rubber', 'Small rubber item — general waste.'),
    ('balloon', 'rubber', 'Latex balloons go to general waste; never release them outdoors.'),
    ('rubber mat', 'rubber', 'Large clean mats can go to rubber scrap buyers.'),
    # Plastic
    ('plastic bottle', 'plastic', 'Empty, rinse and recycle with dry plastic waste.'),
    ('pet bottle', 'plastic', 'Empty, rinse and recycle with dry plastic waste.'),
    ('milk pouch', 'plastic', 'Rinse and flatten; accepted as soft plastic in some programs.'),
    ('chips packet', 'plastic', 'Multi-layer plastic — hard to recycle; look for brand take-back.'),
    ('multi-layer plastic', 'plastic', 'Multi-layer packaging needs specialised recycling; avoid general bins.'),
    ('plastic bag', 'plastic', 'Do not put in kerbside bin — use supermarket soft-plastic drop-off.'),
    ('shampoo bottle', 'plastic', 'Empty and rinse before recycling.'),
    ('plastic cup', 'plastic', 'Rinse before recycling if accepted locally.'),
    ('bottle cap', 'plastic', 'Clean caps can usually be recycled with plastic.'),
    ('yogurt container', 'plastic', 'Rinse before recycling.'),
    ('bucket', 'plastic', 'Durable plastic — sell to scrap dealer or recycle if clean.'),
    ('toothbrush', 'trash', 'Mixed-material item — generally goes to general waste.'),
    ('straw', 'plastic', 'Small plastic item, often not accepted in kerbside recycling.'),
    ('polystyrene', 'trash', 'Usually not accepted in standard recycling; avoid if possible.'),
    ('bubble wrap', 'plastic', 'Reuse where possible; soft-plastic drop-off otherwise.'),
    # Paper
    ('newspaper', 'paper', 'Keep dry and bundle for recycling.'),
    ('akhbaar', 'paper', 'Hindi for newspaper — keep dry and recycle or sell to scrap buyer.'),
    ('magazine', 'paper', 'Remove plastic sleeve before recycling.'),
    ('office paper', 'paper', 'Remove staples/clips where possible.'),
    ('envelope', 'paper', 'Plastic windows are usually fine in small quantities.'),
    ('receipt', 'trash', 'Thermal/carbon paper is usually not recyclable.'),
    ('notebook', 'paper', 'Remove any plastic/metal spiral binding first if possible.'),
    # Cardboard
    ('cardboard box', 'cardboard', 'Flatten and keep dry before recycling.'),
    ('pizza box', 'cardboard', 'Tear off and recycle only the clean, grease-free parts.'),
    ('tetra pak', 'cardboard', 'Rinse and flatten cartons before recycling.'),
    ('cereal box', 'cardboard', 'Flatten before placing in dry recycling.'),
    ('egg carton', 'cardboard', 'Recyclable if clean; otherwise compostable if paper-based.'),
    ('shoe box', 'cardboard', 'Flatten before recycling.'),
    # Metal
    ('aluminium can', 'metal', 'Rinse before recycling; do not crush if collected loose.'),
    ('tin can', 'metal', 'Rinse and remove lid, place lid inside can.'),
    ('steel utensils', 'metal', 'Sell to scrap dealer or recycle as metal.'),
    ('foil', 'metal', 'Clean foil can be recycled with metal.'),
    ('bottle opener', 'metal', 'Recycle with metal scrap.'),
    ('aerosol can', 'metal', 'Must be completely empty before recycling (fire risk otherwise).'),
    # Glass
    ('glass bottle', 'glass', 'Rinse and remove the lid before recycling.'),
    ('glass jar', 'glass', 'Rinse and remove the lid before recycling.'),
    ('broken glass', 'glass', 'Wrap safely before disposal to protect waste handlers.'),
    ('mirror', 'glass', 'Not recyclable with bottle glass — dispose as general waste.'),
    ('drinking glass', 'glass', 'Different glass type — usually not recyclable with bottles.'),
    # Organic
    ('food scraps', 'organic', 'Compost or place in wet-waste/green bin.'),
    ('tea leaves', 'organic', 'Compostable — place in wet-waste/organics bin.'),
    ('coconut shell', 'organic', 'Compostable; can also be used as biomass fuel.'),
    ('vegetable peel', 'organic', 'Compostable — place in wet-waste/organics bin.'),
    ('eggshell', 'organic', 'Compostable — place in wet-waste/organics bin.'),
    ('garden waste', 'organic', 'Compost at home or use council green bin.'),
    # Textile
    ('clothes', 'textile', 'Donate if wearable, otherwise take to textile recycling.'),
    ('shoes', 'textile', 'Donate if wearable, otherwise take to textile recycling.'),
    ('bedsheet', 'textile', 'Donate if wearable, otherwise recycle as textile.'),
    ('towel', 'textile', 'Reuse as cleaning rag, or textile-recycle if worn out.'),
    # E-waste
    ('old phone', 'e_waste', 'Wipe data and take to an authorised e-waste collection point.'),
    ('mobile phone', 'e_waste', 'Wipe data and take to an authorised e-waste collection point.'),
    ('laptop', 'e_waste', 'Wipe data and take to an authorised e-waste collection point.'),
    ('charger', 'e_waste', 'Take to an e-waste collection point, not general waste.'),
    ('cable', 'e_waste', 'Take to an e-waste collection point, not general waste.'),
    ('bulb', 'e_waste', 'CFL/LED bulbs need e-waste/bulb take-back, not general bins.'),
    ('cfl', 'e_waste', 'Contains hazardous material — use bulb take-back collection.'),
    ('tube light', 'e_waste', 'Take to e-waste/bulb collection point, handle carefully.'),
    ('printer', 'e_waste', 'Take to an authorised e-waste collection point.'),
    ('router', 'e_waste', 'Take to an authorised e-waste collection point.'),
    # Battery
    ('battery', 'battery', 'Never bin — take to a battery collection point or dealer.'),
    ('aa battery', 'battery', 'Tape terminals and take to a battery collection point.'),
    ('phone battery', 'battery', 'Take to a battery/e-waste collection point.'),
    ('power bank', 'battery', 'Take to a battery/e-waste collection point; do not puncture.'),
    ('laptop battery', 'battery', 'Take to a battery/e-waste collection point.'),
    ('button cell', 'battery', 'Small but hazardous — use battery collection point, keep from children.'),
    ('car battery', 'battery', 'Return to a dealer/collection point — contains lead and acid.'),
    # Trash / hazardous household
    ('diaper', 'trash', 'Wrap and dispose of as general waste.'),
    ('sanitary pad', 'trash', 'Wrap separately and dispose of as general waste.'),
    ('medicine strip', 'trash', 'Return to a pharmacy take-back if available, else general waste.'),
    ('cigarette butt', 'trash', 'Not recyclable — dispose as general waste.'),
    ('ceramic', 'trash', 'Not recyclable with glass — dispose as general waste.'),
    ('kabad', 'metal', 'Hindi term for scrap — generally sellable metal/mixed scrap.'),
]


def search_items(query):
    """Case-insensitive substring + simple token match over the curated item index."""
    q = (query or '').strip().lower()
    if not q:
        return []
    tokens = q.split()
    results = []
    seen = set()
    for item, category, note in ITEM_INDEX:
        item_l = item.lower()
        match = q in item_l or any(tok in item_l for tok in tokens if len(tok) > 2)
        if match and item not in seen:
            seen.add(item)
            results.append({'item': item, 'category': category, 'note': note})
    return results
