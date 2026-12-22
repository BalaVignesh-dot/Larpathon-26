"""Unit and integration tests for video assessment, CV performance evaluation, and coach grading."""
import io
from pathlib import Path

import cv2
import numpy as np
import pytest
from bson import ObjectId

from app.analysis.engine import calculate_angle, grade_for_mark, analyze_video
from app.assessments import services as assessment_services
from app.auth.roles import ATHLETE, EVALUATOR, ADMIN


def test_calculate_angle():
    # 90 degree angle
    a = (0.0, 1.0)
    b = (0.0, 0.0)
    c = (1.0, 0.0)
    assert round(calculate_angle(a, b, c)) == 90

    # 180 degree straight line
    a = (-1.0, 0.0)
    b = (0.0, 0.0)
    c = (1.0, 0.0)
    assert round(calculate_angle(a, b, c)) == 180


def test_grade_for_mark():
    assert grade_for_mark(95)[0] == "A+"
    assert grade_for_mark(85)[0] == "A"
    assert grade_for_mark(75)[0] == "B"
    assert grade_for_mark(65)[0] == "C"
    assert grade_for_mark(45)[0] == "D"


def _create_sample_video(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(str(path), fourcc, 15.0, (320, 240))
    for i in range(30):
        frame = np.zeros((240, 320, 3), dtype=np.uint8)
        cv2.circle(frame, (160, 120 + int(20 * np.sin(i / 2.0))), 25, (0, 255, 100), -1)
        out.write(frame)
    out.release()


def test_analyze_video(tmp_path):
    video_file = tmp_path / "sample_drill.mp4"
    _create_sample_video(video_file)

    thumb_file = tmp_path / "thumb.jpg"
    res = analyze_video(video_file, test_type="pushups", thumbnail_output_path=thumb_file)

    assert res["test_type"] == "pushups"
    assert res["total_mark"] >= 0 and res["total_mark"] <= 100
    assert "metrics" in res
    assert "observations" in res
    assert "category_scores" in res
    assert res["duration_seconds"] > 0


def test_assessment_flow_and_evaluator_grading(app, client, make_user, tmp_path):
    athlete_user = make_user(ATHLETE, email="athlete1@test.com")
    evaluator_user = make_user(EVALUATOR, email="eval1@test.com")

    # Create dummy video file
    video_file = tmp_path / "perf.mp4"
    _create_sample_video(video_file)

    with app.app_context():
        with open(video_file, "rb") as f:
            from werkzeug.datastructures import FileStorage
            storage = FileStorage(stream=io.BytesIO(f.read()), filename="perf.mp4", content_type="video/mp4")
            assessment = assessment_services.create_and_analyze_assessment(
                athlete_user_id=athlete_user["_id"],
                test_type="pushups",
                video_file=storage,
                notes="Targeting personal best",
            )

        assert assessment["status"] == "pending_review"
        assert assessment["ai_evaluation"]["total_mark"] >= 0

        # Evaluator reviews and awards official marks
        evaluated = assessment_services.evaluate_assessment(
            assessment_id=assessment["_id"],
            evaluator_user_id=evaluator_user["_id"],
            decision="approved",
            coach_marks=88,
            technique_score=36,
            effort_score=26,
            execution_score=26,
            feedback="Strong cadence and consistent elbow depth throughout.",
            verified_reps=12,
        )

        assert evaluated["status"] == "verified"
        assert evaluated["evaluator_evaluation"]["marks"] == 88
        assert evaluated["evaluator_evaluation"]["decision"] == "approved"
        assert evaluated["evaluator_evaluation"]["verified_reps"] == 12

        # Verify statistics update
        stats = assessment_services.get_assessment_statistics()
        assert stats["total"] == 1
        assert stats["verified"] == 1
        assert stats["avg_coach_mark"] == 88.0
