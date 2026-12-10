"""SQLAlchemy Core metadata of the framework tables, read by Alembic and the query-catalog introspection.

Every managed column carries the eight ``info`` keys built by ``_info``; the helper names its
classification: ``_INT`` internal, ``_PII`` identifies a person or business partner, ``_CONF``
free text, opaque payloads and secrets.
"""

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


def _info(
    description: str,
    classification: str,
    *,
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


def _INT(desc, **kw):
    return _info(desc, "INTERNAL", **kw)


def _PII(desc, **kw):
    return _info(desc, "PERSONAL", **kw)


def _CONF(desc, **kw):
    return _info(desc, "CONFIDENTIAL", **kw)


def _TENANT_ID(desc="Tenant isolation key"):
    return _INT(desc)


def _CREATED_AT():
    return _INT("Row creation timestamp")


def _UPDATED_AT():
    return _INT("Row last-modified timestamp")


def _STATUS(desc="Lifecycle status"):
    return _INT(desc)


def to_sync_sqlalchemy_url(url: str) -> str:
    """``postgres://``, ``postgresql://`` or ``postgresql+asyncpg://`` URL as ``postgresql+psycopg://`` for Alembic."""
    if url.startswith("postgresql+psycopg://"):
        return url
    if url.startswith("postgresql+asyncpg://"):
        return "postgresql+psycopg://" + url[len("postgresql+asyncpg://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    return url


ui_role_profile = Table(
    "role_profile",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), primary_key=True, info=_TENANT_ID()),
    Column("role_key", Text, primary_key=True, info=_INT("Role identifier (e.g. ADMIN, AGENT)")),
    Column("entity_key", Text, primary_key=True, info=_INT("Entity type this profile applies to")),
    Column("view_key", Text, primary_key=True, info=_INT("View variant identifier")),
    Column("payload", JSONB, nullable=False, info=_INT("Role-level view configuration payload")),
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
        info=_PII("User identity", visibility="OWNER_CONFIDENTIAL"),
    ),
    Column(
        "entity_key", Text, primary_key=True, info=_INT("Entity type this preference applies to")
    ),
    Column("view_key", Text, primary_key=True, info=_INT("View variant identifier")),
    Column("payload", JSONB, nullable=False, info=_INT("User-level view configuration payload")),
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

biz_workflow_definition = Table(
    "biz_workflow_definition",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "workflow_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Workflow definition identifier"),
    ),
    Column("slug", Text, nullable=False, info=_INT("Human-readable workflow identifier")),
    Column("version", Text, nullable=False, info=_INT("Semantic version string")),
    Column(
        "version_ordinal",
        sa.Integer,
        nullable=False,
        info=_INT("Monotonic version number within a slug"),
    ),
    Column(
        "enabled",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_INT("Whether this definition is active"),
    ),
    Column("schedule_json", JSONB, nullable=True, info=_INT("Optional cron/interval schedule")),
    Column(
        "definition_yaml",
        Text,
        nullable=False,
        info=_CONF("YAML workflow definition (immutable)"),
    ),
    Column(
        "definition_hash",
        Text,
        nullable=False,
        info=_INT("SHA-256 hash of definition_yaml (immutable)"),
    ),
    Column(
        "source_kind",
        Text,
        nullable=False,
        info=_INT("Origin: CORE, EXTENSION, TENANT, or PLATFORM"),
    ),
    Column(
        "source_ref",
        Text,
        nullable=True,
        info=_INT("Optional reference to source (extension_id, etc.)"),
    ),
    Column(
        "effective_snapshot_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_INT("Link to platform extension snapshot"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("created_by", Text, nullable=False, info=_PII("Principal who created this definition")),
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
        info=_INT("Workflow run identifier"),
    ),
    Column(
        "workflow_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_INT("FK to biz_workflow_definition"),
    ),
    Column("slug", Text, nullable=False, info=_INT("Workflow slug at time of run start")),
    Column("version", Text, nullable=False, info=_INT("Workflow version at time of run start")),
    Column("status", Text, nullable=False, info=_STATUS("Run lifecycle status")),
    Column(
        "started_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("When the run began execution"),
    ),
    Column(
        "ended_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("When the run completed/failed"),
    ),
    Column(
        "next_tick_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("Next scheduler evaluation time"),
    ),
    Column("trigger_kind", Text, nullable=False, info=_INT("How the run was triggered")),
    Column("trigger_ref", Text, nullable=True, info=_INT("Reference to trigger source")),
    Column("input_json", JSONB, nullable=True, info=_CONF("Run input parameters")),
    Column(
        "context_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_CONF("Mutable run context"),
    ),
    Column("output_json", JSONB, nullable=True, info=_CONF("Run output after completion")),
    Column("idempotency_key", Text, nullable=True, info=_INT("Prevents duplicate runs")),
    Column(
        "collab_thread_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_INT("Linked collaboration thread"),
    ),
    Column(
        "primary_resource_urn",
        Text,
        nullable=True,
        info=_INT("Primary resource this run operates on"),
    ),
    Column(
        "run_revision",
        sa.Integer,
        nullable=False,
        server_default="1",
        info=_INT("Incremented on rewind"),
    ),
    Column(
        "last_heartbeat_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("Last scheduler heartbeat"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("created_by", Text, nullable=False, info=_PII("Principal who started the run")),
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
        info=_INT("Task instance identifier"),
    ),
    Column("run_id", UUID(as_uuid=True), nullable=False, info=_INT("FK to biz_workflow_run")),
    Column("node_key", Text, nullable=False, info=_INT("Node key from workflow definition")),
    Column("status", Text, nullable=False, info=_STATUS("Task lifecycle status")),
    Column(
        "actor_kind",
        Text,
        nullable=False,
        info=_INT("Who performs this task (HUMAN/AGENT/ROBOT/SYSTEM)"),
    ),
    Column("assignee_kind", Text, nullable=True, info=_INT("How assignee is resolved")),
    Column(
        "assignee_ref",
        Text,
        nullable=True,
        info=_PII("Assignee reference (principal_id, group_id, role)"),
    ),
    Column(
        "priority",
        sa.Integer,
        nullable=False,
        server_default="0",
        info=_INT("Task priority (higher = more urgent)"),
    ),
    Column(
        "attempt",
        sa.Integer,
        nullable=False,
        server_default="0",
        info=_INT("Current attempt number"),
    ),
    Column(
        "max_attempts",
        sa.Integer,
        nullable=False,
        server_default="3",
        info=_INT("Maximum retry attempts"),
    ),
    Column("retry_policy_json", JSONB, nullable=True, info=_INT("Retry policy configuration")),
    Column("timeout_seconds", sa.Integer, nullable=True, info=_INT("Task timeout in seconds")),
    Column(
        "timeout_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("Absolute timeout deadline"),
    ),
    Column("retry_at", DateTime(timezone=True), nullable=True, info=_INT("When retry is eligible")),
    Column(
        "started_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("When the task started execution"),
    ),
    Column(
        "ended_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("When the task completed/failed"),
    ),
    Column("last_error", Text, nullable=True, info=_CONF("Last error message")),
    Column("last_error_json", JSONB, nullable=True, info=_CONF("Structured error details")),
    Column("input_json", JSONB, nullable=True, info=_CONF("Task input parameters")),
    Column("output_json", JSONB, nullable=True, info=_CONF("Task output after completion")),
    Column(
        "collab_thread_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_INT("Linked collaboration thread"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("created_by", Text, nullable=False, info=_PII("Principal who created this task")),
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
        info=_INT("Task attempt identifier"),
    ),
    Column("task_id", UUID(as_uuid=True), nullable=False, info=_INT("FK to biz_task_instance")),
    Column("attempt_no", sa.Integer, nullable=False, info=_INT("Attempt number (1-based)")),
    Column(
        "started_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_INT("When the attempt started"),
    ),
    Column("ended_at", DateTime(timezone=True), nullable=True, info=_INT("When the attempt ended")),
    Column("executor_id", Text, nullable=True, info=_INT("Executor that handled this attempt")),
    Column("trace_id", Text, nullable=True, info=_INT("OpenTelemetry trace ID")),
    Column("span_id", Text, nullable=True, info=_INT("OpenTelemetry span ID")),
    Column("status", Text, nullable=False, info=_STATUS("Attempt status")),
    Column("log_json", JSONB, nullable=True, info=_CONF("Execution log")),
    Column(
        "evidence_ref",
        Text,
        nullable=True,
        info=_INT("Evidence reference (e.g. approval document)"),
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
        info=_INT("Run event identifier"),
    ),
    Column("run_id", UUID(as_uuid=True), nullable=False, info=_INT("FK to biz_workflow_run")),
    Column(
        "task_id", UUID(as_uuid=True), nullable=True, info=_INT("Optional FK to biz_task_instance")
    ),
    Column(
        "event_type",
        Text,
        nullable=False,
        info=_INT("Event type (e.g. TASK_STARTED, RUN_COMPLETED)"),
    ),
    Column("from_status", Text, nullable=True, info=_INT("Status before transition")),
    Column("to_status", Text, nullable=True, info=_INT("Status after transition")),
    Column("actor", Text, nullable=True, info=_PII("Who triggered this event")),
    Column("data_json", JSONB, nullable=True, info=_CONF("Event payload")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column("trace_id", Text, nullable=True, info=_INT("OpenTelemetry trace ID")),
    schema="workflow",
)


