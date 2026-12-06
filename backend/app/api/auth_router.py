from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.api.auth_schemas import LoginRequest, RegisterRequest, UserResponse
from app.api.dependencies import AuthServices, get_auth_services, get_current_user
from app.domain.errors import (
    DuplicateEmailError,
    InvalidCredentialsError,
    TooManyAttemptsError,
)
from app.domain.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


def build_user_response(user: User) -> UserResponse:
    """user: ユーザー / 返り値: 公開用(パスワードハッシュを除く)"""
    return UserResponse(id=user.id, email=user.email)


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(
    payload: RegisterRequest,
    response: Response,
    services: Annotated[AuthServices, Depends(get_auth_services)],
) -> UserResponse:
    """
    新規登録し、そのままログイン状態にする。
    payload: メールとパスワード / response: Cookieを付ける応答 / services: 認証の部品
    返り値: 登録したユーザー。登録済みなら409
    """
    try:
        user = services.registrar.register(payload.email, payload.password)
    except DuplicateEmailError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, "登録できませんでした") from error

    services.session_cookie_manager.start_session(response, user.id)
    return build_user_response(user)


@router.post("/login", response_model=UserResponse)
def login(
    payload: LoginRequest,
    response: Response,
    services: Annotated[AuthServices, Depends(get_auth_services)],
) -> UserResponse:
    """
    ログインしてセッションCookieを発行する。
    payload: メールとパスワード / response: Cookieを付ける応答 / services: 認証の部品
    返り値: ユーザー。違えば401(どちらが違うかは言わない)、失敗が多ければ429
    """
    try:
        user = services.authenticator.authenticate(payload.email, payload.password)
    except InvalidCredentialsError as error:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "メールアドレスまたはパスワードが違います"
        ) from error
    except TooManyAttemptsError as error:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "失敗が続いたため、しばらくしてから試してください",
        ) from error

    services.session_cookie_manager.start_session(response, user.id)
    return build_user_response(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    services: Annotated[AuthServices, Depends(get_auth_services)],
) -> None:
    """
    セッションを削除してCookieを消す。未ログインでもエラーにしない。
    request: Cookieを持つ要求 / response: Cookieを消す応答 / services: 認証の部品
    """
    services.session_cookie_manager.end_session(request, response)


@router.get("/me", response_model=UserResponse)
def read_current_user(user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    """user: ログイン中のユーザー(Depends) / 返り値: そのユーザー。未ログインは401"""
    return build_user_response(user)
