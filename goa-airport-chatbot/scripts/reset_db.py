"""Drops and recreates all tables. Destroys all data. Usage: python scripts/reset_db.py"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.config import Config
from backend.extensions import db


def main():
    confirm = input("This will DELETE all data in the database. Type 'yes' to continue: ")
    if confirm.strip().lower() != "yes":
        print("Cancelled.")
        return

    app = create_app(Config)
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("Database reset complete. Run scripts/init_db.py and scripts/seed_db.py next.")


if __name__ == "__main__":
    main()
