import threading
import time
from collections.abc import Callable

from app.domain.errors import TooManyAttemptsError
from app.domain.time_units import SECONDS_PER_MINUTE

MAX_FAILURES = 5  # 通常の打ち間違いは許し、総当たりは止める値
WINDOW_MINUTES = 15
WINDOW_SECONDS = WINDOW_MINUTES * SECONDS_PER_MINUTE


class LoginRateLimiter:
    """メールアドレスごとのログイン失敗回数を数え、多すぎれば拒否する(メモリ内。再起動で消える)。"""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        """clock: 現在の秒を返す関数(テストで差し替える)"""

        self._clock = clock
        self._failures: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def ensure_not_blocked(self, key: str) -> None:
        """key: 数える単位(メール) / 窓内の失敗が上限以上なら TooManyAttemptsError"""

        with self._lock:
            if len(self._find_recent_failures(key)) >= MAX_FAILURES:
                raise TooManyAttemptsError(key)

    def record_failure(self, key: str) -> None:
        """key: 数える単位(メール) / 失敗を1回記録する"""

        with self._lock:
            # 古い記録を消してから追加する(違うメールを大量に試されてもメモリが増え続けないため)
            self._remove_expired_keys()
            recent = self._find_recent_failures(key)
            recent.append(self._clock())
            self._failures[key] = recent

    def reset(self, key: str) -> None:
        """key: 数える単位(メール) / ログイン成功時に失敗回数を消す"""

        with self._lock:
            self._failures.pop(key, None)

    def _remove_expired_keys(self) -> None:
        """窓内の失敗が1件も無いキーを消す(呼び出し側がロックを持つ)"""

        active_keys = [key for key in self._failures if self._find_recent_failures(key)]
        self._failures = {key: self._failures[key] for key in active_keys}

    def _find_recent_failures(self, key: str) -> list[float]:
        """key: 数える単位 / 返り値: 窓内の失敗時刻(呼び出し側がロックを持つ)"""

        threshold = self._clock() - WINDOW_SECONDS
        return [
            failure_time
            for failure_time in self._failures.get(key, [])
            if failure_time > threshold
        ]
