"""Authentication business logic and user data access.

Route handlers call these functions; they never query MongoDB directly.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

from app.database import get_db

from .roles import ALL_ROLES, ATHLETE

PASSWORD_MIN_LENGTH = 10
PASSWORD_MAX_LENGTH = 128

# Hash of a random string, used to equalise response time when an email is
# unknown, so attackers can't enumerate accounts by timing.
_DUMMY_HASH = generate_password_hash("athletiq-timing-equaliser-not-a-real-password")


class EmailAlreadyRegistered(Exception):
    pass


@dataclass(frozen=True)
class AuthResult:
    status: str  # "ok" | "invalid" | "inactive"
    user: dict | None = None


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def password_problems(password: str, *, email: str = "", name: str = "") -> list[str]:
    """Return human-readable reasons a password is unacceptable (empty list = OK)."""
    problems: list[str] = []
    if len(password) < PASSWORD_MIN_LENGTH:
        problems.append(f"Use at least {PASSWORD_MIN_LENGTH} characters.")
    if len(password) > PASSWORD_MAX_LENGTH:
        problems.append(f"Use at most {PASSWORD_MAX_LENGTH} characters.")
    if not re.search(r"[a-z]", password) or not re.search(r"[A-Z]", password):
        problems.append("Include both upper- and lower-case letters.")
    if not re.search(r"\d", password):
        problems.append("Include at least one number.")
    lowered = password.lower()
    local_part = normalize_email(email).split("@")[0]
    if len(local_part) >= 4 and local_part in lowered:
        problems.append("Don't include your email address.")
    for part in (name or "").lower().split():
        if len(part) >= 4 and part in lowered:
            problems.append("Don't include your name.")
            break
    return problems


def _parse_object_id(value) -> ObjectId | None:
    if isinstance(value, ObjectId):
        return value
    try:
        return ObjectId(str(value))
    except (InvalidId, TypeError):
        return None


def get_user_by_id(user_id) -> dict | None:
    oid = _parse_object_id(user_id)
    if oid is None:
        return None
    return get_db().users.find_one({"_id": oid})


def get_user_by_email(email: str) -> dict | None:
    return get_db().users.find_one({"email": normalize_email(email)})


def create_user(
    *,
    name: str,
    email: str,
    password: str,
    role: str,
    created_by: ObjectId | None = None,
) -> dict:
    """Create a user (and an athlete profile stub for athletes).

    The caller decides the role. Public registration always passes ATHLETE;
    evaluator/admin accounts are created only by trusted code paths.
    """
    if role not in ALL_ROLES:
        raise ValueError(f"Invalid role: {role!r}")
    name = (name or "").strip()
    email = normalize_email(email)
    problems = password_problems(password, email=email, name=name)
    if problems:
        raise ValueError(" ".join(problems))

    db = get_db()
    now = utcnow()
    doc = {
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
        "role": role,
        "is_active": True,
        "created_at": now,
        "updated_at": now,
        "last_login_at": None,
        "created_by": created_by,
    }
    try:
        result = db.users.insert_one(doc)
    except DuplicateKeyError as exc:
        raise EmailAlreadyRegistered(email) from exc
    doc["_id"] = result.inserted_id

    if role == ATHLETE:
        try:
            db.athletes.insert_one(
                {
                    "user_id": doc["_id"],
                    "sport": None,
                    "position": None,
                    "date_of_birth": None,
                    "height_cm": None,
                    "weight_kg": None,
                    "academy": None,
                    "profile_image_key": None,
                    "created_at": now,
                    "updated_at": now,
                }
            )
        except Exception:
            # Compensate so we never leave an athlete user without a profile.
            db.users.delete_one({"_id": doc["_id"]})
            raise
    return doc


def authenticate(email: str, password: str) -> AuthResult:
    user = get_user_by_email(email)
    if user is None:
        check_password_hash(_DUMMY_HASH, password or "")
        return AuthResult("invalid")
    if not check_password_hash(user["password_hash"], password or ""):
        return AuthResult("invalid", user)
    if not user.get("is_active", False):
        return AuthResult("inactive", user)
    return AuthResult("ok", user)


def record_login(user_id: ObjectId) -> None:
    get_db().users.update_one({"_id": user_id}, {"$set": {"last_login_at": utcnow()}})


def set_user_active(user_id: ObjectId, active: bool) -> bool:
    result = get_db().users.update_one(
        {"_id": user_id}, {"$set": {"is_active": bool(active), "updated_at": utcnow()}}
    )
    return result.matched_count == 1


def count_users_by_role() -> dict[str, dict[str, int]]:
    """{role: {"total": n, "active": n}} computed from real records."""
    counts = {role: {"total": 0, "active": 0} for role in ALL_ROLES}
    pipeline = [
        {"$group": {"_id": {"role": "$role", "active": "$is_active"}, "n": {"$sum": 1}}},
    ]
    for row in get_db().users.aggregate(pipeline):
        role = row["_id"].get("role")
        if role not in counts:
            continue
        counts[role]["total"] += row["n"]
        if row["_id"].get("active"):
            counts[role]["active"] += row["n"]
    return counts
