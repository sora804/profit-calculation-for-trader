import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.error_handlers import ERROR_RESPONSE_RULES, register_error_handlers


def build_client_raising(error: Exception) -> TestClient:
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/boom")
    def boom():
        raise error

    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("error_type", list(ERROR_RESPONSE_RULES))
def test_each_domain_error_maps_to_its_status_and_message(error_type):
    rule = ERROR_RESPONSE_RULES[error_type]
    response = build_client_raising(error_type("XYZ")).get("/boom")
    assert response.status_code == rule.status_code
    assert response.json()["detail"].startswith(rule.message)


def test_error_text_is_appended_only_when_rule_says_so():
    for error_type, rule in ERROR_RESPONSE_RULES.items():
        detail = build_client_raising(error_type("XYZ")).get("/boom").json()["detail"]
        assert ("XYZ" in detail) == rule.append_error_text


def test_unregistered_error_is_not_swallowed():
    response = build_client_raising(RuntimeError("想定外")).get("/boom")
    assert response.status_code == 500
