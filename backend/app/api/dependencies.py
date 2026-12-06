from functools import lru_cache
from typing import Annotated

import httpx
from fastapi import Depends

from app.domain.currency_converter import CurrencyConverter
from app.domain.exchange_rate import ExchangeRateProvider
from app.domain.expense_calculator import ExpenseCalculator
from app.domain.profit_calculator import ProfitCalculator
from app.infra.cached_exchange_rate_provider import CachedExchangeRateProvider
from app.infra.http_exchange_rate_provider import HttpExchangeRateProvider


@lru_cache
def get_exchange_rate_provider() -> ExchangeRateProvider:
    """為替レート取得元を返す。プロセス内で1つにしてキャッシュを共有する。テストでは dependency_overrides で差し替える。"""
    return CachedExchangeRateProvider(HttpExchangeRateProvider(httpx.Client()))


def get_profit_calculator(
    provider: Annotated[ExchangeRateProvider, Depends(get_exchange_rate_provider)],
) -> ProfitCalculator:
    """
    利益計算器を組み立てる。
    provider: 為替レート取得元(Depends で注入) / 返り値: ProfitCalculator
    """
    return ProfitCalculator(CurrencyConverter(provider), ExpenseCalculator())
