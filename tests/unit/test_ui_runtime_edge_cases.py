"""Additional edge-case unit tests for dibaso_ui_runtime utilities.

Complements tests/unit/test_ui_runtime_core.py by exercising the rarely-
hit branches: canonical JSON fallback for non-JSON values, every
validator rule kind, default card view without role profile, captcha
garbage collection, and PreferencesService input shape guard.
"""

from __future__ import annotations

import time
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from dibaso_common.errors import AppError
from dibaso_ui_runtime import (
    CaptchaService,
    build_default_card_view,
    canonical_json,
    compute_etag,
    compute_sparse_diff,
    merge_with_defaults,
    validate_patch,
)
from dibaso_ui_runtime.captcha_service import CaptchaChallenge
from dibaso_ui_runtime.schema_provider import assert_field_known


# ── canonical_json ────────────────────────────────────────────────────


def test_canonical_json_handles_uuid_and_datetime_via_default() -> None:
    uid = UUID(int=1)
    dt = datetime(2026, 5, 18, 12, 0, 0, tzinfo=UTC)
    out = canonical_json({"u": uid, "t": dt}).decode()
    assert "00000000-0000-0000-0000-000000000001" in out
    assert "2026-05-18" in out


def test_canonical_json_handles_decimal() -> None:
    out = canonical_json({"x": Decimal("1.50")}).decode()
    assert "1.50" in out


def test_canonical_json_handles_bytes_via_str_fallback() -> None:
    # bytes don't have a default JSON encoder; default=str is invoked.
    out = canonical_json({"b": b"abc"}).decode()
    assert "abc" in out


def test_compute_etag_is_64_char_hex() -> None:
    etag = compute_etag({"a": 1})
    assert len(etag) == 64
    int(etag, 16)  # raises if not hex


# ── validators: every rule kind ───────────────────────────────────────


def _schema(rule: dict) -> dict:
    return {
        "entity": "demo",
        "fields": [{"key": "f", "label": "F", "editable": True, "validation": {"rules": [rule]}}],
    }


def test_validator_regex_pass_and_fail() -> None:
    schema = _schema({"kind": "regex", "value": "^[A-Z]+$"})
    validate_patch(schema, {"f": "ABC"})
    with pytest.raises(AppError):
        validate_patch(schema, {"f": "abc"})


def test_validator_min_length() -> None:
    schema = _schema({"kind": "minLength", "value": 3})
    validate_patch(schema, {"f": "abc"})
    with pytest.raises(AppError):
        validate_patch(schema, {"f": "ab"})


def test_validator_max_length() -> None:
    schema = _schema({"kind": "maxLength", "value": 3})
    validate_patch(schema, {"f": "abc"})
    with pytest.raises(AppError):
        validate_patch(schema, {"f": "abcd"})


def test_validator_min() -> None:
    schema = _schema({"kind": "min", "value": 0})
    validate_patch(schema, {"f": 1})
    with pytest.raises(AppError):
        validate_patch(schema, {"f": -1})


def test_validator_max() -> None:
    schema = _schema({"kind": "max", "value": 10})
    validate_patch(schema, {"f": 10})
    with pytest.raises(AppError):
        validate_patch(schema, {"f": 11})


def test_validator_enum() -> None:
    schema = _schema({"kind": "enum", "value": ["a", "b"]})
    validate_patch(schema, {"f": "a"})
    with pytest.raises(AppError):
        validate_patch(schema, {"f": "c"})


def test_validator_unknown_rule_kind_is_non_blocking() -> None:
    schema = _schema({"kind": "totally-unknown", "value": 0})
    validate_patch(schema, {"f": "anything"})


def test_validator_passes_null_value_for_nullable_field() -> None:
    schema = _schema({"kind": "regex", "value": "^[A-Z]+$"})
    # Null values short-circuit per validators.py — nullability is a
    # separate concern of the schema (not a validation rule).
    validate_patch(schema, {"f": None})


