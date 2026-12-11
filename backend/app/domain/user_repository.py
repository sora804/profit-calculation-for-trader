from typing import Protocol

from app.domain.user import User


class UserRepository(Protocol):
    """ユーザー保存の差し替え口。理由: DBの種類を変えても、テストでも、ロジックを変えないため。"""

    def add_user(self, email: str, password_hash: str) -> User:
        """
        ユーザーを保存する。
        @param email: str メールアドレス
        @param password_hash: str ハッシュ化したパスワード
        @return User 保存したユーザー
        """

        ...

    def find_by_email(self, email: str) -> User | None:
        """
        メールアドレスでユーザーを探す。
        @param email: str メールアドレス
        @return User | None ユーザー。無ければNone
        """

        ...

    def find_by_id(self, user_id: int) -> User | None:
        """
        IDでユーザーを探す。
        @param user_id: int ユーザーID
        @return User | None ユーザー。無ければNone
        """

        ...
