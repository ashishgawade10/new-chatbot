"""Main chatbot brain: intent -> data lookup (database first, API second) -> response.

Data priority, per project spec:
  1. Verified airport database
  2. Live external API (only for things that are inherently live: weather, flight status)
  3. Fallback message ("I couldn't find verified information for that request.")
The chatbot never invents gates, terminals, counters, restaurants, hours, or flight status.

Multi-airport awareness: when the database has more than one Airport, questions
about airport-specific data (facilities, restaurants, shops, airlines, hotels,
transportation, terminals, gates) are scoped to a single airport. If the message
doesn't name one and none is remembered from earlier in the conversation, the bot
asks which airport instead of silently mixing data from both together.
"""

from backend.models import Terminal, Gate, Airline, Transportation, Hotel, FAQ, Announcement, Airport
from backend.services import intent_service, search_service, response_service, flight_service, weather_service


FACILITY_CATEGORY_BY_INTENT = {
    "facility_atm": "atm",
    "facility_currency": "currency_exchange",
    "facility_washroom": "washroom",
    "facility_medical": "medical_centre",
    "facility_prayer": "prayer_room",
    "facility_lounge": "lounge",
    "facility_parking": "parking",
    "facility_charging": "charging_station",
    "facility_baggage": "baggage_claim",
    "facility_info_desk": "information_desk",
}

# Intents that query airport-specific data and therefore need to know WHICH
# airport, once the database has more than one.
AIRPORT_SCOPED_INTENTS = {
    "facility_atm", "facility_currency", "facility_washroom", "facility_medical",
    "facility_prayer", "facility_lounge", "facility_parking", "facility_charging",
    "facility_baggage", "facility_info_desk", "facilities_general",
    "restaurant_search", "restaurant_near_gate", "shop_search",
    "airline_info", "hotel_search", "transportation",
    "gate_location", "terminal_location", "announcements", "lost_and_found",
}


def _terminal_id_from_entity(entities):
    code = entities.get("terminal")
    if not code:
        return None
    term = Terminal.query.filter(
        (Terminal.terminal_code.ilike(f"%{code}%")) | (Terminal.name.ilike(f"%{code}%"))
    ).first()
    return term.id if term else None


def _search_faqs_by_keywords(message: str, limit: int = 5):
    """Shared FAQ keyword search, used both for the explicit 'faq' intent and as a
    last-resort check before giving up with the generic fallback message."""
    STOPWORDS = {"what", "does", "where", "when", "which", "there", "available",
                 "the", "airport", "have", "with", "about", "should", "would"}
    keywords = [w.strip("?.,!") for w in message.lower().split()
                if len(w.strip("?.,!")) > 3 and w.strip("?.,!") not in STOPWORDS]
    if not keywords:
        return []
    from sqlalchemy import or_
    return FAQ.query.filter(or_(*[FAQ.keywords.ilike(f"%{k}%") for k in keywords])).limit(limit).all()


def _resolve_airport(entities, session):
    """Figures out which Airport the user means, in priority order:
    1. Named explicitly in this message ("GOI", "Dabolim", "North Goa", ...)
    2. Remembered from earlier in this chat session
    Returns (airport_or_None, code_or_None)."""
    code = entities.get("airport_code")
    if code:
        airport = Airport.query.filter_by(code=code).first()
        if airport:
            return airport, code

    remembered = getattr(session, "last_airport_code", None) if session else None
    if remembered:
        airport = Airport.query.filter_by(code=remembered).first()
        if airport:
            return airport, remembered

    return None, None


