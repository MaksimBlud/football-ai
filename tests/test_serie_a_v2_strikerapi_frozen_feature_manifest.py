from __future__ import annotations

from datetime import datetime, timezone, timedelta
import hashlib
from pathlib import Path
from unittest.mock import patch

import pytest

import serie_a_v2_strikerapi_frozen_feature_manifest as bridge
from serie_a_v2_frozen_shadow_preview import shadow_preview
from serie_a_v2_strikerapi_private_capture import _canonical_json

AS_OF = "2026-12-02T11:00:00Z"
KICKOFF = "2026-12-02T12:00:00Z"
CAPTURED = "2026-12-02T10:00:00Z"
UPDATED = "2026-12-02T09:00:00Z"
CARD_FEATURES = {
    "diff_yellow_5",
    "diff_yellow_10",
    "diff_red_5",
    "diff_red_10",
}
FIXTURE = {
    "game_id": "target-game",
    "status": "scheduled",
    "home_team_id": "A",
    "away_team_id": "B",
    "home_team_name": "Atalanta",
    "away_team_name": "Roma",
    "kickoff_utc": KICKOFF,
}


def _snapshot(index: int, *, card_noise: int = 0) -> dict:
    match_day = 10 + index
    match_date = f"2026-11-{match_day:02d}"
    team_id = "A" if index % 2 == 0 else "B"
    team_name = "Atalanta" if team_id == "A" else "Roma"
    opponent_id = f"O{index}"
    opponent_name = f"Opponent {index}"
    if index % 2 == 0:
        home_id, away_id = team_id, opponent_id
        home_name, away_name = team_name, opponent_name
    else:
        home_id, away_id = opponent_id, team_id
        home_name, away_name = opponent_name, team_name
    game_id = f"history-{index}"
    return {
        "source_receipt": {
            "provider": "StrikerAPI",
            "request_league": "seriea",
            "game_id": game_id,
            "target_game_id": "target-game",
            "target_home_team_id": "A",
            "target_away_team_id": "B",
            "raw_response_sha256": hashlib.sha256(game_id.encode()).hexdigest(),
            "provider_updated_at_utc": UPDATED,
            "captured_at_utc": CAPTURED,
            "quote_time_utc": AS_OF,
            "target_kickoff_utc": KICKOFF,
            "target_quote_is_pre_match": True,
            "source_before_quote": True,
            "provider_updated_before_capture": True,
            "unverified_card_fields_ignored": ["yellow_cards", "red_cards"],
            "card_fields_used": False,
            "v2_feature_compatibility": {
                "eligible_for_frozen_19_feature_builder": False,
                "status": "BLOCKED_UNVERIFIED_CARD_SEMANTICS",
                "blocked_feature_names": sorted(CARD_FEATURES),
            },
        },
        "match": {
            "game_id": game_id,
            "date": match_date,
            "starts_at_utc": f"{match_date}T15:00:00Z",
            "stage": "Regular Season",
            "competition": "Italian Serie A",
            "home_team_id": home_id,
            "away_team_id": away_id,
            "home_team_name": home_name,
            "away_team_name": away_name,
        },
        "team_stats": {
            "home": {
                "team_id": home_id,
                "goals": index % 3,
                "corners": 4 + index % 4,
                "yellow_cards": card_noise + 90 + index,
                "red_cards": card_noise + 80 + index,
            },
            "away": {
                "team_id": away_id,
                "goals": (index + 1) % 3,
                "corners": 2 + index % 3,
                "yellow_cards": card_noise + 70 + index,
                "red_cards": card_noise + 60 + index,
            },
        },
    }


def _validated(*, card_noise: int = 0) -> dict:
    return {"matches": {f"history-{i}": _snapshot(i, card_noise=card_noise) for i in range(10)}}


def _bundle(tmp_path, validated: dict):
    bundle = tmp_path / "private-source"
    bundle.mkdir(mode=0o700)
    validated_bytes = _canonical_json(validated)
    path = bundle / "validated.json"
    path.write_bytes(validated_bytes)
    path.chmod(0o600)
    bundle.chmod(0o700)
    digests = {
        "manifest_sha256": "b" * 64,
        "request_body_sha256": "c" * 64,
        "response_body_sha256": "d" * 64,
        "validated_projection_sha256": hashlib.sha256(validated_bytes).hexdigest(),
    }
    return bundle, digests


def _build(tmp_path, validated=None, *, fixture=None, as_of=AS_OF, digest_override=None):
    bundle, digests = _bundle(tmp_path, validated or _validated())
    if digest_override is not None:
        digests["validated_projection_sha256"] = digest_override
    return bundle, digests, fixture or dict(FIXTURE), as_of


