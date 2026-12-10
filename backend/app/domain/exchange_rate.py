from decimal import Decimal
from typing import Protocol


class ExchangeRateProvider(Protocol):
    """為替レート取得の差し替え口。理由: 為替APIが未選定で、テストでは偽物に替えるため。"""

    def get_yen_per_unit(self, currency: str) -> Decimal:
        """
        通貨1単位あたりの円を返す。
        currency: 通貨コード(例: "USD")
        返り値: 円(Decimal)。取得不可は ExchangeRateUnavailableError、未対応通貨は UnsupportedCurrencyError
        """

        ...
