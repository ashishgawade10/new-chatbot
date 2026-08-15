"""Flask application factory."""

import os
from flask import Flask, jsonify, render_template
from backend.config import Config
from backend.extensions import db, cors
from backend.utils.helpers import success_response, error_response
from backend.utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config_object=Config):
    app = Flask(
        __name__,
        template_folder=os.path.join(config_object.BASE_DIR, "templates"),
        static_folder=os.path.join(config_object.BASE_DIR, "static"),
    )
    app.config.from_object(config_object)

    db.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    _register_blueprints(app)
    _register_error_handlers(app)
    _register_core_routes(app)

    return app


def _register_blueprints(app):
    from backend.routes.chat_routes import chat_bp
    from backend.routes.auth_routes import auth_bp
    from backend.routes.flight_routes import flight_bp
    from backend.routes.airport_routes import airport_bp
    from backend.routes.feedback_routes import feedback_bp
    from backend.routes.admin_routes import admin_bp

    app.register_blueprint(chat_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(flight_bp, url_prefix="/api")
    app.register_blueprint(airport_bp, url_prefix="/api")
    app.register_blueprint(feedback_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api")


def _register_core_routes(app):
    @app.route("/")
    def index():
        return render_template("index.html", airport_name=app.config.get("AIRPORT_NAME"))

    @app.route("/login")
    def login_page():
        return render_template("login.html")

    @app.route("/register")
    def register_page():
        return render_template("register.html")

    @app.route("/admin")
    def admin_page():
        return render_template("admin.html")

    @app.route("/api/health", methods=["GET"])
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))
            db_status = "connected"
        except Exception as exc:  # noqa: BLE001 - deliberately broad for a health check
            logger.error("Health check DB failure: %s", exc)
            db_status = "unavailable"
        return jsonify(success_response(status="healthy", database=db_status))

    @app.route("/api/status", methods=["GET"])
    def status():
        from backend.models import Facility, Restaurant, Airport
        return jsonify(success_response(
            backend="running",
            database="connected",
            datasets_loaded={
                "airports": Airport.query.count(),
                "facilities": Facility.query.count(),
                "restaurants": Restaurant.query.count(),
            },
            flight_api_configured=bool(app.config.get("AVIATIONSTACK_API_KEY")),
            weather_api_configured=bool(app.config.get("OPENWEATHER_API_KEY")),
        ))


def _register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(e):
        return jsonify(error_response("NOT_FOUND", "The requested resource was not found")), 404

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify(error_response("BAD_REQUEST", "The request could not be understood")), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify(error_response("UNAUTHORIZED", "Authentication required")), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify(error_response("FORBIDDEN", "You do not have access to this resource")), 403

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify(error_response("METHOD_NOT_ALLOWED", "This method is not allowed on this endpoint")), 405

    @app.errorhandler(500)
    def internal_error(e):
        logger.error("Unhandled server error: %s", e)
        return jsonify(error_response("INTERNAL_ERROR", "Something went wrong. Please try again.")), 500
