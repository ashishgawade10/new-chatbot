"""Generic keyword search across the airport's database tables.

Supports case-insensitive partial matching plus a small synonym map so that
"washroom", "toilet", and "restroom" all find the same facility category.
"""

from sqlalchemy import or_
from backend.models import Facility, Restaurant, Shop, Airline

# Maps a user-facing search term to the category value(s) stored in the DB.
SYNONYMS = {
    "washroom": ["washroom", "restroom", "toilet"],
    "restroom": ["washroom", "restroom", "toilet"],
    "toilet": ["washroom", "restroom", "toilet"],
    "bathroom": ["washroom", "restroom", "toilet"],
    "money exchange": ["currency_exchange"],
    "currency exchange": ["currency_exchange"],
    "forex": ["currency_exchange"],
    "cash machine": ["atm"],
    "atm": ["atm"],
    "food": ["restaurant", "cafe", "fast_food"],
    "eat": ["restaurant", "cafe", "fast_food"],
    "medical": ["medical_centre", "pharmacy"],
    "doctor": ["medical_centre"],
    "prayer": ["prayer_room"],
    "charging": ["charging_station"],
    "lost": ["lost_and_found"],
}


def expand_categories(term: str):
    term = term.lower().strip()
    return SYNONYMS.get(term, [term])


def search_facilities(query: str, terminal_id: int = None, category: str = None,
                       airport_id: int = None, limit: int = 10):
    q = Facility.query
    if airport_id:
        q = q.filter(Facility.airport_id == airport_id)
    if terminal_id:
        q = q.filter(Facility.terminal_id == terminal_id)

    if category:
        cats = expand_categories(category)
        q = q.filter(or_(*[Facility.category.ilike(f"%{c}%") for c in cats]))
    elif query:
        like = f"%{query}%"
        cats = expand_categories(query)
        cat_filters = [Facility.category.ilike(f"%{c}%") for c in cats]
        q = q.filter(or_(Facility.name.ilike(like), Facility.description.ilike(like), *cat_filters))

    return q.limit(limit).all()


def search_restaurants(query: str = None, terminal_id: int = None, category: str = None,
                        min_rating: float = None, airport_id: int = None, limit: int = 10):
    q = Restaurant.query
    if airport_id:
        q = q.filter(Restaurant.airport_id == airport_id)
    if terminal_id:
        q = q.filter(Restaurant.terminal_id == terminal_id)
    if category:
        q = q.filter(Restaurant.category.ilike(f"%{category}%"))
    if query:
        like = f"%{query}%"
        q = q.filter(or_(Restaurant.name.ilike(like), Restaurant.category.ilike(like),
                          Restaurant.description.ilike(like)))
    if min_rating:
        q = q.filter(Restaurant.rating >= min_rating)
    return q.order_by(Restaurant.rating.desc().nullslast()).limit(limit).all()


def search_shops(query: str = None, terminal_id: int = None, category: str = None,
                  airport_id: int = None, limit: int = 10):
    q = Shop.query
    if airport_id:
        q = q.filter(Shop.airport_id == airport_id)
    if terminal_id:
        q = q.filter(Shop.terminal_id == terminal_id)
    if category:
        q = q.filter(Shop.category.ilike(f"%{category}%"))
    if query:
        like = f"%{query}%"
        q = q.filter(or_(Shop.name.ilike(like), Shop.category.ilike(like), Shop.description.ilike(like)))
    return q.limit(limit).all()


def search_airlines(query: str, airport_id: int = None, limit: int = 10):
    like = f"%{query}%"
    q = Airline.query.filter(or_(Airline.name.ilike(like), Airline.code.ilike(like)))
    if airport_id:
        q = q.filter(Airline.airport_id == airport_id)
    return q.limit(limit).all()


def global_search(query: str, limit: int = 5):
    """Used by GET /api/search — searches across every category at once."""
    return {
        "facilities": [f.to_dict() for f in search_facilities(query, limit=limit)],
        "restaurants": [r.to_dict() for r in search_restaurants(query, limit=limit)],
        "shops": [s.to_dict() for s in search_shops(query, limit=limit)],
        "airlines": [a.to_dict() for a in search_airlines(query, limit=limit)],
    }
