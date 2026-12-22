"""Athlete routes for dashboard, video assessment upload, and performance review."""
from bson import ObjectId
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from app.analysis.engine import SUPPORTED_TESTS
from app.assessments import services as assessment_services
from app.assessments.forms import AssessmentUploadForm
from app.auth.decorators import role_required
from app.auth.roles import ATHLETE

from . import services

bp = Blueprint("athlete", __name__, url_prefix="/athlete")


@bp.route("/dashboard")
@role_required(ATHLETE)
def dashboard():
    profile = services.get_profile_for_user(current_user.object_id)
    completeness = services.profile_completeness(profile)
    assessments = assessment_services.list_assessments_for_athlete(current_user.object_id)
    return render_template(
        "athlete/dashboard.html",
        profile=profile,
        completeness=completeness,
        assessments=assessments,
        supported_tests=SUPPORTED_TESTS,
    )


@bp.route("/assessments/new", methods=["GET", "POST"])
@role_required(ATHLETE)
def new_assessment():
    form = AssessmentUploadForm()
    selected_test = request.args.get("test", "pushups")
    if request.method == "GET" and selected_test in SUPPORTED_TESTS:
        form.test_type.data = selected_test

    if form.validate_on_submit():
        try:
            assessment = assessment_services.create_and_analyze_assessment(
                athlete_user_id=current_user.object_id,
                test_type=form.test_type.data,
                video_file=form.video.data,
                notes=form.notes.data,
            )
            ai_eval = assessment.get("ai_evaluation", {})
            flash(
                f"Video analyzed successfully! Automated AI Score: {ai_eval.get('total_mark', 0)}/100 marks ({ai_eval.get('grade', '')}). Submitted to coaches for verification.",
                "success",
            )
            return redirect(url_for("athlete.view_assessment", assessment_id=str(assessment["_id"])))
        except ValueError as err:
            flash(str(err), "error")
        except Exception as err:
            flash(f"Assessment processing error: {err}", "error")

    return render_template(
        "athlete/new_assessment.html",
        form=form,
        tests=SUPPORTED_TESTS,
    )


@bp.route("/assessments/<assessment_id>")
@role_required(ATHLETE)
def view_assessment(assessment_id: str):
    assessment = assessment_services.get_assessment_by_id(assessment_id)
    if not assessment:
        abort(404)
    # Athletes can only view their own assessments
    if assessment["athlete_id"] != current_user.object_id:
        abort(403)

    return render_template("athlete/assessment_detail.html", assessment=assessment)