def handle_message(message: str, session=None):
    """Returns dict: {reply, intent, source, data}.

    `session` is an optional ChatSession-like object exposing/accepting
    `last_airport_code` and `pending_message`; the caller (chat_routes) is
    responsible for persisting it to the database after this call.
    """
    intent = intent_service.detect_intent(message)
    entities = intent_service.extract_entities(message)

    all_airports = Airport.query.order_by(Airport.name).all()
    multi_airport = len(all_airports) > 1

    airport, airport_code = (None, None)
    if multi_airport:
        airport, airport_code = _resolve_airport(entities, session)

    # Resuming a pending clarification: the bot previously asked "which
    # airport?" for some original question. If this reply doesn't carry its
    # own airport-scoped intent but DOES name an airport, treat it as the
    # answer to that pending question and re-run the original one.
    pending = getattr(session, "pending_message", None) if session else None
    if multi_airport and pending and airport_code and intent not in AIRPORT_SCOPED_INTENTS:
        message = pending
        intent = intent_service.detect_intent(message)
        entities = intent_service.extract_entities(message)

    if session is not None:
        session.pending_message = None  # clear by default; re-set below only if we ask again

    if multi_airport and intent in AIRPORT_SCOPED_INTENTS and not airport:
        reply, data = response_service.format_airport_clarification(all_airports)
        if session is not None:
            session.pending_message = message  # remember what we were asked, to resume later
        return {"reply": reply, "intent": intent, "source": "clarification",
                "data": data, "entities": entities}

    if multi_airport and airport_code and session is not None:
        # Remember it (whether just given, or reconfirmed from memory) so
        # follow-up questions in this same chat don't need to repeat it.
        session.last_airport_code = airport_code

    terminal_id = _terminal_id_from_entity(entities)
    airport_id = airport.id if airport else None
    reply, data, source = _route(intent, message, entities, terminal_id, airport_id, airport)

    return {"reply": reply, "intent": intent, "source": source, "data": data, "entities": entities}


