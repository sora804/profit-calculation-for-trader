from dataclasses import dataclass

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.domain.errors import (
    DuplicateEmailError,
    ExchangeRateUnavailableError,
    InvalidCredentialsError,
    TooManyAttemptsError,
    UnsupportedCurrencyError,
)


@dataclass(frozen=True)
class ErrorResponseRule:
    """ドメインの例外をHTTP応答にする規則。"""

    status_code: int
    message: str
    append_error_text: bool = False  # True なら例外の文字列を message の後ろに付ける


ERROR_RESPONSE_RULES: dict[type[Exception], ErrorResponseRule] = {
    UnsupportedCurrencyError: ErrorResponseRule(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "対応していない通貨です",
        append_error_text=True,
    ),
    ExchangeRateUnavailableError: ErrorResponseRule(
        status.HTTP_503_SERVICE_UNAVAILABLE, "為替レートを取得できませんでした"
    ),
    DuplicateEmailError: ErrorResponseRule(
        status.HTTP_409_CONFLICT, "登録できませんでした"
    ),
    InvalidCredentialsError: ErrorResponseRule(
        status.HTTP_401_UNAUTHORIZED, "メールアドレスまたはパスワードが違います"
    ),
    TooManyAttemptsError: ErrorResponseRule(
        status.HTTP_429_TOO_MANY_REQUESTS,
        "失敗が続いたため、しばらくしてから試してください",
    ),
}


def build_error_detail(rule: ErrorResponseRule, error: Exception) -> str:
    """rule: 応答の規則 / error: 起きた例外 / 返り値: 応答の detail に入れる文"""

    if rule.append_error_text:
        return f"{rule.message}: {error}"
    return rule.message


def build_error_handler(rule: ErrorResponseRule):
    """rule: 応答の規則 / 返り値: 例外をJSON応答にするハンドラ(FastAPIの形式 {"detail": ...} に合わせる)"""

    async def handle_error(request: Request, error: Exception) -> JSONResponse:
        """request: 要求 / error: 起きた例外 / 返り値: 規則どおりのJSON応答"""

        return JSONResponse(
            status_code=rule.status_code,
            content={"detail": build_error_detail(rule, error)},
        )

    return handle_error


def register_error_handlers(app: FastAPI) -> None:
    """
    ドメイン例外をHTTP応答に変える規則をアプリへ登録する。
    理由: 例外→HTTPの変換を各エンドポイントに書かず、1か所で管理するため。
    app: 登録先のFastAPI
    """

    for error_type, rule in ERROR_RESPONSE_RULES.items():
        app.add_exception_handler(error_type, build_error_handler(rule))
