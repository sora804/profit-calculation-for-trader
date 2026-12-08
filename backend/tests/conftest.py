import os
from decimal import Decimal

from app.domain.errors import UnsupportedCurrencyError

# 開発者の .env でテスト結果が変わらないよう、読み込みを止める(app.main の読み込み前に必要)
os.environ["PYTHON_DOTENV_DISABLED"] = "1"


class FakeExchangeRateProvider:
    """テスト用の為替。固定レートを返す。"""

    def __init__(self, yen_per_unit_by_currency: dict[str, Decimal]) -> None:
        self._rates = yen_per_unit_by_currency

    def get_yen_per_unit(self, currency: str) -> Decimal:
        if currency not in self._rates:
            raise UnsupportedCurrencyError(currency)
        return self._rates[currency]
