from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.domain.currency_converter import YEN_CURRENCY, CurrencyConverter
from app.domain.expense_calculator import ExpenseBase, ExpenseCalculator
from app.domain.trade_block import TradeBlock

YEN_UNIT = Decimal(1)


@dataclass(frozen=True)
class ProfitBreakdown:
    """利益と内訳(すべて円・整数)。"""

    profit_yen: Decimal
    sales_yen: Decimal
    purchase_yen: Decimal
    expense_yen: Decimal


def round_to_yen(amount: Decimal) -> Decimal:
    """
    円未満を四捨五入する。
    amount: 丸める金額 / 返り値: 整数の円
    """
    return amount.quantize(YEN_UNIT, rounding=ROUND_HALF_UP)


class ProfitCalculator:
    """利益 = 売り値 - 仕入れ値 - 経費 を計算する。"""

    def __init__(
        self, converter: CurrencyConverter, expense_calculator: ExpenseCalculator
    ) -> None:
        self._converter = converter
        self._expense_calculator = expense_calculator

    def calculate(self, purchase: TradeBlock, sale: TradeBlock) -> ProfitBreakdown:
        """
        利益を計算する。
        purchase: 仕入れ情報 / sale: 販売情報
        返り値: 利益と内訳。各項目を先に丸め、画面上の引き算が合うようにする
        """
        # 円換算
        purchase_yen = self._converter.convert_to_yen(
            purchase.calculate_total_price(), purchase.currency
        )
        sales_yen = self._converter.convert_to_yen(
            sale.calculate_total_price(), sale.currency
        )
        shipping_yen = self._converter.convert_to_yen(
            purchase.shipping_fee, purchase.currency
        ) + self._converter.convert_to_yen(sale.shipping_fee, sale.currency)

        # 経費(為替手数料は円以外で取引した分にだけかかる)
        foreign_currency_yen = Decimal(0)
        if purchase.currency != YEN_CURRENCY:
            foreign_currency_yen += purchase_yen
        if sale.currency != YEN_CURRENCY:
            foreign_currency_yen += sales_yen
        expense_yen = self._expense_calculator.calculate_total_expense(
            ExpenseBase(purchase_yen, sales_yen, shipping_yen, foreign_currency_yen)
        )

        # 丸めてから引く
        rounded_sales = round_to_yen(sales_yen)
        rounded_purchase = round_to_yen(purchase_yen)
        rounded_expense = round_to_yen(expense_yen)
        return ProfitBreakdown(
            profit_yen=rounded_sales - rounded_purchase - rounded_expense,
            sales_yen=rounded_sales,
            purchase_yen=rounded_purchase,
            expense_yen=rounded_expense,
        )
