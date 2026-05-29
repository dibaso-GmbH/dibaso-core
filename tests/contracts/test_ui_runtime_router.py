"""Contract tests for the dibaso_ui_runtime FastAPI router.

These tests do NOT touch the database. They exercise route wiring, the
ENTITY_UNKNOWN behaviour on an empty registry, the ETAG_MISSING guard,
the read-record etag computation, write/rename happy and failure paths
against stub plugins, CAPTCHA flows, and alias resolution behaviour.
"""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from dibaso_common.errors import register_exception_handlers
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.ui_messages import register_catalog
from dibaso_ui_runtime import (
    AllowAllPolicy,
    CaptchaService,
    DeleteEntityRegistration,
    EntityPolicy,
    EntityRegistration,
    EntityRegistry,
    build_router,
    compute_etag,
)


# Register the labels referenced by delete-preview / commit tests once for
# the contract test module. The contract tests intentionally do not import
# the customer UI plugin (which would otherwise register these globally),
# so we register them here to keep the contract test self-contained.
def _register_test_labels() -> None:
    for locale, value in (("en", "Customer"), ("de", "Kunde")):
        try:
            register_catalog(
                owner="contract_tests",
                locale=locale,
                messages={
                    "customer.entity.title": value,
                    "customer.entity.title_plural": value + ("s" if locale == "en" else "n"),
                },
            )
        except ValueError:
            # Already registered (test re-import) — safe to ignore.
            pass


_register_test_labels()


# ── Fixtures ────────────────────────────────────────────────────────────


@pytest.fixture
def app_factory():
    def make(
        registry: EntityRegistry,
        captcha: CaptchaService | None = None,
        delete_service: Any | None = None,
        ctx: SecurityContext | None = None,
    ) -> TestClient:
        app = FastAPI()
        register_exception_handlers(app)

        async def _ctx_override() -> SecurityContext:
            return ctx or SecurityContext(
                subject="u1",
                tenant_id=uuid4(),
                principal_id=uuid4(),
                principal_type="HUMAN",
                roles=frozenset(),
                claims={},
            )

        app.dependency_overrides[get_security_context] = _ctx_override
        # pool is unused for routes we exercise here; pass a sentinel.
        app.include_router(
            build_router(
                pool=object(),
                registry=registry,
                captcha=captcha,
                delete_service=delete_service,
            )
        )
        return TestClient(app)

    return make


# ── Stubs ───────────────────────────────────────────────────────────────


class _Provider:
    entity = "demo"

    async def entity_schema(self, ctx):
        return {
            "entity": "demo",
            "primaryKey": "id",
            "fields": [
                {"key": "id", "label": "Id", "editable": False},
                {
                    "key": "name",
                    "label": "Name",
                    "editable": True,
                    "validation": {"rules": [{"kind": "minLength", "value": 2}]},
                },
                {
                    "key": "code",
                    "label": "Code",
                    "editable": True,
                    "validation": {
                        "rules": [
                            {
                                "kind": "regex",
                                "value": "^[A-Z]{2}$",
                                "errorCode": "BUSINESS_KEY_INVALID",
                            }
                        ]
                    },
                },
            ],
        }

    async def list_view(self, ctx, view_key):
        return {
            "entity": "demo",
            "viewKey": view_key,
            "columns": [{"field": "id"}, {"field": "name"}],
        }

    async def card_view(self, ctx, view_key):
        raise NotImplementedError

    async def role_profile(self, ctx, view_key):
        return {"defaultVisibleColumns": ["id", "name"]}


class _Reader:
    entity = "demo"

    def __init__(self) -> None:
        self._rows: dict[str, dict[str, Any]] = {
            "1": {"id": "1", "name": "alpha", "code": "AA"}
        }
        self.list_requests: list[dict[str, Any]] = []

    async def list_records(self, ctx, request):
        self.list_requests.append(dict(request))
        rows = list(self._rows.values())
        return {"rows": rows, "total": len(rows)}

    async def read_record(self, ctx, pk):
        row = self._rows.get(pk)
        return dict(row) if row else None