def test_private_bundle_builds_exact_original_19_feature_manifest_and_frozen_imputation(tmp_path):
    bundle, digests, fixture, as_of = _build(tmp_path, _validated())
    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests) as verify:
        result = bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
            bundle,
            scheduled_fixture=fixture,
            feature_as_of_utc=as_of,
        )
    verify.assert_called_once_with(bundle)

    assert result["candidate_sha256"] == "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    assert result["feature_count"] == 19
    assert result["historical_match_rows"] == 10
    assert result["source_bundle_verified"] is True
    assert result["source_before_quote_verified"] is True
    assert result["source_target_fixture_identity_verified"] is True
    assert result["card_stats_policy"] == "IGNORE_UNVERIFIED_CARD_FIELDS_AND_USE_ORIGINAL_FROZEN_MEDIANS"
    feature = result["feature_manifest"]
    assert feature["observed_frozen_feature_count"] == 15
    assert feature["median_imputed_frozen_feature_count"] == 4
    assert set(name for name, value in feature["features"].items() if value is None) == CARD_FEATURES
    assert result["schedule_witness_authenticated"] is False
    assert result["fixture_identity_authenticated"] is False
    assert result["quote_capture_verified"] is False
    assert result["market_anchor_available"] is False
    assert result["shadow_inference_executed"] is False
    assert result["target_outcomes_read"] is False
    assert result["target_outcomes_scored"] is False
    assert result["evaluation_gate_open"] is False
    assert result["eligible_for_frozen_prospective_cohort"] is False
    assert result["eligible_for_product_publication"] is False
    assert result["no_bet"] is True

    # Synthetic-only downstream regression: the original frozen imputer fills
    # the four missing card features, while active_lambda=0 remains the market.
    market = {
        "event_id": "target-game",
        "league": "SERIE_A",
        "home_team": "Atalanta",
        "away_team": "Roma",
        "commence_time_utc": KICKOFF,
        "snapshot_time_utc": AS_OF,
        "home_odds": 2.1,
        "draw_odds": 3.4,
        "away_odds": 4.0,
    }
    preview = shadow_preview(
        [market],
        [feature],
        as_of_utc=datetime.fromisoformat(AS_OF.replace("Z", "+00:00")) + timedelta(minutes=1),
    )
    assert preview["scored"] == 1
    row = preview["previews"][0]
    assert row["observed_frozen_feature_count"] == 15
    assert row["median_imputed_frozen_feature_count"] == 4
    assert set(row["median_imputed_feature_names"]) == CARD_FEATURES
    assert row["active_market_fallback_1x2"] == pytest.approx(row["market_1x2"])
    assert row["eligible_for_frozen_prospective_cohort"] is False
    assert row["eligible_for_product_publication"] is False
    assert row["no_bet"] is True


def test_validated_projection_is_rehashed_after_private_bundle_verification(tmp_path):
    bundle, digests, fixture, as_of = _build(
        tmp_path, _validated(), digest_override="e" * 64
    )
    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests):
        with pytest.raises(bridge.StrikerApiFrozenFeatureManifestError, match="changed after"):
            bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                bundle,
                scheduled_fixture=fixture,
                feature_as_of_utc=as_of,
            )


def test_schedule_projection_with_outcome_or_market_fields_is_rejected_before_source_read(tmp_path):
    bundle, digests, fixture, as_of = _build(tmp_path, _validated())
    fixture["home_score"] = None
    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests) as verify:
        with pytest.raises(bridge.StrikerApiFrozenFeatureManifestError, match="outcome-blind"):
            bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                bundle,
                scheduled_fixture=fixture,
                feature_as_of_utc=as_of,
            )
    verify.assert_not_called()


def test_source_receipt_must_keep_exact_four_card_features_blocked(tmp_path):
    validated = _validated()
    validated["matches"]["history-0"]["source_receipt"]["v2_feature_compatibility"]["blocked_feature_names"] = ["diff_yellow_5"]
    bundle, digests, fixture, as_of = _build(tmp_path, validated)
    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests):
        with pytest.raises(bridge.StrikerApiFrozenFeatureManifestError, match="exactly the four"):
            bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                bundle,
                scheduled_fixture=fixture,
                feature_as_of_utc=as_of,
            )


