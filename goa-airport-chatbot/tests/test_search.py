def test_search_requires_query(client):
    res = client.get("/api/search")
    assert res.status_code == 400


def test_search_finds_across_categories(client, app):
    from backend.extensions import db
    from backend.models import Airport, Facility, Restaurant

    with app.app_context():
        airport = Airport.query.first()
        db.session.add(Facility(airport_id=airport.id, name="Currency Exchange Desk",
                                 category="currency_exchange"))
        db.session.add(Restaurant(airport_id=airport.id, name="Currency Cafe", category="cafe"))
        db.session.commit()

    res = client.get("/api/search?q=currency")
    body = res.get_json()
    assert body["success"] is True
    assert len(body["data"]["facilities"]) >= 1


def test_search_synonym_washroom_matches_restroom(client, app):
    from backend.extensions import db
    from backend.models import Airport, Facility

    with app.app_context():
        airport = Airport.query.first()
        db.session.add(Facility(airport_id=airport.id, name="Restroom Block A", category="restroom"))
        db.session.commit()

    res = client.get("/api/search?q=washroom")
    body = res.get_json()
    names = [f["name"] for f in body["data"]["facilities"]]
    assert "Restroom Block A" in names
