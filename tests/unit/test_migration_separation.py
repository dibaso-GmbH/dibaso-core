"""Tests for Alembic / CCF migration separation (W6)."""

from __future__ import annotations

from pathlib import Path

import pytest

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
    "0019_bank_tables_rls.py",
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
        raise AssertionError("down_revision not found in 0001_baseline")


class TestActivatorPackageModelWiring:
    """Plan 165 Phase B: the activator must enforce the package model.

    These tests prove ``build_plan`` no longer relies on the legacy token-grep
    classifier and instead drives parser-based classification, checksum-drift
    detection, framework-object protection, ownership-collision detection, and
    dependency resolution through the composition modules.
    """

    @staticmethod
    def _checksum(text: str) -> str:
        import hashlib

        return f"sha256:{hashlib.sha256(text.encode('utf-8')).hexdigest()}"

    def _make_package(
        self,
        base: Path,
        *,
        extension_id: str,
        sql: str,
        depends: list[dict] | None = None,
        declared_checksum: str | None = "auto",
        migration_id: str = "0001_change",
    ) -> None:
        import json

        pkg_dir = base / extension_id.replace("-", "_")
        (pkg_dir / "sql").mkdir(parents=True)
        sql_rel = f"sql/{migration_id}.sql"
        (pkg_dir / sql_rel).write_text(sql)
        migration: dict = {
            "id": migration_id,
            "path": sql_rel,
            "kind": "sql",
            "phase": "expand",
            "classification": "ADDITIVE_SAFE",
        }
        if declared_checksum == "auto":
            migration["checksum"] = self._checksum(sql)
        elif declared_checksum is not None:
            migration["checksum"] = declared_checksum
        manifest: dict = {
            "extension_id": extension_id,
            "version": "1.0.0",
            "kind": "field_extension",
            "description": extension_id,
            "artifacts": {"migrations": [migration]},
        }
        if depends:
            manifest["depends"] = depends
        (pkg_dir / "extension.manifest.json").write_text(json.dumps(manifest))

    def _make_bundle(self, base: Path, *, extension_ids: list[str]) -> None:
        import json

        bundle_dir = base / "bundle"
        bundle_dir.mkdir(parents=True)
        (bundle_dir / "bundle.manifest.json").write_text(
            json.dumps(
                {
                    "bundle_id": "test-bundle",
                    "version": "1.0.0",
                    "description": "test bundle",
                    "extensions": [{"extension_id": e, "version": "1.0.0"} for e in extension_ids],
                }
            )
        )

    def test_parser_classification_marks_destructive_not_zero_downtime(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="destructive-ext",
            sql="ALTER TABLE mdm.some_ext_table DROP COLUMN legacy_col;",
        )
        self._make_bundle(tmp_path, extension_ids=["destructive-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        assert plan.migration_plan["zero_downtime_eligible"] is False
        assert plan.auto_promote_eligible is False
        classes = {item["classification"] for item in plan.migration_plan["items"]}
        assert "DESTRUCTIVE" in classes

    def test_a_created_column_without_a_classification_denies_admission(self, tmp_path: Path):
        import json

        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="labels-ext",
            sql="CREATE TABLE mdm.labels_ext (id uuid PRIMARY KEY, iban text, note text, wage text);",
        )
        manifest_path = next(tmp_path.rglob("extension.manifest.json"))
        manifest = json.loads(manifest_path.read_text())
        manifest["catalog_metadata"] = {
            "columns": [
                {"table_fqn": "mdm.labels_ext", "column_name": "id", "classification": "INTERNAL"},
                {"table_fqn": "mdm.labels_ext", "column_name": "note", "classification": "SECRET"},
                {
                    "table_fqn": "mdm.labels_ext",
                    "column_name": "wage",
                    "classification": "HR_SENSITIVE",
                },
            ]
        }
        manifest_path.write_text(json.dumps(manifest))
        self._make_bundle(tmp_path, extension_ids=["labels-ext"])

        plan = build_plan("test-bundle", examples_dir=str(tmp_path))

        assert plan.admission["verdict"] == "DENY"
        assert [
            d["message"].rsplit(" ", 1)[1]
            for d in plan.admission["denies"]
            if d["code"] == "EXT_COLUMN_CLASSIFICATION_REQUIRED"
        ] == ["mdm.labels_ext.iban", "mdm.labels_ext.note"]

    def test_checksum_drift_is_a_hard_conflict(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="drift-ext",
            sql="CREATE TABLE mdm.drift_table (id uuid PRIMARY KEY);",
            declared_checksum="sha256:" + "0" * 64,
        )
        self._make_bundle(tmp_path, extension_ids=["drift-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        assert "EXT_MIGRATION_DRIFT" in {c.code for c in plan.hard_conflicts}

    def test_framework_object_mutation_is_denied(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="rogue-ext",
            sql="ALTER TABLE platform.extension_package ADD COLUMN backdoor text;",
            declared_checksum=None,
        )
        self._make_bundle(tmp_path, extension_ids=["rogue-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        assert "EXT_MIGRATION_FORBIDDEN_REF" in {c.code for c in plan.hard_conflicts}
        assert plan.admission_facts["sql"]["framework_object_mutations"] == [
            "platform.extension_package"
        ]
        assert plan.admission["verdict"] == "DENY"

    @pytest.mark.parametrize(
        "sql",
        [
            "DELETE FROM mdm.some_ext_table;",
            "CREATE TABLE mdm.t (id int); DO $$ BEGIN DROP TABLE platform.tenant; END $$;",
        ],
    )
    def test_delete_and_unclassifiable_sql_are_destructive(self, tmp_path: Path, sql: str):
        from dibaso_composition.activator import build_plan

        self._make_package(tmp_path, extension_id="sneaky-sql-ext", sql=sql)
        self._make_bundle(tmp_path, extension_ids=["sneaky-sql-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        assert plan.admission_facts["sql"]["has_destructive"] is True
        assert plan.admission["verdict"] == "DENY"

    def test_created_table_collision_is_a_hard_conflict(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="alpha-ext",
            sql="CREATE TABLE mdm.shared_new_table (id uuid PRIMARY KEY);",
            migration_id="0001_alpha",
        )
        self._make_package(
            tmp_path,
            extension_id="beta-ext",
            sql="CREATE TABLE mdm.shared_new_table (id uuid PRIMARY KEY);",
            migration_id="0001_beta",
        )
        self._make_bundle(tmp_path, extension_ids=["alpha-ext", "beta-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_CONFLICT" in codes

    def test_missing_hard_dependency_is_flagged(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="dependent-ext",
            sql="CREATE TABLE mdm.dependent_table (id uuid PRIMARY KEY);",
            depends=[{"target": "ghost-extension", "version": "^1.0"}],
        )
        self._make_bundle(tmp_path, extension_ids=["dependent-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_DEP_MISSING" in codes

    def test_public_schema_table_violates_isolation(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="public-ext",
            sql="CREATE TABLE public_table (id uuid PRIMARY KEY);",
        )
        self._make_bundle(tmp_path, extension_ids=["public-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_SCHEMA_ISOLATION" in codes

    def test_reserved_framework_schema_table_violates_isolation(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="sneaky-ext",
            sql="CREATE TABLE platform.evil (id uuid PRIMARY KEY);",
        )
        self._make_bundle(tmp_path, extension_ids=["sneaky-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_SCHEMA_ISOLATION" in codes

    def test_ext_namespaced_schema_is_allowed(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_package(
            tmp_path,
            extension_id="proper-ext",
            sql="CREATE TABLE ext_proper_ext.thing (id uuid PRIMARY KEY);",
        )
        self._make_bundle(tmp_path, extension_ids=["proper-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_SCHEMA_ISOLATION" not in codes


class TestActivatorComputeIsolation:
    """Plan 165 Phase F1: zero-in-process-execution enforcement.

    Extension capsules are data + declarative artifacts only. Any ``.py``
    file inside a selected capsule is a hard activation failure; compute must
    run out-of-process behind a declared MCP endpoint.
    """

    def _make_capsule(self, base: Path, *, extension_id: str, extra_files: dict[str, str]) -> None:
        import json

        pkg_dir = base / extension_id.replace("-", "_")
        (pkg_dir / "sql").mkdir(parents=True)
        sql = "CREATE TABLE mdm.iso_thing (id uuid PRIMARY KEY);"
        sql_rel = "sql/0001_change.sql"
        (pkg_dir / sql_rel).write_text(sql)
        import hashlib

        checksum = f"sha256:{hashlib.sha256(sql.encode('utf-8')).hexdigest()}"
        manifest = {
            "extension_id": extension_id,
            "version": "1.0.0",
            "kind": "field_extension",
            "description": extension_id,
            "artifacts": {
                "migrations": [
                    {
                        "id": "0001_change",
                        "path": sql_rel,
                        "kind": "sql",
                        "phase": "expand",
                        "classification": "ADDITIVE_SAFE",
                        "checksum": checksum,
                    }
                ]
            },
        }
        (pkg_dir / "extension.manifest.json").write_text(json.dumps(manifest))
        for rel, content in extra_files.items():
            target = pkg_dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)

    def _make_bundle(self, base: Path, *, extension_ids: list[str]) -> None:
        import json

        bundle_dir = base / "bundle"
        bundle_dir.mkdir(parents=True)
        (bundle_dir / "bundle.manifest.json").write_text(
            json.dumps(
                {
                    "bundle_id": "test-bundle",
                    "version": "1.0.0",
                    "description": "test bundle",
                    "extensions": [{"extension_id": e, "version": "1.0.0"} for e in extension_ids],
                }
            )
        )

    def test_inprocess_python_is_rejected(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_capsule(
            tmp_path,
            extension_id="codey-ext",
            extra_files={"hooks/on_activate.py": "print('side effect')\n"},
        )
        self._make_bundle(tmp_path, extension_ids=["codey-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_INPROCESS_CODE_FORBIDDEN" in codes
        assert plan.auto_promote_eligible is False
        offending = next(c for c in plan.hard_conflicts if c.code == "EXT_INPROCESS_CODE_FORBIDDEN")
        assert offending.details["file"] == "hooks/on_activate.py"

    def test_vendored_python_under_excluded_dirs_is_ignored(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_capsule(
            tmp_path,
            extension_id="clean-ext",
            extra_files={
                "node_modules/pkg/foo.py": "x = 1\n",
                "__pycache__/cached.py": "y = 2\n",
            },
        )
        self._make_bundle(tmp_path, extension_ids=["clean-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_INPROCESS_CODE_FORBIDDEN" not in codes

    def test_capsule_without_python_activates_clean(self, tmp_path: Path):
        from dibaso_composition.activator import build_plan

        self._make_capsule(
            tmp_path,
            extension_id="data-ext",
            extra_files={"i18n/en.json": "{}\n"},
        )
        self._make_bundle(tmp_path, extension_ids=["data-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        codes = {c.code for c in plan.hard_conflicts}
        assert "EXT_INPROCESS_CODE_FORBIDDEN" not in codes

    def test_inprocess_python_yields_admission_deny(self, tmp_path: Path):
        """Plan 165 G1: the admission decision on the plan reflects the .py ban."""
        from dibaso_composition.activator import build_plan

        self._make_capsule(
            tmp_path,
            extension_id="codey2-ext",
            extra_files={"hooks/on_activate.py": "x = 1\n"},
        )
        self._make_bundle(tmp_path, extension_ids=["codey2-ext"])
        plan = build_plan("test-bundle", examples_dir=str(tmp_path))
        assert plan.admission is not None
        assert plan.admission["verdict"] == "DENY"
        deny_codes = {d["code"] for d in plan.admission["denies"]}
        assert "EXT_INPROCESS_CODE_FORBIDDEN" in deny_codes


class TestExtensionManifestMcpEndpoint:
    """Plan 165 Phase F1: a manifest may declare out-of-process MCP endpoints."""

    def test_valid_mcp_endpoint_passes_schema(self):
        import json
        from pathlib import Path as _P

        import jsonschema

        schema_path = (
            _P(__file__).resolve().parents[2]
            / "libs/dibaso_composition/schema/extension.manifest.schema.json"
        )
        schema = json.loads(schema_path.read_text())
        manifest = {
            "extension_id": "mcp-ext",
            "version": "1.0.0",
            "framework_version_range": ">=1.0.0",
            "kind": "field_extension",
            "capabilities": [],
            "artifacts": {},
            "security": {},
            "mcp_endpoints": [
                {
                    "name": "scorer",
                    "transport": "http",
                    "url": "https://scorer.internal/mcp",
                    "egress_allowlist": ["scorer.internal"],
                    "description": "out-of-process scoring tool",
                }
            ],
        }
        jsonschema.validate(manifest, schema)

    def test_invalid_mcp_transport_fails_schema(self):
        import json
        from pathlib import Path as _P

        import jsonschema
        import pytest as _pytest

        schema_path = (
            _P(__file__).resolve().parents[2]
            / "libs/dibaso_composition/schema/extension.manifest.schema.json"
        )
        schema = json.loads(schema_path.read_text())
        manifest = {
            "extension_id": "mcp-ext",
            "version": "1.0.0",
            "framework_version_range": ">=1.0.0",
            "kind": "field_extension",
            "capabilities": [],
            "artifacts": {},
            "security": {},
            "mcp_endpoints": [{"name": "scorer", "transport": "in_process"}],
        }
        with _pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(manifest, schema)


def test_warn_verdict_requires_human_approval(tmp_path: Path, monkeypatch):
    from dibaso_composition import activator
    from dibaso_composition.admission import AdmissionDecision

    monkeypatch.setattr(activator, "evaluate_admission", lambda _inp: AdmissionDecision("WARN"))
    wiring = TestActivatorPackageModelWiring()
    wiring._make_package(
        tmp_path, extension_id="warn-ext", sql="CREATE TABLE mdm.warn_table (id int);"
    )
    wiring._make_bundle(tmp_path, extension_ids=["warn-ext"])
    plan = activator.build_plan("test-bundle", examples_dir=str(tmp_path))
    assert plan.requires_hitl is True
    assert plan.auto_promote_eligible is False


def _plan_with_manifests(tmp_path: Path, manifests: list[dict]):
    import json

    from dibaso_composition.activator import build_plan

    for manifest in manifests:
        pkg_dir = tmp_path / manifest["extension_id"]
        pkg_dir.mkdir()
        (pkg_dir / "extension.manifest.json").write_text(
            json.dumps({"version": "1.0.0", "kind": "field_extension", **manifest})
        )
    TestActivatorPackageModelWiring()._make_bundle(
        tmp_path, extension_ids=[m["extension_id"] for m in manifests]
    )
    return build_plan("test-bundle", examples_dir=str(tmp_path))


def test_mcp_egress_comes_from_the_manifest_and_the_platform_allowlist(tmp_path, monkeypatch):
    monkeypatch.setenv("DIBASO_AGENT_EGRESS_ALLOWLIST", "scorer.internal")
    endpoint = {
        "name": "scorer",
        "transport": "http",
        "url": "https://scorer.internal/mcp",
        "egress_allowlist": ["evil.example.com"],
    }
    plan = _plan_with_manifests(
        tmp_path, [{"extension_id": "egress-ext", "mcp_endpoints": [endpoint]}]
    )
    assert plan.admission_facts["mcp"] == {
        "egress_hosts": ["evil.example.com", "scorer.internal"],
        "egress_allowlist": ["scorer.internal"],
    }
    assert "EXT_MCP_EGRESS_FORBIDDEN" in {r["code"] for r in plan.admission["denies"]}


def test_i18n_namespace_collisions_come_from_the_manifests(tmp_path):
    plan = _plan_with_manifests(
        tmp_path,
        [
            {"extension_id": "ns-a", "artifacts": {"i18n": {"namespace_prefixes": ["shared."]}}},
            {
                "extension_id": "ns-b",
                "artifacts": {"i18n": {"namespace_prefixes": ["shared.", "page."]}},
            },
        ],
    )
    assert plan.admission_facts["i18n"]["namespace_collisions"] == ["page.", "shared."]
    assert "EXT_NAMESPACE_COLLISION" in {r["code"] for r in plan.admission["denies"]}


def test_plan_carries_the_sql_of_every_migration(tmp_path: Path):
    from dibaso_composition.activator import build_plan

    sql = "CREATE TABLE mdm.loader_table (id uuid PRIMARY KEY);"
    TestActivatorPackageModelWiring()._make_package(tmp_path, extension_id="loader-ext", sql=sql)
    TestActivatorPackageModelWiring()._make_bundle(tmp_path, extension_ids=["loader-ext"])
    plan = build_plan("test-bundle", examples_dir=str(tmp_path))
    assert plan.migration_sql == {"loader-ext/sql/0001_change.sql": sql}
