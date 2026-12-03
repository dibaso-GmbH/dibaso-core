#!/usr/bin/env python3
"""End-to-end test for the omnibar command-log feature.

Validates (core framework — NOT an extension):

  BACKEND (direct core-api):
    1) Every POST /omnibar/resolve creates a log entry.
    2) GET /omnibar/history returns newest-first, only visible rows.
    3) POST /omnibar/history/clear soft-deletes (visible_in_ui=false).
    4) History grows again after clear + new resolve.
    5) Log entry fields: log_id, created_at, original_query,
       query_parameters (jsonb), query_response_references (jsonb).
    6) query_parameters stores mode/intent/entity for each resolve.
    7) query_response_references stores card matches.
    8) Pagination: limit/offset work.

  UI SHELL (proxy path = browser path):
    9) /api/backend/v1/ui/omnibar/history returns history via proxy.
   10) SSR pages contain the omnibar-history-toggle data-testid.
   11) /api/backend/v1/ui/omnibar/resolve logs and returns through proxy.

  REGRESSION:
   12) Omnibar verb classification unchanged.

Run: .venv/bin/python tests/e2e/test_omnibar_command_log.py
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

UI_SHELL = "http://127.0.0.1:4173"
UI_PROXY = "http://127.0.0.1:4173/api/backend"  # browser path
CORE_API = "http://127.0.0.1:8010"


def _http(
    url: str, *, method: str = "GET", body: dict | None = None, timeout: float = 15.0
) -> tuple[int, bytes]:
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, (e.read() if hasattr(e, "read") else b"")


def _json(url: str, **kw) -> tuple[int, dict]:
    st, raw = _http(url, **kw)
    try:
        return st, json.loads(raw)
    except Exception:
        return st, {}


def _ok(name: str, passed: bool, detail: str = "") -> tuple[str, bool, str]:
    print(f"  [{'✓' if passed else '✗'}] {name:<58} {detail}")
    return name, passed, detail


def main() -> int:
    print("== Omnibar command-log test ==\n")
    R: list[tuple] = []

    # ── 0. Pre-clean ─────────────────────────────────────────────────
    print("[0] Pre-clean")
    st, obj = _json(f"{CORE_API}/v1/ui/omnibar/history/clear", method="POST", body={})
    R.append(_ok("pre-clean via core-api", st == 200, f"status={st}"))

    # ── 1. Resolve 4 queries (backend direct) ────────────────────────
    print("\n[1] Resolve queries → each must be logged")
    queries = [
        ("show me a list of all customers", "navigate_list", "view"),
        ("edit customer Sophie", "navigate_card", "edit"),
        ("create a new customer", "navigate_create", "create"),
        ("show me customer CUST-1000", "navigate_card", "view"),
    ]
    for q, _, _ in queries:
        st, _ = _json(f"{CORE_API}/v1/ui/omnibar/resolve", method="POST", body={"query": q})
        R.append(_ok(f"resolve({q!r})", st == 200, f"status={st}"))

    # ── 2. Fetch history (backend direct) ─────────────────────────────
    print("\n[2] Fetch history — should have 4 entries, newest-first")
    st, hist = _json(f"{CORE_API}/v1/ui/omnibar/history?limit=50")
    rows = hist.get("rows", [])
    R.append(_ok("GET /omnibar/history status=200", st == 200, f"status={st}"))
    R.append(_ok("history has 4 rows", len(rows) == 4, f"got {len(rows)}"))
    R.append(_ok("total field present", "total" in hist, f"total={hist.get('total')}"))

    if len(rows) >= 2:
        R.append(
            _ok(
                "newest-first order",
                rows[0].get("created_at", "") >= rows[1].get("created_at", ""),
                f"{rows[0].get('created_at', '')} >= {rows[1].get('created_at', '')}",
            )
        )

    # All 4 queries appear
    logged = {r.get("original_query") for r in rows}
    for q, _, _ in queries:
        R.append(_ok(f"logged: {q!r}", q in logged, ""))

    # ── 3. Field completeness ─────────────────────────────────────────
    print("\n[3] Field completeness on history entries")
    required_fields = (
        "log_id",
        "created_at",
        "original_query",
        "query_parameters",
        "query_response_references",
    )
    if rows:
        for f in required_fields:
            R.append(_ok(f"field: {f}", f in rows[0], ""))

    # ── 4. query_parameters content ───────────────────────────────────
    print("\n[4] query_parameters stores mode/intent/entity")
    for q, exp_intent, exp_mode in queries:
        entry = next((r for r in rows if r.get("original_query") == q), None)
        if not entry:
            R.append(_ok(f"qp for {q!r}", False, "entry missing"))
            continue
        qp = entry.get("query_parameters", {})
        if isinstance(qp, str):
            qp = json.loads(qp)
        R.append(
            _ok(
                f"qp({q!r}) intent={exp_intent}",
                qp.get("intent") == exp_intent,
                f"got intent={qp.get('intent')}",
            )
        )
        R.append(
            _ok(
                f"qp({q!r}) mode={exp_mode}",
                qp.get("mode") == exp_mode,
                f"got mode={qp.get('mode')}",
            )
        )

    # ── 5. query_response_references for card resolves ────────────────
    print("\n[5] query_response_references populated on card matches")
    card_entry = next((r for r in rows if r.get("original_query") == "edit customer Sophie"), None)
    if card_entry:
        refs = card_entry.get("query_response_references", [])
        if isinstance(refs, str):
            refs = json.loads(refs)
        R.append(
            _ok(
                "card refs is list with entries",
                isinstance(refs, list) and len(refs) > 0,
                f"{len(refs)} refs",
            )
        )
        if refs:
            R.append(
                _ok(
                    "ref has entity+targetId+label",
                    all(k in refs[0] for k in ("entity", "targetId", "label")),
                    str(list(refs[0].keys())),
                )
            )
    else:
        R.append(_ok("card entry found", False, ""))

    list_entry = next((r for r in rows if "list" in (r.get("original_query") or "")), None)
    if list_entry:
        refs2 = list_entry.get("query_response_references", [])
        if isinstance(refs2, str):
            refs2 = json.loads(refs2)
        R.append(_ok("list resolve refs empty", refs2 == [], f"got {refs2!r}"))

    # ── 6. Pagination ─────────────────────────────────────────────────
    print("\n[6] Pagination")
    st, page1 = _json(f"{CORE_API}/v1/ui/omnibar/history?limit=2&offset=0")
    R.append(
        _ok(
            "limit=2 returns 2 rows",
            len(page1.get("rows", [])) == 2,
            f"got {len(page1.get('rows', []))}",
        )
    )
    st, page2 = _json(f"{CORE_API}/v1/ui/omnibar/history?limit=2&offset=2")
    R.append(
        _ok(
            "offset=2 returns 2 rows",
            len(page2.get("rows", [])) == 2,
            f"got {len(page2.get('rows', []))}",
        )
    )
    # No overlap
    ids1 = {r["log_id"] for r in page1.get("rows", [])}
    ids2 = {r["log_id"] for r in page2.get("rows", [])}
    R.append(_ok("pages don't overlap", ids1.isdisjoint(ids2), f"page1={ids1} page2={ids2}"))

    # ── 7. Clear (soft-delete) ────────────────────────────────────────
    print("\n[7] Clear history (soft-delete)")
    st, cleared = _json(f"{CORE_API}/v1/ui/omnibar/history/clear", method="POST", body={})
    R.append(_ok("clear status=200", st == 200, f"status={st}"))
    R.append(
        _ok("cleared ≥4", (cleared.get("cleared", 0)) >= 4, f"cleared={cleared.get('cleared')}")
    )

    st, empty = _json(f"{CORE_API}/v1/ui/omnibar/history?limit=50")
    R.append(
        _ok(
            "history empty after clear",
            len(empty.get("rows", [])) == 0,
            f"got {len(empty.get('rows', []))}",
        )
    )

    # ── 8. History grows again after clear ────────────────────────────
    print("\n[8] New entry after clear")
    _json(
        f"{CORE_API}/v1/ui/omnibar/resolve",
        method="POST",
        body={"query": "show me customer Sophie"},
    )
    st, after = _json(f"{CORE_API}/v1/ui/omnibar/history?limit=50")
    R.append(
        _ok(
            "1 new entry visible",
            len(after.get("rows", [])) == 1,
            f"got {len(after.get('rows', []))}",
        )
    )

    # ── 9. UI shell proxy: history endpoint ───────────────────────────
    print("\n[9] UI shell proxy → history")
    st, proxy_hist = _json(f"{UI_PROXY}/v1/ui/omnibar/history?limit=5")
    R.append(_ok("proxy history status=200", st == 200, f"status={st}"))
    R.append(
        _ok(
            "proxy returns rows",
            len(proxy_hist.get("rows", [])) >= 1,
            f"got {len(proxy_hist.get('rows', []))}",
        )
    )

    # ── 10. UI SSR: omnibar test-ids present ──────────────────────────
    print("\n[10] UI SSR: omnibar elements present")
    pages = [
        (f"{UI_SHELL}/e/customer/list", "list page"),
        (f"{UI_SHELL}/e/customer/new", "new page"),
    ]
    for url, label in pages:
        st, raw = _http(url)
        text = raw.decode("utf-8", "replace") if st == 200 else ""
        R.append(
            _ok(
                f"{label}: omnibar-input",
                'data-testid="omnibar-input"' in text,
                f"status={st} len={len(text)}",
            )
        )
        R.append(
            _ok(
                f"{label}: omnibar-history-toggle",
                'data-testid="omnibar-history-toggle"' in text,
                "",
            )
        )
        R.append(_ok(f"{label}: omnibar-go", 'data-testid="omnibar-go"' in text, ""))

    # ── 11. UI shell proxy: resolve also logs ─────────────────────────
    print("\n[11] Proxy resolve also logs")
    _json(f"{CORE_API}/v1/ui/omnibar/history/clear", method="POST", body={})
    st, _ = _json(
        f"{UI_PROXY}/v1/ui/omnibar/resolve", method="POST", body={"query": "edit the customer list"}
    )
    R.append(_ok("proxy resolve status=200", st == 200, f"status={st}"))
    st, proxy_after = _json(f"{CORE_API}/v1/ui/omnibar/history?limit=5")
    R.append(
        _ok(
            "proxy resolve created log entry",
            len(proxy_after.get("rows", [])) >= 1,
            f"got {len(proxy_after.get('rows', []))}",
        )
    )

    # ── 12. Regression: verb classification ───────────────────────────
    print("\n[12] Regression: verb classification")
    verb_cases = [
        ("show me a list of all customers", "navigate_list", "view"),
        ("edit the customer list", "navigate_list", "edit"),
        ("show me customer Sophie", "navigate_card", "view"),
        ("edit customer Sophie", "navigate_card", "edit"),
        ("create a new customer", "navigate_create", "create"),
    ]
    for q, exp_intent, exp_mode in verb_cases:
        st, obj = _json(f"{CORE_API}/v1/ui/omnibar/resolve", method="POST", body={"query": q})
        if st == 200:
            ok = obj.get("intent") == exp_intent and obj.get("mode") == exp_mode
            R.append(_ok(f"verb({q!r})", ok, f"intent={obj.get('intent')} mode={obj.get('mode')}"))
        else:
            R.append(_ok(f"verb({q!r})", False, f"status={st}"))

    # ── Summary ───────────────────────────────────────────────────────
    fails = [r for r in R if not r[1]]
    print(f"\n== {len(R) - len(fails)}/{len(R)} checks passed ==")
    for name, _, detail in fails:
        print(f"   FAIL: {name} — {detail}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
