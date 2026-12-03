"""Hermetic preview runner (plan 165 G2).

Manages the disposable schema + tenant lifecycle for a single preview run and
assembles the :class:`PreviewEvidence`. The runner is deliberately decoupled
from any specific test harness: callers provide an ``asyncpg`` connection and
drive activation / scenario execution, then ask the runner to assemble
evidence. The runner owns provisioning and teardown so a preview can never
leak schema or tenant state into the host database.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

from dibaso_common.db.sql import quote_ident

from .contract import PreviewEvidence, PreviewOutcome, ScenarioResult
from .required_mode import evaluate_required_mode

if TYPE_CHECKING:  # pragma: no cover
    import asyncpg


class HermeticPreviewRunner:
    """Provision/teardown a disposable preview environment and emit evidence."""

    def __init__(self, conn: asyncpg.Connection, *, run_id: str | None = None) -> None:
        self.conn = conn
        self.run_id = run_id or uuid.uuid4().hex[:12]
        self.schema_name = f"preview_{self.run_id}"
        self.tenant_id = str(uuid.uuid4())
        self.events: list[dict[str, Any]] = []
        self._provisioned = False

    # -- lifecycle ---------------------------------------------------------

    async def provision(self) -> None:
        """Create the disposable schema and tenant for this preview."""

        # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- schema identifier quoted via quote_ident
        await self.conn.execute(f"CREATE SCHEMA IF NOT EXISTS {quote_ident(self.schema_name)}")
        await self.conn.execute("SELECT set_config('app.tenant_id', $1, false)", self.tenant_id)
        await self.conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) "
            "VALUES($1::uuid, $2::uuid, $3)",
            self.tenant_id,
            str(uuid.uuid4()),
            f"preview-{self.run_id}",
        )
        self._provisioned = True
        self.events.append(
            {"event": "provision", "schema": self.schema_name, "tenant_id": self.tenant_id}
        )

    async def teardown(self) -> None:
        """Drop the disposable schema and remove the disposable tenant rows."""

        if not self._provisioned:
            return
        # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- schema identifier quoted via quote_ident
        await self.conn.execute(f"DROP SCHEMA IF EXISTS {quote_ident(self.schema_name)} CASCADE")
        await self.conn.execute("SELECT set_config('app.tenant_id', $1, false)", self.tenant_id)
        await self.conn.execute(
            "DELETE FROM platform.tenant WHERE tenant_id = $1::uuid", self.tenant_id
        )
        self._provisioned = False
        self.events.append({"event": "teardown", "schema": self.schema_name})

    # -- synthetic data ----------------------------------------------------

    async def seed_synthetic_parties(self, count: int) -> int:
        """Seed ``count`` synthetic ``mdm.party`` rows for the preview tenant."""

        await self.conn.execute("SELECT set_config('app.tenant_id', $1, false)", self.tenant_id)
        for _ in range(count):
            await self.conn.execute(
                "INSERT INTO mdm.party(tenant_id, party_id, party_type) "
                "VALUES($1::uuid, $2::uuid, 'ORGANIZATION')",
                self.tenant_id,
                str(uuid.uuid4()),
            )
        self.events.append({"event": "seed", "table": "mdm.party", "rows": count})
        return count

    async def count_tenant_parties(self) -> int:
        """Count ``mdm.party`` rows for the preview tenant (role-independent)."""

        row = await self.conn.fetchrow(
            "SELECT count(*)::int AS n FROM mdm.party WHERE tenant_id = $1::uuid",
            self.tenant_id,
        )
        return int(row["n"]) if row else 0

    async def count_visible_parties(self) -> int:
        """Count ``mdm.party`` rows visible in the current session/RLS context."""

        row = await self.conn.fetchrow("SELECT count(*)::int AS n FROM mdm.party")
        return int(row["n"]) if row else 0

    def record_event(self, event: str, **fields: Any) -> None:
        self.events.append({"event": event, **fields})

    # -- evidence ----------------------------------------------------------

    def build_evidence(
        self,
        *,
        snapshot_id: str | None,
        activated_extensions: list[str],
        scenario_results: list[ScenarioResult],
        conformance: dict[str, Any] | None = None,
        row_counts: dict[str, int] | None = None,
    ) -> PreviewOutcome:
        """Assemble preview evidence and apply required-mode gating."""

        failures = evaluate_required_mode(activated_extensions, scenario_results)
        conf = dict(conformance or {})
        for suite, ok in conf.items():
            if not ok:
                failures.append(f"conformance suite failed: {suite}")

        evidence = PreviewEvidence(
            run_id=self.run_id,
            schema_name=self.schema_name,
            tenant_id=self.tenant_id,
            snapshot_id=snapshot_id,
            activated_extensions=list(activated_extensions),
            scenario_results=[r.to_dict() for r in scenario_results],
            conformance=conf,
            row_counts=dict(row_counts or {}),
            events=list(self.events),
            passed=len(failures) == 0,
            failures=failures,
        )
        return PreviewOutcome(passed=evidence.passed, evidence=evidence)
