from flask import Blueprint, request, jsonify, g
from backend.extensions import db
from backend.models import Feedback
from backend.utils.helpers import success_response, error_response
from backend.routes.auth_routes import optional_auth

feedback_bp = Blueprint("feedback", __name__)

ALLOWED_RATINGS = {"helpful", "not_helpful"}


@feedback_bp.route("/feedback", methods=["POST"])
@optional_auth
def submit_feedback():
    data = request.get_json(silent=True) or {}
    rating = data.get("rating")
    if rating not in ALLOWED_RATINGS:
        return jsonify(error_response("INVALID_REQUEST", "rating must be 'helpful' or 'not_helpful'")), 400

    fb = Feedback(
        user_id=g.current_user.id if getattr(g, "current_user", None) else None,
        session_id=data.get("session_id"),
        message_id=data.get("message_id"),
        rating=rating,
        comment=data.get("comment"),
    )
    db.session.add(fb)
    db.session.commit()
    return jsonify(success_response(message="Thanks for your feedback!", id=fb.id)), 201
