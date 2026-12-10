from dataclasses import dataclass

from app.api.app_settings import AppSettings
from app.domain.session_store import SESSION_TTL_SECONDS

DEFAULT_COOKIE_NAME = "session_id"


@dataclass(frozen=True)
class CookieSettings:
    """セッションCookieの属性。HttpOnlyは常に有効(JavaScriptから盗めないようにするため)。"""

    name: str
    max_age_seconds: int
    secure: bool
    same_site: str

    @staticmethod
    def from_app_settings(app_settings: AppSettings) -> "CookieSettings":
        """
        アプリ設定からCookie設定を作る。
        @param app_settings: AppSettings 環境変数から読んだ設定
        @return CookieSettings Cookieの設定
        """

        # Cookie設定の組み立て
        return CookieSettings(
            name=DEFAULT_COOKIE_NAME,
            max_age_seconds=SESSION_TTL_SECONDS,
            secure=app_settings.cookie_secure,
            same_site=app_settings.cookie_same_site,
        )
