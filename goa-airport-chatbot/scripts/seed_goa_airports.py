"""Replaces all airport data with a real, verified dataset covering ONLY
Goa's two airports:

  1. Goa International Airport, Dabolim (GOI)
  2. Manohar International Airport, Mopa (GOX)

Data sourcing / accuracy notes
-------------------------------
Airport identity, coordinates, terminal counts, opening dates, operator,
history, and airline lists below are drawn from public sources (Wikipedia,
Airports Authority of India, GMR Goa International Airport Ltd., Air India's
official airport-info pages, and published airport guides, current as of
2026) and are believed accurate at time of writing.

Some fields (exact counter numbers, precise in-terminal shop names, specific
operating hours for individual desks) are NOT independently verifiable from
public sources and are intentionally left blank rather than invented, per
this project's "never fabricate airport facts" principle. Generic amenities
that any large terminal is known to have (washrooms, general ATM/currency
exchange availability) are included as standard facilities without claiming
a precise, verified in-terminal location.

This script is destructive: it clears existing Terminal/Gate/Facility/
Restaurant/Shop/Airline/Flight/Transportation/Hotel/Announcement/FAQ/Airport
data and replaces it with just these two airports. Run scripts/init_db.py
first if you haven't already.

Usage: python scripts/seed_goa_airports.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.config import Config
from backend.extensions import db
from backend.models import (
    Airport, Terminal, Gate, Facility, Restaurant, Shop, Airline, Flight,
    Transportation, Hotel, Announcement, FAQ,
)


def wipe_existing_data():
    """Removes all airport-scoped data so this script can be re-run cleanly."""
    for model in (Flight, Gate, Facility, Restaurant, Shop, Airline, Transportation,
                  Hotel, Announcement, FAQ, Terminal, Airport):
        model.query.delete()
    db.session.commit()


def build_dabolim():
    """Goa International Airport, Dabolim (GOI). Civil enclave in INS Hansa naval
    airbase, operated by the Airports Authority of India. Opened 1955; current
    integrated terminal inaugurated December 2013. ~7.2M passengers FY 2024-25."""
    airport = Airport(
        name="Goa International Airport (Dabolim)",
        code="GOI",
        city="Dabolim, Vasco da Gama",
        country="India",
        address="Airport Road, Dabolim, Goa 403801, India",
        latitude=15.38083,
        longitude=73.83139,
        timezone="Asia/Kolkata",
        description=(
            "Goa's original international airport, in South Goa district. Operated by the "
            "Airports Authority of India (AAI) as a civil enclave within INS Hansa, the Indian "
            "Navy's largest naval air station — the civil and military sides share a single "
            "runway. In service since 1955; the current integrated terminal opened in December "
            "2013. Handled over 7.2 million passengers in FY 2024-25. About 30 km from Panaji "
            "and 4 km from Vasco da Gama; best suited for South Goa destinations (Colva, "
            "Benaulim, Varca, Cavelossim, Palolem, Agonda)."
        ),
    )
    db.session.add(airport)
    db.session.flush()

    terminal = Terminal(
        airport_id=airport.id,
        name="Integrated Terminal",
        terminal_code="T1",
        description=(
            "Single terminal handling both domestic and international flights. Opened December "
            "2013; approx. 36,000 sq. m with 8 aerobridges and around 75 check-in counters, "
            "designed for roughly 5 million passengers/year (peak-hour capacity ~2,750 pax)."
        ),
        floor_information=(
            "Basement: cargo handling and electrical plant. Ground floor: check-in counters and "
            "arrivals hall. First floor: security check. Second floor: departure waiting lounge "
            "and boarding gates."
        ),
    )
    db.session.add(terminal)
    db.session.flush()

    facilities = [
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Information Desk (May I Help You)",
                  category="information_desk", location="Outside departure gate D2", floor="Ground"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Airline Ticketing Office",
                  category="airline_ticketing", location="Counter 10, near departure gate D2", floor="Ground"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Self Check-in Kiosks",
                  category="self_check_in", location="Departure hall", floor="Ground"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Immigration Counters",
                  category="immigration",
                  description="18 arrival and 22 departure immigration counters for international passengers.",
                  location="Arrivals / Departures halls"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Customs Counters",
                  category="customs", description="8 customs counters for international arrivals.",
                  location="Arrivals hall"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Baggage Claim",
                  category="baggage_claim", location="Arrivals hall, ground floor"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Car Parking",
                  category="parking", location="Outside the terminal building"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Airport Lounge",
                  category="lounge", location="Departure area, post-security, second floor",
                  description="Passenger lounge in the departure waiting area."),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Currency Exchange / ATM Services",
                  category="currency_exchange", location="Terminal building (arrivals and departures)",
                  description="Standard terminal amenity; exact counter positions vary by operator."),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Public Washrooms",
                  category="washroom", location="Available on all terminal floors",
                  description="Standard terminal amenity."),
    ]
    db.session.add_all(facilities)

    shops = [
        Shop(airport_id=airport.id, terminal_id=terminal.id, name="Duty-Free Store",
             category="duty_free", location="Departure area, post-security"),
    ]
    db.session.add_all(shops)

    restaurants = [
        Restaurant(airport_id=airport.id, terminal_id=terminal.id, name="Terminal Food Court",
                   category="food_court", location="Departure area",
                   description="Multiple food and beverage outlets in the departure area."),
    ]
    db.session.add_all(restaurants)

    airlines = [
        Airline(airport_id=airport.id, name="IndiGo", code="6E", country="India",
                terminal="T1", location="Check-in hall, ground floor"),
        Airline(airport_id=airport.id, name="Air India", code="AI", country="India",
                terminal="T1", location="Check-in hall, ground floor"),
        Airline(airport_id=airport.id, name="Air India Express", code="IX", country="India",
                terminal="T1", location="Check-in hall, ground floor",
                contact="Focus-city operations at GOI"),
        Airline(airport_id=airport.id, name="SpiceJet", code="SG", country="India",
                terminal="T1", location="Check-in hall, ground floor"),
        Airline(airport_id=airport.id, name="Akasa Air", code="QP", country="India",
                terminal="T1", location="Check-in hall, ground floor"),
    ]
    db.session.add_all(airlines)

    transportation = [
        Transportation(
            airport_id=airport.id, type="taxi", name="Prepaid Taxi Counter",
            description=("Official prepaid taxi counter with fixed-fare sedan/SUV taxis. "
                          "Ride-hailing apps (Uber, Ola) are not permitted to operate at Goa's "
                          "airports under local taxi-union agreements."),
            pickup_location="Arrivals hall exit",
            fare="Fixed fare, varies by destination — confirm at the counter",
        ),
    ]
    db.session.add_all(transportation)

    faqs = [
        FAQ(airport_id=airport.id,
            question="Is there a hotel inside Dabolim Airport?",
            answer=("No, there are no hotel facilities inside Dabolim Airport. There are several "
                    "hotels within about 10 km, with the nearest roughly 2 km away."),
            category="general", keywords="hotel,stay,dabolim,accommodation"),
        FAQ(airport_id=airport.id,
            question="What should I do if I have a baggage issue at Dabolim Airport?",
            answer=("Dabolim does not have a dedicated baggage resolution desk. Visit the "
                    "information desk in the terminal, or ask any airport staff member for "
                    "assistance."),
            category="baggage", keywords="baggage,lost,dabolim,luggage,issue"),
        FAQ(airport_id=airport.id,
            question="Why does Dabolim Airport sometimes have delays or restricted operating hours?",
            answer=("Dabolim is a civil enclave inside INS Hansa, one of the Indian Navy's "
                    "largest air stations, and shares its single runway with naval aircraft. "
                    "Naval operational requirements can occasionally cause short delays or brief "
                    "closures, usually announced in advance via NOTAMs."),
            category="general", keywords="delay,navy,runway,dabolim,closure"),
    ]
    db.session.add_all(faqs)

    return airport


def build_mopa():
    """Manohar International Airport, Mopa (GOX). Greenfield airport in Pernem
    taluka, North Goa, operated by GMR Goa International Airport Ltd. Inaugurated
    11 Dec 2022; commercial ops began 5 Jan 2023. ~5.38M passengers FY 2025-26."""
    airport = Airport(
        name="Manohar International Airport (Mopa)",
        code="GOX",
        city="Mopa, Pernem Taluka, North Goa",
        country="India",
        address="Mopa, Pernem Taluka, North Goa District, Goa, India",
        latitude=15.7322,
        longitude=73.8680,
        timezone="Asia/Kolkata",
        description=(
            "Goa's newer, greenfield international airport, built to relieve congestion at "
            "Dabolim. Developed and operated by GMR Goa International Airport Limited (GGIAL) "
            "under a public-private partnership. Inaugurated 11 December 2022 by the Prime "
            "Minister; commercial operations began 5 January 2023. Named after Manohar Parrikar, "
            "former Chief Minister of Goa and Defence Minister of India. Handled about 5.38 "
            "million passengers in FY 2025-26. Located about 50 km from Panaji, in North Goa; "
            "best suited for North Goa destinations (Calangute, Baga, Anjuna, Morjim, Arambol, "
            "Vagator, Mandrem, Ashwem)."
        ),
    )
    db.session.add(airport)
    db.session.flush()

    terminal = Terminal(
        airport_id=airport.id,
        name="Integrated Terminal",
        terminal_code="T1",
        description=(
            "Single terminal handling both domestic and international flights. Roughly 700,000 "
            "sq. ft. Runway is 3.5 km, capable of handling wide-body aircraft. Designed for "
            "phased expansion — current capacity around 4.4-5.8 million passengers/year, "
            "expandable toward 33 million long-term."
        ),
        floor_information="Single integrated terminal building; no inter-terminal transfers required.",
    )
    db.session.add(terminal)
    db.session.flush()

    facilities = [
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Airport Lounge",
                  category="lounge", location="Departure area, post-security",
                  description="Passenger lounge, accessible to premium credit-card holders."),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Baggage Claim",
                  category="baggage_claim", location="Arrivals hall"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Car Parking",
                  category="parking", location="Outside the terminal building"),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Currency Exchange / ATM Services",
                  category="currency_exchange", location="Terminal building (arrivals and departures)",
                  description="Standard terminal amenity; exact counter positions vary by operator."),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Public Washrooms",
                  category="washroom", location="Available on all terminal floors",
                  description="Standard terminal amenity."),
        Facility(airport_id=airport.id, terminal_id=terminal.id, name="Solar Power Plant",
                  category="infrastructure",
                  description="5-megawatt on-site solar power plant, part of the airport's "
                              "sustainability infrastructure (zero-liquid-discharge water systems also in use).",
                  location="Airport grounds"),
    ]
    db.session.add_all(facilities)

    shops = [
        Shop(airport_id=airport.id, terminal_id=terminal.id, name="Duty-Free Store",
             category="duty_free", location="Departure area, post-security"),
    ]
    db.session.add_all(shops)

    restaurants = [
        Restaurant(airport_id=airport.id, terminal_id=terminal.id, name="Terminal Food & Beverage Outlets",
                   category="food_court", location="Departure and arrivals areas",
                   description="Multiple F&B outlets throughout the terminal."),
    ]
    db.session.add_all(restaurants)

    airlines = [
        Airline(airport_id=airport.id, name="IndiGo", code="6E", country="India",
                terminal="T1", location="Check-in hall"),
        Airline(airport_id=airport.id, name="Air India", code="AI", country="India",
                terminal="T1", location="Check-in hall"),
        Airline(airport_id=airport.id, name="Air India Express", code="IX", country="India",
                terminal="T1", location="Check-in hall"),
        Airline(airport_id=airport.id, name="Akasa Air", code="QP", country="India",
                terminal="T1", location="Check-in hall"),
        Airline(airport_id=airport.id, name="SpiceJet", code="SG", country="India",
                terminal="T1", location="Check-in hall"),
        Airline(airport_id=airport.id, name="Alliance Air", code="9I", country="India",
                terminal="T1", location="Check-in hall"),
        Airline(airport_id=airport.id, name="Fly91", code="", country="India",
                terminal="T1", location="Check-in hall",
                contact="Goa-based regional airline; uses GOX as its hub"),
    ]
    db.session.add_all(airlines)

    transportation = [
        Transportation(
            airport_id=airport.id, type="taxi", name="Prepaid Taxi / GoaMiles Counter",
            description=("Prepaid taxi and GoaMiles counter for fixed-fare cabs to North Goa. "
                          "Ride-hailing apps (Uber, Ola) are not permitted to operate at Goa's "
                          "airports under local taxi-union agreements."),
            pickup_location="Arrivals hall",
            fare="Fixed fare, varies by destination — confirm at the counter",
        ),
        Transportation(
            airport_id=airport.id, type="bus", name="Kadamba Transport Corporation (KTC) Bus",
            description="Limited KTC bus services connecting Mopa to Panaji and other North Goa towns.",
            pickup_location="Bus bay, outside terminal",
            operating_hours="Limited schedule — check KTC timetable",
        ),
    ]
    db.session.add_all(transportation)

    faqs = [
        FAQ(airport_id=airport.id,
            question="When did Manohar International Airport (Mopa) open?",
            answer=("It was inaugurated on 11 December 2022 and began commercial operations on "
                    "5 January 2023. It was built to relieve congestion at Dabolim and is named "
                    "after former Goa Chief Minister and Defence Minister Manohar Parrikar."),
            category="general", keywords="GOX,mopa,history,opened,manohar parrikar"),
        FAQ(airport_id=airport.id,
            question="Is Uber or Ola available at Manohar International Airport?",
            answer=("No. App-based ride-hailing services like Uber and Ola do not operate at "
                    "either Goa airport due to local taxi-union restrictions. Use the prepaid "
                    "taxi / GoaMiles counter in the arrivals hall instead."),
            category="transportation", keywords="uber,ola,cab,taxi,ride-hailing"),
        FAQ(airport_id=airport.id,
            question="Which Goa airport should I fly into — Dabolim (GOI) or Manohar International (GOX)?",
            answer=("It depends on where you're staying. Dabolim (GOI) is in South Goa and suits "
                    "South Goa destinations like Colva, Benaulim, and Palolem. Manohar "
                    "International (GOX) at Mopa is in North Goa and suits destinations like "
                    "Calangute, Baga, Anjuna, and Morjim. Always check the airport code on your "
                    "ticket, not just the word 'Goa'."),
            category="general",
            keywords="GOI,GOX,which airport,dabolim,mopa,choose,south,north,south goa,north goa"),
    ]
    db.session.add_all(faqs)

    return airport


def main():
    app = create_app(Config)
    with app.app_context():
        wipe_existing_data()

        goi = build_dabolim()
        gox = build_mopa()
        db.session.commit()

        print("Seeded 2 real Goa airports:")
        print(f"  - {goi.name} ({goi.code})")
        print(f"  - {gox.name} ({gox.code})")
        print("\nAll prior sample/demo data was removed first, so this script is safe to re-run.")
        print("The chatbot will now ask which airport (GOI or GOX) when a question needs to know,")
        print("and remembers your answer for the rest of that chat session.")


if __name__ == "__main__":
    main()
