#!/usr/bin/env python3
"""End-to-end UI test for the customer flow.

Validates the contract from `docs/architecture/ui_flow_spec.md` Flow 3a:

  1) Omnibar verb classification:
       - "show me a list of all customers" → navigate_list, mode=view
       - "edit the customer list"          → navigate_list, mode=edit
       - "edit customer Sophie"            → navigate_card, mode=edit
       - "show me customer Sophie"         → navigate_card, mode=view
       - "create a new customer"           → navigate_create
  2) The list endpoint returns at least 5 customers.
  3) `POST /v1/ui/data/customer` creates a customer, and the list holds it.
     A follow-up DELETE is not provided, so each run uses a unique customer_no.

The pages and their modes are DOM assertions in tests/e2e/ui/testids.spec.ts (plan 209 A6).

Run repeatedly: each run uses a unique customer_no.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request

CORE_API = "http://127.0.0.1:8010"


def _http(
    url: str,
    *,
    method: str = "GET",
    body: dict | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 15.0,
) -> tuple[int, dict, bytes]:
    data = json.dumps(body).encode() if body is not None else None
    req_headers = {"Content-Type": "application/json"} if data is not None else {}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=data, method=method, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        body_b = e.read() if hasattr(e, "read") else b""
        return e.code, dict(e.headers or {}), body_b


def _check(name: str, ok: bool, detail: str = "") -> tuple[str, bool, str]:
    mark = "✓" if ok else "✗"
    print(f"  [{mark}] {name:<48} {detail}")
    return name, ok, detail


# ── individual checks ──────────────────────────────────────────────


def check_omnibar(
    query: str,
    expected_intent: str,
    expected_mode: str | None,
) -> tuple[str, bool, str]:
    name = f"omnibar({query!r}) → {expected_intent}/{expected_mode}"
    st, _, body = _http(f"{CORE_API}/v1/ui/omnibar/resolve", method="POST", body={"query": query})
    if st != 200:
        return _check(name, False, f"status={st} body={body[:120]!r}")
    obj = json.loads(body)
    intent = obj.get("intent")
    mode = obj.get("mode")
    ok = (intent == expected_intent) and (expected_mode is None or mode == expected_mode)
    return _check(name, ok, f"got intent={intent} mode={mode}")


def check_list_contract() -> tuple[list[dict], list[tuple]]:
    """The list endpoint must return at least 5 customers."""
    results: list[tuple] = []
    st, _, body = _http(
        f"{CORE_API}/v1/ui/data/customer/list", method="POST", body={"page": 1, "pageSize": 50}
    )
    if st != 200:
        results.append(_check("list endpoint returns customers", False, f"status={st}"))
        return [], results
    obj = json.loads(body)
    rows = obj.get("rows", [])
    results.append(
        _check("list endpoint returns ≥5 customers", len(rows) >= 5, f"got {len(rows)} rows")
    )
    return rows, results


def check_create_customer(unique_no: str) -> tuple[str | None, list[tuple]]:
    results: list[tuple] = []
    payload = {
        "customer_no": unique_no,
        "first_name": "Test",
        "last_name": f"User{int(time.time())}",
        "delivery_instructions": "Created by ui_customer_flow.py",
        "street_line": "TEST STREET 1",
        "postal_code": "00000",
        "city": "TESTCITY",
        "country_code": "DE",
    }
    st, _, body = _http(f"{CORE_API}/v1/ui/data/customer", method="POST", body=payload)
    ok = st == 201
    detail = f"status={st}"
    party_id = None
    if ok:
        try:
            obj = json.loads(body)
            party_id = obj.get("record", {}).get("party_id")
            detail = f"created party_id={party_id}"
        except Exception:
            ok = False
            detail = f"non-JSON body: {body[:120]!r}"
    else:
        detail = f"status={st} body={body[:120]!r}"
    results.append(_check(f"create customer {unique_no}", ok, detail))
    return party_id, results


# ── runner ─────────────────────────────────────────────────────────


def main() -> int:
    print("== UI customer-flow test ==")
    all_results: list[tuple] = []

    # 1. Omnibar verb classification
    print("\n[1] Omnibar verb classification")
    all_results.append(check_omnibar("show me a list of all customers", "navigate_list", "view"))
    all_results.append(check_omnibar("edit the customer list", "navigate_list", "edit"))
    all_results.append(check_omnibar("show me customer Sophie", "navigate_card", "view"))
    all_results.append(check_omnibar("edit customer Sophie", "navigate_card", "edit"))
    all_results.append(check_omnibar("create a new customer", "navigate_create", "create"))

    # 2. List endpoint returns >= 5 customers
    print("\n[2] List endpoint")
    rows, list_results = check_list_contract()
    all_results.extend(list_results)
    if not rows:
        return _summary(all_results)
    # 3. Create customer via API and verify the list grows
    print("\n[3] Create flow")
    unique_no = f"CUST-T-{int(time.time() * 1000)}"
    party_id, create_results = check_create_customer(unique_no)
    all_results.extend(create_results)
    if party_id:
        # List grows
        rows_after, list2 = check_list_contract()
        all_results.extend(list2)
        all_results.append(
            _check(
                "new customer present in list",
                any(r.get("customer_no") == unique_no for r in rows_after),
                f"looking for {unique_no} in {len(rows_after)} rows",
            )
        )

    return _summary(all_results)


def _summary(results: list[tuple]) -> int:
    fails = [r for r in results if not r[1]]
    print()
    print(f"== {len(results) - len(fails)}/{len(results)} checks passed ==")
    for name, _ok, detail in fails:
        print(f"   FAIL: {name} — {detail}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
