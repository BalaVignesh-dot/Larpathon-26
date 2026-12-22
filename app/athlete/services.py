"""Athlete profile data access."""
from __future__ import annotations

from bson import ObjectId

from app.database import get_db

PROFILE_FIELDS = ("sport", "position", "date_of_birth", "height_cm", "weight_kg", "academy")


def get_profile_for_user(user_id: ObjectId) -> dict | None:
    return get_db().athletes.find_one({"user_id": user_id})


def profile_completeness(profile: dict | None) -> dict:
    """Count which optional profile fields are filled in (real data, no guesses)."""
    if not profile:
        return {"filled": 0, "total": len(PROFILE_FIELDS), "percent": 0}
    filled = sum(1 for f in PROFILE_FIELDS if profile.get(f) not in (None, ""))
    return {"filled": filled, "total": len(PROFILE_FIELDS), "percent": round(filled * 100 / len(PROFILE_FIELDS))}
