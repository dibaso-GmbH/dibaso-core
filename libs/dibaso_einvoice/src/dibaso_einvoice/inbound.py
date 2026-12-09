"""Inbound e-invoices (plan 198 E1a): receipt into the append-only archive, its routes and the einvoice-inbound system steps."""

import hashlib
import json
import uuid
from dataclasses import asdict
from typing import Any

import httpx
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.deps import require_any_role
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_setting
from dibaso_composition.registry import default_examples_dir
from dibaso_composition.workflow_definitions import ensure_core_workflow_definition
from dibaso_workflows.launcher import start_workflow_run
from fastapi import APIRouter, Depends, Request

from . import decode, to_dict
from .validation import validate

SLUG = "einvoice-inbound"
router = APIRouter(prefix="/v1/einvoice", tags=["einvoice"])
_receiver = require_any_role("accounts_payable", "tenant_admin")
_pool: Any = None


def set_pool(pool: Any) -> None:
    global _pool
    _pool = pool


@log_call("einvoice.receive")
async def receive(pool: Any, ctx: SecurityContext, content: bytes) -> dict[str, Any]:
    """Archive a readable inbound e-invoice once and start its einvoice-inbound run once; the same bytes again return the stored document."""
    decoded = json.dumps(to_dict(decode(content)))
    digest = hashlib.sha256(content).hexdigest()
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            """
            INSERT INTO einvoice.document
                (tenant_id, direction, sha256, content, decoded, received_by, retention_until)
            VALUES ($1, 'in', $2, $3, $4::jsonb, $5,
                    make_date(extract(year FROM now())::int + 8, 12, 31))
            ON CONFLICT (tenant_id, direction, sha256) DO NOTHING
            """,
            ctx.tenant_id,
            digest,
            content,
            decoded,
            str(ctx.principal_id or ctx.subject),
        )
        document_id = await conn.fetchval(
            "SELECT document_id FROM einvoice.document"
            " WHERE tenant_id = $1 AND direction = 'in' AND sha256 = $2",
            ctx.tenant_id,
            digest,
        )
    definition = (default_examples_dir() / "workflows" / "einvoice_inbound.yaml").read_text(
        encoding="utf-8"
    )
    await ensure_core_workflow_definition(pool, ctx, slug=SLUG, definition_yaml=definition)
    run = await start_workflow_run(
        pool,
        ctx,
        slug=SLUG,
        input_json={"document_id": str(document_id)},
        trigger_kind="SYSTEM",
        idempotency_key=f"{SLUG}:{ctx.tenant_id}:{document_id}",
        platform=True,
    )
    return {"document_id": str(document_id), "run_id": str(run.run_id), "duplicate": run.reused}


@router.post("/inbound", status_code=201)
async def receive_inbound(request: Request, ctx: SecurityContext = Depends(_receiver)) -> dict:
    return await receive(_pool, ctx, await request.body())


@router.get("/documents/{document_id}")
async def get_document(
    document_id: uuid.UUID, ctx: SecurityContext = Depends(_receiver)
) -> dict[str, Any]:
    async with rls_connection(_pool, ctx) as conn:
        document = await conn.fetchrow(
            """
            SELECT document_id::text, direction, sha256, decoded::text, received_by, received_at,
                   retention_until
            FROM einvoice.document WHERE tenant_id = $1 AND document_id = $2
            """,
            ctx.tenant_id,
            document_id,
        )
        if document is None:
            raise AppError("EINVOICE_DOCUMENT_NOT_FOUND", meta={"document_id": str(document_id)})
        events = await conn.fetch(
            "SELECT kind, data::text, recorded_by, recorded_at FROM einvoice.event"
            " WHERE tenant_id = $1 AND document_id = $2 ORDER BY recorded_at",
            ctx.tenant_id,
            document_id,
        )
    return {
        **dict(document),
        "decoded": json.loads(document["decoded"]),
        "events": [{**dict(e), "data": json.loads(e["data"])} for e in events],
    }


async def _document(pool: Any, ctx: SecurityContext, task_input: dict) -> Any:
    async with rls_connection(pool, ctx) as conn:
        return await conn.fetchrow(
            "SELECT content, decoded::text FROM einvoice.document"
            " WHERE tenant_id = $1 AND document_id = $2",
            ctx.tenant_id,
            uuid.UUID(task_input["run_input"]["document_id"]),
        )


async def _record(
    pool: Any,
    ctx: SecurityContext,
    task_input: dict,
    kind: str,
    data: dict,
    recorded_by: str,
    report: bytes | None = None,
) -> None:
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            """
            INSERT INTO einvoice.event (tenant_id, document_id, kind, data, report, recorded_by)
            VALUES ($1, $2, $3, $4::jsonb, $5, $6)
            """,
            ctx.tenant_id,
            uuid.UUID(task_input["run_input"]["document_id"]),
            kind,
            json.dumps(data),
            report,
            recorded_by,
        )


@log_call("einvoice.validate")
async def validate_document(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """System step: validate the archived XML with the KoSIT daemon and record the validated event."""
    content = (await _document(pool, ctx, task_input))["content"]
    async with httpx.AsyncClient(
        base_url=get_setting("DIBASO_KOSIT_VALIDATOR_URL", "http://kosit-validator:8080"),
        timeout=60,
    ) as client:
        result = await validate(client, content)
    data = {"accepted": result.accepted, "messages": [asdict(m) for m in result.messages]}
    await _record(pool, ctx, task_input, "validated", data, "system", result.report)
    return data


@log_call("einvoice.match_supplier")
async def match_supplier(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """System step: the supplier is the one organization whose VAT number equals the seller VAT ID (BT-31)."""
    decoded = json.loads((await _document(pool, ctx, task_input))["decoded"])
    vat = (
        (decoded["invoice"].get("seller", {}).get("vat_identifier") or "").replace(" ", "").upper()
    )
    async with rls_connection(pool, ctx) as conn:
        parties = await conn.fetch(
            "SELECT party_id::text FROM mdm.organization"
            " WHERE tenant_id = $1 AND $2 <> '' AND upper(replace(vat_number, ' ', '')) = $2 LIMIT 2",
            ctx.tenant_id,
            vat,
        )
    matched = len(parties) == 1
    return {
        "matched": matched,
        "party_id": parties[0][0] if matched else None,
        "vat_identifier": vat,
    }


@log_call("einvoice.decide")
async def decide(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """System step: record the run's outcome (accepted or rejected) with the supplier and the reviewer, if any."""
    review = task_input["upstream"].get("review") or {}
    data = {
        "supplier_party_id": task_input["upstream"]["match"]["party_id"],
        "reason": review.get("reason"),
    }
    outcome = task_input["mapping"]["outcome"]
    await _record(pool, ctx, task_input, outcome, data, review.get("decided_by", "system"))
    return {"outcome": outcome, **data}


STEPS = {
    "einvoice.validate": validate_document,
    "einvoice.match_supplier": match_supplier,
    "einvoice.decide": decide,
}
