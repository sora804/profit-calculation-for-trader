from decimal import Decimal
from typing import Protocol


class ExchangeRateProvider(Protocol):
    """為替レート取得の差し替え口。理由: 為替APIが未選定で、テストでは偽物に替えるため。"""

    def get_yen_per_unit(self, currency: str) -> Decimal:
        """
        通貨1単位が何円かを返す。
        @param currency: str 通貨コード
        @return Decimal 円
        """

        ...
