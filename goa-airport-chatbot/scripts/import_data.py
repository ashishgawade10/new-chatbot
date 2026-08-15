"""Imports airport datasets from data/raw/ into the database.

Supports CSV and JSON files. Column names are normalized (case, spacing,
underscores) so "Airport Name", "airport_name", and "AirportName" all match.
A bad record is logged and skipped rather than crashing the whole import.

Expects filenames (case-insensitive, partial match is fine) like:
  facilities.csv, restaurants.csv, shops.csv, airlines.csv, faqs.csv,
  transportation.csv, announcements.csv, hotels.csv

Usage: python scripts/import_data.py
"""

import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.config import Config
from backend.extensions import db
from backend.models import Airport, Facility, Restaurant, Shop, Airline, FAQ, Transportation, Hotel
from backend.utils.logger import get_logger

logger = get_logger("import_data")

RAW_DIR = os.path.join(Config.BASE_DIR, "data", "raw")

# entity keyword -> (Model, allowed_fields)
TARGETS = {
    "facilit": (Facility, {"name", "category", "description", "location", "floor",
                            "operating_hours", "phone", "latitude", "longitude"}),
    "restaurant": (Restaurant, {"name", "category", "description", "location", "floor",
                                 "operating_hours", "price_range", "rating", "latitude", "longitude"}),
    "shop": (Shop, {"name", "category", "description", "location", "floor", "operating_hours",
                     "latitude", "longitude"}),
    "airline": (Airline, {"name", "code", "country", "terminal", "counter_number", "location", "contact"}),
    "faq": (FAQ, {"question", "answer", "category", "keywords"}),
    "transport": (Transportation, {"type", "name", "description", "pickup_location", "destination",
                                    "operating_hours", "fare", "contact", "booking_url"}),
    "hotel": (Hotel, {"name", "description", "address", "distance_km", "rating", "price_range",
                       "phone", "website", "booking_url", "latitude", "longitude"}),
}


def normalize_key(key: str) -> str:
    """'Airport Name' / 'AirportName' / 'airport_name' -> 'airport_name'."""
    key = re.sub(r"(?<!^)(?=[A-Z])", "_", key)  # camelCase -> camel_Case
    key = key.strip().lower()
    key = re.sub(r"[\s\-]+", "_", key)
    key = re.sub(r"_+", "_", key)
    return key.strip("_")


def normalize_row(row: dict) -> dict:
    return {normalize_key(k): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}


def detect_target(filename: str):
    name = filename.lower()
    for keyword, target in TARGETS.items():
        if keyword in name:
            return target
    return None


def read_rows(path: str):
    if path.lower().endswith(".csv"):
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            return [normalize_row(row) for row in reader]
    if path.lower().endswith(".json"):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                data = data.get("records", data.get("data", []))
            return [normalize_row(row) for row in data]
    return []


def import_file(path: str, airport_id: int):
    filename = os.path.basename(path)
    target = detect_target(filename)
    if not target:
        logger.warning("Skipping unrecognized dataset file: %s", filename)
        return 0, 0, 0

    model, allowed_fields = target
    rows = read_rows(path)

    inserted, skipped, errors = 0, 0, 0
    seen = set()

    for i, row in enumerate(rows, start=1):
        try:
            row = {k: v for k, v in row.items() if v not in (None, "")}
            kwargs = {k: v for k, v in row.items() if k in allowed_fields}

            if not kwargs.get("name") and not kwargs.get("question"):
                skipped += 1
                continue

            dedupe_key = kwargs.get("name") or kwargs.get("question")
            if dedupe_key in seen:
                skipped += 1
                continue
            seen.add(dedupe_key)

            if hasattr(model, "airport_id"):
                kwargs["airport_id"] = airport_id

            record = model(**kwargs)
            db.session.add(record)
            inserted += 1
        except Exception as exc:  # noqa: BLE001 - one bad record must not crash the import
            errors += 1
            logger.error("Row %s in %s failed: %s", i, filename, exc)

    db.session.commit()
    return inserted, skipped, errors


def main():
    app = create_app(Config)
    with app.app_context():
        airport = Airport.query.first()
        if not airport:
            print("Run scripts/init_db.py first to create the airport record.")
            return

        if not os.path.isdir(RAW_DIR):
            print(f"No data/raw directory found at {RAW_DIR}")
            return

        files = [f for f in os.listdir(RAW_DIR) if f.lower().endswith((".csv", ".json"))]
        if not files:
            print(f"No CSV/JSON files found in {RAW_DIR}. Add source files there and re-run.")
            return

        totals = {"inserted": 0, "skipped": 0, "errors": 0}
        print(f"Found {len(files)} dataset file(s) in data/raw/\n")

        for filename in files:
            path = os.path.join(RAW_DIR, filename)
            inserted, skipped, errors = import_file(path, airport.id)
            totals["inserted"] += inserted
            totals["skipped"] += skipped
            totals["errors"] += errors
            print(f"{filename}: inserted={inserted}, skipped={skipped}, errors={errors}")

        print("\nImport complete.")
        print(f"Total inserted: {totals['inserted']}")
        print(f"Total skipped:  {totals['skipped']}")
        print(f"Total errors:   {totals['errors']}")


if __name__ == "__main__":
    main()
