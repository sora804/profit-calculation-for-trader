from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class TradeBlock:
    """仕入れ・販売で共通の取引情報。金額は現地通貨のまま持つ。"""

    country: str
    currency: str
    platform: str
    payment_method: str
    unit_price: Decimal
    quantity: Decimal
    shipping_fee: Decimal

    def calculate_total_price(self) -> Decimal:
        """
        単価×数量を計算する。
        @return Decimal 合計額(現地通貨)
        """

        # 掛け算
        return self.unit_price * self.quantity
