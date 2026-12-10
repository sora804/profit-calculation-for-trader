from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field

from app.domain.gmail_address_validator import GmailAddressValidator

MIN_PASSWORD_LENGTH = 10  # 総当たりに耐えるための最低限の長さ
MAX_PASSWORD_LENGTH = 128  # 巨大な入力でハッシュ計算が重くなるのを防ぐため


def normalize_gmail_address(email: str) -> str:
    """
    Gmailアドレスを正規化する。
    @param email: str 入力されたメール
    @return str 正規化したメール
    """

    # 検査と正規化(不正なら422)
    return GmailAddressValidator().normalize(email)


GmailAddress = Annotated[str, AfterValidator(normalize_gmail_address)]


class RegisterRequest(BaseModel):
    """新規登録リクエスト。"""

    email: GmailAddress
    password: Annotated[
        str, Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)
    ]


class LoginRequest(BaseModel):
    """ログインリクエスト。パスワードの長さ規則は示さない(登録時の規則を推測させないため)。"""

    email: GmailAddress
    password: Annotated[str, Field(min_length=1, max_length=MAX_PASSWORD_LENGTH)]


class UserResponse(BaseModel):
    """ログイン中ユーザーの公開情報。パスワードハッシュは含めない。"""

    id: int
    email: str
