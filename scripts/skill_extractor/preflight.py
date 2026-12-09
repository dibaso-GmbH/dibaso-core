"""Repo cartographer: discover apps, libs, packages, crates, examples and infra components."""

import subprocess
from pathlib import Path

from .models import ComponentInfo, RepoMap

_LAYOUT = {
    "apps": ("app", ("*.py", "*.ts", "*.svelte", "*.js")),
    "libs": ("lib", ("*.py",)),
    "packages": ("package", ("*.ts", "*.svelte", "*.js")),
    "crates": ("crate", ("*.rs",)),
    "examples": ("example", ("*.json", "*.yaml", "*.yml", "*.sql", "*.py")),
    "infra": ("infra", ("*",)),
}


def _source_dir(child: Path, kind: str) -> Path:
    if kind in ("example", "infra"):
        return child
    if kind == "lib":
        return child / "src" / child.name.replace("-", "_")
    if kind == "app" and (child / "src" / child.name).is_dir():
        return child / "src" / child.name
    return child / "src"


def _components(repo_root: Path) -> list[ComponentInfo]:
    components = []
    for top, (kind, globs) in _LAYOUT.items():
        children = sorted((repo_root / top).iterdir()) if (repo_root / top).is_dir() else []
        for child in children:
            if not child.is_dir() or child.name.startswith("."):
                continue
            if kind == "crate" and not (child / "Cargo.toml").is_file():
                continue
            src = _source_dir(child, kind)
            components.append(
                ComponentInfo(
                    name=child.name,
                    path=str(child.relative_to(repo_root)),
                    kind=kind,
                    has_readme=(child / "README.md").exists(),
                    has_agent_checklist=kind in ("app", "lib", "package")
                    and (child / "AGENT_CHECKLIST.md").exists(),
                    has_source=any(p.is_file() for g in globs for p in src.rglob(g)),
                )
            )
    return components


def run_preflight(repo_root: Path) -> RepoMap:
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=repo_root, check=False
    )
    return RepoMap(
        head.stdout.strip() if head.returncode == 0 else "unknown", _components(repo_root)
    )
