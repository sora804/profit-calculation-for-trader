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
        """user_repository: ユーザー保存先 / password_hasher: ハッシュ器 / rate_limiter: 試行の制限器"""

        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._rate_limiter = rate_limiter

    def authenticate(self, email: str, password: str) -> User:
        """
        認証する。失敗が続くと一時拒否する。
        email: 正規化済みメール / password: 平文
        返り値: 認証できた User。違えば InvalidCredentialsError、拒否中は TooManyAttemptsError
        """

        self._rate_limiter.ensure_not_blocked(email)

        user = self._user_repository.find_by_email(email)
        # 存在しないメールもダミーのハッシュで検証し、応答時間を同じにする
        stored_hash = user.password_hash if user else self._password_hasher.dummy_hash
        password_matches = self._password_hasher.verify(password, stored_hash)

        if user is None or not password_matches:
            self._rate_limiter.record_failure(email)
            raise InvalidCredentialsError()

        self._rate_limiter.reset(email)
        return user
