"""Flask-Login user wrapper around a MongoDB `users` document."""
from __future__ import annotations

from flask_login import UserMixin

from .roles import ROLE_LABELS


class User(UserMixin):
    def __init__(self, doc: dict):
        self._doc = doc
        self.id = str(doc["_id"])
        self.object_id = doc["_id"]
        self.name: str = doc.get("name", "")
        self.email: str = doc.get("email", "")
        self.role: str = doc.get("role", "")
        self._is_active: bool = bool(doc.get("is_active", False))

    @property
    def is_active(self) -> bool:  # overrides UserMixin
        return self._is_active

    @property
    def role_label(self) -> str:
        return ROLE_LABELS.get(self.role, self.role)

    @property
    def first_name(self) -> str:
        return self.name.split(" ")[0] if self.name else ""

    @property
    def initials(self) -> str:
        parts = [p for p in self.name.split() if p]
        return "".join(p[0] for p in parts[:2]).upper() or "?"

    def has_role(self, *roles: str) -> bool:
        return self.role in roles
