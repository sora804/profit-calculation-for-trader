from decimal import Decimal

import httpx

from app.domain.errors import ExchangeRateUnavailableError, UnsupportedCurrencyError

# 暫定: 無料・キー不要の open.er-api.com(docs「為替API 未選定」)。TWD/CNYの対応は取得時に確認すること。
DEFAULT_RATE_URL = "https://open.er-api.com/v6/latest/JPY"
REQUEST_TIMEOUT_SECONDS = 5.0
ONE_YEN = Decimal(1)


class HttpExchangeRateProvider:
    """HTTPの為替APIから、通貨1単位あたりの円を取得する。"""

    def __init__(self, client: httpx.Client, rate_url: str = DEFAULT_RATE_URL) -> None:
        """client: HTTPクライアント / rate_url: 為替APIのURL"""

        self._client = client
        self._rate_url = rate_url

    def get_yen_per_unit(self, currency: str) -> Decimal:
        """
        通貨1単位あたりの円を返す。APIは「1円あたりの外貨」で返すため逆数にする。
        currency: 通貨コード / 返り値: 円(Decimal)
        """

        rates = self._fetch_rates_per_yen()
        raw_rate = rates.get(currency)
        if raw_rate is None:
            raise UnsupportedCurrencyError(currency)

        # 外部APIの値を信用しすぎない(NaN・無限大・数値以外は取得失敗として扱う)
        rate_per_yen = self._parse_rate(raw_rate)
        if rate_per_yen <= 0:
            raise UnsupportedCurrencyError(currency)
        return ONE_YEN / rate_per_yen

    def _parse_rate(self, raw_rate: object) -> Decimal:
        """
        raw_rate: APIが返したレートの値 / 返り値: 有限のDecimal
        数値でない・NaN・無限大は ExchangeRateUnavailableError
        """

        # 数値かを確認(条件を変数に入れると型チェッカーが型を絞れないため、ifに直接書く)
        # boolはintの派生型なので個別に除外
        if isinstance(raw_rate, bool) or not isinstance(
            raw_rate, (int, float, Decimal)
        ):
            raise ExchangeRateUnavailableError(
                f"レートが数値ではありません: {raw_rate!r}"
            )
        rate = Decimal(raw_rate)
        if not rate.is_finite():
            raise ExchangeRateUnavailableError(
                f"レートが有限ではありません: {raw_rate!r}"
            )
        return rate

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
