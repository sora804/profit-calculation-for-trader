import secrets

SESSION_ID_BYTES = 32  # 256bit。推測による乗っ取りを現実的に不可能にするため


class SessionIdGenerator:
    """推測できないセッションIDを作る。"""

    def generate(self) -> str:
        """返り値: 暗号論的乱数のURLセーフな文字列"""

        return secrets.token_urlsafe(SESSION_ID_BYTES)
