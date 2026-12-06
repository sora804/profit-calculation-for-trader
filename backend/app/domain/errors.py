class ExchangeRateUnavailableError(Exception):
    """為替レートを取得できない(外部API障害など)。HTTP 503 にする。"""


class UnsupportedCurrencyError(Exception):
    """為替APIが扱えない通貨コード。HTTP 422 にする。"""
