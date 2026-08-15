"""Turns raw query results into short, friendly chatbot replies + structured cards."""

NOT_FOUND = "I couldn't find verified information for that request."

FALLBACK_MESSAGE = (
    "I'm not completely sure what you're looking for. I can help with:\n\n"
    "• Flights\n• Gates and terminals\n• Airport facilities\n• Restaurants\n"
    "• Shops\n• Hotels\n• Transportation\n• Weather\n• Airport FAQs\n\n"
    "What would you like to know?"
)

HELP_MESSAGE = (
    "I can help you with:\n\n"
    "• Finding gates, terminals, and facilities (ATMs, washrooms, currency exchange...)\n"
    "• Restaurants and shops\n"
    "• Airline counters\n"
    "• Flight status\n"
    "• Transportation to/from the airport\n"
    "• Hotels nearby\n"
    "• Weather and announcements\n\n"
    "Just ask naturally, e.g. \"Where is the nearest ATM?\" or \"Is flight AI123 delayed?\""
)


def format_facility_list(items, label="facility"):
    if not items:
        return f"No {label} matching your search were found.", []
    lines = [f"I found {len(items)} {label}{'s' if len(items) != 1 else ''}:\n"]
    for f in items:
        loc = f.location or "location not specified"
        floor = f" ({f.floor})" if getattr(f, "floor", None) else ""
        lines.append(f"• {f.name} — {loc}{floor}")
    lines.append("\nWould you like directions to one of them?")
    return "\n".join(lines), [f.to_dict() for f in items]


def format_restaurant_list(items):
    if not items:
        return "No restaurants matching your search were found.", []
    lines = [f"I found {len(items)} restaurant(s):\n"]
    for r in items:
        rating = f", rated {r.rating}★" if r.rating else ""
        lines.append(f"• {r.name} ({r.category or 'restaurant'}) — {r.location or 'see terminal map'}{rating}")
    return "\n".join(lines), [r.to_dict() for r in items]


def format_shop_list(items):
    if not items:
        return "No shops matching your search were found.", []
    lines = [f"I found {len(items)} shop(s):\n"]
    for s in items:
        lines.append(f"• {s.name} ({s.category or 'shop'}) — {s.location or 'see terminal map'}")
    return "\n".join(lines), [s.to_dict() for s in items]


def format_airline_list(items):
    if not items:
        return NOT_FOUND, []
    lines = []
    for a in items:
        counter = f", Counter {a.counter_number}" if a.counter_number else ""
        lines.append(f"• {a.name} — Terminal {a.terminal or '?'}{counter}, {a.location or ''}".strip())
    return "\n".join(lines), [a.to_dict() for a in items]


def format_hotel_list(items):
    if not items:
        return "No hotels matching your search were found.", []
    lines = [f"I found {len(items)} hotel(s) near the airport:\n"]
    for h in items:
        dist = f", {h.distance_km} km away" if h.distance_km else ""
        rating = f", {h.rating}★" if h.rating else ""
        lines.append(f"• {h.name}{dist}{rating}")
    return "\n".join(lines), [h.to_dict() for h in items]


def format_transportation_list(items):
    if not items:
        return NOT_FOUND, []
    lines = []
    for t in items:
        fare = f" — {t.fare}" if t.fare else ""
        lines.append(f"• {t.name} ({t.type}){fare}")
    return "\n".join(lines), [t.to_dict() for t in items]


def format_flight(data, source):
    if source == "unconfigured":
        return ("This flight was not found in our database, and live flight lookup is not "
                "configured. " + NOT_FOUND), []
    if source in ("api_error", "api_no_data"):
        return "Live flight information is temporarily unavailable. Please try again later.", []
    if not data:
        return NOT_FOUND, []

    lines = [
        f"Flight {data.get('flight_number', '')}",
        f"Status: {data.get('status') or 'unknown'}",
    ]
    if data.get("terminal"):
        lines.append(f"Terminal: {data['terminal']}")
    if data.get("gate"):
        lines.append(f"Gate: {data['gate']}")
    if data.get("scheduled_departure"):
        lines.append(f"Scheduled departure: {data['scheduled_departure']}")
    if data.get("scheduled_arrival"):
        lines.append(f"Scheduled arrival: {data['scheduled_arrival']}")
    return "\n".join(lines), [data]


def format_weather(data):
    if "error" in data:
        return data["error"], []
    lines = [
        f"Current temperature: {data.get('temperature_c')}°C (feels like {data.get('feels_like_c')}°C)",
        f"Condition: {data.get('condition')}",
        f"Humidity: {data.get('humidity_pct')}%",
        f"Wind speed: {data.get('wind_speed_ms')} m/s",
    ]
    return "\n".join(lines), [data]


def format_faq_list(items):
    if not items:
        return NOT_FOUND, []
    if len(items) == 1:
        return items[0].answer, [items[0].to_dict()]
    lines = []
    for f in items[:5]:
        lines.append(f"Q: {f.question}\nA: {f.answer}")
    return "\n\n".join(lines), [f.to_dict() for f in items[:5]]


def format_airport_clarification(airports):
    """Asks the user which airport they mean, when more than one is in the
    database and the question is airport-specific (facilities, restaurants,
    airlines, etc). Listing each by name + code so a plain reply like 'GOI'
    or 'Dabolim' answers it."""
    lines = ["Which airport are you asking about?\n"]
    for a in airports:
        lines.append(f"• {a.name} ({a.code})")
    lines.append("\nJust reply with the airport name or code.")
    return "\n".join(lines), [a.to_dict() for a in airports]


def format_announcements(items):
    if not items:
        return "There are no active announcements right now.", []
    lines = ["Current announcements:\n"]
    for a in items:
        lines.append(f"• [{a.priority.upper()}] {a.title}: {a.message}")
    return "\n".join(lines), [a.to_dict() for a in items]
