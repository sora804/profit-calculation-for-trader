import hashlib
import time
from collections.abc import Callable

from app.domain.session_id_generator import SessionIdGenerator
from app.domain.session_store import SESSION_TTL_SECONDS
from app.infra.sqlite_database import SqliteDatabase


class SqliteSessionStore:
    """セッションをSQLiteに保存する。SessionStore の実装。

    DBにはセッションIDのSHA-256だけを置く。理由: DBが漏れても、Cookieに入れる元のIDは分からないため。
    """

    def __init__(
        self,
        database: SqliteDatabase,
        id_generator: SessionIdGenerator,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self._database = database
        self._id_generator = id_generator
        self._clock = clock

    def create(self, user_id: int) -> str:
        """user_id: ユーザーID / 返り値: Cookieに入れるセッションID。期限切れの行も掃除する"""
        session_id = self._id_generator.generate()
        expires_at = self._clock() + SESSION_TTL_SECONDS
        connection = self._database.connect()
        try:
            with connection:
                connection.execute(
                    "DELETE FROM sessions WHERE expires_at <= ?", (self._clock(),)
                )
                connection.execute(
                    "INSERT INTO sessions (session_hash, user_id, expires_at) VALUES (?, ?, ?)",
                    (self._hash(session_id), user_id, expires_at),
                )
        finally:
            connection.close()
        return session_id

    def find_user_id(self, session_id: str) -> int | None:
        """session_id: Cookieのセッションid / 返り値: ユーザーID。無い・期限切れは None"""
        connection = self._database.connect()
        try:
            row = connection.execute(
                "SELECT user_id FROM sessions WHERE session_hash = ? AND expires_at > ?",
                (self._hash(session_id), self._clock()),
            ).fetchone()
        finally:
            connection.close()
        return row[0] if row else None

    def delete(self, session_id: str) -> None:
        """session_id: 削除するセッションID(存在しなくてもエラーにしない)"""
        connection = self._database.connect()
        try:
            with connection:
                connection.execute(
                    "DELETE FROM sessions WHERE session_hash = ?",
                    (self._hash(session_id),),
                )
        finally:
            connection.close()

    def _hash(self, session_id: str) -> str:
        """session_id: セッションID / 返り値: SHA-256の16進文字列"""
        return hashlib.sha256(session_id.encode("utf-8")).hexdigest()
