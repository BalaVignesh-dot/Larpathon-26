"""CSRF, rate limiting, headers, health check and production config guards."""
import pytest

from app import create_app

from .conftest import PASSWORD, extract_csrf, make_app


def test_csrf_required_when_enabled():
    app = make_app(WTF_CSRF_ENABLED=True)
    with app.app_context():
        from app.auth import services

        services.create_user(name="Csrf Tester", email="csrf@example.com", password=PASSWORD, role="athlete")
    client = app.test_client()

    resp = client.post("/auth/login", data={"email": "csrf@example.com", "password": PASSWORD})
    assert resp.status_code == 400  # missing token

    token = extract_csrf(client.get("/auth/login").get_data(as_text=True))
    resp = client.post("/auth/login", data={"email": "csrf@example.com", "password": PASSWORD, "csrf_token": token})
    assert resp.status_code == 302


def test_login_is_rate_limited():
    app = make_app(RATELIMIT_ENABLED=True, LOGIN_RATE_LIMIT="3 per minute")
    client = app.test_client()
    codes = [client.post("/auth/login", data={"email": "x@example.com", "password": "Wrongpass99"}).status_code for _ in range(4)]
    assert codes[:3] == [401, 401, 401]
    assert codes[3] == 429
    # GET is not limited
    assert client.get("/auth/login").status_code == 200


def test_security_headers_present(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Request-ID"]


def test_session_cookie_is_httponly(client, athlete):
    resp = client.post("/auth/login", data={"email": athlete["email"], "password": PASSWORD})
    cookie = next(h for h in resp.headers.getlist("Set-Cookie") if h.startswith("athletiq_session="))
    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie


def test_healthz_reports_database_ok(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok", "database": "ok"}


def test_unknown_page_renders_404(client):
    resp = client.get("/no-such-page")
    assert resp.status_code == 404
    assert b"Page not found" in resp.data


def test_production_refuses_weak_secret(monkeypatch):
    import mongomock

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app("production", mongo_client=mongomock.MongoClient(), config_overrides={"SECRET_KEY": "short", "MONGO_URI": "mongodb://x"})


def test_production_sets_secure_cookies():
    import mongomock

    app = create_app(
        "production",
        mongo_client=mongomock.MongoClient(tz_aware=True),
        config_overrides={"SECRET_KEY": "x" * 48, "MONGO_URI": "mongodb://x", "AUTO_INIT_DB": False},
    )
    assert app.config["SESSION_COOKIE_SECURE"] is True
    assert app.config["REMEMBER_COOKIE_SECURE"] is True
    resp = app.test_client().get("/")
    assert "max-age=31536000" in resp.headers["Strict-Transport-Security"]


def test_indexes_created(db):
    assert "uniq_email" in db.users.index_information()
    assert db.users.index_information()["uniq_email"].get("unique") is True
    assert "uniq_user_id" in db.athletes.index_information()
    assert "recipient_unread" in db.notifications.index_information()
