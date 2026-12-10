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
        """
        初期化する。
        @param client: httpx.Client HTTPクライアント
        @param rate_url: str 為替APIのURL
        """

        # 依存の保持
        self._client = client
        self._rate_url = rate_url

    def get_yen_per_unit(self, currency: str) -> Decimal:
        """
        通貨1単位が何円かを返す。
        @param currency: str 通貨コード
        @return Decimal 円
        """

        # レートを取得(無い通貨は例外)
        rates = self._fetch_rates_per_yen()
        raw_rate = rates.get(currency)
        if raw_rate is None:
            raise UnsupportedCurrencyError(currency)

        # 外部APIの値を信用しすぎない(NaN・無限大・数値以外は取得失敗として扱う)
        rate_per_yen = self._parse_rate(raw_rate)
        if rate_per_yen <= 0:
            raise UnsupportedCurrencyError(currency)

        # APIは「1円あたりの外貨」を返すため逆数にする
        return ONE_YEN / rate_per_yen

    def _parse_rate(self, raw_rate: object) -> Decimal:
        """
        APIのレートを数値に変換する。
        @param raw_rate: object APIが返した値
        @return Decimal 変換したレート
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
        APIから為替レートの表を取得する。
        @return dict[str, Decimal] 通貨コードごとの1円あたりの外貨
        """

        # floatの誤差を避けてDecimalで読み、失敗は1つの例外にまとめる
        try:
            response = self._client.get(self._rate_url, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            body = response.json(parse_float=Decimal)
            return dict(body["rates"])
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
            raise ExchangeRateUnavailableError(str(error)) from error
