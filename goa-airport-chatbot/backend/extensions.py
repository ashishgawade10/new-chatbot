"""Shared Flask extension instances, created once and bound to the app in app.py."""

from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()
cors = CORS()
