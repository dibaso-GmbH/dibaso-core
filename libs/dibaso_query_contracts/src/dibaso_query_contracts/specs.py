"""Source-controlled query specifications (input to the compiler)."""

from __future__ import annotations


from enum import StrEnum

from pydantic import BaseModel, Field

from .models import (
    FieldClassification,
    OwnerKind,
    ProjectionMode,
    QueryClass,
    VisibilityScope,
)


class QuerySpecSource(StrEnum):
    """Where a query spec originates from."""

    CORE_YAML = "core_yaml"
    EXTENSION_ARTIFACT = "extension_artifact"
    BUNDLE_ARTIFACT = "bundle_artifact"
    AUTO_GENERATED = "auto_generated"


class QuerySpecV1(BaseModel):
    """Versioned source-controlled query specification."""

    query_key: str = Field(..., description="Unique key, e.g. mdm.person/search_phonetic")
    query_class: QueryClass = QueryClass.LOOKUP
    table_fqn: str = Field(..., description="Primary table fully qualified name")
    sql_template: str = Field(..., description="SQL with $N placeholders")
    param_spec: list[dict] = Field(default_factory=list)
    join_paths: list[str] = Field(
        default_factory=list,
        description="Declared relationship_ids used in JOINs",
    )
    classification: FieldClassification = FieldClassification.INTERNAL
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_PUBLIC
    required_capabilities: list[str] = Field(default_factory=list)
    owner_kind: OwnerKind = OwnerKind.CORE
    owner_id: str | None = None
    projection_mode: ProjectionMode = ProjectionMode.LIVE_CORE_READ
    source: QuerySpecSource = QuerySpecSource.CORE_YAML
    source_entities: list[str] = Field(
        default_factory=list,
        description="Additional tables referenced in JOINs",
    )


class JoinSegment(BaseModel):
    """A single join segment in a composite query."""

    relationship_id: str
    target_table_fqn: str
    join_type: str = "INNER"
    columns: list[str] = Field(default_factory=list, description="Columns to select from target")


class CompositeQuerySpec(BaseModel):
    """Multi-entity join specification with explicit relationship paths."""

    query_key: str
    primary_spec: QuerySpecV1
    join_specs: list[JoinSegment] = Field(default_factory=list)
