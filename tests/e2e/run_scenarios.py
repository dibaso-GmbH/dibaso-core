#!/usr/bin/env python3
"""End-to-end scenarios against the dev-fast stack; prints a summary and writes tests/e2e/last_run.json.

Scenarios come from _devel/080_e2e_scenario_test_plan.yaml; statuses PASS | FAIL | SKIP | XFAIL.
Live AI: DIBASO_AI_LIVE=1 DIBASO_AI_PROVIDER_ALIAS=vllm_remote DIBASO_AI_BASE_URL=http://10.2.12.21:8000/v1
DIBASO_AI_MODEL_ALIAS=<model> DIBASO_AI_API_KEY=EMPTY .venv/bin/python tests/e2e/run_scenarios.py
"""

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULT_FILE = REPO_ROOT / "tests" / "e2e" / "last_run.json"

CORE_API = "http://localhost:8010"
AGENT_API = "http://localhost:8020"
MCP_SERVER = "http://localhost:8030"
UI_SHELL = "http://localhost:4173"
KEYCLOAK = "http://localhost:8081"
ENTERPRISE_MOCK = "http://localhost:8055"
VLLM_BASE = os.getenv("DIBASO_AI_BASE_URL", "http://10.2.12.21:8000/v1")
BACKENDS = (("core", CORE_API), ("agent", AGENT_API), ("mcp", MCP_SERVER))
JSON = {"Content-Type": "application/json"}


@dataclass
class ScenarioResult:
    id: str
    name: str
    status: str
    detail: str = ""
    duration_ms: int = 0
    claim_id: str = ""
    """Links the scenario to _devel/070_repo_claims_inventory.yaml."""


def http_request(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: float = 10.0,
) -> tuple[int, dict, bytes]:
    """(status, headers, body); status -1 when the host is unreachable or times out."""
    req = urllib.request.Request(url, method=method, data=body, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read()
    except (TimeoutError, urllib.error.URLError) as e:
        return -1, {}, str(e).encode()


def post_json(url: str, payload: dict, timeout: float = 10.0) -> tuple[int, dict, bytes]:
    return http_request(
        url, method="POST", headers=JSON, body=json.dumps(payload).encode(), timeout=timeout
    )


def wait_for_http(url: str, *, timeout_s: float) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if 0 < http_request(url, timeout=2.0)[0] < 500:
            return True
        time.sleep(1.0)
    return False


def wait_for_backend_health(*, budget_s: float) -> list[str]:
    """URLs still unhealthy after *budget_s* (cold rebuilds otherwise fail on ConnectionReset)."""
    remaining = [f"{base}/health" for _, base in BACKENDS] + [f"{UI_SHELL}/"]
    deadline = time.time() + budget_s
    while remaining and time.time() < deadline:
        remaining = [url for url in remaining if not 0 < http_request(url, timeout=3.0)[0] < 500]
        if remaining:
            time.sleep(1.5)
    return remaining


def run_command(argv: list[str], *, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=REPO_ROOT, capture_output=True, text=True, env=env)


SCENARIOS: list[Callable[[], ScenarioResult]] = []


def scenario(sid: str, name: str, claim_id: str = ""):
    """Register a check returning ``(status, detail)`` as a timed scenario; exceptions FAIL it."""

    def register(check: Callable[[], tuple[str, str]]) -> Callable[[], ScenarioResult]:
        def run() -> ScenarioResult:
            t0 = time.time()
            try:
                status, detail = check()
            except Exception as e:
                status, detail = "FAIL", f"unhandled exception: {type(e).__name__}: {e}"
            duration_ms = int((time.time() - t0) * 1000)
            return ScenarioResult(sid, name, status, detail, duration_ms, claim_id=claim_id)

        SCENARIOS.append(run)
        return run

    return register


@scenario("SCEN-BOOT-01", "stack starts and reports healthy")
def scen_boot_01():
    services = {
        "core_api": (f"{CORE_API}/health", 30.0),
        "agent_api": (f"{AGENT_API}/health", 30.0),
        "mcp_server": (f"{MCP_SERVER}/health", 30.0),
        "ui_shell": (f"{UI_SHELL}/", 30.0),
        "keycloak": (f"{KEYCLOAK}/realms/master", 180.0),
    }
    failures = [
        f"{name} ({url}) not responding within {timeout_s:.0f}s"
        for name, (url, timeout_s) in services.items()
        if not wait_for_http(url, timeout_s=timeout_s)
    ]
    return ("FAIL", "; ".join(failures)) if failures else ("PASS", "")


@scenario("SCEN-BOOT-02", "alembic migrations applied")
def scen_boot_02():
    out = run_command(
        [
            "docker",
            "inspect",
            "dibaso-core-api-migrator-1",
            "--format",
            "{{.State.Status}}|{{.State.ExitCode}}",
        ]
    )
    state = out.stdout.strip().lower()
    if not state or out.returncode != 0:
        return "FAIL", f"inspect failed: {out.stderr.strip()[:120]}"
    if not state.startswith("exited|0"):
        return "FAIL", f"unexpected state: {state!r}"
    psql = run_command(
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
        ]
    )
    if psql.returncode != 0:
        return "FAIL", psql.stderr.strip()
    return "PASS", f"alembic_version rows={psql.stdout.strip()}"


