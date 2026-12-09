"""Compile source-controlled query specs into read-only QueryContract entries."""

import hashlib
import json
import re
from pathlib import Path
from uuid import UUID

import yaml
from dibaso_common.errors import AppError
from dibaso_query_contracts.models import QueryContract, QuerySpec

_WRITE_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|TRUNCATE|CREATE|GRANT|REVOKE|COPY|CALL|DO|COMMENT"
    r"|REFRESH|VACUUM|LOCK)\s",
    re.IGNORECASE,
)
_REVISION_FIELDS = {
    "query_key",
    "query_class",
    "table_fqn",
    "param_spec",
    "classification",
    "visibility_scope",
    "owner_kind",
    "owner_id",
    "join_paths",
    "required_capabilities",
}


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def compile_spec(
    spec: QuerySpec, effective_snapshot_id: UUID, *, version_ordinal: int = 1
) -> QueryContract:
    sql = spec.sql_template.strip()
    write = _WRITE_SQL.search(sql)
    if write:
        raise AppError(
            "QC_FORBIDDEN_WRITE",
            meta={"query_key": spec.query_key, "operation": write.group(1).upper()},
        )
    revision = spec.model_dump(mode="json", include=_REVISION_FIELDS) | {"sql": sql}
    return QueryContract(
        effective_snapshot_id=effective_snapshot_id,
        query_key=spec.query_key,
        query_version_ordinal=version_ordinal,
        query_class=spec.query_class,
        sql_text=sql,
        param_spec=spec.param_spec,
        sha256=_sha256(sql),
        query_revision_hash=_sha256(json.dumps(revision, sort_keys=True)),
        owner_kind=spec.owner_kind,
        owner_id=spec.owner_id,
        projection_mode=spec.projection_mode,
        classification=spec.classification,
        visibility_scope=spec.visibility_scope,
        required_capabilities=spec.required_capabilities,
    )


def load_specs_from_directory(directory: Path) -> list[QuerySpec]:
    specs: list[QuerySpec] = []
    for path in sorted(p for p in directory.iterdir() if p.suffix in {".yaml", ".yml"}):
        raw = yaml.safe_load(path.read_text())
        items = raw.get("specs") if isinstance(raw, dict) else raw
        if not isinstance(items, list):
            raise AppError("QC_INVALID_YAML", meta={"path": str(path)})
        specs += [QuerySpec.model_validate(item) for item in items]
    return specs


def compile_all(
    specs: list[QuerySpec],
    effective_snapshot_id: UUID,
    *,
    existing_versions: dict[str, int] | None = None,
) -> list[QueryContract]:
    """Version ordinals continue from existing_versions per query_key."""
    versions = dict(existing_versions or {})
    contracts = []
    for spec in specs:
        versions[spec.query_key] = versions.get(spec.query_key, 0) + 1
        contracts.append(
            compile_spec(spec, effective_snapshot_id, version_ordinal=versions[spec.query_key])
        )
    return contracts
