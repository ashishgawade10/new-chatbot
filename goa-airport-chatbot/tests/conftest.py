import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from backend.app import create_app
from backend.config import TestConfig
from backend.extensions import db as _db
from backend.models import Airport, User
from backend.utils.security import hash_password


@pytest.fixture()
def app():
    application = create_app(TestConfig)
    with application.app_context():
        _db.create_all()

        airport = Airport(name="Test Airport", code="TST")
        _db.session.add(airport)

        admin = User(name="Admin", email="admin@test.com",
                     password_hash=hash_password("admin12345"), role="admin")
        passenger = User(name="Passenger", email="passenger@test.com",
                          password_hash=hash_password("pass12345"), role="passenger")
        _db.session.add_all([admin, passenger])
        _db.session.commit()

        yield application

        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def auth_header(client, email, password):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    token = res.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}
