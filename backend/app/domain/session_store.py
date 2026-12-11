from typing import Protocol

from app.domain.time_units import SECONDS_PER_DAY

SESSION_TTL_DAYS = 7  # 毎回の再ログインを避けつつ、盗まれた場合の有効期間を限るため
SESSION_TTL_SECONDS = SESSION_TTL_DAYS * SECONDS_PER_DAY


class SessionStore(Protocol):
    """セッション保存の差し替え口。理由: 保存先(PostgreSQL/Redis)を変えても、テストでも使えるようにするため。"""

    def create(self, user_id: int) -> str:
        """
        セッションを作る。
        @param user_id: int ユーザーID
        @return str セッションID
        """

        ...

    def find_user_id(self, session_id: str) -> int | None:
        """
        セッションからユーザーIDを探す。
        @param session_id: str セッションID
        @return int | None ユーザーID。無いか期限切れならNone
        """

        ...

    def delete(self, session_id: str) -> None:
        """
        セッションを削除する。
        @param session_id: str セッションID
        """

        ...
