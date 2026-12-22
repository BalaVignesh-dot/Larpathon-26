"""Append-only audit log for security-relevant events.

Writing an audit entry must never break the user-facing request, so
failures are logged and swallowed.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from bson import ObjectId
from flask import has_request_context, request

from app.database import get_db

logger = logging.getLogger(__name__)

# Event types used across the app (kept in one place for consistency)
USER_REGISTERED = "user_registered"
USER_CREATED_CLI = "user_created_cli"
LOGIN_SUCCEEDED = "login_succeeded"
LOGIN_FAILED = "login_failed"
LOGIN_BLOCKED_INACTIVE = "login_blocked_inactive"
LOGOUT = "logout"
ACCESS_DENIED = "access_denied"
ASSESSMENT_SUBMITTED = "assessment_submitted"
ASSESSMENT_ANALYZED = "assessment_analyzed"
ASSESSMENT_EVALUATED = "assessment_evaluated"


def _client_ip() -> str | None:
    if not has_request_context():
        return None
    return request.remote_addr


def log_event(
    event_type: str,
    *,
    actor_user_id: ObjectId | None = None,
    target_user_id: ObjectId | None = None,
    details: dict | None = None,
) -> None:
    entry = {
        "event_type": event_type,
        "actor_user_id": actor_user_id,
        "target_user_id": target_user_id,
        "ip_address": _client_ip(),
        "details": details or {},
        "created_at": datetime.now(timezone.utc),
    }
    if has_request_context():
        entry["details"].setdefault("path", request.path)
        entry["details"].setdefault("method", request.method)
    try:
        get_db().audit_logs.insert_one(entry)
    except Exception:  # noqa: BLE001 — auditing must not break requests
        logger.exception("Failed to write audit event %s", event_type)
    logger.info("audit event=%s actor=%s target=%s", event_type, actor_user_id, target_user_id)


def recent_events(limit: int = 10) -> list[dict]:
    return list(get_db().audit_logs.find({}).sort("created_at", -1).limit(limit))
