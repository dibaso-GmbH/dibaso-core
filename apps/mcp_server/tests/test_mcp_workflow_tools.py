"""MCP tools without Docker: the approve_task gate (docs/architecture/mcp_task_approval_gate.md) and error dicts instead of raised errors."""

import ast
import inspect
import uuid

import mcp_server.main as m
import pytest
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

_TASK_ID = "00000000-0000-0000-0000-000000000001"


class _Ctx:
    request_context = None


class _ExplodingPool:
    def __getattr__(self, name):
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
        calls.append({"task_id": task_id, **kwargs})
        return {"task_id": str(task_id), "status": "APPROVED"}

    monkeypatch.setattr(m.workflow_control, "approve_task", _fake)
    return calls


@pytest.mark.parametrize("value", [None, "", "0", "false", "no", "off", "garbage"])
async def test_approve_task_disabled_unless_explicitly_enabled(
    value, approval_flag, exploding_pool, spy_approve, dev_auth
):
    dev_auth("HUMAN")
    approval_flag(value)

    out = await m.approve_task(_Ctx(), task_id=str(uuid.uuid4()))

    assert out["error_code"] == "MCP_TASK_APPROVAL_DISABLED"
    assert "DIBASO_MCP_ALLOW_TASK_APPROVAL" in out["error"]
    assert spy_approve == []


async def test_approve_task_disabled_check_runs_before_auth(
    approval_flag, exploding_pool, spy_approve, monkeypatch
):
    approval_flag(None)

    async def _no_auth(*_a, **_k):
        raise AssertionError("auth must not run when approval is disabled")

    monkeypatch.setattr(m, "_ctx_security", _no_auth)
    out = await m.approve_task(_Ctx(), task_id=str(uuid.uuid4()))
    assert out["error_code"] == "MCP_TASK_APPROVAL_DISABLED"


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


@pytest.mark.parametrize("value", ["1", "true", "yes", "on", "TRUE"])
async def test_approve_task_enabled_delegates_to_shared_control_with_mcp_channel(
    value, approval_flag, exploding_pool, spy_approve, dev_auth, monkeypatch
):
    records: list[dict] = []

    async def _record(pool, ctx, **record):
        records.append(record)

    async def _released(pool, ctx):
        return set()

    monkeypatch.setattr(m, "record_clearance", _record)
    monkeypatch.setattr(m, "active_releases", _released)
    dev_auth("HUMAN")
    approval_flag(value)
    task_id = uuid.uuid4()

    out = await m.approve_task(_Ctx(), task_id=str(task_id), reason="ok", evidence_ref="ev-1")

    assert out == {"task_id": str(task_id), "status": "APPROVED"}
    assert spy_approve == [
        {"task_id": task_id, "reason": "ok", "evidence_ref": "ev-1", "channel": "mcp"}
    ]
    assert records == [
        {
            "purpose": "mcp_tool",
            "name": "approve_task",
            "zone": "EXTERNAL",
            "mode": "observe",
            "client": None,
            "columns": {
                "workflow.biz_task_instance.task_id": {
                    "classification": "INTERNAL",
                    "level": "CLEAR",
                    "count": 1,
                },
                "workflow.biz_task_instance.status": {
                    "classification": "INTERNAL",
                    "level": "CLEAR",
                    "count": 1,
                },
            },
            "withheld": [],
        }
    ]


@pytest.mark.parametrize(
    ("control_fn", "tool", "kwargs", "raised", "returned", "detail"),
    [
        (
            "approve_task",
            "approve_task",
            {"task_id": _TASK_ID},
            "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN",
            "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN",
            "segregation",
        ),
        (
            "approve_task",
            "approve_task",
            {"task_id": _TASK_ID},
            "WF_TASK_NOT_FOUND",
            "MCP_TASK_NOT_FOUND",
            _TASK_ID,
        ),
        (
            "start_run",
            "start_workflow",
            {"slug": "nope"},
            "WF_DEFINITION_NOT_FOUND",
            "MCP_DEFINITION_NOT_FOUND",
            "nope",
        ),
    ],
)
async def test_control_errors_map_to_mcp_codes(
    control_fn,
    tool,
    kwargs,
    raised,
    returned,
    detail,
    approval_flag,
    exploding_pool,
    dev_auth,
    monkeypatch,
):
    dev_auth("HUMAN")
    approval_flag("1")

    async def _raise(*_a, **_k):
        raise AppError(raised, meta={"approver": "alice", "state": "WAITING_APPROVAL"})

    monkeypatch.setattr(m.workflow_control, control_fn, _raise)
    out = await getattr(m, tool)(_Ctx(), **kwargs)
    assert out["error_code"] == returned
    assert detail in out["error"]


@pytest.mark.parametrize(
    ("tool", "kwargs"),
    [
        ("approve_task", {"task_id": "bad"}),
        ("get_workflow_status", {"run_id": "bad"}),
        ("rewind_run", {"run_id": "bad", "from_node_key": "n"}),
        ("add_workflow_comment", {"run_id": "bad", "body_markdown": "x"}),
        ("customer_resolve_duplicate", {"response_id": "bad", "decision": "cancel"}),
    ],
)
async def test_tools_reject_malformed_ids(
    tool, kwargs, approval_flag, exploding_pool, spy_approve, dev_auth
):
    dev_auth("HUMAN")
    approval_flag("1")
    out = await getattr(m, tool)(_Ctx(), **kwargs)
    assert out["error_code"] == "VALIDATION_INVALID_REQUEST"
    assert spy_approve == []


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


def test_no_tool_returns_raw_error_dict_without_error_code():
    offenders = [
        node.lineno
        for node in ast.walk(ast.parse(inspect.getsource(m)))
        if isinstance(node, ast.Dict)
        and "error" in {k.value for k in node.keys if isinstance(k, ast.Constant)}
        and "error_code" not in {k.value for k in node.keys if isinstance(k, ast.Constant)}
    ]
    assert offenders == [], f"raw error dicts at lines {offenders}; use _mcp_error"


def test_approval_gate_defaults_off():
    assert m.MCP_TASK_APPROVAL_SETTING == "DIBASO_MCP_ALLOW_TASK_APPROVAL"
    assert "get_bool(MCP_TASK_APPROVAL_SETTING, False)" in inspect.getsource(
        m.mcp_task_approval_enabled
    ), "read docs/architecture/mcp_task_approval_gate.md before changing the default"
    assert frozenset({"HUMAN"}) == m._MCP_APPROVER_PRINCIPAL_TYPES
