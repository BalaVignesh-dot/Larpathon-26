"""Build a 23-page Micro Project Report PDF for AthletiQ matching the reference document format, font, size, and layout."""
import base64
import html
import subprocess
from pathlib import Path


def img_b64(path: str) -> str:
    p = Path(path)
    if not p.exists():
        return ""
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    data = base64.b64encode(p.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{data}"


logo_b64 = img_b64("report_assets/college_logo_2_0.png")
fig2_1_b64 = img_b64("report_assets/fig2_1_project_structure.png")
fig3_1_b64 = img_b64("report_assets/fig3_1_landing.png")
fig3_2_b64 = img_b64("report_assets/fig3_2_athlete_dashboard.png")
fig3_3_b64 = img_b64("report_assets/fig3_3_admin_dashboard.png")
fig3_4_b64 = img_b64("report_assets/fig3_4_login.png")
fig3_5_b64 = img_b64("report_assets/fig3_5_new_assessment.png")
fig3_6_b64 = img_b64("report_assets/fig3_6_scorecard.png")
fig3_7_b64 = img_b64("report_assets/fig3_7_evaluator_queue.png")
fig3_8_b64 = img_b64("report_assets/fig3_8_evaluator_review.png")

CSS = """
@page {
  size: 8.5in 11in;
  margin: 0;
}
* {
  box-sizing: border-box;
}
body {
  margin: 0;
  padding: 0;
  background: #e8e8e8;
  font-family: "Times New Roman", Times, serif;
  color: #000;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.page-sheet {
  width: 8.5in;
  height: 11in;
  margin: 0 auto;
  padding: 0.4in;
  background: #ffffff;
  page-break-after: always;
  break-after: page;
  position: relative;
  overflow: hidden;
}
.page-border {
  width: 100%;
  height: 100%;
  border: 1.5pt solid #000000;
  padding: 0.45in 0.55in;
  position: relative;
  display: flex;
  flex-direction: column;
}
.center { text-align: center; }
.justify { text-align: justify; text-justify: inter-word; }
.bold { font-weight: bold; }
.italic { font-style: italic; }
.bold-italic { font-weight: bold; font-style: italic; }

.fs-18 { font-size: 18pt; line-height: 1.3; }
.fs-16 { font-size: 16pt; line-height: 1.35; }
.fs-14 { font-size: 14pt; line-height: 1.45; }
.fs-12 { font-size: 12pt; line-height: 1.4; }
.fs-11 { font-size: 11pt; line-height: 1.35; }
.fs-10 { font-size: 10pt; line-height: 1.3; }
.fs-9 { font-size: 9pt; line-height: 1.25; }

.p-text {
  font-size: 14pt;
  line-height: 1.55;
  text-align: justify;
  text-justify: inter-word;
  margin: 0 0 16pt 0;
  text-indent: 0;
}

.code-block {
  font-family: "Courier New", Courier, monospace;
  font-size: 9pt;
  line-height: 1.25;
  white-space: pre-wrap;
  word-break: break-word;
  color: #111;
  margin: 0;
}
.code-header {
  font-family: "Times New Roman", Times, serif;
  font-size: 11.5pt;
  font-weight: bold;
  margin: 6pt 0 3pt 0;
  color: #000;
}

.caption {
  font-size: 11pt;
  text-align: center;
  margin-top: 6pt;
  margin-bottom: 12pt;
  font-weight: normal;
}
.fig-img {
  max-width: 96%;
  max-height: 3.25in;
  object-fit: contain;
  display: block;
  margin: 0 auto;
  border: 1px solid #d0d0d0;
  border-radius: 2px;
}

.p-text-conclusion {
  font-size: 13pt;
  line-height: 1.48;
  text-align: justify;
  text-justify: inter-word;
  margin: 0 0 12pt 0;
  text-indent: 0;
}

.toc-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 30pt;
  font-size: 12pt;
}
.toc-table th, .toc-table td {
  border: 1.5pt solid #000;
  padding: 14pt 10pt;
}
.toc-table th {
  font-weight: bold;
  text-align: center;
}
"""

pages_html = []

# ==========================================
# PAGE 1: COVER PAGE
# ==========================================
pages_html.append(f"""
<div class="page-sheet">
  <div class="page-border center" style="justify-content: space-between; padding: 0.5in 0.4in;">
    <div>
      <div class="bold fs-14" style="letter-spacing: 0.04em;">23CS11E - WEBFRAMEWORK USING PYTHON</div>
      <div style="height: 22pt;"></div>
      <div class="bold fs-16">Micro Project</div>
      <div style="height: 18pt;"></div>
      <div class="bold fs-16">Report On</div>
      <div style="height: 20pt;"></div>
      <div class="bold fs-18">Sports Talent Assessment &amp; Verification Platform</div>
      <div style="height: 26pt;"></div>
      <div class="bold-italic fs-14">Submitted by</div>
      <div style="height: 16pt;"></div>
      <div class="bold fs-14">BALA VIGNESH I 24205043</div>
      <div style="height: 28pt;"></div>
      <div class="italic fs-14">In partial fulfillment for the award of the degree</div>
      <div class="italic fs-14" style="margin: 4pt 0;">of</div>
      <div class="bold-italic fs-14">BACHELOR OF ENGINEERING</div>
      <div class="bold-italic fs-14" style="margin: 4pt 0;">in</div>
      <div class="bold-italic fs-14">COMPUTER SCIENCE AND ENGINEERING</div>
    </div>

    <div>
      <img src="{logo_b64}" style="width: 100px; height: auto; margin-bottom: 12pt;" alt="College Logo">
      <div class="bold fs-14">NATIONAL ENGINEERING COLLEGE</div>
      <div class="bold fs-12" style="margin: 4pt 0;">(An Autonomous Institution affiliated to Anna University, Chennai)</div>
      <div class="bold fs-14">K.R.NAGAR, KOVILPATTI - 628503</div>
      <div style="height: 14pt;"></div>
      <div class="bold fs-14">OCTOBER – 2026</div>
    </div>
  </div>
</div>
""")

# ==========================================
# PAGE 2: BONAFIDE CERTIFICATE
# ==========================================
pages_html.append(f"""
<div class="page-sheet">
  <div class="page-border" style="justify-content: space-between; padding: 0.6in 0.5in;">
    <div class="center">
      <div class="bold fs-14">NATIONAL ENGINEERING COLLEGE</div>
      <div style="height: 6pt;"></div>
      <div class="bold fs-14">K.R.NAGAR, KOVILPATTI – 628503</div>
      <div style="height: 36pt;"></div>
      <img src="{logo_b64}" style="width: 105px; height: auto; margin-bottom: 40pt;" alt="College Logo">
      <div class="bold fs-14" style="letter-spacing: 0.05em; margin-bottom: 40pt;">BONAFIDE CERTIFICATE</div>
    </div>

    <div class="p-text" style="font-size: 14pt; line-height: 1.7; text-align: justify; margin: 0 10pt;">
      This is to certify that this project report is a Bonafide record of <strong>BALA VIGNESH I (24205043)</strong> work done for the course <strong>23CS11E - WEBFRAMEWORK USING PYTHON</strong> at the <strong>NATIONAL ENGINEERING COLLEGE</strong>, K.R. NAGAR, during the academic year 2025 – 2026 who carried out the project work under my supervision.
    </div>

    <div style="text-align: right; margin-top: 70pt; margin-bottom: 20pt; padding-right: 20pt;">
      <div class="bold fs-14">Course Instructor/Guide</div>
    </div>
  </div>
</div>
""")

# ==========================================
# PAGE 3: TABLE OF CONTENTS
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.6in 0.5in;">
    <div class="center bold fs-14" style="letter-spacing: 0.05em; margin-top: 10pt; margin-bottom: 20pt;">
      TABLE OF CONTENTS
    </div>

    <table class="toc-table">
      <thead>
        <tr>
          <th style="width: 22%;">CHAPTER<br>NO.</th>
          <th style="width: 58%;">TITLE</th>
          <th style="width: 20%;">PAGE NO</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="center">1</td>
          <td style="padding-left: 20pt;">INTRODUCTION</td>
          <td class="center">5</td>
        </tr>
        <tr>
          <td class="center">2</td>
          <td style="padding-left: 20pt;">IMPLEMENTATION</td>
          <td class="center">8</td>
        </tr>
        <tr>
          <td class="center">3</td>
          <td style="padding-left: 20pt;">IMPLEMENTATION RESULTS</td>
          <td class="center">19</td>
        </tr>
        <tr>
          <td class="center">4</td>
          <td style="padding-left: 20pt;">CONCLUSION</td>
          <td class="center">23</td>
        </tr>
      </tbody>
    </table>
  </div>
</div>
""")

# ==========================================
# PAGE 4: ABSTRACT
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.6in 0.55in;">
    <div class="center bold fs-14" style="letter-spacing: 0.05em; margin-bottom: 26pt;">
      ABSTRACT
    </div>

    <p class="p-text">
      The Sports Talent Assessment &amp; Verification Platform (AthletiQ) is an automated web-based application designed to modernize the identification and evaluation of athletic talent through video-based computer vision analysis and authorized coach verification. It provides an integrated ecosystem where athletes, certified evaluators/coaches, and sports administrators collaborate efficiently.
    </p>

    <p class="p-text">
      Through the portal, athletes can register, build personal profiles, upload standardized fitness-test video recordings (Push-ups, Squats, Jumping Jacks, and Plank hold), and track their assessment status with timely notifications, while evaluators can review footage, inspect computer vision kinematics, and award official verification marks.
    </p>

    <p class="p-text">
      The system's functionality is driven by five key modules: User &amp; Role-Based Access Control (RBAC) for secure role separation, Computer Vision Biomechanics Engine utilizing MediaPipe Pose Landmarker and OpenCV, Kinematic Repetition &amp; Angle Tracking, Evaluation Marking System (awarding marks out of 100 with category breakdowns for Form Depth, Rep Volume, and Pace/Cadence), and Coach Review Studio with HTTP 206 Partial Content Video Streaming. Built on a modern tech stack featuring Python Flask and MongoDB, and supported by tools like WTForms and Certifi, the portal leverages advanced algorithms to ensure fairness, scalability, and transparency.
    </p>

    <p class="p-text">
      By eliminating manual bottlenecks and enhancing communication, the Sports Talent Assessment &amp; Verification Platform ultimately empowers academies and sports bodies with a centralized, automated, and efficient platform that significantly enhances athletic talent discovery and simplifies coach evaluation.
    </p>
  </div>
</div>
""")

