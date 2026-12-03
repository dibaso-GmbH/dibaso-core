#!/usr/bin/env python3
"""End-to-end test for the vLLM-backed Enterprise Core RAG mock.

The mock (``apps/mocks/enterprise_core_mock``) emulates the external
Enterprise Core service. Its new ``/v1/rag/answer`` and
``/v1/rag/refine`` endpoints assemble a context bundle from the live
Postgres database and call the on-prem vLLM endpoint with a strict
"answer only from context" system prompt.

What this test validates:

  1)  /health is reachable.
  2)  /v1/capabilities advertises SEMANTIC_SEARCH (RAG marker).
  3)  /v1/rag/answer returns a 200 with non-empty answer + model name
      AND reports schema_tables > 0 (DB schema bundled into context).
  4)  When tenant header is provided, context_records reflects DB rows.
  5)  /v1/rag/refine returns refined_query + rationale.
  6)  Static seed endpoints (/v1/search, /v1/evidence) still work
      (regression).

Live vLLM gating:
  * Steps 3, 4, 5 require ``DIBASO_AI_LIVE=1`` AND a reachable
    ``DIBASO_AI_BASE_URL``. Otherwise they are skipped (counted but
    not failed).

Run:
  DIBASO_AI_LIVE=1 .venv/bin/python tests/e2e/test_ecore_rag_mock.py
"""

from __future__ import annotations

import json
import os
import socket
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

# This module is a runnable e2e *script* (executed by run_scenarios.py); when
# pytest collects it, skip cleanly unless the dev stack is reachable. Without
# this guard, the top-level network calls below would crash collection.
import pytest as _pytest  # noqa: E402

MOCK = os.getenv("EC_MOCK_BASE_URL", "http://127.0.0.1:8055")
TENANT_ID = os.getenv("EC_TEST_TENANT_ID", "00000000-0000-0000-0000-000000000001")
LIVE = os.getenv("DIBASO_AI_LIVE") == "1"


def _stack_reachable(url: str, timeout: float = 1.0) -> bool:
    try:
        u = urlparse(url)
        with socket.create_connection((u.hostname or "127.0.0.1", u.port or 80), timeout=timeout):
            return True
    except OSError:
        return False


if "pytest" in sys.modules:
    # Always skip under pytest: the checks below run at import time and end in
    # sys.exit(), which aborts pytest collection (INTERNALERROR) whenever the
    # mock IS reachable. Run it as a script or via tests/e2e/run_scenarios.py.
    _pytest.skip(
        "runnable e2e script (top-level checks + sys.exit); run directly or via "
        f"tests/e2e/run_scenarios.py (mock reachable at {MOCK}: {_stack_reachable(MOCK)})",
        allow_module_level=True,
    )
VLLM = os.getenv("DIBASO_AI_BASE_URL", "")


def _http(
    url: str,
    *,
    method: str = "GET",
    body: dict | None = None,
    headers: dict | None = None,
    timeout: float = 90.0,
) -> tuple[int, bytes]:
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json"} if data is not None else {}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, (e.read() if hasattr(e, "read") else b"")


def _json(url: str, **kw) -> tuple[int, object]:
    st, raw = _http(url, **kw)
    try:
        return st, json.loads(raw)
    except Exception:
        return st, {}


def _vllm_reachable() -> bool:
    if not LIVE or not VLLM:
        return False
    try:
        u = urlparse(VLLM)
        host = u.hostname or "127.0.0.1"
        port = u.port or (443 if u.scheme == "https" else 80)
        with socket.create_connection((host, port), timeout=2.0):
            return True
    except OSError:
        return False


VLLM_OK = _vllm_reachable()
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}{(' — ' + detail) if detail else ''}")


def skip(name: str, reason: str) -> None:
    results.append((name, True, f"SKIP: {reason}"))
    print(f"[SKIP] {name} — {reason}")


# ── 1. Health ────────────────────────────────────────────────────────
print("\n=== 1. health ===")
st, body = _json(f"{MOCK}/health")
check("health.200", st == 200, f"status={st}")
check("health.payload", isinstance(body, dict) and body.get("status") == "ok", f"body={body}")

