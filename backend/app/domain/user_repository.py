from typing import Protocol

from app.domain.user import User


class UserRepository(Protocol):
    """ユーザー保存の差し替え口。理由: DBの種類を変えても、テストでも、ロジックを変えないため。"""

    def add(self, email: str, password_hash: str) -> User:
        """
        ユーザーを保存する。
        email: 正規化済みメール / password_hash: ハッシュ済みパスワード
        返り値: 保存した User。登録済みなら DuplicateEmailError
        """

        ...

    def find_by_email(self, email: str) -> User | None:
        """email: 正規化済みメール / 返り値: 該当ユーザー。無ければ None"""

        ...

    def find_by_id(self, user_id: int) -> User | None:
        """user_id: ユーザーID / 返り値: 該当ユーザー。無ければ None"""

        ...
