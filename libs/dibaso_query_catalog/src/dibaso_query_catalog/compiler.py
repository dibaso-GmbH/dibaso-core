"""Compile QuerySpecV1 definitions into QueryContract entries for the catalog."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from uuid import UUID

import yaml
from dibaso_common.errors import AppError
from dibaso_query_contracts.models import (
    BundleMode,
    FieldClassification,
    QueryClass,
    QueryContract,
    VisibilityScope,
)
from dibaso_query_contracts.specs import QuerySpecSource, QuerySpecV1


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _revision_hash(spec: QuerySpecV1, sql: str) -> str:
    payload = json.dumps(
        {
            "query_key": spec.query_key,
            "query_class": spec.query_class.value,
            "table_fqn": spec.table_fqn,
            "sql": sql,
            "param_spec": spec.param_spec,
            "classification": spec.classification.value,
            "visibility_scope": spec.visibility_scope.value,
            "owner_kind": spec.owner_kind.value,
            "owner_id": spec.owner_id,
            "join_paths": spec.join_paths,
            "required_capabilities": spec.required_capabilities,
        },
        sort_keys=True,
    )
    return _sha256(payload)


def compile_spec(
    spec: QuerySpecV1,
    effective_snapshot_id: UUID,
    *,
    version_ordinal: int = 1,
    bundle_mode: BundleMode = BundleMode.UNMANAGED_DEV,
) -> QueryContract:
    """Compile a single QuerySpecV1 into a QueryContract.

    Raises ValueError if the spec describes a write operation.
    """
    sql = spec.sql_template.strip()

    # D8: Read-only contracts only
    upper_sql = sql.upper()
    for forbidden in ("INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ", "TRUNCATE "):
        if forbidden in upper_sql:
            raise AppError(
                "QC_FORBIDDEN_WRITE",
                meta={"query_key": spec.query_key, "operation": forbidden.strip()},
            )

    return QueryContract(
        effective_snapshot_id=effective_snapshot_id,
        query_key=spec.query_key,
        query_version_ordinal=version_ordinal,
        query_class=spec.query_class,
        sql_text=sql,
        param_spec=spec.param_spec,
        sha256=_sha256(sql),
        query_revision_hash=_revision_hash(spec, sql),
        owner_kind=spec.owner_kind,
        owner_id=spec.owner_id,
        projection_mode=spec.projection_mode,
        bundle_mode=bundle_mode,
        classification=spec.classification,
        visibility_scope=spec.visibility_scope,
        required_capabilities=spec.required_capabilities,
        approval_status="PENDING",
    )


# ── Auto-generation for standard tables ──────────────────────────────────────

_STANDARD_MUTABILITY = {"core_canonical", "append_only_ledger"}


def auto_generate_specs(
    table_fqn: str,
    pk_columns: list[str],
    queryable_columns: list[str],
    *,
    classification: FieldClassification = FieldClassification.INTERNAL,
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_PUBLIC,
    sort_key: str | None = None,
) -> list[QuerySpecV1]:
    """Auto-generate lookup/detail/list specs for a standard table."""
    specs: list[QuerySpecV1] = []
    cols = ", ".join(queryable_columns)
    sort = sort_key or pk_columns[0]

    # Lookup: by PK
    pk_where = " AND ".join(f"{pk} = ${i + 1}" for i, pk in enumerate(pk_columns))
    specs.append(
        QuerySpecV1(
            query_key=f"{table_fqn}/lookup",
            query_class=QueryClass.LOOKUP,
            table_fqn=table_fqn,
            sql_template=f"SELECT {cols} FROM {table_fqn} WHERE {pk_where}",
            param_spec=[{"name": pk, "type": "uuid"} for pk in pk_columns],
            classification=classification,
            visibility_scope=visibility_scope,
            source=QuerySpecSource.AUTO_GENERATED,
        )
    )

    # Detail: all queryable columns by PK
    specs.append(
        QuerySpecV1(
            query_key=f"{table_fqn}/detail",
            query_class=QueryClass.DETAIL,
            table_fqn=table_fqn,
            sql_template=f"SELECT {cols} FROM {table_fqn} WHERE {pk_where}",
            param_spec=[{"name": pk, "type": "uuid"} for pk in pk_columns],
            classification=classification,
            visibility_scope=visibility_scope,
            source=QuerySpecSource.AUTO_GENERATED,
        )
    )

    # List: paginated
    n = len(pk_columns)
    specs.append(
        QuerySpecV1(
            query_key=f"{table_fqn}/list",
            query_class=QueryClass.LIST,
            table_fqn=table_fqn,
            sql_template=f"SELECT {cols} FROM {table_fqn} ORDER BY {sort} LIMIT ${n + 1} OFFSET ${n + 2}",
            param_spec=[
                {"name": "limit", "type": "integer"},
                {"name": "offset", "type": "integer"},
            ],
            classification=classification,
            visibility_scope=visibility_scope,
            source=QuerySpecSource.AUTO_GENERATED,
        )
    )

    return specs


def load_specs_from_yaml(path: Path) -> list[QuerySpecV1]:
    """Load query specs from a YAML file."""
    with open(path) as f:
        raw = yaml.safe_load(f)

    if isinstance(raw, list):
        return [QuerySpecV1.model_validate(item) for item in raw]
    if isinstance(raw, dict) and "specs" in raw:
        return [QuerySpecV1.model_validate(item) for item in raw["specs"]]
    raise AppError("QC_INVALID_YAML", meta={"path": str(path)})


def load_specs_from_directory(directory: Path) -> list[QuerySpecV1]:
    """Load all query specs from YAML files in a directory."""
    specs: list[QuerySpecV1] = []
    for path in sorted(directory.glob("*.yaml")):
        specs.extend(load_specs_from_yaml(path))
    for path in sorted(directory.glob("*.yml")):
        specs.extend(load_specs_from_yaml(path))
    return specs


def compile_all(
    specs: list[QuerySpecV1],
    effective_snapshot_id: UUID,
    *,
    bundle_mode: BundleMode = BundleMode.UNMANAGED_DEV,
    existing_versions: dict[str, int] | None = None,
) -> list[QueryContract]:
    """Compile a list of specs into contracts, assigning version ordinals."""
    versions = dict(existing_versions or {})
    contracts: list[QueryContract] = []

    for spec in specs:
        ordinal = versions.get(spec.query_key, 0) + 1
        versions[spec.query_key] = ordinal
        contracts.append(
            compile_spec(
                spec,
                effective_snapshot_id,
                version_ordinal=ordinal,
                bundle_mode=bundle_mode,
            )
        )

    return contracts
