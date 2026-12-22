"""Consistent error pages (HTML) and JSON errors for API-style requests."""
from __future__ import annotations

import logging

from flask import Flask, jsonify, render_template, request
from flask_wtf.csrf import CSRFError
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

logger = logging.getLogger(__name__)

MESSAGES = {
    400: ("Bad request", "The request could not be understood. Please check the form and try again."),
    401: ("Sign-in required", "Please sign in to continue."),
    403: ("Access denied", "Your account doesn't have permission to view this page."),
    404: ("Page not found", "The page you're looking for doesn't exist or has moved."),
    405: ("Method not allowed", "This action isn't available on this page."),
    413: ("File too large", "The upload exceeds the maximum allowed size."),
    429: ("Too many attempts", "You've made too many requests. Please wait a minute and try again."),
    500: ("Something went wrong", "An unexpected error occurred. It has been logged."),
    503: ("Service unavailable", "The database is temporarily unreachable. Please try again shortly."),
}


def _wants_json() -> bool:
    best = request.accept_mimetypes.best_match(["application/json", "text/html"])
    return best == "application/json" and request.accept_mimetypes[best] > request.accept_mimetypes["text/html"]


def render_error(code: int, message: str | None = None):
    title, default_message = MESSAGES.get(code, MESSAGES[500])
    message = message or default_message
    if _wants_json():
        return jsonify(error=title, message=message, status=code), code
    return render_template("errors/error.html", code=code, title=title, message=message), code


def register_error_handlers(app: Flask) -> None:
    for code in (400, 401, 403, 404, 405, 413, 429):
        app.register_error_handler(code, lambda e, c=code: render_error(c))

    @app.errorhandler(CSRFError)
    def _csrf(e):
        return render_error(400, "Your form session expired or was invalid. Refresh the page and try again.")

    @app.errorhandler(ServerSelectionTimeoutError)
    @app.errorhandler(ConnectionFailure)
    def _db_down(e):
        logger.error("Database unavailable: %s", e)
        return render_error(503)

    @app.errorhandler(500)
    def _server_error(e):
        logger.exception("Unhandled server error")
        return render_error(500)
