"""dibaso_ui_runtime — framework-level generic entity UI runtime.

Owns the EntityRegistry, FastAPI router factory, sparse-override
preferences service, default card-view builder, math-CAPTCHA service,
identifier-alias service, validators and etag util.

It must never depend on dibaso_examples. Example domain plugins live in
dibaso_examples and register themselves against this runtime via
``register_ui_entities(registry, pool=...)``.

See ``_devel/010_execution_plan.yaml``.
"""

from __future__ import annotations


from .alias_service import AliasService
from .bootstrap import bootstrap_ui_runtime
from .captcha_service import CaptchaService
from .collision_guard import assert_no_route_collisions
from .default_card_view import build_default_card_view
from .delete_service import DeleteEntityRegistration, DeletePreviewResult, DeleteService
from .etag import canonical_json, compute_etag
from .omnibar import OmnibarService
from .omnibar_router import build_omnibar_router
from .fk_discovery import (
    APPEND_ONLY_TABLES,
    discover_fk_children,
    discover_fk_children_for_rewrite,
    ensure_deferrable_fks,
)
from .policy import AllowAllPolicy, DenyAllPolicy, EntityPolicy
from .prefs_service import (
    PreferencesService,
    compute_sparse_diff,
    merge_with_defaults,
)
from .preview_tokens import PreviewSnapshot, PreviewTokenStore
from .reader import EntityReader
from .registry import EntityRegistration, EntityRegistry
from .router import build_router
from .schema_provider import SchemaProvider, assert_field_known
from .ui_overlay import UiDiffOverlay, card_form_for_entity, entity_for_card_form
from .validators import validate_patch
from .writer import EntityWriter, RenameCapability

__version__ = "0.2.0"

__all__ = [
    "AliasService",
    "AllowAllPolicy",
    "APPEND_ONLY_TABLES",
    "CaptchaService",
    "DeleteEntityRegistration",
    "DeletePreviewResult",
    "DeleteService",
    "DenyAllPolicy",
    "EntityPolicy",
    "EntityReader",
    "EntityRegistration",
    "EntityRegistry",
    "EntityWriter",
    "OmnibarService",
    "PreferencesService",
    "build_omnibar_router",
    "PreviewSnapshot",
    "PreviewTokenStore",
    "RenameCapability",
    "SchemaProvider",
    "assert_field_known",
    "assert_no_route_collisions",
    "bootstrap_ui_runtime",
    "build_default_card_view",
    "build_router",
    "canonical_json",
    "card_form_for_entity",
    "compute_etag",
    "compute_sparse_diff",
    "discover_fk_children",
    "discover_fk_children_for_rewrite",
    "ensure_deferrable_fks",
    "entity_for_card_form",
    "merge_with_defaults",
    "UiDiffOverlay",
    "validate_patch",
]
