"""Inserts safe SAMPLE airport data for local testing/demo purposes.

This data is clearly sample data, not real live airport information.
Usage: python scripts/seed_db.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from datetime import datetime, timedelta
from backend.app import create_app
from backend.config import Config
from backend.extensions import db
from backend.models import (
    Airport, Terminal, Gate, Facility, Restaurant, Shop, Airline, Flight,
    Transportation, Hotel, Announcement, FAQ,
)


def main():
    app = create_app(Config)
    with app.app_context():
        airport = Airport.query.first()
        if not airport:
            print("Run scripts/init_db.py first.")
            return

        if Terminal.query.filter_by(airport_id=airport.id).first():
            print("Sample data already present. Skipping seed (run scripts/reset_db.py first to reseed).")
            return

        t1 = Terminal(airport_id=airport.id, name="Terminal 1", terminal_code="T1",
                       description="[SAMPLE DATA] Domestic terminal.", floor_information="Ground & 1st floor")
        t2 = Terminal(airport_id=airport.id, name="Terminal 2", terminal_code="T2",
                       description="[SAMPLE DATA] International terminal.", floor_information="Ground, 1st, 2nd floor")
        db.session.add_all([t1, t2])
        db.session.flush()

        gates = [
            Gate(terminal_id=t1.id, gate_number="A1", gate_type="domestic", location_description="Near Food Court"),
            Gate(terminal_id=t1.id, gate_number="A12", gate_type="domestic", location_description="East wing"),
            Gate(terminal_id=t2.id, gate_number="B4", gate_type="international", location_description="Near Duty Free"),
        ]
        db.session.add_all(gates)

        facilities = [
            Facility(airport_id=airport.id, terminal_id=t1.id, name="ATM - HDFC Bank", category="atm",
                      location="Ground Floor, near Information Desk", floor="Ground",
                      operating_hours="24 hours", phone=""),
            Facility(airport_id=airport.id, terminal_id=t2.id, name="ATM - SBI", category="atm",
                      location="Departure Area, near Gate B4", floor="1st Floor", operating_hours="24 hours"),
            Facility(airport_id=airport.id, terminal_id=t1.id, name="Currency Exchange Counter",
                      category="currency_exchange", location="Arrivals Hall", floor="Ground",
                      operating_hours="6:00 AM - 11:00 PM"),
            Facility(airport_id=airport.id, terminal_id=t1.id, name="Public Washroom - T1 Ground",
                      category="washroom", location="Near Gate A1", floor="Ground", operating_hours="24 hours"),
            Facility(airport_id=airport.id, terminal_id=t2.id, name="Public Washroom - T2 Departures",
                      category="washroom", location="Near Gate B4", floor="1st Floor", operating_hours="24 hours"),
            Facility(airport_id=airport.id, terminal_id=t1.id, name="Baggage Claim - T1",
                      category="baggage_claim", location="Arrivals Hall, Belt 1-3", floor="Ground",
                      operating_hours="24 hours"),
            Facility(airport_id=airport.id, terminal_id=t1.id, name="Information Desk - T1",
                      category="information_desk", location="Main Entrance", floor="Ground",
                      operating_hours="24 hours", phone="+91-000-0000"),
            Facility(airport_id=airport.id, terminal_id=t2.id, name="Prayer Room",
                      category="prayer_room", location="Near Gate B4", floor="1st Floor",
                      operating_hours="24 hours"),
            Facility(airport_id=airport.id, terminal_id=t1.id, name="Medical Centre",
                      category="medical_centre", location="Near Information Desk", floor="Ground",
                      operating_hours="24 hours", phone="+91-000-1111"),
            Facility(airport_id=airport.id, terminal_id=t2.id, name="Lost and Found Office",
                      category="lost_and_found", location="Arrivals Hall, Counter 5", floor="Ground",
                      operating_hours="6:00 AM - 12:00 AM"),
            Facility(airport_id=airport.id, terminal_id=t1.id, name="Multi-Level Parking",
                      category="parking", location="Outside Terminal 1", floor="N/A",
                      operating_hours="24 hours"),
            Facility(airport_id=airport.id, terminal_id=t2.id, name="Charging Station - B Gates",
                      category="charging_station", location="Near Gate B4", floor="1st Floor",
                      operating_hours="24 hours"),
        ]
        db.session.add_all(facilities)

        restaurants = [
            Restaurant(airport_id=airport.id, terminal_id=t1.id, name="Cafe Coffee Day",
                       category="cafe", location="Near Gate A1", floor="Ground",
                       operating_hours="5:00 AM - 11:00 PM", price_range="$", rating=4.1),
            Restaurant(airport_id=airport.id, terminal_id=t1.id, name="Bombay Bites",
                       category="restaurant", location="Near Gate A12", floor="Ground",
                       operating_hours="6:00 AM - 12:00 AM", price_range="$$", rating=4.3),
            Restaurant(airport_id=airport.id, terminal_id=t2.id, name="Sky Lounge Grill",
                       category="restaurant", location="Near Gate B4", floor="1st Floor",
                       operating_hours="24 hours", price_range="$$$", rating=4.5),
        ]
        db.session.add_all(restaurants)

        shops = [
            Shop(airport_id=airport.id, terminal_id=t2.id, name="Duty Free World",
                 category="duty_free", location="Near Gate B4", floor="1st Floor",
                 operating_hours="24 hours"),
            Shop(airport_id=airport.id, terminal_id=t1.id, name="WHSmith Bookstore",
                 category="bookstore", location="Near Gate A1", floor="Ground",
                 operating_hours="6:00 AM - 11:00 PM"),
        ]
        db.session.add_all(shops)

        airlines = [
            Airline(airport_id=airport.id, name="IndiGo", code="6E", country="India",
                    terminal="T1", counter_number="12-18", location="Terminal 1, Ground Floor",
                    contact="+91-000-2222"),
            Airline(airport_id=airport.id, name="Air India", code="AI", country="India",
                    terminal="T2", counter_number="1-8", location="Terminal 2, Ground Floor",
                    contact="+91-000-3333"),
        ]
        db.session.add_all(airlines)

        now = datetime.utcnow()
        flights = [
            Flight(flight_number="6E123", airline="IndiGo", origin="DEL", destination=airport.code,
                   scheduled_arrival=now + timedelta(hours=2), terminal="T1", gate="A12",
                   status="Scheduled", source="database"),
            Flight(flight_number="AI456", airline="Air India", origin=airport.code, destination="BOM",
                   scheduled_departure=now + timedelta(hours=1), terminal="T2", gate="B4",
                   status="On Time", source="database"),
        ]
        db.session.add_all(flights)

        transportation = [
            Transportation(airport_id=airport.id, type="taxi", name="Prepaid Taxi Counter",
                            description="[SAMPLE DATA] Official prepaid taxi service.",
                            pickup_location="Arrivals Hall Exit", operating_hours="24 hours",
                            fare="Starting at ₹300"),
            Transportation(airport_id=airport.id, type="metro", name="Airport Metro Line",
                            description="[SAMPLE DATA] Direct metro connectivity to the city.",
                            pickup_location="Metro Station, Terminal 1", operating_hours="5:00 AM - 11:00 PM",
                            fare="₹60"),
            Transportation(airport_id=airport.id, type="bus", name="Airport Shuttle Bus",
                            description="[SAMPLE DATA] Shuttle connecting terminals and city center.",
                            pickup_location="Bus Bay 2", operating_hours="24 hours", fare="₹50"),
        ]
        db.session.add_all(transportation)

        hotels = [
            Hotel(airport_id=airport.id, name="Airport Transit Hotel", description="[SAMPLE DATA]",
                  address="Terminal 2 Complex", distance_km=0.2, rating=4.2, price_range="$$$",
                  booking_url="", source="database"),
            Hotel(airport_id=airport.id, name="City Comfort Inn", description="[SAMPLE DATA]",
                  address="5 km from airport", distance_km=5.0, rating=3.9, price_range="$$",
                  booking_url="", source="database"),
        ]
        db.session.add_all(hotels)

        announcements = [
            Announcement(airport_id=airport.id, title="[SAMPLE] Security Wait Times",
                         message="Security wait times are currently under 15 minutes at all checkpoints.",
                         category="security", priority="normal", active=True),
        ]
        db.session.add_all(announcements)

        faqs = [
            FAQ(airport_id=airport.id, question="What is the baggage allowance?",
                answer="Baggage allowance varies by airline and fare class. Please check with your airline.",
                category="baggage", keywords="baggage,allowance,luggage"),
            FAQ(airport_id=airport.id, question="How early should I arrive before my flight?",
                answer="We recommend arriving 2 hours before domestic flights and 3 hours before international flights.",
                category="general", keywords="arrive,early,check-in,time"),
            FAQ(airport_id=airport.id, question="How do I contact airport support?",
                answer="Visit any Information Desk in the terminal, or call the airport helpline listed on our website.",
                category="contact", keywords="contact,support,help,helpline"),
        ]
        db.session.add_all(faqs)

        db.session.commit()
        print("Sample data seeded successfully (clearly marked as [SAMPLE DATA]).")


if __name__ == "__main__":
    main()
