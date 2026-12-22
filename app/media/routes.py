"""Media serving routes for videos and thumbnails."""
from pathlib import Path

from flask import Blueprint, abort, current_app, send_from_directory
from flask_login import login_required

bp = Blueprint("media", __name__, url_prefix="/media")


@bp.route("/videos/<filename>")
@login_required
def stream_video(filename: str):
    """Serve video with HTTP 206 Partial Content range support for seeking."""
    video_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "videos"
    if not (video_dir / filename).exists():
        abort(404)
    return send_from_directory(str(video_dir), filename, conditional=True)


@bp.route("/thumbnails/<filename>")
@login_required
def get_thumbnail(filename: str):
    """Serve generated thumbnail image."""
    thumb_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "thumbnails"
    if not (thumb_dir / filename).exists():
        abort(404)
    return send_from_directory(str(thumb_dir), filename)
