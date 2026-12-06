from decimal import Decimal

import pytest

from app.domain.currency_converter import CurrencyConverter
from app.domain.errors import UnsupportedCurrencyError
from app.domain.expense_calculator import ExpenseBase, ExpenseCalculator, ExpenseRates
from app.domain.profit_calculator import ProfitCalculator
from app.domain.trade_block import TradeBlock
from tests.conftest import FakeExchangeRateProvider

D = Decimal
USD_RATE = D("150")


def make_block(
    currency: str, unit_price: str, quantity: str = "1", shipping: str = "0"
) -> TradeBlock:
    return TradeBlock("x", currency, "p", "m", D(unit_price), D(quantity), D(shipping))


def make_converter() -> CurrencyConverter:
    return CurrencyConverter(FakeExchangeRateProvider({"USD": USD_RATE}))


class FailingProvider:
    def get_yen_per_unit(self, currency: str) -> Decimal:
        raise AssertionError("円ではAPIを呼ばない")


def test_円ならレートを取得しない():
    assert CurrencyConverter(FailingProvider()).convert_to_yen(D("100"), "JPY") == D(
        "100"
    )


def test_外貨を円に換算する():
    assert make_converter().convert_to_yen(D("2"), "USD") == D("300")


def test_未対応通貨は例外():
    with pytest.raises(UnsupportedCurrencyError):
        make_converter().convert_to_yen(D("1"), "XXX")


def test_経費は各項目の合計():
    rates = ExpenseRates(D("0.1"), D("0.2"), D("0.05"), D("0.01"))
    base = ExpenseBase(D("1000"), D("2000"), D("300"), D("3000"))
    # 送料300 + 関税100 + PF400 + 決済100 + 為替30
    assert ExpenseCalculator(rates).calculate_total_expense(base) == D("930")


def test_利益計算_外貨仕入れ円販売():
    calculator = ProfitCalculator(
        make_converter(),
        ExpenseCalculator(ExpenseRates(D("0.1"), D("0.1"), D("0"), D("0.02"))),
    )
    purchase = make_block("USD", "10", "2", "1")  # 仕入れ3000円、送料150円
    sale = make_block("JPY", "5000", "2", "500")  # 売り値10000円、送料500円
    result = calculator.calculate(purchase, sale)
    # 経費: 送料650 + 関税300 + PF1000 + 為替(3000*0.02=60) = 2010
    assert result.sales_yen == D("10000")
    assert result.purchase_yen == D("3000")
    assert result.expense_yen == D("2010")
    assert result.profit_yen == D("4990")


def test_利益は赤字なら負():
    calculator = ProfitCalculator(
        make_converter(),
        ExpenseCalculator(ExpenseRates(D("0"), D("0"), D("0"), D("0"))),
    )
    result = calculator.calculate(make_block("JPY", "1000"), make_block("JPY", "400"))
    assert result.profit_yen == D("-600")


def test_円未満は四捨五入して内訳の引き算が合う():
    calculator = ProfitCalculator(
        CurrencyConverter(FakeExchangeRateProvider({"USD": D("150.5")})),
        ExpenseCalculator(ExpenseRates(D("0"), D("0"), D("0"), D("0"))),
    )
    result = calculator.calculate(make_block("USD", "1"), make_block("JPY", "1000"))
    assert result.purchase_yen == D("151")  # 150.5 → 151
    assert (
        result.profit_yen == result.sales_yen - result.purchase_yen - result.expense_yen
    )


# --- ProfitCalculator の分割した部品 ---


def test_round_breakdown_rounds_each_item_before_subtracting():
    from app.domain.profit_calculator import YenAmounts, build_rounded_breakdown

    amounts = YenAmounts(Decimal("100.4"), Decimal("200.4"), Decimal(0))
    breakdown = build_rounded_breakdown(amounts, Decimal("50.4"))
    assert (breakdown.sales_yen, breakdown.purchase_yen, breakdown.expense_yen) == (
        Decimal(200),
        Decimal(100),
        Decimal(50),
    )
    assert breakdown.profit_yen == Decimal(50)


def test_round_breakdown_rounds_half_up():
    from app.domain.profit_calculator import YenAmounts, build_rounded_breakdown

    amounts = YenAmounts(Decimal("0.5"), Decimal("1.5"), Decimal(0))
    breakdown = build_rounded_breakdown(amounts, Decimal("0.5"))
    assert breakdown.purchase_yen == Decimal(1)
    assert breakdown.sales_yen == Decimal(2)
