"""Fail-closed runtime rights gate for the StrikerAPI capture clients in this V2 branch.

The gate is deliberately independent of API keys and HTTP sessions. It reads a
SHA-pinned public rights candidate manifest before any provider POST. Missing,
changed, malformed, HOLD, incomplete, or endpoint-mismatched evidence denies
the request. Tests may exercise the pure byte validator with synthetic evidence;
production entry points always use the pinned repository manifest.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from pathlib import Path
from typing import Any, Mapping

RIGHTS_MANIFEST_RELATIVE_PATH = Path("research/source_rights/strikerapi_v2_candidate.json")
EXPECTED_RIGHTS_MANIFEST_GIT_BLOB_SHA1 = "e501d4169d171a5054206998f2c7d3cbab36e43e"
MAX_RIGHTS_MANIFEST_BYTES = 256 * 1024
_SHA1 = re.compile(r"^[0-9a-f]{40}$")


class StrikerApiRightsGateError(RuntimeError):
    """Raised when StrikerAPI rights/provenance evidence does not authorize a call."""


def git_blob_sha1(payload: bytes) -> str:
    """Return Git's SHA-1 for a blob, including its canonical object header."""
    if not isinstance(payload, bytes):
        raise StrikerApiRightsGateError("rights manifest payload must be exact bytes")
    header = b"blob " + str(len(payload)).encode("ascii") + b"\0"
    return hashlib.sha1(header + payload).hexdigest()


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON constant is forbidden: {value}")


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise StrikerApiRightsGateError(f"rights manifest {label} must be an object")
    return value


