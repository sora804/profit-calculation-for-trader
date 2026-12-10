import re

from app.domain.errors import InvalidEmailError

GMAIL_PATTERN = re.compile(r"[a-z0-9._%+-]+@gmail\.com")
MAX_EMAIL_LENGTH = 254  # メールアドレスの規格上の最大長


class GmailAddressValidator:
    """Gmailアドレスだけを許可する(要件: Gmail以外は登録拒否)。"""

    def normalize(self, email: str) -> str:
        """
        Gmailアドレスを検査して整える。
        @param email: str 入力されたメール
        @return str 小文字で前後の空白がないメール
        """

        # 表記をそろえる
        normalized = email.strip().lower()

        # 長さと形式の検査
        if len(normalized) > MAX_EMAIL_LENGTH:
            raise InvalidEmailError("メールアドレスが長すぎます")
        if not GMAIL_PATTERN.fullmatch(normalized):
            raise InvalidEmailError("Gmailアドレスのみ利用できます")
        return normalized
