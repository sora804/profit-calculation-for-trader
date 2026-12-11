import os
from dataclasses import dataclass, field

DEFAULT_ALLOWED_ORIGINS = "http://localhost:3000"
DEFAULT_SAME_SITE = "lax"  # 他サイトからのPOSTにCookieを付けず、CSRFを防ぐため
TRUE_TEXT = "true"
ORIGIN_SEPARATOR = ","
WILDCARD_ORIGIN = "*"
"""
todos:7-9行目は削除かも
"""


@dataclass(frozen=True)
class AppSettings:
    """環境変数から読む設定。理由: 環境変数の読み取りをここ1か所にまとめ、名前と既定値を散らさないため。"""

    database_url: str = field(repr=False)  # パスワードを含むためログに出さない
    allowed_origins: list[str]
    cookie_secure: bool
    cookie_same_site: str

    @staticmethod
    def _read_allowed_origins() -> list[str]:
        """
        通信を許可するオリジンの一覧を読む。
        @return list[str] 許可するオリジン
        """

        # カンマ区切りを分解
        raw_origins = os.environ.get("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS)
        allowed_origins = [
            origin.strip()
            for origin in raw_origins.split(ORIGIN_SEPARATOR)
            if origin.strip()
        ]

        # Cookie付きの通信を全サイトに許すと、他サイトから操作されるため拒否する
        if WILDCARD_ORIGIN in allowed_origins:
            raise ValueError("ALLOWED_ORIGINS に * は指定できません(Cookie認証のため)")
        return allowed_origins

    @staticmethod
    def from_environment() -> "AppSettings":
        """
        環境変数から設定を作る。
        @return AppSettings 読み込んだ設定
        """

        # DATABASE_URL(秘密のため既定値なし) / ALLOWED_ORIGINS(カンマ区切り) / SESSION_COOKIE_SAMESITE を読む
        # SESSION_COOKIE_SECURE はローカルのhttp用に既定 false。本番では必ず true
        return AppSettings(
            database_url=os.environ.get("DATABASE_URL", ""),
            allowed_origins=AppSettings._read_allowed_origins(),
            cookie_secure=os.environ.get("SESSION_COOKIE_SECURE", "").lower()
            == TRUE_TEXT,
            cookie_same_site=os.environ.get(
                "SESSION_COOKIE_SAMESITE", DEFAULT_SAME_SITE
            ),
        )
