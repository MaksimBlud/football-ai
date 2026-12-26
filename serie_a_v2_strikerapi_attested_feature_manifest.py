"""Outcome-blind feature build gated by GitHub-server-attested source and schedule witnesses.

This module performs no provider request, quote capture, Supabase write, model
inference, scoring, training, promotion, or publication. It verifies the exact
private source bundle and the two owner-authored GitHub witness comments before
calling the original frozen 19-feature builder.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

import serie_a_v2_strikerapi_schedule_witness as schedule_witness
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_strikerapi_frozen_feature_manifest import (
    build_strikerapi_frozen_feature_manifest_from_private_bundle,
)
from serie_a_v2_strikerapi_target_quote_capture import (
    _load_verified_source_receipt,
    _target_fixture_from_source,
)


class AttestedFeatureManifestError(ValueError):
    """Raised when source or schedule provenance is not independently attested."""


def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        raw = value.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise AttestedFeatureManifestError(f"{label} must be ISO-8601") from exc
    else:
        raise AttestedFeatureManifestError(f"{label} must be an aware ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise AttestedFeatureManifestError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _positive_id(value: Any, label: str) -> int:
    if type(value) is not int or value <= 0:
        raise AttestedFeatureManifestError(f"{label} must be a positive integer")
    return value


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise AttestedFeatureManifestError(f"{label} must be a non-empty string or integer id")
    result = str(value).strip()
    if not result:
        raise AttestedFeatureManifestError(f"{label} must be a non-empty string or integer id")
    return result


def build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
    source_bundle_path: str,
    source_game_id: str | int,
    *,
    source_witness_comment_id: int,
    schedule_witness_comment_id: int,
    schedule_request_body: bytes,
    schedule_response_body: bytes,
    target_game_id: str | int,
    schedule_response_received_at_utc: datetime | str,
    feature_as_of_utc: datetime | str,
    repository: str,
    issue_number: int,
    expected_author: str,
    token: str,
    session: Any,
) -> dict[str, Any]:
    """Verify source + schedule witnesses, then build the original 19-feature manifest.

    The GitHub comments are fetched through the supplied explicit HTTP session.
    The schedule fixture is projected only from the exact request/response bytes
    bound by the owner-authored schedule witness. No caller-supplied fixture is
    accepted. The GitHub server timestamps on the source and schedule witnesses
    bound when those exact bytes existed. Caller-reported capture/response clocks
    remain diagnostic only and are never treated as server-attested chronology.
    """
    source_comment_id = _positive_id(source_witness_comment_id, "source_witness_comment_id")
    schedule_comment_id = _positive_id(schedule_witness_comment_id, "schedule_witness_comment_id")
    issue = _positive_id(issue_number, "issue_number")
    repo = _text(repository, "repository")
    author = _text(expected_author, "expected_author")
    target_id = _text(target_game_id, "target_game_id")
    if "/" not in repo or repo.count("/") != 1:
        raise AttestedFeatureManifestError("repository must be owner/name")
    if not isinstance(schedule_request_body, bytes) or not schedule_request_body:
        raise AttestedFeatureManifestError("schedule_request_body must be non-empty exact bytes")
    if not isinstance(schedule_response_body, bytes) or not schedule_response_body:
        raise AttestedFeatureManifestError("schedule_response_body must be non-empty exact bytes")
    if not isinstance(token, str) or not token.strip():
        raise AttestedFeatureManifestError("an explicit GitHub token is required")

    try:
        source_receipt, digests = _load_verified_source_receipt(
            source_bundle_path,
            source_game_id,
        )
        source_fixture = _target_fixture_from_source(source_receipt)
    except Exception as exc:
        raise AttestedFeatureManifestError(
            "private source bundle and target receipt must verify before witness lookup"
        ) from exc

    if target_id != source_fixture["game_id"]:
        raise AttestedFeatureManifestError(
            "requested schedule target differs from the verified source target"
        )
    as_of = _utc(feature_as_of_utc, "feature_as_of_utc")
    receipt_quote_time = _utc(
        source_receipt.get("quote_time_utc"),
        "source receipt quote_time_utc",
    )
    kickoff = _utc(source_fixture["kickoff_utc"], "source target kickoff")
    if as_of != receipt_quote_time:
        raise AttestedFeatureManifestError(
            "feature as-of time must equal the verified source receipt quote time"
        )
    if not as_of < kickoff:
        raise AttestedFeatureManifestError("feature as-of time must strictly precede kickoff")

    try:
        source_comment = schedule_witness.fetch_github_comment(
            session,
            token=token,
            repository=repo,
            comment_id=source_comment_id,
        )
        verified_source_witness = schedule_witness.verify_source_bundle_witness_comment(
            source_comment,
            repository=repo,
            issue_number=issue,
            expected_author=author,
            manifest_sha256=digests.get("manifest_sha256"),
            target_fixture=source_fixture,
        )
        schedule_comment = schedule_witness.fetch_github_comment(
            session,
            token=token,
            repository=repo,
            comment_id=schedule_comment_id,
        )
        verified_schedule_witness = schedule_witness.verify_schedule_witness_comment(
            schedule_comment,
            schedule_request_body,
            schedule_response_body,
            target_game_id=target_id,
            response_received_at_utc=schedule_response_received_at_utc,
            source_witness=verified_source_witness,
            repository=repo,
            issue_number=issue,
            expected_author=author,
        )
    except Exception as exc:
        raise AttestedFeatureManifestError(
            "owner-authored source and schedule witnesses must verify against exact bytes"
        ) from exc

    source_capture_client_time = _utc(
        source_receipt.get("captured_at_utc"),
        "source receipt client-reported captured_at_utc",
    )
    source_server_time = _utc(
        verified_source_witness.get("created_at_utc"),
        "source witness GitHub server time",
    )
    schedule_response_client_time = _utc(
        schedule_response_received_at_utc,
        "schedule response client-observed time",
    )
    schedule_server_time = _utc(
        verified_schedule_witness.get("created_at_utc"),
        "schedule witness GitHub server time",
    )
    # These client clocks are consistency diagnostics only. The immutable
    # source/schedule bytes are independently bounded by GitHub comment times.
    if source_capture_client_time >= source_server_time:
        raise AttestedFeatureManifestError(
            "client-reported source capture time must precede its GitHub server witness"
        )
    if not source_server_time < schedule_server_time < as_of < kickoff:
        raise AttestedFeatureManifestError(
            "required server-time order is source witness < schedule witness < feature as-of < kickoff"
        )

    schedule_payload = verified_schedule_witness.get("payload")
    if not isinstance(schedule_payload, Mapping):
        raise AttestedFeatureManifestError("verified schedule witness lacks its payload")
    scheduled_fixture = schedule_payload.get("target_fixture")
    if not isinstance(scheduled_fixture, Mapping):
        raise AttestedFeatureManifestError("verified schedule witness lacks its target fixture")
    expected_identity = {
        "game_id": source_fixture["game_id"],
        "home_team_id": source_fixture["home_team_id"],
        "away_team_id": source_fixture["away_team_id"],
        "kickoff_utc": source_fixture["kickoff_utc"],
    }
    for field, expected in expected_identity.items():
        if _text(scheduled_fixture.get(field), f"schedule target {field}") != expected:
            raise AttestedFeatureManifestError(
                f"schedule witness target {field} differs from the verified source target"
            )

    try:
        result = build_strikerapi_frozen_feature_manifest_from_private_bundle(
            source_bundle_path,
            scheduled_fixture=scheduled_fixture,
            feature_as_of_utc=as_of.isoformat(),
        )
    except Exception as exc:
        raise AttestedFeatureManifestError(
            "original frozen 19-feature builder rejected the attested source/schedule inputs"
        ) from exc
    if not isinstance(result, Mapping):
        raise AttestedFeatureManifestError("original frozen feature builder returned malformed output")
    if result.get("candidate_sha256") != FROZEN_SHA or result.get("feature_count") != 19:
        raise AttestedFeatureManifestError("original frozen V2 candidate or 19-feature contract drifted")

    output = dict(result)
    output.update({
        "source_witness_authenticated": True,
        "schedule_witness_authenticated": True,
        "fixture_identity_authenticated": True,
        "schedule_witness_server_time_before_feature_as_of": True,
        "source_witness_comment_id": verified_source_witness["comment_id"],
        "source_witness_payload_sha256": verified_source_witness["payload_sha256"],
        "source_witness_created_at_utc": source_server_time.isoformat(),
        "source_capture_client_time_utc": source_capture_client_time.isoformat(),
        "source_capture_time_server_attested": False,
        "schedule_response_received_at_utc": schedule_response_client_time.isoformat(),
        "schedule_response_time_server_attested": False,
        "source_witness_server_time_before_schedule_witness": True,
        "schedule_witness_comment_id": verified_schedule_witness["comment_id"],
        "schedule_witness_payload_sha256": verified_schedule_witness["payload_sha256"],
        "schedule_witness_created_at_utc": schedule_server_time.isoformat(),
        "schedule_request_sha256": schedule_payload["request_sha256"],
        "schedule_response_sha256": schedule_payload["response_sha256"],
        "feature_as_of_utc": as_of.isoformat(),
        "quote_capture_verified": False,
        "market_anchor_available": False,
        "shadow_inference_executed": False,
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "evaluation_gate_open": False,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "paid_provider_requests": 0,
        "database_writes": 0,
        "production_artifact_changes": 0,
        "training_or_promotion": False,
    })
    return output
