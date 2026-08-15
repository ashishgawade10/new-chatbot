from datetime import datetime, timedelta
from flask import Blueprint, jsonify
from backend.models import Flight
from backend.services import flight_service
from backend.utils.helpers import success_response, error_response

flight_bp = Blueprint("flights", __name__)


@flight_bp.route("/flights", methods=["GET"])
def list_flights():
    items = Flight.query.order_by(Flight.updated_at.desc()).limit(100).all()
    return jsonify(success_response(data=[f.to_dict() for f in items]))


@flight_bp.route("/flights/<flight_number>", methods=["GET"])
def flight_detail(flight_number):
    data, source = flight_service.get_flight_status(flight_number)
    if not data:
        return jsonify(error_response("NOT_FOUND", "Flight information not found or unavailable")), 404
    return jsonify(success_response(data=data, source=source))


@flight_bp.route("/arrivals", methods=["GET"])
def arrivals():
    window_start = datetime.utcnow() - timedelta(hours=6)
    items = Flight.query.filter(Flight.scheduled_arrival >= window_start).order_by(
        Flight.scheduled_arrival.asc()
    ).limit(100).all()
    return jsonify(success_response(data=[f.to_dict() for f in items]))


@flight_bp.route("/departures", methods=["GET"])
def departures():
    window_start = datetime.utcnow() - timedelta(hours=6)
    items = Flight.query.filter(Flight.scheduled_departure >= window_start).order_by(
        Flight.scheduled_departure.asc()
    ).limit(100).all()
    return jsonify(success_response(data=[f.to_dict() for f in items]))
