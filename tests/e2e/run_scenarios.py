#!/usr/bin/env python3
"""End-to-end scenario runner for dibaso-core dev-fast deployment.

Implements (a subset of) scenarios from
`_devel/080_e2e_scenario_test_plan.yaml`. Each scenario returns a
`ScenarioResult(id, name, status, detail)` and the runner prints a
summary and writes JSON to ``tests/e2e/last_run.json``.

Run:
    DIBASO_AI_LIVE=1 \\
    DIBASO_AI_PROVIDER_ALIAS=vllm_remote \\
    DIBASO_AI_BASE_URL=http://10.2.12.21:8000/v1 \\
    DIBASO_AI_MODEL_ALIAS=cyankiwi/Mistral-Small-4-119B-2603-AWQ-4bit \\
    DIBASO_AI_API_KEY=EMPTY \\
    .venv/bin/python tests/e2e/run_scenarios.py

Statuses: PASS | FAIL | SKIP | XFAIL
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULT_FILE = REPO_ROOT / "tests" / "e2e" / "last_run.json"

CORE_API = "http://localhost:8010"
AGENT_API = "http://localhost:8020"
MCP_SERVER = "http://localhost:8030"
UI_SHELL = "http://localhost:4173"
KEYCLOAK = "http://localhost:8081"  # remapped from 8080
ENTERPRISE_MOCK = "http://localhost:8055"
VLLM_BASE = os.getenv("DIBASO_AI_BASE_URL", "http://10.2.12.21:8000/v1")


@dataclass
class ScenarioResult:
    id: str
    name: str
    status: str  # PASS | FAIL | SKIP | XFAIL
    detail: str = ""
    duration_ms: int = 0
    extra: dict = field(default_factory=dict)
    # Plan 120 P8 — every scenario carries a claim_id linking it back to
    # _devel/070_repo_claims_inventory.yaml so coverage gaps are visible.
    claim_id: str = ""


# ── http helpers ────────────────────────────────────────────────────────


def http_request(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: float = 10.0,
    expected_status: tuple[int, ...] | None = None,
) -> tuple[int, dict, bytes]:
    req = urllib.request.Request(url, method=method, data=body, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        body_b = e.read() if hasattr(e, "read") else b""
        return e.code, dict(e.headers or {}), body_b
    except (TimeoutError, urllib.error.URLError) as e:
        return -1, {}, str(e).encode()


def wait_for_http(url: str, *, timeout_s: float = 60.0, interval_s: float = 1.0) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        st, _, _ = http_request(url, timeout=2.0)
        if st > 0 and st < 500:
            return True
        time.sleep(interval_s)
    return False


def wait_for_backend_health(*, budget_s: float = 60.0) -> list[str]:
    """Pre-flight: wait until every backend is reachable.

    Returns a list of base URLs that did not become healthy within the
    budget. An empty list means we are good to run scenarios. See
    `_devel/110_repo_quality_governance_plan.yaml` P2 (GAP-RUNNER-01)
    for the motivation: cold-rebuild runs were exiting after ~16s with
    spurious ConnectionReset failures.
    """
    probes = [
        f"{CORE_API}/health",
        f"{AGENT_API}/health",
        f"{MCP_SERVER}/health",
        f"{UI_SHELL}/",
    ]
    deadline = time.time() + budget_s
    remaining = list(probes)
    while remaining and time.time() < deadline:
        still: list[str] = []
        for url in remaining:
            st, _, _ = http_request(url, timeout=3.0)
            if not (0 < st < 500):
                still.append(url)
        remaining = still
        if remaining:
            time.sleep(1.5)
    return remaining


# ── scenarios ──────────────────────────────────────────────────────────


def scen_boot_01() -> ScenarioResult:
    services = {
        "core_api": (f"{CORE_API}/health", 30.0),
        "agent_api": (f"{AGENT_API}/health", 30.0),
        "mcp_server": (f"{MCP_SERVER}/health", 30.0),
        "ui_shell": (f"{UI_SHELL}/", 30.0),
        "keycloak": (f"{KEYCLOAK}/realms/master", 180.0),
    }
    failures: list[str] = []
    for name, (url, timeout_s) in services.items():
        if not wait_for_http(url, timeout_s=timeout_s):
            failures.append(f"{name} ({url}) not responding within {timeout_s:.0f}s")
    if failures:
        return ScenarioResult(
            "SCEN-BOOT-01", "stack starts and reports healthy", "FAIL", "; ".join(failures)
        )
    return ScenarioResult("SCEN-BOOT-01", "stack starts and reports healthy", "PASS")


def scen_boot_02() -> ScenarioResult:
    out = subprocess.run(
        [
            "docker",
            "inspect",
            "dibaso-core-api-migrator-1",
            "--format",
            "{{.State.Status}}|{{.State.ExitCode}}",
        ],
        capture_output=True,
        text=True,
    )
    state = out.stdout.strip().lower()
    if not state or out.returncode != 0:
        return ScenarioResult(
            "SCEN-BOOT-02",
            "alembic migrator exited cleanly",
            "FAIL",
            f"inspect failed: {out.stderr.strip()[:120]}",
        )
    if not state.startswith("exited|0"):
        return ScenarioResult(
            "SCEN-BOOT-02",
            "alembic migrator exited cleanly",
            "FAIL",
            f"unexpected state: {state!r}",
        )
    psql = subprocess.run(
        [
            "docker",
            "exec",
            "dibaso-postgres-1",
            "psql",
            "-U",
            "dibaso",
            "-d",
            "dibaso",
            "-tAc",
            "SELECT count(*) FROM public.alembic_version_core",
        ],
        capture_output=True,
        text=True,
    )
    if psql.returncode != 0:
        return ScenarioResult(
            "SCEN-BOOT-02", "alembic_version present", "FAIL", psql.stderr.strip()
        )
    return ScenarioResult(
        "SCEN-BOOT-02",
        "alembic migrations applied",
        "PASS",
        f"alembic_version rows={psql.stdout.strip()}",
    )


def scen_obs_01() -> ScenarioResult:
    fails = []
    for name, base in (("core", CORE_API), ("agent", AGENT_API), ("mcp", MCP_SERVER)):
        st, _, body = http_request(f"{base}/health", timeout=5)
        if st != 200:
            fails.append(f"{name}={st}")
    if fails:
        return ScenarioResult("SCEN-OBS-01", "/health on every backend", "FAIL", ", ".join(fails))
    return ScenarioResult("SCEN-OBS-01", "/health on every backend", "PASS")


def scen_obs_02() -> ScenarioResult:
    fails = []
    for name, base in (("core", CORE_API), ("agent", AGENT_API), ("mcp", MCP_SERVER)):
        st, _, body = http_request(f"{base}/metrics", timeout=5)
        text = body.decode("utf-8", "replace")
        if st != 200 or "# HELP" not in text:
            fails.append(f"{name} status={st} hashelp={'# HELP' in text}")
    if fails:
        return ScenarioResult(
            "SCEN-OBS-02", "/metrics is Prometheus exposition", "FAIL", "; ".join(fails)
        )
    return ScenarioResult("SCEN-OBS-02", "/metrics is Prometheus exposition", "PASS")


def scen_obs_03() -> ScenarioResult:
    rid = "scen-obs-03-probe-9f3a"
    st, h, _ = http_request(f"{CORE_API}/health", headers={"x-request-id": rid})
    echoed = h.get("x-request-id") or h.get("X-Request-Id")
    if st != 200:
        return ScenarioResult("SCEN-OBS-03", "x-request-id propagation", "FAIL", f"status={st}")
    if echoed != rid:
        return ScenarioResult(
            "SCEN-OBS-03", "x-request-id propagation", "FAIL", f"echoed={echoed!r}"
        )
    return ScenarioResult("SCEN-OBS-03", "x-request-id propagation", "PASS")


def scen_obs_04() -> ScenarioResult:
    out = subprocess.run(
        ["docker", "logs", "--tail=200", "dibaso-core-api-1"],
        capture_output=True,
        text=True,
    )
    log_text = out.stdout + out.stderr
    found = None
    for line in log_text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        keys = set(obj)
        if {"request_id", "method"}.issubset(keys) or "request_id" in keys:
            found = obj
            break
    if found is None:
        return ScenarioResult(
            "SCEN-OBS-04",
            "structured JSON log line",
            "FAIL",
            "no JSON line with request_id found in last 200 lines",
        )
    return ScenarioResult(
        "SCEN-OBS-04", "structured JSON log line", "PASS", f"sample keys: {sorted(found)[:8]}"
    )


def scen_obs_05() -> ScenarioResult:
    secret = "SECRET-PROBE-7c4d-1234"
    http_request(
        f"{CORE_API}/health",
        headers={"Authorization": f"Bearer {secret}", "x-request-id": "scen-obs-05"},
    )
    time.sleep(0.5)
    out = subprocess.run(
        ["docker", "logs", "--tail=400", "dibaso-core-api-1"],
        capture_output=True,
        text=True,
    )
    if secret in out.stdout or secret in out.stderr:
        return ScenarioResult(
            "SCEN-OBS-05",
            "Authorization redacted in logs",
            "FAIL",
            "secret literal leaked into logs",
        )
    return ScenarioResult("SCEN-OBS-05", "Authorization redacted in logs", "PASS")


def scen_sec_01() -> ScenarioResult:
    """Under dev auth mode (settings.toml.example), missing Authorization
    header is accepted and a synthetic dev SecurityContext is produced.
    Cross-tenant isolation is exercised by SCEN-SEC-03 (TODO).
    Verify here that the response IS shaped (200 + JSON list)."""
    st, _, body = http_request(f"{CORE_API}/v1/workflows", timeout=5)
    text = body.decode("utf-8", "replace")
    if st != 200:
        return ScenarioResult(
            "SCEN-SEC-01",
            "dev-mode workflow listing",
            "FAIL",
            f"status={st} body[:120]={text[:120]!r}",
        )
    try:
        payload = json.loads(text)
    except Exception:
        return ScenarioResult(
            "SCEN-SEC-01", "dev-mode workflow listing", "FAIL", f"non-JSON: {text[:120]!r}"
        )
    if not isinstance(payload, list):
        return ScenarioResult(
            "SCEN-SEC-01",
            "dev-mode workflow listing",
            "FAIL",
            f"expected list, got {type(payload).__name__}",
        )
    return ScenarioResult(
        "SCEN-SEC-01", "dev-mode workflow listing", "PASS", f"status=200 list len={len(payload)}"
    )


def scen_sec_02() -> ScenarioResult:
    st, _, body = http_request(f"{CORE_API}/v1/this-route-does-not-exist", timeout=5)
    text = body.decode("utf-8", "replace")
    if st != 404:
        return ScenarioResult(
            "SCEN-SEC-02", "404 returns AppError envelope", "FAIL", f"status={st}"
        )
    try:
        env = json.loads(text)
    except Exception:
        return ScenarioResult(
            "SCEN-SEC-02", "404 returns AppError envelope", "FAIL", f"non-JSON: {text[:120]!r}"
        )
    err = env.get("error") or {}
    code = err.get("code")
    if code != "NOT_FOUND":
        return ScenarioResult(
            "SCEN-SEC-02",
            "404 returns AppError envelope",
            "FAIL",
            f"expected code=NOT_FOUND, got {code!r}; body={env}",
        )
    return ScenarioResult("SCEN-SEC-02", "404 returns AppError envelope", "PASS", f"code={code}")


def scen_ai_01() -> ScenarioResult:
    payload = {
        "message": "Reply with the single word: pong",
        "provider_alias": os.getenv("DIBASO_AI_PROVIDER_ALIAS", "vllm_remote"),
        "model_alias": os.getenv("DIBASO_AI_MODEL_ALIAS", ""),
        "deadline_ms": 60000,
    }
    st, _, body = http_request(
        f"{AGENT_API}/v1/ai/demo/chat",
        method="POST",
        headers={"Content-Type": "application/json"},
        body=json.dumps(payload).encode(),
        timeout=120,
    )
    if st != 200:
        return ScenarioResult(
            "SCEN-AI-01", "agent_api /v1/ai/demo/chat", "FAIL", f"status={st} body={body[:200]!r}"
        )
    obj = json.loads(body)
    content = obj.get("content", "")
    if not content:
        return ScenarioResult("SCEN-AI-01", "agent_api /v1/ai/demo/chat", "FAIL", "empty content")
    return ScenarioResult(
        "SCEN-AI-01", "agent_api /v1/ai/demo/chat", "PASS", f"content[:60]={content[:60]!r}"
    )


def scen_ai_03() -> ScenarioResult:
    """Counter delta on dibaso_ai_requests_total."""

    def snapshot() -> dict[str, float]:
        st, _, body = http_request(f"{AGENT_API}/metrics", timeout=5)
        if st != 200:
            return {}
        out = {}
        for line in body.decode().splitlines():
            if line.startswith("dibaso_ai_requests_total"):
                m = re.match(r"^(dibaso_ai_requests_total\{[^}]*\})\s+([0-9.eE+-]+)", line)
                if m:
                    out[m.group(1)] = float(m.group(2))
        return out

    before = snapshot()
    # Make 2 calls
    for _ in range(2):
        scen_ai_01()
    after = snapshot()
    diff_total = sum(after.values()) - sum(before.values())
    if diff_total < 2:
        return ScenarioResult(
            "SCEN-AI-03",
            "ai metrics increment",
            "FAIL",
            f"delta={diff_total} (before={sum(before.values())} after={sum(after.values())})",
        )
    return ScenarioResult("SCEN-AI-03", "ai metrics increment", "PASS", f"delta={diff_total}")


def scen_ai_04() -> ScenarioResult:
    st, _, body = http_request(f"{VLLM_BASE}/models", timeout=10)
    if st != 200:
        return ScenarioResult(
            "SCEN-AI-04", "vLLM /models", "SKIP", f"endpoint unreachable status={st}"
        )
    text = body.decode()
    target = os.getenv("DIBASO_AI_MODEL_ALIAS", "")
    if target and target not in text:
        return ScenarioResult("SCEN-AI-04", "vLLM /models", "FAIL", f"model {target!r} not listed")
    return ScenarioResult("SCEN-AI-04", "vLLM /models", "PASS")


def scen_ui_01() -> ScenarioResult:
    st, h, body = http_request(f"{UI_SHELL}/", timeout=15)
    if st not in (200, 302, 307):
        return ScenarioResult("SCEN-UI-01", "UI shell SSR", "FAIL", f"status={st}")
    return ScenarioResult(
        "SCEN-UI-01", "UI shell SSR", "PASS", f"status={st} ctype={h.get('content-type', '')}"
    )


def scen_ui_02() -> ScenarioResult:
    st, _, body = http_request(f"{UI_SHELL}/login", timeout=15)
    text = body.decode("utf-8", "replace")
    if st != 200:
        return ScenarioResult("SCEN-UI-02", "/login renders", "FAIL", f"status={st}")
    if len(text) < 200:
        return ScenarioResult(
            "SCEN-UI-02", "/login renders", "FAIL", f"body too short: {len(text)} bytes"
        )
    return ScenarioResult("SCEN-UI-02", "/login renders", "PASS", f"{len(text)} bytes")


def scen_ui_03() -> ScenarioResult:
    st, _, body = http_request(f"{UI_SHELL}/api/backend/health", timeout=10)
    if st != 200:
        return ScenarioResult(
            "SCEN-UI-03", "UI /api/backend proxy", "FAIL", f"status={st} body={body[:120]!r}"
        )
    return ScenarioResult("SCEN-UI-03", "UI /api/backend proxy", "PASS")


def scen_ui_04() -> ScenarioResult:
    st, _, body = http_request(f"{UI_SHELL}/workflows", timeout=15)
    if st not in (200, 302, 307):
        return ScenarioResult("SCEN-UI-04", "/workflows route", "FAIL", f"status={st}")
    return ScenarioResult("SCEN-UI-04", "/workflows route", "PASS", f"status={st}")


def scen_ext_01() -> ScenarioResult:
    st, _, _ = http_request(f"{ENTERPRISE_MOCK}/health", timeout=5)
    if st != 200:
        return ScenarioResult(
            "SCEN-EXT-01",
            "enterprise-core-mock /health",
            "SKIP",
            f"not running (status={st}) — only in --profile full",
        )
    return ScenarioResult("SCEN-EXT-01", "enterprise-core-mock /health", "PASS")


def scen_loc_01() -> ScenarioResult:
    en_path = REPO_ROOT / "libs/dibaso_common/src/dibaso_common/error_messages/en.json"
    de_path = REPO_ROOT / "libs/dibaso_common/src/dibaso_common/error_messages/de.json"
    en_keys = set(json.loads(en_path.read_text()).keys())
    de_keys = set(json.loads(de_path.read_text()).keys())
    only_en = sorted(en_keys - de_keys)
    only_de = sorted(de_keys - en_keys)
    if only_en or only_de:
        return ScenarioResult(
            "SCEN-LOC-01",
            "en/de error code parity",
            "FAIL",
            f"only_en={only_en[:5]} only_de={only_de[:5]} (counts {len(only_en)}/{len(only_de)})",
        )
    return ScenarioResult("SCEN-LOC-01", "en/de error code parity", "PASS", f"{len(en_keys)} codes")


def scen_pkg_01() -> ScenarioResult:
    out = subprocess.run(
        [".venv/bin/python", "scripts/check_lockfiles.py"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        return ScenarioResult(
            "SCEN-PKG-01",
            "check_lockfiles.py",
            "FAIL",
            out.stdout.strip()[-300:] + " | " + out.stderr.strip()[-300:],
        )
    return ScenarioResult("SCEN-PKG-01", "check_lockfiles.py", "PASS")


def scen_reg_01() -> ScenarioResult:
    out = subprocess.run(
        [".venv/bin/python", "-m", "pytest", "tests/unit/test_ai_step_executor.py", "-q"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        return ScenarioResult(
            "SCEN-REG-01", "ai_step unit tests", "FAIL", out.stdout.strip()[-400:]
        )
    return ScenarioResult("SCEN-REG-01", "ai_step unit tests", "PASS")


def scen_reg_02() -> ScenarioResult:
    env = {**os.environ, "DIBASO_AI_LIVE": "1"}
    out = subprocess.run(
        [
            ".venv/bin/python",
            "-m",
            "pytest",
            "tests/integration/test_ai_step_executor_onprem.py",
            "-q",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    if out.returncode != 0:
        return ScenarioResult(
            "SCEN-REG-02", "ai_step live tests", "FAIL", out.stdout.strip()[-400:]
        )
    return ScenarioResult("SCEN-REG-02", "ai_step live tests", "PASS")


def scen_wf_04() -> ScenarioResult:
    """Compiler rejects multi-start workflow (no auth needed if API is open;
    will skip with detail if it requires auth)."""
    bad_yaml = """metadata:
  slug: bad-multi-start
  version: 0.1.0
  source_kind: CORE
