import pytest

from app.domain.errors import (
    DuplicateEmailError,
    InvalidCredentialsError,
    InvalidEmailError,
    TooManyAttemptsError,
)
from app.domain.gmail_address_validator import GmailAddressValidator
from app.domain.login_rate_limiter import MAX_FAILURES, WINDOW_SECONDS, LoginRateLimiter
from app.domain.password_hasher import PasswordHasher
from app.domain.session_id_generator import SessionIdGenerator
from app.domain.session_store import SESSION_TTL_SECONDS
from app.domain.user import User
from app.domain.user_authenticator import UserAuthenticator
from app.domain.user_registrar import UserRegistrar

EMAIL = "taro@gmail.com"
PASSWORD = "correct-password"


class InMemoryUserRepository:
    """テスト用のユーザー保存。"""

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def add(self, email: str, password_hash: str) -> User:
        if email in self._users:
            raise DuplicateEmailError(email)
        user = User(len(self._users) + 1, email, password_hash)
        self._users[email] = user
        return user

    def find_by_email(self, email: str) -> User | None:
        return self._users.get(email)

    def find_by_id(self, user_id: int) -> User | None:
        return next((u for u in self._users.values() if u.id == user_id), None)


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


# --- GmailAddressValidator ---


def test_gmail_is_trimmed_and_lowercased():
    assert GmailAddressValidator().normalize("  Taro@Gmail.com ") == EMAIL


@pytest.mark.parametrize(
    "email",
    [
        "taro@example.com",
        "taro@gmail.co.jp",
        "taro@@gmail.com",
        "@gmail.com",
        "",
        "a@gmail.com.evil.com",
    ],
)
def test_non_gmail_is_rejected(email):
    with pytest.raises(InvalidEmailError):
        GmailAddressValidator().normalize(email)


def test_too_long_email_is_rejected():
    with pytest.raises(InvalidEmailError):
        GmailAddressValidator().normalize("a" * 250 + "@gmail.com")


# --- PasswordHasher ---


def test_hash_verifies_with_correct_password():
    hasher = PasswordHasher()
    assert hasher.verify(PASSWORD, hasher.hash(PASSWORD))


def test_hash_rejects_wrong_password():
    hasher = PasswordHasher()
    assert not hasher.verify("wrong", hasher.hash(PASSWORD))


def test_same_password_gives_different_hashes():
    hasher = PasswordHasher()
    assert hasher.hash(PASSWORD) != hasher.hash(PASSWORD)


@pytest.mark.parametrize(
    "broken", ["", "plain", "scrypt$zz$zz", "bcrypt$00$00", "scrypt$00"]
)
def test_broken_stored_hash_is_not_verified(broken):
    assert not PasswordHasher().verify(PASSWORD, broken)


# --- SessionIdGenerator ---


def test_session_ids_are_unique_and_long():
    generator = SessionIdGenerator()
    first, second = generator.generate(), generator.generate()
    assert first != second
    assert len(first) >= 40


# --- LoginRateLimiter ---


def test_limiter_blocks_after_max_failures():
    limiter = LoginRateLimiter(FakeClock())
    for _ in range(MAX_FAILURES):
        limiter.record_failure(EMAIL)
    with pytest.raises(TooManyAttemptsError):
        limiter.ensure_not_blocked(EMAIL)


def test_limiter_allows_below_max_failures():
    limiter = LoginRateLimiter(FakeClock())
    for _ in range(MAX_FAILURES - 1):
        limiter.record_failure(EMAIL)
    limiter.ensure_not_blocked(EMAIL)


def test_limiter_unblocks_after_window():
    clock = FakeClock()
    limiter = LoginRateLimiter(clock)
    for _ in range(MAX_FAILURES):
        limiter.record_failure(EMAIL)
    clock.now += WINDOW_SECONDS + 1
    limiter.ensure_not_blocked(EMAIL)


def test_limiter_reset_clears_failures():
    limiter = LoginRateLimiter(FakeClock())
    for _ in range(MAX_FAILURES):
        limiter.record_failure(EMAIL)
    limiter.reset(EMAIL)
    limiter.ensure_not_blocked(EMAIL)


# --- UserRegistrar / UserAuthenticator ---


