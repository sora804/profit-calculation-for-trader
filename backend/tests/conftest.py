import os
import uuid
from decimal import Decimal

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import make_conninfo

from app.domain.errors import UnsupportedCurrencyError
from app.infra.postgres_database import PostgresDatabase

# 開発者の .env でテスト結果が変わらないよう、読み込みを止める(app.main の読み込み前に必要)
os.environ["PYTHON_DOTENV_DISABLED"] = "1"


class FakeExchangeRateProvider:
    """テスト用の為替。固定レートを返す。"""

    def __init__(self, yen_per_unit_by_currency: dict[str, Decimal]) -> None:
        self._rates = yen_per_unit_by_currency

    def get_yen_per_unit(self, currency: str) -> Decimal:
        if currency not in self._rates:
            raise UnsupportedCurrencyError(currency)
        return self._rates[currency]


@pytest.fixture
def database():
    """テストごとに空のスキーマを作り、終わったら消す。理由: テスト同士と開発データを混ぜないため。"""
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.fail(
            "環境変数 TEST_DATABASE_URL にテスト用PostgreSQLのURLを設定してください"
        )

    schema = sql.Identifier(f"test_{uuid.uuid4().hex}")
    with psycopg.connect(url, autocommit=True) as connection:
        connection.execute(sql.SQL("CREATE SCHEMA {}").format(schema))

    options = f"-c search_path={schema.as_string()}"
    yield PostgresDatabase(make_conninfo(url, options=options))

    with psycopg.connect(url, autocommit=True) as connection:
        connection.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(schema))
