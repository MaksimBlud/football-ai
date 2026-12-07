"""Fail-closed direct-call guards for the original frozen V2 research path.

The workflow flag, provider rights, and private-artifact boundary are separate
requirements. Live source/inference entrypoints must require all three before
touching caller inputs or external resources.
"""
from __future__ import annotations

import os


def _require_owner_live_flag(scope: str) -> None:
    value = os.environ.get("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "").strip().lower()
    if value != "true":
        raise PermissionError(
            f"original V2 {scope} live access is default-denied; explicit owner flag is required"
        )


def require_v2_inference_access() -> dict:
    """Require provider-cleared frozen inference and private artifact storage."""
    from market_anchor_v2_source_rights import require_personal_research_inference_scope
    rights = require_personal_research_inference_scope()
    from market_anchor_v2_artifact_privacy import require_private_repository_for_source_artifacts
    privacy = require_private_repository_for_source_artifacts()
    return {
        "access_scope": "FROZEN_V2_INFERENCE",
        "rights": rights,
        "artifact_privacy": privacy,
    }


def require_v2_source_capture_access() -> dict:
    """Require separately cleared source capture and private artifact storage."""
    from market_anchor_v2_source_capture_rights import require_personal_research_source_capture_scope
    rights = require_personal_research_source_capture_scope()
    from market_anchor_v2_artifact_privacy import require_private_repository_for_source_artifacts
    privacy = require_private_repository_for_source_artifacts()
    return {
        "access_scope": "SOURCE_CAPTURE_ONLY",
        "rights": rights,
        "artifact_privacy": privacy,
    }


def require_v2_live_inference_access() -> dict:
    """Default-deny live inference before checking provider rights and privacy."""
    _require_owner_live_flag("frozen inference")
    return require_v2_inference_access()


def require_v2_live_source_capture_access() -> dict:
    """Default-deny live source capture before checking provider rights and privacy."""
    _require_owner_live_flag("source capture")
    return require_v2_source_capture_access()
