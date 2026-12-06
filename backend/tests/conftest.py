from decimal import Decimal

from app.domain.errors import UnsupportedCurrencyError


class FakeExchangeRateProvider:
    """テスト用の為替。固定レートを返す。"""

    def __init__(self, yen_per_unit_by_currency: dict[str, Decimal]) -> None:
        self._rates = yen_per_unit_by_currency

    def get_yen_per_unit(self, currency: str) -> Decimal:
        if currency not in self._rates:
            raise UnsupportedCurrencyError(currency)
        return self._rates[currency]
