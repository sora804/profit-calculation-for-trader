from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from app.api.auth_schemas import LoginRequest, RegisterRequest, UserResponse
from app.api.dependencies import AuthServices, get_auth_services, get_current_user
from app.domain.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


def build_user_response(user: User) -> UserResponse:
    """
    公開してよいユーザー情報を作る。
    @param user: User ユーザー
    @return UserResponse パスワードハッシュを除いた情報
    """

    # 公開する項目だけを詰める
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
    新規登録して、そのままログインする。
    @param payload: RegisterRequest メールとパスワード
    @param response: Response Cookieを付ける応答
    @param services: AuthServices 認証の部品
    @return UserResponse 登録したユーザー
    """

    # 登録(登録済みなら409)
    user = services.registrar.register(payload.email, payload.password)

    # ログイン状態にして返す
    services.session_cookie_manager.start_session(response, user.id)
    return build_user_response(user)


@router.post("/login", response_model=UserResponse)
def login(
    payload: LoginRequest,
    response: Response,
    services: Annotated[AuthServices, Depends(get_auth_services)],
) -> UserResponse:
    """
    ログインする。
    @param payload: LoginRequest メールとパスワード
    @param response: Response Cookieを付ける応答
    @param services: AuthServices 認証の部品
    @return UserResponse ログインしたユーザー
    """

    # 認証(違えば401でどちらが違うかは言わない。失敗が多ければ429)
    user = services.authenticator.authenticate(payload.email, payload.password)

    # セッションを開始して返す
    services.session_cookie_manager.start_session(response, user.id)
    return build_user_response(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    services: Annotated[AuthServices, Depends(get_auth_services)],
) -> None:
    """
    ログアウトする。
    @param request: Request Cookieを持つ要求
    @param response: Response Cookieを消す応答
    @param services: AuthServices 認証の部品
    """

    # セッションの終了(未ログインでもエラーにしない)
    services.session_cookie_manager.end_session(request, response)


@router.get("/me", response_model=UserResponse)
def read_current_user(user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    """
    ログイン中のユーザーを返す。
    @param user: User ログイン中のユーザー
    @return UserResponse そのユーザー
    """

    # 公開用の形で返す(未ログインは依存の解決で401)
    return build_user_response(user)
