"""SQLAlchemy models for the Airport Navigation Chatbot.

All models live in this one module (instead of one-file-per-model) to avoid
circular-import headaches with Flask-SQLAlchemy's single `db` instance, while
keeping each class small, documented, and easy to find.
"""

from datetime import datetime
from backend.extensions import db


def now():
    return datetime.utcnow()


class Airport(db.Model):
    __tablename__ = "airports"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(10), unique=True, nullable=False)
    city = db.Column(db.String(120))
    country = db.Column(db.String(120))
    address = db.Column(db.String(300))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    timezone = db.Column(db.String(60))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=now)
    updated_at = db.Column(db.DateTime, default=now, onupdate=now)

    terminals = db.relationship("Terminal", backref="airport", cascade="all, delete-orphan")
    facilities = db.relationship("Facility", backref="airport", cascade="all, delete-orphan")
    restaurants = db.relationship("Restaurant", backref="airport", cascade="all, delete-orphan")
    shops = db.relationship("Shop", backref="airport", cascade="all, delete-orphan")
    airlines = db.relationship("Airline", backref="airport", cascade="all, delete-orphan")
    transportation = db.relationship("Transportation", backref="airport", cascade="all, delete-orphan")
    hotels = db.relationship("Hotel", backref="airport", cascade="all, delete-orphan")
    announcements = db.relationship("Announcement", backref="airport", cascade="all, delete-orphan")
    faqs = db.relationship("FAQ", backref="airport", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "code": self.code, "city": self.city,
            "country": self.country, "address": self.address, "latitude": self.latitude,
            "longitude": self.longitude, "timezone": self.timezone, "description": self.description,
        }


class Terminal(db.Model):
    __tablename__ = "terminals"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    terminal_code = db.Column(db.String(20))
    description = db.Column(db.Text)
    floor_information = db.Column(db.Text)

    gates = db.relationship("Gate", backref="terminal", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id, "airport_id": self.airport_id, "name": self.name,
            "terminal_code": self.terminal_code, "description": self.description,
            "floor_information": self.floor_information,
        }


class Gate(db.Model):
    __tablename__ = "gates"

    id = db.Column(db.Integer, primary_key=True)
    terminal_id = db.Column(db.Integer, db.ForeignKey("terminals.id"), nullable=False)
    gate_number = db.Column(db.String(20), nullable=False)
    gate_type = db.Column(db.String(50))
    location_description = db.Column(db.Text)

    def to_dict(self):
        return {
            "id": self.id, "terminal_id": self.terminal_id, "gate_number": self.gate_number,
            "gate_type": self.gate_type, "location_description": self.location_description,
        }


class Facility(db.Model):
    __tablename__ = "facilities"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    terminal_id = db.Column(db.Integer, db.ForeignKey("terminals.id"), nullable=True)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(80), index=True)  # e.g. atm, washroom, currency_exchange
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    floor = db.Column(db.String(30))
    operating_hours = db.Column(db.String(100))
    phone = db.Column(db.String(40))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "category": self.category,
            "description": self.description, "location": self.location, "floor": self.floor,
            "operating_hours": self.operating_hours, "phone": self.phone,
            "terminal_id": self.terminal_id,
        }


class Restaurant(db.Model):
    __tablename__ = "restaurants"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    terminal_id = db.Column(db.Integer, db.ForeignKey("terminals.id"), nullable=True)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(80), index=True)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    floor = db.Column(db.String(30))
    operating_hours = db.Column(db.String(100))
    price_range = db.Column(db.String(20))
    rating = db.Column(db.Float)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    external_id = db.Column(db.String(80))
    source = db.Column(db.String(40), default="database")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "category": self.category,
            "description": self.description, "location": self.location, "floor": self.floor,
            "operating_hours": self.operating_hours, "price_range": self.price_range,
            "rating": self.rating, "terminal_id": self.terminal_id, "source": self.source,
        }


class Shop(db.Model):
    __tablename__ = "shops"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    terminal_id = db.Column(db.Integer, db.ForeignKey("terminals.id"), nullable=True)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(80), index=True)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    floor = db.Column(db.String(30))
    operating_hours = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "category": self.category,
            "description": self.description, "location": self.location, "floor": self.floor,
            "operating_hours": self.operating_hours, "terminal_id": self.terminal_id,
        }


class Airline(db.Model):
    __tablename__ = "airlines"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    name = db.Column(db.String(150), nullable=False, index=True)
    code = db.Column(db.String(10))
    country = db.Column(db.String(120))
    terminal = db.Column(db.String(60))
    counter_number = db.Column(db.String(40))
    location = db.Column(db.String(200))
    contact = db.Column(db.String(120))

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "code": self.code, "country": self.country,
            "terminal": self.terminal, "counter_number": self.counter_number,
            "location": self.location, "contact": self.contact,
        }


