def test_list_facilities_empty(client):
    res = client.get("/api/facilities")
    assert res.status_code == 200
    assert res.get_json()["data"] == []


def test_facilities_filter_by_category(client, app):
    from backend.extensions import db
    from backend.models import Airport, Facility

    with app.app_context():
        airport = Airport.query.first()
        db.session.add(Facility(airport_id=airport.id, name="ATM One", category="atm"))
        db.session.add(Facility(airport_id=airport.id, name="Prayer Room", category="prayer_room"))
        db.session.commit()

    res = client.get("/api/facilities?category=atm")
    body = res.get_json()
    assert len(body["data"]) == 1
    assert body["data"][0]["name"] == "ATM One"


def test_admin_can_create_facility(client):
    from tests.conftest import auth_header
    headers = auth_header(client, "admin@test.com", "admin12345")

    res = client.post("/api/admin/facilities", json={
        "name": "New ATM", "category": "atm", "location": "Terminal 1",
    }, headers=headers)
    assert res.status_code == 201
    assert res.get_json()["data"]["name"] == "New ATM"


def test_admin_can_update_and_delete_facility(client):
    from tests.conftest import auth_header
    headers = auth_header(client, "admin@test.com", "admin12345")

    create = client.post("/api/admin/facilities", json={"name": "Temp ATM", "category": "atm"},
                          headers=headers)
    item_id = create.get_json()["data"]["id"]

    update = client.put(f"/api/admin/facilities/{item_id}", json={"name": "Updated ATM"}, headers=headers)
    assert update.status_code == 200
    assert update.get_json()["data"]["name"] == "Updated ATM"

    delete = client.delete(f"/api/admin/facilities/{item_id}", headers=headers)
    assert delete.status_code == 200

    check = client.get("/api/facilities")
    names = [f["name"] for f in check.get_json()["data"]]
    assert "Updated ATM" not in names


def test_passenger_cannot_create_facility(client):
    from tests.conftest import auth_header
    headers = auth_header(client, "passenger@test.com", "pass12345")
    res = client.post("/api/admin/facilities", json={"name": "Sneaky ATM", "category": "atm"},
                       headers=headers)
    assert res.status_code == 403
