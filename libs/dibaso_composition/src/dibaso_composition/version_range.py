"""Version constraints and ranges for extension dependency resolution.

Plan 160 E0: dependency edges carry version ranges. We resolve them with
:mod:`packaging.specifiers` (PEP 440), which covers the SemVer subset the
manifests use (``^1.2`` is normalised to ``>=1.2,<2.0``; ``>=1.0,<2.0`` and
``==1.2.3`` pass through).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

_CARET = re.compile(r"^\s*\^\s*(\d+)(?:\.(\d+))?(?:\.(\d+))?\s*$")
_TILDE = re.compile(r"^\s*~\s*(\d+)(?:\.(\d+))?(?:\.(\d+))?\s*$")


def _expand_caret(spec: str) -> str | None:
    """``^1.2.3`` -> ``>=1.2.3,<2.0.0``; ``^0.2`` -> ``>=0.2,<0.3``."""
    m = _CARET.match(spec)
    if not m:
        return None
    major = int(m.group(1))
    minor = int(m.group(2) or 0)
    patch = int(m.group(3) or 0)
    lower = f"{major}.{minor}.{patch}"
    if major > 0:
        upper = f"{major + 1}.0.0"
    elif minor > 0:
        upper = f"0.{minor + 1}.0"
    else:
        upper = f"0.0.{patch + 1}"
    return f">={lower},<{upper}"


def _expand_tilde(spec: str) -> str | None:
    """``~1.2.3`` -> ``>=1.2.3,<1.3.0``; ``~1.2`` -> ``>=1.2,<1.3``."""
    m = _TILDE.match(spec)
    if not m:
        return None
    major = int(m.group(1))
    minor = int(m.group(2) or 0)
    patch = m.group(3)
    lower = f"{major}.{minor}." + (patch or "0")
    upper = f"{major}.{minor + 1}.0"
    return f">={lower},<{upper}"


def _normalise(spec: str) -> str:
    spec = spec.strip()
    if not spec or spec == "*":
        return ""  # empty SpecifierSet matches everything
    return _expand_caret(spec) or _expand_tilde(spec) or spec


@dataclass(frozen=True)
class VersionConstraint:
    """A parsed version constraint usable for membership tests."""

    spec: str

    def __post_init__(self) -> None:
        try:
            object.__setattr__(self, "_specset", SpecifierSet(_normalise(self.spec)))
        except InvalidSpecifier as exc:  # pragma: no cover - defensive
            from dibaso_common.errors import AppError

            raise AppError(
                "EXT_CONFLICT",
                meta={"owner": "version_range", "spec": self.spec, "detail": str(exc)},
            ) from exc

    def matches(self, version: str) -> bool:
        try:
            ver = Version(version)
        except InvalidVersion:
            return False
        specset: SpecifierSet = object.__getattribute__(self, "_specset")
        if not str(specset):
            return True
        # prereleases allowed if the version is a prerelease
        return specset.contains(ver, prereleases=ver.is_prerelease)


def satisfies(version: str, spec: str | None) -> bool:
    """True if *version* satisfies *spec* (None/empty means any)."""
    if not spec:
        return True
    return VersionConstraint(spec).matches(version)
