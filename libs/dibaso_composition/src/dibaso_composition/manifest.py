from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from dibaso_common.errors import AppError

from .models import (
    CapabilityDecl,
    DependencyEdge,
    ExtensionBundle,
    ExtensionPackage,
)

logger = logging.getLogger(__name__)


def _parse_edges(raw: Any, kind: str) -> tuple[DependencyEdge, ...]:
    """Parse a manifest dependency-edge array into DependencyEdge tuples."""
    edges: list[DependencyEdge] = []
    for item in raw or []:
        if isinstance(item, str):
            edges.append(DependencyEdge(target=item, kind=kind))  # type: ignore[arg-type]
        elif isinstance(item, dict):
            edges.append(
                DependencyEdge(
                    target=item["target"],
                    version=item.get("version"),
                    kind=kind,  # type: ignore[arg-type]
                    reason=item.get("reason"),
                )
            )
    return tuple(edges)


def _parse_provides(raw: Any) -> tuple[CapabilityDecl, ...]:
    out: list[CapabilityDecl] = []
    for item in raw or []:
        if isinstance(item, dict) and "id" in item:
            out.append(CapabilityDecl(id=item["id"], version=str(item.get("version", "0.0.0"))))
    return tuple(out)


def _validate_match_config(raw: dict) -> dict:
    """Validate and normalize match_config from extension manifest.

    Enforces floors and ordering constraints. Returns validated dict
    or raises ValueError if constraints are violated.
    """
    if not raw:
        return {}

    for section_key in ("name", "address"):
        section = raw.get(section_key, {})
        if not section:
            continue
        auto = float(section.get("auto_merge_threshold", 0.98))
        review = float(section.get("review_threshold", 0.65))
        min_sim = float(section.get("min_similarity", 0.35))

        if auto < 0.70:
            raise AppError(
                "COMP_INVALID_THRESHOLD",
                meta={
                    "section": section_key,
                    "field": "auto_merge_threshold",
                    "value": str(auto),
                    "constraint": "must be >= 0.70",
                },
            )
        if review >= auto:
            raise AppError(
                "COMP_INVALID_THRESHOLD",
                meta={
                    "section": section_key,
                    "field": "review_threshold",
                    "value": str(review),
                    "constraint": f"must be < auto_merge_threshold ({auto})",
                },
            )
        if min_sim >= review:
            raise AppError(
                "COMP_INVALID_THRESHOLD",
                meta={
                    "section": section_key,
                    "field": "min_similarity",
                    "value": str(min_sim),
                    "constraint": f"must be < review_threshold ({review})",
                },
            )
        for val_name, val in [
            ("auto_merge_threshold", auto),
            ("review_threshold", review),
            ("min_similarity", min_sim),
        ]:
            if not (0.0 <= val <= 1.0):
                raise AppError(
                    "COMP_INVALID_THRESHOLD",
                    meta={
                        "section": section_key,
                        "field": val_name,
                        "value": str(val),
                        "constraint": "must be in [0.0, 1.0]",
                    },
                )

        if auto < 0.85:
            logger.warning(
                "match_config.%s.auto_merge_threshold (%.2f) is below 0.85 — risk of false merges",
                section_key,
                auto,
            )

    return raw


def load_extension_manifest(path: Path) -> ExtensionPackage:
    raw = json.loads(path.read_text())
    # conflicts_with (legacy string list) is normalised into conflict edges.
    conflict_edges = tuple(
        DependencyEdge(target=c, kind="conflicts") for c in raw.get("conflicts_with", [])
    ) + _parse_edges(raw.get("conflicts"), "conflicts")
    return ExtensionPackage(
        extension_id=raw["extension_id"],
        version=raw["version"],
        kind=raw.get("kind", "field_extension"),
        description=raw.get("description", ""),
        framework_version_range=raw.get("framework_version_range", ">=0.10,<0.99"),
        target_entities=list(raw.get("target_entities", [])),
        dependencies=list(raw.get("dependencies", [])),
        before=list(raw.get("before", [])),
        after=list(raw.get("after", [])),
        conflicts_with=list(raw.get("conflicts_with", [])),
        priority=int(raw.get("priority", 100)),
        capabilities=list(raw.get("capabilities", [])),
        security=dict(raw.get("security", {})),
        artifacts=dict(raw.get("artifacts", {})),
        match_config=_validate_match_config(dict(raw.get("match_config", {}))),
        mcp_endpoints=list(raw.get("mcp_endpoints", [])),
        root_dir=str(path.parent),
        depends=_parse_edges(raw.get("depends"), "depends"),
        pre_depends=_parse_edges(raw.get("pre_depends"), "pre_depends"),
        recommends=_parse_edges(raw.get("recommends"), "recommends"),
        suggests=_parse_edges(raw.get("suggests"), "suggests"),
        enhances=_parse_edges(raw.get("enhances"), "enhances"),
        breaks=_parse_edges(raw.get("breaks"), "breaks"),
        replaces=_parse_edges(raw.get("replaces"), "replaces"),
        conflicts=conflict_edges,
        provides=_parse_provides(raw.get("provides")),
        signature=raw.get("signature"),
        artifact_checksums=dict(raw.get("artifact_checksums", {})),
    )


def load_bundle_manifest(path: Path) -> ExtensionBundle:
    raw = json.loads(path.read_text())
    return ExtensionBundle(
        bundle_id=raw["bundle_id"],
        version=raw["version"],
        description=raw.get("description", ""),
        extensions=list(raw.get("extensions", [])),
        ordering_overrides=list(raw.get("ordering_overrides", [])),
        activation_policy=dict(raw.get("activation_policy", {})),
        root_dir=str(path.parent),
    )
