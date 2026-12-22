"""Administrator area. Stage 1: dashboard with real account counts and the
recent security audit trail. Account management tools arrive in Stage 6."""
from flask import Blueprint, render_template

from app.assessments import services as assessment_services
from app.audit import services as audit
from app.auth import services as auth_services
from app.auth.decorators import role_required
from app.auth.roles import ADMIN

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/dashboard")
@role_required(ADMIN)
def dashboard():
    counts = auth_services.count_users_by_role()
    events = audit.recent_events(limit=12)
    stats = assessment_services.get_assessment_statistics()
    recent_assessments = assessment_services.list_assessments_for_evaluator()[:6]
    return render_template(
        "admin/dashboard.html",
        counts=counts,
        events=events,
        stats=stats,
        recent_assessments=recent_assessments,
    )
