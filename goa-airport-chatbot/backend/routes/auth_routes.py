from functools import wraps
from flask import Blueprint, request, jsonify, g
from backend.extensions import db
from backend.models import User
from backend.utils.security import hash_password, verify_password, generate_token, decode_token
from backend.utils.validators import is_valid_email, is_valid_password, require_fields
from backend.utils.helpers import success_response, error_response
from backend.utils.logger import get_logger

logger = get_logger(__name__)
auth_bp = Blueprint("auth", __name__)


def _get_token_from_header():
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        return header[len("Bearer "):].strip()
    return None


def optional_auth(fn):
    """Attaches g.current_user if a valid token is present; never blocks the request."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        g.current_user = None
        token = _get_token_from_header()
        if token:
            payload = decode_token(token)
            if payload:
                g.current_user = User.query.get(payload.get("user_id"))
        return fn(*args, **kwargs)
    return wrapper


def login_required(fn):
    @wraps(fn)
    @optional_auth
    def wrapper(*args, **kwargs):
        if not g.current_user:
            return jsonify(error_response("UNAUTHORIZED", "Authentication required")), 401
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    @optional_auth
    def wrapper(*args, **kwargs):
        if not g.current_user:
            return jsonify(error_response("UNAUTHORIZED", "Authentication required")), 401
        if g.current_user.role != "admin":
            return jsonify(error_response("FORBIDDEN", "Admin access required")), 403
        return fn(*args, **kwargs)
    return wrapper


@auth_bp.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    missing = require_fields(data, ["name", "email", "password"])
    if missing:
        return jsonify(error_response("INVALID_REQUEST", f"Missing fields: {', '.join(missing)}")), 400

    email = data["email"].strip().lower()
    if not is_valid_email(email):
        return jsonify(error_response("INVALID_REQUEST", "Invalid email address")), 400
    if not is_valid_password(data["password"]):
        return jsonify(error_response("INVALID_REQUEST", "Password must be at least 6 characters")), 400

    if User.query.filter_by(email=email).first():
        return jsonify(error_response("CONFLICT", "An account with this email already exists")), 409

    user = User(name=data["name"].strip(), email=email, password_hash=hash_password(data["password"]),
                role="passenger")
    db.session.add(user)
    db.session.commit()

    token = generate_token(user.id, user.role)
    return jsonify(success_response(message="Account created", token=token, user=user.to_dict())), 201


@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    missing = require_fields(data, ["email", "password"])
    if missing:
        return jsonify(error_response("INVALID_REQUEST", f"Missing fields: {', '.join(missing)}")), 400

    email = data["email"].strip().lower()
    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(data["password"], user.password_hash):
        return jsonify(error_response("UNAUTHORIZED", "Invalid email or password")), 401

    token = generate_token(user.id, user.role)
    return jsonify(success_response(message="Login successful", token=token, user=user.to_dict()))


@auth_bp.route("/auth/logout", methods=["POST"])
def logout():
    # Stateless JWT: logout is handled client-side by discarding the token.
    return jsonify(success_response(message="Logged out"))


@auth_bp.route("/profile", methods=["GET"])
@login_required
def profile():
    return jsonify(success_response(user=g.current_user.to_dict()))