def validate_strikerapi_rights_manifest_bytes(
    payload: bytes,
    *,
    endpoint_path: str,
    purpose: str,
    expected_git_blob_sha1: str = EXPECTED_RIGHTS_MANIFEST_GIT_BLOB_SHA1,
) -> dict[str, str]:
    """Validate a SHA-pinned rights manifest without performing any I/O."""
    if not isinstance(payload, bytes) or not payload:
        raise StrikerApiRightsGateError("rights manifest must be non-empty exact bytes")
    if len(payload) > MAX_RIGHTS_MANIFEST_BYTES:
        raise StrikerApiRightsGateError("rights manifest exceeds the fixed byte limit")
    if not isinstance(expected_git_blob_sha1, str) or not _SHA1.fullmatch(expected_git_blob_sha1):
        raise StrikerApiRightsGateError("pinned rights-manifest Git blob SHA-1 is malformed")
    if not isinstance(endpoint_path, str) or not endpoint_path.startswith("POST /v1/"):
        raise StrikerApiRightsGateError("StrikerAPI endpoint path is not an exact POST /v1 path")
    if purpose not in {"source", "quote"}:
        raise StrikerApiRightsGateError("rights-gate purpose must be source or quote")

    actual_sha = git_blob_sha1(payload)
    if actual_sha != expected_git_blob_sha1:
        raise StrikerApiRightsGateError(
            f"rights manifest Git blob SHA-1 mismatch: expected {expected_git_blob_sha1}, got {actual_sha}"
        )

    try:
        document = json.loads(
            payload.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise StrikerApiRightsGateError("rights manifest is not strict UTF-8 JSON") from exc
    if not isinstance(document, dict):
        raise StrikerApiRightsGateError("rights manifest root must be an object")
    if document.get("schema_version") != "MARKET_ANCHOR_V2_SOURCE_CANDIDATE_V1":
        raise StrikerApiRightsGateError("rights manifest schema version is not the reviewed V2 candidate")
    if document.get("provider") != "StrikerAPI":
        raise StrikerApiRightsGateError("rights manifest provider is not StrikerAPI")

    decision = document.get("decision")
    if purpose == "source":
        if decision not in ("ALLOW_SOURCE_ONLY", "ALLOW"):
            raise StrikerApiRightsGateError(f"StrikerAPI source rights decision is not allowed: {decision!r}")
    elif decision != "ALLOW":
        raise StrikerApiRightsGateError(f"StrikerAPI quote/inference rights decision is not ALLOW: {decision!r}")

    if document.get("source_capture_allowed") is not True:
        raise StrikerApiRightsGateError("rights manifest does not authorize source capture")

    license_info = _mapping(document.get("license"), "license")
    if license_info.get("project_specific_upstream_rights_clearance") is not True:
        raise StrikerApiRightsGateError("project-specific upstream rights clearance is not proven")
    for key in (
        "terms_explicitly_allow_research",
        "terms_explicitly_allow_model_training",
        "terms_explicitly_allow_storage_while_account_active",
    ):
        if license_info.get(key) is not True:
            raise StrikerApiRightsGateError(f"provider licence evidence is incomplete: {key}")
    if license_info.get("raw_data_dataset_feed_or_api_redistribution") != "PROHIBITED":
        raise StrikerApiRightsGateError("raw source-data redistribution restriction is not preserved")
    if license_info.get("raw_odds_bulk_redistribution") != "PROHIBITED":
        raise StrikerApiRightsGateError("raw odds redistribution restriction is not preserved")

    source_time = _mapping(document.get("source_time"), "source_time")
    for key in (
        "local_received_at_utc_required",
        "exact_raw_response_sha256_required",
        "immutable_private_archive_required",
        "source_artifact_created_at_utc_required",
        "source_workflow_completed_at_utc_required",
        "quote_snapshot_time_utc_required",
        "strict_source_before_quote_required",
    ):
        if source_time.get(key) is not True:
            raise StrikerApiRightsGateError(f"source-before-quote provenance requirement is absent: {key}")

    credit_budget = _mapping(document.get("credit_budget"), "credit_budget")
    if credit_budget.get("paid_topups_or_paid_plan_allowed") is not False:
        raise StrikerApiRightsGateError("paid StrikerAPI plans/top-ups are not authorized")

    endpoint_selection = _mapping(document.get("endpoint_selection"), "endpoint_selection")
    if purpose == "source":
        allowed_source_endpoints = {
            endpoint_selection.get("selected_match_detail_endpoint"),
            endpoint_selection.get("required_match_index_endpoint"),
        }
        if endpoint_path not in allowed_source_endpoints:
            raise StrikerApiRightsGateError(f"source endpoint is not explicitly selected by the manifest: {endpoint_path}")
    else:
        if document.get("frozen_inference_allowed") is not True:
            raise StrikerApiRightsGateError("frozen V2 inference is not authorized")
        if document.get("project_model_training_allowed") is not True:
            raise StrikerApiRightsGateError("project model training is not authorized")
        if endpoint_path != "POST /v1/get_line_at_time":
            raise StrikerApiRightsGateError("only the explicitly reviewed get_line_at_time endpoint may supply quote evidence")
        if endpoint_selection.get("selected_quote_endpoint") != endpoint_path:
            raise StrikerApiRightsGateError("quote endpoint is not explicitly selected by the manifest")
        for key in (
            "strict_point_in_time_odds_require_nonnull_captured_at",
            "strict_point_in_time_odds_require_minutes_before_scheduled_start_gt_zero",
            "get_line_at_time_prices_contract_consistent",
            "get_line_at_time_live_response_verified",
        ):
            if source_time.get(key) is not True:
                raise StrikerApiRightsGateError(f"point-in-time quote evidence is incomplete: {key}")
        coverage = _mapping(document.get("coverage"), "coverage")
        for key in (
            "per_fixture_team_stats_completeness_confirmed",
            "per_field_null_rate_for_2026_27_confirmed",
            "second_yellow_card_accounting_confirmed",
            "red_card_count_semantics_confirmed",
        ):
            if coverage.get(key) is not True:
                raise StrikerApiRightsGateError(f"original 19-feature source completeness is not proven: {key}")

    return {
        "provider": "StrikerAPI",
        "purpose": purpose,
        "endpoint_path": endpoint_path,
        "manifest_git_blob_sha1": actual_sha,
        "decision": str(decision),
    }


def _read_pinned_manifest() -> bytes:
    path = Path(__file__).resolve().parent / RIGHTS_MANIFEST_RELATIVE_PATH
    if path.is_symlink():
        raise StrikerApiRightsGateError("rights manifest must not be a symlink")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except FileNotFoundError as exc:
        raise StrikerApiRightsGateError("pinned StrikerAPI rights manifest is missing; provider request denied") from exc
    except OSError as exc:
        raise StrikerApiRightsGateError("pinned StrikerAPI rights manifest cannot be opened safely") from exc

    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise StrikerApiRightsGateError("rights manifest must be a regular file")
        if metadata.st_size <= 0 or metadata.st_size > MAX_RIGHTS_MANIFEST_BYTES:
            raise StrikerApiRightsGateError("rights manifest size is empty or exceeds the fixed byte limit")
        chunks: list[bytes] = []
        total = 0
        while True:
            remaining = MAX_RIGHTS_MANIFEST_BYTES + 1 - total
            if remaining <= 0:
                raise StrikerApiRightsGateError("rights manifest exceeds the fixed byte limit")
            chunk = os.read(descriptor, min(64 * 1024, remaining))
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_RIGHTS_MANIFEST_BYTES:
                raise StrikerApiRightsGateError("rights manifest exceeds the fixed byte limit")
            chunks.append(chunk)
        payload = b"".join(chunks)
        if len(payload) != metadata.st_size:
            raise StrikerApiRightsGateError("rights manifest changed while being read")
        return payload
    finally:
        os.close(descriptor)


def require_strikerapi_source_capture_authorized(endpoint_path: str) -> dict[str, str]:
    payload = _read_pinned_manifest()
    return validate_strikerapi_rights_manifest_bytes(
        payload,
        endpoint_path=endpoint_path,
        purpose="source",
    )


def require_strikerapi_quote_capture_authorized(endpoint_path: str) -> dict[str, str]:
    payload = _read_pinned_manifest()
    return validate_strikerapi_rights_manifest_bytes(
        payload,
        endpoint_path=endpoint_path,
        purpose="quote",
    )
