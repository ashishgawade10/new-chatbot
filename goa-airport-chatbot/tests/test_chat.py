def test_chat_requires_message(client):
    res = client.post("/api/chat", json={})
    assert res.status_code == 400


def test_chat_greeting(client):
    res = client.post("/api/chat", json={"message": "Hello there"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["success"] is True
    assert body["intent"] == "greeting"
    assert "session_id" in body


def test_chat_unknown_falls_back(client):
    res = client.post("/api/chat", json={"message": "asdkjaslkdjalksjd nonsense query"})
    body = res.get_json()
    assert body["intent"] == "unknown"
    assert body["source"] == "fallback"
    assert "I'm not completely sure" in body["message"]


def test_chat_facility_question_uses_database(client, app):
    from backend.extensions import db
    from backend.models import Airport, Facility

    with app.app_context():
        airport = Airport.query.first()
        db.session.add(Facility(airport_id=airport.id, name="ATM - Test Bank", category="atm",
                                 location="Ground Floor"))
        db.session.commit()

    res = client.post("/api/chat", json={"message": "Where is the ATM?"})
    body = res.get_json()
    assert body["intent"] == "facility_atm"
    assert body["source"] == "database"
    assert len(body["data"]) >= 1


def test_chat_restaurant_question(client, app):
    from backend.extensions import db
    from backend.models import Airport, Restaurant

    with app.app_context():
        airport = Airport.query.first()
        db.session.add(Restaurant(airport_id=airport.id, name="Test Cafe", category="cafe"))
        db.session.commit()

    res = client.post("/api/chat", json={"message": "Where can I find restaurants?"})
    body = res.get_json()
    assert body["intent"] in ("restaurant_search", "restaurant_near_gate")
    assert body["source"] == "database"


def test_chat_airline_question(client, app):
    from backend.extensions import db
    from backend.models import Airport, Airline

    with app.app_context():
        airport = Airport.query.first()
        db.session.add(Airline(airport_id=airport.id, name="Test Air", code="TA", terminal="T1",
                                counter_number="5"))
        db.session.commit()

    res = client.post("/api/chat", json={"message": "Where is the Test Air counter?"})
    body = res.get_json()
    assert body["intent"] == "airline_info"
    assert body["source"] == "database"


def test_chat_flight_status_without_number_asks_for_it(client):
    res = client.post("/api/chat", json={"message": "What is the status of my flight?"})
    body = res.get_json()
    assert body["intent"] == "flight_status"
    assert "flight number" in body["message"].lower()


def test_chat_flight_status_unconfigured_no_db_record(client):
    res = client.post("/api/chat", json={"message": "What is the status of flight AI999?"})
    body = res.get_json()
    assert body["source"] in ("unconfigured", "database")


def test_chat_history_endpoint(client):
    res = client.post("/api/chat", json={"message": "Hi"})
    session_id = res.get_json()["session_id"]

    hist = client.get(f"/api/chat/history?session_id={session_id}")
    assert hist.status_code == 200
    messages = hist.get_json()["history"]
    assert len(messages) == 2  # user + bot
