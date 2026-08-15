def test_register_creates_user(client):
    res = client.post("/api/auth/register", json={
        "name": "New User", "email": "new@test.com", "password": "secret123",
    })
    assert res.status_code == 201
    body = res.get_json()
    assert body["success"] is True
    assert body["user"]["email"] == "new@test.com"
    assert "password_hash" not in body["user"]


def test_register_duplicate_email_fails(client):
    client.post("/api/auth/register", json={"name": "A", "email": "dup@test.com", "password": "secret123"})
    res = client.post("/api/auth/register", json={"name": "B", "email": "dup@test.com", "password": "secret123"})
    assert res.status_code == 409


def test_login_success(client):
    res = client.post("/api/auth/login", json={"email": "passenger@test.com", "password": "pass12345"})
    assert res.status_code == 200
    assert "token" in res.get_json()


def test_login_wrong_password(client):
    res = client.post("/api/auth/login", json={"email": "passenger@test.com", "password": "wrong"})
    assert res.status_code == 401


def test_profile_requires_auth(client):
    res = client.get("/api/profile")
    assert res.status_code == 401


def test_profile_with_token(client):
    from tests.conftest import auth_header
    headers = auth_header(client, "passenger@test.com", "pass12345")
    res = client.get("/api/profile", headers=headers)
    assert res.status_code == 200
    assert res.get_json()["user"]["email"] == "passenger@test.com"


def test_admin_route_blocked_for_passenger(client):
    from tests.conftest import auth_header
    headers = auth_header(client, "passenger@test.com", "pass12345")
    res = client.get("/api/admin/dashboard", headers=headers)
    assert res.status_code == 403


def test_admin_route_allowed_for_admin(client):
    from tests.conftest import auth_header
    headers = auth_header(client, "admin@test.com", "admin12345")
    res = client.get("/api/admin/dashboard", headers=headers)
    assert res.status_code == 200
    assert "total_users" in res.get_json()["data"]
