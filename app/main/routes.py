"""Public pages, health check, and the role-aware /dashboard redirect."""
from __future__ import annotations

import logging

from pathlib import Path
from flask import Blueprint, current_app, jsonify, redirect, render_template, send_file, url_for
from flask_login import current_user, login_required

from app.auth.roles import ROLE_HOME_ENDPOINTS
from app.database import ping

logger = logging.getLogger(__name__)
bp = Blueprint("main", __name__)


@bp.route("/download-report")
def download_report():
    pdf_path = Path(current_app.root_path).parent / "AthletiQ_Micro_Project_Report.pdf"
    if not pdf_path.exists():
        return "Report file not found. Please generate it first.", 404
    return send_file(
        pdf_path,
        as_attachment=True,
        download_name="AthletiQ_Micro_Project_Report.pdf",
        mimetype="application/pdf",
    )


@bp.route("/")
def landing():
    return render_template("landing.html")


@bp.route("/dashboard")
def dashboard():
    return redirect(url_for(ROLE_HOME_ENDPOINTS.get(current_user.role, "main.landing")))


@bp.route("/healthz")
def healthz():
    try:
        ping()
        return jsonify(status="ok", database="ok"), 200
    except Exception as exc:  # noqa: BLE001
        logger.warning("Health check failed: %s", exc)
        return jsonify(status="degraded", database="unreachable"), 503