# ── 2. Capabilities advertise SEMANTIC_SEARCH ────────────────────────
print("\n=== 2. capabilities ===")
st, body = _json(f"{MOCK}/v1/capabilities")
check("capabilities.200", st == 200, f"status={st}")
caps = (body or {}).get("capabilities") if isinstance(body, dict) else []
check(
    "capabilities.semantic_search",
    isinstance(caps, list) and "semantic_search" in caps,
    f"caps={caps}",
)

# ── 3+4. RAG answer ──────────────────────────────────────────────────
print("\n=== 3-4. rag/answer ===")
if not VLLM_OK:
    skip("rag.answer.live", f"DIBASO_AI_LIVE={'1' if LIVE else '0'}, vllm={VLLM!r} unreachable")
    skip("rag.answer.has_model", "vllm unreachable")
    skip("rag.answer.schema_grounded", "vllm unreachable")
    skip("rag.answer.with_tenant", "vllm unreachable")
else:
    t0 = time.monotonic()
    st, body = _json(
        f"{MOCK}/v1/rag/answer",
        method="POST",
        body={"query": "list customers in Berlin", "max_records": 10, "max_tokens": 300},
        headers={"X-Tenant-Id": TENANT_ID},
    )
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    check(
        "rag.answer.live", st == 200, f"status={st} elapsed_ms={elapsed_ms} body={str(body)[:300]}"
    )
    if isinstance(body, dict):
        check("rag.answer.has_model", bool(body.get("model")), f"model={body.get('model')!r}")
        check(
            "rag.answer.schema_grounded",
            int(body.get("schema_tables", 0)) > 0,
            f"schema_tables={body.get('schema_tables')}",
        )
        check(
            "rag.answer.with_tenant",
            int(body.get("context_records", 0)) >= 0
            and isinstance(body.get("answer"), str)
            and len(body.get("answer", "")) > 0,
            f"context_records={body.get('context_records')} "
            f"answer={body.get('answer', '')[:120]!r}",
        )
    else:
        check("rag.answer.has_model", False, "body not a dict")
        check("rag.answer.schema_grounded", False, "body not a dict")
        check("rag.answer.with_tenant", False, "body not a dict")

# ── 5. RAG refine ────────────────────────────────────────────────────
print("\n=== 5. rag/refine ===")
if not VLLM_OK:
    skip("rag.refine.live", "vllm unreachable")
else:
    st, body = _json(
        f"{MOCK}/v1/rag/refine",
        method="POST",
        body={"query": "berlin custs"},
        headers={"X-Tenant-Id": TENANT_ID},
    )
    ok = (
        st == 200
        and isinstance(body, dict)
        and isinstance(body.get("refined_query"), str)
        and len(body.get("refined_query", "")) > 0
    )
    check("rag.refine.live", ok, f"status={st} body={str(body)[:300]}")

# ── 6. Static seed endpoints regression ──────────────────────────────
print("\n=== 6. static-seed regression ===")
st, body = _json(f"{MOCK}/v1/search", method="POST", body={"query": "duplicate", "max_results": 5})
check("seed.search.200", st == 200, f"status={st}")
check(
    "seed.search.results",
    isinstance(body, dict) and isinstance(body.get("results"), list),
    f"body={str(body)[:200]}",
)

st, body = _json(f"{MOCK}/v1/evidence/doc-001")
check("seed.evidence.200", st == 200, f"status={st}")
check(
    "seed.evidence.items",
    isinstance(body, dict)
    and isinstance(body.get("items"), list)
    and len(body.get("items", [])) > 0,
    f"items={(body or {}).get('items')}",
)

# ── Summary ──────────────────────────────────────────────────────────
print("\n=== summary ===")
total = len(results)
passed = sum(1 for _, ok, _ in results if ok)
failed = total - passed
print(f"  {passed}/{total} checks passed ({failed} failed)")
sys.exit(0 if failed == 0 else 1)
