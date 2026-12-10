"""Discovers extension packages and bundles on disk and looks them up by id and version."""

import os
from pathlib import Path

from dibaso_common.errors import AppError

from .manifest import load_bundle_manifest, load_extension_manifest
from .models import ExtensionBundle, ExtensionPackage

RegistryKey = str


def default_examples_dir() -> Path:
    env = os.getenv("DIBASO_EXAMPLES_DIR")
    if env:
        return Path(env)
    cwd_candidate = Path.cwd() / "examples"
    if cwd_candidate.exists():
        return cwd_candidate
    pkg_candidate = Path(__file__).resolve().parents[4] / "examples"
    return pkg_candidate


def package_registry_key(extension_id: str, version: str) -> RegistryKey:
    return f"{extension_id}@{version}"


def bundle_registry_key(bundle_id: str, version: str) -> RegistryKey:
    return f"{bundle_id}@{version}"


def _semver_key(version: str) -> tuple[int, ...]:
    parts = []
    for token in version.split("."):
        try:
            parts.append(int(token))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def _register_unique[T](result: dict[str, T], key: str, item: T, path: Path, kind: str) -> None:
    if key in result:
        raise AppError(
            "COMP_DUPLICATE_MANIFEST", meta={"kind": kind, "key": key, "path": str(path)}
        )
    result[key] = item


def discover_packages(examples_dir: Path | None = None) -> dict[str, ExtensionPackage]:
    base = examples_dir or default_examples_dir()
    result: dict[str, ExtensionPackage] = {}
    for path in sorted(base.rglob("extension.manifest.json")):
        pkg = load_extension_manifest(path)
        _register_unique(
            result, package_registry_key(pkg.extension_id, pkg.version), pkg, path, "extension"
        )
    for path in sorted(base.rglob("extension.bundle.manifest.json")):
        pkg = load_extension_manifest(path)
        key = package_registry_key(pkg.extension_id, pkg.version)
        if key not in result:
            _register_unique(result, key, pkg, path, "extension")
    return result


def discover_bundles(examples_dir: Path | None = None) -> dict[str, ExtensionBundle]:
    base = examples_dir or default_examples_dir()
    result: dict[str, ExtensionBundle] = {}
    for path in sorted(base.rglob("bundle.manifest.json")):
        bundle = load_bundle_manifest(path)
        _register_unique(
            result, bundle_registry_key(bundle.bundle_id, bundle.version), bundle, path, "bundle"
        )
    return result


def find_package(
    packages: dict[str, ExtensionPackage], extension_id: str, version: str | None
) -> ExtensionPackage:
    if version:
        key = package_registry_key(extension_id, version)
        try:
            return packages[key]
        except KeyError as exc:
            raise KeyError(key) from exc

    matches = [pkg for pkg in packages.values() if pkg.extension_id == extension_id]
    if not matches:
        raise KeyError(extension_id)
    if len(matches) > 1:
        versions = ", ".join(
            sorted({pkg.version for pkg in matches}, key=_semver_key, reverse=True)
        )
        raise AppError(
            "COMP_MULTIPLE_VERSIONS", meta={"extension_id": extension_id, "versions": versions}
        )
    return matches[0]


def find_bundle(
    bundles: dict[str, ExtensionBundle], bundle_id: str, version: str | None
) -> ExtensionBundle:
    if version:
        key = bundle_registry_key(bundle_id, version)
        try:
            return bundles[key]
        except KeyError as exc:
            raise KeyError(key) from exc

    matches = [bundle for bundle in bundles.values() if bundle.bundle_id == bundle_id]
    if not matches:
        raise KeyError(bundle_id)
    if len(matches) == 1:
        return matches[0]
    matches.sort(key=lambda item: _semver_key(item.version), reverse=True)
    return matches[0]
