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
        """
        初期化する。
        @param database_path: str DBファイルの場所
        """

        # 場所を保持してテーブルを用意
        self._database_path = database_path
        self._create_tables()

    def connect(self) -> sqlite3.Connection:
        """
        DBに接続する。
        @return sqlite3.Connection 新しい接続
        """

        # 外部キー制約を有効にして接続(閉じるのは呼び出し側)
        connection = sqlite3.connect(self._database_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def open_transaction(self) -> Iterator[sqlite3.Connection]:
        """
        トランザクションを開く。
        @return Iterator[sqlite3.Connection] 使用中の接続
        """

        # 成功でコミット、例外でロールバックし、必ず閉じる(各リポジトリに同じ処理を書かないため)
        connection = self.connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _create_tables(self) -> None:
        """
        テーブルがなければ作る。
        """

        # usersとsessionsの作成
        with self.open_transaction() as connection:
            connection.execute(CREATE_USERS_TABLE)
            connection.execute(CREATE_SESSIONS_TABLE)
