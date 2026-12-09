"""Framework-level generic entity UI runtime; example domain plugins in dibaso_examples register against it, never the reverse."""

from .alias_service import AliasService
from .bootstrap import bootstrap_ui_runtime
from .captcha_service import CaptchaService
from .collision_guard import assert_no_route_collisions
from .default_card_view import build_default_card_view
from .delete_service import DeleteEntityRegistration, DeletePreviewResult, DeleteService
from .etag import canonical_json, compute_etag
from .fk_discovery import (
    APPEND_ONLY_TABLES,
    discover_fk_children,
    discover_fk_children_for_rewrite,
    ensure_deferrable_fks,
)
from .omnibar import OmnibarService
from .omnibar_router import build_omnibar_router
from .policy import AllowAllPolicy, DenyAllPolicy, EntityPolicy
from .prefs_service import PreferencesService, compute_sparse_diff, merge_with_defaults
from .preview_tokens import PreviewSnapshot, PreviewTokenStore
from .reader import EntityReader
from .registry import EntityRegistration, EntityRegistry
from .router import build_router
from .schema_provider import SchemaProvider
from .ui_overlay import UiDiffOverlay
from .validators import validate_patch
from .writer import EntityWriter, RenameCapability

__all__ = [
    "APPEND_ONLY_TABLES",
    "AliasService",
    "AllowAllPolicy",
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
    "PreviewSnapshot",
    "PreviewTokenStore",
    "RenameCapability",
    "SchemaProvider",
    "UiDiffOverlay",
    "assert_no_route_collisions",
    "bootstrap_ui_runtime",
    "build_default_card_view",
    "build_omnibar_router",
    "build_router",
    "canonical_json",
    "compute_etag",
    "compute_sparse_diff",
    "discover_fk_children",
    "discover_fk_children_for_rewrite",
    "ensure_deferrable_fks",
    "merge_with_defaults",
    "validate_patch",
]
