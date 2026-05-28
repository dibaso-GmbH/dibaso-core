# docs/_archive

> **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28

## Purpose

Hold historical documents that are no longer the current source of truth, preserved for reference only.

## Convention

- Documents moved here were once active plans, reports, or implementation guides tied to specific internal milestones.
- They are preserved for reference only. **Do not treat archived documents as active instructions.**
- Each archived file or subdirectory should retain its original directory structure (e.g., `_archive/implementation/` mirrors `docs/implementation/`).
- If a document is kept in its original location instead of being moved here, it must carry a prominent historical banner at the top.

## When to archive

Move a document here when:
1. The milestone it describes has been completed or superseded.
2. The document contradicts the current signed-off state (e.g., claims a phase is unsigned when it has been signed off).
3. The document is an internal milestone report that is no longer actionable.

## Current source of truth

For the current repository state, see:
- [ROADMAP.md](../../ROADMAP.md)
- [RELEASE_NOTES.md](../../RELEASE_NOTES.md)
- [AGENT_CHECKLIST_INDEX.md](../../AGENT_CHECKLIST_INDEX.md)

## Related docs

- [docs/implementation/README.md](../implementation/README.md) — active implementation docs
- ~~docs/maintenance/README.md~~ — removed; maintenance docs archived
- [ROADMAP.md](../../ROADMAP.md) — current phase status
