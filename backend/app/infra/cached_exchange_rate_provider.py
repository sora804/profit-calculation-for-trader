import time
from collections.abc import Callable
from decimal import Decimal

from app.domain.exchange_rate import ExchangeRateProvider

DEFAULT_TTL_SECONDS = 3600.0  # 1時間。為替APIの呼び出し回数と無料枠を抑えるため


class CachedExchangeRateProvider:
    """為替レートを一定時間キャッシュする。失敗(例外)はキャッシュしない。"""

    def __init__(
        self,
        inner: ExchangeRateProvider,
        ttl_seconds: float = DEFAULT_TTL_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._inner = inner
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._cache: dict[str, tuple[Decimal, float]] = {}

    def get_yen_per_unit(self, currency: str) -> Decimal:
        """
        期限内ならキャッシュを、切れていれば内側から取得して返す。
        currency: 通貨コード / 返り値: 円(Decimal)
        """
        now = self._clock()
        cached = self._cache.get(currency)
        if cached is not None and now - cached[1] < self._ttl_seconds:
            return cached[0]

        yen_per_unit = self._inner.get_yen_per_unit(currency)
        self._cache[currency] = (yen_per_unit, now)
        return yen_per_unit
