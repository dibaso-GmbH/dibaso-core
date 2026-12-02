"""Repo cartographer — preflight step that builds the active repo map."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .models import ComponentInfo, RepoMap

# Directories that contribute components
_APP_DIR = "apps"
_LIB_DIR = "libs"
_PKG_DIR = "packages"
_CRATE_DIR = "crates"
_EXAMPLE_DIR = "examples"
_INFRA_DIR = "infra"

# Stale paths — never scanned unless explicitly requested
_STALE_GLOBS = [
    "docs/_archive/**",
    "_devel/archive/**",
]

_CACHE_FILE = ".skill_extractor_cache.json"


def _git_head(repo_root: Path) -> str:
    """Return current git HEAD hash."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            cwd=repo_root,
            check=True,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError, FileNotFoundError:
        return "unknown"


def _read_cache(repo_root: Path) -> dict | None:
    cache_path = repo_root / _CACHE_FILE
    if cache_path.exists():
        try:
            with open(cache_path) as fh:
                return json.load(fh)
        except json.JSONDecodeError, OSError:
            pass
    return None


def _write_cache(repo_root: Path, data: dict) -> None:
    cache_path = repo_root / _CACHE_FILE
    with open(cache_path, "w") as fh:
        json.dump(data, fh, indent=2)


