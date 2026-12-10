import hashlib
import hmac
import secrets
from functools import cached_property

SCRYPT_COST = 2**14  # メモリと時間のコスト。総当たりを遅くするため
SCRYPT_BLOCK_SIZE = 8
SCRYPT_PARALLELISM = 1
SALT_BYTES = 16
HASH_BYTES = 32
SCHEME_NAME = "scrypt"
SEPARATOR = "$"
HASH_PART_COUNT = 3  # 方式名・ソルト・ハッシュ
DUMMY_PASSWORD = "dummy-password-for-timing"


class PasswordHasher:
    """パスワードをscryptでハッシュ化・検証する。理由: 標準ライブラリだけで、遅いハッシュが使えるため。"""

    @cached_property
    def dummy_hash(self) -> str:
        """
        照合用のダミーハッシュを返す。
        @return str ダミーハッシュ
        """

        # 存在しないメールでも検証して、応答時間でメールの有無が分からないようにする
        return self.hash(DUMMY_PASSWORD)

    def hash(self, password: str) -> str:
        """
        パスワードをハッシュ化する。
        @param password: str 平文のパスワード
        @return str 保存用のハッシュ
        """

        # 毎回違うソルトで導出
        salt = secrets.token_bytes(SALT_BYTES)
        digest = self._derive(password, salt)

        # 方式名・ソルト・ハッシュを連結
        return SEPARATOR.join([SCHEME_NAME, salt.hex(), digest.hex()])

    def verify(self, password: str, stored_hash: str) -> bool:
        """
        パスワードが正しいか調べる。
        @param password: str 平文のパスワード
        @param stored_hash: str 保存したハッシュ
        @return bool 一致すればTrue
        """

        # 保存形式の確認
        parts = stored_hash.split(SEPARATOR)
        if len(parts) != HASH_PART_COUNT:
            return False
        scheme_name, salt_hex, digest_hex = parts
        if scheme_name != SCHEME_NAME:
            return False

        # 16進文字列の復元
        try:
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(digest_hex)
        except ValueError:
            return False

        # 照合(一致位置が応答時間から分からない比較を使う)
        return hmac.compare_digest(self._derive(password, salt), expected)

    def _derive(self, password: str, salt: bytes) -> bytes:
        """
        パスワードから鍵を導出する。
        @param password: str 平文のパスワード
        @param salt: bytes ソルト
        @return bytes 導出した鍵
        """

        # scryptで計算
        return hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=SCRYPT_COST,
            r=SCRYPT_BLOCK_SIZE,
            p=SCRYPT_PARALLELISM,
            dklen=HASH_BYTES,
        )