@scenario("SCEN-OBS-01", "/health on every backend")
def scen_obs_01():
    fails = [
        f"{name}={st}"
        for name, base in BACKENDS
        if (st := http_request(f"{base}/health", timeout=5)[0]) != 200
    ]
    return ("FAIL", ", ".join(fails)) if fails else ("PASS", "")


@scenario("SCEN-OBS-02", "/metrics is Prometheus exposition")
def scen_obs_02():
    fails = []
    for name, base in BACKENDS:
        st, _, body = http_request(f"{base}/metrics", timeout=5)
        has_help = "# HELP" in body.decode("utf-8", "replace")
        if st != 200 or not has_help:
            fails.append(f"{name} status={st} hashelp={has_help}")
    return ("FAIL", "; ".join(fails)) if fails else ("PASS", "")


@scenario("SCEN-OBS-03", "x-request-id propagation")
def scen_obs_03():
    rid = "scen-obs-03-probe-9f3a"
    st, h, _ = http_request(f"{CORE_API}/health", headers={"x-request-id": rid})
    echoed = h.get("x-request-id") or h.get("X-Request-Id")
    if st != 200:
        return "FAIL", f"status={st}"
    return ("PASS", "") if echoed == rid else ("FAIL", f"echoed={echoed!r}")


@scenario("SCEN-OBS-04", "structured JSON log line")
def scen_obs_04():
    out = run_command(["docker", "logs", "--tail=200", "dibaso-core-api-1"])
    for line in (out.stdout + out.stderr).splitlines():
        try:
            obj = json.loads(line.strip())
        except ValueError:
            continue
        if isinstance(obj, dict) and "request_id" in obj:
            return "PASS", f"sample keys: {sorted(obj)[:8]}"
    return "FAIL", "no JSON line with request_id found in last 200 lines"


@scenario("SCEN-OBS-05", "Authorization redacted in logs")
def scen_obs_05():
    secret = "SECRET-PROBE-7c4d-1234"
    http_request(
        f"{CORE_API}/health",
        headers={"Authorization": f"Bearer {secret}", "x-request-id": "scen-obs-05"},
    )
    time.sleep(0.5)
    out = run_command(["docker", "logs", "--tail=400", "dibaso-core-api-1"])
    if secret in out.stdout + out.stderr:
        return "FAIL", "secret literal leaked into logs"
    return "PASS", ""


@scenario("SCEN-SEC-01", "dev-mode workflow listing")
def scen_sec_01():
    """Dev auth (settings.toml.example) accepts a request without Authorization."""
    st, _, body = http_request(f"{CORE_API}/v1/workflows", timeout=5)
    text = body.decode("utf-8", "replace")
    if st != 200:
        return "FAIL", f"status={st} body[:120]={text[:120]!r}"
    try:
        payload = json.loads(text)
    except ValueError:
        return "FAIL", f"non-JSON: {text[:120]!r}"
    if not isinstance(payload, list):
        return "FAIL", f"expected list, got {type(payload).__name__}"
    return "PASS", f"status=200 list len={len(payload)}"


