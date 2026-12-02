"""Unit tests for the generic dibaso_ui_runtime primitives.

See _devel/010_execution_plan.yaml P1 tests.
"""

from __future__ import annotations

import time
from uuid import uuid4

import pytest
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime import (
    AllowAllPolicy,
    CaptchaService,
    DenyAllPolicy,
    EntityPolicy,
    EntityRegistration,
    EntityRegistry,
    build_default_card_view,
    canonical_json,
    compute_etag,
    compute_sparse_diff,
    merge_with_defaults,
    validate_patch,
)


def _ctx() -> SecurityContext:
    return SecurityContext(
        subject="u1",
        tenant_id=uuid4(),
        principal_id=uuid4(),
        principal_type="HUMAN",
        roles=frozenset(),
        claims={},
    )


# ── Registry ────────────────────────────────────────────────────────────


class _StubProvider:
    entity = "demo"

    async def entity_schema(self, ctx):
        return {"entity": "demo", "fields": [{"key": "id", "label": "Id", "editable": False}]}

    async def list_view(self, ctx, view_key):
        return {"entity": "demo", "viewKey": view_key}

    async def card_view(self, ctx, view_key):
        raise NotImplementedError

    async def role_profile(self, ctx, view_key):
        return {"defaultVisibleColumns": ["id"]}


class _StubReader:
    entity = "demo"

    async def list_records(self, ctx, request):
        return {"rows": [], "total": 0}

    async def read_record(self, ctx, pk):
        return None


def test_registry_register_lookup_missing() -> None:
    reg = EntityRegistry()
    reg.register(
        EntityRegistration(
            entity="demo",
            schema_provider=_StubProvider(),
            reader=_StubReader(),
            policy=AllowAllPolicy("demo"),
        )
    )
    assert "demo" in reg
    assert reg.get("demo").entity == "demo"
    with pytest.raises(AppError) as exc:
        reg.get("missing")
    assert exc.value.code == "ENTITY_UNKNOWN"


def test_registry_duplicate_register_rejected() -> None:
    reg = EntityRegistry()
    r = EntityRegistration(
        entity="demo",
        schema_provider=_StubProvider(),
        reader=_StubReader(),
        policy=AllowAllPolicy("demo"),
    )
    reg.register(r)
    with pytest.raises(ValueError):
        reg.register(r)


def test_registry_require_capability_unsupported() -> None:
    reg = EntityRegistry()
    reg.register(
        EntityRegistration(
            entity="demo",
            schema_provider=_StubProvider(),
            reader=_StubReader(),
            policy=AllowAllPolicy("demo"),
        )
    )
    with pytest.raises(AppError) as exc:
        reg.require_capability("demo", capability="create", attribute="writer")
    assert exc.value.code == "ENTITY_CAPABILITY_UNSUPPORTED"


# ── Policy ──────────────────────────────────────────────────────────────


def test_deny_all_policy_blocks_every_operation() -> None:
    p = DenyAllPolicy("demo")
    ctx = _ctx()
    for fn, args in (
        (p.authorize_list, (ctx,)),
        (p.authorize_read, (ctx, "1")),
        (p.authorize_create, (ctx,)),
        (p.authorize_patch, (ctx, "1", {})),
        (p.authorize_delete, (ctx, "1")),
        (p.authorize_rename_business_key, (ctx, "1")),
        (p.authorize_rename_pk, (ctx, "1")),
    ):
        with pytest.raises(AppError) as exc:
            fn(*args)
        assert exc.value.code == "ENTITY_FORBIDDEN"


# ── Sparse prefs diff/merge ─────────────────────────────────────────────


def test_prefs_sparse_diff_empty_when_equal() -> None:
    defaults = {"a": 1, "b": [1, 2]}
    assert compute_sparse_diff({"a": 1, "b": [1, 2]}, defaults) == {}


def test_prefs_sparse_diff_collects_overrides() -> None:
    defaults = {"a": 1, "b": [1, 2]}
    diff = compute_sparse_diff({"a": 2, "b": [1, 2], "c": True}, defaults)
    assert diff == {"a": 2, "c": True}


def test_prefs_merge_with_defaults() -> None:
    merged = merge_with_defaults({"a": 2}, {"a": 1, "b": 3})
    assert merged == {"a": 2, "b": 3}


# ── Default card view ──────────────────────────────────────────────────


