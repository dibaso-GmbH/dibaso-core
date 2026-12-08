"""Which UI label keys and AppError codes the framework owns and which prefixes each extension declares."""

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
