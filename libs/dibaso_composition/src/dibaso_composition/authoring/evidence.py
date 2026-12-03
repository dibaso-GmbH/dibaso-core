"""Evidence builder for authored capsule drafts (plan 165 G0)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from typing import Any

from .contract import AuthoringIdentity, Evidence
from .workspace import DraftWorkspace


def prompt_hash(prompt: str) -> str:
    """Deterministic ``sha256:<hex>`` over the authoring prompt text."""
    return f"sha256:{hashlib.sha256(prompt.encode('utf-8')).hexdigest()}"


def build_evidence(
    *,
    workspace: DraftWorkspace,
    identity: AuthoringIdentity,
    prompt: str,
    tool_list: Sequence[str],
    generated_tests: Sequence[str],
    validation_outputs: Sequence[Mapping[str, Any]],
    known_limitations: Sequence[str],
) -> Evidence:
    """Assemble an :class:`Evidence` record from a draft workspace.

    ``changed_files`` is computed from the workspace contents (excluding the
    evidence file itself, which has not been written yet), so checksums always
    reflect what is actually on disk.
    """
    changed = {
        rel: digest for rel, digest in workspace.checksums().items() if rel != "evidence.json"
    }
    return Evidence(
        prompt_hash=prompt_hash(prompt),
        model_alias=identity.model_alias or "unknown",
        provider_alias=identity.provider_alias or "unknown",
        tool_list=tuple(tool_list),
        changed_files=changed,
        generated_tests=tuple(generated_tests),
        validation_outputs=tuple(validation_outputs),
        known_limitations=tuple(known_limitations),
        authoring_principal_id=identity.principal_id,
    )


def write_evidence(workspace: DraftWorkspace, evidence: Evidence) -> str:
    """Serialize ``evidence`` into ``evidence.json`` inside the workspace."""
    payload = json.dumps(evidence.to_dict(), sort_keys=True, indent=2)
    workspace.write_text("evidence.json", payload + "\n")
    return payload
