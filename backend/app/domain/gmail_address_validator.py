import re

from app.domain.errors import InvalidEmailError

GMAIL_PATTERN = re.compile(r"[a-z0-9._%+-]+@gmail\.com")
MAX_EMAIL_LENGTH = 254  # メールアドレスの規格上の最大長


class GmailAddressValidator:
    """Gmailアドレスだけを許可する(要件: Gmail以外は登録拒否)。"""

    def normalize(self, email: str) -> str:
        """
        前後の空白を除き小文字にして、Gmailか検査する。
        email: 入力されたメール / 返り値: 正規化したメール。不正なら InvalidEmailError
        """

        normalized = email.strip().lower()
        if len(normalized) > MAX_EMAIL_LENGTH:
            raise InvalidEmailError("メールアドレスが長すぎます")
        if not GMAIL_PATTERN.fullmatch(normalized):
            raise InvalidEmailError("Gmailアドレスのみ利用できます")
        return normalized
