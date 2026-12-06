class ExchangeRateUnavailableError(Exception):
    """為替レートを取得できない(外部API障害など)。HTTP 503 にする。"""


class UnsupportedCurrencyError(Exception):
    """為替APIが扱えない通貨コード。HTTP 422 にする。"""


class InvalidEmailError(ValueError):
    """Gmail以外、または形式が不正なメールアドレス。HTTP 422 にする(ValueErrorなのでpydanticが拾う)。"""


class DuplicateEmailError(Exception):
    """登録済みのメールアドレス。HTTP 409 にする。"""


class InvalidCredentialsError(Exception):
    """メールまたはパスワードが違う。どちらが違うかは区別しない。HTTP 401 にする。"""


class TooManyAttemptsError(Exception):
    """ログイン失敗が多すぎて一時的に拒否中。HTTP 429 にする。"""