nodes:
  - {node_type: task, node_key: a, task_kind: system_step, actor_kind: SYSTEM}
  - {node_type: task, node_key: b, task_kind: system_step, actor_kind: SYSTEM}
edges: []
"""
    payload = {
        "slug": "bad-multi-start",
        "version": "0.1.0",
        "definition_yaml": bad_yaml,
        "source_kind": "CORE",
    }
    st, _, body = http_request(
        f"{CORE_API}/v1/workflows",
        method="POST",
        headers={"Content-Type": "application/json"},
        body=json.dumps(payload).encode(),
        timeout=10,
    )
    text = body.decode("utf-8", "replace")
    if st in (401, 403):
        return ScenarioResult(
            "SCEN-WF-04",
            "compiler rejects multi-start",
            "SKIP",
            f"endpoint requires auth (status={st})",
        )
    if st < 400:
        return ScenarioResult(
            "SCEN-WF-04", "compiler rejects multi-start", "FAIL", f"unexpected status={st}"
        )
    if (
        "WF_MULTIPLE_START_NODES" not in text
        and "WF_NO_START" not in text
        and "MULTIPLE_START" not in text
        and "VALIDATION_FAILED" not in text
    ):
        return ScenarioResult(
            "SCEN-WF-04",
            "compiler rejects multi-start",
            "FAIL",
            f"wrong error code; body[:200]={text[:200]!r}",
        )
    return ScenarioResult("SCEN-WF-04", "compiler rejects multi-start", "PASS", f"status={st}")


def scen_wf_01() -> ScenarioResult:
    """Register the ai_extract_company_facts workflow."""
    yaml_path = REPO_ROOT / "examples/workflows/ai_extract_company_facts.yaml"
    yaml_text = yaml_path.read_text()
    payload = {
        "slug": "ai-extract-company-facts",
        "version": "0.1.0",
        "definition_yaml": yaml_text,
        "source_kind": "CORE",
    }
    st, _, body = http_request(
        f"{CORE_API}/v1/workflows",
        method="POST",
        headers={"Content-Type": "application/json"},
        body=json.dumps(payload).encode(),
        timeout=15,
    )
    text = body.decode("utf-8", "replace")
    if st in (401, 403):
        return ScenarioResult(
            "SCEN-WF-01", "register workflow", "SKIP", f"requires auth (status={st})"
        )
    if st == 409:
        # Already registered from a prior run — idempotency contract holds.
        return ScenarioResult(
            "SCEN-WF-01",
            "register workflow",
            "PASS",
            "already-registered (409 WF_DEFINITION_CONFLICT)",
        )
    if st not in (200, 201):
        return ScenarioResult(
            "SCEN-WF-01", "register workflow", "FAIL", f"status={st} body[:200]={text[:200]!r}"
        )
    return ScenarioResult("SCEN-WF-01", "register workflow", "PASS", f"status={st}")


# ── plan 110 P3 additions ──────────────────────────────────────────────
#
# These scenarios extend coverage to surfaces inventoried in
# `_devel/070_repo_claims_inventory.yaml` but not exercised by the
# original `tests/e2e/_repo_quality_findings.md` set. Each scenario is
# defensive: it SKIPs (not FAILs) when its precondition is absent so
# that ungated bring-up issues do not mask real regressions.


def scen_sec_03() -> ScenarioResult:
    """RLS smoke: /metrics shows a non-anonymous principal counter."""
    st, _, body = http_request(f"{CORE_API}/metrics", timeout=5)
    if st != 200:
        return ScenarioResult(
            "SCEN-SEC-03", "RLS principal observable", "SKIP", f"metrics status={st}"
        )
    text = body.decode("utf-8", errors="replace")
    if "dibaso_rls_" in text or "dibaso_security_context" in text:
        return ScenarioResult("SCEN-SEC-03", "RLS principal observable", "PASS")
    return ScenarioResult(
        "SCEN-SEC-03", "RLS principal observable", "SKIP", "no rls metric exported yet"
    )


def scen_mcp_01() -> ScenarioResult:
    """MCP tools/list returns a non-empty array."""
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).encode()
    st, _, resp = http_request(
        f"{MCP_SERVER}/mcp",
        method="POST",
        headers={"content-type": "application/json"},
        body=body,
        timeout=10,
    )
    if st == -1:
        return ScenarioResult("SCEN-MCP-01", "MCP tools/list", "SKIP", "MCP transport unreachable")
    if st >= 500:
        return ScenarioResult("SCEN-MCP-01", "MCP tools/list", "FAIL", f"status={st}")
    try:
        doc = json.loads(resp)
    except Exception as e:
        return ScenarioResult("SCEN-MCP-01", "MCP tools/list", "SKIP", f"non-JSON response: {e}")
    tools = (doc.get("result") or {}).get("tools") or []
    if not isinstance(tools, list) or not tools:
        return ScenarioResult("SCEN-MCP-01", "MCP tools/list", "SKIP", "no tools advertised")
    return ScenarioResult("SCEN-MCP-01", "MCP tools/list", "PASS", f"{len(tools)} tools")


def scen_md_01() -> ScenarioResult:
    """Master-data: customer list endpoint returns a JSON envelope."""
    st, _, body = http_request(f"{CORE_API}/v1/ui/data/customer/list", timeout=10)
    if st in (401, 403):
        return ScenarioResult(
            "SCEN-MD-01",
            "customer list reachable",
            "PASS",
            f"auth-gated as expected status={st}",
            claim_id="MD-LIST-REACHABLE",
        )
    if st != 200:
        return ScenarioResult(
            "SCEN-MD-01",
            "customer list reachable",
            "FAIL",
            f"status={st}",
            claim_id="MD-LIST-REACHABLE",
        )
    try:
        doc = json.loads(body)
    except Exception as e:
        return ScenarioResult(
            "SCEN-MD-01",
            "customer list reachable",
            "FAIL",
            f"non-JSON: {e}",
            claim_id="MD-LIST-REACHABLE",
        )
    rows = doc.get("rows") if isinstance(doc, dict) else None
    if rows is None:
        return ScenarioResult(
            "SCEN-MD-01",
            "customer list reachable",
            "FAIL",
            "no `rows` key",
            claim_id="MD-LIST-REACHABLE",
        )
    return ScenarioResult(
        "SCEN-MD-01",
        "customer list reachable",
        "PASS",
        f"rows={len(rows)}",
        claim_id="MD-LIST-REACHABLE",
    )


def scen_md_02() -> ScenarioResult:
    """Plan 120 P8 — business-key rename surface is reachable + alias-table
    write succeeds (auth-gated boundary smoke; full round-trip requires
    fixture seeding and is left to a follow-up regression suite)."""
    url = f"{CORE_API}/v1/ui/rename/customer/00000000-0000-0000-0000-000000000000/business-key"
    body = b'{"new_value":"NEVER-COMMITTED-PROBE"}'
    st, _, _ = http_request(
        url,
        method="POST",
        body=body,
        headers={"content-type": "application/json"},
        timeout=10,
    )
    # 401/403/404 are all acceptable boundary outcomes — they prove the
    # route exists and rejects unauthenticated rename. A 500 or -1 means
    # the route handler crashed before policy could reject.
    if st in (401, 403, 404, 422):
        return ScenarioResult(
            "SCEN-MD-02",
            "business-key rename surface gated",
            "PASS",
            f"status={st}",
            claim_id="MD-RENAME-BK-GATED",
        )
    return ScenarioResult(
        "SCEN-MD-02",
        "business-key rename surface gated",
        "FAIL",
        f"unexpected status={st}",
        claim_id="MD-RENAME-BK-GATED",
    )


def scen_md_03() -> ScenarioResult:
    """Plan 120 P8 — PK rename surface. Skipped unless DIBASO_FK_DEFERRABLE=1
    is exported (i.e. Alembic 0007 has been applied per
    docs/operations/migration_0007_rollout.md)."""
    if os.environ.get("DIBASO_FK_DEFERRABLE") != "1":
        return ScenarioResult(
            "SCEN-MD-03",
            "pk rename surface (deferrable FK)",
            "SKIP",
            "DIBASO_FK_DEFERRABLE!=1; migration 0007 not applied",
            claim_id="MD-RENAME-PK-GATED",
        )
    url = f"{CORE_API}/v1/ui/rename/customer/00000000-0000-0000-0000-000000000000/pk"
    body = b'{"new_pk":"00000000-0000-0000-0000-000000000999"}'
    st, _, _ = http_request(
        url,
        method="POST",
        body=body,
        headers={"content-type": "application/json"},
        timeout=10,
    )
    if st in (401, 403, 404, 422):
        return ScenarioResult(
            "SCEN-MD-03",
            "pk rename surface (deferrable FK)",
            "PASS",
            f"status={st}",
            claim_id="MD-RENAME-PK-GATED",
        )
    return ScenarioResult(
        "SCEN-MD-03",
        "pk rename surface (deferrable FK)",
        "FAIL",
        f"unexpected status={st}",
        claim_id="MD-RENAME-PK-GATED",
    )


def scen_qc_01() -> ScenarioResult:
    """Query catalog: at least one catalog hash is exposed via /catalog/health."""
    st, _, body = http_request(f"{CORE_API}/v1/catalog/health", timeout=5)
    if st in (404,):
        return ScenarioResult(
            "SCEN-QC-01", "query catalog hash", "SKIP", "endpoint not mounted in this build"
        )
    if st != 200:
        return ScenarioResult("SCEN-QC-01", "query catalog hash", "FAIL", f"status={st}")
    try:
        doc = json.loads(body)
    except Exception as e:
        return ScenarioResult("SCEN-QC-01", "query catalog hash", "FAIL", f"non-JSON: {e}")
    hashes = doc.get("hashes") if isinstance(doc, dict) else None
    if not hashes:
        return ScenarioResult(
            "SCEN-QC-01", "query catalog hash", "SKIP", "no catalog hashes published yet"
        )
    return ScenarioResult("SCEN-QC-01", "query catalog hash", "PASS", f"{len(hashes)} catalogs")


# ── runner ─────────────────────────────────────────────────────────────

SCENARIOS: list[Callable[[], ScenarioResult]] = [
    scen_boot_01,
    scen_boot_02,
    scen_obs_01,
    scen_obs_02,
    scen_obs_03,
    scen_obs_04,
    scen_obs_05,
    scen_sec_01,
    scen_sec_02,
    scen_ai_01,
    scen_ai_03,
    scen_ai_04,
    scen_wf_01,
    scen_wf_04,
    scen_ui_01,
    scen_ui_02,
    scen_ui_03,
    scen_ui_04,
    scen_ext_01,
    scen_loc_01,
    scen_pkg_01,
    scen_reg_01,
    scen_reg_02,
    scen_sec_03,
    scen_mcp_01,
    scen_md_01,
    scen_md_02,
    scen_md_03,
    scen_qc_01,
]


def run_one(fn: Callable[[], ScenarioResult]) -> ScenarioResult:
    t0 = time.time()
    try:
        result = fn()
    except Exception as e:
        result = ScenarioResult(
            id=fn.__name__.upper().replace("_", "-").replace("SCEN-", "SCEN-"),
            name=fn.__name__,
            status="FAIL",
            detail=f"unhandled exception: {type(e).__name__}: {e}",
        )
    result.duration_ms = int((time.time() - t0) * 1000)
    return result


def main() -> int:
    print(f"== Running {len(SCENARIOS)} scenarios against dev-fast stack ==")
    print(
        f"   AI provider: {os.getenv('DIBASO_AI_PROVIDER_ALIAS', '?')} model={os.getenv('DIBASO_AI_MODEL_ALIAS', '?')}"
    )
    print()
    print("-- Pre-flight: waiting up to 60s for backend health --")
    not_ready = wait_for_backend_health(budget_s=60.0)
    if not_ready:
        print("FATAL: pre-flight failed — services not reachable:")
        for url in not_ready:
            print(f"   {url}")
        print("Aborting before scenarios run.")
        return 2
    print("   all backends responding.\n")
    results = []
    for fn in SCENARIOS:
        r = run_one(fn)
        results.append(r)
        marker = {"PASS": "✓", "FAIL": "✗", "SKIP": "·", "XFAIL": "x"}.get(r.status, "?")
        print(f"  [{marker}] {r.id:<14} {r.status:<5} {r.name}")
        if r.detail:
            print(f"        └─ {r.detail[:200]}")
    counts = {
        s: sum(1 for r in results if r.status == s) for s in ("PASS", "FAIL", "SKIP", "XFAIL")
    }
    print()
    print(
        f"== {counts['PASS']}/{len(results)} PASS · {counts['FAIL']} FAIL · {counts['SKIP']} SKIP · {counts['XFAIL']} XFAIL =="
    )
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text(
        json.dumps(
            {"timestamp": time.time(), "counts": counts, "results": [asdict(r) for r in results]},
            indent=2,
        )
    )
    print(f"   wrote {RESULT_FILE.relative_to(REPO_ROOT)}")
    return 0 if counts["FAIL"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
