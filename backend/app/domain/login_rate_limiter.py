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
        """
        初期化する。
        @param clock: Callable[[], float] 現在の秒を返す関数
        """

        # 失敗の記録と排他ロックの準備
        self._clock = clock
        self._failures: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def ensure_not_blocked(self, key: str) -> None:
        """
        ログインが拒否中でないか確認する。
        @param key: str メールアドレス
        """

        # 直近の失敗が上限以上なら拒否
        with self._lock:
            if len(self._find_recent_failures(key)) >= MAX_FAILURES:
                raise TooManyAttemptsError(key)

    def record_failure(self, key: str) -> None:
        """
        ログイン失敗を記録する。
        @param key: str メールアドレス
        """

        with self._lock:
            # 古い記録を消してから追加する(違うメールを大量に試されてもメモリが増え続けないため)
            self._remove_expired_keys()
            recent = self._find_recent_failures(key)
            recent.append(self._clock())
            self._failures[key] = recent

    def reset(self, key: str) -> None:
        """
        失敗の記録を消す。
        @param key: str メールアドレス
        """

        # ログイン成功時に記録を削除
        with self._lock:
            self._failures.pop(key, None)

    def _remove_expired_keys(self) -> None:
        """
        期限切れの記録を消す。
        """

        # 直近の失敗があるキーだけ残す(ロックは呼び出し側が持つ)
        active_keys = [key for key in self._failures if self._find_recent_failures(key)]
        self._failures = {key: self._failures[key] for key in active_keys}

    def _find_recent_failures(self, key: str) -> list[float]:
        """
        直近の失敗時刻を返す。
        @param key: str メールアドレス
        @return list[float] 失敗した時刻
        """

        # 期間内の記録だけ抜き出す(ロックは呼び出し側が持つ)
        threshold = self._clock() - WINDOW_SECONDS
        return [
            failure_time
            for failure_time in self._failures.get(key, [])
            if failure_time > threshold
        ]
