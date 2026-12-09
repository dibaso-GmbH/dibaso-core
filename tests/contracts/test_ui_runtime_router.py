"""Contract tests for the dibaso_ui_runtime router against stub plugins, without a database.

Route wiring, ENTITY_UNKNOWN on an empty registry, etags, write/rename/delete paths, CAPTCHA,
policies, labels and the i18n-miss sink. The customer labels are registered here because the
customer UI plugin is deliberately not imported.
"""

import contextlib
from typing import Any
from uuid import uuid4

import pytest
from dibaso_common.errors import AppError, register_exception_handlers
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
from fastapi import FastAPI
from fastapi.testclient import TestClient


def _register_test_labels() -> None:
    for locale, value in (("en", "Customer"), ("de", "Kunde")):
        with contextlib.suppress(ValueError):
            register_catalog(
                owner="contract_tests",
                locale=locale,
                messages={
                    "customer.entity.title": value,
                    "customer.entity.title_plural": value + ("s" if locale == "en" else "n"),
                },
            )


_register_test_labels()


@pytest.fixture
def app_factory():
    def make(registry: EntityRegistry, **router_kwargs: Any) -> TestClient:
        app = FastAPI()
        register_exception_handlers(app)

        async def ctx_override() -> SecurityContext:
            return SecurityContext(
                subject="u1",
                tenant_id=uuid4(),
                principal_id=uuid4(),
                principal_type="HUMAN",
                roles=frozenset(),
                claims={},
            )

        app.dependency_overrides[get_security_context] = ctx_override
        app.include_router(build_router(pool=object(), registry=registry, **router_kwargs))
        return TestClient(app)

    return make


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
        self._rows: dict[str, dict[str, Any]] = {"1": {"id": "1", "name": "alpha", "code": "AA"}}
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
        if if_match != compute_etag(existing):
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
                "confirmationPrompt": {"requiredText": kwargs["confirmation_text"]},
            }
        )

    async def commit(self, **kwargs):
        self.commit_calls.append(kwargs)
        return {
            "deleted_count": len(kwargs["pk_values"]),
            "entity_key": kwargs["registration"].entity_key,
        }


class _ReadOnlyPolicy(EntityPolicy):
    def __init__(self) -> None:
        super().__init__("demo")

    def authorize_list(self, ctx):
        return None

    def authorize_read(self, ctx, pk):
        return None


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


@pytest.mark.parametrize(
    ("demo", "router_kwargs", "method", "path", "request_kwargs", "status", "code"),
    [
        pytest.param(
            None,
            {},
            "GET",
            "/v1/ui/entities/nope/schema",
            {},
            404,
            "ENTITY_UNKNOWN",
            id="unknown_entity_returns_404",
        ),
        pytest.param(
            {},
            {},
            "GET",
            "/v1/ui/data/demo/missing",
            {},
            404,
            "NOT_FOUND",
            id="read_record_not_found",
        ),
        pytest.param(
            {},
            {},
            "POST",
            "/v1/ui/data/demo",
            {"json": {"name": "bravo"}},
            400,
            "ENTITY_CAPABILITY_UNSUPPORTED",
            id="create_record_without_writer_unsupported",
        ),
        pytest.param(
            {"with_writer": True},
            {},
            "PATCH",
            "/v1/ui/data/demo/1",
            {"json": {"name": "beta"}},
            428,
            "ETAG_MISSING",
            id="patch_without_if_match_rejected",
        ),
        pytest.param(
            {"with_writer": True},
            {},
            "PATCH",
            "/v1/ui/data/demo/1",
            {"json": {"name": "anything"}, "headers": {"If-Match": "deadbeef"}},
            409,
            "ETAG_MISMATCH",
            id="patch_etag_mismatch_propagates_from_writer",
        ),
        pytest.param(
            {"with_writer": True, "policy": _ReadOnlyPolicy()},
            {},
            "POST",
            "/v1/ui/data/demo",
            {"json": {"name": "ok"}},
            403,
            "ENTITY_FORBIDDEN",
            id="policy_blocks_create",
        ),
        pytest.param(
            {},
            {},
            "POST",
            "/v1/ui/data/demo/delete-preview",
            {"json": {"pk_values": ["1"]}},
            400,
            "ENTITY_CAPABILITY_UNSUPPORTED",
            id="delete_preview_without_capability",
        ),
        pytest.param(
            {"with_delete": True},
            {"delete_service": _DeleteService()},
            "DELETE",
            "/v1/ui/data/demo/1",
            {"json": {"confirmation_text": "Customer", "if_match": ["etag-1"]}},
            410,
            "ENTITY_DELETE_PREVIEW_EXPIRED",
            id="delete_commit_requires_preview_token",
        ),
        pytest.param(
            None,
            {},
            "GET",
            "/v1/ui/alias/nope/abc",
            {},
            404,
            "ENTITY_UNKNOWN",
            id="alias_endpoint_404_on_unknown_entity",
        ),
    ],
)
def test_request_rejected(
    app_factory, demo, router_kwargs, method, path, request_kwargs, status, code
) -> None:
    reg = EntityRegistry() if demo is None else _registry_with_demo(**demo)[0]
    r = app_factory(reg, **router_kwargs).request(method, path, **request_kwargs)
    assert r.status_code == status
    assert r.json()["error"]["code"] == code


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
    assert body["tabs"][0]["sections"]


