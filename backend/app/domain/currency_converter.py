from decimal import Decimal

from app.domain.exchange_rate import ExchangeRateProvider

YEN_CURRENCY = "JPY"


class CurrencyConverter:
    """外貨の金額を円に換算する。"""

    def __init__(self, exchange_rate_provider: ExchangeRateProvider) -> None:
        """exchange_rate_provider: 為替レート取得元"""

        self._exchange_rate_provider = exchange_rate_provider

    def convert_to_yen(self, amount: Decimal, currency: str) -> Decimal:
        """
        金額を円に換算する。円ならAPIを呼ばずそのまま返す(要件: 日本円なら何もしない)。
        amount: 換算元の金額 / currency: その通貨コード
        返り値: 円の金額(丸め前)
        """

        if currency == YEN_CURRENCY:
            return amount

        yen_per_unit = self._exchange_rate_provider.get_yen_per_unit(currency)
        return amount * yen_per_unit
