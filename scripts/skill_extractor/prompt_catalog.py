"""Prompt catalog: docs/agents/examples/*.md with workflow scope and the tools each prompt mentions."""

from pathlib import Path

from .models import PromptCatalogEntry
from .resource_catalog import first_paragraph

_SCOPE_PREFIXES = [
    ("add_customer_", "extension_authoring"),
    ("add_party_", "extension_authoring"),
    ("create_customer_", "bundle_authoring"),
    ("customer_master_data_", "customer_stewardship"),
]


def generate_prompt_catalog(
    repo_root: Path, known_tool_names: set[str]
) -> list[PromptCatalogEntry]:
    entries = []
    for p in sorted((repo_root / "docs" / "agents" / "examples").glob("*.md")):
        if p.name == "README.md":
            continue
        prompt_id = p.stem.removesuffix("_prompt")
        text = p.read_text(encoding="utf-8").lower()
        entries.append(
            PromptCatalogEntry(
                prompt_id=prompt_id,
                path=str(p.relative_to(repo_root)),
                purpose=first_paragraph(p),
                depends_on_tools=[
                    t for t in sorted(known_tool_names) if t.split("__")[-1].lower() in text
                ],
                workflow_scope=next(
                    (s for prefix, s in _SCOPE_PREFIXES if prompt_id.startswith(prefix)), "general"
                ),
            )
        )
    return sorted(entries, key=lambda e: e.prompt_id)
