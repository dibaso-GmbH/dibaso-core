"""Tests for Alembic / CCF migration separation (W6)."""

from __future__ import annotations

import importlib
import os
from pathlib import Path

from dibaso_composition.migrator import classify_sql_migration, _checksum


ALEMBIC_VERSIONS = Path("apps/core_api/alembic/versions")
EXTENSION_KEYWORDS = {"customer_profile_ext", "bank_account", "party_bank_account"}

# Grandfathered files that pre-date the Alembic/CCF separation guardrail.
# Do NOT add new entries here: extension-table migrations belong in the CCF
# migrator (see libs/dibaso_composition/migrator.py). Tracked under issue
# "TODO: relocate legacy extension migrations to CCF" — see LESSONS_LEARNED.
GRANDFATHERED_ALEMBIC_EXTENSION_FILES = {
    "20260226_0001_add_notes_to_customer_profile_ext.py",
    "20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py",
    "20260226_0003_create_party_bank_accounts_tables.py",
}


class TestAlembicSeparation:
    def test_no_extension_migration_files_in_alembic(self):
        """No *new* Alembic migration file may reference extension tables in SQL.

        A small allowlist of pre-existing files is grandfathered. Adding any
        new entry to that set requires an architecture review.
        """
        import re
        ext_files = []
        docstring_re = re.compile(r'^\s*""".*?"""', re.DOTALL)
        for f in ALEMBIC_VERSIONS.glob("*.py"):
            if f.name.startswith("__") or f.name in GRANDFATHERED_ALEMBIC_EXTENSION_FILES:
                continue
            content = f.read_text()
            stripped = docstring_re.sub("", content, count=1)
            for kw in EXTENSION_KEYWORDS:
                if kw in stripped:
                    ext_files.append(f"{f.name} contains '{kw}'")
        assert not ext_files, f"Extension refs in Alembic: {ext_files}"
    def test_single_alembic_head(self):
        """The chain should be linear with exactly one head."""
        revisions = {}
        for f in ALEMBIC_VERSIONS.glob("*.py"):
            if f.name.startswith("__"):
                continue
            content = f.read_text()
            rev = None
            down_rev = "NOT_FOUND"
            for line in content.splitlines():
                if line.startswith("revision = "):
                    rev = line.split("=")[1].strip().strip("'\"")
                if line.startswith("down_revision = "):
                    val = line.split("=")[1].strip().strip("'\"")
                    down_rev = None if val in ("None", "") else val
            if rev:
                revisions[rev] = down_rev

        # Find heads (revisions not referenced as down_revision by any other)
        down_revs = set(revisions.values())
        heads = [r for r in revisions if r not in down_revs]
        assert len(heads) == 1, f"Expected 1 head, got {len(heads)}: {heads}"

    def test_baseline_has_no_down_revision(self):
        """The baseline revision file should have down_revision = None."""
        path = ALEMBIC_VERSIONS / "0001_baseline.py"
        content = path.read_text()
        for line in content.splitlines():
            if line.startswith("down_revision = "):
                val = line.split("=")[1].strip().strip("'\"")
                assert val in ("None", ""), f"baseline down_revision should be None, got {val}"
                return
        assert False, "down_revision not found in 0001_baseline"


class TestMigratorChecksum:
    def test_checksum_deterministic(self):
        sql = "CREATE TABLE test (id serial);"
        assert _checksum(sql) == _checksum(sql)

    def test_classify_additive(self):
        assert classify_sql_migration("CREATE TABLE t (id int);") == "ADDITIVE_SAFE"
        assert classify_sql_migration("ALTER TABLE t ADD COLUMN x text;") == "ADDITIVE_SAFE"

    def test_classify_destructive(self):
        assert classify_sql_migration("ALTER TABLE t DROP COLUMN x;") == "DESTRUCTIVE"
        assert classify_sql_migration("DROP TABLE t;") == "DESTRUCTIVE"
