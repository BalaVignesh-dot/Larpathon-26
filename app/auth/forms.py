"""WTForms for authentication. Note: there is deliberately no `role` field."""
from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, PasswordField, StringField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from .services import PASSWORD_MAX_LENGTH, password_problems


class RegistrationForm(FlaskForm):
    name = StringField(
        "Full name",
        validators=[DataRequired(message="Enter your full name."), Length(min=2, max=120)],
        render_kw={"autocomplete": "name", "placeholder": "e.g. Priya Raman"},
    )
    email = EmailField(
        "Email",
        validators=[
            DataRequired(message="Enter your email address."),
            Email(message="Enter a valid email address."),
            Length(max=254),
        ],
        render_kw={"autocomplete": "email", "placeholder": "you@example.com"},
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Choose a password."), Length(max=PASSWORD_MAX_LENGTH)],
        render_kw={"autocomplete": "new-password"},
    )
    confirm_password = PasswordField(
        "Confirm password",
        validators=[
            DataRequired(message="Re-enter your password."),
            EqualTo("password", message="Passwords do not match."),
        ],
        render_kw={"autocomplete": "new-password"},
    )
    accept_terms = BooleanField(
        "I agree that my submitted data and videos may be processed for fitness assessment.",
        validators=[DataRequired(message="You must accept this to create an account.")],
    )

    def validate_password(self, field):
        problems = password_problems(field.data or "", email=self.email.data or "", name=self.name.data or "")
        if problems:
            raise ValidationError(" ".join(problems))


class LoginForm(FlaskForm):
    email = EmailField(
        "Email",
        validators=[DataRequired(message="Enter your email address."), Email(message="Enter a valid email address.")],
        render_kw={"autocomplete": "email", "placeholder": "you@example.com"},
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Enter your password."), Length(max=PASSWORD_MAX_LENGTH)],
        render_kw={"autocomplete": "current-password"},
    )
    remember = BooleanField("Keep me signed in on this device")
