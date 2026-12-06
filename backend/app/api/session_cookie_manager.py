from fastapi import Request, Response

from app.api.cookie_settings import CookieSettings
from app.domain.session_store import SessionStore


class SessionCookieManager:
    """セッションの作成・削除と、Cookieへの出し入れをまとめる。"""

    def __init__(
        self, session_store: SessionStore, cookie_settings: CookieSettings
    ) -> None:
        self._session_store = session_store
        self._cookie_settings = cookie_settings

    def start_session(self, response: Response, user_id: int) -> None:
        """user_id: ログインしたユーザー / response: Set-Cookieを付ける応答"""
        session_id = self._session_store.create(user_id)
        settings = self._cookie_settings
        response.set_cookie(
            key=settings.name,
            value=session_id,
            max_age=settings.max_age_seconds,
            httponly=True,
            secure=settings.secure,
            samesite=settings.same_site,
        )

    def end_session(self, request: Request, response: Response) -> None:
        """request: Cookieを持つ要求 / response: Cookieを消す応答。Cookieが無くてもエラーにしない"""
        session_id = request.cookies.get(self._cookie_settings.name)
        if session_id:
            self._session_store.delete(session_id)
        response.delete_cookie(
            key=self._cookie_settings.name,
            httponly=True,
            secure=self._cookie_settings.secure,
            samesite=self._cookie_settings.same_site,
        )

    def read_user_id(self, request: Request) -> int | None:
        """request: Cookieを持つ要求 / 返り値: ログイン中のユーザーID。未ログインは None"""
        session_id = request.cookies.get(self._cookie_settings.name)
        if not session_id:
            return None
        return self._session_store.find_user_id(session_id)
