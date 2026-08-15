"""Creates all database tables and a default admin account.

Usage: python scripts/init_db.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.config import Config
from backend.extensions import db
from backend.models import User, Airport
from backend.utils.security import hash_password


def main():
    app = create_app(Config)
    with app.app_context():
        os.makedirs(os.path.join(Config.BASE_DIR, "instance"), exist_ok=True)
        db.create_all()
        print("Database tables created.")

        # Create the default Airport record if none exists.
        if not Airport.query.first():
            airport = Airport(
                name=Config.AIRPORT_NAME,
                code=Config.AIRPORT_CODE,
                latitude=Config.AIRPORT_LAT,
                longitude=Config.AIRPORT_LON,
                description="Default airport record. Update via the admin dashboard.",
            )
            db.session.add(airport)
            db.session.commit()
            print(f"Created default airport: {airport.name} ({airport.code})")

        # Create default admin account from environment variables.
        admin_email = Config.ADMIN_EMAIL.strip().lower()
        if not User.query.filter_by(email=admin_email).first():
            admin = User(
                name="Administrator",
                email=admin_email,
                password_hash=hash_password(Config.ADMIN_PASSWORD),
                role="admin",
            )
            db.session.add(admin)
            db.session.commit()
            print(f"Created default admin account: {admin_email}")
        else:
            print(f"Admin account already exists: {admin_email}")


if __name__ == "__main__":
    main()
