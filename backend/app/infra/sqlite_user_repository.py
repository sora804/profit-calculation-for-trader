import sqlite3

from app.domain.errors import DuplicateEmailError
from app.domain.user import User
from app.infra.sqlite_database import SqliteDatabase


class SqliteUserRepository:
    """ユーザーをSQLiteに保存する。UserRepository の実装。"""

    def __init__(self, database: SqliteDatabase) -> None:
        self._database = database

    def add(self, email: str, password_hash: str) -> User:
        """
        ユーザーを保存する。
        email: 正規化済みメール / password_hash: ハッシュ / 返り値: 保存した User。重複は DuplicateEmailError
        """
        connection = self._database.connect()
        try:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                    (email, password_hash),
                )
        except sqlite3.IntegrityError as error:
            raise DuplicateEmailError(email) from error
        finally:
            connection.close()
        return User(id=cursor.lastrowid, email=email, password_hash=password_hash)

    def find_by_email(self, email: str) -> User | None:
        """email: 正規化済みメール / 返り値: 該当ユーザー。無ければ None"""
        return self._find_one(
            "SELECT id, email, password_hash FROM users WHERE email = ?", email
        )

    def find_by_id(self, user_id: int) -> User | None:
        """user_id: ユーザーID / 返り値: 該当ユーザー。無ければ None"""
        return self._find_one(
            "SELECT id, email, password_hash FROM users WHERE id = ?", user_id
        )

    def _find_one(self, query: str, parameter: str | int) -> User | None:
        """query: 1件を引くSQL / parameter: 条件値 / 返り値: User または None"""
        connection = self._database.connect()
        try:
            row = connection.execute(query, (parameter,)).fetchone()
        finally:
            connection.close()
        return User(*row) if row else None
