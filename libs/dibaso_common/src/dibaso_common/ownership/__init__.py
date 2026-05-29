"""Ownership and namespace governance for runtime text.

Plan 160 E1: every runtime text item (UI label key or AppError code) has
exactly one owner — the framework, an installed extension, or an
authoring/demo-only catalog. This package provides the single source of
truth for which key/code prefixes belong to the framework and which are
reserved for extensions, plus a small registry extensions use to declare
the namespace prefixes they own.
"""

from __future__ import annotations

from .prefix_registry import (
    FRAMEWORK_ERROR_PREFIXES,
    FRAMEWORK_UI_PREFIXES,
    PrefixRegistry,
    assert_extension_error_code,
    assert_extension_ui_key,
    is_framework_error_code,
    is_framework_ui_key,
)

__all__ = [
    "FRAMEWORK_ERROR_PREFIXES",
    "FRAMEWORK_UI_PREFIXES",
    "PrefixRegistry",
    "assert_extension_error_code",
    "assert_extension_ui_key",
    "is_framework_error_code",
    "is_framework_ui_key",
]
