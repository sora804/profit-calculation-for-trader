import os
from dataclasses import dataclass

from app.domain.session_store import SESSION_TTL_SECONDS

DEFAULT_COOKIE_NAME = "session_id"
DEFAULT_SAME_SITE = "lax"  # 他サイトからのPOSTにCookieを付けず、CSRFを防ぐため
TRUE_TEXT = "true"


@dataclass(frozen=True)
class CookieSettings:
    """セッションCookieの属性。HttpOnlyは常に有効(JavaScriptから盗めないようにするため)。"""

    name: str
    max_age_seconds: int
    secure: bool
    same_site: str

    @staticmethod
    def from_environment() -> "CookieSettings":
        """
        環境変数から作る。SESSION_COOKIE_SECURE=true でHTTPS限定、SESSION_COOKIE_SAMESITE で上書き。
        既定は secure=False(ローカルのhttpで動かすため)。本番(HTTPS)では必ず true にする。
        """
        return CookieSettings(
            name=DEFAULT_COOKIE_NAME,
            max_age_seconds=SESSION_TTL_SECONDS,
            secure=os.environ.get("SESSION_COOKIE_SECURE", "").lower() == TRUE_TEXT,
            same_site=os.environ.get("SESSION_COOKIE_SAMESITE", DEFAULT_SAME_SITE),
        )
