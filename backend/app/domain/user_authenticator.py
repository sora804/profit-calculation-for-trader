from app.domain.errors import InvalidCredentialsError
from app.domain.login_rate_limiter import LoginRateLimiter
from app.domain.password_hasher import PasswordHasher
from app.domain.user import User
from app.domain.user_repository import UserRepository


class UserAuthenticator:
    """メールとパスワードでユーザーを認証する。"""

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        rate_limiter: LoginRateLimiter,
    ) -> None:
        """
        初期化する。
        @param user_repository: UserRepository ユーザーの保存先
        @param password_hasher: PasswordHasher ハッシュ器
        @param rate_limiter: LoginRateLimiter ログイン試行の制限器
        """

        # 依存の保持
        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._rate_limiter = rate_limiter

    def authenticate(self, email: str, password: str) -> User:
        """
        メールとパスワードで認証する。
        @param email: str メールアドレス
        @param password: str 平文のパスワード
        @return User 認証したユーザー
        """

        # 失敗が続いていれば拒否
        self._rate_limiter.ensure_not_blocked(email)

        # ユーザーを探してパスワードを照合
        user = self._user_repository.find_by_email(email)
        # 存在しないメールもダミーのハッシュで検証し、応答時間を同じにする
        stored_hash = user.password_hash if user else self._password_hasher.dummy_hash
        password_matches = self._password_hasher.verify(password, stored_hash)

        # 失敗は記録して拒否
        if user is None or not password_matches:
            self._rate_limiter.record_failure(email)
            raise InvalidCredentialsError()

        # 成功なら失敗の記録を消す
        self._rate_limiter.reset(email)
        return user