platform_extension_package = Table(
    "extension_package",
    metadata,
    Column("extension_id", Text, primary_key=True, info=_INT("Extension package identifier")),
    Column("version", Text, primary_key=True, info=_INT("Semantic version of this package")),
    Column(
        "kind",
        Text,
        nullable=False,
        server_default="field_extension",
        info=_INT("Package kind (field_extension, bundle_extension, etc.)"),
    ),
    Column("manifest_json", JSONB, nullable=False, info=_INT("Full extension manifest")),
    Column("sha256", Text, nullable=False, info=_INT("SHA-256 hash of the package contents")),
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
    Column("bundle_id", Text, primary_key=True, info=_INT("Bundle identifier")),
    Column("version", Text, primary_key=True, info=_INT("Semantic version of this bundle")),
    Column(
        "manifest_json",
        JSONB,
        nullable=False,
        info=_INT("Full bundle manifest with resolved extensions"),
    ),
    Column("sha256", Text, nullable=False, info=_INT("SHA-256 hash of the bundle contents")),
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
        "plan_id", UUID(as_uuid=True), primary_key=True, info=_INT("Activation plan identifier")
    ),
    Column("bundle_id", Text, nullable=False, info=_INT("Target bundle identifier")),
    Column("bundle_version", Text, nullable=False, info=_INT("Target bundle version")),
    Column(
        "resolved_order",
        JSONB,
        nullable=False,
        info=_INT("Topologically sorted extension application order"),
    ),
    Column(
        "conflicts_json", JSONB, nullable=False, info=_INT("Detected conflicts between extensions")
    ),
    Column(
        "migration_plan_json",
        JSONB,
        nullable=False,
        info=_INT("SQL migration plan for this activation"),
    ),
    Column(
        "test_plan_json", JSONB, nullable=False, info=_INT("Test suites to run before activation")
    ),
    Column(
        "effective_metadata_hash",
        Text,
        nullable=False,
        info=_INT("Hash of the effective metadata after activation"),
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
        info=_INT("Immutable snapshot identifier"),
    ),
    Column("bundle_id", Text, nullable=False, info=_INT("Source bundle identifier")),
    Column("bundle_version", Text, nullable=False, info=_INT("Source bundle version")),
    Column(
        "entity_snapshot_json",
        JSONB,
        nullable=False,
        info=_INT("Entity metadata snapshot (tables, columns, patches)"),
    ),
    Column(
        "ui_snapshot_json",
        JSONB,
        nullable=False,
        info=_INT("UI metadata snapshot (views, sections, fields)"),
    ),
    Column("mcp_snapshot_json", JSONB, nullable=False, info=_INT("MCP tool surface snapshot")),
    Column(
        "security_snapshot_json",
        JSONB,
        nullable=False,
        info=_CONF("Security policy snapshot (RLS, capabilities)"),
    ),
    Column("hash", Text, nullable=False, info=_INT("SHA-256 hash of all snapshot content")),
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
        info=_INT("Activation record identifier"),
    ),
    Column(
        "tenant_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_TENANT_ID("Tenant scope (null = global activation)"),
    ),
    Column("bundle_id", Text, nullable=False, info=_INT("Activated bundle identifier")),
    Column("bundle_version", Text, nullable=False, info=_INT("Activated bundle version")),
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
        info=_PII("Principal who triggered activation"),
    ),
    Column(
        "activated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_INT("Timestamp of activation"),
    ),
    Column(
        "plan_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_INT("Reference to the activation plan"),
    ),
    Column(
        "snapshot_id",
        UUID(as_uuid=True),
        sa.ForeignKey("platform.extension_snapshot.snapshot_id"),
        nullable=True,
        info=_INT("Reference to the effective snapshot"),
    ),
    schema="platform",
)

