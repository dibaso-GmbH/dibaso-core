"""Draft workspace + narrow tool boundary (plan 165 G0).

The authoring agent operates exclusively through :class:`DraftWorkspace`,
which confines every write to a per-draft directory and only permits an
allowlisted set of read-only / validation commands. There is no path from the
authoring surface to production activation, production SQL, signing keys, or
arbitrary network egress.
"""

from __future__ import annotations

import os
from pathlib import Path

from ..signing import file_checksum
from .contract import DraftWorkspaceViolation, ToolBoundaryViolation

# The only commands an authoring agent may run. Each is a read-only validation
# or test command. Production activation, raw SQL, signing, package
# publishing, and network tools are intentionally absent.
APPROVED_VALIDATION_COMMANDS: frozenset[str] = frozenset(
    {
        # Static manifest + checksum validation.
        "compute_extension_checksums",
        "validate_manifest_schema",
        # Deterministic planner dry-run (no DB writes).
        "build_plan_dry_run",
        # Generated unit/contract test execution (sandboxed).
        "pytest",
        # i18n coverage / hardcoded-string lint.
        "check_no_hardcoded_strings",
    }
)


class DraftWorkspace:
    """A sandboxed directory an authoring agent may write into.

    All write helpers resolve the target against ``root`` and refuse any path
    that escapes it (``..`` traversal, absolute paths, or symlinks pointing
    outside). Reads are likewise confined.
    """

    def __init__(self, root: str | os.PathLike[str]) -> None:
        self._root = Path(root).resolve()
        self._root.mkdir(parents=True, exist_ok=True)

    @property
    def root(self) -> Path:
        return self._root

    # -- path safety -----------------------------------------------------
    def _resolve_within(self, rel: str) -> Path:
        if os.path.isabs(rel):
            raise DraftWorkspaceViolation(f"absolute paths are not permitted: {rel}")
        candidate = (self._root / rel).resolve()
        try:
            candidate.relative_to(self._root)
        except ValueError as exc:
            raise DraftWorkspaceViolation(
                f"write escapes draft workspace: {rel}"
            ) from exc
        return candidate

    # -- confined I/O ----------------------------------------------------
    def write_text(self, rel: str, content: str) -> Path:
        target = self._resolve_within(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def read_text(self, rel: str) -> str:
        return self._resolve_within(rel).read_text(encoding="utf-8")

    def list_files(self) -> list[str]:
        out: list[str] = []
        for p in sorted(self._root.rglob("*")):
            if p.is_file():
                out.append(str(p.relative_to(self._root)))
        return out

    def checksums(self) -> dict[str, str]:
        return {rel: file_checksum(self._root / rel) for rel in self.list_files()}

    # -- tool boundary ---------------------------------------------------
    @staticmethod
    def assert_command_allowed(command: str) -> None:
        """Raise unless ``command`` is in the validation allowlist."""
        if command not in APPROVED_VALIDATION_COMMANDS:
            raise ToolBoundaryViolation(
                f"command not permitted for authoring agents: {command!r}; "
                f"allowed: {sorted(APPROVED_VALIDATION_COMMANDS)}"
            )