class Flight(db.Model):
    __tablename__ = "flights"

    id = db.Column(db.Integer, primary_key=True)
    flight_number = db.Column(db.String(20), nullable=False, index=True)
    airline = db.Column(db.String(150))
    origin = db.Column(db.String(120))
    destination = db.Column(db.String(120))
    scheduled_departure = db.Column(db.DateTime)
    estimated_departure = db.Column(db.DateTime)
    actual_departure = db.Column(db.DateTime)
    scheduled_arrival = db.Column(db.DateTime)
    estimated_arrival = db.Column(db.DateTime)
    actual_arrival = db.Column(db.DateTime)
    terminal = db.Column(db.String(30))
    gate = db.Column(db.String(30))
    status = db.Column(db.String(40))
    source = db.Column(db.String(40), default="database")
    updated_at = db.Column(db.DateTime, default=now, onupdate=now)

    def to_dict(self):
        return {
            "id": self.id, "flight_number": self.flight_number, "airline": self.airline,
            "origin": self.origin, "destination": self.destination,
            "scheduled_departure": self._iso(self.scheduled_departure),
            "estimated_departure": self._iso(self.estimated_departure),
            "actual_departure": self._iso(self.actual_departure),
            "scheduled_arrival": self._iso(self.scheduled_arrival),
            "estimated_arrival": self._iso(self.estimated_arrival),
            "actual_arrival": self._iso(self.actual_arrival),
            "terminal": self.terminal, "gate": self.gate, "status": self.status,
            "source": self.source,
        }

    @staticmethod
    def _iso(value):
        return value.isoformat() if value else None


class Transportation(db.Model):
    __tablename__ = "transportation"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    type = db.Column(db.String(40), index=True)  # taxi, bus, train, metro, shuttle, car_rental, parking
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    pickup_location = db.Column(db.String(200))
    destination = db.Column(db.String(200))
    operating_hours = db.Column(db.String(100))
    fare = db.Column(db.String(80))
    contact = db.Column(db.String(120))
    booking_url = db.Column(db.String(300))

    def to_dict(self):
        return {
            "id": self.id, "type": self.type, "name": self.name, "description": self.description,
            "pickup_location": self.pickup_location, "destination": self.destination,
            "operating_hours": self.operating_hours, "fare": self.fare, "contact": self.contact,
            "booking_url": self.booking_url,
        }


class Hotel(db.Model):
    __tablename__ = "hotels"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    address = db.Column(db.String(250))
    distance_km = db.Column(db.Float)
    rating = db.Column(db.Float)
    price_range = db.Column(db.String(20))
    phone = db.Column(db.String(40))
    website = db.Column(db.String(300))
    booking_url = db.Column(db.String(300))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    source = db.Column(db.String(40), default="database")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "description": self.description,
            "address": self.address, "distance_km": self.distance_km, "rating": self.rating,
            "price_range": self.price_range, "phone": self.phone, "website": self.website,
            "booking_url": self.booking_url, "source": self.source,
        }


class Announcement(db.Model):
    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(60))
    priority = db.Column(db.String(20), default="normal")
    active = db.Column(db.Boolean, default=True)
    valid_from = db.Column(db.DateTime)
    valid_until = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=now)

    def to_dict(self):
        return {
            "id": self.id, "title": self.title, "message": self.message,
            "category": self.category, "priority": self.priority, "active": self.active,
        }


class FAQ(db.Model):
    __tablename__ = "faqs"

    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.id"), nullable=False)
    question = db.Column(db.String(300), nullable=False)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(80))
    keywords = db.Column(db.String(300))  # comma separated, used for search

    def to_dict(self):
        return {
            "id": self.id, "question": self.question, "answer": self.answer,
            "category": self.category, "keywords": self.keywords,
        }


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="passenger")  # passenger | admin
    created_at = db.Column(db.DateTime, default=now)
    updated_at = db.Column(db.DateTime, default=now, onupdate=now)

    sessions = db.relationship("ChatSession", backref="user", cascade="all, delete-orphan")
    feedback = db.relationship("Feedback", backref="user", cascade="all, delete-orphan")

    def to_dict(self):
        # Never include password_hash in anything returned to the frontend.
        return {
            "id": self.id, "name": self.name, "email": self.email, "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ChatSession(db.Model):
    __tablename__ = "chat_sessions"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(64), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    last_airport_code = db.Column(db.String(10), nullable=True)  # remembers which
    # airport the user is asking about, so follow-up questions don't need to repeat it
    pending_message = db.Column(db.Text, nullable=True)  # the original question,
    # saved when the bot had to ask "which airport?" so it can resume once answered
    created_at = db.Column(db.DateTime, default=now)
    updated_at = db.Column(db.DateTime, default=now, onupdate=now)

    messages = db.relationship("ChatMessage", backref="session", cascade="all, delete-orphan",
                                order_by="ChatMessage.created_at")

    def to_dict(self):
        return {
            "id": self.id, "session_id": self.session_id, "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("chat_sessions.id"), nullable=False)
    sender = db.Column(db.String(10), nullable=False)  # 'user' | 'bot'
    message = db.Column(db.Text, nullable=False)
    intent = db.Column(db.String(60))
    response_source = db.Column(db.String(40))  # database | api | fallback
    created_at = db.Column(db.DateTime, default=now)

    def to_dict(self):
        return {
            "id": self.id, "sender": self.sender, "message": self.message,
            "intent": self.intent, "response_source": self.response_source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Feedback(db.Model):
    __tablename__ = "feedback"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    session_id = db.Column(db.String(64))
    message_id = db.Column(db.Integer)
    rating = db.Column(db.String(20))  # helpful | not_helpful
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=now)

    def to_dict(self):
        return {
            "id": self.id, "rating": self.rating, "comment": self.comment,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