def test_default_card_view_intersects_with_role_profile() -> None:
    schema = {
        "entity": "demo",
        "fields": [
            {"key": "id", "label": "Id", "visibleByDefault": True, "importance": "primary"},
            {"key": "name", "label": "Name", "visibleByDefault": True},
            {"key": "secret", "label": "Secret", "visibleByDefault": False},
        ],
    }
    profile = {"defaultVisibleColumns": ["id", "name", "secret"]}
    cv = build_default_card_view(schema, profile)
    # visibleByDefault=False must NOT leak even if profile lists it.
    assert cv["entity"] == "demo"
    primary_section = next(s for s in cv["tabs"][0]["sections"] if s["key"] == "primary")
    assert primary_section["fields"] == ["id"]


# ── CAPTCHA ────────────────────────────────────────────────────────────


def test_captcha_issue_verify_consume_blocks_reuse() -> None:
    s = CaptchaService()
    ch = s.issue()
    s.verify(ch.challenge_id, ch.answer)
    with pytest.raises(AppError) as exc:
        s.verify(ch.challenge_id, ch.answer)
    assert exc.value.code in {"CAPTCHA_ALREADY_USED", "CAPTCHA_REQUIRED"}


def test_captcha_wrong_answer() -> None:
    s = CaptchaService()
    ch = s.issue()
    with pytest.raises(AppError) as exc:
        s.verify(ch.challenge_id, ch.answer + 1)
    assert exc.value.code == "CAPTCHA_WRONG_ANSWER"


def test_captcha_expired() -> None:
    s = CaptchaService(ttl_seconds=0)
    ch = s.issue()
    time.sleep(0.01)
    with pytest.raises(AppError) as exc:
        s.verify(ch.challenge_id, ch.answer)
    assert exc.value.code == "CAPTCHA_EXPIRED"


def test_captcha_missing_challenge() -> None:
    s = CaptchaService()
    with pytest.raises(AppError) as exc:
        s.verify("nope", 0)
    assert exc.value.code == "CAPTCHA_REQUIRED"


# ── Etag ───────────────────────────────────────────────────────────────


def test_etag_stable_under_key_reorder() -> None:
    a = {"id": "1", "name": "n", "n": [1, 2], "addr": {"city": "x", "zip": "z"}}
    b = {"addr": {"zip": "z", "city": "x"}, "n": [1, 2], "name": "n", "id": "1"}
    assert compute_etag(a) == compute_etag(b)


def test_etag_changes_when_value_changes() -> None:
    assert compute_etag({"a": 1}) != compute_etag({"a": 2})


def test_canonical_json_no_whitespace() -> None:
    out = canonical_json({"b": 1, "a": 2}).decode()
    assert out == '{"a":2,"b":1}'


# ── Validators ─────────────────────────────────────────────────────────


_SCHEMA_WITH_RULES = {
    "entity": "demo",
    "fields": [
        {
            "key": "code",
            "label": "Code",
            "editable": True,
            "validation": {"rules": [{"kind": "regex", "value": "^[A-Z]{2}$"}]},
        },
        {
            "key": "qty",
            "label": "Qty",
            "editable": True,
            "validation": {
                "rules": [{"kind": "min", "value": 0, "errorCode": "BUSINESS_KEY_INVALID"}]
            },
        },
        {"key": "ro", "label": "RO", "editable": False},
    ],
}


def test_validate_patch_rejects_unknown_field() -> None:
    with pytest.raises(AppError) as exc:
        validate_patch(_SCHEMA_WITH_RULES, {"missing": 1})
    assert exc.value.code == "ENTITY_UNKNOWN_FIELD"


def test_validate_patch_rejects_non_editable_field() -> None:
    with pytest.raises(AppError) as exc:
        validate_patch(_SCHEMA_WITH_RULES, {"ro": "x"})
    assert exc.value.code == "ENTITY_FIELD_NOT_EDITABLE"


def test_validate_patch_generic_failure_emits_validation_failed() -> None:
    with pytest.raises(AppError) as exc:
        validate_patch(_SCHEMA_WITH_RULES, {"code": "abcd"})
    assert exc.value.code == "VALIDATION_FAILED"


def test_validate_patch_honours_per_rule_error_code() -> None:
    with pytest.raises(AppError) as exc:
        validate_patch(_SCHEMA_WITH_RULES, {"qty": -1})
    assert exc.value.code == "BUSINESS_KEY_INVALID"


def test_validate_patch_passes_valid_payload() -> None:
    validate_patch(_SCHEMA_WITH_RULES, {"code": "AB", "qty": 5})


# ── Policy base entity attr round-trip ─────────────────────────────────


def test_policy_inherits_entity_attr() -> None:
    p = EntityPolicy("foo")
    assert p.entity == "foo"