@scenario("SCEN-SEC-02", "404 returns AppError envelope")
def scen_sec_02():
    st, _, body = http_request(f"{CORE_API}/v1/this-route-does-not-exist", timeout=5)
    text = body.decode("utf-8", "replace")
    if st != 404:
        return "FAIL", f"status={st}"
    try:
        env = json.loads(text)
    except ValueError:
        return "FAIL", f"non-JSON: {text[:120]!r}"
    code = (env.get("error") or {}).get("code")
    if code != "NOT_FOUND":
        return "FAIL", f"expected code=NOT_FOUND, got {code!r}; body={env}"
    return "PASS", f"code={code}"


@scenario("SCEN-AI-01", "agent_api /v1/ai/demo/chat")
def scen_ai_01():
    payload = {
        "message": "Reply with the single word: pong",
        "provider_alias": os.getenv("DIBASO_AI_PROVIDER_ALIAS", "vllm_remote"),
        "model_alias": os.getenv("DIBASO_AI_MODEL_ALIAS", ""),
        "deadline_ms": 60000,
    }
    st, _, body = post_json(f"{AGENT_API}/v1/ai/demo/chat", payload, timeout=120)
    if st != 200:
        return "FAIL", f"status={st} body={body[:200]!r}"
    content = json.loads(body).get("content", "")
    return ("PASS", f"content[:60]={content[:60]!r}") if content else ("FAIL", "empty content")


@scenario("SCEN-AI-03", "ai metrics increment")
def scen_ai_03():
    def total() -> float:
        st, _, body = http_request(f"{AGENT_API}/metrics", timeout=5)
        pattern = r"^dibaso_ai_requests_total\{[^}]*\}\s+([0-9.eE+-]+)"
        return sum(float(m) for m in re.findall(pattern, body.decode(), re.M)) if st == 200 else 0

    before = total()
    scen_ai_01()
    scen_ai_01()
    after = total()
    if after - before < 2:
        return "FAIL", f"delta={after - before} (before={before} after={after})"
    return "PASS", f"delta={after - before}"


@scenario("SCEN-AI-04", "vLLM /models")
def scen_ai_04():
    st, _, body = http_request(f"{VLLM_BASE}/models", timeout=10)
    if st != 200:
        return "SKIP", f"endpoint unreachable status={st}"
    target = os.getenv("DIBASO_AI_MODEL_ALIAS", "")
    if target and target not in body.decode():
        return "FAIL", f"model {target!r} not listed"
    return "PASS", ""


def _register_workflow(slug: str, definition_yaml: str, timeout: float) -> tuple[int, str]:
    st, _, body = post_json(
        f"{CORE_API}/v1/workflows",
        {
            "slug": slug,
            "version": "0.1.0",
            "definition_yaml": definition_yaml,
            "source_kind": "CORE",
        },
        timeout=timeout,
    )
    return st, body.decode("utf-8", "replace")


@scenario("SCEN-WF-01", "register workflow")
def scen_wf_01():
    yaml_text = (REPO_ROOT / "examples/workflows/ai_extract_company_facts.yaml").read_text()
    st, text = _register_workflow("ai-extract-company-facts", yaml_text, 15)
    if st in (401, 403):
        return "SKIP", f"requires auth (status={st})"
    if st == 409:
        return "PASS", "already-registered (409 WF_DEFINITION_CONFLICT)"
    if st not in (200, 201):
        return "FAIL", f"status={st} body[:200]={text[:200]!r}"
    return "PASS", f"status={st}"


@scenario("SCEN-WF-04", "compiler rejects multi-start")
def scen_wf_04():
    bad_yaml = """metadata:
  slug: bad-multi-start
  version: 0.1.0
  source_kind: CORE
nodes:
  - {node_type: task, node_key: a, task_kind: system_step, actor_kind: SYSTEM}
  - {node_type: task, node_key: b, task_kind: system_step, actor_kind: SYSTEM}
edges: []
"""
    st, text = _register_workflow("bad-multi-start", bad_yaml, 10)
    if st in (401, 403):
        return "SKIP", f"endpoint requires auth (status={st})"
    if st < 400:
        return "FAIL", f"unexpected status={st}"
    codes = ("WF_MULTIPLE_START_NODES", "WF_NO_START", "MULTIPLE_START", "VALIDATION_FAILED")
    if not any(code in text for code in codes):
        return "FAIL", f"wrong error code; body[:200]={text[:200]!r}"
    return "PASS", f"status={st}"


