from typing import Any

from fastapi import Request, Response

from app.api.cookie_settings import CookieSettings
from app.domain.session_store import SessionStore


class SessionCookieManager:
    """セッションの作成・削除と、Cookieへの出し入れをまとめる。"""

    def __init__(
        self, session_store: SessionStore, cookie_settings: CookieSettings
    ) -> None:
        """
        初期化する。
        @param session_store: SessionStore セッションの保存先
        @param cookie_settings: CookieSettings Cookieの設定
        """

        # 依存の保持
        self._session_store = session_store
        self._cookie_settings = cookie_settings

    def start_session(self, response: Response, user_id: int) -> None:
        """
        セッションを開始する。
        @param response: Response Cookieを付ける応答
        @param user_id: int ログインしたユーザーのID
        """

        # セッションの作成
        session_id = self._session_store.create(user_id)

        # Cookieの発行
        response.set_cookie(
            key=self._cookie_settings.name,
            value=session_id,
            max_age=self._cookie_settings.max_age_seconds,
            **self._build_security_attributes(),
        )

    def end_session(self, request: Request, response: Response) -> None:
        """
        セッションを終了する。
        @param request: Request Cookieを持つ要求
        @param response: Response Cookieを消す応答
        """

        # サーバー側のセッション削除
        session_id = self._read_session_id(request)
        if session_id:
            self._session_store.delete(session_id)

        # ブラウザ側のCookie削除
        response.delete_cookie(
            key=self._cookie_settings.name, **self._build_security_attributes()
        )

    def read_user_id(self, request: Request) -> int | None:
        """
        ログイン中のユーザーIDを返す。
        @param request: Request Cookieを持つ要求
        @return int | None ユーザーID。未ログインはNone
        """

        # CookieからセッションIDを取り出す
        session_id = self._read_session_id(request)
        if not session_id:
            return None

        # 保存先からユーザーを特定
        return self._session_store.find_user_id(session_id)

    def _read_session_id(self, request: Request) -> str | None:
        """
        CookieのセッションIDを読む。
        @param request: Request Cookieを持つ要求
        @return str | None セッションID。無ければNone
        """

        # Cookieの読み取り
        return request.cookies.get(self._cookie_settings.name)

    def _build_security_attributes(self) -> dict[str, Any]:
        """
        Cookieの安全に関する属性を作る。
        @return dict[str, Any] Cookieの属性
        """

        # 属性が違うとCookieが消えないことがあるため、設定時と削除時で共通にする
        return {
            "httponly": True,
            "secure": self._cookie_settings.secure,
            "samesite": self._cookie_settings.same_site,
        }
