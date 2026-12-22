"""AthletiQ application factory."""
from __future__ import annotations

import logging

from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import get_config
from .database import init_db
from .database.indexes import ensure_database
from .errors import register_error_handlers
from .extensions import csrf, limiter, login_manager
from .logging_config import configure_logging

logger = logging.getLogger(__name__)

# Content-Security-Policy: only our own assets plus the pinned CDNs we use.
CSP = "; ".join(
    [
        "default-src 'self'",
        "script-src 'self' https://cdn.jsdelivr.net https://unpkg.com",
        "style-src 'self' https://cdn.jsdelivr.net https://fonts.googleapis.com",
        "font-src 'self' https://fonts.gstatic.com",
        "img-src 'self' data: blob:",
        "media-src 'self' blob:",
        "connect-src 'self'",
        "frame-ancestors 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "object-src 'none'",
    ]
)


def create_app(config_name: str | None = None, *, mongo_client=None, config_overrides: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    config_class = get_config(config_name)
    app.config.from_object(config_class)
    if config_overrides:
        app.config.update(config_overrides)
    config_class.validate(app.config)

    configure_logging(app)
    if app.config.get("_EPHEMERAL_SECRET_KEY"):
        logger.warning("SECRET_KEY not set — using a temporary key. Sessions will reset on restart.")

    if app.config.get("TRUST_PROXY"):
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    # Database
    init_db(app, client=mongo_client)
    if app.config.get("AUTO_INIT_DB"):
        try:
            ensure_database(app.extensions["mongo_db"], apply_validators=app.config["ENABLE_SCHEMA_VALIDATION"])
        except Exception as exc:  # noqa: BLE001
            # Don't crash the server; /healthz and the 503 page will report the problem.
            logger.error("Could not initialise MongoDB (check MONGO_URI and Atlas network access): %s", exc)

    # Extensions
    csrf.init_app(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please sign in to continue."
    login_manager.login_message_category = "info"
    login_manager.session_protection = "basic"

    from .auth.models import User
    from .auth.services import get_user_by_id

    @login_manager.user_loader
    def load_user(user_id: str):
        doc = get_user_by_id(user_id)
        # Deactivated or deleted accounts are signed out on their next request.
        if doc is None or not doc.get("is_active", False):
            return None
        return User(doc)

    @app.before_request
    def _dev_screenshot_login():
        from flask import request
        from flask_login import login_user
        from .auth.services import get_user_by_email
        from .auth.models import User
        if app.debug and request.args.get("dev_user"):
            doc = get_user_by_email(request.args.get("dev_user"))
            if doc:
                login_user(User(doc))

    # Blueprints
    from .admin.routes import bp as admin_bp
    from .athlete.routes import bp as athlete_bp
    from .auth.routes import bp as auth_bp
    from .evaluator.routes import bp as evaluator_bp
    from .main.routes import bp as main_bp
    from .media.routes import bp as media_bp

    for bp in (main_bp, auth_bp, athlete_bp, evaluator_bp, admin_bp, media_bp):
        app.register_blueprint(bp)

    register_error_handlers(app)

    @app.after_request
    def _security_headers(response):
        response.headers.setdefault("Content-Security-Policy", CSP)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if app.config.get("SESSION_COOKIE_SECURE"):
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        return response

    @app.context_processor
    def _inject_globals():
        return {"app_name": app.config["APP_NAME"]}

    return app
