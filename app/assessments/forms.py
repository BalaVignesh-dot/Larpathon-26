"""WTForms for assessment submission and evaluator review."""
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import IntegerField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.analysis.engine import SUPPORTED_TESTS

TEST_CHOICES = [(k, v["title"]) for k, v in SUPPORTED_TESTS.items()]


class AssessmentUploadForm(FlaskForm):
    test_type = SelectField(
        "Fitness Test",
        choices=TEST_CHOICES,
        validators=[DataRequired(message="Please select a test type.")],
    )
    video = FileField(
        "Performance Video Footage",
        validators=[
            FileRequired(message="Please choose a video file to upload."),
            FileAllowed(["mp4", "mov", "avi", "webm", "mkv"], "Supported video formats: MP4, MOV, AVI, WEBM, MKV."),
        ],
    )
    notes = TextAreaField(
        "Athlete Notes (Optional)",
        validators=[Optional(), Length(max=500, message="Notes must be 500 characters or fewer.")],
    )


class EvaluatorReviewForm(FlaskForm):
    decision = SelectField(
        "Evaluation Decision",
        choices=[
            ("approved", "Verified & Approved"),
            ("rejected", "Needs Retake / Rejected"),
        ],
        validators=[DataRequired(message="Select a verification decision.")],
    )
    coach_marks = IntegerField(
        "Official Coach Marks (0–100)",
        validators=[
            DataRequired(message="Please enter marks between 0 and 100."),
            NumberRange(min=0, max=100, message="Marks must be between 0 and 100."),
        ],
    )
    technique_score = IntegerField(
        "Form & Biomechanics (0–40)",
        default=30,
        validators=[
            DataRequired(),
            NumberRange(min=0, max=40, message="Technique score must be between 0 and 40."),
        ],
    )
    effort_score = IntegerField(
        "Effort & Stamina (0–30)",
        default=25,
        validators=[
            DataRequired(),
            NumberRange(min=0, max=30, message="Effort score must be between 0 and 30."),
        ],
    )
    execution_score = IntegerField(
        "Rep Execution & Volume (0–30)",
        default=25,
        validators=[
            DataRequired(),
            NumberRange(min=0, max=30, message="Execution score must be between 0 and 30."),
        ],
    )
    verified_reps = IntegerField(
        "Verified Rep Count",
        validators=[Optional(), NumberRange(min=0, message="Rep count must be non-negative.")],
    )
    feedback = TextAreaField(
        "Coach Feedback & Observations",
        validators=[
            DataRequired(message="Please provide qualitative feedback for the athlete."),
            Length(min=10, max=1000, message="Feedback must be between 10 and 1000 characters."),
        ],
    )
