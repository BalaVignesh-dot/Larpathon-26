"""Shared fixtures. Tests run against an in-memory mongomock database, so
they need no network access and never touch Atlas."""
import re
import sys
from pathlib import Path

import mongomock
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app  # noqa: E402
from app.auth import services  # noqa: E402
from app.auth.roles import ADMIN, ATHLETE, EVALUATOR  # noqa: E402

PASSWORD = "Str0ngPassw0rd"


def make_app(**overrides):
    client = mongomock.MongoClient(tz_aware=True)
    return create_app("testing", mongo_client=client, config_overrides=overrides)


@pytest.fixture
def app():
    app = make_app()
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    return app.extensions["mongo_db"]


@pytest.fixture
def make_user(app):
    def _make(role=ATHLETE, email=None, name="Test User", password=PASSWORD):
        email = email or f"{role}@example.com"
        with app.app_context():
            return services.create_user(name=name, email=email, password=password, role=role)

    return _make


@pytest.fixture
def athlete(make_user):
    return make_user(ATHLETE, name="Asha Kumar")


@pytest.fixture
def evaluator(make_user):
    return make_user(EVALUATOR, name="Coach Ravi")


@pytest.fixture
def admin(make_user):
    return make_user(ADMIN, name="Admin Meera")


def login(client, email, password=PASSWORD, **extra):
    return client.post("/auth/login", data={"email": email, "password": password, **extra})


def extract_csrf(html: str) -> str:
    match = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', html) or re.search(
        r'name="csrf_token" value="([^"]+)"', html
    )
    assert match, "CSRF token not found in page"
    return match.group(1)
