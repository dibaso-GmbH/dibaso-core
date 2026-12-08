from __future__ import annotations

import os
from dataclasses import dataclass

import sqlalchemy as sa
from sqlalchemy import Column, DateTime, MetaData, Table, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=NAMING_CONVENTION)


# ── Column.info helpers ──────────────────────────────────────────────────────
# Every managed column carries an info dict with 8 required keys consumed by
# the query-catalog introspection pipeline (W1a / vNext plan).


def _info(
    description: str,
    *,
    classification: str = "INTERNAL",
    visibility: str = "TENANT_PUBLIC",
    masking: str = "NONE",
    owner_kind: str = "core",
    owner_id: str | None = None,
    queryable: bool = True,
    writable: bool = False,
) -> dict:
    return {
        "description": description,
        "classification": classification,
        "visibility_scope": visibility,
        "default_masking_policy": masking,
        "field_owner_kind": owner_kind,
        "field_owner_id": owner_id,
        "queryable": queryable,
        "writable": writable,
    }


# ── Convenience aliases for common classification profiles ───────────────────
def _TENANT_ID(desc="Tenant isolation key"):
    return _info(desc)


def _PK_UUID(desc):
    return _info(desc)


def _CREATED_AT():
    return _info("Row creation timestamp")


def _UPDATED_AT():
    return _info("Row last-modified timestamp")


def _STATUS(desc="Lifecycle status"):
    return _info(desc)


@dataclass(frozen=True, slots=True)
class AlembicUrlPair:
    async_url: str
    sync_url: str


def to_sync_sqlalchemy_url(url: str) -> str:
    """Convert asyncpg/plain postgres URL to a sync SQLAlchemy URL for Alembic.

    Examples:
      postgresql://...              -> postgresql+psycopg://...
      postgresql+asyncpg://...      -> postgresql+psycopg://...
    """
    if url.startswith("postgresql+psycopg://"):
        return url
    if url.startswith("postgresql+asyncpg://"):
        return "postgresql+psycopg://" + url[len("postgresql+asyncpg://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    return url


def database_urls_from_env(prefix: str = "DIBASO") -> AlembicUrlPair:
    async_url = os.getenv(f"{prefix}_DATABASE_URL") or os.getenv("DATABASE_URL")
    if not async_url:
        raise RuntimeError("DATABASE_URL not configured")
    return AlembicUrlPair(async_url=async_url, sync_url=to_sync_sqlalchemy_url(async_url))


# Shared UI preference tables owned by the public framework.

ui_role_profile = Table(
    "role_profile",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), primary_key=True, info=_TENANT_ID()),
    Column("role_key", Text, primary_key=True, info=_info("Role identifier (e.g. ADMIN, AGENT)")),
    Column("entity_key", Text, primary_key=True, info=_info("Entity type this profile applies to")),
    Column("view_key", Text, primary_key=True, info=_info("View variant identifier")),
    Column("payload", JSONB, nullable=False, info=_info("Role-level view configuration payload")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="ui",
)

ui_user_view_preference = Table(
    "user_view_preference",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), primary_key=True, info=_TENANT_ID()),
    Column(
        "principal_id",
        UUID(as_uuid=True),
        primary_key=True,
        info=_info("User identity", visibility="OWNER_CONFIDENTIAL"),
    ),
    Column(
        "entity_key", Text, primary_key=True, info=_info("Entity type this preference applies to")
    ),
    Column("view_key", Text, primary_key=True, info=_info("View variant identifier")),
    Column("payload", JSONB, nullable=False, info=_info("User-level view configuration payload")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="ui",
)

# Business Workflow tables (biz_*) — replaces legacy checkpoint/report_job/hitl_request.
biz_workflow_definition = Table(
    "biz_workflow_definition",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "workflow_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Workflow definition identifier"),
    ),
    Column("slug", Text, nullable=False, info=_info("Human-readable workflow identifier")),
    Column("version", Text, nullable=False, info=_info("Semantic version string")),
    Column(
        "version_ordinal",
        sa.Integer,
        nullable=False,
        info=_info("Monotonic version number within a slug"),
    ),
    Column(
        "enabled",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_info("Whether this definition is active"),
    ),
    Column("schedule_json", JSONB, nullable=True, info=_info("Optional cron/interval schedule")),
    Column(
        "definition_yaml",
        Text,
        nullable=False,
        info=_info("YAML workflow definition (immutable)", classification="CONFIDENTIAL"),
    ),
    Column(
        "definition_hash",
        Text,
        nullable=False,
        info=_info("SHA-256 hash of definition_yaml (immutable)"),
    ),
    Column(
        "source_kind",
        Text,
        nullable=False,
        info=_info("Origin: CORE, EXTENSION, TENANT, or PLATFORM"),
    ),
    Column(
        "source_ref",
        Text,
        nullable=True,
        info=_info("Optional reference to source (extension_id, etc.)"),
    ),
    Column(
        "effective_snapshot_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Link to platform extension snapshot"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("created_by", Text, nullable=False, info=_info("Principal who created this definition")),
    schema="workflow",
)

