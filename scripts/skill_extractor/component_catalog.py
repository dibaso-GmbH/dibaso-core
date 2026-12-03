"""Component catalog generator — maps every repo component with metadata."""

from __future__ import annotations

from pathlib import Path

from .config import SwarmConfig
from .models import (
    ComponentCatalogEntry,
    ComponentInfo,
    ImplementationStatus,
    RepoMap,
    ScopeClassification,
)

# Phase assignments keyed by component name or path prefix.
# Falls back to kind-based defaults below.
_PHASE_MAP: dict[str, str] = {
    "core_api": "phase_1",
    "agent_api": "phase_1",
    "mcp_server": "phase_1",
    "ui_shell": "phase_2",
    "job_worker": "phase_3.5",
    "enterprise_core_gateway": "phase_3",
    "edge_gateway": "phase_3.5",
    "dibaso_common": "phase_1",
    "dibaso_ai_runtime": "phase_1",
    "dibaso_composition": "phase_2",
    "dibaso_examples": "phase_1",
    "dibaso_testkit": "phase_1",
    "dibaso_rust_bindings": "phase_1",
}

_KIND_PHASE_DEFAULT: dict[str, str] = {
    "app": "phase_2",
    "lib": "phase_2",
    "package": "phase_2",
    "crate": "phase_1",
    "example": "phase_2",
    "infra": "phase_0",
}

# Scaffold-only apps, treated as PUBLIC_CONTRACT / PLANNED.
_SCAFFOLD_APPS = frozenset({"enterprise_core_gateway", "edge_gateway"})


def _read_readme_purpose(readme_path: Path) -> str:
    """Extract first non-heading, non-empty paragraph from a README."""
    if not readme_path.exists():
        return ""
    try:
        text = readme_path.read_text(encoding="utf-8")
    except OSError:
        return ""
    lines = text.split("\n")
    # Skip heading lines and blank lines, return first real paragraph
    paragraph_lines: list[str] = []
    past_heading = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if past_heading and paragraph_lines:
                break
            continue
        if stripped.startswith("#"):
            past_heading = True
            continue
        past_heading = True
        paragraph_lines.append(stripped)
    return " ".join(paragraph_lines)[:300]


def _detect_stable_surfaces(comp: ComponentInfo, repo_root: Path) -> list[str]:
    """Detect stable API surface files in a component."""
    surfaces: list[str] = []
    comp_path = repo_root / comp.path

    if comp.kind == "app":
        # Look for FastAPI app or MCP tool decorators
        for name in ("main.py", "app.py"):
            candidate = comp_path / "src" / comp.name / name
            if candidate.exists():
                try:
                    source = candidate.read_text(encoding="utf-8")
                    if "FastAPI" in source or "@app." in source or "@mcp." in source:
                        surfaces.append(str(candidate.relative_to(repo_root)))
                except OSError:
                    pass
    elif comp.kind == "lib":
        # Look for __init__.py with exports
        pkg_name = comp.name.replace("-", "_")
        init_path = comp_path / "src" / pkg_name / "__init__.py"
        if init_path.exists():
            try:
                source = init_path.read_text(encoding="utf-8")
                if "__all__" in source or "import" in source:
                    surfaces.append(str(init_path.relative_to(repo_root)))
            except OSError:
                pass

    return surfaces


def _validation_command(comp: ComponentInfo) -> str:
    """Generate a test validation command for the component."""
    if comp.kind == "app":
        return f"uv run pytest tests/ -k {comp.name}"
    if comp.kind == "lib":
        return f"uv run pytest tests/ -k {comp.name}"
    if comp.kind == "package":
        return f"corepack pnpm --filter @dibaso/{comp.name} test"
    if comp.kind == "crate":
        return f"cargo test -p {comp.name}"
    return ""


def _determine_scope(comp: ComponentInfo) -> str:
    """Determine implementation scope for a component."""
    if comp.name in _SCAFFOLD_APPS:
        return ScopeClassification.PUBLIC_CONTRACT.value
    if "testkit" in comp.name:
        return ScopeClassification.PUBLIC_MOCK.value
    if comp.kind == "example":
        return ScopeClassification.PUBLIC_EXAMPLE.value
    return ScopeClassification.PUBLIC_FRAMEWORK.value


def _determine_status(comp: ComponentInfo) -> str:
    """Determine implementation status for a component."""
    if comp.name in _SCAFFOLD_APPS:
        return ImplementationStatus.PLANNED.value
    if comp.has_source:
        return ImplementationStatus.IMPLEMENTED.value
    if comp.has_readme:
        return ImplementationStatus.PLANNED.value
    return ImplementationStatus.MISSING.value


def _determine_phase(comp: ComponentInfo) -> str:
    """Determine phase assignment for a component."""
    if comp.name in _PHASE_MAP:
        return _PHASE_MAP[comp.name]
    return _KIND_PHASE_DEFAULT.get(comp.kind, "phase_2")


def generate_component_catalog(
    repo_map: RepoMap,
    config: SwarmConfig,
    repo_root: Path,
) -> list[ComponentCatalogEntry]:
    """Generate a component catalog from the repo map."""
    entries: list[ComponentCatalogEntry] = []

    for comp in repo_map.components:
        readme_path = repo_root / comp.path / "README.md"
        purpose = _read_readme_purpose(readme_path)
        stable = _detect_stable_surfaces(comp, repo_root)

        entries.append(
            ComponentCatalogEntry(
                component_id=comp.path,
                component_type=comp.kind,
                path=comp.path,
                purpose=purpose,
                implementation_scope=_determine_scope(comp),
                implementation_status=_determine_status(comp),
                phase=_determine_phase(comp),
                has_readme=comp.has_readme,
                has_agent_checklist=comp.has_agent_checklist,
                stable_surfaces=stable,
                validation_command=_validation_command(comp),
                source_file=str(readme_path.relative_to(repo_root)) if readme_path.exists() else "",
            )
        )

    return sorted(entries, key=lambda e: e.component_id)
