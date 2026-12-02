"""Source map generator — provenance tracking for all catalog entries."""

from __future__ import annotations

from .models import (
    ClassifiedFinding,
    ComponentCatalogEntry,
    PromptCatalogEntry,
    ResourceCatalogEntry,
    SourceMapEntry,
)


def build_source_map(
    tools: list[ClassifiedFinding],
    components: list[ComponentCatalogEntry],
    resources: list[ResourceCatalogEntry],
    prompts: list[PromptCatalogEntry],
    timestamp: str,
) -> list[SourceMapEntry]:
    """Build a source map linking every catalog entry to its source file."""
    entries: list[SourceMapEntry] = []

    for cf in tools:
        entries.append(
            SourceMapEntry(
                catalog="tools",
                entry_id=cf.finding.name,
                source_file=cf.finding.source_file,
                source_line=cf.finding.line_number,
                source_priority_rank=6,  # source code
                extraction_timestamp=timestamp,
            )
        )

    for comp in components:
        entries.append(
            SourceMapEntry(
                catalog="components",
                entry_id=comp.component_id,
                source_file=comp.source_file,
                source_line=0,
                source_priority_rank=4,  # component README
                extraction_timestamp=timestamp,
            )
        )

    for res in resources:
        entries.append(
            SourceMapEntry(
                catalog="resources",
                entry_id=res.resource_id,
                source_file=res.path,
                source_line=0,
                source_priority_rank=res.source_priority_rank,
                extraction_timestamp=timestamp,
            )
        )

    for prompt in prompts:
        entries.append(
            SourceMapEntry(
                catalog="prompts",
                entry_id=prompt.prompt_id,
                source_file=prompt.path,
                source_line=0,
                source_priority_rank=8,  # docs
                extraction_timestamp=timestamp,
            )
        )

    return sorted(entries, key=lambda e: (e.catalog, e.entry_id))