biz_workflow_run = Table(
    "biz_workflow_run",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "run_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Workflow run identifier"),
    ),
    Column(
        "workflow_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_info("FK to biz_workflow_definition"),
    ),
    Column("slug", Text, nullable=False, info=_info("Workflow slug at time of run start")),
    Column("version", Text, nullable=False, info=_info("Workflow version at time of run start")),
    Column("status", Text, nullable=False, info=_STATUS("Run lifecycle status")),
    Column(
        "started_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("When the run began execution"),
    ),
    Column(
        "ended_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("When the run completed/failed"),
    ),
    Column(
        "next_tick_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("Next scheduler evaluation time"),
    ),
    Column("trigger_kind", Text, nullable=False, info=_info("How the run was triggered")),
    Column("trigger_ref", Text, nullable=True, info=_info("Reference to trigger source")),
    Column("input_json", JSONB, nullable=True, info=_info("Run input parameters")),
    Column(
        "context_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_info("Mutable run context"),
    ),
    Column("output_json", JSONB, nullable=True, info=_info("Run output after completion")),
    Column("idempotency_key", Text, nullable=True, info=_info("Prevents duplicate runs")),
    Column(
        "collab_thread_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Linked collaboration thread"),
    ),
    Column(
        "primary_resource_urn",
        Text,
        nullable=True,
        info=_info("Primary resource this run operates on"),
    ),
    Column(
        "run_revision",
        sa.Integer,
        nullable=False,
        server_default="1",
        info=_info("Incremented on rewind"),
    ),
    Column(
        "last_heartbeat_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("Last scheduler heartbeat"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("created_by", Text, nullable=False, info=_info("Principal who started the run")),
    schema="workflow",
)

biz_task_instance = Table(
    "biz_task_instance",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "task_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Task instance identifier"),
    ),
    Column("run_id", UUID(as_uuid=True), nullable=False, info=_info("FK to biz_workflow_run")),
    Column("node_key", Text, nullable=False, info=_info("Node key from workflow definition")),
    Column("status", Text, nullable=False, info=_STATUS("Task lifecycle status")),
    Column(
        "actor_kind",
        Text,
        nullable=False,
        info=_info("Who performs this task (HUMAN/AGENT/ROBOT/SYSTEM)"),
    ),
    Column("assignee_kind", Text, nullable=True, info=_info("How assignee is resolved")),
    Column(
        "assignee_ref",
        Text,
        nullable=True,
        info=_info("Assignee reference (principal_id, group_id, role)"),
    ),
    Column(
        "priority",
        sa.Integer,
        nullable=False,
        server_default="0",
        info=_info("Task priority (higher = more urgent)"),
    ),
    Column(
        "attempt",
        sa.Integer,
        nullable=False,
        server_default="0",
        info=_info("Current attempt number"),
    ),
    Column(
        "max_attempts",
        sa.Integer,
        nullable=False,
        server_default="3",
        info=_info("Maximum retry attempts"),
    ),
    Column("retry_policy_json", JSONB, nullable=True, info=_info("Retry policy configuration")),
    Column("timeout_seconds", sa.Integer, nullable=True, info=_info("Task timeout in seconds")),
    Column(
        "timeout_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("Absolute timeout deadline"),
    ),
    Column(
        "retry_at", DateTime(timezone=True), nullable=True, info=_info("When retry is eligible")
    ),
    Column(
        "started_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("When the task started execution"),
    ),
    Column(
        "ended_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("When the task completed/failed"),
    ),
    Column("last_error", Text, nullable=True, info=_info("Last error message")),
    Column("last_error_json", JSONB, nullable=True, info=_info("Structured error details")),
    Column("input_json", JSONB, nullable=True, info=_info("Task input parameters")),
    Column("output_json", JSONB, nullable=True, info=_info("Task output after completion")),
    Column(
        "collab_thread_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Linked collaboration thread"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("created_by", Text, nullable=False, info=_info("Principal who created this task")),
    schema="workflow",
)

