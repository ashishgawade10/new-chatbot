"""Intent detection and entity extraction.

This is a hybrid, keyword/rule-based engine. It works with zero external
dependencies and zero API keys - the chatbot must never require an LLM.
If an LLM is later wired in via llm_service-style abstraction, it may only
be used to refine intent/entities, never to invent airport facts.
"""

import re

# Ordered list of (intent_name, [keyword phrases]). Checked in order, first
# match wins, so more specific intents should be listed before general ones.
INTENT_KEYWORDS = [
    ("greeting", ["hello", "hi", "hey", "good morning", "good evening", "good afternoon"]),
    ("thanks", ["thank you", "thanks", "appreciate it"]),
    ("goodbye", ["bye", "goodbye", "see you", "exit"]),
    ("help", ["help", "what can you do", "options"]),

    ("flight_status", ["flight status", "is my flight", "delayed", "on time", "flight delay",
                        "status of flight", "status of my flight", "my flight", "flight arrive",
                        "flight depart", "flight arriving", "flight departing"]),
    ("flight_lookup", ["flight number", re.compile(r"\b[a-z]{2}\d{2,4}\b", re.I)]),

    ("airline_info", ["airline", "counter", "check-in counter", "which airlines"]),

    ("restaurant_near_gate", ["restaurant near gate", "food near gate", "eat near gate"]),
    ("restaurant_search", ["restaurant", "food", "eat", "dining", "cafe", "coffee"]),

    ("shop_search", ["shop", "shopping", "store", "duty free"]),

    ("hotel_search", ["hotel", "stay near", "accommodation", "where can i stay"]),

    ("weather", ["weather", "temperature", "rain", "humidity", "wind", "how hot", "how cold"]),

    ("transportation", ["taxi", "bus", "train", "metro", "shuttle", "car rental", "how do i reach",
                         "how to reach", "transport"]),

    ("lost_and_found", ["lost my baggage", "lost baggage", "lost an item", "lost item", "lost and found",
                         "i lost"]),

    ("facility_atm", ["atm", "cash machine", "withdraw money"]),
    ("facility_currency", ["currency exchange", "money exchange", "forex"]),
    ("facility_washroom", ["washroom", "restroom", "toilet", "bathroom"]),
    ("facility_medical", ["medical", "doctor", "pharmacy", "clinic", "nurse"]),
    ("facility_prayer", ["prayer room", "mosque", "chapel", "meditation room"]),
    ("facility_lounge", ["lounge"]),
    ("facility_parking", ["parking", "park my car"]),
    ("facility_charging", ["charging", "charge my phone", "power outlet"]),
    ("facility_baggage", ["baggage claim", "luggage claim", "collect baggage", "collect luggage"]),
    ("facility_info_desk", ["information desk", "info desk", "help desk"]),

    ("gate_location", ["gate"]),
    ("terminal_location", ["terminal"]),

    ("announcements", ["announcement", "announcements", "notice"]),
    ("faq", ["policy", "policies", "rule", "faq"]),

    ("contact_support", ["contact support", "customer service", "contact airport", "help desk number"]),

    ("facilities_general", ["facilities", "facility", "amenities", "what services"]),
]

# Words that hint the user wants "near <gate/terminal>" style entity extraction.
GATE_RE = re.compile(r"\bgate\s*([a-z]?\d+[a-z]?)\b", re.I)
TERMINAL_RE = re.compile(r"\bterminal\s*(\d+|[a-z])\b", re.I)
FLIGHT_NUMBER_RE = re.compile(r"\b([a-z]{2}\d{2,4})\b", re.I)


def _keyword_regex(phrase: str):
    """Word-start boundary match: 'eat' won't fire inside 'weather' (no boundary
    before 'eat' there), but 'restaurant' still matches 'restaurants' (only the
    start is anchored, so plurals/suffixes are fine)."""
    return re.compile(r"\b" + re.escape(phrase), re.I)


# Pre-compile every string keyword once, at import time, into a boundary-safe regex.
_COMPILED_INTENT_KEYWORDS = [
    (intent_name, [p if not isinstance(p, str) else _keyword_regex(p) for p in patterns])
    for intent_name, patterns in INTENT_KEYWORDS
]


def detect_intent(message: str) -> str:
    text = message.lower().strip()
    if not text:
        return "unknown"

    for intent_name, patterns in _COMPILED_INTENT_KEYWORDS:
        for pattern in patterns:
            if pattern.search(text):
                return intent_name
    return "unknown"


# Recognizes an airport by code (GOI/GOX), name (Dabolim/Mopa/Manohar), or
# region hint (North Goa -> GOX, South Goa -> GOI). Region hints are generic on
# purpose - this file doesn't hard-code "Goa" project specifics beyond this map,
# so a differently-seeded database with other airports simply won't match here.
AIRPORT_HINTS = {
    "goi": "GOI", "dabolim": "GOI", "vasco": "GOI", "vasco da gama": "GOI",
    "gox": "GOX", "mopa": "GOX", "manohar": "GOX", "parrikar": "GOX",
    "south goa": "GOI", "north goa": "GOX",
}
# Sort longest phrase first so "south goa" is checked before a bare "south" would.
_AIRPORT_HINT_PATTERNS = sorted(AIRPORT_HINTS.items(), key=lambda kv: -len(kv[0]))


def extract_airport_code(message: str):
    """Returns 'GOI', 'GOX', or None if the message doesn't name/hint an airport."""
    text = f" {message.lower()} "
    for phrase, code in _AIRPORT_HINT_PATTERNS:
        if re.search(r"\b" + re.escape(phrase) + r"\b", text):
            return code
    return None


def extract_entities(message: str) -> dict:
    """Extracts gate, terminal, flight_number, airline-name, and airport hints."""
    entities = {}
    text = message.strip()

    gate_match = GATE_RE.search(text)
    if gate_match:
        entities["gate"] = gate_match.group(1).upper()

    terminal_match = TERMINAL_RE.search(text)
    if terminal_match:
        entities["terminal"] = terminal_match.group(1).upper()

    flight_match = FLIGHT_NUMBER_RE.search(text)
    if flight_match:
        entities["flight_number"] = flight_match.group(1).upper()

    airport_code = extract_airport_code(text)
    if airport_code:
        entities["airport_code"] = airport_code

    # Very light airline-name heuristic: "<Name> counter" / "<Name> airline".
    # Strip common leading question words so "Where is the IndiGo counter?"
    # yields "IndiGo" rather than "Where is the IndiGo".
    STOPWORDS = {"where", "is", "the", "what", "which", "find", "show", "me", "a", "an",
                 "of", "for", "how", "do", "i", "get", "to", "counter", "please"}
    airline_match = re.search(
        r"\b([a-z][a-z\s]{1,40}?)\s+(?:counter|airlines?)\b", text, re.I
    )
    if airline_match:
        words = [w for w in airline_match.group(1).split() if w.lower() not in STOPWORDS]
        if words:
            entities["airline"] = " ".join(words).title()

    return entities
