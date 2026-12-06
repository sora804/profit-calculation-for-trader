import pytest

from app.api.app_settings import (
    DEFAULT_ALLOWED_ORIGINS,
    DEFAULT_DATABASE_PATH,
    DEFAULT_SAME_SITE,
    AppSettings,
)
from app.api.cookie_settings import DEFAULT_COOKIE_NAME, CookieSettings
from app.domain.session_store import SESSION_TTL_SECONDS

SETTING_NAMES = [
    "DATABASE_PATH",
    "ALLOWED_ORIGINS",
    "SESSION_COOKIE_SECURE",
    "SESSION_COOKIE_SAMESITE",
]


@pytest.fixture(autouse=True)
def clear_settings_environment(monkeypatch):
    for name in SETTING_NAMES:
        monkeypatch.delenv(name, raising=False)


def test_defaults_are_used_without_environment():
    settings = AppSettings.from_environment()
    assert settings.database_path == DEFAULT_DATABASE_PATH
    assert settings.allowed_origins == [DEFAULT_ALLOWED_ORIGINS]
    assert settings.cookie_secure is False
    assert settings.cookie_same_site == DEFAULT_SAME_SITE


def test_environment_overrides_defaults(monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", "other.db")
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "TRUE")
    monkeypatch.setenv("SESSION_COOKIE_SAMESITE", "strict")
    settings = AppSettings.from_environment()
    assert settings.database_path == "other.db"
    assert settings.cookie_secure is True
    assert settings.cookie_same_site == "strict"


def test_allowed_origins_are_split_and_trimmed(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", " https://a.example , ,https://b.example")
    assert AppSettings.from_environment().allowed_origins == [
        "https://a.example",
        "https://b.example",
    ]


def test_secure_flag_is_false_for_any_value_except_true(monkeypatch):
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "yes")
    assert AppSettings.from_environment().cookie_secure is False


def test_cookie_settings_follow_app_settings(monkeypatch):
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "true")
    cookie_settings = CookieSettings.from_app_settings(AppSettings.from_environment())
    assert cookie_settings.name == DEFAULT_COOKIE_NAME
    assert cookie_settings.max_age_seconds == SESSION_TTL_SECONDS
    assert cookie_settings.secure is True


def test_wildcard_origin_is_rejected(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", "https://a.example,*")
    with pytest.raises(ValueError):
        AppSettings.from_environment()
