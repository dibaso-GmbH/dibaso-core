"""Unit tests for app_error_status_code on plan-010 codes."""

from __future__ import annotations

import pytest

from dibaso_common.errors import AppError, app_error_status_code


@pytest.mark.parametrize(
    "code,expected",
    [
        ("ENTITY_UNKNOWN", 404),
        ("ENTITY_FORBIDDEN", 403),
        ("ETAG_MISMATCH", 409),
        ("ETAG_MISSING", 428),
        ("PK_RENAME_NOT_ENABLED", 400),
        ("PK_RENAME_TARGET_EXISTS", 409),
        ("PK_RENAME_FK_NOT_DEFERRABLE", 500),
        ("PK_RENAME_CROSS_TENANT_FORBIDDEN", 403),
        ("CAPTCHA_EXPIRED", 410),
        ("BUSINESS_KEY_TAKEN", 409),
        ("VALIDATION_FAILED", 400),
        ("ENTITY_UNKNOWN_FIELD", 400),
        ("ENTITY_FIELD_NOT_EDITABLE", 400),
        ("ENTITY_CAPABILITY_UNSUPPORTED", 400),
        ("CAPTCHA_REQUIRED", 400),
        ("CAPTCHA_WRONG_ANSWER", 400),
        ("CAPTCHA_ALREADY_USED", 400),
        ("PK_RENAME_CAPTCHA_REQUIRED_DOUBLE", 400),
        ("PREFS_PAYLOAD_INVALID", 400),
        ("BUSINESS_KEY_INVALID", 400),
    ],
)
def test_status_code_mapping(code: str, expected: int) -> None:
    err = AppError(code, message=f"msg for {code}")
    assert app_error_status_code(err) == expected, code