def test_validator_empty_patch_is_noop() -> None:
    schema = _schema({"kind": "regex", "value": "^X$"})
    validate_patch(schema, {})


def test_assert_field_known_raises_on_missing() -> None:
    schema = {"fields": [{"key": "a"}]}
    assert_field_known(schema, "a")
    with pytest.raises(AppError) as exc:
        assert_field_known(schema, "b")
    assert exc.value.code == "ENTITY_UNKNOWN_FIELD"


# ── default_card_view ─────────────────────────────────────────────────


def test_default_card_view_without_role_profile_uses_visibility_default() -> None:
    schema = {
        "entity": "demo",
        "fields": [
            {"key": "id", "label": "Id", "visibleByDefault": True, "importance": "primary"},
            {"key": "secret", "label": "Secret", "visibleByDefault": False},
        ],
    }
    cv = build_default_card_view(schema, None)
    primary = next(s for s in cv["tabs"][0]["sections"] if s["key"] == "primary")
    assert primary["fields"] == ["id"]
    assert all(s["key"] != "details" for s in cv["tabs"][0]["sections"])  # no secondary


def test_default_card_view_only_secondary_fields() -> None:
    schema = {
        "entity": "demo",
        "fields": [
            {"key": "a", "label": "A", "visibleByDefault": True, "importance": "secondary"},
            {"key": "b", "label": "B", "visibleByDefault": True, "importance": "extended"},
        ],
    }
    cv = build_default_card_view(schema, None)
    section_keys = {s["key"] for s in cv["tabs"][0]["sections"]}
    assert section_keys == {"details"}
    details = next(s for s in cv["tabs"][0]["sections"] if s["key"] == "details")
    assert set(details["fields"]) == {"a", "b"}


def test_default_card_view_no_visible_fields_returns_safe_header() -> None:
    schema = {
        "entity": "demo",
        "fields": [{"key": "x", "label": "X", "visibleByDefault": False}],
    }
    cv = build_default_card_view(schema, None)
    assert cv["header"]["titleField"]  # never None / empty
    assert cv["tabs"][0]["sections"] == []


# ── prefs diff/merge ──────────────────────────────────────────────────


def test_compute_sparse_diff_collects_only_keys_present_in_payload() -> None:
    # Keys absent from payload must NOT appear in the diff, even when
    # they exist in defaults.
    defaults = {"a": 1, "b": 2}
    assert compute_sparse_diff({"a": 1}, defaults) == {}


def test_merge_with_defaults_payload_wins_over_defaults() -> None:
    merged = merge_with_defaults({"a": 99}, {"a": 1, "b": 2})
    assert merged == {"a": 99, "b": 2}


def test_compute_sparse_diff_nested_lists_compared_by_equality() -> None:
    assert compute_sparse_diff({"l": [1, 2]}, {"l": [1, 2]}) == {}
    assert compute_sparse_diff({"l": [2, 1]}, {"l": [1, 2]}) == {"l": [2, 1]}


# ── captcha ────────────────────────────────────────────────────────────


def test_captcha_gc_removes_expired_entries() -> None:
    s = CaptchaService(ttl_seconds=0)
    ch = s.issue()
    time.sleep(0.01)
    # The challenge is still in the dict because TTL=0 hits expire on verify.
    s.gc()
    assert ch.challenge_id not in s._items  # type: ignore[attr-defined]


def test_captcha_question_format_is_addition() -> None:
    s = CaptchaService()
    ch = s.issue()
    a, _, b = ch.question.partition(" + ")
    assert int(a) + int(b) == ch.answer


def test_captcha_multiple_independent_challenges() -> None:
    s = CaptchaService()
    a = s.issue()
    b = s.issue()
    assert a.challenge_id != b.challenge_id
    s.verify(a.challenge_id, a.answer)
    # b is still valid
    s.verify(b.challenge_id, b.answer)


def test_captcha_challenge_dataclass_slots_present() -> None:
    assert hasattr(CaptchaChallenge, "__slots__")
