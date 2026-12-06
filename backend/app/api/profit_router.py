from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_profit_calculator
from app.api.schemas import ProfitRequest, ProfitResponse
from app.domain.errors import ExchangeRateUnavailableError, UnsupportedCurrencyError
from app.domain.profit_calculator import ProfitCalculator

router = APIRouter()


@router.post("/profit-calculations", response_model=ProfitResponse)
def create_profit_calculation(
    request: ProfitRequest,
    calculator: Annotated[ProfitCalculator, Depends(get_profit_calculator)],
) -> ProfitResponse:
    """
    利益を計算して返す。
    request: 仕入れ・販売の入力 / calculator: 利益計算器(Depends)
    返り値: 利益と内訳(円)。為替取得失敗は503、未対応通貨は422
    """
    try:
        breakdown = calculator.calculate(
            request.purchase.to_trade_block(), request.sale.to_trade_block()
        )
    except UnsupportedCurrencyError as error:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"対応していない通貨です: {error}"
        ) from error
    except ExchangeRateUnavailableError as error:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "為替レートを取得できませんでした"
        ) from error

    return ProfitResponse(
        profit_yen=breakdown.profit_yen,
        sales_yen=breakdown.sales_yen,
        purchase_yen=breakdown.purchase_yen,
        expense_yen=breakdown.expense_yen,
        sale_country=request.sale.country,
    )
