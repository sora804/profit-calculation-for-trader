import secrets

SESSION_ID_BYTES = 32  # 256bit。推測による乗っ取りを現実的に不可能にするため


class SessionIdGenerator:
    """推測できないセッションIDを作る。"""

    def generate(self) -> str:
        """
        推測できないセッションIDを作る。
        @return str セッションID
        """

        # 暗号用の乱数で生成
        return secrets.token_urlsafe(SESSION_ID_BYTES)
