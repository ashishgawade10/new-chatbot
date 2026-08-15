from flask import Blueprint, request, jsonify, g
from backend.extensions import db
from backend.models import ChatSession, ChatMessage
from backend.services import chatbot_service
from backend.utils.helpers import new_session_id, success_response, error_response
from backend.routes.auth_routes import optional_auth

chat_bp = Blueprint("chat", __name__)


def _get_or_create_session(session_id, user_id=None):
    session = None
    if session_id:
        session = ChatSession.query.filter_by(session_id=session_id).first()
    if not session:
        session_id = session_id or new_session_id()
        session = ChatSession(session_id=session_id, user_id=user_id)
        db.session.add(session)
        db.session.commit()
    return session


@chat_bp.route("/chat", methods=["POST"])
@optional_auth
def chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()

    if not message:
        return jsonify(error_response("INVALID_REQUEST", "message is required")), 400

    user_id = g.current_user.id if getattr(g, "current_user", None) else None
    session = _get_or_create_session(payload.get("session_id"), user_id)

    result = chatbot_service.handle_message(message, session=session)

    user_msg = ChatMessage(session_id=session.id, sender="user", message=message)
    bot_msg = ChatMessage(
        session_id=session.id, sender="bot", message=result["reply"],
        intent=result["intent"], response_source=result["source"],
    )
    db.session.add_all([user_msg, bot_msg])
    db.session.commit()

    return jsonify(success_response(
        message=result["reply"],
        intent=result["intent"],
        source=result["source"],
        data=result["data"],
        session_id=session.session_id,
        message_id=bot_msg.id,
    ))


@chat_bp.route("/chat/history", methods=["GET"])
def chat_history():
    session_id = request.args.get("session_id")
    if not session_id:
        return jsonify(error_response("INVALID_REQUEST", "session_id query param is required")), 400

    session = ChatSession.query.filter_by(session_id=session_id).first()
    if not session:
        return jsonify(success_response(history=[]))

    return jsonify(success_response(history=[m.to_dict() for m in session.messages]))