# ==========================================
# PAGE 5: CHAPTER 1 - INTRODUCTION
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.6in 0.55in;">
    <div class="center bold fs-14" style="margin-bottom: 4pt;">CHAPTER 1</div>
    <div class="center bold fs-14" style="margin-bottom: 18pt;">INTRODUCTION</div>

    <div class="bold fs-14" style="margin-bottom: 14pt;">1.1 INTRODUCTION</div>

    <p class="p-text">
      Physical talent assessment and sports scouting play a vital role in shaping the careers of athletes, providing them with opportunities to secure positions in elite sports academies, university teams, and national organizations. Traditionally, the talent evaluation process is managed manually, which often leads to inefficiencies, lack of transparency, geographical limitations, and delays in communication between athletes, coaches, and administrators.
    </p>

    <p class="p-text">
      To address these challenges, the Sports Talent Assessment &amp; Verification Platform has been developed as a centralized and automated system. The portal is designed to simplify the entire athletic evaluation lifecycle, starting from athlete profile management, video test submissions, and computer vision biomechanics analysis to coach verification, candidate ranking, and notifications. It leverages modern technologies such as Python Flask, MediaPipe, OpenCV, and MongoDB, ensuring a dynamic interface, secure backend, and scalable data management.
    </p>

    <p class="p-text">
      The system also incorporates advanced algorithms for joint landmark detection, angle calculation, repetition counting, and performance marking (out of 100), making the talent recruitment process more reliable and data-driven. By integrating real-time telemetry, structured scoring rubrics, and video streaming, the platform provides a comprehensive solution that benefits athletes, evaluators, and sports administrators alike.
    </p>
  </div>
