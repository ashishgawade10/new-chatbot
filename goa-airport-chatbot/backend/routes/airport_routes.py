from flask import Blueprint, request, jsonify
from backend.models import Facility, Restaurant, Shop, Airline, Transportation, Hotel, Announcement, FAQ
from backend.services import flight_service, search_service, response_service
from backend.utils.helpers import success_response, error_response

airport_bp = Blueprint("airport", __name__)


@airport_bp.route("/facilities", methods=["GET"])
def facilities():
    category = request.args.get("category")
    terminal_id = request.args.get("terminal_id", type=int)
    items = search_service.search_facilities(query=None, terminal_id=terminal_id, category=category, limit=100)
    return jsonify(success_response(data=[f.to_dict() for f in items]))


@airport_bp.route("/restaurants", methods=["GET"])
def restaurants():
    category = request.args.get("category")
    terminal_id = request.args.get("terminal_id", type=int)
    items = search_service.search_restaurants(query=None, terminal_id=terminal_id, category=category, limit=100)
    return jsonify(success_response(data=[r.to_dict() for r in items]))


@airport_bp.route("/shops", methods=["GET"])
def shops():
    category = request.args.get("category")
    terminal_id = request.args.get("terminal_id", type=int)
    items = search_service.search_shops(query=None, terminal_id=terminal_id, category=category, limit=100)
    return jsonify(success_response(data=[s.to_dict() for s in items]))


@airport_bp.route("/airlines", methods=["GET"])
def airlines():
    q = request.args.get("q", "")
    items = search_service.search_airlines(q, limit=100) if q else Airline.query.limit(100).all()
    return jsonify(success_response(data=[a.to_dict() for a in items]))


@airport_bp.route("/transportation", methods=["GET"])
def transportation():
    ttype = request.args.get("type")
    q = Transportation.query
    if ttype:
        q = q.filter(Transportation.type.ilike(f"%{ttype}%"))
    items = q.limit(100).all()
    return jsonify(success_response(data=[t.to_dict() for t in items]))


@airport_bp.route("/hotels", methods=["GET"])
def hotels():
    items = Hotel.query.order_by(Hotel.rating.desc().nullslast()).limit(100).all()
    return jsonify(success_response(data=[h.to_dict() for h in items]))


@airport_bp.route("/announcements", methods=["GET"])
def announcements():
    items = Announcement.query.filter_by(active=True).limit(100).all()
    return jsonify(success_response(data=[a.to_dict() for a in items]))


@airport_bp.route("/faqs", methods=["GET"])
def faqs():
    category = request.args.get("category")
    q = FAQ.query
    if category:
        q = q.filter(FAQ.category.ilike(f"%{category}%"))
    items = q.limit(100).all()
    return jsonify(success_response(data=[f.to_dict() for f in items]))


@airport_bp.route("/search", methods=["GET"])
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify(error_response("INVALID_REQUEST", "q query param is required")), 400
    return jsonify(success_response(data=search_service.global_search(q)))
