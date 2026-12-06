import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.api.auth_schemas import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
    LoginRequest,
    RegisterRequest,
)
from app.domain.gmail_address_validator import GMAIL_PATTERN

# フロント(frontend/tests/authRulesContract.test.ts)も同じファイルを読み、両側の規則がずれたらどちらかのテストが落ちる
SHARED_RULES_PATH = Path(__file__).resolve().parents[2] / "shared" / "auth_rules.json"
SHARED_RULES = json.loads(SHARED_RULES_PATH.read_text(encoding="utf-8"))
VALID_PASSWORD = "a" * SHARED_RULES["minPasswordLength"]


def accepts_email(email: str) -> bool:
    try:
        RegisterRequest(email=email, password=VALID_PASSWORD)
    except ValidationError:
        return False
    return True


def test_password_length_constants_match_shared_rules():
    assert MIN_PASSWORD_LENGTH == SHARED_RULES["minPasswordLength"]
    assert MAX_PASSWORD_LENGTH == SHARED_RULES["maxPasswordLength"]


def test_gmail_pattern_matches_shared_rules():
    assert GMAIL_PATTERN.pattern == SHARED_RULES["gmailPatternCore"]


@pytest.mark.parametrize("email", SHARED_RULES["acceptedEmails"])
def test_accepted_emails_pass(email):
    assert accepts_email(email)


@pytest.mark.parametrize("email", SHARED_RULES["rejectedEmails"])
def test_rejected_emails_fail(email):
    assert not accepts_email(email)


def test_register_password_boundaries():
    email = SHARED_RULES["acceptedEmails"][0]
    shortest = "a" * SHARED_RULES["minPasswordLength"]
    longest = "a" * SHARED_RULES["maxPasswordLength"]
    RegisterRequest(email=email, password=shortest)
    RegisterRequest(email=email, password=longest)
    with pytest.raises(ValidationError):
        RegisterRequest(email=email, password=shortest[:-1])
    with pytest.raises(ValidationError):
        RegisterRequest(email=email, password=longest + "a")


def test_login_accepts_short_password_but_rejects_too_long():
    email = SHARED_RULES["acceptedEmails"][0]
    LoginRequest(email=email, password="a")
    with pytest.raises(ValidationError):
        LoginRequest(
            email=email, password="a" * (SHARED_RULES["maxPasswordLength"] + 1)
        )
