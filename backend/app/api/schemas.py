from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, field_validator

from app.domain.trade_block import TradeBlock

# 対応国(docs-JA/definingRequirements.md)。フロントの lib/countries.ts と同じ並び
SUPPORTED_COUNTRIES = frozenset(
    {
        "アメリカ",
        "日本",
        "イギリス",
        "オーストラリア",
        "中国",
        "台湾",
        "タイ",
        "ベトナム",
        "インドネシア",
        "マレーシア",
        "シンガポール",
        "フィリピン",
        "ドイツ",
        "フランス",
        "イタリア",
        "スペイン",
    }
)
CURRENCY_CODE_LENGTH = 3
MAX_AMOUNT_DIGITS = 18  # 桁あふれによる計算の異常を防ぐため
AMOUNT_DECIMAL_PLACES = 4  # 為替換算後の端数を円に丸める前に保つ精度
MAX_TEXT_LENGTH = 100

PositiveAmount = Annotated[
    Decimal,
    Field(gt=0, max_digits=MAX_AMOUNT_DIGITS, decimal_places=AMOUNT_DECIMAL_PLACES),
]
NonNegativeAmount = Annotated[
    Decimal,
    Field(ge=0, max_digits=MAX_AMOUNT_DIGITS, decimal_places=AMOUNT_DECIMAL_PLACES),
]
ShortText = Annotated[str, Field(min_length=1, max_length=MAX_TEXT_LENGTH)]


class TradeBlockSchema(BaseModel):
    """APIで受け取る仕入れ・販売の共通項目。"""

    country: str
    currency: Annotated[
        str, Field(min_length=CURRENCY_CODE_LENGTH, max_length=CURRENCY_CODE_LENGTH)
    ]
    platform: ShortText
    payment_method: ShortText
    unit_price: PositiveAmount
    quantity: PositiveAmount
    shipping_fee: NonNegativeAmount

    @field_validator("country")
    @classmethod
    def reject_unsupported_country(cls, country: str) -> str:
        """未対応の国を拒否する。country: 国名 / 返り値: そのままの国名"""

        if country not in SUPPORTED_COUNTRIES:
            raise ValueError("対応していない国です")
        return country

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, currency: str) -> str:
        """通貨コードを大文字にそろえる。currency: 通貨コード / 返り値: 大文字のコード"""

        return currency.upper()

    def to_trade_block(self) -> TradeBlock:
        """ドメインの TradeBlock に変換する。"""

        return TradeBlock(
            country=self.country,
            currency=self.currency,
            platform=self.platform,
            payment_method=self.payment_method,
            unit_price=self.unit_price,
            quantity=self.quantity,
            shipping_fee=self.shipping_fee,
        )


class ProfitRequest(BaseModel):
    """利益計算リクエスト。"""

    product_name: ShortText
    purchase: TradeBlockSchema
    sale: TradeBlockSchema


class ProfitResponse(BaseModel):
    """利益計算の結果(円。Decimalは文字列でJSONに出る)。"""

    profit_yen: Decimal
    sales_yen: Decimal
    purchase_yen: Decimal
    expense_yen: Decimal
    sale_country: str
