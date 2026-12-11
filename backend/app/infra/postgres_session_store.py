import hashlib
import time
from collections.abc import Callable

import psycopg

from app.domain.session_id_generator import SessionIdGenerator
from app.domain.session_store import SESSION_TTL_SECONDS
from app.infra.postgres_database import PostgresDatabase


class PostgresSessionStore:
    """セッションをPostgreSQLに保存する。SessionStore の実装。

    DBにはセッションIDのSHA-256だけを置く。理由: DBが漏れても、Cookieに入れる元のIDは分からないため。
    """

    def __init__(
        self,
        database: PostgresDatabase,
        id_generator: SessionIdGenerator,
        clock: Callable[[], float] = time.time,
    ) -> None:
        """
        初期化する。
        @param database: PostgresDatabase データベース
        @param id_generator: SessionIdGenerator IDの生成器
        @param clock: Callable[[], float] 現在の秒を返す関数
        """

        # 依存の保持
        self._database = database
        self._id_generator = id_generator
        self._clock = clock

    def create(self, user_id: int) -> str:
        """
        セッションを作る。
        @param user_id: int ユーザーID
        @return str セッションID
        """

        # IDと現在時刻の用意
        session_id = self._id_generator.generate()
        now = self._clock()

        # 期限切れの掃除と新規登録を同じトランザクションで行う
        with self._database.open_transaction() as connection:
            self._delete_expired(connection, now)
            connection.execute(
                "INSERT INTO sessions (session_hash, user_id, expires_at) VALUES (%s, %s, %s)",
                (self._hash(session_id), user_id, now + SESSION_TTL_SECONDS),
            )
        return session_id

    def find_user_id(self, session_id: str) -> int | None:
        """
        セッションからユーザーIDを探す。
        @param session_id: str セッションID
        @return int | None ユーザーID。無いか期限切れならNone
        """

        # 期限内のセッションを検索
        with self._database.open_transaction() as connection:
            row = connection.execute(
                "SELECT user_id FROM sessions WHERE session_hash = %s AND expires_at > %s",
                (self._hash(session_id), self._clock()),
            ).fetchone()

        # 見つかればIDを返す
        return row[0] if row else None

    def delete(self, session_id: str) -> None:
        """
        セッションを削除する。
        @param session_id: str セッションID
        """

        # 該当する行を削除(無くてもエラーにしない)
        with self._database.open_transaction() as connection:
            connection.execute(
                "DELETE FROM sessions WHERE session_hash = %s",
                (self._hash(session_id),),
            )

    def _delete_expired(self, connection: psycopg.Connection, now: float) -> None:
        """
        期限切れのセッションを削除する。
        @param connection: psycopg.Connection 使用中の接続
        @param now: float 現在時刻
        """

        # 期限が現在以前の行を削除
        connection.execute("DELETE FROM sessions WHERE expires_at <= %s", (now,))

    def _hash(self, session_id: str) -> str:
        """
        セッションIDをハッシュ化する。
        @param session_id: str セッションID
        @return str SHA-256の文字列
        """

        # DBが漏れても元のIDが分からないようにする
        return hashlib.sha256(session_id.encode("utf-8")).hexdigest()
