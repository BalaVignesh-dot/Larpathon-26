"""Collection validators and indexes.

`ensure_database(db)` is idempotent: it creates missing collections with a
$jsonSchema validator, updates validators on existing collections, and
creates indexes. Run it at startup in development (AUTO_INIT_DB=true) or
once per deploy with `python scripts/init_db.py`.

Indexes for later-stage collections (assessments, analysis_jobs, ...) are
created now so the data model is fixed from the start.
"""
from __future__ import annotations

import logging

from pymongo import ASCENDING, DESCENDING, IndexModel
from pymongo.database import Database
from pymongo.errors import CollectionInvalid, OperationFailure

from app.auth.roles import ALL_ROLES

logger = logging.getLogger(__name__)

# ── $jsonSchema validators ───────────────────────────────────────────────
# validationLevel "moderate" validates inserts and updates to documents that
# already satisfy the schema, so the schema can evolve between stages.

USERS_SCHEMA = {
    "bsonType": "object",
    "required": ["name", "email", "password_hash", "role", "is_active", "created_at", "updated_at"],
    "properties": {
        "name": {"bsonType": "string", "minLength": 2, "maxLength": 120},
        "email": {"bsonType": "string", "pattern": "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", "maxLength": 254},
        "password_hash": {"bsonType": "string", "minLength": 20},
        "role": {"enum": list(ALL_ROLES)},
        "is_active": {"bsonType": "bool"},
        "created_at": {"bsonType": "date"},
        "updated_at": {"bsonType": "date"},
        "last_login_at": {"bsonType": ["date", "null"]},
        "created_by": {"bsonType": ["objectId", "null", "string"]},
    },
}

ATHLETES_SCHEMA = {
    "bsonType": "object",
    "required": ["user_id", "created_at"],
    "properties": {
        "user_id": {"bsonType": "objectId"},
        "sport": {"bsonType": ["string", "null"], "maxLength": 80},
        "position": {"bsonType": ["string", "null"], "maxLength": 80},
        "date_of_birth": {"bsonType": ["date", "null"]},
        "height_cm": {"bsonType": ["double", "int", "null"], "minimum": 50, "maximum": 260},
        "weight_kg": {"bsonType": ["double", "int", "null"], "minimum": 20, "maximum": 250},
        "academy": {"bsonType": ["string", "null"], "maxLength": 160},
        "profile_image_key": {"bsonType": ["string", "null"]},
        "created_at": {"bsonType": "date"},
        "updated_at": {"bsonType": ["date", "null"]},
    },
}

AUDIT_LOGS_SCHEMA = {
    "bsonType": "object",
    "required": ["event_type", "created_at"],
    "properties": {
        "event_type": {"bsonType": "string", "maxLength": 64},
        "actor_user_id": {"bsonType": ["objectId", "null"]},
        "target_user_id": {"bsonType": ["objectId", "null"]},
        "ip_address": {"bsonType": ["string", "null"]},
        "details": {"bsonType": ["object", "null"]},
        "created_at": {"bsonType": "date"},
    },
}

VALIDATORS: dict[str, dict] = {
    "users": USERS_SCHEMA,
    "athletes": ATHLETES_SCHEMA,
    "audit_logs": AUDIT_LOGS_SCHEMA,
}

# ── Indexes ──────────────────────────────────────────────────────────────

INDEXES: dict[str, list[IndexModel]] = {
    "users": [
        IndexModel([("email", ASCENDING)], unique=True, name="uniq_email"),
        IndexModel([("role", ASCENDING), ("is_active", ASCENDING)], name="role_active"),
        IndexModel([("created_at", DESCENDING)], name="created_at_desc"),
    ],
    "athletes": [
        IndexModel([("user_id", ASCENDING)], unique=True, name="uniq_user_id"),
        IndexModel([("sport", ASCENDING)], name="sport"),
    ],
    "assessments": [
        IndexModel([("athlete_id", ASCENDING), ("submitted_at", DESCENDING)], name="athlete_submitted"),
        IndexModel([("status", ASCENDING), ("submitted_at", DESCENDING)], name="status_submitted"),
        IndexModel([("assigned_evaluator_id", ASCENDING), ("status", ASCENDING)], name="evaluator_status"),
        IndexModel([("test_type", ASCENDING), ("status", ASCENDING)], name="test_status"),
    ],
    "analysis_jobs": [
        IndexModel([("assessment_id", ASCENDING), ("started_at", DESCENDING)], name="assessment_started"),
        IndexModel([("job_status", ASCENDING), ("created_at", ASCENDING)], name="status_created"),
    ],
    "verification_logs": [
        IndexModel([("assessment_id", ASCENDING), ("created_at", ASCENDING)], name="assessment_created"),
        IndexModel([("evaluator_id", ASCENDING), ("created_at", DESCENDING)], name="evaluator_created"),
    ],
    "notifications": [
        IndexModel(
            [("recipient_user_id", ASCENDING), ("is_read", ASCENDING), ("created_at", DESCENDING)],
            name="recipient_unread",
        ),
    ],
    "audit_logs": [
        IndexModel([("created_at", DESCENDING)], name="created_at_desc"),
        IndexModel([("event_type", ASCENDING), ("created_at", DESCENDING)], name="event_created"),
        IndexModel([("actor_user_id", ASCENDING), ("created_at", DESCENDING)], name="actor_created"),
    ],
}


def _apply_validator(db: Database, name: str, schema: dict) -> None:
    validator = {"$jsonSchema": schema}
    try:
        db.create_collection(name, validator=validator, validationLevel="moderate")
        logger.info("Created collection %s with validator", name)
    except CollectionInvalid:
        try:
            db.command("collMod", name, validator=validator, validationLevel="moderate")
        except OperationFailure as exc:
            # Some Atlas roles lack collMod. Indexes still work; log and continue.
            logger.warning("Could not update validator for %s: %s", name, exc)


def ensure_database(db: Database, apply_validators: bool = True) -> None:
    if apply_validators:
        for name, schema in VALIDATORS.items():
            _apply_validator(db, name, schema)
    for name, models in INDEXES.items():
        db[name].create_indexes(models)
    logger.info("Database indexes ensured for %d collections", len(INDEXES))
