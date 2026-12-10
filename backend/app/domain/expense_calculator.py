from dataclasses import dataclass
from decimal import Decimal

# 暫定の既定率。出典なしの仮置き(docs-JA/designDocument.md 未決定事項「経費の率」)。
# 確定したらここだけ差し替える。
DEFAULT_CUSTOMS_RATE = Decimal("0.05")
DEFAULT_PLATFORM_FEE_RATE = Decimal("0.10")
DEFAULT_PAYMENT_FEE_RATE = Decimal("0.036")
DEFAULT_EXCHANGE_FEE_RATE = Decimal("0.02")


@dataclass(frozen=True)
class ExpenseRates:
    """経費の率。"""

    customs: Decimal = DEFAULT_CUSTOMS_RATE
    platform_fee: Decimal = DEFAULT_PLATFORM_FEE_RATE
    payment_fee: Decimal = DEFAULT_PAYMENT_FEE_RATE
    exchange_fee: Decimal = DEFAULT_EXCHANGE_FEE_RATE


@dataclass(frozen=True)
class ExpenseBase:
    """経費計算の元になる円金額。"""

    purchase_yen: Decimal
    sales_yen: Decimal
    shipping_yen: Decimal
    foreign_currency_yen: Decimal  # 円以外の通貨で取引した分(為替手数料の対象)


class ExpenseCalculator:
    """経費(送料・関税・プラットフォーム手数料・決済手数料・為替手数料)の合計を求める。"""

    def __init__(self, rates: ExpenseRates | None = None) -> None:
        """rates: 経費の率。省略時は既定率"""

        self._rates = rates or ExpenseRates()

    def calculate_total_expense(self, base: ExpenseBase) -> Decimal:
        """
        経費の合計(円・丸め前)を返す。
        base: 経費計算の元になる円金額
        返り値: 送料+関税(仕入れ値基準)+プラットフォーム手数料+決済手数料(売り値基準)+為替手数料
        """

        customs = base.purchase_yen * self._rates.customs
        platform_fee = base.sales_yen * self._rates.platform_fee
        payment_fee = base.sales_yen * self._rates.payment_fee
        exchange_fee = base.foreign_currency_yen * self._rates.exchange_fee
        return base.shipping_yen + customs + platform_fee + payment_fee + exchange_fee
