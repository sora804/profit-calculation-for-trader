from decimal import Decimal

from app.domain.exchange_rate import ExchangeRateProvider

YEN_CURRENCY = "JPY"


class CurrencyConverter:
    """外貨の金額を円に換算する。"""

    def __init__(self, exchange_rate_provider: ExchangeRateProvider) -> None:
        """
        初期化する。
        @param exchange_rate_provider: ExchangeRateProvider 為替レートの取得元
        """

        # 依存の保持
        self._exchange_rate_provider = exchange_rate_provider

    def convert_to_yen(self, amount: Decimal, currency: str) -> Decimal:
        """
        金額を円に換算する。
        @param amount: Decimal 金額
        @param currency: str 通貨コード
        @return Decimal 円の金額
        """

        # 円ならAPIを呼ばずにそのまま返す
        if currency == YEN_CURRENCY:
            return amount

        # レートを掛けて換算
        yen_per_unit = self._exchange_rate_provider.get_yen_per_unit(currency)
        return amount * yen_per_unit
