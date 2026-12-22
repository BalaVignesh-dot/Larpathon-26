"""Assessment management, video storage, AI evaluation and coach grading services."""
from __future__ import annotations

import logging
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from bson import ObjectId
from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from app.analysis.engine import analyze_video, get_test_metadata
from app.audit import services as audit
from app.database import get_db

logger = logging.getLogger(__name__)


def save_video_file(file: FileStorage) -> tuple[str, Path, str]:
    """Save an uploaded video safely with a unique random hex stem.
    
    Returns (video_filename, full_file_path, original_filename).
    """
    upload_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "videos"
    upload_dir.mkdir(parents=True, exist_ok=True)

    original_name = secure_filename(file.filename or "video.mp4")
    ext = Path(original_name).suffix.lower()
    if not ext:
        ext = ".mp4"
    if ext.lstrip(".") not in current_app.config.get("ALLOWED_VIDEO_EXTENSIONS", {"mp4", "mov", "avi", "webm", "mkv"}):
        raise ValueError(f"Unsupported file format '{ext}'. Allowed: mp4, mov, avi, webm, mkv.")

    unique_stem = secrets.token_hex(16)
    filename = f"{unique_stem}{ext}"
    target_path = upload_dir / filename
    file.save(str(target_path))

    return filename, target_path, original_name


def create_and_analyze_assessment(
    *,
    athlete_user_id: ObjectId,
    test_type: str,
    video_file: FileStorage,
    notes: str | None = None,
) -> dict[str, Any]:
    """Save video, execute computer-vision performance evaluation, and persist assessment."""
    filename, video_path, orig_name = save_video_file(video_file)

    thumb_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "thumbnails"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    thumb_filename = f"{Path(filename).stem}.jpg"
    thumb_path = thumb_dir / thumb_filename

    # Execute computer-vision performance assessment & mark calculation
    logger.info("Starting CV performance assessment on %s for test %s", filename, test_type)
    analysis_result = analyze_video(video_path, test_type=test_type, thumbnail_output_path=thumb_path)
    logger.info("Assessment finished. Awarded %d marks (grade %s)", analysis_result["total_mark"], analysis_result["grade"])

    now = datetime.now(timezone.utc)
    assessment_doc = {
        "athlete_id": athlete_user_id,
        "test_type": test_type,
        "test_title": analysis_result["test_title"],
        "video_filename": filename,
        "thumbnail_filename": thumb_filename if thumb_path.exists() else None,
        "original_filename": orig_name,
        "notes": notes.strip() if notes else None,
        "status": "pending_review",  # Ready for coach/evaluator review
        "submitted_at": now,
        "ai_evaluation": analysis_result,
        "assigned_evaluator_id": None,
        "evaluator_evaluation": None,
        "verified_at": None,
        "created_at": now,
        "updated_at": now,
    }

    db = get_db()
    res = db.assessments.insert_one(assessment_doc)
    assessment_doc["_id"] = res.inserted_id

    # Persist analysis job record
    db.analysis_jobs.insert_one({
        "assessment_id": res.inserted_id,
        "job_status": "completed",
        "started_at": now,
        "completed_at": now,
        "created_at": now,
        "metrics_summary": {
            "total_mark": analysis_result["total_mark"],
            "grade": analysis_result["grade"],
            "metrics": analysis_result["metrics"],
        },
    })

    # Audit log
    audit.log_event(
        audit.ASSESSMENT_SUBMITTED,
        actor_user_id=athlete_user_id,
        target_user_id=athlete_user_id,
        details={
            "assessment_id": str(res.inserted_id),
            "test_type": test_type,
            "total_mark": analysis_result["total_mark"],
        },
    )

    return assessment_doc


def get_assessment_by_id(assessment_id: ObjectId | str) -> dict[str, Any] | None:
    """Fetch assessment by ID and hydrate athlete & evaluator profiles."""
    if isinstance(assessment_id, str):
        try:
            assessment_id = ObjectId(assessment_id)
        except Exception:
            return None

    db = get_db()
    doc = db.assessments.find_one({"_id": assessment_id})
    if not doc:
        return None

    # Hydrate athlete details
    athlete_user = db.users.find_one({"_id": doc["athlete_id"]})
    athlete_profile = db.athletes.find_one({"user_id": doc["athlete_id"]})
    doc["athlete_name"] = athlete_user["name"] if athlete_user else "Unknown Athlete"
    doc["athlete_email"] = athlete_user["email"] if athlete_user else ""
    doc["athlete_sport"] = athlete_profile.get("sport") if athlete_profile else None
    doc["athlete_academy"] = athlete_profile.get("academy") if athlete_profile else None

    # Hydrate evaluator details if verified
    if doc.get("assigned_evaluator_id"):
        eval_user = db.users.find_one({"_id": doc["assigned_evaluator_id"]})
        doc["evaluator_name"] = eval_user["name"] if eval_user else "Authorized Evaluator"
    else:
        doc["evaluator_name"] = None

    return doc


def list_assessments_for_athlete(athlete_user_id: ObjectId) -> list[dict[str, Any]]:
    """Get all assessments submitted by a specific athlete."""
    db = get_db()
    cursor = db.assessments.find({"athlete_id": athlete_user_id}).sort("submitted_at", -1)
    return list(cursor)