biz_task_attempt = Table(
    "biz_task_attempt",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "attempt_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Task attempt identifier"),
    ),
    Column("task_id", UUID(as_uuid=True), nullable=False, info=_info("FK to biz_task_instance")),
    Column("attempt_no", sa.Integer, nullable=False, info=_info("Attempt number (1-based)")),
    Column(
        "started_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_info("When the attempt started"),
    ),
    Column(
        "ended_at", DateTime(timezone=True), nullable=True, info=_info("When the attempt ended")
    ),
    Column("executor_id", Text, nullable=True, info=_info("Executor that handled this attempt")),
    Column("trace_id", Text, nullable=True, info=_info("OpenTelemetry trace ID")),
    Column("span_id", Text, nullable=True, info=_info("OpenTelemetry span ID")),
    Column("status", Text, nullable=False, info=_STATUS("Attempt status")),
    Column("log_json", JSONB, nullable=True, info=_info("Execution log")),
    Column(
        "evidence_ref",
        Text,
        nullable=True,
        info=_info("Evidence reference (e.g. approval document)"),
    ),
    schema="workflow",
)

biz_run_event = Table(
    "biz_run_event",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "event_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Run event identifier"),
    ),
    Column("run_id", UUID(as_uuid=True), nullable=False, info=_info("FK to biz_workflow_run")),
    Column(
        "task_id", UUID(as_uuid=True), nullable=True, info=_info("Optional FK to biz_task_instance")
    ),
    Column(
        "event_type",
        Text,
        nullable=False,
        info=_info("Event type (e.g. TASK_STARTED, RUN_COMPLETED)"),
    ),
    Column("from_status", Text, nullable=True, info=_info("Status before transition")),
    Column("to_status", Text, nullable=True, info=_info("Status after transition")),
    Column("actor", Text, nullable=True, info=_info("Who triggered this event")),
    Column("data_json", JSONB, nullable=True, info=_info("Event payload")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("trace_id", Text, nullable=True, info=_info("OpenTelemetry trace ID")),
    schema="workflow",
)