def test_feature_as_of_must_match_source_receipts_and_precede_kickoff(tmp_path):
    bundle, digests, fixture, _ = _build(tmp_path, _validated())
    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests):
        with pytest.raises(bridge.StrikerApiFrozenFeatureManifestError, match="different feature as-of"):
            bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                bundle,
                scheduled_fixture=fixture,
                feature_as_of_utc="2026-12-02T10:59:59Z",
            )
        with pytest.raises(bridge.StrikerApiFrozenFeatureManifestError, match="strictly before kickoff"):
            bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                bundle,
                scheduled_fixture=fixture,
                feature_as_of_utc=KICKOFF,
            )


def test_provider_card_values_cannot_change_original_features(tmp_path):
    first_root = tmp_path / "first"
    second_root = tmp_path / "second"
    first_root.mkdir()
    second_root.mkdir()
    first_bundle, first_digests, fixture, as_of = _build(
        first_root, _validated(card_noise=0)
    )
    second_bundle, second_digests, fixture, as_of = _build(
        second_root, _validated(card_noise=1000)
    )
    with patch.object(bridge, "verify_private_capture_bundle", return_value=first_digests):
        first = bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
            first_bundle, scheduled_fixture=fixture, feature_as_of_utc=as_of
        )
    with patch.object(bridge, "verify_private_capture_bundle", return_value=second_digests):
        second = bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
            second_bundle, scheduled_fixture=fixture, feature_as_of_utc=as_of
        )
    assert first["feature_manifest"]["features"] == second["feature_manifest"]["features"]


def test_target_fixture_id_cannot_be_reused_as_a_historical_match(tmp_path):
    validated = _validated()
    snapshot = validated["matches"].pop("history-0")
    snapshot["match"]["game_id"] = "target-game"
    snapshot["source_receipt"]["game_id"] = "target-game"
    validated["matches"]["target-game"] = snapshot
    bundle, digests = _bundle(tmp_path, validated)

    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests):
        with pytest.raises(
            bridge.StrikerApiFrozenFeatureManifestError,
            match="target fixture ID cannot appear in historical source rows",
        ):
            bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                bundle,
                scheduled_fixture=dict(FIXTURE),
                feature_as_of_utc=AS_OF,
            )


def test_source_before_quote_receipt_is_mandatory(tmp_path):
    validated = _validated()
    validated["matches"]["history-0"]["source_receipt"]["source_before_quote"] = False
    bundle, digests, fixture, as_of = _build(tmp_path, validated)
    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests):
        with pytest.raises(bridge.StrikerApiFrozenFeatureManifestError, match="source_before_quote"):
            bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                bundle,
                scheduled_fixture=fixture,
                feature_as_of_utc=as_of,
            )


def test_source_receipt_target_identity_must_match_scheduled_fixture(tmp_path):
    for field, value in (
        ("target_game_id", "other-game"),
        ("target_home_team_id", "OTHER-HOME"),
        ("target_away_team_id", "OTHER-AWAY"),
    ):
        validated = _validated()
        validated["matches"]["history-0"]["source_receipt"][field] = value
        root = tmp_path / field
        root.mkdir()
        bundle, digests = _bundle(root, validated)
        with patch.object(bridge, "verify_private_capture_bundle", return_value=digests):
            with pytest.raises(bridge.StrikerApiFrozenFeatureManifestError, match=field):
                bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
                    bundle, scheduled_fixture=dict(FIXTURE), feature_as_of_utc=AS_OF
                )


def test_same_source_bundle_receipt_binds_feature_builder_and_target_quote_client(tmp_path):
    import serie_a_v2_strikerapi_target_quote_capture as target_quote_capture

    bundle, digests, fixture, as_of = _build(tmp_path, _validated())
    with patch.object(bridge, "verify_private_capture_bundle", return_value=digests):
        manifest = bridge.build_strikerapi_frozen_feature_manifest_from_private_bundle(
            bundle, scheduled_fixture=fixture, feature_as_of_utc=as_of
        )
    with patch.object(target_quote_capture, "verify_private_capture_bundle", return_value=digests):
        receipt, quote_source_digests = target_quote_capture._load_verified_source_receipt(
            bundle, "history-0"
        )
    target_fixture = target_quote_capture._target_fixture_from_source(receipt)
    assert target_fixture == {
        "game_id": fixture["game_id"],
        "home_team_id": fixture["home_team_id"],
        "away_team_id": fixture["away_team_id"],
        "kickoff_utc": "2026-12-02T12:00:00+00:00",
    }
    assert manifest["target_event_id"] == target_fixture["game_id"]
    assert manifest["source_target_fixture_identity_verified"] is True
    assert quote_source_digests["manifest_sha256"] == digests["manifest_sha256"]
