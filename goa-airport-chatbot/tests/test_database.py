def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.get_json()
    assert body["success"] is True
    assert body["status"] == "healthy"
    assert body["database"] == "connected"


def test_status_check(client):
    res = client.get("/api/status")
    assert res.status_code == 200
    body = res.get_json()
    assert body["backend"] == "running"
    assert "datasets_loaded" in body
    assert body["flight_api_configured"] is False
    assert body["weather_api_configured"] is False


def test_index_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Assistant" in res.data


def test_404_returns_json_error(client):
    res = client.get("/api/does-not-exist")
    assert res.status_code == 404
    body = res.get_json()
    assert body["success"] is False
    assert body["error"]["code"] == "NOT_FOUND"