class _Writer:
    entity = "demo"

    def __init__(self, reader: _Reader) -> None:
        self._reader = reader
        self.patch_calls: list[tuple[str, dict[str, Any], str]] = []
        self.create_calls: list[dict[str, Any]] = []

    async def create_record(self, ctx, payload):
        new_pk = str(len(self._reader._rows) + 1)
        record = {"id": new_pk, **payload}
        self._reader._rows[new_pk] = record
        self.create_calls.append(dict(payload))
        return dict(record)

    async def patch_record(self, ctx, pk, patch, if_match):
        self.patch_calls.append((pk, dict(patch), if_match))
        existing = self._reader._rows[pk]
        # Caller-supplied If-Match must match current etag.
        if if_match != compute_etag(existing):
            from dibaso_common.errors import AppError
            raise AppError("ETAG_MISMATCH")
        existing.update(patch)
        return dict(existing)


class _Rename:
    entity = "demo"

    def __init__(self, reader: _Reader) -> None:
        self._reader = reader
        self.business_key_calls: list[tuple[str, str]] = []
        self.pk_calls: list[tuple[str, str]] = []

    async def rename_business_key(self, ctx, pk, new_value):
        self.business_key_calls.append((pk, new_value))
        row = self._reader._rows[pk]
        row["code"] = new_value
        return dict(row)

    async def rename_pk(self, ctx, old_pk, new_pk):
        self.pk_calls.append((old_pk, new_pk))
        row = self._reader._rows.pop(old_pk)
        row["id"] = new_pk
        self._reader._rows[new_pk] = row
        return dict(row)


class _FakeDeletePreview:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def to_dict(self) -> dict[str, Any]:
        return dict(self._payload)


class _DeleteService:
    def __init__(self) -> None:
        self.preview_calls: list[dict[str, Any]] = []
        self.commit_calls: list[dict[str, Any]] = []

    async def preview(self, **kwargs):
        self.preview_calls.append(kwargs)
        return _FakeDeletePreview(
            {
                "previewToken": "tok-1",
                "targetSummary": {
                    "entityKey": kwargs["registration"].entity_key,
                    "pkValues": kwargs["pk_values"],
                },
                "cascadeRoots": [],
                "totalImpact": {
                    "autoDelete": 0,
                    "detach": 0,
                    "blockers": 0,
                    "historyPreserved": 0,
                },
                "blocked": False,
                "confirmationPrompt": {
                    "requiredText": kwargs["confirmation_text"]
                },
            }
        )

    async def commit(self, **kwargs):
        self.commit_calls.append(kwargs)
        return {"deleted_count": len(kwargs["pk_values"]), "entity_key": kwargs["registration"].entity_key}


def _registry_with_demo(
    *,
    with_writer: bool = False,
    with_rename: bool = False,
    with_delete: bool = False,
    pk_rename_enabled: bool = False,
    policy: EntityPolicy | None = None,
) -> tuple[EntityRegistry, _Reader, _Writer | None, _Rename | None]:
    _register_test_labels()
    reader = _Reader()
    writer = _Writer(reader) if with_writer else None
    rename = _Rename(reader) if with_rename else None
    delete = (
        DeleteEntityRegistration(
            entity_key="demo",
            principal_table="demo.item",
            pk_column="id",
            title_key="customer.entity.title",
            title_plural_key="customer.entity.title_plural",
            read_records=lambda **kwargs: {},
        )
        if with_delete
        else None
    )
    reg = EntityRegistry()
    reg.register(
        EntityRegistration(
            entity="demo",
            schema_provider=_Provider(),
            reader=reader,
            policy=policy or AllowAllPolicy("demo"),
            writer=writer,
            rename=rename,
            delete=delete,
            pk_rename_enabled=pk_rename_enabled,
        )
    )
    return reg, reader, writer, rename


# ── Schema / views ──────────────────────────────────────────────────────


def test_unknown_entity_returns_404(app_factory) -> None:
    client = app_factory(EntityRegistry())
    r = client.get("/v1/ui/entities/nope/schema")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "ENTITY_UNKNOWN"


