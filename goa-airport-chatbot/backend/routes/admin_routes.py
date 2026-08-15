from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models import (
    User, Facility, Restaurant, Shop, Airline, Hotel, FAQ, Announcement,
    Transportation, ChatSession, ChatMessage, Feedback, Airport,
)
from backend.utils.helpers import success_response, error_response
from backend.routes.auth_routes import admin_required

admin_bp = Blueprint("admin", __name__)

# Maps a URL-safe entity name to (Model, list_of_editable_fields)
ENTITY_MAP = {
    "facilities": (Facility, ["name", "category", "description", "location", "floor",
                               "operating_hours", "phone", "airport_id", "terminal_id"]),
    "restaurants": (Restaurant, ["name", "category", "description", "location", "floor",
                                  "operating_hours", "price_range", "rating", "airport_id", "terminal_id"]),
    "shops": (Shop, ["name", "category", "description", "location", "floor", "operating_hours",
                      "airport_id", "terminal_id"]),
    "airlines": (Airline, ["name", "code", "country", "terminal", "counter_number", "location",
                            "contact", "airport_id"]),
    "hotels": (Hotel, ["name", "description", "address", "distance_km", "rating", "price_range",
                        "phone", "website", "booking_url", "airport_id"]),
    "faqs": (FAQ, ["question", "answer", "category", "keywords", "airport_id"]),
    "announcements": (Announcement, ["title", "message", "category", "priority", "active", "airport_id"]),
    "transportation": (Transportation, ["type", "name", "description", "pickup_location", "destination",
                                         "operating_hours", "fare", "contact", "booking_url", "airport_id"]),
}


@admin_bp.route("/admin/dashboard", methods=["GET"])
@admin_required
def dashboard():
    stats = {
        "total_users": User.query.count(),
        "total_chats": ChatSession.query.count(),
        "total_facilities": Facility.query.count(),
        "total_restaurants": Restaurant.query.count(),
        "total_shops": Shop.query.count(),
        "total_airlines": Airline.query.count(),
        "total_hotels": Hotel.query.count(),
        "total_faqs": FAQ.query.count(),
        "active_announcements": Announcement.query.filter_by(active=True).count(),
        "total_feedback": Feedback.query.count(),
    }
    return jsonify(success_response(data=stats))


@admin_bp.route("/admin/conversations", methods=["GET"])
@admin_required
def conversations():
    sessions = ChatSession.query.order_by(ChatSession.updated_at.desc()).limit(50).all()
    return jsonify(success_response(data=[s.to_dict() for s in sessions]))


@admin_bp.route("/admin/feedback", methods=["GET"])
@admin_required
def feedback_list():
    items = Feedback.query.order_by(Feedback.created_at.desc()).limit(100).all()
    return jsonify(success_response(data=[f.to_dict() for f in items]))


def _model_or_404(entity):
    entry = ENTITY_MAP.get(entity)
    if not entry:
        return None, None
    return entry


@admin_bp.route("/admin/<entity>", methods=["GET"])
@admin_required
def list_entity(entity):
    model, _ = _model_or_404(entity)
    if not model:
        return jsonify(error_response("NOT_FOUND", f"Unknown entity '{entity}'")), 404
    items = model.query.limit(200).all()
    return jsonify(success_response(data=[i.to_dict() for i in items]))


@admin_bp.route("/admin/<entity>", methods=["POST"])
@admin_required
def create_entity(entity):
    model, fields = _model_or_404(entity)
    if not model:
        return jsonify(error_response("NOT_FOUND", f"Unknown entity '{entity}'")), 404

    payload = request.get_json(silent=True) or {}
    kwargs = {f: payload[f] for f in fields if f in payload}

    # Ensure a default airport exists / is referenced when required.
    if "airport_id" in fields and "airport_id" not in kwargs:
        default_airport = Airport.query.first()
        if default_airport:
            kwargs["airport_id"] = default_airport.id

    instance = model(**kwargs)
    db.session.add(instance)
    db.session.commit()
    return jsonify(success_response(message="Created", data=instance.to_dict())), 201


@admin_bp.route("/admin/<entity>/<int:item_id>", methods=["PUT"])
@admin_required
def update_entity(entity, item_id):
    model, fields = _model_or_404(entity)
    if not model:
        return jsonify(error_response("NOT_FOUND", f"Unknown entity '{entity}'")), 404

    instance = model.query.get(item_id)
    if not instance:
        return jsonify(error_response("NOT_FOUND", "Item not found")), 404

    payload = request.get_json(silent=True) or {}
    for f in fields:
        if f in payload:
            setattr(instance, f, payload[f])
    db.session.commit()
    return jsonify(success_response(message="Updated", data=instance.to_dict()))


@admin_bp.route("/admin/<entity>/<int:item_id>", methods=["DELETE"])
@admin_required
def delete_entity(entity, item_id):
    model, _ = _model_or_404(entity)
    if not model:
        return jsonify(error_response("NOT_FOUND", f"Unknown entity '{entity}'")), 404

    instance = model.query.get(item_id)
    if not instance:
        return jsonify(error_response("NOT_FOUND", "Item not found")), 404

    db.session.delete(instance)
    db.session.commit()
    return jsonify(success_response(message="Deleted"))
