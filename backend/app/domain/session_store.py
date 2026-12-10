from typing import Protocol

from app.domain.time_units import SECONDS_PER_DAY

SESSION_TTL_DAYS = 7  # 毎回の再ログインを避けつつ、盗まれた場合の有効期間を限るため
SESSION_TTL_SECONDS = SESSION_TTL_DAYS * SECONDS_PER_DAY


class SessionStore(Protocol):
    """セッション保存の差し替え口。理由: 保存先(SQLite/Redis)を変えても、テストでも使えるようにするため。"""

    def create(self, user_id: int) -> str:
        """user_id: ユーザーID / 返り値: Cookieに入れるセッションID"""

        ...

    def find_user_id(self, session_id: str) -> int | None:
        """session_id: Cookieのセッションid / 返り値: ユーザーID。無い・期限切れは None"""

        ...

    def delete(self, session_id: str) -> None:
        """session_id: 削除するセッションID(存在しなくてもエラーにしない)"""

        ...