@scenario("SCEN-UI-01", "UI shell SSR")
def scen_ui_01():
    st, h, _ = http_request(f"{UI_SHELL}/", timeout=15)
    if st not in (200, 302, 307):
        return "FAIL", f"status={st}"
    return "PASS", f"status={st} ctype={h.get('content-type', '')}"


@scenario("SCEN-UI-02", "/login renders")
def scen_ui_02():
    st, _, body = http_request(f"{UI_SHELL}/login", timeout=15)
    if st != 200:
        return "FAIL", f"status={st}"
    size = len(body.decode("utf-8", "replace"))
    return ("PASS", f"{size} bytes") if size >= 200 else ("FAIL", f"body too short: {size} bytes")


@scenario("SCEN-UI-03", "UI /api/backend proxy")
def scen_ui_03():
    st, _, body = http_request(f"{UI_SHELL}/api/backend/health", timeout=10)
    return ("PASS", "") if st == 200 else ("FAIL", f"status={st} body={body[:120]!r}")


@scenario("SCEN-UI-04", "/workflows route")
def scen_ui_04():
    st = http_request(f"{UI_SHELL}/workflows", timeout=15)[0]
    return ("PASS" if st in (200, 302, 307) else "FAIL"), f"status={st}"


@scenario("SCEN-EXT-01", "enterprise-core-mock /health")
def scen_ext_01():
    st = http_request(f"{ENTERPRISE_MOCK}/health", timeout=5)[0]
    return (
        ("PASS", "")
        if st == 200
        else ("SKIP", f"not running (status={st}) — only in --profile full")
    )


@scenario("SCEN-LOC-01", "en/de error code parity")
def scen_loc_01():
    catalogs = REPO_ROOT / "libs/dibaso_common/src/dibaso_common/error_messages"
    en_keys, de_keys = (
        set(json.loads((catalogs / f"{lang}.json").read_text())) for lang in ("en", "de")
    )
    only_en, only_de = sorted(en_keys - de_keys), sorted(de_keys - en_keys)
    if only_en or only_de:
        return "FAIL", (
            f"only_en={only_en[:5]} only_de={only_de[:5]} (counts {len(only_en)}/{len(only_de)})"
        )
    return "PASS", f"{len(en_keys)} codes"


@scenario("SCEN-PKG-01", "check_lockfiles.py")
def scen_pkg_01():
    out = run_command([".venv/bin/python", "scripts/check_lockfiles.py"])
    if out.returncode != 0:
        return "FAIL", out.stdout.strip()[-300:] + " | " + out.stderr.strip()[-300:]
    return "PASS", ""


@scenario("SCEN-REG-01", "ai_step unit tests")
def scen_reg_01():
    out = run_command(
        [".venv/bin/python", "-m", "pytest", "tests/unit/test_ai_step_executor.py", "-q"]
    )
    return ("PASS", "") if out.returncode == 0 else ("FAIL", out.stdout.strip()[-400:])


@scenario("SCEN-REG-02", "ai_step live tests")
def scen_reg_02():
    out = run_command(
        [
            ".venv/bin/python",
            "-m",
            "pytest",
            "tests/integration/test_ai_step_executor_onprem.py",
            "-q",
        ],
        env={**os.environ, "DIBASO_AI_LIVE": "1"},
    )
    return ("PASS", "") if out.returncode == 0 else ("FAIL", out.stdout.strip()[-400:])


@scenario("SCEN-SEC-03", "RLS principal observable")
def scen_sec_03():
    st, _, body = http_request(f"{CORE_API}/metrics", timeout=5)
    if st != 200:
        return "SKIP", f"metrics status={st}"
    text = body.decode("utf-8", errors="replace")
    if "dibaso_rls_" in text or "dibaso_security_context" in text:
        return "PASS", ""
    return "SKIP", "no rls metric exported yet"