def _discover_components(repo_root: Path) -> list[ComponentInfo]:
    """Walk the repo and discover all components."""
    components: list[ComponentInfo] = []

    # Apps
    apps_dir = repo_root / _APP_DIR
    if apps_dir.is_dir():
        for child in sorted(apps_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                # Python apps: apps/<name>/src/<name>/*.py
                src_dir = child / "src" / child.name
                if not src_dir.is_dir():
                    # SvelteKit apps: apps/<name>/src/**
                    src_dir = child / "src"
                source_files: list[str] = []
                if src_dir.is_dir():
                    for ext in ("*.py", "*.ts", "*.svelte", "*.js"):
                        source_files.extend(
                            str(f.relative_to(repo_root)) for f in src_dir.rglob(ext)
                        )
                components.append(
                    ComponentInfo(
                        name=child.name,
                        path=str(child.relative_to(repo_root)),
                        kind="app",
                        has_readme=(child / "README.md").exists(),
                        has_agent_checklist=(child / "AGENT_CHECKLIST.md").exists(),
                        has_source=bool(source_files),
                        source_files=source_files,
                    )
                )

    # Libs
    libs_dir = repo_root / _LIB_DIR
    if libs_dir.is_dir():
        for child in sorted(libs_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                # libs use libs/<name>/src/<name>/ pattern
                pkg_name = child.name.replace("-", "_")
                src_dir = child / "src" / pkg_name
                source_files = (
                    [str(f.relative_to(repo_root)) for f in src_dir.rglob("*.py")]
                    if src_dir.is_dir()
                    else []
                )
                components.append(
                    ComponentInfo(
                        name=child.name,
                        path=str(child.relative_to(repo_root)),
                        kind="lib",
                        has_readme=(child / "README.md").exists(),
                        has_agent_checklist=(child / "AGENT_CHECKLIST.md").exists(),
                        has_source=bool(source_files),
                        source_files=source_files,
                    )
                )

    # Packages (JS/TS)
    pkgs_dir = repo_root / _PKG_DIR
    if pkgs_dir.is_dir():
        for child in sorted(pkgs_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                src_dir = child / "src"
                source_files = []
                if src_dir.is_dir():
                    for ext in ("*.ts", "*.svelte", "*.js"):
                        source_files.extend(
                            str(f.relative_to(repo_root)) for f in src_dir.rglob(ext)
                        )
                components.append(
                    ComponentInfo(
                        name=child.name,
                        path=str(child.relative_to(repo_root)),
                        kind="package",
                        has_readme=(child / "README.md").exists(),
                        has_agent_checklist=(child / "AGENT_CHECKLIST.md").exists(),
                        has_source=bool(source_files),
                        source_files=source_files,
                    )
                )

    # Crates (Rust)
    crates_dir = repo_root / _CRATE_DIR
    if crates_dir.is_dir():
        for child in sorted(crates_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                src_dir = child / "src"
                source_files = (
                    [str(f.relative_to(repo_root)) for f in src_dir.rglob("*.rs")]
                    if src_dir.is_dir()
                    else []
                )
                components.append(
                    ComponentInfo(
                        name=child.name,
                        path=str(child.relative_to(repo_root)),
                        kind="crate",
                        has_readme=(child / "README.md").exists(),
                        has_agent_checklist=False,
                        has_source=bool(source_files),
                        source_files=source_files,
                    )
                )

    # Examples
    examples_dir = repo_root / _EXAMPLE_DIR
    if examples_dir.is_dir():
        for child in sorted(examples_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                source_files = [
                    str(f.relative_to(repo_root))
                    for f in child.rglob("*")
                    if f.is_file() and f.suffix in (".json", ".yaml", ".yml", ".sql", ".py")
                ]
                components.append(
                    ComponentInfo(
                        name=child.name,
                        path=str(child.relative_to(repo_root)),
                        kind="example",
                        has_readme=(child / "README.md").exists(),
                        has_agent_checklist=False,
                        has_source=bool(source_files),
                        source_files=source_files,
                    )
                )

    # Infra
    infra_dir = repo_root / _INFRA_DIR
    if infra_dir.is_dir():
        for child in sorted(infra_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                source_files = [
                    str(f.relative_to(repo_root)) for f in child.rglob("*") if f.is_file()
                ]
                components.append(
                    ComponentInfo(
                        name=child.name,
                        path=str(child.relative_to(repo_root)),
                        kind="infra",
                        has_readme=(child / "README.md").exists(),
                        has_agent_checklist=False,
                        has_source=bool(source_files),
                        source_files=source_files,
                    )
                )

    return components


def _parse_phase_status(repo_root: Path) -> dict[str, str]:
    """Extract phase status from ROADMAP.md."""
    roadmap = repo_root / "ROADMAP.md"
    if not roadmap.exists():
        return {}

    text = roadmap.read_text(encoding="utf-8")
    phases: dict[str, str] = {}
    # Match "### Phase X — ..." headings followed by "**Status:** emoji text"
    # Heading and status may be separated by one or more newlines
    phase_pattern = re.compile(
        r"###\s+Phase\s+(\S+)\s.*?\n\*\*Status:\*\*\s*\S+\s+(.+?)(?:\s\s|\n)",
        re.DOTALL,
    )
    for m in phase_pattern.finditer(text):
        phase_id = f"phase_{m.group(1).strip()}"
        raw_status = m.group(2).strip().lower()
        # Normalize status text
        if "signed off" in raw_status:
            status = "signed_off"
        elif "in progress" in raw_status:
            status = "in_progress"
        elif "started" in raw_status:
            status = "started"
        elif "planned" in raw_status:
            status = "planned"
        else:
            status = raw_status
        phases[phase_id] = status

    return phases


def _find_source_docs(repo_root: Path) -> list[str]:
    """Find which source-of-truth docs exist."""
    docs: list[str] = []
    for name in ("ROADMAP.md", "README.md", "TECHNICAL_README.md"):
        if (repo_root / name).exists():
            docs.append(name)
    # Component READMEs
    for pattern in ("apps/*/README.md", "libs/*/README.md", "examples/*/README.md"):
        docs.extend(str(p.relative_to(repo_root)) for p in repo_root.glob(pattern))
    # AGENT_CHECKLISTs
    for pattern in ("apps/*/AGENT_CHECKLIST.md", "libs/*/AGENT_CHECKLIST.md"):
        docs.extend(str(p.relative_to(repo_root)) for p in repo_root.glob(pattern))
    # README index
    idx = repo_root / "docs" / "maintenance" / "README_INDEX.md"
    if idx.exists():
        docs.append(str(idx.relative_to(repo_root)))
    return sorted(docs)


def run_preflight(repo_root: Path, *, force: bool = False) -> RepoMap:
    """Execute the repo cartographer preflight.

    Results are cached by git HEAD hash. Pass ``force=True`` to bypass cache.
    """
    git_head = _git_head(repo_root)

    if not force:
        cached = _read_cache(repo_root)
        if cached and cached.get("git_head") == git_head:
            return RepoMap(
                git_head=git_head,
                components=[ComponentInfo(**c) for c in cached["components"]],
                phase_status=cached["phase_status"],
                stale_exclusions=cached["stale_exclusions"],
                source_docs_loaded=cached["source_docs_loaded"],
            )

    components = _discover_components(repo_root)
    phase_status = _parse_phase_status(repo_root)
    source_docs = _find_source_docs(repo_root)

    repo_map = RepoMap(
        git_head=git_head,
        components=components,
        phase_status=phase_status,
        stale_exclusions=list(_STALE_GLOBS),
        source_docs_loaded=source_docs,
    )

    # Write cache
    from dataclasses import asdict

    _write_cache(repo_root, asdict(repo_map))

    return repo_map
