"""Extension composition: package discovery, activation planning and execution, runtime i18n/UI loading."""

from .activator import ActivationStatus, activate_bundle, build_plan, execute_activation
from .api import router, set_pool
from .i18n_loader import load_extension_i18n, unload_extension_i18n
from .registry import discover_bundles, discover_packages
from .runtime_loader import ExtensionI18nRuntime, ExtensionUiRuntime

__all__ = [
    "build_plan",
    "activate_bundle",
    "execute_activation",
    "ActivationStatus",
    "router",
    "set_pool",
    "discover_bundles",
    "discover_packages",
    "load_extension_i18n",
    "unload_extension_i18n",
    "ExtensionI18nRuntime",
    "ExtensionUiRuntime",
]
