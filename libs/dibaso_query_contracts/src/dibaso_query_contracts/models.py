"""Core data models and enumerations for the query catalog system."""

from __future__ import annotations

from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field

# ── Enumerations ─────────────────────────────────────────────────────────────


class QueryClass(StrEnum):
    LOOKUP = "lookup"
    DETAIL = "detail"
    LIST = "list"
    AGGREGATE = "aggregate"
    RELATIONSHIP_EXPANSION = "relationship_expansion"
    PROJECTION_READ = "projection_read"
    GATEWAY_READ = "gateway_read"


class ProjectionMode(StrEnum):
    LIVE_CORE_READ = "LIVE_CORE_READ"
    MATERIALIZED_ONE_WAY = "MATERIALIZED_ONE_WAY"
    MATERIALIZED_MULTI_SOURCE = "MATERIALIZED_MULTI_SOURCE"
    EXTERNAL_GATEWAY = "EXTERNAL_GATEWAY"


class OwnerKind(StrEnum):
    CORE = "core"
    EXTENSION = "extension"
    BUNDLE = "bundle"
    GATEWAY = "gateway"


class BundleMode(StrEnum):
    UNMANAGED_DEV = "UNMANAGED_DEV"
    MANAGED_RELEASE = "MANAGED_RELEASE"


class ApprovalMethod(StrEnum):
    AUTO_RULE = "AUTO_RULE"
    DETERMINISTIC_CHECK = "DETERMINISTIC_CHECK"
    HUMAN_HITL = "HUMAN_HITL"


class FieldClassification(StrEnum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    FINANCIAL_SENSITIVE = "FINANCIAL_SENSITIVE"
    HR_SENSITIVE = "HR_SENSITIVE"


class VisibilityScope(StrEnum):
    TENANT_PUBLIC = "TENANT_PUBLIC"
    GROUP_SHARED = "GROUP_SHARED"
    OWNER_CONFIDENTIAL = "OWNER_CONFIDENTIAL"
    PARTNER_SHARED = "PARTNER_SHARED"


class MaskingPolicy(StrEnum):
    NONE = "NONE"
    MASK_LAST4 = "MASK_LAST4"
    HIDE = "HIDE"
    REDACT = "REDACT"


# ── Catalog entry models ────────────────────────────────────────────────────


class ColumnCatalogEntry(BaseModel):
    """A single column's metadata in the compiled catalog."""

    effective_snapshot_id: UUID
    table_fqn: str
    column_name: str
    column_type: str
    nullable: bool = True
    description: str = ""
    classification: FieldClassification = FieldClassification.INTERNAL
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_PUBLIC
    default_masking_policy: MaskingPolicy = MaskingPolicy.NONE
    field_owner_kind: OwnerKind = OwnerKind.CORE
    field_owner_id: str | None = None
    queryable: bool = True
    writable: bool = False


class RelationshipCatalogEntry(BaseModel):
    """A declared join path between two tables."""

    effective_snapshot_id: UUID
    relationship_id: str
    source_table_fqn: str
    source_column: str
    target_table_fqn: str
    target_column: str
    cardinality: str = "many_to_one"
    depth_cost: int = 1
    description: str = ""


# ── Query spec and contract models ──────────────────────────────────────────


class QuerySpec(BaseModel):
    """Source-controlled query specification (input to the compiler)."""

    query_key: str = Field(..., description="Unique key, e.g. mdm.person/search_phonetic")
    query_class: QueryClass = QueryClass.LOOKUP
    table_fqn: str = Field(..., description="Primary table fully qualified name")
    sql_template: str = Field(..., description="SQL template with $N placeholders")
    param_spec: list[dict] = Field(default_factory=list)
    join_paths: list[str] = Field(
        default_factory=list, description="Declared relationship_ids used in JOINs"
    )
    classification: FieldClassification = FieldClassification.INTERNAL
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_PUBLIC
    required_capabilities: list[str] = Field(default_factory=list)
    owner_kind: OwnerKind = OwnerKind.CORE
    owner_id: str | None = None
    projection_mode: ProjectionMode = ProjectionMode.LIVE_CORE_READ


class QueryContract(BaseModel):
    """Compiled, snapshot-aware read contract (output of the compiler)."""

    catalog_id: UUID | None = None
    effective_snapshot_id: UUID
    query_key: str
    query_version_ordinal: int = 1
    query_class: QueryClass = QueryClass.LOOKUP
    sql_text: str
    param_spec: list[dict] = Field(default_factory=list)
    sha256: str = Field(..., description="SHA-256 of sql_text")
    query_revision_hash: str = Field(..., description="SHA-256 of full spec + metadata")
    owner_kind: OwnerKind = OwnerKind.CORE
    owner_id: str | None = None
    projection_mode: ProjectionMode = ProjectionMode.LIVE_CORE_READ
    bundle_mode: BundleMode = BundleMode.UNMANAGED_DEV
    classification: FieldClassification = FieldClassification.INTERNAL
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_PUBLIC
    required_capabilities: list[str] = Field(default_factory=list)
    approval_status: str = "PENDING"
    approved_by: UUID | None = None
