"""Outcome-blind frozen V2 feature manifest from a SHA-verified private StrikerAPI history bundle.

This bridge computes only the original 19 pre-match inputs. It does not fetch,
read target outcomes, access a market quote, run inference, write to a database,
or publish a forecast. Unverified provider card fields remain missing so the
original frozen imputer, not invented zeros, handles the four card features.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from serie_a_v2_strikerapi_asof_card_adapter import (
    UNVERIFIED_CARD_FEATURES,
    build_manifest_with_unverified_card_stats_omitted,
)
from serie_a_v2_strikerapi_history_adapter import build_strikerapi_history_frame
from serie_a_v2_strikerapi_private_capture import (
    MAX_VALIDATED_PROJECTION_BYTES,
    _canonical_json,
    _read_private_bundle_file,
    verify_private_capture_bundle,
)
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA

CARD_FEATURES = frozenset(UNVERIFIED_CARD_FEATURES)
CARD_STATUS = "BLOCKED_UNVERIFIED_CARD_SEMANTICS"
OUTCOME_OR_MARKET_KEY_PARTS = (
    "score", "result", "outcome", "odds", "price", "probability",
    "goals", "corners", "card",
)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class StrikerApiFrozenFeatureManifestError(ValueError):
    """Raised when a private source bundle cannot safely feed frozen V2 features."""


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise StrikerApiFrozenFeatureManifestError(f"{label} must be an object")
    return value


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise StrikerApiFrozenFeatureManifestError(
            f"{label} must be a non-empty string or integer id"
        )
    result = str(value).strip()
    if not result:
        raise StrikerApiFrozenFeatureManifestError(
            f"{label} must be a non-empty string or integer id"
        )
    return result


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
            raise StrikerApiFrozenFeatureManifestError(
                f"{label} must be ISO-8601"
            ) from exc
    else:
        raise StrikerApiFrozenFeatureManifestError(
            f"{label} must be an aware ISO-8601 timestamp"
        )
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise StrikerApiFrozenFeatureManifestError(
            f"{label} must include an explicit timezone"
        )
    return parsed.astimezone(timezone.utc)


def _sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or SHA256_RE.fullmatch(value) is None:
        raise StrikerApiFrozenFeatureManifestError(
            f"{label} must be a lowercase SHA-256 digest"
        )
    return value


def _validate_fixture(value: Mapping[str, Any], *, as_of: datetime) -> dict[str, Any]:
    fixture = _mapping(value, "scheduled_fixture")
    for key in fixture:
        lowered = str(key).casefold()
        if any(part in lowered for part in OUTCOME_OR_MARKET_KEY_PARTS):
            raise StrikerApiFrozenFeatureManifestError(
                "scheduled fixture must be outcome-blind and contain no market fields"
            )
    status = fixture.get("status")
    if status is not None and str(status).strip().casefold() not in {
        "scheduled", "not started"
    }:
        raise StrikerApiFrozenFeatureManifestError(
            "scheduled fixture status is not pre-match"
        )

    game_id = _text(fixture.get("game_id"), "scheduled_fixture.game_id")
    home_id = _text(fixture.get("home_team_id"), "scheduled_fixture.home_team_id")
    away_id = _text(fixture.get("away_team_id"), "scheduled_fixture.away_team_id")
    home_name = _text(fixture.get("home_team_name"), "scheduled_fixture.home_team_name")
    away_name = _text(fixture.get("away_team_name"), "scheduled_fixture.away_team_name")
    kickoff = _utc(fixture.get("kickoff_utc"), "scheduled_fixture.kickoff_utc")
    if home_id == away_id or home_name.casefold() == away_name.casefold():
        raise StrikerApiFrozenFeatureManifestError(
            "scheduled fixture home/away identity is ambiguous"
        )
    if not as_of < kickoff:
        raise StrikerApiFrozenFeatureManifestError(
            "feature as-of time must be strictly before kickoff"
        )
    return {
        "game_id": game_id,
        "home_team_id": home_id,
        "away_team_id": away_id,
        "home_team_name": home_name,
        "away_team_name": away_name,
        "kickoff_utc": kickoff,
    }


def _validate_source_receipt(
    receipt_value: Any,
    *,
    feature_as_of: datetime,
    target_fixture: Mapping[str, Any],
) -> None:
    receipt = _mapping(receipt_value, "source_receipt")
    if receipt.get("provider") != "StrikerAPI" or receipt.get("request_league") != "seriea":
        raise StrikerApiFrozenFeatureManifestError(
            "source receipt is not a Serie A StrikerAPI capture"
        )
    for field in (
        "source_before_quote",
        "target_quote_is_pre_match",
        "provider_updated_before_capture",
    ):
        if receipt.get(field) is not True:
            raise StrikerApiFrozenFeatureManifestError(
                f"source receipt lacks {field}=true"
            )
    if receipt.get("card_fields_used") is not False:
        raise StrikerApiFrozenFeatureManifestError(
            "unverified provider card fields must not be used"
        )
    if _utc(receipt.get("quote_time_utc"), "source_receipt.quote_time_utc") != feature_as_of:
        raise StrikerApiFrozenFeatureManifestError(
            "source receipt belongs to a different feature as-of time"
        )
    if _utc(
        receipt.get("target_kickoff_utc"),
        "source_receipt.target_kickoff_utc",
    ) != target_fixture["kickoff_utc"]:
        raise StrikerApiFrozenFeatureManifestError(
            "source receipt belongs to a different target kickoff"
        )
    target_identity = {
        "target_game_id": target_fixture["game_id"],
        "target_home_team_id": target_fixture["home_team_id"],
        "target_away_team_id": target_fixture["away_team_id"],
    }
    for field, expected in target_identity.items():
        if _text(receipt.get(field), f"source_receipt.{field}") != expected:
            raise StrikerApiFrozenFeatureManifestError(
                f"source receipt {field} differs from the scheduled target fixture"
            )

    compatibility = _mapping(
        receipt.get("v2_feature_compatibility"),
        "source_receipt.v2_feature_compatibility",
    )
    blocked = compatibility.get("blocked_feature_names")
    if (
        compatibility.get("eligible_for_frozen_19_feature_builder") is not False
        or compatibility.get("status") != CARD_STATUS
        or not isinstance(blocked, list)
        or len(blocked) != len(CARD_FEATURES)
        or set(blocked) != CARD_FEATURES
    ):
        raise StrikerApiFrozenFeatureManifestError(
            "source receipt must identify exactly the four unverified card-derived frozen features"
        )


def build_strikerapi_frozen_feature_manifest_from_private_bundle(
    source_bundle_path: str | Path,
    *,
    scheduled_fixture: Mapping[str, Any],
    feature_as_of_utc: datetime | str,
) -> dict[str, Any]:
    """Re-verify a private source bundle and build one original 19-feature manifest.

    The supplied schedule projection is identity/time input only; this function
    does not authenticate a server-time schedule witness. The planned feature
    as-of time is not evidence that a market quote was captured.
    """
    as_of = _utc(feature_as_of_utc, "feature_as_of_utc")
    fixture = _validate_fixture(scheduled_fixture, as_of=as_of)

    digests = _mapping(
        verify_private_capture_bundle(source_bundle_path),
        "private capture verifier result",
    )
    manifest_sha = _sha(digests.get("manifest_sha256"), "manifest_sha256")
    request_sha = _sha(digests.get("request_body_sha256"), "request_body_sha256")
    response_sha = _sha(digests.get("response_body_sha256"), "response_body_sha256")
    validated_sha = _sha(
        digests.get("validated_projection_sha256"),
        "validated_projection_sha256",
    )

    bundle = Path(source_bundle_path).expanduser().resolve()
    validated_bytes = _read_private_bundle_file(
        bundle,
        "validated.json",
        MAX_VALIDATED_PROJECTION_BYTES,
    )
    if hashlib.sha256(validated_bytes).hexdigest() != validated_sha:
        raise StrikerApiFrozenFeatureManifestError(
            "validated projection changed after private bundle verification"
        )
    try:
        validated = json.loads(validated_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StrikerApiFrozenFeatureManifestError(
            "validated projection is not UTF-8 JSON"
        ) from exc
    if not isinstance(validated, dict) or _canonical_json(validated) != validated_bytes:
        raise StrikerApiFrozenFeatureManifestError(
            "validated projection is not canonical JSON"
        )

    matches = validated.get("matches")
    if not isinstance(matches, Mapping) or not matches:
        raise StrikerApiFrozenFeatureManifestError(
            "validated source bundle has no historical matches"
        )

    team_names_by_id: dict[str, str] = {}
    for snapshot_value in matches.values():
        snapshot = _mapping(snapshot_value, "validated match")
        _validate_source_receipt(
            snapshot.get("source_receipt"),
            feature_as_of=as_of,
            target_fixture=fixture,
        )
        match = _mapping(snapshot.get("match"), "validated match.match")
        home_id = _text(match.get("home_team_id"), "match.home_team_id")
        away_id = _text(match.get("away_team_id"), "match.away_team_id")
        home_name = _text(match.get("home_team_name"), "match.home_team_name")
        away_name = _text(match.get("away_team_name"), "match.away_team_name")
        team_names_by_id.setdefault(home_id, home_name)
        team_names_by_id.setdefault(away_id, away_name)

    history = build_strikerapi_history_frame(
        validated,
        team_names_by_id=team_names_by_id,
        quote_time_utc=as_of,
        target_kickoff_utc=fixture["kickoff_utc"],
    )
    history_game_ids = {str(value).strip() for value in history["_v2_game_id"].tolist()}
    if fixture["game_id"] in history_game_ids:
        raise StrikerApiFrozenFeatureManifestError(
            "target fixture ID cannot appear in historical source rows"
        )
    feature_time_row = {
        "event_id": fixture["game_id"],
        "league": "SERIE_A",
        "home_team": fixture["home_team_name"],
        "away_team": fixture["away_team_name"],
        "commence_time_utc": fixture["kickoff_utc"].isoformat(),
        "snapshot_time_utc": as_of.isoformat(),
    }
    report = build_manifest_with_unverified_card_stats_omitted(
        history,
        [feature_time_row],
    )
    feature_manifest = report["feature_manifests"][0]
    features = feature_manifest.get("features")
    if report.get("candidate_sha256") != FROZEN_SHA or report.get("feature_count") != 19:
        raise StrikerApiFrozenFeatureManifestError(
            "original frozen V2 candidate/feature contract drifted"
        )
    if not isinstance(features, Mapping) or len(features) != 19:
        raise StrikerApiFrozenFeatureManifestError(
            "feature manifest does not contain exactly 19 frozen inputs"
        )
    if any(features.get(name) is not None for name in CARD_FEATURES):
        raise StrikerApiFrozenFeatureManifestError(
            "unverified card-derived features must remain missing"
        )
    if (
        feature_manifest.get("observed_frozen_feature_count", 0)
        + feature_manifest.get("median_imputed_frozen_feature_count", 0)
        != 19
    ):
        raise StrikerApiFrozenFeatureManifestError(
            "feature observation/imputation counts do not sum to 19"
        )

    return {
        "schema_version": "SERIE_A_V2_STRIKERAPI_PRIVATE_FEATURE_MANIFEST_V1",
        "candidate_sha256": FROZEN_SHA,
        "feature_as_of_utc": as_of.isoformat(),
        "target_kickoff_utc": fixture["kickoff_utc"].isoformat(),
        "target_event_id": fixture["game_id"],
        "target_home_team": fixture["home_team_name"],
        "target_away_team": fixture["away_team_name"],
        "historical_match_rows": len(history),
        "feature_count": 19,
        "feature_manifest": feature_manifest,
        "card_stats_policy": report["card_stats_policy"],
        "source_bundle_manifest_sha256": manifest_sha,
        "source_request_sha256": request_sha,
        "source_response_sha256": response_sha,
        "validated_projection_sha256": validated_sha,
        "source_bundle_verified": True,
        "source_before_quote_verified": True,
        "source_target_fixture_identity_verified": True,
        "schedule_witness_authenticated": False,
        "fixture_identity_authenticated": False,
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
    }
