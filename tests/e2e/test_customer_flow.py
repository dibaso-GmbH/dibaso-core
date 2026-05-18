#!/usr/bin/env python3
"""Customer hero-flow e2e test.

Validates against the live dev-fast stack:

  1) GET /v1/ui/data/customer/list returns >= 5 customers ("show me a customer list")
  2) "edit customer CUST-1002" — fetch entity schema + card view + record:
        - first_name editable: True
        - last_name  editable: True
        - record contains current first_name + last_name
  3) PATCH the name (first_name + last_name)
  4) Re-read the record and verify the change is persisted
  5) Restore the original name (so the script is idempotent / repeatable)

Run:
  .venv/bin/python tests/e2e/test_customer_flow.py [--customer CUST-1002]

Exit code: 0 = all assertions passed, 1 = any failure.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

CORE_API = "http://127.0.0.1:8010"
UI_SHELL = "http://127.0.0.1:4173"
UI_PROXY_PREFIX = f"{UI_SHELL}/api/backend"


@dataclass
class StepResult:
    name: str
    ok: bool
    detail: str = ""


def _request(url: str, *, method: str = "GET", body: dict | None = None,
             headers: dict[str, str] | None = None, timeout: float = 15.0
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
        return e.code, dict(e.headers or {}), e.read() if hasattr(e, "read") else b""


def _json_or_die(status: int, body: bytes, where: str) -> dict | list:
    try:
        return json.loads(body)
    except Exception as e:
        raise AssertionError(f"{where}: status={status}; expected JSON, got {body[:200]!r} ({e})")


# ── Steps ──────────────────────────────────────────────────────────

def step_list_customers() -> tuple[StepResult, list[dict]]:
    """Step 1: 'show me a customer list' → POST /v1/ui/data/customer/list"""
    payload = {"page": 1, "pageSize": 25}
    status, _, body = _request(f"{CORE_API}/v1/ui/data/customer/list",
                               method="POST", body=payload)
    if status != 200:
        return StepResult("list_customers", False,
                          f"status={status} body={body[:200]!r}"), []
    obj = _json_or_die(status, body, "list_customers")
    if not isinstance(obj, dict) or "rows" not in obj:
        return StepResult("list_customers", False,
                          f"unexpected envelope: {obj}"), []
    rows = obj["rows"]
    if len(rows) < 5:
        return StepResult("list_customers", False,
                          f"expected >= 5 customers, got {len(rows)}"), rows
    nos = sorted(r.get("customer_no") for r in rows)
    return StepResult("list_customers", True,
                      f"got {len(rows)} customers: {nos[:8]}"), rows


def step_resolve_customer(rows: list[dict], customer_no: str) -> tuple[StepResult, dict]:
    matches = [r for r in rows if r.get("customer_no") == customer_no]
    if not matches:
        return StepResult("resolve_customer", False,
                          f"{customer_no!r} not found in list"), {}
    row = matches[0]
    if "party_id" not in row:
        return StepResult("resolve_customer", False,
                          f"row missing party_id: keys={list(row)}"), row
    return StepResult("resolve_customer", True,
                      f"{customer_no} → party_id={row['party_id']}"), row


def step_open_edit_card(party_id: str) -> tuple[StepResult, dict, dict]:
    """Step 3: 'edit customer X' opens an editable card with fields.

    Mirrors the UI loader: fetch entity schema + card view + record.
    """
    s_status, _, s_body = _request(f"{CORE_API}/v1/ui/entities/customer/schema")
    c_status, _, c_body = _request(f"{CORE_API}/v1/ui/views/customer/default/card")
    r_status, _, r_body = _request(f"{CORE_API}/v1/ui/data/customer/{party_id}")
    if s_status != 200 or c_status != 200 or r_status != 200:
        return (StepResult("open_edit_card", False,
                           f"schema={s_status} card={c_status} record={r_status}"),
                {}, {})
    schema = _json_or_die(s_status, s_body, "entity_schema")
    record = _json_or_die(r_status, r_body, "record")

    fields = {f["key"]: f for f in schema.get("fields", [])}
    missing = [k for k in ("first_name", "last_name", "delivery_instructions")
               if k not in fields]
    if missing:
        return (StepResult("open_edit_card", False,
                           f"editable fields missing in schema: {missing}"),
                schema, record)
    not_editable = [k for k in ("first_name", "last_name")
                    if not fields[k].get("editable")]
    if not_editable:
        return (StepResult("open_edit_card", False,
                           f"fields not marked editable: {not_editable}"),
                schema, record)
    rec = record.get("record") if isinstance(record, dict) else None
    if not rec or not rec.get("first_name") or not rec.get("last_name"):
        return (StepResult("open_edit_card", False,
                           f"record missing name: {record}"),
                schema, record)
    return (StepResult("open_edit_card", True,
                       f"editable fields present; current name="
                       f"{rec['first_name']} {rec['last_name']}"),
            schema, record)


def step_patch_name(party_id: str, new_first: str, new_last: str) -> tuple[StepResult, dict]:
    """Step 4: change the name and save."""
    body = {"first_name": new_first, "last_name": new_last}
    status, _, raw = _request(f"{CORE_API}/v1/ui/data/customer/{party_id}",
                              method="PATCH", body=body)
    if status != 200:
        return StepResult("patch_name", False,
                          f"status={status} body={raw[:200]!r}"), {}
    obj = _json_or_die(status, raw, "patch_name")
    return StepResult("patch_name", True, f"PATCH 200; envelope keys={list(obj)}"), obj


def step_validate_change(party_id: str, expected_first: str, expected_last: str
                         ) -> StepResult:
    """Step 5: re-read and assert the change is persisted."""
    status, _, raw = _request(f"{CORE_API}/v1/ui/data/customer/{party_id}")
    if status != 200:
        return StepResult("validate_change", False,
                          f"re-read status={status} body={raw[:200]!r}")
    obj = _json_or_die(status, raw, "validate_change")
    rec = obj.get("record") if isinstance(obj, dict) else None
    if not rec:
        return StepResult("validate_change", False,
                          f"no record in response: {obj}")
    got_first = rec.get("first_name")
    got_last = rec.get("last_name")
    full = rec.get("full_name")
    if got_first != expected_first or got_last != expected_last:
        return StepResult("validate_change", False,
                          f"expected ({expected_first!r}, {expected_last!r}); "
                          f"got ({got_first!r}, {got_last!r}); full_name={full!r}")
    expected_full = f"{expected_first} {expected_last}"
    if full != expected_full:
        return StepResult("validate_change", False,
                          f"full_name not recomputed: got {full!r}, "
                          f"expected {expected_full!r}")
    return StepResult("validate_change", True,
                      f"verified: full_name={full!r}")


# ── Driver ─────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--customer", default="CUST-1002",
                        help="Customer number to edit (default: CUST-1002)")
    parser.add_argument("--via-ui-proxy", action="store_true",
                        help="Hit the UI shell proxy (/api/backend/...) instead of core-api directly")
    args = parser.parse_args()

    if args.via_ui_proxy:
        global CORE_API
        CORE_API = UI_PROXY_PREFIX
        print(f"# Routing requests via UI proxy: {CORE_API}")

    results: list[StepResult] = []
    print("== Customer hero-flow test ==")

    # 1) list
    r, rows = step_list_customers()
    results.append(r)
    _print(r)
    if not r.ok:
        return _summary(results)

    # 2) resolve
    r, row = step_resolve_customer(rows, args.customer)
    results.append(r)
    _print(r)
    if not r.ok:
        return _summary(results)
    party_id = row["party_id"]

    # 3) open edit card
    r, _schema, record = step_open_edit_card(party_id)
    results.append(r)
    _print(r)
    if not r.ok:
        return _summary(results)
    original_first = record["record"]["first_name"]
    original_last = record["record"]["last_name"]

    # 4) patch
    new_first = "EditedFirst"
    new_last = f"EditedLast-{int(time.time())}"
    r, _ = step_patch_name(party_id, new_first, new_last)
    results.append(r)
    _print(r)
    if not r.ok:
        return _summary(results)

    # 5) validate
    r = step_validate_change(party_id, new_first, new_last)
    results.append(r)
    _print(r)

    # 6) restore original (idempotency)
    restore, _ = step_patch_name(party_id, original_first, original_last)
    restore.name = "restore_original"
    results.append(restore)
    _print(restore)

    return _summary(results)


def _print(r: StepResult) -> None:
    mark = "✓" if r.ok else "✗"
    print(f"  [{mark}] {r.name:<22} {r.detail}")


def _summary(results: list[StepResult]) -> int:
    fails = [r for r in results if not r.ok]
    print()
    print(f"== {len(results) - len(fails)}/{len(results)} steps passed ==")
    for f in fails:
        print(f"   FAIL: {f.name} — {f.detail}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
