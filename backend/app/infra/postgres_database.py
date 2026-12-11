from collections.abc import Iterator
from contextlib import contextmanager

import psycopg

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
)
"""
CREATE_SESSIONS_TABLE = """
CREATE TABLE IF NOT EXISTS sessions (
    session_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    expires_at DOUBLE PRECISION NOT NULL
)
"""


class PostgresDatabase:
    """PostgreSQLの接続とテーブル作成を担当する。理由: 接続を呼び出しごとに作り、スレッド間で共有しないため。"""

    def __init__(self, database_url: str) -> None:
        """
        初期化する。
        @param database_url: str 接続先URL
        """

        # 空のURLは手元の既定DBにつながってしまうため拒否
        if not database_url:
            raise ValueError("環境変数 DATABASE_URL を設定してください")

        # 接続先を保持してテーブルを用意
        self._database_url = database_url
        self._create_tables()

    def connect(self) -> psycopg.Connection:
        """
        DBに接続する。
        @return psycopg.Connection 新しい接続
        """

        # 接続(閉じるのは呼び出し側)
        return psycopg.connect(self._database_url)

    @contextmanager
    def open_transaction(self) -> Iterator[psycopg.Connection]:
        """
        トランザクションを開く。
        @return Iterator[psycopg.Connection] 使用中の接続
        """

        # 成功でコミット、例外でロールバックし、必ず閉じる(psycopgのwithが行う)
        with self.connect() as connection:
            yield connection

    def _create_tables(self) -> None:
        """
        テーブルがなければ作る。
        """

        # usersとsessionsの作成
        with self.open_transaction() as connection:
            connection.execute(CREATE_USERS_TABLE)
            connection.execute(CREATE_SESSIONS_TABLE)