def build_services():
    repository = InMemoryUserRepository()
    hasher = PasswordHasher()
    limiter = LoginRateLimiter(FakeClock())
    return (
        UserRegistrar(repository, hasher),
        UserAuthenticator(repository, hasher, limiter),
        repository,
    )


def test_registered_password_is_stored_hashed():
    registrar, _, repository = build_services()
    registrar.register(EMAIL, PASSWORD)
    stored_user = repository.find_by_email(EMAIL)
    assert stored_user is not None
    assert stored_user.password_hash != PASSWORD


def test_register_rejects_duplicate_email():
    registrar, _, _ = build_services()
    registrar.register(EMAIL, PASSWORD)
    with pytest.raises(DuplicateEmailError):
        registrar.register(EMAIL, PASSWORD)


def test_authenticate_returns_user_with_correct_password():
    registrar, authenticator, _ = build_services()
    registered = registrar.register(EMAIL, PASSWORD)
    assert authenticator.authenticate(EMAIL, PASSWORD).id == registered.id


def test_authenticate_rejects_wrong_password():
    registrar, authenticator, _ = build_services()
    registrar.register(EMAIL, PASSWORD)
    with pytest.raises(InvalidCredentialsError):
        authenticator.authenticate(EMAIL, "wrong")


def test_authenticate_rejects_unknown_email():
    _, authenticator, _ = build_services()
    with pytest.raises(InvalidCredentialsError):
        authenticator.authenticate("nobody@gmail.com", PASSWORD)


def test_authenticate_blocks_after_repeated_failures_even_with_correct_password():
    registrar, authenticator, _ = build_services()
    registrar.register(EMAIL, PASSWORD)
    for _ in range(MAX_FAILURES):
        with pytest.raises(InvalidCredentialsError):
            authenticator.authenticate(EMAIL, "wrong")
    with pytest.raises(TooManyAttemptsError):
        authenticator.authenticate(EMAIL, PASSWORD)


# --- ダミーハッシュの使い回し ---


class CountingPasswordHasher(PasswordHasher):
    def __init__(self) -> None:
        self.hash_call_count = 0

    def hash(self, password: str) -> str:
        self.hash_call_count += 1
        return super().hash(password)


def test_dummy_hash_is_created_only_once_per_hasher():
    hasher = CountingPasswordHasher()
    assert hasher.dummy_hash == hasher.dummy_hash
    assert hasher.hash_call_count == 1


def test_dummy_hash_matches_no_realistic_password():
    assert not PasswordHasher().verify(PASSWORD, PasswordHasher().dummy_hash)


def test_building_authenticator_does_not_hash():
    hasher = CountingPasswordHasher()
    UserAuthenticator(InMemoryUserRepository(), hasher, LoginRateLimiter(FakeClock()))
    assert hasher.hash_call_count == 0


def test_unknown_email_uses_cached_dummy_hash_across_attempts():
    hasher = CountingPasswordHasher()
    authenticator = UserAuthenticator(
        InMemoryUserRepository(), hasher, LoginRateLimiter(FakeClock())
    )
    for _ in range(2):
        with pytest.raises(InvalidCredentialsError):
            authenticator.authenticate("nobody@gmail.com", PASSWORD)
    assert hasher.hash_call_count == 1


# --- 時間の定数 ---


def test_time_constants_are_derived_from_units():
    assert SESSION_TTL_SECONDS == 7 * 24 * 60 * 60
    assert WINDOW_SECONDS == 15 * 60


# --- ログイン失敗記録のメモリ ---


def test_limiter_forgets_keys_whose_failures_all_expired():
    clock = FakeClock()
    limiter = LoginRateLimiter(clock)
    for index in range(100):
        limiter.record_failure(f"user{index}@gmail.com")
    clock.now += WINDOW_SECONDS + 1
    limiter.record_failure("later@gmail.com")
    assert list(limiter._failures) == ["later@gmail.com"]


def test_limiter_keeps_keys_with_recent_failures():
    limiter = LoginRateLimiter(FakeClock())
    limiter.record_failure("a@gmail.com")
    limiter.record_failure("b@gmail.com")
    assert set(limiter._failures) == {"a@gmail.com", "b@gmail.com"}
