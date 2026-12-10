from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated

import httpx
from fastapi import Depends, HTTPException, Request, status

from app.api.app_settings import AppSettings
from app.api.cookie_settings import CookieSettings
from app.api.session_cookie_manager import SessionCookieManager
from app.domain.currency_converter import CurrencyConverter
from app.domain.exchange_rate import ExchangeRateProvider
from app.domain.expense_calculator import ExpenseCalculator
from app.domain.login_rate_limiter import LoginRateLimiter
from app.domain.password_hasher import PasswordHasher
from app.domain.profit_calculator import ProfitCalculator
from app.domain.session_id_generator import SessionIdGenerator
from app.domain.user import User
from app.domain.user_authenticator import UserAuthenticator
from app.domain.user_registrar import UserRegistrar
from app.domain.user_repository import UserRepository
from app.infra.cached_exchange_rate_provider import CachedExchangeRateProvider
from app.infra.http_exchange_rate_provider import HttpExchangeRateProvider
from app.infra.sqlite_database import SqliteDatabase
from app.infra.sqlite_session_store import SqliteSessionStore
from app.infra.sqlite_user_repository import SqliteUserRepository


@lru_cache
def get_exchange_rate_provider() -> ExchangeRateProvider:
    """
    為替レートの取得元を返す。
    @return ExchangeRateProvider キャッシュ付きの取得元
    """

    # キャッシュを共有するためプロセス内で1つにする(テストでは差し替える)
    return CachedExchangeRateProvider(HttpExchangeRateProvider(httpx.Client()))


def get_profit_calculator(
    provider: Annotated[ExchangeRateProvider, Depends(get_exchange_rate_provider)],
) -> ProfitCalculator:
    """
    利益計算器を組み立てる。
    @param provider: ExchangeRateProvider 為替レートの取得元
    @return ProfitCalculator 利益計算器
    """

    # 部品を渡して組み立てる
    return ProfitCalculator(CurrencyConverter(provider), ExpenseCalculator())


@lru_cache
def get_database() -> SqliteDatabase:
    """
    データベースを返す。
    @return SqliteDatabase データベース
    """

    # 環境変数 DATABASE_PATH の場所を使う(テストでは差し替える)
    return SqliteDatabase(AppSettings.from_environment().database_path)


@lru_cache
def get_login_rate_limiter() -> LoginRateLimiter:
    """
    ログイン試行の制限器を返す。
    @return LoginRateLimiter 制限器
    """

    # 失敗回数を共有するためプロセス内で1つにする
    return LoginRateLimiter()


@lru_cache
def get_password_hasher() -> PasswordHasher:
    """
    パスワードのハッシュ器を返す。
    @return PasswordHasher ハッシュ器
    """

    # リクエストごとにscryptが走らないようプロセス内で1つにする
    # ダミーハッシュは先に作り、初回の遅れが応答時間の差にならないようにする
    password_hasher = PasswordHasher()
    _ = password_hasher.dummy_hash  # 先に計算してキャッシュさせる
    return password_hasher


@dataclass(frozen=True)
class AuthServices:
    """認証まわりの部品の束。理由: エンドポイントの引数を3つ以内に保つため。"""

    registrar: UserRegistrar
    authenticator: UserAuthenticator
    session_cookie_manager: SessionCookieManager
    user_repository: UserRepository


def get_auth_services(
    database: Annotated[SqliteDatabase, Depends(get_database)],
    rate_limiter: Annotated[LoginRateLimiter, Depends(get_login_rate_limiter)],
    password_hasher: Annotated[PasswordHasher, Depends(get_password_hasher)],
) -> AuthServices:
    """
    認証の部品を組み立てる。
    @param database: SqliteDatabase データベース
    @param rate_limiter: LoginRateLimiter ログイン試行の制限器
    @param password_hasher: PasswordHasher ハッシュ器
    @return AuthServices 認証の部品
    """

    # 保存先の部品
    user_repository = SqliteUserRepository(database)
    session_store = SqliteSessionStore(database, SessionIdGenerator())

    # 認証の部品を束ねる
    return AuthServices(
        registrar=UserRegistrar(user_repository, password_hasher),
        authenticator=UserAuthenticator(user_repository, password_hasher, rate_limiter),
        session_cookie_manager=SessionCookieManager(
            session_store,
            CookieSettings.from_app_settings(AppSettings.from_environment()),
        ),
        user_repository=user_repository,
    )


def get_current_user(
    request: Request,
    services: Annotated[AuthServices, Depends(get_auth_services)],
) -> User:
    """
    ログイン中のユーザーを返す。
    @param request: Request Cookieを持つ要求
    @param services: AuthServices 認証の部品
    @return User ログイン中のユーザー
    """

    # Cookieからユーザーを特定
    user_id = services.session_cookie_manager.read_user_id(request)
    user = services.user_repository.find_by_id(user_id) if user_id else None

    # 未ログインは拒否
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "ログインしてください")
    return user
