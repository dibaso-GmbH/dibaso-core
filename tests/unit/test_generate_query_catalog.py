"""generate_query_catalog dry run and the Makefile catalog-audit recipe."""

import re
import subprocess
import sys
import uuid
from pathlib import Path

from dibaso_common.db.sqlalchemy_core import metadata
from dibaso_query_contracts.models import QueryClass, QuerySpec
from dibaso_query_introspection.sqlalchemy_scan import scan_metadata

from scripts import generate_query_catalog as gqc


async def test_dry_run_limits_report_to_table(capsys):
    assert await gqc.run("", dry_run=True, table_filter="mdm.person") == 0
    out = capsys.readouterr().out
    assert "mdm.person/search_phonetic " in out
    assert "mdm.party/lookup" not in out
    assert "Audit warnings" not in out


async def test_join_path_matches_relationship_id(monkeypatch, capsys):
    rel = scan_metadata(metadata, uuid.uuid4())[1][0]
    spec = QuerySpec(
        query_key="t/expand",
        query_class=QueryClass.RELATIONSHIP_EXPANSION,
        table_fqn=rel.source_table_fqn,
        sql_template="SELECT 1",
        join_paths=[rel.relationship_id],
    )
    monkeypatch.setattr(gqc, "load_specs_from_directory", lambda _: [spec])
    assert await gqc.run("", dry_run=True) == 0
    assert "t/expand v1  approval=DETERMINISTIC_CHECK" in capsys.readouterr().out


def test_makefile_catalog_audit_prints_reports():
    code = re.search(
        r'^catalog-audit:\n\tuv run python -c "(.*)"$', Path("Makefile").read_text(), re.MULTILINE
    ).group(1)
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    ).stdout
    assert out.splitlines()[0] == "# Column.info audit: framework"
    assert "# Column.info audit: example" in out.splitlines()