</div>
""")

# ==========================================
# PAGE 6: 1.2 PROBLEM STATEMENT
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.6in 0.55in;">
    <div class="bold fs-14" style="margin-bottom: 16pt;">1.2 PROBLEM STATEMENT</div>

    <p class="p-text">
      The existing talent identification process in many sports institutions is largely manual and fragmented, resulting in inefficient communication between athletes, coaches, and selection coordinators. This creates significant difficulty in managing trial submissions and standard criteria across diverse athletic disciplines, and the heavy reliance on manual stopwatch timing and visual estimation is highly susceptible to human error, often leading to missed opportunities for qualified athletes.
    </p>

    <p class="p-text">
      The scheduling of in-person trials and allocation of evaluation venues becomes a time-consuming burden, with the logistical complexity of coordinating regional candidates frequently resulting in a chaotic and inequitable evaluation environment. Furthermore, the lack of a standardized system for kinematic analysis and performance marking, combined with limited transparency and tracking, leads to confusion for athletes regarding their verification status.
    </p>

    <p class="p-text">
      This information blackout creates significant anxiety and frustration for applicants who are left with no visibility into their biomechanical progress or scoring breakdown. Ultimately, this disorganized approach can project an unprofessional image to academies and sponsors, potentially impacting the institution's sporting reputation. Therefore, there is a clear and urgent need for an automated system to manage the entire athletic assessment and verification process in a structured, efficient, and transparent manner.
    </p>
  </div>
</div>
""")

# ==========================================
# PAGE 7: 1.3 OBJECTIVES
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.6in 0.55in;">
    <div class="bold fs-14" style="margin-bottom: 16pt;">1.3 OBJECTIVES</div>

    <p class="p-text">
      The primary objective of the Sports Talent Assessment &amp; Verification Platform is to establish a centralized platform that efficiently manages all talent assessment and verification activities. It will provide an easy-to-use interface for athletes to handle registration, profile management, and video test submissions, while simultaneously allowing coaches to seamlessly inspect footage, verify repetitions, and award certified marks.
    </p>

    <p class="p-text">
      The system will feature advanced automation, including computer vision pose estimation algorithms for joint angle measurement, state-machine repetition counting for exercises like push-ups and squats, and automatic evaluation by awarding marks out of 100 based on biomechanical form, work volume, and movement cadence. Furthermore, the portal will enhance athlete preparedness by offering detailed kinematic feedback and form breakdown insights.
    </p>

    <p class="p-text">
      To keep all parties informed, it will provide structured scorecards, video streaming with byte-range seeking, and timely notifications throughout the verification process. Ultimately, it will furnish administrators with powerful analytics and reporting tools to track talent pipeline metrics, evaluator activity, and athlete performance trends across institutions.
    </p>
  </div>
