import os

import pytest

from app.api.env_file_loader import DEFAULT_ENV_FILE_PATH, load_env_file

VARIABLE_NAME = "DATABASE_PATH"


@pytest.fixture(autouse=True)
def isolate_environment(monkeypatch):
    # テスト全体の読み込み停止を解除し、読み込んだ値はテスト後に元へ戻す
    monkeypatch.delenv("PYTHON_DOTENV_DISABLED", raising=False)
    monkeypatch.setenv(VARIABLE_NAME, "")
    monkeypatch.delenv(VARIABLE_NAME)


def write_env_file(directory, content: bytes):
    env_file_path = directory / ".env"
    env_file_path.write_bytes(content)
    return env_file_path


def test_values_are_loaded_from_file(tmp_path):
    load_env_file(write_env_file(tmp_path, b"DATABASE_PATH=from-file.db\n"))
    assert os.environ[VARIABLE_NAME] == "from-file.db"


def test_file_with_bom_is_loaded(tmp_path):
    load_env_file(write_env_file(tmp_path, b"\xef\xbb\xbfDATABASE_PATH=bom.db\n"))
    assert os.environ[VARIABLE_NAME] == "bom.db"


def test_existing_environment_variable_wins(tmp_path, monkeypatch):
    monkeypatch.setenv(VARIABLE_NAME, "from-environment.db")
    load_env_file(write_env_file(tmp_path, b"DATABASE_PATH=from-file.db\n"))
    assert os.environ[VARIABLE_NAME] == "from-environment.db"


def test_missing_file_is_ignored(tmp_path):
    load_env_file(tmp_path / ".env")
    assert VARIABLE_NAME not in os.environ


def test_non_utf8_file_is_rejected(tmp_path):
    env_file_path = write_env_file(
        tmp_path, "DATABASE_PATH=データ.db\n".encode("cp932")
    )
    with pytest.raises(UnicodeDecodeError):
        load_env_file(env_file_path)


def test_default_path_points_to_backend_directory():
    assert DEFAULT_ENV_FILE_PATH.name == ".env"
    assert (DEFAULT_ENV_FILE_PATH.parent / "pyproject.toml").is_file()
