"""Coach / evaluator routes for review queues, video inspection, and official grading."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from app.assessments import services as assessment_services
from app.assessments.forms import EvaluatorReviewForm
from app.auth.decorators import role_required
from app.auth.roles import EVALUATOR

bp = Blueprint("evaluator", __name__, url_prefix="/evaluator")


@bp.route("/dashboard")
@role_required(EVALUATOR)
def dashboard():
    status_filter = request.args.get("status", "all")
    submissions = assessment_services.list_assessments_for_evaluator(status_filter=status_filter)
    stats = assessment_services.get_assessment_statistics()
    return render_template(
        "evaluator/dashboard.html",
        submissions=submissions,
        stats=stats,
        current_filter=status_filter,
    )


@bp.route("/assessments/<assessment_id>", methods=["GET", "POST"])
@role_required(EVALUATOR)
def review_assessment(assessment_id: str):
    assessment = assessment_services.get_assessment_by_id(assessment_id)
    if not assessment:
        abort(404)

    form = EvaluatorReviewForm()
    ai_eval = assessment.get("ai_evaluation", {})

    # Pre-populate defaults from existing evaluation or AI findings
    if request.method == "GET":
        existing_eval = assessment.get("evaluator_evaluation")
        if existing_eval:
            form.decision.data = existing_eval.get("decision", "approved")
            form.coach_marks.data = existing_eval.get("marks", 80)
            form.technique_score.data = existing_eval.get("technique_score", 30)
            form.effort_score.data = existing_eval.get("effort_score", 25)
            form.execution_score.data = existing_eval.get("execution_score", 25)
            form.verified_reps.data = existing_eval.get("verified_reps")
            form.feedback.data = existing_eval.get("feedback", "")
        else:
            # Pre-fill with AI benchmark
            form.coach_marks.data = ai_eval.get("total_mark", 75)
            ai_reps = ai_eval.get("metrics", {}).get("reps")
            if isinstance(ai_reps, int):
                form.verified_reps.data = ai_reps

    if form.validate_on_submit():
        try:
            assessment_services.evaluate_assessment(
                assessment_id=assessment["_id"],
                evaluator_user_id=current_user.object_id,
                decision=form.decision.data,
                coach_marks=form.coach_marks.data,
                technique_score=form.technique_score.data,
                effort_score=form.effort_score.data,
                execution_score=form.execution_score.data,
                feedback=form.feedback.data,
                verified_reps=form.verified_reps.data,
            )
            flash(
                f"Evaluation saved! Officially awarded {form.coach_marks.data}/100 marks to {assessment.get('athlete_name')}.",
                "success",
            )
            return redirect(url_for("evaluator.dashboard"))
        except Exception as err:
            flash(f"Error submitting evaluation: {err}", "error")

    return render_template(
        "evaluator/review.html",
        assessment=assessment,
        form=form,
    )
