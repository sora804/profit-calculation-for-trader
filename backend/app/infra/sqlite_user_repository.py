import sqlite3

from app.domain.errors import DuplicateEmailError
from app.domain.user import User
from app.infra.sqlite_database import SqliteDatabase


class SqliteUserRepository:
    """ユーザーをSQLiteに保存する。UserRepository の実装。"""

    def __init__(self, database: SqliteDatabase) -> None:
        """
        初期化する。
        @param database: SqliteDatabase データベース
        """

        # 依存の保持
        self._database = database

    def add(self, email: str, password_hash: str) -> User:
        """
        ユーザーを保存する。
        @param email: str メールアドレス
        @param password_hash: str ハッシュ化したパスワード
        @return User 保存したユーザー
        """

        # 追加(メールが重複すれば例外)
        try:
            with self._database.open_transaction() as connection:
                (user_id,) = connection.execute(
                    "INSERT INTO users (email, password_hash) VALUES (?, ?) RETURNING id",
                    (email, password_hash),
                ).fetchone()
        except sqlite3.IntegrityError as error:
            raise DuplicateEmailError(email) from error

        # 保存した内容を返す
        return User(id=user_id, email=email, password_hash=password_hash)

    def find_by_email(self, email: str) -> User | None:
        """
        メールアドレスでユーザーを探す。
        @param email: str メールアドレス
        @return User | None ユーザー。無ければNone
        """

        # メールを条件に検索
        return self._find_one(
            "SELECT id, email, password_hash FROM users WHERE email = ?", email
        )

    def find_by_id(self, user_id: int) -> User | None:
        """
        IDでユーザーを探す。
        @param user_id: int ユーザーID
        @return User | None ユーザー。無ければNone
        """

        # IDを条件に検索
        return self._find_one(
            "SELECT id, email, password_hash FROM users WHERE id = ?", user_id
        )

    def _find_one(self, query: str, parameter: str | int) -> User | None:
        """
        条件に合うユーザーを1件探す。
        @param query: str 検索するSQL
        @param parameter: str | int 条件の値
        @return User | None ユーザー。無ければNone
        """

        # 検索の実行
        with self._database.open_transaction() as connection:
            row = connection.execute(query, (parameter,)).fetchone()

        # 見つかればUserに変換
        return User(*row) if row else None
