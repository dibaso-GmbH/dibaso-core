"""Resource catalog generator — indexes authoritative docs, contracts, manifests."""

from __future__ import annotations

from pathlib import Path

from .config import SwarmConfig
from .models import ResourceCatalogEntry

# Static root-level resources with known priority ranks.
_ROOT_RESOURCES: list[dict[str, str | int]] = [
    {
        "path": "ROADMAP.md",
        "type": "doc",
        "rank": 1,
        "purpose": "Phase status and signed-off capabilities",
        "audience": "both",
    },
    {
        "path": "README.md",
        "type": "doc",
        "rank": 2,
        "purpose": "Product identity and architecture overview",
        "audience": "both",
    },
    {
        "path": "TECHNICAL_README.md",
        "type": "doc",
        "rank": 3,
        "purpose": "Detailed technical architecture",
        "audience": "both",
    },
    {
        "path": "README_INDEX.md",
        "type": "index",
        "rank": 2,
        "purpose": "Navigation index for all README files",
        "audience": "both",
    },
    {
        "path": "AGENT_CHECKLIST_INDEX.md",
        "type": "index",
        "rank": 2,
        "purpose": "Navigation index for all agent checklists",
        "audience": "both",
    },
]

# Stale paths — never include in resource catalog.
_STALE_PREFIXES = ("docs/_archive/", "_devel/archive/")


def _read_first_paragraph(path: Path) -> str:
    """Extract first non-heading, non-empty paragraph from a markdown file."""
    if not path.exists():
        return ""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    lines = text.split("\n")
    parts: list[str] = []
    past_heading = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if past_heading and parts:
                break
            continue
        if stripped.startswith("#"):
            past_heading = True
            continue
        past_heading = True
        parts.append(stripped)
    return " ".join(parts)[:300]


def generate_resource_catalog(
    repo_root: Path,
    config: SwarmConfig,
) -> list[ResourceCatalogEntry]:
    """Generate a resource catalog by scanning authoritative docs."""
    entries: list[ResourceCatalogEntry] = []
    seen: set[str] = set()

    def _add(
        resource_id: str,
        resource_type: str,
        path: str,
        purpose: str,
        rank: int,
        audience: str = "both",
    ) -> None:
        if path in seen:
            return
        # Skip stale paths
        for prefix in _STALE_PREFIXES:
            if path.startswith(prefix):
                return
        seen.add(path)
        entries.append(
            ResourceCatalogEntry(
                resource_id=resource_id,
                resource_type=resource_type,
                path=path,
                purpose=purpose,
                source_priority_rank=rank,
                audience=audience,
            )
        )

    # Root-level resources
    for res in _ROOT_RESOURCES:
        p = repo_root / str(res["path"])
        if p.exists():
            _add(
                resource_id=str(res["path"]),
                resource_type=str(res["type"]),
                path=str(res["path"]),
                purpose=str(res["purpose"]),
                rank=int(res["rank"]),
                audience=str(res["audience"]),
            )

    # Component README.md files (rank 4)
    for pattern in ("apps/*/README.md", "libs/*/README.md", "examples/*/README.md"):
        for p in sorted(repo_root.glob(pattern)):
            rel = str(p.relative_to(repo_root))
            purpose = _read_first_paragraph(p)
            _add(rel, "doc", rel, purpose or "Component documentation", 4)

    # AGENT_CHECKLIST.md files (rank 5)
    for pattern in ("apps/*/AGENT_CHECKLIST.md", "libs/*/AGENT_CHECKLIST.md"):
        for p in sorted(repo_root.glob(pattern)):
            rel = str(p.relative_to(repo_root))
            _add(rel, "checklist", rel, "Agent-specific guardrails and stop conditions", 5)

    # Architecture docs (rank 8)
    arch_dir = repo_root / "docs" / "architecture"
    if arch_dir.is_dir():
        for p in sorted(arch_dir.glob("*.md")):
            if p.name == "README.md":
                continue
            rel = str(p.relative_to(repo_root))
            purpose = _read_first_paragraph(p)
            _add(rel, "doc", rel, purpose or "Architecture documentation", 8)

    # Agent docs (rank 8)
    agents_dir = repo_root / "docs" / "agents"
    for name in ("extension_playbook.md",):
        p = agents_dir / name
        if p.exists():
            rel = str(p.relative_to(repo_root))
            _add(rel, "doc", rel, _read_first_paragraph(p) or "Agent guidance", 8, "agents")

    # Agent contract (rank 8)
    contract_path = agents_dir / "agent_extension_contract.json"
    if contract_path.exists():
        rel = str(contract_path.relative_to(repo_root))
        _add(rel, "contract", rel, "Agent extension contract schema", 8, "agents")

    # Agent checklists (rank 5)
    checklists_dir = repo_root / "docs" / "agents" / "checklists"
    if checklists_dir.is_dir():
        for p in sorted(checklists_dir.glob("*.yaml")):
            rel = str(p.relative_to(repo_root))
            _add(rel, "checklist", rel, "Agent workflow checklist", 5, "agents")

    # Extension manifests (rank 7)
    for p in sorted(repo_root.glob("examples/*/extension.manifest.json")):
        rel = str(p.relative_to(repo_root))
        _add(rel, "manifest", rel, "Extension manifest", 7)

    # Query specs (rank 7)
    query_specs_dir = repo_root / "libs" / "dibaso_query_catalog" / "query_specs"
    if query_specs_dir.is_dir():
        for p in sorted(query_specs_dir.glob("*.yaml")):
            rel = str(p.relative_to(repo_root))
            _add(rel, "schema", rel, "Query catalog specification", 7, "agents")

    return sorted(entries, key=lambda e: (e.source_priority_rank, e.path))