</div>
""")

# ==========================================
# PAGE 8: CHAPTER 2 - IMPLEMENTATION (PROJECT STRUCTURE)
# ==========================================
pages_html.append(f"""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.5in 0.5in;">
    <div class="center bold fs-14" style="margin-bottom: 4pt;">CHAPTER 2</div>
    <div class="center bold fs-14" style="margin-bottom: 18pt;">IMPLEMENTATION</div>

    <div class="bold fs-14" style="margin-bottom: 14pt;">2.1 PROJECT STRUCTURE</div>

    <div style="text-align: center; margin-top: 10pt;">
      <img src="{fig2_1_b64}" style="width: 100%; max-height: 7.2in; object-fit: contain; border: 1px solid #444; border-radius: 4px;" alt="Project Structure">
    </div>
  </div>
</div>
""")

# ==========================================
# PAGE 9: 2.2 PROJECT CODE - run.py & app/__init__.py
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="bold fs-14" style="margin-bottom: 10pt;">2.2 PROJECT CODE</div>

    <div class="code-header">run.py:</div>
    <pre class="code-block">import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", 5002)),
        debug=app.config.get("DEBUG", False)
    )</pre>

    <div class="code-header">app/__init__.py:</div>
    <pre class="code-block">from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from .config import get_config
from .database import init_db
from .database.indexes import ensure_database
from .errors import register_error_handlers
from .extensions import csrf, limiter, login_manager

def create_app(config_name=None, *, mongo_client=None):
    app = Flask(__name__, instance_relative_config=True)
    config_class = get_config(config_name)
    app.config.from_object(config_class)

    init_db(app, client=mongo_client)
    if app.config.get("AUTO_INIT_DB"):
        ensure_database(app.extensions["mongo_db"])

    csrf.init_app(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from .admin.routes import bp as admin_bp
    from .athlete.routes import bp as athlete_bp
    from .auth.routes import bp as auth_bp
    from .evaluator.routes import bp as evaluator_bp
    from .main.routes import bp as main_bp
    from .media.routes import bp as media_bp

    for bp in (main_bp, auth_bp, athlete_bp, evaluator_bp, admin_bp, media_bp):
        app.register_blueprint(bp)

    register_error_handlers(app)
    return app</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 10: 2.2 PROJECT CODE - config.py & requirements & .env
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/config.py:</div>
    <pre class="code-block">import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class BaseConfig:
    APP_NAME = "AthletiQ"
    SECRET_KEY = os.environ.get("SECRET_KEY")
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME = os.environ.get("MONGO_DB_NAME", "athletiq")
    UPLOAD_FOLDER = BASE_DIR / "instance" / "uploads"
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "mov", "avi", "webm", "mkv"}
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_UPLOAD_MB", 200)) * 1024 * 1024
    WTF_CSRF_ENABLED = True
    RATELIMIT_STORAGE_URI = "memory://"

class DevelopmentConfig(BaseConfig):
    DEBUG = True

class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True</pre>

    <div class="code-header">requirements.txt:</div>
    <pre class="code-block">Flask==3.1.3
Werkzeug==3.1.8
Flask-Login==0.6.3
Flask-WTF==1.2.2
WTForms==3.2.2
pymongo==4.18.3
python-dotenv==1.2.3
numpy>=2.0.0
opencv-python-headless>=4.10.0
mediapipe>=1.0.0
gunicorn>=21.2.0</pre>

    <div class="code-header">.env:</div>
    <pre class="code-block">APP_ENV=development
SECRET_KEY=99c0575ea351ed1cd074c1196a8cf22a770241c93485cc186898082a9ac004d6
MONGO_URI=mongodb://127.0.0.1:27017
MONGO_DB_NAME=athletiq
PORT=5002
MAX_UPLOAD_MB=200</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 11: 2.2 PROJECT CODE - analysis/engine.py (Part 1)
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/analysis/engine.py (Kinematic Angle &amp; Pose Landmarking):</div>
    <pre class="code-block">import cv2
import math
import numpy as np
from pathlib import Path
import mediapipe as mp

MODEL_PATH = Path(__file__).resolve().parent / "models" / "pose_landmarker_lite.task"

SUPPORTED_TESTS = {
    "pushups": {"title": "Push-ups", "primary_metric": "Reps"},
    "squats": {"title": "Squats", "primary_metric": "Reps"},
    "jumping_jacks": {"title": "Jumping Jacks", "primary_metric": "Reps"},
    "plank": {"title": "Plank Hold", "primary_metric": "Hold Time"},
    "general": {"title": "General Fitness Drill", "primary_metric": "Activity Score"}
}

def calculate_angle(a, b, c):
    # Calculate 2D interior angle in degrees formed by vertices a-b-c
    v1 = np.array([a[0] - b[0], a[1] - b[1]], dtype=np.float64)
    v2 = np.array([c[0] - b[0], c[1] - b[1]], dtype=np.float64)
    norm1, norm2 = np.linalg.norm(v1), np.linalg.norm(v2)
    if norm1 < 1e-6 or norm2 < 1e-6:
        return 180.0
    cosine = np.clip(np.dot(v1, v2) / (norm1 * norm2), -1.0, 1.0)
    return float(np.degrees(np.arccos(cosine)))

def grade_for_mark(mark):
    if mark >= 90: return "A+", "Elite Performance"
    if mark >= 80: return "A", "Excellent"
    if mark >= 70: return "B", "Proficient"
    if mark >= 60: return "C", "Satisfactory"
    return "D", "Needs Improvement"

def _create_landmarker():
    base_options = mp.tasks.BaseOptions(model_asset_path=str(MODEL_PATH))
    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=base_options,
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        min_pose_detection_confidence=0.5
    )
    return mp.tasks.vision.PoseLandmarker.create_from_options(options)</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 12: 2.2 PROJECT CODE - analysis/engine.py (Part 2)
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/analysis/engine.py (Push-ups &amp; Squats Biomechanics &amp; Marks):</div>
    <pre class="code-block">def _analyze_pushups(pose_frames, duration, motion_energies):
    elbow_angles, body_alignments = [], []
    for f in pose_frames:
        lm = f["lm"]
        # Left side: 11(shoulder), 13(elbow), 15(wrist), 23(hip), 27(ankle)
        elbow_angle = calculate_angle(lm[11][:2], lm[13][:2], lm[15][:2])
        elbow_angles.append(elbow_angle)
        hip_alignment = calculate_angle(lm[11][:2], lm[23][:2], lm[27][:2])
        body_alignments.append(hip_alignment)

    rep_count, full_depth_count, in_down_phase = 0, 0, False
    min_depth = 180.0
    depth_records = []

    for angle in elbow_angles:
        if angle < 100.0:
            in_down_phase = True
            min_depth = min(min_depth, angle)
        elif angle > 145.0 and in_down_phase:
            rep_count += 1
            depth_records.append(min_depth)
            if min_depth <= 90.0:
                full_depth_count += 1
            in_down_phase, min_depth = False, 180.0

    avg_depth = round(float(np.mean(depth_records)), 1) if depth_records else 115.0
    proper_alignment = sum(1 for a in body_alignments if 150 <= a <= 185) / max(len(body_alignments), 1)

    # 100-Mark Rubric Calculation:
    rep_score = min(40, int(round((rep_count / 18.0) * 40)))
    depth_pts = 25 if avg_depth <= 90 else max(10, int(25 - (avg_depth - 90) * 0.6))
    posture_pts = int(round(proper_alignment * 15))
    form_score = min(40, depth_pts + posture_pts)
    stamina_score = 18 if rep_count >= 10 else 14

    total_mark = rep_score + form_score + stamina_score
    return {
        "total_mark": total_mark,
        "category_scores": {
            "reps_volume": {"name": "Repetition Volume", "score": rep_score, "max": 40},
            "form_depth": {"name": "Form & Depth", "score": form_score, "max": 40},
            "cadence_stamina": {"name": "Pace & Stability", "score": stamina_score, "max": 20}
        },
        "metrics": {"reps": rep_count, "full_depth_reps": full_depth_count, "avg_depth_angle": f"{avg_depth}°"}
    }</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 13: 2.2 PROJECT CODE - analysis/engine.py (Part 3)
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/analysis/engine.py (Jumping Jacks &amp; Video Ingestion Pipeline):</div>
    <pre class="code-block">def analyze_video(video_path, test_type="pushups", thumbnail_output_path=None):
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = round(total_frames / fps, 2)
    sample_stride = max(1, int(round(fps / 10.0)))

    landmarker = _create_landmarker()
    frame_idx, pose_frames, motion_energies = 0, [], []
    prev_gray = None

    while True:
        ret, frame = cap.read()
        if not ret: break
        if frame_idx % sample_stride == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if prev_gray is not None:
                flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                motion_energies.append(float(np.mean(mag)))
            prev_gray = gray

            if landmarker:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                res = landmarker.detect(mp_img)
                if res.pose_landmarks:
                    lms = res.pose_landmarks[0]
                    pose_frames.append({"t": frame_idx/fps, "lm": [(l.x, l.y, l.visibility) for l in lms]})
        frame_idx += 1
    cap.release()

    if test_type == "pushups":
        eval_data = _analyze_pushups(pose_frames, duration, motion_energies)
    elif test_type == "squats":
        eval_data = _analyze_squats(pose_frames, duration, motion_energies)
    else:
        eval_data = _analyze_jumping_jacks(pose_frames, duration, motion_energies)

    total_mark = eval_data["total_mark"]
    grade, label = grade_for_mark(total_mark)
    return {
        "test_type": test_type, "total_mark": total_mark,
        "grade": grade, "grade_label": label,
        "metrics": eval_data["metrics"], "observations": eval_data.get("observations", [])
    }</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 14: 2.2 PROJECT CODE - assessments/services.py (Part 1)
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/assessments/services.py (Video Storage &amp; Assessment Pipeline):</div>
    <pre class="code-block">import secrets
from datetime import datetime, timezone
from pathlib import Path
from flask import current_app
from werkzeug.utils import secure_filename
from app.analysis.engine import analyze_video
from app.database import get_db

def save_video_file(file):
    upload_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "videos"
    upload_dir.mkdir(parents=True, exist_ok=True)
    orig_name = secure_filename(file.filename or "video.mp4")
    ext = Path(orig_name).suffix.lower() or ".mp4"
    filename = f"{secrets.token_hex(16)}{ext}"
    target = upload_dir / filename
    file.save(str(target))
    return filename, target, orig_name

def create_and_analyze_assessment(*, athlete_user_id, test_type, video_file, notes=None):
    filename, path, orig_name = save_video_file(video_file)
    analysis = analyze_video(path, test_type=test_type)

    now = datetime.now(timezone.utc)
    doc = {
        "athlete_id": athlete_user_id,
        "test_type": test_type,
        "video_filename": filename,
        "original_filename": orig_name,
        "notes": notes.strip() if notes else None,
        "status": "pending_review",
        "submitted_at": now,
        "ai_evaluation": analysis,
        "assigned_evaluator_id": None,
        "evaluator_evaluation": None
    }
    res = get_db().assessments.insert_one(doc)
    doc["_id"] = res.inserted_id
    return doc

def get_assessment_by_id(assessment_id):
    db = get_db()
    doc = db.assessments.find_one({"_id": assessment_id})
    if doc:
        u = db.users.find_one({"_id": doc["athlete_id"]})
        doc["athlete_name"] = u["name"] if u else "Athlete"
    return doc</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 15: 2.2 PROJECT CODE - assessments/services.py (Part 2)
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/assessments/services.py (Coach Verification &amp; Official Marks):</div>
    <pre class="code-block">def evaluate_assessment(*, assessment_id, evaluator_user_id, decision, coach_marks,
                        technique_score, effort_score, execution_score, feedback, verified_reps=None):
    db = get_db()
    now = datetime.now(timezone.utc)
    new_status = "verified" if decision == "approved" else "rejected"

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
        {"$set": {
            "status": new_status,
            "assigned_evaluator_id": evaluator_user_id,
            "evaluator_evaluation": eval_data,
            "verified_at": now,
        }}
    )

    db.verification_logs.insert_one({
        "assessment_id": assessment_id,
        "evaluator_id": evaluator_user_id,
        "decision": decision,
        "coach_marks": coach_marks,
        "created_at": now,
    })

    return get_assessment_by_id(assessment_id)

def get_assessment_statistics():
    db = get_db()
    return {
        "total": db.assessments.count_documents({}),
        "pending": db.assessments.count_documents({"status": "pending_review"}),
        "verified": db.assessments.count_documents({"status": "verified"}),
        "rejected": db.assessments.count_documents({"status": "rejected"}),
    }</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 16: 2.2 PROJECT CODE - forms.py & media/routes.py
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/assessments/forms.py:</div>
    <pre class="code-block">from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import SelectField, TextAreaField, IntegerField
from wtforms.validators import DataRequired, NumberRange, Length

class AssessmentUploadForm(FlaskForm):
    test_type = SelectField("Fitness Test", choices=[
        ("pushups", "Push-ups"), ("squats", "Squats"),
        ("jumping_jacks", "Jumping Jacks"), ("plank", "Plank Hold")
    ], validators=[DataRequired()])
    video = FileField("Performance Video", validators=[
        FileRequired(), FileAllowed(["mp4", "mov", "avi", "webm"], "Supported video formats only")
    ])
    notes = TextAreaField("Athlete Notes")

class EvaluatorReviewForm(FlaskForm):
    decision = SelectField("Decision", choices=[("approved", "Verified"), ("rejected", "Needs Retake")])
    coach_marks = IntegerField("Official Marks (0-100)", validators=[DataRequired(), NumberRange(0, 100)])
    technique_score = IntegerField("Technique (0-40)", default=30)
    effort_score = IntegerField("Effort (0-30)", default=25)
    execution_score = IntegerField("Execution (0-30)", default=25)
    feedback = TextAreaField("Coach Feedback", validators=[DataRequired(), Length(10, 1000)])</pre>

    <div class="code-header">app/media/routes.py (HTTP 206 Partial Content Video Streaming):</div>
    <pre class="code-block">from pathlib import Path
from flask import Blueprint, abort, current_app, send_from_directory
from flask_login import login_required

bp = Blueprint("media", __name__, url_prefix="/media")

@bp.route("/videos/<filename>")
@login_required
def stream_video(filename):
    video_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "videos"
    if not (video_dir / filename).exists():
        abort(404)
    # conditional=True activates HTTP 206 Byte-Range seeking for HTML5 player
    return send_from_directory(str(video_dir), filename, conditional=True)</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 17: 2.2 PROJECT CODE - athlete/routes.py
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/athlete/routes.py:</div>
    <pre class="code-block">from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user
from app.auth.decorators import role_required
from app.auth.roles import ATHLETE
from app.assessments import services as assessment_services
from app.assessments.forms import AssessmentUploadForm

bp = Blueprint("athlete", __name__, url_prefix="/athlete")

@bp.route("/dashboard")
@role_required(ATHLETE)
def dashboard():
    assessments = assessment_services.list_assessments_for_athlete(current_user.object_id)
    return render_template("athlete/dashboard.html", assessments=assessments)

@bp.route("/assessments/new", methods=["GET", "POST"])
@role_required(ATHLETE)
def new_assessment():
    form = AssessmentUploadForm()
    if form.validate_on_submit():
        assessment = assessment_services.create_and_analyze_assessment(
            athlete_user_id=current_user.object_id,
            test_type=form.test_type.data,
            video_file=form.video.data,
            notes=form.notes.data
        )
        flash(f"Assessment analyzed! Score: {assessment['ai_evaluation']['total_mark']}/100", "success")
        return redirect(url_for("athlete.view_assessment", assessment_id=str(assessment["_id"])))
    return render_template("athlete/new_assessment.html", form=form)

@bp.route("/assessments/<assessment_id>")
@role_required(ATHLETE)
def view_assessment(assessment_id):
    assessment = assessment_services.get_assessment_by_id(assessment_id)
    if not assessment or assessment["athlete_id"] != current_user.object_id:
        abort(403)
    return render_template("athlete/assessment_detail.html", assessment=assessment)</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 18: 2.2 PROJECT CODE - evaluator/routes.py & database
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.45in 0.5in;">
    <div class="code-header">app/evaluator/routes.py:</div>
    <pre class="code-block">from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user
from app.auth.decorators import role_required
from app.auth.roles import EVALUATOR
from app.assessments import services as assessment_services
from app.assessments.forms import EvaluatorReviewForm

bp = Blueprint("evaluator", __name__, url_prefix="/evaluator")

@bp.route("/dashboard")
@role_required(EVALUATOR)
def dashboard():
    submissions = assessment_services.list_assessments_for_evaluator()
    stats = assessment_services.get_assessment_statistics()
    return render_template("evaluator/dashboard.html", submissions=submissions, stats=stats)

@bp.route("/assessments/<assessment_id>", methods=["GET", "POST"])
@role_required(EVALUATOR)
def review_assessment(assessment_id):
    assessment = assessment_services.get_assessment_by_id(assessment_id)
    form = EvaluatorReviewForm()
    if form.validate_on_submit():
        assessment_services.evaluate_assessment(
            assessment_id=assessment["_id"],
            evaluator_user_id=current_user.object_id,
            decision=form.decision.data,
            coach_marks=form.coach_marks.data,
            technique_score=form.technique_score.data,
            effort_score=form.effort_score.data,
            execution_score=form.execution_score.data,
            feedback=form.feedback.data
        )
        flash("Evaluation saved and marks awarded!", "success")
        return redirect(url_for("evaluator.dashboard"))
    return render_template("evaluator/review.html", assessment=assessment, form=form)</pre>

    <div class="code-header">app/database/connection.py:</div>
    <pre class="code-block">import certifi
from pymongo import MongoClient

def init_db(app, client=None):
    if client is None:
        uri = app.config["MONGO_URI"]
        kwargs = dict(tz_aware=True, appname="athletiq")
        if uri.startswith("mongodb+srv://"):
            kwargs["tlsCAFile"] = certifi.where()
        client = MongoClient(uri, **kwargs)
    app.extensions["mongo_client"] = client
    app.extensions["mongo_db"] = client[app.config["MONGO_DB_NAME"]]</pre>
  </div>
</div>
""")

