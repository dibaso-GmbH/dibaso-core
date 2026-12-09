"""backfill_phonetic_columns against Postgres."""

import subprocess
import sys
import uuid
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration
SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "backfill_phonetic_columns.py"


async def test_recomputes_stale_name_keys_of_every_row(pg_env):
    tenant = uuid.uuid4()
    names = [("Prof. Dr. Anna", "Weber", "DR ANNA"), ("Xaver", "Mueller-Luedenscheid", None)]
    conn = await pg_env.connect()
    try:
        for first, last, stale_surname in names:
            party = uuid.uuid4()
            await conn.execute(
                "INSERT INTO mdm.party(tenant_id, party_id, party_type) VALUES($1, $2, 'PERSON')",
                tenant,
                party,
            )
            await conn.execute(
                "INSERT INTO mdm.person(tenant_id, party_id, first_name, last_name, full_name_key,"
                " surname_norm) VALUES($1, $2, $3, $4, 'STALE', $5)",
                tenant,
                party,
                first,
                last,
                stale_surname,
            )
        subprocess.run(
            [sys.executable, str(SCRIPT), "--database-url", pg_env.dsn, "--batch-size", "1"],
            check=True,
            timeout=60,
        )
        rows = await conn.fetch(
            "SELECT full_name_key, title, given_names_norm, surname_norm, surname_cologne,"
            " phonetic_tokens[4], surname_dmetaphone = dmetaphone(surname_norm)"
            " FROM mdm.person WHERE tenant_id = $1",
            tenant,
        )
    finally:
        await conn.close()
    assert {tuple(r) for r in rows} == {
        ("PROFDRANNA|WEBER", "PROF DR", "ANNA", "WEBER", "317", "CLN:317", True),
        (
            "XAVER|MUELLERLUEDENSCHEID",
            None,
            "XAVER",
            "MUELLER LUEDENSCHEID",
            "65752682",
            "CLN:65752682",
            True,
        ),
    }