# Core Composition Framework tables owned by the public framework.
platform_extension_package = Table(
    "extension_package",
    metadata,
    Column("extension_id", Text, primary_key=True, info=_info("Extension package identifier")),
    Column("version", Text, primary_key=True, info=_info("Semantic version of this package")),
    Column(
        "kind",
        Text,
        nullable=False,
        server_default="field_extension",
        info=_info("Package kind (field_extension, bundle_extension, etc.)"),
    ),
    Column("manifest_json", JSONB, nullable=False, info=_info("Full extension manifest")),
    Column("sha256", Text, nullable=False, info=_info("SHA-256 hash of the package contents")),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="AVAILABLE",
        info=_STATUS("Package lifecycle status"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

platform_extension_bundle = Table(
    "extension_bundle",
    metadata,
    Column("bundle_id", Text, primary_key=True, info=_info("Bundle identifier")),
    Column("version", Text, primary_key=True, info=_info("Semantic version of this bundle")),
    Column(
        "manifest_json",
        JSONB,
        nullable=False,
        info=_info("Full bundle manifest with resolved extensions"),
    ),
    Column("sha256", Text, nullable=False, info=_info("SHA-256 hash of the bundle contents")),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="AVAILABLE",
        info=_STATUS("Bundle lifecycle status"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

platform_extension_plan = Table(
    "extension_plan",
    metadata,
    Column(
        "plan_id", UUID(as_uuid=True), primary_key=True, info=_PK_UUID("Activation plan identifier")
    ),
    Column("bundle_id", Text, nullable=False, info=_info("Target bundle identifier")),
    Column("bundle_version", Text, nullable=False, info=_info("Target bundle version")),
    Column(
        "resolved_order",
        JSONB,
        nullable=False,
        info=_info("Topologically sorted extension application order"),
    ),
    Column(
        "conflicts_json", JSONB, nullable=False, info=_info("Detected conflicts between extensions")
    ),
    Column(
        "migration_plan_json",
        JSONB,
        nullable=False,
        info=_info("SQL migration plan for this activation"),
    ),
    Column(
        "test_plan_json", JSONB, nullable=False, info=_info("Test suites to run before activation")
    ),
    Column(
        "effective_metadata_hash",
        Text,
        nullable=False,
        info=_info("Hash of the effective metadata after activation"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

platform_extension_snapshot = Table(
    "extension_snapshot",
    metadata,
    Column(
        "snapshot_id",
        UUID(as_uuid=True),
        primary_key=True,
        info=_PK_UUID("Immutable snapshot identifier"),
    ),
    Column("bundle_id", Text, nullable=False, info=_info("Source bundle identifier")),
    Column("bundle_version", Text, nullable=False, info=_info("Source bundle version")),
    Column(
        "entity_snapshot_json",
        JSONB,
        nullable=False,
        info=_info("Entity metadata snapshot (tables, columns, patches)"),
    ),
    Column(
        "ui_snapshot_json",
        JSONB,
        nullable=False,
        info=_info("UI metadata snapshot (views, sections, fields)"),
    ),
    Column("mcp_snapshot_json", JSONB, nullable=False, info=_info("MCP tool surface snapshot")),
    Column(
        "security_snapshot_json",
        JSONB,
        nullable=False,
        info=_info("Security policy snapshot (RLS, capabilities)"),
    ),
    Column("hash", Text, nullable=False, info=_info("SHA-256 hash of all snapshot content")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

platform_extension_activation = Table(
    "extension_activation",
    metadata,
    Column(
        "activation_id",
        UUID(as_uuid=True),
        primary_key=True,
        info=_PK_UUID("Activation record identifier"),
    ),
    Column(
        "tenant_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_TENANT_ID("Tenant scope (null = global activation)"),
    ),
    Column("bundle_id", Text, nullable=False, info=_info("Activated bundle identifier")),
    Column("bundle_version", Text, nullable=False, info=_info("Activated bundle version")),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="PLANNED",
        info=_STATUS("Activation lifecycle status (PLANNED/ACTIVE/ROLLED_BACK)"),
    ),
    Column(
        "activated_by",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Principal who triggered activation"),
    ),
    Column(
        "activated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_info("Timestamp of activation"),
    ),
    Column(
        "plan_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_info("Reference to the activation plan"),
    ),
    Column(
        "snapshot_id",
        UUID(as_uuid=True),
        sa.ForeignKey("platform.extension_snapshot.snapshot_id"),
        nullable=True,
        info=_info("Reference to the effective snapshot"),
    ),
    schema="platform",
)

platform_extension_test_run = Table(
    "extension_test_run",
    metadata,
    Column(
        "test_run_id", UUID(as_uuid=True), primary_key=True, info=_PK_UUID("Test run identifier")
    ),
    Column(
        "plan_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_info("Reference to the activation plan"),
    ),
    Column("suite_name", Text, nullable=False, info=_info("Test suite name")),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="QUEUED",
        info=_STATUS("Test run status (QUEUED/RUNNING/PASSED/FAILED)"),
    ),
    Column(
        "results_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_info("Test results payload"),
    ),
    Column(
        "started_at", DateTime(timezone=True), nullable=True, info=_info("Test run start timestamp")
    ),
    Column(
        "finished_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("Test run completion timestamp"),
    ),
    schema="platform",
)


# ── Query Catalog & Migration Ledger tables (vNext W1) ──────────────────────

platform_extension_migration_state = Table(
    "extension_migration_state",
    metadata,
    Column("extension_id", Text, primary_key=True, info=_info("Extension package identifier")),
    Column(
        "extension_version",
        Text,
        primary_key=True,
        info=_info("Extension version that shipped this migration"),
    ),
    Column(
        "migration_id",
        Text,
        primary_key=True,
        info=_info("Unique migration identifier within the extension"),
    ),
    Column("checksum", Text, nullable=False, info=_info("SHA-256 checksum of the migration SQL")),
    Column(
        "applied_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_info("Timestamp when migration was applied"),
    ),
    Column(
        "applied_by_plan_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Activation plan that triggered this migration"),
    ),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="APPLIED",
        info=_STATUS("Migration status (APPLIED/ROLLED_BACK)"),
    ),
    schema="platform",
)

platform_column_catalog = Table(
    "column_catalog",
    metadata,
    Column(
        "effective_snapshot_id",
        UUID(as_uuid=True),
        sa.ForeignKey("platform.extension_snapshot.snapshot_id"),
        primary_key=True,
        info=_info("Snapshot this catalog entry belongs to"),
    ),
    Column(
        "table_fqn", Text, primary_key=True, info=_info("Fully qualified table name (schema.table)")
    ),
    Column("column_name", Text, primary_key=True, info=_info("Column name")),
    Column("column_type", Text, nullable=False, info=_info("SQL type name")),
    Column(
        "nullable",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_info("Whether the column accepts NULL"),
    ),
    Column(
        "description",
        Text,
        nullable=False,
        server_default="",
        info=_info("Human-readable column description"),
    ),
    Column(
        "classification",
        Text,
        nullable=False,
        server_default="INTERNAL",
        info=_info("Data classification level"),
    ),
    Column(
        "visibility_scope",
        Text,
        nullable=False,
        server_default="TENANT_PUBLIC",
        info=_info("Visibility scope for this column"),
    ),
    Column(
        "default_masking_policy",
        Text,
        nullable=False,
        server_default="NONE",
        info=_info("Default masking policy"),
    ),
    Column(
        "field_owner_kind",
        Text,
        nullable=False,
        server_default="core",
        info=_info("Owner kind (core/extension/bundle/gateway)"),
    ),
    Column(
        "field_owner_id",
        Text,
        nullable=True,
        info=_info("Owner identifier (extension_id, bundle_id, etc.)"),
    ),
    Column(
        "queryable",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_info("Whether this column can appear in query results"),
    ),
    Column(
        "writable",
        sa.Boolean,
        nullable=False,
        server_default="false",
        info=_info("Whether this column accepts external writes"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

platform_relationship_catalog = Table(
    "relationship_catalog",
    metadata,
    Column(
        "effective_snapshot_id",
        UUID(as_uuid=True),
        sa.ForeignKey("platform.extension_snapshot.snapshot_id"),
        primary_key=True,
        info=_info("Snapshot this relationship belongs to"),
    ),
    Column("relationship_id", Text, primary_key=True, info=_info("Unique relationship identifier")),
    Column(
        "source_table_fqn", Text, nullable=False, info=_info("Source table fully qualified name")
    ),
    Column("source_column", Text, nullable=False, info=_info("Source column name (FK column)")),
    Column(
        "target_table_fqn", Text, nullable=False, info=_info("Target table fully qualified name")
    ),
    Column(
        "target_column", Text, nullable=False, info=_info("Target column name (PK/unique column)")
    ),
    Column(
        "cardinality",
        Text,
        nullable=False,
        server_default="many_to_one",
        info=_info("Relationship cardinality (many_to_one, one_to_one, one_to_many)"),
    ),
    Column(
        "depth_cost",
        sa.Integer,
        nullable=False,
        server_default="1",
        info=_info("Join depth cost for safety validation"),
    ),
    Column(
        "description",
        Text,
        nullable=False,
        server_default="",
        info=_info("Human-readable relationship description"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

platform_query_catalog = Table(
    "query_catalog",
    metadata,
    Column(
        "catalog_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Query catalog entry identifier"),
    ),
    Column(
        "effective_snapshot_id",
        UUID(as_uuid=True),
        sa.ForeignKey("platform.extension_snapshot.snapshot_id"),
        nullable=False,
        info=_info("Snapshot this query belongs to"),
    ),
    Column(
        "query_key",
        Text,
        nullable=False,
        info=_info("Unique query key (e.g. mdm.person/search_phonetic)"),
    ),
    Column(
        "query_version_ordinal",
        sa.Integer,
        nullable=False,
        server_default="1",
        info=_info("Monotonic version number within a query key"),
    ),
    Column(
        "query_class",
        Text,
        nullable=False,
        server_default="lookup",
        info=_info(
            "Query class (lookup/detail/list/aggregate/relationship_expansion/projection_read/gateway_read)"
        ),
    ),
    Column(
        "sql_text",
        Text,
        nullable=False,
        info=_info(
            "Compiled SQL text", classification="CONFIDENTIAL", visibility="OWNER_CONFIDENTIAL"
        ),
    ),
    Column(
        "param_spec",
        JSONB,
        nullable=False,
        server_default=sa.text("'[]'::jsonb"),
        info=_info("Parameter specification for the query"),
    ),
    Column(
        "sha256",
        Text,
        nullable=False,
        info=_info("SHA-256 hash of sql_text for integrity verification"),
    ),
    Column(
        "query_revision_hash",
        Text,
        nullable=False,
        info=_info("SHA-256 hash of full spec + params + metadata"),
    ),
    Column(
        "owner_kind",
        Text,
        nullable=False,
        server_default="core",
        info=_info("Owner kind (core/extension/bundle/gateway)"),
    ),
    Column("owner_id", Text, nullable=True, info=_info("Owner identifier")),
    Column(
        "projection_mode",
        Text,
        nullable=False,
        server_default="LIVE_CORE_READ",
        info=_info(
            "Projection mode (LIVE_CORE_READ/MATERIALIZED_ONE_WAY/MATERIALIZED_MULTI_SOURCE/EXTERNAL_GATEWAY)"
        ),
    ),
    Column(
        "bundle_mode",
        Text,
        nullable=False,
        server_default="UNMANAGED_DEV",
        info=_info("Bundle mode (UNMANAGED_DEV/MANAGED_RELEASE)"),
    ),
    Column(
        "classification",
        Text,
        nullable=False,
        server_default="INTERNAL",
        info=_info("Data classification of query results"),
    ),
    Column(
        "visibility_scope",
        Text,
        nullable=False,
        server_default="TENANT_PUBLIC",
        info=_info("Visibility scope for query results"),
    ),
    Column(
        "required_capabilities",
        JSONB,
        nullable=False,
        server_default=sa.text("'[]'::jsonb"),
        info=_info("Capabilities required to execute this query"),
    ),
    Column(
        "approval_status",
        Text,
        nullable=False,
        server_default="PENDING",
        info=_STATUS("Approval status (PENDING/APPROVED/REJECTED)"),
    ),
    Column(
        "approved_by",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Principal who approved this query"),
    ),
    Column(
        "approved_at", DateTime(timezone=True), nullable=True, info=_info("Timestamp of approval")
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    sa.UniqueConstraint(
        "effective_snapshot_id",
        "query_key",
        "query_version_ordinal",
        name="uq_query_catalog_snapshot_key_ordinal",
    ),
    schema="platform",
)

platform_query_catalog_audit = Table(
    "query_catalog_audit",
    metadata,
    Column(
        "audit_id",
        sa.BigInteger,
        primary_key=True,
        autoincrement=True,
        info=_PK_UUID("Auto-increment audit identifier"),
    ),
    Column(
        "catalog_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_info("Reference to the query catalog entry"),
    ),
    Column("previous_status", Text, nullable=False, info=_info("Status before the change")),
    Column("new_status", Text, nullable=False, info=_info("Status after the change")),
    Column(
        "changed_by", UUID(as_uuid=True), nullable=True, info=_info("Principal who made the change")
    ),
    Column("reason", Text, nullable=True, info=_info("Reason for the status change")),
    Column(
        "changed_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_info("Timestamp of the status change"),
    ),
    schema="platform",
)

platform_environment_reference = Table(
    "environment_reference",
    metadata,
    Column("reference_key", Text, primary_key=True, info=_info("Unique reference key")),
    Column(
        "environment",
        Text,
        nullable=False,
        server_default="default",
        info=_info("Environment name (default, staging, production)"),
    ),
    Column(
        "reference_type",
        Text,
        nullable=False,
        server_default="url",
        info=_info("Reference type (url, dsn, api_key_ref)"),
    ),
    Column(
        "value",
        Text,
        nullable=False,
        info=_info(
            "Reference value", classification="CONFIDENTIAL", visibility="OWNER_CONFIDENTIAL"
        ),
    ),
    Column(
        "description",
        Text,
        nullable=False,
        server_default="",
        info=_info("Human-readable description"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="platform",
)


# ── Trace-based retrieval helpers ────────────────────────────────────────────


def select_run_events_by_trace(trace_id: str):
    """Return a select() for workflow run events matching a given trace_id."""
    return sa.select(biz_run_event).where(biz_run_event.c.trace_id == trace_id)


def select_task_attempts_by_trace(trace_id: str):
    """Return a select() for task attempts matching a given trace_id."""
    return sa.select(biz_task_attempt).where(biz_task_attempt.c.trace_id == trace_id)
