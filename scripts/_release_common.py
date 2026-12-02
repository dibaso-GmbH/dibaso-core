"""Shared constants and helpers for release packaging and verification.

Both package_release.py and verify_artifact.py import from here so the
banned-segment list and matching logic stay in one place.
"""

from __future__ import annotations

# Path segments that must never appear in a release artifact.
# Matching is done per-segment (split on '/'), so 'node_modules' rejects
# both top-level node_modules/ and nested apps/ui_shell/node_modules/.
BANNED_SEGMENTS: frozenset[str] = frozenset(
    {
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".venv",
        ".svelte-kit",
        "dist",
        "build",
        "coverage",
        ".git",
        "_devel",
        ".tmp_garage_data",
        "target",
    }
)

# Individual file names/extensions that are always excluded.
BANNED_FILES: frozenset[str] = frozenset(
    {
        ".coverage",
        ".DS_Store",
    }
)

BANNED_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".pyc",
    }
)


def is_banned(rel_path: str) -> bool:
    """Return True if *rel_path* (POSIX-style) should be excluded from a release artifact.

    Uses path-segment matching so bans apply at any nesting depth, not only
    at the repository root.
    """
    parts = rel_path.split("/")
    # Check directory segments
    if BANNED_SEGMENTS.intersection(parts):
        return True
    # Check banned individual file names
    filename = parts[-1] if parts else ""
    if filename in BANNED_FILES:
        return True
    # Check banned extensions
    if any(filename.endswith(ext) for ext in BANNED_EXTENSIONS):
        return True
    return False
