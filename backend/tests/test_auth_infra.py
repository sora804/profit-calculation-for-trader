import psycopg
import pytest

from app.domain.errors import DuplicateEmailError
from app.domain.session_id_generator import SessionIdGenerator
from app.domain.session_store import SESSION_TTL_SECONDS
from app.infra.postgres_database import PostgresDatabase
from app.infra.postgres_session_store import PostgresSessionStore
from app.infra.postgres_user_repository import PostgresUserRepository


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def test_user_can_be_found_by_email_and_id(database):
    repository = PostgresUserRepository(database)
    added = repository.add_user("a@gmail.com", "hash")
    assert repository.find_by_email("a@gmail.com") == added
    assert repository.find_by_id(added.id) == added


def test_each_added_user_gets_its_own_id(database):
    repository = PostgresUserRepository(database)
    first = repository.add_user("a@gmail.com", "hash")
    second = repository.add_user("b@gmail.com", "hash")
    assert first.id != second.id
    assert repository.find_by_id(second.id) == second


def test_unknown_user_returns_none(database):
    repository = PostgresUserRepository(database)
    assert repository.find_by_email("none@gmail.com") is None
    assert repository.find_by_id(999) is None


def test_duplicate_email_is_rejected(database):
    repository = PostgresUserRepository(database)
    repository.add_user("a@gmail.com", "hash")
    with pytest.raises(DuplicateEmailError):
        repository.add_user("a@gmail.com", "other")


def test_sql_injection_text_is_treated_as_data(database):
    repository = PostgresUserRepository(database)
    repository.add_user("a@gmail.com", "hash")
    assert repository.find_by_email("a@gmail.com' OR '1'='1") is None


def build_session_store(database, clock):
    return PostgresSessionStore(database, SessionIdGenerator(), clock)


def create_user_id(database) -> int:
    return PostgresUserRepository(database).add_user("a@gmail.com", "hash").id


def test_session_resolves_to_its_user(database):
    store = build_session_store(database, FakeClock())
    user_id = create_user_id(database)
    assert store.find_user_id(store.create(user_id)) == user_id


def test_unknown_session_returns_none(database):
    assert build_session_store(database, FakeClock()).find_user_id("unknown") is None


def test_expired_session_returns_none(database):
    clock = FakeClock()
    store = build_session_store(database, clock)
    session_id = store.create(create_user_id(database))
    clock.now += SESSION_TTL_SECONDS + 1
    assert store.find_user_id(session_id) is None


def test_deleted_session_returns_none(database):
    store = build_session_store(database, FakeClock())
    session_id = store.create(create_user_id(database))
    store.delete(session_id)
    assert store.find_user_id(session_id) is None


def test_deleting_unknown_session_does_not_fail(database):
    build_session_store(database, FakeClock()).delete("unknown")


def test_raw_session_id_is_not_stored(database):
    store = build_session_store(database, FakeClock())
    session_id = store.create(create_user_id(database))
    with database.open_transaction() as connection:
        rows = connection.execute("SELECT session_hash FROM sessions").fetchall()
    stored = [row[0] for row in rows]
    assert session_id not in stored


# --- PostgresDatabase.open_transaction ---


def test_transaction_commits_on_success(database):
    with database.open_transaction() as connection:
        connection.execute("INSERT INTO users (email, password_hash) VALUES ('a', 'h')")
    assert PostgresUserRepository(database).find_by_email("a") is not None


def test_transaction_rolls_back_on_error(database):
    with pytest.raises(RuntimeError), database.open_transaction() as connection:
        connection.execute("INSERT INTO users (email, password_hash) VALUES ('a', 'h')")
        raise RuntimeError("途中で失敗")
    assert PostgresUserRepository(database).find_by_email("a") is None


def test_transaction_closes_connection_even_on_error(database):
    with pytest.raises(RuntimeError), database.open_transaction() as connection:
        raise RuntimeError("途中で失敗")
    with pytest.raises(psycopg.OperationalError):
        connection.execute("SELECT 1")


def test_creating_session_removes_only_expired_sessions(database):
    clock = FakeClock()
    store = build_session_store(database, clock)
    user_id = create_user_id(database)
    expired_id = store.create(user_id)
    clock.now += SESSION_TTL_SECONDS + 1
    alive_id = store.create(user_id)
    with database.open_transaction() as connection:
        stored_count = connection.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
    assert stored_count == 1
    assert store.find_user_id(expired_id) is None
    assert store.find_user_id(alive_id) == user_id


# --- PostgresDatabase の初期化 ---


def test_empty_database_url_is_rejected():
    with pytest.raises(ValueError):
        PostgresDatabase("")


def test_unreachable_database_fails():
    with pytest.raises(psycopg.OperationalError):
        PostgresDatabase("postgresql://nobody@127.0.0.1:1/none?connect_timeout=2")
