"""Server-side authorization decorators.

Hiding buttons in templates is cosmetic; these decorators are the actual
enforcement and must wrap every protected view.
"""
from __future__ import annotations

from functools import wraps

from flask import abort, redirect, url_for
from flask_login import current_user

from app.audit import services as audit
from app.extensions import login_manager

from .roles import ROLE_HOME_ENDPOINTS


def role_required(*roles: str):
    """Require an authenticated, active user with one of `roles`.

    Unauthenticated → redirect to login. Wrong role → 403 (and an audit entry).
    """
    if not roles:
        raise ValueError("role_required needs at least one role")

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.role not in roles:
                audit.log_event(
                    audit.ACCESS_DENIED,
                    actor_user_id=current_user.object_id,
                    details={"required_roles": list(roles), "user_role": current_user.role},
                )
                abort(403)
            return view(*args, **kwargs)

        wrapped.required_roles = roles  # introspectable in tests
        return wrapped

    return decorator


def anonymous_only(view):
    """Send already-signed-in users to their dashboard (login/register pages)."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user.is_authenticated:
            return redirect(url_for(ROLE_HOME_ENDPOINTS.get(current_user.role, "main.landing")))
        return view(*args, **kwargs)

    return wrapped