# ==========================================
# PAGE 19: CHAPTER 3 - IMPLEMENTATION RESULTS (Fig 3.1 & 3.2)
# ==========================================
pages_html.append(f"""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.5in 0.5in;">
    <div class="center bold fs-14" style="margin-bottom: 4pt;">CHAPTER 3</div>
    <div class="center bold fs-14" style="margin-bottom: 16pt;">IMPLEMENTATION RESULTS</div>

    <div style="margin-bottom: 18pt;">
      <img src="{fig3_1_b64}" class="fig-img" alt="Homepage">
      <div class="caption">Figure 3.1: AthletiQ Platform Homepage with Professional Dark Sports-Tech Landing Interface</div>
    </div>

    <div>
      <img src="{fig3_2_b64}" class="fig-img" alt="Athlete Dashboard">
      <div class="caption">Figure 3.2: AthletiQ Athlete Dashboard with Profile Completeness &amp; Recent Assessments Overview</div>
    </div>
  </div>
</div>
""")

# ==========================================
# PAGE 20: CHAPTER 3 - IMPLEMENTATION RESULTS (Fig 3.3 & 3.4)
# ==========================================
pages_html.append(f"""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.5in 0.5in;">
    <div style="margin-top: 10pt; margin-bottom: 18pt;">
      <img src="{fig3_3_b64}" class="fig-img" alt="Admin Dashboard">
      <div class="caption">Figure 3.3: AthletiQ Administrator Portal with Real-Time Accounts &amp; Security Audit Trail</div>
    </div>

    <div>
      <img src="{fig3_4_b64}" class="fig-img" alt="Login Interface">
      <div class="caption">Figure 3.4: AthletiQ User Authentication &amp; Role-Based Access Control Interface</div>
    </div>
  </div>
</div>
""")

