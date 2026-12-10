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
    """
    エラー応答の文を作る。
    @param rule: ErrorResponseRule 応答の規則
    @param error: Exception 起きた例外
    @return str 応答のdetailに入れる文
    """

    # 規則に応じて例外の内容を付ける
    if rule.append_error_text:
        return f"{rule.message}: {error}"
    return rule.message


def build_error_handler(rule: ErrorResponseRule):
    """
    例外を応答に変えるハンドラを作る。
    @param rule: ErrorResponseRule 応答の規則
    @return Callable 例外ハンドラ
    """

    async def handle_error(request: Request, error: Exception) -> JSONResponse:
        """
        例外をJSON応答にする。
        @param request: Request 要求
        @param error: Exception 起きた例外
        @return JSONResponse エラー応答
        """

        # FastAPIの形式 {"detail": ...} に合わせて返す
        return JSONResponse(
            status_code=rule.status_code,
            content={"detail": build_error_detail(rule, error)},
        )

    return handle_error


def register_error_handlers(app: FastAPI) -> None:
    """
    例外の変換規則をアプリに登録する。
    @param app: FastAPI 登録先のアプリ
    """

    # 例外からHTTPへの変換を1か所で管理するため、まとめて登録する
    for error_type, rule in ERROR_RESPONSE_RULES.items():
        app.add_exception_handler(error_type, build_error_handler(rule))
