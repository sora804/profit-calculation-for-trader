from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import (
    get_database,
    get_exchange_rate_provider,
    get_login_rate_limiter,
)
from app.domain.login_rate_limiter import MAX_FAILURES, LoginRateLimiter
from app.infra.sqlite_database import SqliteDatabase
from app.main import app
from tests.conftest import FakeExchangeRateProvider
from tests.test_api import build_payload

EMAIL = "taro@gmail.com"
PASSWORD = "correct-password"
CREDENTIALS = {"email": EMAIL, "password": PASSWORD}


@pytest.fixture
def client(tmp_path):
    database = SqliteDatabase(str(tmp_path / "test.db"))
    limiter = LoginRateLimiter()
    app.dependency_overrides[get_database] = lambda: database
    app.dependency_overrides[get_login_rate_limiter] = lambda: limiter
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_register_returns_user_without_password_and_logs_in(client):
    response = client.post("/auth/register", json=CREDENTIALS)
    assert response.status_code == 201
    assert response.json() == {"id": 1, "email": EMAIL}
    assert client.get("/auth/me").json()["email"] == EMAIL


def test_session_cookie_is_http_only(client):
    response = client.post("/auth/register", json=CREDENTIALS)
    assert "httponly" in response.headers["set-cookie"].lower()


def test_register_rejects_non_gmail(client):
    response = client.post(
        "/auth/register", json={**CREDENTIALS, "email": "a@example.com"}
    )
    assert response.status_code == 422


def test_register_rejects_short_password(client):
    response = client.post("/auth/register", json={**CREDENTIALS, "password": "short"})
    assert response.status_code == 422


def test_register_rejects_duplicate_email(client):
    client.post("/auth/register", json=CREDENTIALS)
    assert client.post("/auth/register", json=CREDENTIALS).status_code == 409


def test_login_succeeds_and_me_returns_user(client):
    client.post("/auth/register", json=CREDENTIALS)
    client.post("/auth/logout")
    assert client.post("/auth/login", json=CREDENTIALS).status_code == 200
    assert client.get("/auth/me").json()["email"] == EMAIL


def test_login_is_case_insensitive_for_email(client):
    client.post("/auth/register", json=CREDENTIALS)
    response = client.post(
        "/auth/login", json={**CREDENTIALS, "email": "TARO@Gmail.com"}
    )
    assert response.status_code == 200


def test_login_rejects_wrong_password(client):
    client.post("/auth/register", json=CREDENTIALS)
    response = client.post("/auth/login", json={**CREDENTIALS, "password": "wrong"})
    assert response.status_code == 401


def test_login_gives_same_error_for_unknown_email_and_wrong_password(client):
    client.post("/auth/register", json=CREDENTIALS)
    wrong_password = client.post(
        "/auth/login", json={**CREDENTIALS, "password": "wrong"}
    )
    unknown_email = client.post(
        "/auth/login", json={**CREDENTIALS, "email": "no@gmail.com"}
    )
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_login_is_blocked_after_repeated_failures(client):
    client.post("/auth/register", json=CREDENTIALS)
    for _ in range(MAX_FAILURES):
        client.post("/auth/login", json={**CREDENTIALS, "password": "wrong"})
    assert client.post("/auth/login", json=CREDENTIALS).status_code == 429


def test_me_requires_login(client):
    assert client.get("/auth/me").status_code == 401


def test_me_rejects_forged_session_cookie(client):
    client.cookies.set("session_id", "forged")
    assert client.get("/auth/me").status_code == 401


def test_logout_ends_session(client):
    client.post("/auth/register", json=CREDENTIALS)
    saved_cookie = client.cookies.get("session_id")
    assert client.post("/auth/logout").status_code == 204
    client.cookies.set("session_id", saved_cookie)
    assert client.get("/auth/me").status_code == 401


def test_logout_without_login_does_not_fail(client):
    assert client.post("/auth/logout").status_code == 204


def test_profit_calculation_rejects_anonymous_even_with_invalid_body(client):
    response = client.post("/profit-calculations", json={})
    assert response.status_code == 401


# --- 利益計算APIのログイン必須 ---


def test_profit_calculation_requires_login_with_real_session(client):
    app.dependency_overrides[get_exchange_rate_provider] = lambda: (
        FakeExchangeRateProvider({"USD": Decimal(150)})
    )
    assert client.post("/profit-calculations", json=build_payload()).status_code == 401

    client.post("/auth/register", json=CREDENTIALS)
    assert client.post("/profit-calculations", json=build_payload()).status_code == 200

    client.post("/auth/logout")
    assert client.post("/profit-calculations", json=build_payload()).status_code == 401
