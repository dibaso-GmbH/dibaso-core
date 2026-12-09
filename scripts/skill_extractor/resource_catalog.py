"""Resource catalog: authoritative docs, checklists, contracts, manifests and query specs by priority rank."""

from pathlib import Path

from .models import ResourceCatalogEntry

_RESOURCES = [
    ("ROADMAP.md", "doc", 1, "Phase status and signed-off capabilities", "both", False),
    ("README.md", "doc", 2, "Product identity and architecture overview", "both", False),
    ("TECHNICAL_README.md", "doc", 3, "Detailed technical architecture", "both", False),
    ("README_INDEX.md", "index", 2, "Navigation index for all README files", "both", False),
    (
        "AGENT_CHECKLIST_INDEX.md",
        "index",
        2,
        "Navigation index for all agent checklists",
        "both",
        False,
    ),
    ("apps/*/README.md", "doc", 4, "Component documentation", "both", True),
    ("libs/*/README.md", "doc", 4, "Component documentation", "both", True),
    ("examples/*/README.md", "doc", 4, "Component documentation", "both", True),
    (
        "apps/*/AGENT_CHECKLIST.md",
        "checklist",
        5,
        "Agent-specific guardrails and stop conditions",
        "both",
        False,
    ),
    (
        "libs/*/AGENT_CHECKLIST.md",
        "checklist",
        5,
        "Agent-specific guardrails and stop conditions",
        "both",
        False,
    ),
    ("docs/architecture/*.md", "doc", 8, "Architecture documentation", "both", True),
    ("docs/agents/extension_playbook.md", "doc", 8, "Agent guidance", "agents", True),
    (
        "docs/agents/agent_extension_contract.json",
        "contract",
        8,
        "Agent extension contract schema",
        "agents",
        False,
    ),
    ("docs/agents/checklists/*.yaml", "checklist", 5, "Agent workflow checklist", "agents", False),
    ("examples/*/extension.manifest.json", "manifest", 7, "Extension manifest", "both", False),
    (
        "libs/dibaso_query_catalog/query_specs/*.yaml",
        "schema",
        7,
        "Query catalog specification",
        "agents",
        False,
    ),
]


def first_paragraph(path: Path) -> str:
    """First non-heading paragraph of a markdown file, at most 300 characters."""
    if not path.exists():
        return ""
    parts: list[str] = []
    for line in path.read_text(encoding="utf-8").split("\n"):
        stripped = line.strip()
        if not stripped and parts:
            break
        if stripped and not stripped.startswith("#"):
            parts.append(stripped)
    return " ".join(parts)[:300]


def generate_resource_catalog(repo_root: Path) -> list[ResourceCatalogEntry]:
    entries = [
        ResourceCatalogEntry(
            rel, kind, rel, (read and first_paragraph(p)) or purpose, rank, audience
        )
        for pattern, kind, rank, purpose, audience, read in _RESOURCES
        for p in repo_root.glob(pattern)
        if (rel := str(p.relative_to(repo_root))) != "docs/architecture/README.md"
    ]
    return sorted(entries, key=lambda e: (e.source_priority_rank, e.path))
