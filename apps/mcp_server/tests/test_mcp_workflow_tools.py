"""Unit tests for the MCP workflow tools and MCP error-result convention.

Covers the MCP task-approval gate (docs/architecture/mcp_task_approval_gate.md):

- ``approve_task`` is OFF by default and fails closed BEFORE auth / DB access;
- only HUMAN principals may approve when it is enabled;
- approval delegates to the shared ``dibaso_workflows.control.approve_task``
  (segregation of duties, decision record, run resume) with ``channel='mcp'``.

Also locks the MCP result convention (``error_code`` + localised ``error``,
never raised) for every tool in ``mcp_server.main``. No Docker required — the
DB-backed paths are covered by
tests/integration/test_mcp_workflow_tools_integration.py.
"""

from __future__ import annotations

import ast
import inspect
import uuid

import mcp_server.main as m
import pytest
from dibaso_common.errors import AppError


class _Ctx:
    request_context = None


class _ExplodingPool:
    """Fails the test if a tool touches the DB when it must not."""

    def __getattr__(self, name):  # pragma: no cover - only hit on regression
        raise AssertionError(f"pool must not be used (accessed {name!r})")


@pytest.fixture
def dev_auth(monkeypatch):
    def _set(principal_type: str = "HUMAN"):
        monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
        monkeypatch.setenv("DIBASO_DEV_TENANT_ID", str(uuid.uuid4()))
        monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", str(uuid.uuid4()))
        monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_TYPE", principal_type)

    return _set


@pytest.fixture
def exploding_pool(monkeypatch):
    monkeypatch.setattr(m, "_pool", _ExplodingPool())


@pytest.fixture
def approval_flag(monkeypatch):
    def _set(value: str | None):
        if value is None:
            monkeypatch.delenv(m.MCP_TASK_APPROVAL_SETTING, raising=False)
        else:
            monkeypatch.setenv(m.MCP_TASK_APPROVAL_SETTING, value)

    return _set


@pytest.fixture
def spy_approve(monkeypatch):
    calls: list[dict] = []

    async def _fake(pool, ctx, task_id, **kwargs):
        calls.append({"ctx": ctx, "task_id": task_id, **kwargs})
        return {"task_id": str(task_id), "status": "APPROVED"}

    monkeypatch.setattr(m.workflow_control, "approve_task", _fake)
    return calls


# ── Gate 1: operator opt-in (default OFF) ──────────────────────────────────


@pytest.mark.parametrize("value", [None, "", "0", "false", "no", "off", "garbage"])
async def test_approve_task_disabled_unless_explicitly_enabled(
    value, approval_flag, exploding_pool, spy_approve, dev_auth
):
    dev_auth("HUMAN")
    approval_flag(value)

    out = await m.approve_task(_Ctx(), task_id=str(uuid.uuid4()))

    assert out["error_code"] == "MCP_TASK_APPROVAL_DISABLED"
    assert "DIBASO_MCP_ALLOW_TASK_APPROVAL" in out["error"]
    assert spy_approve == []  # shared approval never reached; pool never touched


async def test_approve_task_disabled_check_runs_before_auth(
    approval_flag, exploding_pool, spy_approve, monkeypatch
):
    approval_flag(None)

    async def _no_auth(*_a, **_k):  # pragma: no cover - only hit on regression
        raise AssertionError("auth must not run when approval is disabled")

    monkeypatch.setattr(m, "_ctx_security", _no_auth)
    out = await m.approve_task(_Ctx(), task_id=str(uuid.uuid4()))
    assert out["error_code"] == "MCP_TASK_APPROVAL_DISABLED"


# ── Gate 2: human principals only ──────────────────────────────────────────


@pytest.mark.parametrize("principal_type", ["AGENT", "VENDOR", "CUSTOMER", "SYSTEM"])
async def test_approve_task_rejects_non_human_principals(
    principal_type, approval_flag, exploding_pool, spy_approve, dev_auth
):
    dev_auth(principal_type)
    approval_flag("1")

    out = await m.approve_task(_Ctx(), task_id=str(uuid.uuid4()))

    assert out["error_code"] == "MCP_TASK_APPROVAL_PRINCIPAL_FORBIDDEN"
    assert principal_type in out["error"]
    assert spy_approve == []


# ── Gate 3: shared control plane ───────────────────────────────────────────


@pytest.mark.parametrize("value", ["1", "true", "yes", "on", "TRUE"])
async def test_approve_task_enabled_delegates_to_shared_control_with_mcp_channel(
    value, approval_flag, exploding_pool, spy_approve, dev_auth
):
    dev_auth("HUMAN")
    approval_flag(value)
    task_id = uuid.uuid4()

    out = await m.approve_task(_Ctx(), task_id=str(task_id), reason="ok", evidence_ref="ev-1")

    assert out == {"task_id": str(task_id), "status": "APPROVED"}
    assert len(spy_approve) == 1
    call = spy_approve[0]
    assert call["task_id"] == task_id
    assert call["channel"] == "mcp"
    assert call["reason"] == "ok"
    assert call["evidence_ref"] == "ev-1"


