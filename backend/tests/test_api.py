from decimal import Decimal
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import (
    get_current_user,
    get_database,
    get_exchange_rate_provider,
)
from app.domain.errors import ExchangeRateUnavailableError
from app.domain.user import User
from app.main import app
from tests.conftest import FakeExchangeRateProvider

LOGGED_IN_USER = User(id=1, email="taro@gmail.com", password_hash="hash")


class DownProvider:
    def get_yen_per_unit(self, currency: str) -> Decimal:
        raise ExchangeRateUnavailableError("down")


def build_payload() -> dict[str, Any]:
    block = {"platform": "eBay", "payment_method": "card", "shipping_fee": "0"}
    return {
        "product_name": "カメラ",
        "purchase": {
            **block,
            "country": "アメリカ",
            "currency": "usd",
            "unit_price": "10",
            "quantity": "2",
        },
        "sale": {
            **block,
            "country": "日本",
            "currency": "JPY",
            "unit_price": "5000",
            "quantity": "2",
        },
    }


@pytest.fixture
def client():
    app.dependency_overrides[get_exchange_rate_provider] = lambda: (
        FakeExchangeRateProvider({"USD": Decimal(150)})
    )
    app.dependency_overrides[get_current_user] = lambda: LOGGED_IN_USER
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_正常に計算して文字列の円を返す(client):
    response = client.post("/profit-calculations", json=build_payload())
    body = response.json()
    assert response.status_code == 200
    assert body["sales_yen"] == "10000"
    assert body["purchase_yen"] == "3000"
    assert body["sale_country"] == "日本"
    assert Decimal(body["profit_yen"]) == Decimal(10000) - Decimal(3000) - Decimal(
        body["expense_yen"]
    )


@pytest.mark.parametrize(
    ("path", "value"),
    [
        ("country", "ブラジル"),
        ("unit_price", "0"),
        ("quantity", "-1"),
        ("shipping_fee", "-1"),
        ("currency", "US"),
        ("platform", ""),
    ],
)
def test_不正な入力は422(client, path, value):
    payload = build_payload()
    payload["purchase"][path] = value
    assert client.post("/profit-calculations", json=payload).status_code == 422


def test_商品名が無いと422(client):
    payload = build_payload()
    del payload["product_name"]
    assert client.post("/profit-calculations", json=payload).status_code == 422


def test_未対応通貨は422(client):
    payload = build_payload()
    payload["purchase"]["currency"] = "XXX"
    assert client.post("/profit-calculations", json=payload).status_code == 422


def test_為替が取れなければ503(client):
    app.dependency_overrides[get_exchange_rate_provider] = lambda: DownProvider()
    assert client.post("/profit-calculations", json=build_payload()).status_code == 503


def test_CORSで許可オリジンを返す(client):
    response = client.options(
        "/profit-calculations",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_未ログインの計算は401(client, database):
    app.dependency_overrides[get_database] = lambda: database
    del app.dependency_overrides[get_current_user]
    response = client.post("/profit-calculations", json=build_payload())
    assert response.status_code == 401