def _route(intent, message, entities, terminal_id, airport_id, airport):
    if intent == "greeting":
        return ("Hello! Welcome to the Airport Assistant. How can I help you today?", [], "static")

    if intent == "thanks":
        return ("You're welcome! Is there anything else I can help you with?", [], "static")

    if intent == "goodbye":
        return ("Safe travels! Let me know if you need anything else.", [], "static")

    if intent == "help":
        return (response_service.HELP_MESSAGE, [], "static")

    if intent in ("facility_atm", "facility_currency", "facility_washroom", "facility_medical",
                  "facility_prayer", "facility_lounge", "facility_parking", "facility_charging",
                  "facility_baggage", "facility_info_desk"):
        category = FACILITY_CATEGORY_BY_INTENT[intent]
        items = search_service.search_facilities(query=None, terminal_id=terminal_id,
                                                   category=category, airport_id=airport_id)
        label = category.replace("_", " ")
        reply, data = response_service.format_facility_list(items, label=label)
        reply = _prefix_airport(reply, airport)
        return (reply, data, "database")

    if intent == "facilities_general":
        items = search_service.search_facilities(query=None, terminal_id=terminal_id,
                                                   airport_id=airport_id, limit=20)
        reply, data = response_service.format_facility_list(items)
        reply = _prefix_airport(reply, airport)
        return (reply, data, "database")

    if intent in ("restaurant_search", "restaurant_near_gate"):
        # A raw full-sentence filter is too strict (the message rarely contains a
        # restaurant's exact name/category), so we only narrow by terminal/gate/
        # airport context and otherwise list what's available.
        items = search_service.search_restaurants(query=None, terminal_id=terminal_id, airport_id=airport_id)
        reply, data = response_service.format_restaurant_list(items)
        reply = _prefix_airport(reply, airport)
        return (reply, data, "database")

    if intent == "shop_search":
        items = search_service.search_shops(query=None, terminal_id=terminal_id, airport_id=airport_id)
        reply, data = response_service.format_shop_list(items)
        reply = _prefix_airport(reply, airport)
        return (reply, data, "database")

    if intent == "airline_info":
        specific = entities.get("airline")
        if specific:
            items = search_service.search_airlines(specific, airport_id=airport_id)
        else:
            # No specific airline named ("What airlines fly here?") - list what's
            # available rather than text-matching the whole sentence (which would
            # almost never match an actual airline name/code).
            from backend.models import Airline as _Airline
            q = _Airline.query
            if airport_id:
                q = q.filter(_Airline.airport_id == airport_id)
            items = q.limit(20).all()
        reply, data = response_service.format_airline_list(items)
        reply = _prefix_airport(reply, airport)
        return (reply, data, "database")

    if intent in ("flight_status", "flight_lookup"):
        flight_number = entities.get("flight_number")
        if not flight_number:
            return ("Could you share the flight number (e.g. AI123) so I can look it up?", [], "static")
        data, source = flight_service.get_flight_status(flight_number)
        reply, cards = response_service.format_flight(data, source)
        return (reply, cards, source)

    if intent == "hotel_search":
        q = Hotel.query
        if airport_id:
            q = q.filter(Hotel.airport_id == airport_id)
        hotels = q.order_by(Hotel.rating.desc().nullslast()).limit(10).all()
        if hotels:
            reply, data = response_service.format_hotel_list(hotels)
            reply = _prefix_airport(reply, airport)
            return (reply, data, "database")
        # No hotel records - a related FAQ (e.g. "no hotels inside the airport")
        # may still have the real answer, so check before saying "not found".
        faq_hits = _search_faqs_by_keywords(message)
        if faq_hits:
            reply, data = response_service.format_faq_list(faq_hits)
            return (reply, data, "database")
        reply, data = response_service.format_hotel_list(hotels)
        return (reply, data, "database")

    if intent == "transportation":
        q = Transportation.query
        if airport_id:
            q = q.filter(Transportation.airport_id == airport_id)
        items = q.limit(15).all()
        reply, data = response_service.format_transportation_list(items)
        reply = _prefix_airport(reply, airport)
        return (reply, data, "database")

    if intent == "weather":
        data = weather_service.get_current_weather()
        reply, cards = response_service.format_weather(data)
        source = "api" if "error" not in data else "unconfigured"
        return (reply, cards, source)

    if intent == "lost_and_found":
        items = search_service.search_facilities(query=None, category="lost_and_found", airport_id=airport_id)
        if items:
            reply, data = response_service.format_facility_list(items, label="lost and found desk")
            reply = _prefix_airport(reply, airport)
        else:
            reply = ("For a lost item or baggage, please visit the Lost and Found desk or contact "
                      "airport support. I don't have a verified location on file for it right now.")
            data = []
        return (reply, data, "database")

    if intent == "contact_support":
        faqs = FAQ.query.filter(FAQ.category.ilike("%contact%")).limit(3).all()
        if faqs:
            reply, data = response_service.format_faq_list(faqs)
        else:
            reply = "Please visit any Information Desk in the terminal for airport support."
            data = []
        return (reply, data, "database")

    if intent == "gate_location":
        gate_code = entities.get("gate")
        if not gate_code:
            return ("Which gate are you looking for? For example: \"Where is gate A12?\"",
                     [], "static")
        gq = Gate.query.filter(Gate.gate_number.ilike(f"%{gate_code}%"))
        if airport_id:
            gq = gq.join(Terminal).filter(Terminal.airport_id == airport_id)
        gate = gq.first()
        if gate:
            reply = (f"Gate {gate.gate_number} — {gate.location_description or 'see terminal directory'} "
                      f"(Terminal: {gate.terminal.name})")
            return (reply, [gate.to_dict()], "database")
        no_data = "I don't have specific gate-by-gate information on file"
        if airport:
            reply = f"At {airport.name} ({airport.code}): {no_data} — please check the departure boards or an information desk."
        else:
            reply = f"{no_data} — please check the departure boards or an information desk."
        return (reply, [], "database")

    if intent == "terminal_location":
        tq = Terminal.query
        if airport_id:
            tq = tq.filter(Terminal.airport_id == airport_id)
        terms = tq.filter(Terminal.id == terminal_id).all() if terminal_id else tq.limit(20).all()
        if terms:
            lines = [f"• {t.name} ({t.terminal_code}) — {t.description or ''}".strip(" —")
                      for t in terms]
            reply = "\n".join(lines)
            reply = _prefix_airport(reply, airport)
            return (reply, [t.to_dict() for t in terms], "database")
        return (response_service.NOT_FOUND, [], "database")

    if intent == "announcements":
        q = Announcement.query.filter_by(active=True)
        if airport_id:
            q = q.filter(Announcement.airport_id == airport_id)
        items = q.limit(10).all()
        reply, data = response_service.format_announcements(items)
        reply = _prefix_airport(reply, airport)
        return (reply, data, "database")

    if intent == "faq":
        items = _search_faqs_by_keywords(message)
        reply, data = response_service.format_faq_list(items)
        return (reply, data, "database")

    # Unknown intent: try one last thing - search the FAQ keywords before giving
    # up. Real questions like "Is Uber available?" or "Which airport should I
    # use?" don't match any hard-coded intent keyword, but may still be answered
    # directly and accurately from the verified FAQ table.
    faq_hits = _search_faqs_by_keywords(message)
    if faq_hits:
        reply, data = response_service.format_faq_list(faq_hits)
        return (reply, data, "database")

    return (response_service.FALLBACK_MESSAGE, [], "fallback")


def _prefix_airport(reply: str, airport):
    """Prepends which airport the answer is about, only when we're actually
    scoped to one (multi-airport DB) - keeps single-airport replies unchanged."""
    if airport and reply and reply not in (response_service.NOT_FOUND,):
        return f"At {airport.name} ({airport.code}):\n\n{reply}"
    return reply