# ==========================================
# PAGE 21: CHAPTER 3 - IMPLEMENTATION RESULTS (Fig 3.5 & 3.6)
# ==========================================
pages_html.append(f"""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.5in 0.5in;">
    <div style="margin-top: 10pt; margin-bottom: 18pt;">
      <img src="{fig3_5_b64}" class="fig-img" alt="New Assessment Upload">
      <div class="caption">Figure 3.5: Performance Video Assessment Submission Interface with Biomechanics Rubric Overview</div>
    </div>

    <div>
      <img src="{fig3_6_b64}" class="fig-img" alt="Scorecard">
      <div class="caption">Figure 3.6: Computer Vision Biomechanical Analysis &amp; AI Kinetic Marks Scorecard (Push-ups Test)</div>
    </div>
  </div>
</div>
""")

# ==========================================
# PAGE 22: CHAPTER 3 - IMPLEMENTATION RESULTS (Fig 3.7 & 3.8)
# ==========================================
pages_html.append(f"""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.5in 0.5in;">
    <div style="margin-top: 10pt; margin-bottom: 18pt;">
      <img src="{fig3_7_b64}" class="fig-img" alt="Evaluator Queue">
      <div class="caption">Figure 3.7: Coach / Evaluator Review Queue &amp; Submission Management Board</div>
    </div>

    <div>
      <img src="{fig3_8_b64}" class="fig-img" alt="Evaluator Review Studio">
      <div class="caption">Figure 3.8: Evaluator Review Studio with Synchronized Video Playback &amp; Biomechanics Telemetry</div>
    </div>
  </div>
</div>
""")

