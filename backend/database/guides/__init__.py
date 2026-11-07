"""Aggregated recycling guide and category data for all waste classes."""
from database.guides.categories import ALL_CATEGORIES
from database.guides.guides_plastic_paper import GUIDES_DATA as _PLASTIC_PAPER
from database.guides.guides_metal_glass import GUIDES_DATA as _METAL_GLASS
from database.guides.guides_cardboard_organic import GUIDES_DATA as _CARDBOARD_ORGANIC
from database.guides.guides_textile_trash import GUIDES_DATA as _TEXTILE_TRASH
from database.guides.guides_ewaste_battery import GUIDES_DATA as _EWASTE_BATTERY
from database.guides.guides_rubber import GUIDES_DATA as _RUBBER

ALL_GUIDES = {
    **_PLASTIC_PAPER,
    **_METAL_GLASS,
    **_CARDBOARD_ORGANIC,
    **_TEXTILE_TRASH,
    **_EWASTE_BATTERY,
    **_RUBBER,
}

__all__ = ['ALL_CATEGORIES', 'ALL_GUIDES']