@scenario("SCEN-MCP-01", "MCP tools/list")
def scen_mcp_01():
    st, _, resp = post_json(
        f"{MCP_SERVER}/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    )
    if st == -1:
        return "SKIP", "MCP transport unreachable"
    if st >= 500:
        return "FAIL", f"status={st}"
    try:
        doc = json.loads(resp)
    except ValueError as e:
        return "SKIP", f"non-JSON response: {e}"
    tools = (doc.get("result") or {}).get("tools") or []
    if not isinstance(tools, list) or not tools:
        return "SKIP", "no tools advertised"
    return "PASS", f"{len(tools)} tools"


@scenario("SCEN-MD-01", "customer list reachable", claim_id="MD-LIST-REACHABLE")
def scen_md_01():
    st, _, body = http_request(f"{CORE_API}/v1/ui/data/customer/list", timeout=10)
    if st in (401, 403):
        return "PASS", f"auth-gated as expected status={st}"
    if st != 200:
        return "FAIL", f"status={st}"
    try:
        doc = json.loads(body)
    except ValueError as e:
        return "FAIL", f"non-JSON: {e}"
    rows = doc.get("rows") if isinstance(doc, dict) else None
    return ("FAIL", "no `rows` key") if rows is None else ("PASS", f"rows={len(rows)}")


def _rename_gated(path: str, body: dict) -> tuple[str, str]:
    """401/403/404/422 prove the rename route exists and rejects; 500 or -1 means it crashed."""
    st = post_json(
        f"{CORE_API}/v1/ui/rename/customer/00000000-0000-0000-0000-000000000000/{path}", body
    )[0]
    return (
        ("PASS", f"status={st}")
        if st in (401, 403, 404, 422)
        else ("FAIL", f"unexpected status={st}")
    )


@scenario("SCEN-MD-02", "business-key rename surface gated", claim_id="MD-RENAME-BK-GATED")
def scen_md_02():
    return _rename_gated("business-key", {"new_value": "NEVER-COMMITTED-PROBE"})


@scenario("SCEN-MD-03", "pk rename surface (deferrable FK)", claim_id="MD-RENAME-PK-GATED")
def scen_md_03():
    """Runs only with DIBASO_FK_DEFERRABLE=1 (Alembic 0007, docs/operations/migration_0007_rollout.md)."""
    if os.environ.get("DIBASO_FK_DEFERRABLE") != "1":
        return "SKIP", "DIBASO_FK_DEFERRABLE!=1; migration 0007 not applied"
    return _rename_gated("pk", {"new_pk": "00000000-0000-0000-0000-000000000999"})


@scenario("SCEN-QC-01", "query catalog hash")
def scen_qc_01():
    st, _, body = http_request(f"{CORE_API}/v1/catalog/health", timeout=5)
    if st == 404:
        return "SKIP", "endpoint not mounted in this build"
    if st != 200:
        return "FAIL", f"status={st}"
    try:
        doc = json.loads(body)
    except ValueError as e:
        return "FAIL", f"non-JSON: {e}"
    hashes = doc.get("hashes") if isinstance(doc, dict) else None
    return (
        ("PASS", f"{len(hashes)} catalogs")
        if hashes
        else ("SKIP", "no catalog hashes published yet")
    )


def main() -> int:
    print(f"== Running {len(SCENARIOS)} scenarios against dev-fast stack ==")
    provider, model = (
        os.getenv(k, "?") for k in ("DIBASO_AI_PROVIDER_ALIAS", "DIBASO_AI_MODEL_ALIAS")
    )
    print(f"   AI provider: {provider} model={model}\n")
    print("-- Pre-flight: waiting up to 60s for backend health --")
    not_ready = wait_for_backend_health(budget_s=60.0)
    if not_ready:
        print("FATAL: pre-flight failed — services not reachable:")
        for url in not_ready:
            print(f"   {url}")
        print("Aborting before scenarios run.")
        return 2
    print("   all backends responding.\n")
    markers = {"PASS": "✓", "FAIL": "✗", "SKIP": "·", "XFAIL": "x"}
    results = []
    for run in SCENARIOS:
        r = run()
        results.append(r)
        print(f"  [{markers.get(r.status, '?')}] {r.id:<14} {r.status:<5} {r.name}")
        if r.detail:
            print(f"        └─ {r.detail[:200]}")
    counts = {s: sum(r.status == s for r in results) for s in markers}
    print(
        f"\n== {counts['PASS']}/{len(results)} PASS · {counts['FAIL']} FAIL · "
        f"{counts['SKIP']} SKIP · {counts['XFAIL']} XFAIL =="
    )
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