def test_schema_round_trip(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/entities/demo/schema")
    assert r.status_code == 200
    assert r.json()["entity"] == "demo"


def test_list_view_round_trip(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/views/demo/default/list")
    assert r.status_code == 200
    body = r.json()
    assert body["viewKey"] == "default"
    assert len(body["columns"]) == 2


def test_card_view_fallback_to_default_builder(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/views/demo/default/card")
    assert r.status_code == 200
    body = r.json()
    assert body["entity"] == "demo"
    # default builder synthesises at least one section
    assert body["tabs"][0]["sections"]


def test_role_profile_round_trip(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/role-profiles/demo/default")
    assert r.status_code == 200
    assert r.json()["defaultVisibleColumns"] == ["id", "name"]


# ── Data: list / read / create / patch ─────────────────────────────────


def test_list_records_passes_payload_through(app_factory) -> None:
    reg, reader, *_ = _registry_with_demo()
    client = app_factory(reg)
    r = client.post("/v1/ui/data/demo/list", json={"limit": 25})
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert reader.list_requests[-1] == {"limit": 25}


def test_list_records_default_empty_payload(app_factory) -> None:
    reg, reader, *_ = _registry_with_demo()
    client = app_factory(reg)
    r = client.post("/v1/ui/data/demo/list")
    assert r.status_code == 200
    assert reader.list_requests[-1] == {}


def test_read_record_returns_etag(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/data/demo/1")
    assert r.status_code == 200
    body = r.json()
    assert body["_etag"] == compute_etag(body["record"])


def test_read_record_not_found(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/data/demo/missing")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "NOT_FOUND"


def test_create_record_validates_payload(app_factory) -> None:
    reg, _, writer, _ = _registry_with_demo(with_writer=True)
    client = app_factory(reg)
    # invalid: name is too short (minLength=2)
    r = client.post("/v1/ui/data/demo", json={"name": "a"})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "VALIDATION_FAILED"
    assert writer.create_calls == []


def test_create_record_happy_path(app_factory) -> None:
    reg, _, writer, _ = _registry_with_demo(with_writer=True)
    client = app_factory(reg)
    r = client.post("/v1/ui/data/demo", json={"name": "bravo", "code": "BB"})
    assert r.status_code == 201
    body = r.json()
    assert body["record"]["name"] == "bravo"
    assert body["_etag"] == compute_etag(body["record"])
    assert writer.create_calls == [{"name": "bravo", "code": "BB"}]


def test_create_record_without_writer_unsupported(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=False)
    r = app_factory(reg).post("/v1/ui/data/demo", json={"name": "bravo"})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "ENTITY_CAPABILITY_UNSUPPORTED"


def test_patch_without_if_match_rejected(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=True)
    r = app_factory(reg).patch("/v1/ui/data/demo/1", json={"name": "beta"})
    assert r.status_code == 428
    assert r.json()["error"]["code"] == "ETAG_MISSING"


def test_patch_rejects_unknown_field(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=True)
    # fetch current etag
    client = app_factory(reg)
    etag = client.get("/v1/ui/data/demo/1").json()["_etag"]
    r = client.patch(
        "/v1/ui/data/demo/1",
        json={"missing": "x"},
        headers={"If-Match": etag},
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "ENTITY_UNKNOWN_FIELD"


def test_patch_rejects_non_editable_field(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=True)
    client = app_factory(reg)
    etag = client.get("/v1/ui/data/demo/1").json()["_etag"]
    r = client.patch(
        "/v1/ui/data/demo/1",
        json={"id": "x"},
        headers={"If-Match": etag},
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "ENTITY_FIELD_NOT_EDITABLE"


def test_patch_honours_per_rule_error_code(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=True)
    client = app_factory(reg)
    etag = client.get("/v1/ui/data/demo/1").json()["_etag"]
    r = client.patch(
        "/v1/ui/data/demo/1",
        json={"code": "lowercase"},
        headers={"If-Match": etag},
    )
    # Per-rule errorCode wins over generic VALIDATION_FAILED.
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "BUSINESS_KEY_INVALID"


def test_patch_happy_path(app_factory) -> None:
    reg, reader, writer, _ = _registry_with_demo(with_writer=True)
    client = app_factory(reg)
    etag = client.get("/v1/ui/data/demo/1").json()["_etag"]
    r = client.patch(
        "/v1/ui/data/demo/1",
        json={"name": "alpha2"},
        headers={"If-Match": etag},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["record"]["name"] == "alpha2"
    assert body["_etag"] != etag
    assert writer.patch_calls[-1][0] == "1"


def test_patch_etag_mismatch_propagates_from_writer(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=True)
    client = app_factory(reg)
    r = client.patch(
        "/v1/ui/data/demo/1",
        json={"name": "anything"},
        headers={"If-Match": "deadbeef"},
    )
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "ETAG_MISMATCH"


# ── Preferences (in-memory only — DB path is exercised in integration) ─


def test_prefs_endpoints_validate_entity(app_factory) -> None:
    client = app_factory(EntityRegistry())
    assert client.get("/v1/ui/preferences/nope/default").status_code == 404
    assert client.put(
        "/v1/ui/preferences/nope/default", json={"preferences": {}}
    ).status_code == 404
    assert client.delete("/v1/ui/preferences/nope/default").status_code == 404


# ── CAPTCHA ────────────────────────────────────────────────────────────


def test_captcha_endpoint_issues_challenge(app_factory) -> None:
    captcha = CaptchaService()
    reg, *_ = _registry_with_demo()
    r = app_factory(reg, captcha=captcha).get("/v1/ui/security/captcha/math")
    assert r.status_code == 200
    body = r.json()
    assert "challenge_id" in body
    assert "+" in body["question"]


# ── Delete preview / commit ────────────────────────────────────────────


def test_delete_preview_happy_path(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_delete=True)
    svc = _DeleteService()
    client = app_factory(reg, delete_service=svc)
    r = client.post("/v1/ui/data/demo/delete-preview", json={"pk_values": ["1"]})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["previewToken"] == "tok-1"
    assert body["confirmationPrompt"]["requiredText"] == "Customer"
    assert svc.preview_calls[-1]["pk_values"] == ["1"]


def test_delete_preview_without_capability(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_delete=False)
    r = app_factory(reg).post("/v1/ui/data/demo/delete-preview", json={"pk_values": ["1"]})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "ENTITY_CAPABILITY_UNSUPPORTED"


def test_delete_commit_happy_path_with_body_token_and_etag(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_delete=True)
    svc = _DeleteService()
    client = app_factory(reg, delete_service=svc)
    r = client.request(
        "DELETE",
        "/v1/ui/data/demo/1",
        json={
            "confirmation_text": "Customer",
            "if_match": ["etag-1"],
            "preview_token": "tok-1",
        },
    )
    assert r.status_code == 200, r.text
    assert r.json()["deleted_count"] == 1
    assert svc.commit_calls[-1]["if_match_etags"] == ["etag-1"]
    assert svc.commit_calls[-1]["preview_token"] == "tok-1"


def test_delete_commit_accepts_header_compatibility(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_delete=True)
    svc = _DeleteService()
    client = app_factory(reg, delete_service=svc)
    r = client.request(
        "DELETE",
        "/v1/ui/data/demo/1",
        json={"confirmation_text": "Customer"},
        headers={
            "If-Match": "etag-1",
            "X-Delete-Preview-Token": "tok-1",
        },
    )
    assert r.status_code == 200, r.text
    assert svc.commit_calls[-1]["if_match_etags"] == ["etag-1"]
    assert svc.commit_calls[-1]["preview_token"] == "tok-1"


def test_delete_commit_requires_preview_token(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_delete=True)
    r = app_factory(reg, delete_service=_DeleteService()).request(
        "DELETE",
        "/v1/ui/data/demo/1",
        json={"confirmation_text": "Customer", "if_match": ["etag-1"]},
    )
    assert r.status_code == 410
    assert r.json()["error"]["code"] == "ENTITY_DELETE_PREVIEW_EXPIRED"


# ── Rename business key ────────────────────────────────────────────────


def test_rename_business_key_happy(app_factory) -> None:
    captcha = CaptchaService()
    reg, _, _, rename = _registry_with_demo(with_writer=True, with_rename=True)
    client = app_factory(reg, captcha=captcha)
    ch = captcha.issue()
    r = client.post(
        "/v1/ui/data/demo/1/rename-business-key",
        json={
            "new_value": "ZZ",
            "captcha": {"challenge_id": ch.challenge_id, "answer": ch.answer},
        },
    )
    assert r.status_code == 200, r.text
    assert rename.business_key_calls == [("1", "ZZ")]


def test_rename_business_key_wrong_captcha(app_factory) -> None:
    captcha = CaptchaService()
    reg, _, _, rename = _registry_with_demo(with_writer=True, with_rename=True)
    client = app_factory(reg, captcha=captcha)
    ch = captcha.issue()
    r = client.post(
        "/v1/ui/data/demo/1/rename-business-key",
        json={
            "new_value": "ZZ",
            "captcha": {"challenge_id": ch.challenge_id, "answer": ch.answer + 1},
        },
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "CAPTCHA_WRONG_ANSWER"
    assert rename.business_key_calls == []


def test_rename_business_key_without_capability(app_factory) -> None:
    captcha = CaptchaService()
    reg, *_ = _registry_with_demo(with_writer=True, with_rename=False)
    client = app_factory(reg, captcha=captcha)
    ch = captcha.issue()
    r = client.post(
        "/v1/ui/data/demo/1/rename-business-key",
        json={
            "new_value": "ZZ",
            "captcha": {"challenge_id": ch.challenge_id, "answer": ch.answer},
        },
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "ENTITY_CAPABILITY_UNSUPPORTED"


# ── Rename PK ──────────────────────────────────────────────────────────


def _rename_pk_payload(captcha: CaptchaService, *, same_challenge: bool = False) -> dict:
    c1 = captcha.issue()
    c2 = c1 if same_challenge else captcha.issue()
    return {
        "new_pk": "2",
        "captcha_1": {"challenge_id": c1.challenge_id, "answer": c1.answer},
        "captcha_2": {"challenge_id": c2.challenge_id, "answer": c2.answer},
    }


def test_rename_pk_requires_enabled_flag(app_factory) -> None:
    captcha = CaptchaService()
    reg, *_ = _registry_with_demo(
        with_writer=True, with_rename=True, pk_rename_enabled=False
    )
    client = app_factory(reg, captcha=captcha)
    r = client.post(
        "/v1/ui/data/demo/1/rename-pk", json=_rename_pk_payload(captcha)
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "PK_RENAME_NOT_ENABLED"


def test_rename_pk_requires_two_distinct_challenges(app_factory) -> None:
    captcha = CaptchaService()
    reg, *_ = _registry_with_demo(
        with_writer=True, with_rename=True, pk_rename_enabled=True
    )
    client = app_factory(reg, captcha=captcha)
    r = client.post(
        "/v1/ui/data/demo/1/rename-pk",
        json=_rename_pk_payload(captcha, same_challenge=True),
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "PK_RENAME_CAPTCHA_REQUIRED_DOUBLE"


def test_rename_pk_happy_path(app_factory) -> None:
    captcha = CaptchaService()
    reg, _, _, rename = _registry_with_demo(
        with_writer=True, with_rename=True, pk_rename_enabled=True
    )
    client = app_factory(reg, captcha=captcha)
    r = client.post(
        "/v1/ui/data/demo/1/rename-pk", json=_rename_pk_payload(captcha)
    )
    assert r.status_code == 200, r.text
    assert rename.pk_calls == [("1", "2")]


def test_rename_pk_without_capability(app_factory) -> None:
    captcha = CaptchaService()
    reg, *_ = _registry_with_demo(
        with_writer=True, with_rename=False, pk_rename_enabled=True
    )
    client = app_factory(reg, captcha=captcha)
    r = client.post(
        "/v1/ui/data/demo/1/rename-pk", json=_rename_pk_payload(captcha)
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "ENTITY_CAPABILITY_UNSUPPORTED"


# ── Alias resolution ───────────────────────────────────────────────────


def test_alias_endpoint_404_on_unknown_entity(app_factory) -> None:
    r = app_factory(EntityRegistry()).get("/v1/ui/alias/nope/abc")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "ENTITY_UNKNOWN"


# ── Policy enforcement ────────────────────────────────────────────────


class _ReadOnlyPolicy(EntityPolicy):
    def __init__(self) -> None:
        super().__init__("demo")

    def authorize_list(self, ctx):
        return None

    def authorize_read(self, ctx, pk):
        return None

    # Inherits deny-by-default for write/rename/etc.


def test_policy_blocks_create(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=True, policy=_ReadOnlyPolicy())
    r = app_factory(reg).post("/v1/ui/data/demo", json={"name": "ok"})
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "ENTITY_FORBIDDEN"


def test_policy_blocks_patch(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_writer=True, policy=_ReadOnlyPolicy())
    client = app_factory(reg)
    etag = client.get("/v1/ui/data/demo/1").json()["_etag"]
    r = client.patch(
        "/v1/ui/data/demo/1", json={"name": "x"}, headers={"If-Match": etag}
    )
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "ENTITY_FORBIDDEN"


# ── i18n labels endpoint (plan 152 P1) ────────────────────────────────────


def test_labels_endpoint_returns_locale_and_keys(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/labels/en")
    assert r.status_code == 200
    body = r.json()
    assert body["locale"] == "en"
    assert "customer.entity.title" in body["keys"]
    assert body["keys"]["customer.entity.title"] == "Customer"
    assert r.headers["ETag"]


def test_labels_endpoint_en_de_have_identical_key_sets(app_factory) -> None:
    """152 P4 acceptance: GET /v1/ui/labels/en and /de expose the same keys."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    en = client.get("/v1/ui/labels/en")
    de = client.get("/v1/ui/labels/de")
    assert en.status_code == 200
    assert de.status_code == 200
    en_keys = set(en.json()["keys"])
    de_keys = set(de.json()["keys"])
    assert en_keys, "en bundle must expose at least one key"
    assert en_keys == de_keys, (
        "en/de label bundles diverge: "
        f"en-only={sorted(en_keys - de_keys)} de-only={sorted(de_keys - en_keys)}"
    )


def test_labels_endpoint_region_locale_falls_back_to_language(app_factory) -> None:
    """Regression: GET /v1/ui/labels/de-DE must serve German, not English.

    The catalog files are language-scoped (``de.json``), so a region-tagged
    locale (``de-DE``) has to resolve through the ``de-DE -> de -> en`` chain.
    A prior bug looked up ``de-DE.json`` directly, found nothing, and shipped
    the full English bundle for every region-tagged locale.
    """
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    de_region = client.get("/v1/ui/labels/de-DE")
    de_lang = client.get("/v1/ui/labels/de")
    assert de_region.status_code == 200
    region_keys = de_region.json()["keys"]
    lang_keys = de_lang.json()["keys"]
    assert region_keys == lang_keys, "de-DE must resolve identically to de"
    # A framework key that differs between en and de proves real translation.
    assert region_keys["customer.entity.title"] == "Kunde"



def test_labels_endpoint_scope_filters_keys(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/labels/en", params={"scope": "customer."})
    assert r.status_code == 200
    body = r.json()
    assert body["scope"] == "customer."
    assert all(k.startswith("customer.") for k in body["keys"])
    assert "customer.entity.title" in body["keys"]


def test_labels_endpoint_scope_active_returns_full_catalog_with_snapshot(app_factory) -> None:
    """Plan 165 D1/D2: ``scope=active`` is NOT a prefix filter — it returns the
    full active-snapshot catalog and stamps a deterministic snapshot version."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    r = client.get("/v1/ui/labels/en", params={"scope": "active"})
    assert r.status_code == 200
    body = r.json()
    # full catalog: both framework page.* keys and extension customer.* keys
    assert "customer.entity.title" in body["keys"]
    assert any(k.startswith("page.") for k in body["keys"])
    # snapshot version surfaced in body + header
    assert body["snapshot_id"]
    assert body["bundle_etag"]
    assert r.headers["X-Dibaso-Snapshot"] == body["snapshot_id"]
    # deterministic: same content -> same snapshot id
    r2 = client.get("/v1/ui/labels/en", params={"scope": "active"})
    assert r2.json()["snapshot_id"] == body["snapshot_id"]


def test_labels_endpoint_active_snapshot_resolver_is_per_tenant() -> None:
    """Plan 165 G5/D2: when an active_snapshot_resolver is wired, the snapshot_id
    is the tenant's resolved effective_version (per-tenant), not a content hash."""
    reg, *_ = _registry_with_demo()

    async def _resolver(tenant_id: str | None) -> str | None:
        mapping = {"tenant-a": "ver-a", "tenant-b": "ver-b"}
        return mapping.get(tenant_id or "")

    app = FastAPI()
    register_exception_handlers(app)

    async def _ctx_override() -> SecurityContext:
        return SecurityContext(
            subject="u1",
            tenant_id=uuid4(),
            principal_id=uuid4(),
            principal_type="HUMAN",
            roles=frozenset(),
            claims={},
        )

    app.dependency_overrides[get_security_context] = _ctx_override
    app.include_router(
        build_router(pool=object(), registry=reg, active_snapshot_resolver=_resolver)
    )
    client = TestClient(app)

    ra = client.get(
        "/v1/ui/labels/en",
        params={"scope": "active"},
        headers={"X-Dibaso-Tenant-Id": "tenant-a"},
    )
    rb = client.get(
        "/v1/ui/labels/en",
        params={"scope": "active"},
        headers={"X-Dibaso-Tenant-Id": "tenant-b"},
    )
    assert ra.json()["snapshot_id"] == "ver-a"
    assert rb.json()["snapshot_id"] == "ver-b"
    assert ra.headers["X-Dibaso-Snapshot"] == "ver-a"
    # Unknown tenant → resolver returns None → deterministic content-hash fallback.
    rc = client.get("/v1/ui/labels/en", params={"scope": "active"})
    assert rc.json()["snapshot_id"] not in ("ver-a", "ver-b")


def test_labels_endpoint_pseudo_locale_en_xa(app_factory) -> None:
    """Plan 165 F0: en-XA is a derived QA pseudo-locale, not a stored catalog.
    Values are bracketed/expanded; the key set mirrors English."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    en = client.get("/v1/ui/labels/en", params={"scope": "active"}).json()["keys"]
    xa = client.get("/v1/ui/labels/en-XA", params={"scope": "active"}).json()["keys"]
    assert set(xa.keys()) == set(en.keys())
    for k, v in xa.items():
        assert v.startswith("[") and v.endswith("]")
        assert v != en[k]


def test_i18n_miss_telemetry_accepts_events(app_factory) -> None:
    """Plan 165 E0: the i18n-miss sink accepts a batch and reports the count."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    r = client.post(
        "/v1/ui/telemetry/i18n-miss",
        json={
            "events": [
                {"key": "page.foo.title", "locale": "de", "owner_expected": "framework"},
                {"key": "customer.entity.title", "locale": "de"},
                {"locale": "de"},  # no key -> dropped
            ]
        },
    )
    assert r.status_code == 202
    assert r.json()["accepted"] == 2


def test_i18n_miss_telemetry_rate_limited(app_factory) -> None:
    """Plan 165 E0: the 61st request within the window returns 429."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    payload = {"events": [{"key": "page.x", "locale": "en"}]}
    last = None
    for _ in range(61):
        last = client.post("/v1/ui/telemetry/i18n-miss", json=payload)
    assert last is not None
    assert last.status_code == 429
    assert last.json()["error"]["code"] == "UI_TELEMETRY_RATE_LIMITED"


def test_labels_endpoint_include_ownership(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get(
        "/v1/ui/labels/en",
        params={"scope": "customer.", "include_ownership": "true"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "ownership" in body
    assert body["ownership"]["customer.entity.title"] in {"contract_tests", "customer-core", "framework"}


def test_labels_endpoint_etag_304(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    first = client.get("/v1/ui/labels/en", params={"scope": "customer."})
    etag = first.headers["ETag"]
    second = client.get(
        "/v1/ui/labels/en",
        params={"scope": "customer."},
        headers={"If-None-Match": etag},
    )
    assert second.status_code == 304
    assert second.headers["ETag"] == etag


