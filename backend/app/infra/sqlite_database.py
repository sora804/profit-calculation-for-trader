import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
)
"""
CREATE_SESSIONS_TABLE = """
CREATE TABLE IF NOT EXISTS sessions (
    session_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    expires_at REAL NOT NULL
)
"""


class SqliteDatabase:
    """SQLiteの接続とテーブル作成を担当する。理由: 接続を呼び出しごとに作り、スレッド間で共有しないため。"""

    def __init__(self, database_path: str) -> None:
        """database_path: DBファイルの場所"""

        self._database_path = database_path
        self._create_tables()

    def connect(self) -> sqlite3.Connection:
        """返り値: 新しい接続(呼び出し側が閉じる)。外部キー制約を有効にしてある"""

        connection = sqlite3.connect(self._database_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def open_transaction(self) -> Iterator[sqlite3.Connection]:
        """
        接続を開き、正常終了でコミット・例外でロールバックし、最後に必ず閉じる。
        理由: 「開く→トランザクション→閉じる」を各リポジトリに複製しないため。
        返り値: 使用中の接続(with で受け取る)
        """

        connection = self.connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _create_tables(self) -> None:
        """users と sessions がなければ作る。"""

        with self.open_transaction() as connection:
            connection.execute(CREATE_USERS_TABLE)
            connection.execute(CREATE_SESSIONS_TABLE)
