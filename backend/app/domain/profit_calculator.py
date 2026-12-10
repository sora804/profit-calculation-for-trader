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
    @param amount: Decimal 金額
    @return Decimal 整数の円
    """

    # 四捨五入
    return amount.quantize(YEN_UNIT, rounding=ROUND_HALF_UP)


def build_rounded_breakdown(
    amounts: YenAmounts, expense_yen: Decimal
) -> ProfitBreakdown:
    """
    売上・仕入れ・経費を四捨五入して、利益を計算する。
    @param amounts: YenAmounts 円にした売上と仕入れ
    @param expense_yen: Decimal 経費
    @return ProfitBreakdown 利益と内訳
    """

    # 画面の引き算が合うように、先に四捨五入する
    rounded_sales = round_to_yen(amounts.sales_yen)
    rounded_purchase = round_to_yen(amounts.purchase_yen)
    rounded_expense = round_to_yen(expense_yen)

    # 利益を計算してまとめる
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
        """
        初期化する。
        @param converter: CurrencyConverter 円への換算器
        @param expense_calculator: ExpenseCalculator 経費の計算器
        """

        # 依存の保持
        self._converter = converter
        self._expense_calculator = expense_calculator

    def calculate(self, purchase: TradeBlock, sale: TradeBlock) -> ProfitBreakdown:
        """
        利益を計算する。
        @param purchase: TradeBlock 仕入れ情報
        @param sale: TradeBlock 販売情報
        @return ProfitBreakdown 利益と内訳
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
        """
        取引の金額を円に換算する。
        @param purchase: TradeBlock 仕入れ情報
        @param sale: TradeBlock 販売情報
        @return YenAmounts 円の金額
        """

        # 送料の合計を換算
        shipping_yen = self._converter.convert_to_yen(
            purchase.shipping_fee, purchase.currency
        ) + self._converter.convert_to_yen(sale.shipping_fee, sale.currency)

        # 仕入れ値と売り値を換算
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
        経費の計算に使う金額をまとめる。
        @param purchase: TradeBlock 仕入れ情報
        @param sale: TradeBlock 販売情報
        @param amounts: YenAmounts 円の金額
        @return ExpenseBase 経費計算の元
        """

        # 為替手数料は円以外の取引にだけかかるため、その分を合計
        foreign_currency_yen = NO_AMOUNT
        if purchase.currency != YEN_CURRENCY:
            foreign_currency_yen += amounts.purchase_yen
        if sale.currency != YEN_CURRENCY:
            foreign_currency_yen += amounts.sales_yen

        # まとめて返す
        return ExpenseBase(
            purchase_yen=amounts.purchase_yen,
            sales_yen=amounts.sales_yen,
            shipping_yen=amounts.shipping_yen,
            foreign_currency_yen=foreign_currency_yen,
        )
