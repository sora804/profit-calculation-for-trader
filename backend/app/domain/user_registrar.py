from app.domain.password_hasher import PasswordHasher
from app.domain.user import User
from app.domain.user_repository import UserRepository


class UserRegistrar:
    """新規ユーザーを登録する。"""

    def __init__(
        self, user_repository: UserRepository, password_hasher: PasswordHasher
    ) -> None:
        """user_repository: ユーザー保存先 / password_hasher: ハッシュ器"""

        self._user_repository = user_repository
        self._password_hasher = password_hasher

    def register(self, email: str, password: str) -> User:
        """
        パスワードをハッシュ化して保存する。
        email: 正規化済みメール / password: 平文
        返り値: 登録した User。登録済みなら DuplicateEmailError
        """

        password_hash = self._password_hasher.hash(password)
        return self._user_repository.add(email, password_hash)
