from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """登録ユーザー。email は小文字にそろえた Gmail アドレス。"""

    id: int
    email: str
    password_hash: str
