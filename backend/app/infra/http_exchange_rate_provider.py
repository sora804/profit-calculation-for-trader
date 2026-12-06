from decimal import Decimal

import httpx

from app.domain.errors import ExchangeRateUnavailableError, UnsupportedCurrencyError

# 暫定: 無料・キー不要の open.er-api.com(docs「為替API 未選定」)。TWD/CNYの対応は取得時に確認すること。
DEFAULT_RATE_URL = "https://open.er-api.com/v6/latest/JPY"
REQUEST_TIMEOUT_SECONDS = 5.0


class HttpExchangeRateProvider:
    """HTTPの為替APIから、通貨1単位あたりの円を取得する。"""

    def __init__(self, client: httpx.Client, rate_url: str = DEFAULT_RATE_URL) -> None:
        self._client = client
        self._rate_url = rate_url

    def get_yen_per_unit(self, currency: str) -> Decimal:
        """
        通貨1単位あたりの円を返す。APIは「1円あたりの外貨」で返すため逆数にする。
        currency: 通貨コード / 返り値: 円(Decimal)
        """
        rates = self._fetch_rates_per_yen()
        rate_per_yen = rates.get(currency)
        if rate_per_yen is None or rate_per_yen <= 0:
            raise UnsupportedCurrencyError(currency)
        return Decimal(1) / rate_per_yen

    def _fetch_rates_per_yen(self) -> dict[str, Decimal]:
        """
        APIから「1円あたりの外貨」の表を取る。失敗は ExchangeRateUnavailableError にまとめる。
        返り値: 通貨コード→レート(Decimal。floatの誤差を避けるため文字列から変換)
        """
        try:
            response = self._client.get(self._rate_url, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            body = response.json(parse_float=Decimal)
            return dict(body["rates"])
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
            raise ExchangeRateUnavailableError(str(error)) from error
