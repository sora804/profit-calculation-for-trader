from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.domain.currency_converter import YEN_CURRENCY, CurrencyConverter
from app.domain.expense_calculator import ExpenseBase, ExpenseCalculator
from app.domain.trade_block import TradeBlock

YEN_UNIT = Decimal(1)
NO_AMOUNT = Decimal(0)


@dataclass(frozen=True)
class YenAmounts:
    """円に換算した金額(丸め前)。"""

    purchase_yen: Decimal
    sales_yen: Decimal
    shipping_yen: Decimal  # 仕入れ側と販売側の送料の合計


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


def build_rounded_breakdown(
    amounts: YenAmounts, expense_yen: Decimal
) -> ProfitBreakdown:
    """
    各項目を先に丸めてから引き、画面上の引き算が合う内訳を作る。
    amounts: 円換算した金額 / expense_yen: 経費(丸め前) / 返り値: 利益と内訳
    """

    rounded_sales = round_to_yen(amounts.sales_yen)
    rounded_purchase = round_to_yen(amounts.purchase_yen)
    rounded_expense = round_to_yen(expense_yen)
    return ProfitBreakdown(
        profit_yen=rounded_sales - rounded_purchase - rounded_expense,
        sales_yen=rounded_sales,
        purchase_yen=rounded_purchase,
        expense_yen=rounded_expense,
    )


class ProfitCalculator:
    """利益 = 売り値 - 仕入れ値 - 経費 を計算する。"""

    def __init__(
        self, converter: CurrencyConverter, expense_calculator: ExpenseCalculator
    ) -> None:
        """converter: 円換算器 / expense_calculator: 経費計算器"""

        self._converter = converter
        self._expense_calculator = expense_calculator

    def calculate(self, purchase: TradeBlock, sale: TradeBlock) -> ProfitBreakdown:
        """
        利益を計算する。
        purchase: 仕入れ情報 / sale: 販売情報
        返り値: 利益と内訳。各項目を先に丸め、画面上の引き算が合うようにする
        """

        # 円換算
        amounts = self._convert_to_yen_amounts(purchase, sale)

        # 経費
        expense_base = self._build_expense_base(purchase, sale, amounts)
        expense_yen = self._expense_calculator.calculate_total_expense(expense_base)

        # 丸めてから引く
        return build_rounded_breakdown(amounts, expense_yen)

    def _convert_to_yen_amounts(
        self, purchase: TradeBlock, sale: TradeBlock
    ) -> YenAmounts:
        """purchase: 仕入れ情報 / sale: 販売情報 / 返り値: 円換算した仕入れ値・売り値・送料合計"""

        shipping_yen = self._converter.convert_to_yen(
            purchase.shipping_fee, purchase.currency
        ) + self._converter.convert_to_yen(sale.shipping_fee, sale.currency)
        return YenAmounts(
            purchase_yen=self._converter.convert_to_yen(
                purchase.calculate_total_price(), purchase.currency
            ),
            sales_yen=self._converter.convert_to_yen(
                sale.calculate_total_price(), sale.currency
            ),
            shipping_yen=shipping_yen,
        )

    def _build_expense_base(
        self, purchase: TradeBlock, sale: TradeBlock, amounts: YenAmounts
    ) -> ExpenseBase:
        """
        経費計算の元を作る。為替手数料は円以外で取引した分にだけかかる。
        purchase: 仕入れ情報 / sale: 販売情報 / amounts: 円換算した金額 / 返り値: ExpenseBase
        """

        foreign_currency_yen = NO_AMOUNT
        if purchase.currency != YEN_CURRENCY:
            foreign_currency_yen += amounts.purchase_yen
        if sale.currency != YEN_CURRENCY:
            foreign_currency_yen += amounts.sales_yen
        return ExpenseBase(
            purchase_yen=amounts.purchase_yen,
            sales_yen=amounts.sales_yen,
            shipping_yen=amounts.shipping_yen,
            foreign_currency_yen=foreign_currency_yen,
        )
