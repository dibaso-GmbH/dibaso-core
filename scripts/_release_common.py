"""Paths banned from a release artifact, matched per path segment at any depth (package_release, verify_artifact)."""

BANNED_SEGMENTS = frozenset(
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
BANNED_FILES = frozenset({".coverage", ".DS_Store"})


def is_banned(rel_path: str) -> bool:
    parts = rel_path.split("/")
    return (
        bool(BANNED_SEGMENTS.intersection(parts))
        or parts[-1] in BANNED_FILES
        or parts[-1].endswith(".pyc")
    )
