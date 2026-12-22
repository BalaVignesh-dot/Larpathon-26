"""Server-side role-based access control."""
import pytest

from app.auth import services
from app.auth.roles import ADMIN, ATHLETE, EVALUATOR

from .conftest import login

DASHBOARDS = {
    ATHLETE: "/athlete/dashboard",
    EVALUATOR: "/evaluator/dashboard",
    ADMIN: "/admin/dashboard",
}


@pytest.mark.parametrize("path", list(DASHBOARDS.values()) + ["/dashboard"])
def test_anonymous_users_are_sent_to_login(client, path):
    resp = client.get(path)
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]


@pytest.mark.parametrize("role", [ATHLETE, EVALUATOR, ADMIN])
def test_each_role_can_only_reach_its_own_area(client, make_user, role):
    user = make_user(role)
    login(client, user["email"])
    for target_role, path in DASHBOARDS.items():
        expected = 200 if target_role == role else 403
        assert client.get(path).status_code == expected, f"{role} → {path}"


def test_access_denied_is_audited(client, db, athlete):
    login(client, athlete["email"])
    client.get("/admin/dashboard")
    entry = db.audit_logs.find_one({"event_type": "access_denied"})
    assert entry is not None
    assert entry["actor_user_id"] == athlete["_id"]
    assert entry["details"]["path"] == "/admin/dashboard"


@pytest.mark.parametrize("role", [ATHLETE, EVALUATOR, ADMIN])
def test_dashboard_redirect_is_role_aware(client, make_user, role):
    user = make_user(role)
    login(client, user["email"])
    resp = client.get("/dashboard")
    assert resp.headers["Location"].endswith(DASHBOARDS[role])


def test_create_user_rejects_unknown_role(app):
    with app.app_context(), pytest.raises(ValueError):
        services.create_user(name="X Y", email="x@example.com", password="Abcdefghij1", role="superuser")


def test_admin_dashboard_counts_come_from_database(client, make_user, admin):
    make_user(ATHLETE, email="a1@example.com")
    make_user(ATHLETE, email="a2@example.com")
    make_user(EVALUATOR, email="e1@example.com")
    login(client, admin["email"])
    html = client.get("/admin/dashboard").get_data(as_text=True)
    assert '<p class="stat__value">2</p>' in html  # athletes
    assert '<p class="stat__value">1</p>' in html  # evaluators / admins


def test_403_page_returns_json_for_api_clients(client, athlete):
    login(client, athlete["email"])
    resp = client.get("/admin/dashboard", headers={"Accept": "application/json"})
    assert resp.status_code == 403
    assert resp.get_json()["status"] == 403