platform_extension_test_run = Table(
    "extension_test_run",
    metadata,
    Column("test_run_id", UUID(as_uuid=True), primary_key=True, info=_INT("Test run identifier")),
    Column(
        "plan_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_INT("Reference to the activation plan"),
    ),
    Column("suite_name", Text, nullable=False, info=_INT("Test suite name")),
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
        info=_INT("Test results payload"),
    ),
    Column(
        "started_at", DateTime(timezone=True), nullable=True, info=_INT("Test run start timestamp")
    ),
    Column(
        "finished_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("Test run completion timestamp"),
    ),
    schema="platform",
)


platform_extension_migration_state = Table(
    "extension_migration_state",
    metadata,
    Column("extension_id", Text, primary_key=True, info=_INT("Extension package identifier")),
    Column(
        "extension_version",
        Text,
        primary_key=True,
        info=_INT("Extension version that shipped this migration"),
    ),
    Column(
        "migration_id",
        Text,
        primary_key=True,
        info=_INT("Unique migration identifier within the extension"),
    ),
    Column("checksum", Text, nullable=False, info=_INT("SHA-256 checksum of the migration SQL")),
    Column(
        "applied_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_INT("Timestamp when migration was applied"),
    ),
    Column(
        "applied_by_plan_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_INT("Activation plan that triggered this migration"),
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
        info=_INT("Snapshot this catalog entry belongs to"),
    ),
    Column(
        "table_fqn", Text, primary_key=True, info=_INT("Fully qualified table name (schema.table)")
    ),
    Column("column_name", Text, primary_key=True, info=_INT("Column name")),
    Column("column_type", Text, nullable=False, info=_INT("SQL type name")),
    Column(
        "nullable",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_INT("Whether the column accepts NULL"),
    ),
    Column(
        "description",
        Text,
        nullable=False,
        server_default="",
        info=_INT("Human-readable column description"),
    ),
    Column(
        "classification",
        Text,
        nullable=False,
        server_default="INTERNAL",
        info=_INT("Data classification level"),
    ),
    Column(
        "visibility_scope",
        Text,
        nullable=False,
        server_default="TENANT_PUBLIC",
        info=_INT("Visibility scope for this column"),
    ),
    Column(
        "default_masking_policy",
        Text,
        nullable=False,
        server_default="NONE",
        info=_INT("Default masking policy"),
    ),
    Column(
        "field_owner_kind",
        Text,
        nullable=False,
        server_default="core",
        info=_INT("Owner kind (core/extension/bundle/gateway)"),
    ),
    Column(
        "field_owner_id",
        Text,
        nullable=True,
        info=_INT("Owner identifier (extension_id, bundle_id, etc.)"),
    ),
    Column(
        "queryable",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_INT("Whether this column can appear in query results"),
    ),
    Column(
        "writable",
        sa.Boolean,
        nullable=False,
        server_default="false",
        info=_INT("Whether this column accepts external writes"),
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
        info=_INT("Snapshot this relationship belongs to"),
    ),
    Column("relationship_id", Text, primary_key=True, info=_INT("Unique relationship identifier")),
    Column(
        "source_table_fqn", Text, nullable=False, info=_INT("Source table fully qualified name")
    ),
    Column("source_column", Text, nullable=False, info=_INT("Source column name (FK column)")),
    Column(
        "target_table_fqn", Text, nullable=False, info=_INT("Target table fully qualified name")
    ),
    Column(
        "target_column", Text, nullable=False, info=_INT("Target column name (PK/unique column)")
    ),
    Column(
        "cardinality",
        Text,
        nullable=False,
        server_default="many_to_one",
        info=_INT("Relationship cardinality (many_to_one, one_to_one, one_to_many)"),
    ),
    Column(
        "depth_cost",
        sa.Integer,
        nullable=False,
        server_default="1",
        info=_INT("Join depth cost for safety validation"),
    ),
    Column(
        "description",
        Text,
        nullable=False,
        server_default="",
        info=_INT("Human-readable relationship description"),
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
        info=_INT("Query catalog entry identifier"),
    ),
    Column(
        "effective_snapshot_id",
        UUID(as_uuid=True),
        sa.ForeignKey("platform.extension_snapshot.snapshot_id"),
        nullable=False,
        info=_INT("Snapshot this query belongs to"),
    ),
    Column(
        "query_key",
        Text,
        nullable=False,
        info=_INT("Unique query key (e.g. mdm.person/search_phonetic)"),
    ),
    Column(
        "query_version_ordinal",
        sa.Integer,
        nullable=False,
        server_default="1",
        info=_INT("Monotonic version number within a query key"),
    ),
    Column(
        "query_class",
        Text,
        nullable=False,
        server_default="lookup",
        info=_INT(
            "Query class (lookup/detail/list/aggregate/relationship_expansion/projection_read/gateway_read)"
        ),
    ),
    Column(
        "sql_text",
        Text,
        nullable=False,
        info=_CONF("Compiled SQL text", visibility="OWNER_CONFIDENTIAL"),
    ),
    Column(
        "param_spec",
        JSONB,
        nullable=False,
        server_default=sa.text("'[]'::jsonb"),
        info=_INT("Parameter specification for the query"),
    ),
    Column(
        "sha256",
        Text,
        nullable=False,
        info=_INT("SHA-256 hash of sql_text for integrity verification"),
    ),
    Column(
        "query_revision_hash",
        Text,
        nullable=False,
        info=_INT("SHA-256 hash of full spec + params + metadata"),
    ),
    Column(
        "owner_kind",
        Text,
        nullable=False,
        server_default="core",
        info=_INT("Owner kind (core/extension/bundle/gateway)"),
    ),
    Column("owner_id", Text, nullable=True, info=_INT("Owner identifier")),
    Column(
        "projection_mode",
        Text,
        nullable=False,
        server_default="LIVE_CORE_READ",
        info=_INT(
            "Projection mode (LIVE_CORE_READ/MATERIALIZED_ONE_WAY/MATERIALIZED_MULTI_SOURCE/EXTERNAL_GATEWAY)"
        ),
    ),
    Column(
        "bundle_mode",
        Text,
        nullable=False,
        server_default="UNMANAGED_DEV",
        info=_INT("Bundle mode (UNMANAGED_DEV/MANAGED_RELEASE)"),
    ),
    Column(
        "classification",
        Text,
        nullable=False,
        server_default="INTERNAL",
        info=_INT("Data classification of query results"),
    ),
    Column(
        "visibility_scope",
        Text,
        nullable=False,
        server_default="TENANT_PUBLIC",
        info=_INT("Visibility scope for query results"),
    ),
    Column(
        "required_capabilities",
        JSONB,
        nullable=False,
        server_default=sa.text("'[]'::jsonb"),
        info=_INT("Capabilities required to execute this query"),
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
        info=_PII("Principal who approved this query"),
    ),
    Column(
        "approved_at", DateTime(timezone=True), nullable=True, info=_INT("Timestamp of approval")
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
        info=_INT("Auto-increment audit identifier"),
    ),
    Column(
        "catalog_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_INT("Reference to the query catalog entry"),
    ),
    Column("previous_status", Text, nullable=False, info=_INT("Status before the change")),
    Column("new_status", Text, nullable=False, info=_INT("Status after the change")),
    Column(
        "changed_by", UUID(as_uuid=True), nullable=True, info=_PII("Principal who made the change")
    ),
    Column("reason", Text, nullable=True, info=_CONF("Reason for the status change")),
    Column(
        "changed_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_INT("Timestamp of the status change"),
    ),
    schema="platform",
)

platform_environment_reference = Table(
    "environment_reference",
    metadata,
    Column("reference_key", Text, primary_key=True, info=_INT("Unique reference key")),
    Column(
        "environment",
        Text,
        nullable=False,
        server_default="default",
        info=_INT("Environment name (default, staging, production)"),
    ),
    Column(
        "reference_type",
        Text,
        nullable=False,
        server_default="url",
        info=_INT("Reference type (url, dsn, api_key_ref)"),
    ),
    Column(
        "value",
        Text,
        nullable=False,
        info=_CONF("Reference value", visibility="OWNER_CONFIDENTIAL", masking="HIDE"),
    ),
    Column(
        "description",
        Text,
        nullable=False,
        server_default="",
        info=_INT("Human-readable description"),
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
