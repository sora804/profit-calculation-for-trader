from decimal import Decimal

import httpx
import pytest

from app.domain.errors import ExchangeRateUnavailableError, UnsupportedCurrencyError
from app.infra.cached_exchange_rate_provider import CachedExchangeRateProvider
from app.infra.http_exchange_rate_provider import HttpExchangeRateProvider
from tests.conftest import FakeExchangeRateProvider


def make_http_provider(handler) -> HttpExchangeRateProvider:
    return HttpExchangeRateProvider(
        httpx.Client(transport=httpx.MockTransport(handler))
    )


def ok_handler(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"rates": {"USD": 0.005, "ZERO": 0}})


def test_APIの逆数で円を返す():
    assert make_http_provider(ok_handler).get_yen_per_unit("USD") == Decimal(200)


def test_表に無い通貨や0レートは未対応():
    provider = make_http_provider(ok_handler)
    with pytest.raises(UnsupportedCurrencyError):
        provider.get_yen_per_unit("XXX")
    with pytest.raises(UnsupportedCurrencyError):
        provider.get_yen_per_unit("ZERO")


def test_HTTPエラーや壊れた応答は取得不可():
    with pytest.raises(ExchangeRateUnavailableError):
        make_http_provider(lambda r: httpx.Response(500)).get_yen_per_unit("USD")
    with pytest.raises(ExchangeRateUnavailableError):
        make_http_provider(
            lambda r: httpx.Response(200, json={"oops": 1})
        ).get_yen_per_unit("USD")


class CountingProvider:
    def __init__(self) -> None:
        self.call_count = 0

    def get_yen_per_unit(self, currency: str) -> Decimal:
        self.call_count += 1
        return Decimal(150)


def test_キャッシュは期限内なら再取得しない():
    now = [0.0]
    inner = CountingProvider()
    cached = CachedExchangeRateProvider(inner, ttl_seconds=10, clock=lambda: now[0])
    cached.get_yen_per_unit("USD")
    now[0] = 9
    cached.get_yen_per_unit("USD")
    assert inner.call_count == 1


def test_キャッシュは期限切れなら再取得する():
    now = [0.0]
    inner = CountingProvider()
    cached = CachedExchangeRateProvider(inner, ttl_seconds=10, clock=lambda: now[0])
    cached.get_yen_per_unit("USD")
    now[0] = 10
    cached.get_yen_per_unit("USD")
    assert inner.call_count == 2


def test_失敗はキャッシュしない():
    cached = CachedExchangeRateProvider(FakeExchangeRateProvider({}))
    with pytest.raises(UnsupportedCurrencyError):
        cached.get_yen_per_unit("USD")
    with pytest.raises(UnsupportedCurrencyError):
        cached.get_yen_per_unit("USD")


# --- 外部APIの異常な値 ---


@pytest.mark.parametrize("raw_rate", ["NaN", "Infinity", '"abc"', "true", "null"])
def test_異常なレートは取得不可(raw_rate):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=f'{{"rates": {{"USD": {raw_rate}}}}}')

    provider = make_http_provider(handler)
    with pytest.raises((ExchangeRateUnavailableError, UnsupportedCurrencyError)):
        provider.get_yen_per_unit("USD")


@pytest.mark.parametrize("raw_rate", ["NaN", "Infinity", '"abc"', "true"])
def test_NaNや数値以外は未対応ではなく取得不可(raw_rate):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=f'{{"rates": {{"USD": {raw_rate}}}}}')

    with pytest.raises(ExchangeRateUnavailableError):
        make_http_provider(handler).get_yen_per_unit("USD")


def test_整数のレートも使える():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"rates": {"USD": 2}})

    assert make_http_provider(handler).get_yen_per_unit("USD") == Decimal("0.5")
