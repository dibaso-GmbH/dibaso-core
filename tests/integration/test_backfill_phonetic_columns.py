"""backfill_phonetic_columns against Postgres."""

import subprocess
import sys
import uuid
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration
SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "backfill_phonetic_columns.py"


async def test_unparseable_key_does_not_stall_the_backfill(pg_env):
    tenant = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        for key in ["NOPIPE", "ANNA|MEIER"]:
            party = uuid.uuid4()
            await conn.execute(
                "INSERT INTO mdm.party(tenant_id, party_id, party_type) VALUES($1, $2, 'PERSON')",
                tenant,
                party,
            )
            await conn.execute(
                "INSERT INTO mdm.person(tenant_id, party_id, first_name, last_name, full_name_key)"
                " VALUES($1, $2, 'x', 'y', $3)",
                tenant,
                party,
                key,
            )
        subprocess.run(
            [sys.executable, str(SCRIPT), "--database-url", pg_env.dsn, "--batch-size", "1"],
            check=True,
            timeout=60,
        )
        rows = await conn.fetch(
            "SELECT full_name_key, surname_norm FROM mdm.person WHERE tenant_id = $1", tenant
        )
    finally:
        await conn.close()
    assert {tuple(r) for r in rows} == {("NOPIPE", None), ("ANNA|MEIER", "MEIER")}