def test_role_profile_round_trip(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/role-profiles/demo/default")
    assert r.status_code == 200
    assert r.json()["defaultVisibleColumns"] == ["id", "name"]


@pytest.mark.parametrize(
    ("request_kwargs", "forwarded"),
    [
        pytest.param({"json": {"limit": 25}}, {"limit": 25}, id="passes_payload_through"),
        pytest.param({}, {}, id="default_empty_payload"),
    ],
)
def test_list_records(app_factory, request_kwargs, forwarded) -> None:
    reg, reader, *_ = _registry_with_demo()
    r = app_factory(reg).post("/v1/ui/data/demo/list", **request_kwargs)
    assert r.status_code == 200
    assert r.json()["total"] == 1
    assert reader.list_requests[-1] == forwarded


def test_read_record_returns_etag(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/data/demo/1")
    assert r.status_code == 200
    body = r.json()
    assert body["_etag"] == compute_etag(body["record"])


def test_create_record_validates_payload(app_factory) -> None:
    reg, _, writer, _ = _registry_with_demo(with_writer=True)
    r = app_factory(reg).post("/v1/ui/data/demo", json={"name": "a"})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "VALIDATION_FAILED"
    assert writer.create_calls == []


def test_create_record_happy_path(app_factory) -> None:
    reg, _, writer, _ = _registry_with_demo(with_writer=True)
    r = app_factory(reg).post("/v1/ui/data/demo", json={"name": "bravo", "code": "BB"})
    assert r.status_code == 201
    body = r.json()
    assert body["record"]["name"] == "bravo"
    assert body["_etag"] == compute_etag(body["record"])
    assert writer.create_calls == [{"name": "bravo", "code": "BB"}]


@pytest.mark.parametrize(
    ("patch", "policy", "status", "code"),
    [
        pytest.param({"missing": "x"}, None, 400, "ENTITY_UNKNOWN_FIELD", id="unknown_field"),
        pytest.param({"id": "x"}, None, 400, "ENTITY_FIELD_NOT_EDITABLE", id="non_editable"),
        pytest.param({"code": "lowercase"}, None, 400, "BUSINESS_KEY_INVALID", id="rule_code"),
        pytest.param({"name": "x"}, _ReadOnlyPolicy(), 403, "ENTITY_FORBIDDEN", id="policy"),
    ],
)
def test_patch_with_current_etag_rejected(app_factory, patch, policy, status, code) -> None:
    reg, *_ = _registry_with_demo(with_writer=True, policy=policy)
    client = app_factory(reg)
    etag = client.get("/v1/ui/data/demo/1").json()["_etag"]
    r = client.patch("/v1/ui/data/demo/1", json=patch, headers={"If-Match": etag})
    assert r.status_code == status
    assert r.json()["error"]["code"] == code


def test_patch_happy_path(app_factory) -> None:
    reg, _, writer, _ = _registry_with_demo(with_writer=True)
    client = app_factory(reg)
    etag = client.get("/v1/ui/data/demo/1").json()["_etag"]
    r = client.patch("/v1/ui/data/demo/1", json={"name": "alpha2"}, headers={"If-Match": etag})
    assert r.status_code == 200
    body = r.json()
    assert body["record"]["name"] == "alpha2"
    assert body["_etag"] != etag
    assert writer.patch_calls[-1][0] == "1"


def test_prefs_endpoints_validate_entity(app_factory) -> None:
    client = app_factory(EntityRegistry())
    assert client.get("/v1/ui/preferences/nope/default").status_code == 404
    assert (
        client.put("/v1/ui/preferences/nope/default", json={"preferences": {}}).status_code == 404
    )
    assert client.delete("/v1/ui/preferences/nope/default").status_code == 404


def test_captcha_endpoint_issues_challenge(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg, captcha=CaptchaService()).get("/v1/ui/security/captcha/math")
    assert r.status_code == 200
    body = r.json()
    assert "challenge_id" in body
    assert "+" in body["question"]


def test_delete_preview_happy_path(app_factory) -> None:
    reg, *_ = _registry_with_demo(with_delete=True)
    svc = _DeleteService()
    r = app_factory(reg, delete_service=svc).post(
        "/v1/ui/data/demo/delete-preview", json={"pk_values": ["1"]}
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["previewToken"] == "tok-1"
    assert body["confirmationPrompt"]["requiredText"] == "Customer"
    assert svc.preview_calls[-1]["pk_values"] == ["1"]


@pytest.mark.parametrize(
    ("body", "headers"),
    [
        pytest.param({"if_match": ["etag-1"], "preview_token": "tok-1"}, {}, id="body"),
        pytest.param({}, {"If-Match": "etag-1", "X-Delete-Preview-Token": "tok-1"}, id="headers"),
    ],
)
def test_delete_commit_takes_etag_and_token(app_factory, body, headers) -> None:
    reg, *_ = _registry_with_demo(with_delete=True)
    svc = _DeleteService()
    r = app_factory(reg, delete_service=svc).request(
        "DELETE",
        "/v1/ui/data/demo/1",
        json={"confirmation_text": "Customer", **body},
        headers=headers,
    )
    assert r.status_code == 200, r.text
    assert r.json()["deleted_count"] == 1
    assert svc.commit_calls[-1]["if_match_etags"] == ["etag-1"]
    assert svc.commit_calls[-1]["preview_token"] == "tok-1"


@pytest.mark.parametrize(
    ("with_rename", "answer_offset", "status", "code"),
    [
        pytest.param(True, 0, 200, None, id="happy"),
        pytest.param(True, 1, 400, "CAPTCHA_WRONG_ANSWER", id="wrong_captcha"),
        pytest.param(False, 0, 400, "ENTITY_CAPABILITY_UNSUPPORTED", id="without_capability"),
    ],
)
def test_rename_business_key(app_factory, with_rename, answer_offset, status, code) -> None:
    captcha = CaptchaService()
    reg, _, _, rename = _registry_with_demo(with_writer=True, with_rename=with_rename)
    ch = captcha.issue()
    r = app_factory(reg, captcha=captcha).post(
        "/v1/ui/data/demo/1/rename-business-key",
        json={
            "new_value": "ZZ",
            "captcha": {"challenge_id": ch.challenge_id, "answer": ch.answer + answer_offset},
        },
    )
    assert r.status_code == status, r.text
    if code:
        assert r.json()["error"]["code"] == code
    if rename:
        assert rename.business_key_calls == ([("1", "ZZ")] if code is None else [])


@pytest.mark.parametrize(
    ("with_rename", "pk_rename_enabled", "same_challenge", "status", "code"),
    [
        pytest.param(True, True, False, 200, None, id="happy_path"),
        pytest.param(True, False, False, 400, "PK_RENAME_NOT_ENABLED", id="requires_enabled_flag"),
        pytest.param(
            True,
            True,
            True,
            400,
            "PK_RENAME_CAPTCHA_REQUIRED_DOUBLE",
            id="requires_two_distinct_challenges",
        ),
        pytest.param(
            False, True, False, 400, "ENTITY_CAPABILITY_UNSUPPORTED", id="without_capability"
        ),
    ],
)
def test_rename_pk(
    app_factory, with_rename, pk_rename_enabled, same_challenge, status, code
) -> None:
    captcha = CaptchaService()
    reg, _, _, rename = _registry_with_demo(
        with_writer=True, with_rename=with_rename, pk_rename_enabled=pk_rename_enabled
    )
    c1 = captcha.issue()
    c2 = c1 if same_challenge else captcha.issue()
    r = app_factory(reg, captcha=captcha).post(
        "/v1/ui/data/demo/1/rename-pk",
        json={
            "new_pk": "2",
            "captcha_1": {"challenge_id": c1.challenge_id, "answer": c1.answer},
            "captcha_2": {"challenge_id": c2.challenge_id, "answer": c2.answer},
        },
    )
    assert r.status_code == status, r.text
    if code:
        assert r.json()["error"]["code"] == code
    else:
        assert rename.pk_calls == [("1", "2")]


def test_labels_endpoint_returns_locale_and_keys(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get("/v1/ui/labels/en")
    assert r.status_code == 200
    body = r.json()
    assert body["locale"] == "en"
    assert body["keys"]["customer.entity.title"] == "Customer"
    assert r.headers["ETag"]


def test_labels_endpoint_en_de_have_identical_key_sets(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    en = client.get("/v1/ui/labels/en")
    de = client.get("/v1/ui/labels/de")
    assert en.status_code == 200
    assert de.status_code == 200
    en_keys = set(en.json()["keys"])
    de_keys = set(de.json()["keys"])
    assert en_keys
    assert en_keys == de_keys, (
        f"en-only={sorted(en_keys - de_keys)} de-only={sorted(de_keys - en_keys)}"
    )


def test_labels_endpoint_region_locale_falls_back_to_language(app_factory) -> None:
    """de-DE resolves through de-DE -> de -> en; a prior bug served English for region tags."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    de_region = client.get("/v1/ui/labels/de-DE")
    assert de_region.status_code == 200
    region_keys = de_region.json()["keys"]
    assert region_keys == client.get("/v1/ui/labels/de").json()["keys"]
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
    """``scope=active`` is not a prefix filter: the full catalog with a deterministic snapshot id."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    r = client.get("/v1/ui/labels/en", params={"scope": "active"})
    assert r.status_code == 200
    body = r.json()
    assert "customer.entity.title" in body["keys"]
    assert any(k.startswith("page.") for k in body["keys"])
    assert body["snapshot_id"]
    assert body["bundle_etag"]
    assert r.headers["X-Dibaso-Snapshot"] == body["snapshot_id"]
    again = client.get("/v1/ui/labels/en", params={"scope": "active"})
    assert again.json()["snapshot_id"] == body["snapshot_id"]


def test_labels_endpoint_active_snapshot_resolver_is_per_tenant(app_factory) -> None:
    """A wired resolver makes snapshot_id the tenant's effective version, else the content hash."""
    reg, *_ = _registry_with_demo()

    async def resolver(tenant_id: str | None) -> str | None:
        return {"tenant-a": "ver-a", "tenant-b": "ver-b"}.get(tenant_id or "")

    client = app_factory(reg, active_snapshot_resolver=resolver)

    def snapshot(**headers: str):
        return client.get("/v1/ui/labels/en", params={"scope": "active"}, headers=headers)

    ra = snapshot(**{"X-Dibaso-Tenant-Id": "tenant-a"})
    assert ra.json()["snapshot_id"] == "ver-a"
    assert ra.headers["X-Dibaso-Snapshot"] == "ver-a"
    assert snapshot(**{"X-Dibaso-Tenant-Id": "tenant-b"}).json()["snapshot_id"] == "ver-b"
    assert snapshot().json()["snapshot_id"] not in ("ver-a", "ver-b")


def test_labels_endpoint_pseudo_locale_en_xa(app_factory) -> None:
    """en-XA is a derived QA pseudo-locale: bracketed values over the English key set."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    en = client.get("/v1/ui/labels/en", params={"scope": "active"}).json()["keys"]
    xa = client.get("/v1/ui/labels/en-XA", params={"scope": "active"}).json()["keys"]
    assert set(xa) == set(en)
    for k, v in xa.items():
        assert v.startswith("[") and v.endswith("]")
        assert v != en[k]


def test_i18n_miss_telemetry_accepts_events(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).post(
        "/v1/ui/telemetry/i18n-miss",
        json={
            "events": [
                {"key": "page.foo.title", "locale": "de", "owner_expected": "framework"},
                {"key": "customer.entity.title", "locale": "de"},
                {"locale": "de"},
            ]
        },
    )
    assert r.status_code == 202
    assert r.json()["accepted"] == 2


def test_i18n_miss_telemetry_rate_limited(app_factory) -> None:
    """The 61st request within the window returns 429."""
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    payload = {"events": [{"key": "page.x", "locale": "en"}]}
    for _ in range(60):
        client.post("/v1/ui/telemetry/i18n-miss", json=payload)
    last = client.post("/v1/ui/telemetry/i18n-miss", json=payload)
    assert last.status_code == 429
    assert last.json()["error"]["code"] == "UI_TELEMETRY_RATE_LIMITED"


def test_labels_endpoint_include_ownership(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    r = app_factory(reg).get(
        "/v1/ui/labels/en", params={"scope": "customer.", "include_ownership": "true"}
    )
    assert r.status_code == 200
    assert r.json()["ownership"]["customer.entity.title"] in {
        "contract_tests",
        "customer-core",
        "framework",
    }


def test_labels_endpoint_etag_304(app_factory) -> None:
    reg, *_ = _registry_with_demo()
    client = app_factory(reg)
    etag = client.get("/v1/ui/labels/en", params={"scope": "customer."}).headers["ETag"]
    second = client.get(
        "/v1/ui/labels/en", params={"scope": "customer."}, headers={"If-None-Match": etag}
    )
    assert second.status_code == 304
    assert second.headers["ETag"] == etag
