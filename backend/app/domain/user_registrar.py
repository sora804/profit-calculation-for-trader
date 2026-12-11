from app.domain.password_hasher import PasswordHasher
from app.domain.user import User
from app.domain.user_repository import UserRepository


class UserRegistrar:
    """新規ユーザーを登録する。"""

    def __init__(
        self, user_repository: UserRepository, password_hasher: PasswordHasher
    ) -> None:
        """
        初期化する。
        @param user_repository: UserRepository ユーザーの保存先
        @param password_hasher: PasswordHasher ハッシュ器
        """

        # 依存の保持
        self._user_repository = user_repository
        self._password_hasher = password_hasher

    def register(self, email: str, password: str) -> User:
        """
        ユーザーを登録する。
        @param email: str メールアドレス
        @param password: str 平文のパスワード
        @return User 登録したユーザー
        """

        # ハッシュ化して保存(登録済みなら例外)
        password_hash = self._password_hasher.hash(password)
        return self._user_repository.add_user(email, password_hash)
