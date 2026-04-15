from __future__ import annotations

import json
import logging
from pathlib import Path

from .models import ExtensionBundle, ExtensionPackage

from dibaso_common.errors import AppError

logger = logging.getLogger(__name__)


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
                meta={"section": section_key, "field": "auto_merge_threshold", "value": str(auto), "constraint": "must be >= 0.70"},
            )
        if review >= auto:
            raise AppError(
                "COMP_INVALID_THRESHOLD",
                meta={"section": section_key, "field": "review_threshold", "value": str(review), "constraint": f"must be < auto_merge_threshold ({auto})"},
            )
        if min_sim >= review:
            raise AppError(
                "COMP_INVALID_THRESHOLD",
                meta={"section": section_key, "field": "min_similarity", "value": str(min_sim), "constraint": f"must be < review_threshold ({review})"},
            )
        for val_name, val in [("auto_merge_threshold", auto), ("review_threshold", review), ("min_similarity", min_sim)]:
            if not (0.0 <= val <= 1.0):
                raise AppError(
                    "COMP_INVALID_THRESHOLD",
                    meta={"section": section_key, "field": val_name, "value": str(val), "constraint": "must be in [0.0, 1.0]"},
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
        root_dir=str(path.parent),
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
