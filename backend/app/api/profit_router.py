from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user, get_profit_calculator
from app.api.schemas import ProfitRequest, ProfitResponse
from app.domain.profit_calculator import ProfitCalculator

router = APIRouter()


@router.post(
    "/profit-calculations",
    response_model=ProfitResponse,
    dependencies=[Depends(get_current_user)],  # ログイン必須(未ログインは401)
)
def create_profit_calculation(
    request: ProfitRequest,
    calculator: Annotated[ProfitCalculator, Depends(get_profit_calculator)],
) -> ProfitResponse:
    """
    利益を計算して返す。
    @param request: ProfitRequest 仕入れと販売の入力
    @param calculator: ProfitCalculator 利益計算器
    @return ProfitResponse 利益と内訳
    """

    # 計算(ドメイン例外はHTTP応答へ変換される)
    breakdown = calculator.calculate(
        request.purchase.to_trade_block(), request.sale.to_trade_block()
    )

    # 応答の組み立て
    return ProfitResponse(
        profit_yen=breakdown.profit_yen,
        sales_yen=breakdown.sales_yen,
        purchase_yen=breakdown.purchase_yen,
        expense_yen=breakdown.expense_yen,
        sale_country=request.sale.country,
    )
