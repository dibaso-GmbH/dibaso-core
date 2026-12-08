"""Canonical framework-owned database objects (plan 165 Phase B / F1).

Extensions may *read* framework tables and may *create their own* tables
(including additive tables in the shared ``mdm`` schema) and *ALTER ADD COLUMN*
the designated shared extension table (``mdm.customer_profile_ext``). They MUST
NOT ``CREATE``/``ALTER``/``DROP`` a framework-owned object — that ownership
boundary is enforced deterministically at plan time via
:meth:`SqlClassifier.is_forbidden_against`.

This set is the authoritative list of objects created by core Alembic
migrations (``apps/core_api/alembic/versions``). It deliberately excludes
``mdm.customer_profile_ext`` (the shared field-extension column table that
field extensions are *designed* to ALTER) and any table an extension creates.
"""

from __future__ import annotations

# Framework-owned tables created by core Alembic migrations. Mutating any of
# these from an extension migration is forbidden (EXT_MIGRATION_FORBIDDEN_REF).
FRAMEWORK_OWNED_OBJECTS: frozenset[str] = frozenset(
    {
        # collaboration
        "collab.annotation",
        "collab.comment",
        "collab.group_membership",
        "collab.notification_delivery_attempt",
        "collab.notification_event",
        "collab.notification_inbox",
        "collab.resource_link",
        "collab.thread",
        # master-data core (semantic place graph, reference addresses)
        "mdm.ref_address",
        "mdm.ref_address_load",
        "mdm.ref_address_number",
        "mdm.ref_street_name",
        "mdm.semantic_place",
        "mdm.semantic_place_alias",
        # platform control plane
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
        # UI runtime
        "ui.omnibar_command_log",
        # workflow engine (append-only history is sacred)
        "workflow.biz_run_event",
        "workflow.biz_task_attempt",
        "workflow.biz_task_instance",
        "workflow.biz_workflow_definition",
        "workflow.biz_workflow_run",
    }
)

# Schemas reserved for the framework. An extension migration must NOT create,
# alter, or drop any object inside these schemas.
RESERVED_FRAMEWORK_SCHEMAS: frozenset[str] = frozenset(
    {"platform", "workflow", "collab", "ui", "audit"}
)

# Schemas where extensions are permitted to create their own objects. ``mdm`` is
# allowlisted for the historical example extensions (TODO #SCHEMA-ISO: relocate
# to ext_<id>); an ``ext_<extension_id>`` schema is always permitted.
ALLOWED_EXTENSION_SCHEMAS: frozenset[str] = frozenset({"mdm"})


def schema_of(object_fqn: str) -> str:
    """Return the schema part of a ``schema.table`` fqn, or '' if unqualified."""
    return object_fqn.split(".", 1)[0] if "." in object_fqn else ""


def is_schema_placement_allowed(object_fqn: str, *, extension_id: str) -> bool:
    """Whether an extension may CREATE *object_fqn* given schema-isolation rules.

    Allowed: ``mdm.*`` (allowlist) and ``ext_<extension_id>.*``.
    Forbidden: unqualified/``public`` objects and any reserved framework schema.
    """
    schema = schema_of(object_fqn)
    if not schema or schema == "public":
        return False
    if schema in RESERVED_FRAMEWORK_SCHEMAS:
        return False
    if schema in ALLOWED_EXTENSION_SCHEMAS:
        return True
    return schema == f"ext_{extension_id.replace('-', '_')}"


__all__ = [
    "FRAMEWORK_OWNED_OBJECTS",
    "RESERVED_FRAMEWORK_SCHEMAS",
    "ALLOWED_EXTENSION_SCHEMAS",
    "schema_of",
    "is_schema_placement_allowed",
]
