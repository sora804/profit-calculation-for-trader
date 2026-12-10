from typing import Any

from fastapi import Request, Response

from app.api.cookie_settings import CookieSettings
from app.domain.session_store import SessionStore


class SessionCookieManager:
    """セッションの作成・削除と、Cookieへの出し入れをまとめる。"""

    def __init__(
        self, session_store: SessionStore, cookie_settings: CookieSettings
    ) -> None:
        """session_store: セッション保存先 / cookie_settings: Cookie属性"""

        self._session_store = session_store
        self._cookie_settings = cookie_settings

    def start_session(self, response: Response, user_id: int) -> None:
        """user_id: ログインしたユーザー / response: Set-Cookieを付ける応答"""

        session_id = self._session_store.create(user_id)
        response.set_cookie(
            key=self._cookie_settings.name,
            value=session_id,
            max_age=self._cookie_settings.max_age_seconds,
            **self._build_security_attributes(),
        )

    def end_session(self, request: Request, response: Response) -> None:
        """request: Cookieを持つ要求 / response: Cookieを消す応答。Cookieが無くてもエラーにしない"""

        # サーバー側のセッション削除
        session_id = self._read_session_id(request)
        if session_id:
            self._session_store.delete(session_id)

        # ブラウザ側のCookie削除
        response.delete_cookie(
            key=self._cookie_settings.name, **self._build_security_attributes()
        )

    def read_user_id(self, request: Request) -> int | None:
        """request: Cookieを持つ要求 / 返り値: ログイン中のユーザーID。未ログインは None"""

        session_id = self._read_session_id(request)
        if not session_id:
            return None
        return self._session_store.find_user_id(session_id)

    def _read_session_id(self, request: Request) -> str | None:
        """request: Cookieを持つ要求 / 返り値: Cookieのセッションid。無ければ None"""

        return request.cookies.get(self._cookie_settings.name)

    def _build_security_attributes(self) -> dict[str, Any]:
        """
        返り値: 設定時と削除時で同じにすべきCookie属性。
        理由: 属性が違うと、ブラウザが削除の指示を別のCookieとみなして消さないことがあるため。
        """

        return {
            "httponly": True,
            "secure": self._cookie_settings.secure,
            "samesite": self._cookie_settings.same_site,
        }
