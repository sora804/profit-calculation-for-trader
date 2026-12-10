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
        存在しないメールの照合に使うダミーのハッシュ。
        理由: 存在しないメールでも検証を行い、応答時間でメールの有無が分からないようにするため。
        インスタンスごとに1回だけ作る(リクエストごとに作ると毎回scryptの時間がかかる)。
        """

        return self.hash(DUMMY_PASSWORD)

    def hash(self, password: str) -> str:
        """password: 平文 / 返り値: "scrypt$salt$hash"(16進)。同じ平文でも毎回違う値になる"""

        salt = secrets.token_bytes(SALT_BYTES)
        digest = self._derive(password, salt)
        return SEPARATOR.join([SCHEME_NAME, salt.hex(), digest.hex()])

    def verify(self, password: str, stored_hash: str) -> bool:
        """
        平文が保存ハッシュと一致するか調べる。
        password: 平文 / stored_hash: hash() の返り値 / 返り値: 一致すれば True(壊れた形式は False)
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
        """password: 平文 / salt: ソルト / 返り値: 導出した鍵"""

        return hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=SCRYPT_COST,
            r=SCRYPT_BLOCK_SIZE,
            p=SCRYPT_PARALLELISM,
            dklen=HASH_BYTES,
        )