def list_assessments_for_evaluator(
    evaluator_user_id: ObjectId | None = None,
    status_filter: str | None = None,
) -> list[dict[str, Any]]:
    """List submissions for coach review."""
    db = get_db()
    query: dict[str, Any] = {}
    if status_filter and status_filter != "all":
        query["status"] = status_filter

    submissions = list(db.assessments.find(query).sort("submitted_at", -1))
    # Batch hydrate athlete users
    athlete_ids = list({s["athlete_id"] for s in submissions if "athlete_id" in s})
    users_by_id = {u["_id"]: u for u in db.users.find({"_id": {"$in": athlete_ids}})}
    athletes_by_uid = {a["user_id"]: a for a in db.athletes.find({"user_id": {"$in": athlete_ids}})}

    for s in submissions:
        uid = s.get("athlete_id")
        u = users_by_id.get(uid)
        a = athletes_by_uid.get(uid)
        s["athlete_name"] = u["name"] if u else "Athlete"
        s["athlete_email"] = u["email"] if u else ""
        s["athlete_sport"] = a.get("sport") if a else None

    return submissions


def evaluate_assessment(
    *,
    assessment_id: ObjectId,
    evaluator_user_id: ObjectId,
    decision: str,
    coach_marks: int,
    technique_score: int,
    effort_score: int,
    execution_score: int,
    feedback: str,
    verified_reps: int | None = None,
) -> dict[str, Any]:
    """Record official evaluator marks and decision."""
    db = get_db()
    assessment = db.assessments.find_one({"_id": assessment_id})
    if not assessment:
        raise ValueError("Assessment not found.")

    new_status = "verified" if decision == "approved" else "rejected"
    now = datetime.now(timezone.utc)

    eval_data = {
        "evaluator_id": evaluator_user_id,
        "decision": decision,
        "marks": coach_marks,
        "technique_score": technique_score,
        "effort_score": effort_score,
        "execution_score": execution_score,
        "feedback": feedback.strip(),
        "verified_reps": verified_reps,
        "evaluated_at": now,
    }

    db.assessments.update_one(
        {"_id": assessment_id},
        {
            "$set": {
                "status": new_status,
                "assigned_evaluator_id": evaluator_user_id,
                "evaluator_evaluation": eval_data,
                "verified_at": now,
                "updated_at": now,
            }
        },
    )

    # Insert into verification_logs
    db.verification_logs.insert_one({
        "assessment_id": assessment_id,
        "evaluator_id": evaluator_user_id,
        "decision": decision,
        "coach_marks": coach_marks,
        "feedback": feedback.strip(),
        "created_at": now,
    })

    # Notification for the athlete
    db.notifications.insert_one({
        "recipient_user_id": assessment["athlete_id"],
        "is_read": False,
        "title": f"Assessment {new_status.capitalize()}: {assessment.get('test_title', 'Fitness Test')}",
        "message": f"Your coach evaluated your video with {coach_marks}/100 marks. Feedback: {feedback[:120]}...",
        "assessment_id": assessment_id,
        "created_at": now,
    })

    # Audit log
    audit.log_event(
        audit.ASSESSMENT_EVALUATED,
        actor_user_id=evaluator_user_id,
        target_user_id=assessment["athlete_id"],
        details={
            "assessment_id": str(assessment_id),
            "status": new_status,
            "coach_marks": coach_marks,
        },
    )

    return get_assessment_by_id(assessment_id)  # type: ignore


def get_assessment_statistics() -> dict[str, Any]:
    """Get aggregated statistics across assessments."""
    db = get_db()
    total = db.assessments.count_documents({})
    pending = db.assessments.count_documents({"status": "pending_review"})
    verified = db.assessments.count_documents({"status": "verified"})
    rejected = db.assessments.count_documents({"status": "rejected"})

    pipeline = [
        {"$match": {"ai_evaluation.total_mark": {"$exists": True}}},
        {"$group": {"_id": None, "avg_ai_marks": {"$avg": "$ai_evaluation.total_mark"}}},
    ]
    ai_avg_res = list(db.assessments.aggregate(pipeline))
    raw_ai = ai_avg_res[0].get("avg_ai_marks") if ai_avg_res else None
    avg_ai_mark = round(raw_ai, 1) if raw_ai is not None else 0.0

    coach_pipeline = [
        {"$match": {"evaluator_evaluation.marks": {"$exists": True}}},
        {"$group": {"_id": None, "avg_coach_marks": {"$avg": "$evaluator_evaluation.marks"}}},
    ]
    coach_avg_res = list(db.assessments.aggregate(coach_pipeline))
    raw_coach = coach_avg_res[0].get("avg_coach_marks") if coach_avg_res else None
    avg_coach_mark = round(raw_coach, 1) if raw_coach is not None else 0.0

    return {
        "total": total,
        "pending": pending,
        "verified": verified,
        "rejected": rejected,
        "avg_ai_mark": avg_ai_mark,
        "avg_coach_mark": avg_coach_mark,
    }
