"""Extension lifecycle isolation for runtime i18n loading (plan 160 E6).

The framework core must not statically import extension text. Instead the
*active extension set* is materialised at runtime from composition manifests
(the package capsules) and its UI labels + AppError messages are registered
into the live catalogs through :mod:`dibaso_composition.i18n_loader`.

Deactivating (or never activating) an extension means its keys/codes are not
present in active resolution — this is what gives instant, zero-leakage
translation removal when an extension goes inactive.

This module is intentionally side-effect free at import time. A host (e.g.
``apps/core_api``) constructs an :class:`ExtensionI18nRuntime`, activates the
set of manifests that are active for the current deployment/tenant, and may
deactivate them on shutdown or snapshot reload.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol

from dibaso_common.errors import AppError

from .i18n_loader import load_extension_i18n, unload_extension_i18n
from .manifest import load_extension_manifest
from .models import ExtensionPackage


class ExtensionI18nRuntime:
    """Tracks the active extension i18n set and isolates its lifecycle.

    Each activated package's catalogs are registered exactly once. Activation
    is idempotent per ``extension_id`` so reloading a snapshot does not double
    register. Deactivation removes the owner's catalogs from active resolution.
    """

    def __init__(self) -> None:
        self._active: dict[str, ExtensionPackage] = {}

    @property
    def active_ids(self) -> tuple[str, ...]:
        return tuple(self._active.keys())

    def is_active(self, extension_id: str) -> bool:
        return extension_id in self._active

    def activate_package(self, package: ExtensionPackage) -> dict[str, int]:
        """Register a package's i18n catalogs. Idempotent per extension_id."""
        existing = self._active.get(package.extension_id)
        if existing is not None:
            # Already active — treat as a no-op reload to keep the runtime
            # deterministic on repeated snapshot loads.
            return {"ui": 0, "errors": 0}
        counts = load_extension_i18n(package)
        self._active[package.extension_id] = package
        return counts

    def activate_manifest(self, manifest_path: Path | str) -> dict[str, int]:
        """Load a manifest from disk and activate its i18n catalogs."""
        path = Path(manifest_path)
        if not path.is_file():
            raise AppError("EXT_MANIFEST_NOT_FOUND", meta={"path": str(path)})
        package = load_extension_manifest(path)
        return self.activate_package(package)

    def activate_manifests(self, manifest_paths: list[Path | str]) -> dict[str, dict[str, int]]:
        """Activate a set of manifests. Returns per-extension counts."""
        result: dict[str, dict[str, int]] = {}
        for manifest_path in manifest_paths:
            package = load_extension_manifest(Path(manifest_path))
            result[package.extension_id] = self.activate_package(package)
        return result

    def deactivate(self, extension_id: str) -> None:
        """Remove an extension's catalogs from active resolution."""
        package = self._active.pop(extension_id, None)
        if package is None:
            return
        unload_extension_i18n(package)

    def deactivate_all(self) -> None:
        """Remove every active extension's catalogs (e.g. on shutdown)."""
        for extension_id in list(self._active.keys()):
            self.deactivate(extension_id)


class _UiDiffSink(Protocol):
    """Minimal surface of dibaso_ui_runtime.UiDiffOverlay used here.

    Declared structurally so dibaso_composition does not import
    dibaso_ui_runtime (keeps the dependency direction one-way).
    """

    def register_diff(self, extension_id: str, payload: dict[str, Any]) -> None: ...

    def unregister(self, extension_id: str) -> None: ...


class ExtensionUiRuntime:
    """Tracks the active extension UI-diff set and isolates its lifecycle.

    Mirrors :class:`ExtensionI18nRuntime` but for ``artifacts.ui_diffs``. Each
    activated package's ``*.ui.diff.json`` payloads are registered into a
    provided overlay sink (``dibaso_ui_runtime.UiDiffOverlay``). Activation is
    idempotent per ``extension_id``; deactivation removes exactly that
    extension's diffs so an uninstalled extension leaves no tab/section/field
    behind (plan 162 D2/D6, plan 160 E6 lifecycle isolation).
    """

    def __init__(self, overlay: _UiDiffSink) -> None:
        self._overlay = overlay
        self._active: dict[str, ExtensionPackage] = {}

    @property
    def active_ids(self) -> tuple[str, ...]:
        return tuple(self._active.keys())

    def is_active(self, extension_id: str) -> bool:
        return extension_id in self._active

    def activate_package(self, package: ExtensionPackage) -> int:
        """Register a package's ui_diffs. Idempotent per extension_id.

        Returns the number of ui_diff payloads registered.
        """
        if package.extension_id in self._active:
            return 0
        count = 0
        for rel in package.artifacts.get("ui_diffs", []):
            path = Path(package.root_dir) / rel
            if not path.is_file():
                raise AppError(
                    "EXT_UI_DIFF_NOT_FOUND",
                    meta={"extension_id": package.extension_id, "path": str(path)},
                )
            payload = json.loads(path.read_text())
            self._overlay.register_diff(package.extension_id, payload)
            count += 1
        self._active[package.extension_id] = package
        return count

    def activate_manifest(self, manifest_path: Path | str) -> int:
        path = Path(manifest_path)
        if not path.is_file():
            raise AppError("EXT_MANIFEST_NOT_FOUND", meta={"path": str(path)})
        package = load_extension_manifest(path)
        return self.activate_package(package)

    def activate_manifests(self, manifest_paths: list[Path | str]) -> dict[str, int]:
        result: dict[str, int] = {}
        for manifest_path in manifest_paths:
            package = load_extension_manifest(Path(manifest_path))
            result[package.extension_id] = self.activate_package(package)
        return result

    def deactivate(self, extension_id: str) -> None:
        package = self._active.pop(extension_id, None)
        if package is None:
            return
        self._overlay.unregister(extension_id)

    def deactivate_all(self) -> None:
        for extension_id in list(self._active.keys()):
            self.deactivate(extension_id)
