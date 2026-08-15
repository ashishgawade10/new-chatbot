"""Tests for the chatbot's multi-airport disambiguation flow: asking which
airport, remembering the answer for a session, and resuming the original
question once answered."""


def _seed_two_airports(db, models):
    a1 = models.Airport(name="Goa International Airport (Dabolim)", code="GOI")
    a2 = models.Airport(name="Manohar International Airport (Mopa)", code="GOX")
    db.session.add_all([a1, a2])
    db.session.flush()

    t1 = models.Terminal(airport_id=a1.id, name="Integrated Terminal", terminal_code="T1")
    t2 = models.Terminal(airport_id=a2.id, name="Integrated Terminal", terminal_code="T1")
    db.session.add_all([t1, t2])
    db.session.flush()

    db.session.add_all([
        models.Facility(airport_id=a1.id, terminal_id=t1.id, name="GOI Lounge", category="lounge"),
        models.Facility(airport_id=a2.id, terminal_id=t2.id, name="GOX Lounge", category="lounge"),
    ])
    db.session.commit()
    return a1, a2


def test_ambiguous_question_asks_which_airport(client, app):
    from backend.extensions import db
    from backend import models

    with app.app_context():
        # Remove the single test airport so we control exactly two.
        models.Airport.query.delete()
        db.session.commit()
        _seed_two_airports(db, models)

    res = client.post("/api/chat", json={"message": "Is there a lounge?"})
    body = res.get_json()
    assert body["source"] == "clarification"
    assert "GOI" in body["message"] or "GOX" in body["message"]
    assert len(body["data"]) == 2


def test_answering_with_airport_code_resumes_original_question(client, app):
    from backend.extensions import db
    from backend import models

    with app.app_context():
        models.Airport.query.delete()
        db.session.commit()
        _seed_two_airports(db, models)

    first = client.post("/api/chat", json={"message": "Is there a lounge?"})
    session_id = first.get_json()["session_id"]
    assert first.get_json()["source"] == "clarification"

    second = client.post("/api/chat", json={"message": "GOX", "session_id": session_id})
    body = second.get_json()
    assert body["source"] == "database"
    assert "GOX Lounge" in body["message"]


def test_session_remembers_airport_for_followup(client, app):
    from backend.extensions import db
    from backend import models

    with app.app_context():
        models.Airport.query.delete()
        db.session.commit()
        _seed_two_airports(db, models)

    first = client.post("/api/chat", json={"message": "Is there a lounge at GOX?"})
    session_id = first.get_json()["session_id"]
    assert first.get_json()["source"] == "database"
    assert "GOX Lounge" in first.get_json()["message"]

    # Follow-up in the same session, no airport named - should still resolve to GOX.
    second = client.post("/api/chat", json={"message": "Is there a lounge?", "session_id": session_id})
    body = second.get_json()
    assert body["source"] == "database"
    assert "GOX Lounge" in body["message"]


def test_gate_question_without_number_asks_for_one(client, app):
    from backend.extensions import db
    from backend import models

    with app.app_context():
        models.Airport.query.delete()
        db.session.commit()
        _seed_two_airports(db, models)

    res = client.post("/api/chat", json={"message": "Find a gate at GOI"})
    body = res.get_json()
    assert body["source"] == "static"
    assert "which gate" in body["message"].lower()


def test_single_airport_database_never_asks_to_clarify(client):
    # The default pytest fixture DB has exactly one airport - clarification
    # must never trigger when there's nothing to disambiguate.
    res = client.post("/api/chat", json={"message": "Is there a lounge?"})
    body = res.get_json()
    assert body["source"] != "clarification"