# ==========================================
# PAGE 23: CHAPTER 4 - CONCLUSION
# ==========================================
pages_html.append("""
<div class="page-sheet">
  <div class="page-border" style="padding: 0.5in 0.55in;">
    <div class="center bold fs-14" style="margin-bottom: 4pt;">CHAPTER 4</div>
    <div class="center bold fs-14" style="margin-bottom: 18pt;">CONCLUSION</div>

    <p class="p-text-conclusion">
      The Sports Talent Assessment &amp; Verification Platform (AthletiQ) has been successfully designed and developed to automate and streamline the traditional, manual athletic evaluation and scouting process. The platform seamlessly integrates athletes, coaches/evaluators, and administrators onto a unified digital portal, ensuring smooth interaction and rigorous management of all fitness-testing activities. By leveraging Python Flask for a secure and extensible backend, MediaPipe and OpenCV for real-time computer vision kinematics, and MongoDB for flexible data storage, the portal guarantees high performance and reliable operation.
    </p>

    <p class="p-text-conclusion">
      The implementation of computer vision algorithms—including 33-point pose landmark tracking, interior joint angle calculation, state-machine repetition counting, and structured multi-category performance evaluation (awarding marks out of 100)—has greatly enhanced the objectivity and accuracy of athletic trials. The system also utilizes HTTP 206 Partial Content video streaming, Flask-WTF CSRF validation, and real-time audit logging to ensure transparency and security. Athletes can upload trial footage, track kinematic breakdowns, and view official scorecards, while coaches benefit from synchronized telemetry in a dedicated review studio.
    </p>

    <p class="p-text-conclusion">
      Through practical implementation and testing, the platform demonstrated significant improvements in evaluation turnaround, kinematic accuracy, and institutional oversight. It successfully eliminated manual trial paperwork, reduced stopwatch bias, and gave grassroots athletes direct visibility into their biomechanical form. The intuitive interface and automated scoring engine enable academies and sports authorities to conduct remote talent identification without geographic barriers.
    </p>

    <p class="p-text-conclusion">
      In conclusion, the Sports Talent Assessment &amp; Verification Platform provides an end-to-end, scalable, and future-ready solution that transforms conventional sports scouting into an intelligent, data-driven ecosystem. Overall, this project proves that modern Python web frameworks combined with computer vision can revolutionize sports talent development and pave the way for a more accessible, merit-based sporting future.
    </p>
  </div>
</div>
""")

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Sports Talent Assessment & Verification Platform - Micro Project Report</title>
<style>
{CSS}
</style>
</head>
<body>
{''.join(pages_html)}
</body>
</html>"""

html_path = Path("AthletiQ_Micro_Project_Report.html")
html_path.write_text(full_html, encoding="utf-8")
print(f"Generated HTML report ({len(pages_html)} pages): {html_path.stat().st_size} bytes")

pdf_path = Path("AthletiQ_Micro_Project_Report.pdf")
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
cmd = [
    chrome,
    "--headless",
    f"--print-to-pdf={pdf_path.resolve()}",
    "--no-pdf-header-footer",
    f"file://{html_path.resolve()}"
]
print("Compiling PDF with headless Chrome...")
res = subprocess.run(cmd, capture_output=True)
if pdf_path.exists():
    print(f"SUCCESS: Generated PDF at {pdf_path} (size: {pdf_path.stat().st_size} bytes)")
else:
    print("PDF generation failed:", res.stderr.decode("utf-8"))