async def test_approve_task_surfaces_self_approval_forbidden(
    approval_flag, exploding_pool, dev_auth, monkeypatch
):
    dev_auth("HUMAN")
    approval_flag("1")

    async def _deny(*_a, **_k):
        raise AppError("WF_APPROVAL_SELF_APPROVAL_FORBIDDEN", meta={"approver": "alice"})

    monkeypatch.setattr(m.workflow_control, "approve_task", _deny)
    out = await m.approve_task(_Ctx(), task_id=str(uuid.uuid4()))
    assert out["error_code"] == "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN"


async def test_approve_task_not_found_maps_to_mcp_code(
    approval_flag, exploding_pool, dev_auth, monkeypatch
):
    dev_auth("HUMAN")
    approval_flag("1")
    task_id = str(uuid.uuid4())

    async def _missing(*_a, **_k):
        raise AppError("WF_TASK_NOT_FOUND", meta={"state": "WAITING_APPROVAL"})

    monkeypatch.setattr(m.workflow_control, "approve_task", _missing)
    out = await m.approve_task(_Ctx(), task_id=task_id)
    assert out["error_code"] == "MCP_TASK_NOT_FOUND"
    assert task_id in out["error"]


async def test_approve_task_rejects_malformed_task_id(
    approval_flag, exploding_pool, spy_approve, dev_auth
):
    dev_auth("HUMAN")
    approval_flag("1")
    out = await m.approve_task(_Ctx(), task_id="not-a-uuid")
    assert out["error_code"] == "VALIDATION_INVALID_REQUEST"
    assert spy_approve == []


# ── Other workflow tools ───────────────────────────────────────────────────


async def test_start_workflow_unknown_slug_maps_to_mcp_code(exploding_pool, dev_auth, monkeypatch):
    dev_auth("HUMAN")

    async def _missing(*_a, **_k):
        raise AppError("WF_DEFINITION_NOT_FOUND", meta={"slug": "nope"})

    monkeypatch.setattr(m.workflow_control, "start_run", _missing)
    out = await m.start_workflow(_Ctx(), slug="nope")
    assert out["error_code"] == "MCP_DEFINITION_NOT_FOUND"
    assert "nope" in out["error"]


@pytest.mark.parametrize(
    ("tool", "kwargs"),
    [
        ("get_workflow_status", {"run_id": "bad"}),
        ("rewind_run", {"run_id": "bad", "from_node_key": "n"}),
        ("add_workflow_comment", {"run_id": "bad", "body_markdown": "x"}),
        ("customer_resolve_duplicate", {"response_id": "bad", "decision": "cancel"}),
    ],
)
async def test_tools_reject_malformed_ids(tool, kwargs, exploding_pool, dev_auth):
    dev_auth("HUMAN")
    out = await getattr(m, tool)(_Ctx(), **kwargs)
    assert out["error_code"] == "VALIDATION_INVALID_REQUEST"


@pytest.mark.parametrize(
    ("tool", "kwargs"),
    [
        ("start_workflow", {"slug": "s"}),
        ("get_workflow_status", {"run_id": str(uuid.uuid4())}),
        ("list_pending_approvals", {}),
        ("rewind_run", {"run_id": str(uuid.uuid4()), "from_node_key": "n"}),
        ("add_workflow_comment", {"run_id": str(uuid.uuid4()), "body_markdown": "x"}),
        ("customer_search", {"query": "x"}),
        ("check_inventory_levels", {"item_id": "x"}),
    ],
)
async def test_tools_return_db_not_ready_instead_of_raising(tool, kwargs, monkeypatch):
    monkeypatch.setattr(m, "_pool", None)
    out = await getattr(m, tool)(_Ctx(), **kwargs)
    assert out["error_code"] == "DB_NOT_READY"


async def test_error_message_is_localised(approval_flag, exploding_pool, monkeypatch):
    from dibaso_common.security.security_context import SecurityContext

    async def _german_agent(*_a, **_k):
        return SecurityContext(
            subject="bot",
            tenant_id=uuid.uuid4(),
            principal_id=None,
            principal_type="AGENT",
            roles=frozenset(),
            claims={},
            locale="de-DE",
        )

    monkeypatch.setattr(m, "_ctx_security", _german_agent)
    approval_flag("1")
    out = await m.approve_task(_Ctx(), task_id=str(uuid.uuid4()))
    assert out["error_code"] == "MCP_TASK_APPROVAL_PRINCIPAL_FORBIDDEN"
    assert "menschliche" in out["error"]


# ── Source guards ──────────────────────────────────────────────────────────


def test_no_tool_returns_raw_error_dict_without_error_code():
    """Every ``{'error': ...}`` literal in mcp_server.main must also carry
    ``error_code`` (error-handling-rules §4). Use ``_mcp_error``."""
    tree = ast.parse(inspect.getsource(m))
    offenders = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            keys = {k.value for k in node.keys if isinstance(k, ast.Constant)}
            if "error" in keys and "error_code" not in keys:
                offenders.append(node.lineno)
    assert offenders == [], f"raw error dicts at lines {offenders}"


def test_approval_gate_defaults_off():
    """Changing this default re-opens AI-driven approval on every install.
    Read docs/architecture/mcp_task_approval_gate.md first."""
    assert m.MCP_TASK_APPROVAL_SETTING == "DIBASO_MCP_ALLOW_TASK_APPROVAL"
    src = inspect.getsource(m.mcp_task_approval_enabled)
    assert "get_bool(MCP_TASK_APPROVAL_SETTING, False)" in src
    assert frozenset({"HUMAN"}) == m._MCP_APPROVER_PRINCIPAL_TYPES
