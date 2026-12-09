"""Canonical framework-owned database objects (plan 165 Phase B / F1)."""

FRAMEWORK_OWNED_OBJECTS: frozenset[str] = frozenset(
    {
        "collab.annotation",
        "collab.comment",
        "collab.group_membership",
        "collab.notification_delivery_attempt",
        "collab.notification_event",
        "collab.notification_inbox",
        "collab.resource_link",
        "collab.thread",
        "mdm.ref_address",
        "mdm.ref_address_load",
        "mdm.ref_address_number",
        "mdm.ref_street_name",
        "mdm.semantic_place",
        "mdm.semantic_place_alias",
        "mdm.street_alias",
        "platform.column_catalog",
        "platform.environment_reference",
        "platform.extension_activation",
        "platform.extension_artifact_ownership",
        "platform.extension_bundle",
        "platform.extension_migration_state",
        "platform.extension_package",
        "platform.extension_plan",
        "platform.extension_snapshot",
        "platform.extension_test_run",
        "platform.principal_party_link",
        "platform.push_subscription",
        "platform.query_catalog",
        "platform.query_catalog_audit",
        "platform.relationship_catalog",
        "platform.user_settings",
        "ui.omnibar_command_log",
        "workflow.biz_run_event",
        "workflow.biz_task_attempt",
        "workflow.biz_task_instance",
        "workflow.biz_workflow_definition",
        "workflow.biz_workflow_run",
    }
)

RESERVED_FRAMEWORK_SCHEMAS: frozenset[str] = frozenset(
    {"platform", "workflow", "collab", "ui", "audit"}
)

ALLOWED_EXTENSION_SCHEMAS: frozenset[str] = frozenset({"mdm"})


def schema_of(object_fqn: str) -> str:
    """Return the schema part of a ``schema.table`` fqn, or '' if unqualified."""
    return object_fqn.split(".", 1)[0] if "." in object_fqn else ""


def is_schema_placement_allowed(object_fqn: str, *, extension_id: str) -> bool:
    """Whether an extension may CREATE *object_fqn* given schema-isolation rules."""
    schema = schema_of(object_fqn)
    if not schema or schema == "public":
        return False
    if schema in RESERVED_FRAMEWORK_SCHEMAS:
        return False
    if schema in ALLOWED_EXTENSION_SCHEMAS:
        return True
    return schema == f"ext_{extension_id.replace('-', '_')}"
