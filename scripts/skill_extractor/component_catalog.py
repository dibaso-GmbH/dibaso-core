"""Component catalog: purpose, scope, status, phase, stable surfaces and test command per component."""

from pathlib import Path

from .models import (
    ComponentCatalogEntry,
    ComponentInfo,
    ImplementationStatus,
    RepoMap,
    ScopeClassification,
)
from .policy import SCAFFOLD_APPS
from .resource_catalog import first_paragraph

_PHASE_BY_NAME = {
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
_PHASE_BY_KIND = {"crate": "phase_1", "infra": "phase_0"}
_VALIDATION = {
    "app": "uv run pytest tests/ -k {}",
    "lib": "uv run pytest tests/ -k {}",
    "package": "corepack pnpm --filter @dibaso/{} test",
    "crate": "cargo test -p {}",
}


def _stable_surfaces(comp: ComponentInfo, repo_root: Path) -> list[str]:
    """App main.py/app.py serving FastAPI or MCP; lib __init__.py with imports."""
    src = repo_root / comp.path / "src"
    candidates = {
        "app": [
            (src / comp.name / n, ("FastAPI", "@app.", "@mcp.")) for n in ("main.py", "app.py")
        ],
        "lib": [(src / comp.name.replace("-", "_") / "__init__.py", ("__all__", "import"))],
    }.get(comp.kind, [])
    return [
        str(path.relative_to(repo_root))
        for path, markers in candidates
        if path.exists() and any(m in path.read_text(encoding="utf-8") for m in markers)
    ]


def _validation_command(comp: ComponentInfo) -> str:
    return _VALIDATION.get(comp.kind, "").format(comp.name)


def _determine_scope(comp: ComponentInfo) -> str:
    if comp.name in SCAFFOLD_APPS:
        return ScopeClassification.PUBLIC_CONTRACT.value
    if "testkit" in comp.name:
        return ScopeClassification.PUBLIC_MOCK.value
    if comp.kind == "example":
        return ScopeClassification.PUBLIC_EXAMPLE.value
    return ScopeClassification.PUBLIC_FRAMEWORK.value


def _determine_status(comp: ComponentInfo) -> str:
    if comp.name in SCAFFOLD_APPS or (comp.has_readme and not comp.has_source):
        return ImplementationStatus.PLANNED.value
    if comp.has_source:
        return ImplementationStatus.IMPLEMENTED.value
    return ImplementationStatus.MISSING.value


def _determine_phase(comp: ComponentInfo) -> str:
    return _PHASE_BY_NAME.get(comp.name) or _PHASE_BY_KIND.get(comp.kind, "phase_2")


def generate_component_catalog(repo_map: RepoMap, repo_root: Path) -> list[ComponentCatalogEntry]:
    entries = []
    for comp in repo_map.components:
        readme = repo_root / comp.path / "README.md"
        entries.append(
            ComponentCatalogEntry(
                component_id=comp.path,
                component_type=comp.kind,
                path=comp.path,
                purpose=first_paragraph(readme),
                implementation_scope=_determine_scope(comp),
                implementation_status=_determine_status(comp),
                phase=_determine_phase(comp),
                has_readme=comp.has_readme,
                has_agent_checklist=comp.has_agent_checklist,
                stable_surfaces=_stable_surfaces(comp, repo_root),
                validation_command=_validation_command(comp),
                source_file=str(readme.relative_to(repo_root)) if readme.exists() else "",
            )
        )
    return sorted(entries, key=lambda e: e.component_id)
