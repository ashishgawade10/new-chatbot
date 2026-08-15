from datetime import datetime, timedelta


def test_list_flights_empty(client):
    res = client.get("/api/flights")
    assert res.status_code == 200
    assert res.get_json()["data"] == []


def test_flight_detail_from_database(client, app):
    from backend.extensions import db
    from backend.models import Flight

    with app.app_context():
        db.session.add(Flight(flight_number="AB123", airline="Test Air", status="On Time",
                               terminal="T1", gate="A1"))
        db.session.commit()

    res = client.get("/api/flights/AB123")
    assert res.status_code == 200
    body = res.get_json()
    assert body["data"]["status"] == "On Time"
    assert body["source"] == "database"


def test_flight_detail_not_found(client):
    res = client.get("/api/flights/ZZ000")
    assert res.status_code == 404


def test_arrivals_endpoint(client, app):
    from backend.extensions import db
    from backend.models import Flight

    with app.app_context():
        db.session.add(Flight(flight_number="AR100", scheduled_arrival=datetime.utcnow() + timedelta(hours=1)))
        db.session.commit()

    res = client.get("/api/arrivals")
    assert res.status_code == 200
    assert len(res.get_json()["data"]) >= 1


def test_departures_endpoint(client, app):
    from backend.extensions import db
    from backend.models import Flight

    with app.app_context():
        db.session.add(Flight(flight_number="DP200", scheduled_departure=datetime.utcnow() + timedelta(hours=1)))
        db.session.commit()

    res = client.get("/api/departures")
    assert res.status_code == 200
    assert len(res.get_json()["data"]) >= 1


def test_flight_status_unconfigured_when_no_api_key_and_no_db_record(app):
    """Without an AVIATIONSTACK_API_KEY and no matching Flight row, the service
    must say so honestly rather than hang or fabricate a status."""
    from backend.services import flight_service

    with app.app_context():
        data, source = flight_service.get_flight_status("ZZ999")
        assert data is None
        assert source == "unconfigured"


def test_flight_status_empty_input_returns_none(app):
    from backend.services import flight_service

    with app.app_context():
        data, source = flight_service.get_flight_status("")
        assert data is None
        assert source == "none"
