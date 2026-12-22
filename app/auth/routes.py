"""Authentication routes: register, login, logout."""
from __future__ import annotations

from urllib.parse import urlsplit

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.audit import services as audit
from app.extensions import limiter

from . import services
from .decorators import anonymous_only
from .forms import LoginForm, RegistrationForm
from .models import User
from .roles import PUBLIC_REGISTRATION_ROLE, ROLE_HOME_ENDPOINTS

bp = Blueprint("auth", __name__, url_prefix="/auth")


def _login_limit() -> str:
    return current_app.config["LOGIN_RATE_LIMIT"]


def _register_limit() -> str:
    return current_app.config["REGISTER_RATE_LIMIT"]


def is_safe_redirect(target: str | None) -> bool:
    """Only allow same-site relative paths such as '/athlete/dashboard'."""
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return False
    parts = urlsplit(target)
    return not parts.scheme and not parts.netloc


def home_url_for(user) -> str:
    return url_for(ROLE_HOME_ENDPOINTS.get(user.role, "main.landing"))


def _start_session(user_doc: dict, remember: bool) -> User:
    # Drop any pre-login session data to prevent session fixation.
    session.clear()
    user = User(user_doc)
    login_user(user, remember=remember)
    session.permanent = True
    services.record_login(user.object_id)
    return user


@bp.route("/register", methods=["GET", "POST"])
@anonymous_only
@limiter.limit(_register_limit, methods=["POST"])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            # Role is fixed server-side; any 'role' value in the request is ignored.
            user_doc = services.create_user(
                name=form.name.data,
                email=form.email.data,
                password=form.password.data,
                role=PUBLIC_REGISTRATION_ROLE,
            )
        except services.EmailAlreadyRegistered:
            form.email.errors.append("An account with this email already exists. Try signing in instead.")
        except ValueError as exc:
            form.password.errors.append(str(exc))
        else:
            audit.log_event(audit.USER_REGISTERED, actor_user_id=user_doc["_id"], target_user_id=user_doc["_id"])
            user = _start_session(user_doc, remember=False)
            flash(f"Welcome to AthletiQ, {user.first_name}. Your athlete account is ready.", "success")
            return redirect(home_url_for(user))
    status = 400 if form.errors else 200
    return render_template("auth/register.html", form=form), status


@bp.route("/login", methods=["GET", "POST"])
@anonymous_only
@limiter.limit(_login_limit, methods=["POST"])
def login():
    form = LoginForm()
    next_url = request.args.get("next")
    if form.validate_on_submit():
        result = services.authenticate(form.email.data, form.password.data)
        if result.status == "ok":
            user = _start_session(result.user, remember=form.remember.data)
            audit.log_event(audit.LOGIN_SUCCEEDED, actor_user_id=user.object_id)
            flash(f"Signed in as {user.name}.", "success")
            if is_safe_redirect(next_url):
                return redirect(next_url)
            return redirect(home_url_for(user))
        if result.status == "inactive":
            audit.log_event(audit.LOGIN_BLOCKED_INACTIVE, target_user_id=result.user["_id"])
            form.form_errors.append("This account has been deactivated. Contact an administrator.")
        else:
            audit.log_event(
                audit.LOGIN_FAILED,
                target_user_id=result.user["_id"] if result.user else None,
                details={"email": services.normalize_email(form.email.data)},
            )
            # Same message whether the email exists or not.
            form.form_errors.append("Incorrect email or password.")
        return render_template("auth/login.html", form=form, next_url=next_url), 401
    status = 400 if form.errors else 200
    return render_template("auth/login.html", form=form, next_url=next_url), status


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    user_id = current_user.object_id
    # Clear first: logout_user() then marks the remember-me cookie for deletion,
    # and that marker must survive until the response is sent.
    session.clear()
    logout_user()
    audit.log_event(audit.LOGOUT, actor_user_id=user_id)
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))
