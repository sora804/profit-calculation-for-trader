import time
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal

from app.domain.exchange_rate import ExchangeRateProvider

DEFAULT_TTL_SECONDS = 3600.0  # 1時間。為替APIの呼び出し回数と無料枠を抑えるため


@dataclass(frozen=True)
class CachedRate:
    """キャッシュした為替レートと、取得した時刻。"""

    yen_per_unit: Decimal
    fetched_at: float


class CachedExchangeRateProvider:
    """為替レートを一定時間キャッシュする。失敗(例外)はキャッシュしない。"""

    def __init__(
        self,
        inner: ExchangeRateProvider,
        ttl_seconds: float = DEFAULT_TTL_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """
        初期化する。
        @param inner: ExchangeRateProvider 実際の取得元
        @param ttl_seconds: float キャッシュする秒数
        @param clock: Callable[[], float] 現在の秒を返す関数
        """

        # 依存の保持と空のキャッシュの準備
        self._inner = inner
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._cache: dict[str, CachedRate] = {}

    def get_yen_per_unit(self, currency: str) -> Decimal:
        """
        通貨1単位が何円かを返す。
        @param currency: str 通貨コード
        @return Decimal 円
        """

        # 期限内のキャッシュを使う
        now = self._clock()
        cached = self._cache.get(currency)
        if cached is not None and now - cached.fetched_at < self._ttl_seconds:
            return cached.yen_per_unit

        # 取得してキャッシュする
        yen_per_unit = self._inner.get_yen_per_unit(currency)
        self._cache[currency] = CachedRate(yen_per_unit, now)
        return yen_per_unit
