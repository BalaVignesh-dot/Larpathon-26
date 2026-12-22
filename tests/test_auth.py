"""Registration, login, logout and session behaviour."""
from werkzeug.security import check_password_hash

from app.auth import services
from app.auth.roles import ATHLETE

from .conftest import PASSWORD, login

VALID_REG = {
    "name": "Priya Raman",
    "email": "Priya.Raman@Example.com",
    "password": "Sprint2026Fast",
    "confirm_password": "Sprint2026Fast",
    "accept_terms": "y",
}


def test_register_creates_athlete_with_hashed_password_and_profile(client, db):
    resp = client.post("/auth/register", data=VALID_REG)
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/athlete/dashboard")

    user = db.users.find_one({"email": "priya.raman@example.com"})  # normalised
    assert user is not None
    assert user["role"] == ATHLETE
    assert user["is_active"] is True
    assert user["password_hash"] != VALID_REG["password"]
    assert check_password_hash(user["password_hash"], VALID_REG["password"])
    assert db.athletes.find_one({"user_id": user["_id"]}) is not None
    assert db.audit_logs.find_one({"event_type": "user_registered", "target_user_id": user["_id"]})

    # Auto-signed-in after registration
    assert client.get("/athlete/dashboard").status_code == 200


def test_register_ignores_role_field_in_request(client, db):
    client.post("/auth/register", data={**VALID_REG, "role": "admin"})
    user = db.users.find_one({"email": "priya.raman@example.com"})
    assert user["role"] == ATHLETE


def test_register_rejects_duplicate_email_case_insensitively(client, db, make_user):
    make_user(ATHLETE, email="priya.raman@example.com")
    resp = client.post("/auth/register", data=VALID_REG)
    assert resp.status_code == 400
    assert b"already exists" in resp.data
    assert db.users.count_documents({"email": "priya.raman@example.com"}) == 1


def test_register_rejects_weak_password(client, db):
    resp = client.post("/auth/register", data={**VALID_REG, "password": "short", "confirm_password": "short"})
    assert resp.status_code == 400
    assert b"at least 10 characters" in resp.data
    assert db.users.count_documents({}) == 0


def test_register_rejects_mismatched_confirmation_and_missing_consent(client, db):
    data = {**VALID_REG, "confirm_password": "Different2026X"}
    data.pop("accept_terms")
    resp = client.post("/auth/register", data=data)
    assert resp.status_code == 400
    assert b"Passwords do not match" in resp.data
    assert b"You must accept this" in resp.data
    assert db.users.count_documents({}) == 0


def test_password_policy_rules():
    assert services.password_problems("Abcdefghij1") == []
    assert services.password_problems("abcdefghij1")  # no upper-case
    assert services.password_problems("Abcdefghijk")  # no digit
    assert services.password_problems("Priyaraman2026", email="priyaraman@x.com")  # contains email
    assert services.password_problems("Kumarstrong99", name="Asha Kumar")  # contains name


def test_login_redirects_each_role_to_its_dashboard(client, athlete, evaluator, admin):
    for user, path in ((athlete, "/athlete/dashboard"), (evaluator, "/evaluator/dashboard"), (admin, "/admin/dashboard")):
        resp = login(client, user["email"])
        assert resp.status_code == 302, user["role"]
        assert resp.headers["Location"].endswith(path)
        client.post("/auth/logout")


def test_login_email_is_case_insensitive(client, athlete):
    resp = login(client, athlete["email"].upper())
    assert resp.status_code == 302


def test_login_wrong_password_and_unknown_email_give_same_message(client, db, athlete):
    bad_pw = login(client, athlete["email"], "WrongPassw0rd")
    unknown = login(client, "nobody@example.com", "WrongPassw0rd")
    assert bad_pw.status_code == unknown.status_code == 401
    assert b"Incorrect email or password." in bad_pw.data
    assert b"Incorrect email or password." in unknown.data
    assert db.audit_logs.count_documents({"event_type": "login_failed"}) == 2


def test_inactive_user_cannot_log_in(client, app, db, athlete):
    with app.app_context():
        services.set_user_active(athlete["_id"], False)
    resp = login(client, athlete["email"])
    assert resp.status_code == 401
    assert b"deactivated" in resp.data
    assert client.get("/athlete/dashboard").status_code == 302  # still anonymous


def test_user_deactivated_mid_session_is_signed_out(client, app, athlete):
    login(client, athlete["email"])
    assert client.get("/athlete/dashboard").status_code == 200
    with app.app_context():
        services.set_user_active(athlete["_id"], False)
    resp = client.get("/athlete/dashboard")
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]


def test_logout_requires_post_and_ends_session(client, athlete):
    login(client, athlete["email"])
    assert client.get("/auth/logout").status_code == 405
    resp = client.post("/auth/logout")
    assert resp.status_code == 302
    assert client.get("/athlete/dashboard").status_code == 302


def test_login_honours_safe_next_and_blocks_open_redirect(client, athlete):
    resp = client.post("/auth/login?next=/athlete/dashboard", data={"email": athlete["email"], "password": PASSWORD})
    assert resp.headers["Location"].endswith("/athlete/dashboard")
    client.post("/auth/logout")

    for evil in ("https://evil.example/phish", "//evil.example", "/\\evil.example"):
        resp = client.post(f"/auth/login?next={evil}", data={"email": athlete["email"], "password": PASSWORD})
        assert "evil" not in resp.headers["Location"], evil
        client.post("/auth/logout")


def test_signed_in_user_visiting_login_is_redirected_home(client, evaluator):
    login(client, evaluator["email"])
    resp = client.get("/auth/login")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/evaluator/dashboard")


def test_last_login_recorded(client, db, athlete):
    login(client, athlete["email"])
    assert db.users.find_one({"_id": athlete["_id"]})["last_login_at"] is not None
