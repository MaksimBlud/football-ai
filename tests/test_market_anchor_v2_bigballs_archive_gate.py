from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest
from unittest.mock import patch

import market_anchor_v2_bigballs_archive_gate as gate
from market_anchor_v2_bigballs_archive_gate import (
    ArchiveGateError,
    validate_private_prequote_archive,
)

ROOT = Path(__file__).resolve().parents[1]
RIGHTS = ROOT / "research" / "source_rights" / "bigballs_sports_data_20261124.json"
CANDIDATE = ROOT / "research" / "models" / "market_anchor_v2_serie_a_frozen_candidate.json"
CANDIDATE_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"


def _body(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _bundle():
    match = {
        "data": {
            "id": "source-match-1",
            "sport": "football",
            "league": "Serie A",
            "kickoff_utc": "2026-11-10T19:00:00Z",
            "status": "finished",
            "home": {"id": "team-home", "name": "Home"},
            "away": {"id": "team-away", "name": "Away"},
            "score": {"home": 2, "away": 1},
        }
    }
    statistics = {
        "data": {
            "home": {
                "team_id": "team-home",
                "stats_as_of": "2026-11-10T20:04:00Z",
                "corner_kicks": 5,
                "yellow_cards": 2,
                "red_cards": 0,
            },
            "away": {
                "team_id": "team-away",
                "stats_as_of": "2026-11-10T20:04:30Z",
                "corner_kicks": 3,
                "yellow_cards": 1,
                "red_cards": 0,
            },
        },
        "meta": {"available": True},
    }
    match_body = _body(match)
    statistics_body = _body(statistics)
    archive = {
        "provider": "Big Balls Sports Data",
        "provider_plan": "free",
        "source_match_id": "source-match-1",
        "target_match_id": "target-match-1",
        "match_endpoint": "/v1/matches/source-match-1",
        "statistics_endpoint": "/v1/matches/source-match-1/statistics",
        "match_received_at_utc": "2026-11-10T20:00:00Z",
        "statistics_received_at_utc": "2026-11-10T20:05:00Z",
        "archive_created_at_utc": "2026-11-10T20:06:00Z",
        "match_body_sha256": hashlib.sha256(match_body).hexdigest(),
        "statistics_body_sha256": hashlib.sha256(statistics_body).hexdigest(),
        "candidate_sha256": CANDIDATE_SHA,
        "storage_visibility": "private",
        "public_raw_artifact_uploaded": False,
        "paid_provider_calls": 0,
        "paid_odds_used": False,
    }
    rights = {
        "provider": "Big Balls Sports Data",
        "decision": "APPROVED",
        "integration_allowed": True,
        "automated_capture_authorized": True,
        "frozen_inference_authorized": True,
        "provider_terms": {
            "api_response_storage_permitted": True,
            "internal_model_use_permitted": True,
            "internal_training_evaluation_backtesting_permitted": True,
            "raw_feed_resale_or_redistribution_permitted": False,
            "upstream_provider_identity_and_field_level_rights_independently_verified": True,
            "upstream_field_level_rights_independently_verified": True,
            "upstream_sublicensing_authority_independently_verified": True,
        },
    }
    return rights, archive, match_body, statistics_body, match, statistics


def _approved_upstream_rights_recheck():
    return {
        "provider": "Big Balls Sports Data",
        "decision": "APPROVED",
        "bigballs": {
            "terms": {
                "private_storage": True,
                "internal_model_training_evaluation_backtesting": True,
                "derived_outputs_permitted": True,
                "raw_feed_redistribution": False,
            },
        },
        "upstream": {
            "provider": "Football-Data.org API",
            "licence_notice_source_mapping_field_level": True,
            "bigballs_field_level_sublicense_independently_verified": True,
        },
    }


def _approved_latest_official_recheck():
    return {
        "provider": "Big Balls Sports Data",
        "decision": "APPROVED",
        "provider_terms": {
            "private_response_storage_permitted": True,
            "internal_model_training_evaluation_backtesting_permitted": True,
            "raw_feed_resale_or_republication_permitted": False,
        },
        "upstream_rights": {
            "per_field_upstream_mapping_published": True,
            "field_level_rights_independently_verified": True,
            "provider_sublicensing_authority_independently_verified": True,
        },
    }


def _validate(bundle=None, **overrides):
    rights, archive, match_body, statistics_body, _, _ = bundle or _bundle()
    args = {
        "archive_manifest": archive,
        "match_body": match_body,
        "statistics_body": statistics_body,
        "quote_match_id": "target-match-1",
        "quote_snapshot_time_utc": "2026-11-11T08:00:00Z",
        "quote_created_at_utc": "2026-11-11T08:00:01Z",
        "target_kickoff_utc": "2026-11-11T18:00:00Z",
        "expected_candidate_sha256": CANDIDATE_SHA,
    }
    args.update(overrides)
    with patch.object(gate, "_load_verified_rights_manifest", return_value=rights), \
         patch.object(gate, "_load_verified_upstream_rights_recheck", return_value=_approved_upstream_rights_recheck()), \
         patch.object(gate, "_load_verified_latest_official_recheck", return_value=_approved_latest_official_recheck()):
        return validate_private_prequote_archive(**args)


def test_valid_synthetic_private_bundle_passes_and_performs_no_inference():
    result = _validate()
    assert result["status"] == "VERIFIED_PRIVATE_PREQUOTE_LAGGED_SOURCE"
    assert result["candidate_sha256"] == CANDIDATE_SHA
    assert result["missing_stat_fields"] == []
    assert result["stats_as_of_utc_by_side"] == {
        "home": "2026-11-10T20:04:00+00:00",
        "away": "2026-11-10T20:04:30+00:00",
    }
    assert result["provider_stats_as_of_before_quote"] is True
    assert result["provider_stats_as_of_is_last_written_not_first_observed"] is True
    assert result["upstream_first_observation_proven"] is False
    assert result["feature_values_imputed"] is False
    assert result["feature_calculation_performed"] is False
    assert result["model_inference_performed"] is False
    assert result["supabase_write_performed"] is False
    assert result["public_raw_artifact_uploaded"] is False
    assert result["no_bet"] is True


def test_current_provider_manifest_still_denies_integration():
    rights = gate._load_verified_rights_manifest()
    assert rights["decision"] == "HOLD_NO_INTEGRATION"
    _, archive, match_body, statistics_body, *_ = _bundle()
    with pytest.raises(ArchiveGateError, match="provider rights decision is not APPROVED"):
        validate_private_prequote_archive(
            archive_manifest=archive,
            match_body=match_body,
            statistics_body=statistics_body,
            quote_match_id="target-match-1",
            quote_snapshot_time_utc="2026-11-11T08:00:00Z",
            quote_created_at_utc="2026-11-11T08:00:01Z",
            target_kickoff_utc="2026-11-11T18:00:00Z",
            expected_candidate_sha256=CANDIDATE_SHA,
        )


def test_canonical_rights_manifest_git_blob_sha_mismatch_fails_closed(tmp_path, monkeypatch):
    copied = tmp_path / "rights.json"
    copied.write_bytes(RIGHTS.read_bytes())
    monkeypatch.setattr(gate, "RIGHTS_MANIFEST_PATH", copied)
    monkeypatch.setattr(gate, "RIGHTS_MANIFEST_GIT_BLOB_SHA1", "0" * 40)
    with pytest.raises(ArchiveGateError, match="Git blob SHA-1 mismatch"):
        gate._load_verified_rights_manifest()


def test_frozen_candidate_file_matches_the_archive_contract():
    candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
    assert candidate["experiment_id"] == "MARKET_ANCHOR_1X2_V2"
    assert candidate["artifact_sha256"] == CANDIDATE_SHA
    assert len(candidate["features"]) == 19
    assert len(candidate["weights"]) == 20
    assert all(len(row) == 2 for row in candidate["weights"])
    assert candidate["active_lambda"] == 0
    assert candidate["shadow_residual_lambda"] == 1


def test_sha_mismatch_is_rejected():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["match_body_sha256"] = "0" * 64
    with pytest.raises(ArchiveGateError, match="match body SHA-256 mismatch"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_receipt_after_quote_is_rejected():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["statistics_received_at_utc"] = "2026-11-11T08:00:00Z"
    archive["archive_created_at_utc"] = "2026-11-11T08:00:00Z"
    with pytest.raises(ArchiveGateError, match="source receipt times must strictly precede"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_archive_created_after_quote_is_rejected():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["archive_created_at_utc"] = "2026-11-11T08:00:00Z"
    with pytest.raises(ArchiveGateError, match="private source archive must strictly precede"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_quote_must_be_saved_before_target_kickoff():
    with pytest.raises(ArchiveGateError, match="quote chronology"):
        _validate(quote_snapshot_time_utc="2026-11-11T18:00:00Z")


def test_quote_created_at_must_be_after_snapshot_and_before_kickoff():
    with pytest.raises(ArchiveGateError, match="snapshot <= created_at < target kickoff"):
        _validate(quote_created_at_utc="2026-11-11T07:59:59Z")
    with pytest.raises(ArchiveGateError, match="snapshot <= created_at < target kickoff"):
        _validate(quote_created_at_utc="2026-11-11T18:00:00Z")


def test_source_match_must_be_finished_and_have_final_scores():
    rights, archive, match_body, statistics_body, match, _ = _bundle()
    match["data"]["status"] = "live"
    match_body = _body(match)
    archive["match_body_sha256"] = hashlib.sha256(match_body).hexdigest()
    with pytest.raises(ArchiveGateError, match="source match must be finished"):
        _validate((rights, archive, match_body, statistics_body, None, None))

    rights, archive, match_body, statistics_body, match, _ = _bundle()
    match["data"]["score"] = None
    match_body = _body(match)
    archive["match_body_sha256"] = hashlib.sha256(match_body).hexdigest()
    with pytest.raises(ArchiveGateError, match="both final scores"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_statistics_unavailable_is_rejected():
    rights, archive, match_body, statistics_body, _, statistics = _bundle()
    statistics["meta"]["available"] = False
    statistics_body = _body(statistics)
    archive["statistics_body_sha256"] = hashlib.sha256(statistics_body).hexdigest()
    with pytest.raises(ArchiveGateError, match="statistics are unavailable"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_team_identity_mismatch_is_rejected():
    rights, archive, match_body, statistics_body, _, statistics = _bundle()
    statistics["data"]["home"]["team_id"] = "wrong-team"
    statistics_body = _body(statistics)
    archive["statistics_body_sha256"] = hashlib.sha256(statistics_body).hexdigest()
    with pytest.raises(ArchiveGateError, match="team IDs do not match"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_missing_stat_fields_remain_missing_and_are_never_zero_filled():
    rights, archive, match_body, statistics_body, _, statistics = _bundle()
    del statistics["data"]["home"]["corner_kicks"]
    statistics["data"]["away"]["red_cards"] = None
    statistics_body = _body(statistics)
    archive["statistics_body_sha256"] = hashlib.sha256(statistics_body).hexdigest()
    result = _validate((rights, archive, match_body, statistics_body, None, None))
    assert result["missing_stat_fields"] == ["home.corner_kicks", "away.red_cards"]
    assert result["feature_values_imputed"] is False


def test_private_storage_and_no_public_raw_artifact_are_mandatory():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["storage_visibility"] = "public"
    with pytest.raises(ArchiveGateError, match="raw source storage must be private"):
        _validate((rights, archive, match_body, statistics_body, None, None))

    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["public_raw_artifact_uploaded"] = True
    with pytest.raises(ArchiveGateError, match="public raw-source artifact"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_paid_plan_or_paid_calls_are_rejected():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["provider_plan"] = "solo"
    with pytest.raises(ArchiveGateError, match="Free plan"):
        _validate((rights, archive, match_body, statistics_body, None, None))

    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["paid_provider_calls"] = 1
    with pytest.raises(ArchiveGateError, match="paid provider calls"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_wrong_candidate_and_same_source_target_match_are_rejected():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["candidate_sha256"] = "0" * 64
    with pytest.raises(ArchiveGateError, match="candidate SHA-256"):
        _validate((rights, archive, match_body, statistics_body, None, None))

    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["target_match_id"] = archive["source_match_id"]
    with pytest.raises(ArchiveGateError, match="must differ"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_naive_timestamps_are_rejected():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["match_received_at_utc"] = "2026-11-10T20:00:00"
    with pytest.raises(ArchiveGateError, match="offset-aware UTC timestamp"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_receipt_must_follow_the_source_match_kickoff():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["match_received_at_utc"] = "2026-11-10T18:59:59Z"
    with pytest.raises(ArchiveGateError, match="source receipts must follow"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_statistics_receipt_must_follow_finished_match_observation():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["statistics_received_at_utc"] = "2026-11-10T19:59:59Z"
    with pytest.raises(
        ArchiveGateError,
        match="statistics receipt must follow the finished-match observation",
    ):
        _validate((rights, archive, match_body, statistics_body, None, None))

    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["statistics_received_at_utc"] = archive["match_received_at_utc"]
    with pytest.raises(
        ArchiveGateError,
        match="statistics receipt must follow the finished-match observation",
    ):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_non_serie_a_and_wrong_source_endpoint_are_rejected():
    rights, archive, match_body, statistics_body, match, _ = _bundle()
    match["data"]["league"] = "Premier League"
    match_body = _body(match)
    archive["match_body_sha256"] = hashlib.sha256(match_body).hexdigest()
    with pytest.raises(ArchiveGateError, match="Serie A"):
        _validate((rights, archive, match_body, statistics_body, None, None))

    rights, archive, match_body, statistics_body, *_ = _bundle()
    archive["statistics_endpoint"] = "/v1/matches/source-match-1/odds"
    with pytest.raises(ArchiveGateError, match="unexpected statistics endpoint"):
        _validate((rights, archive, match_body, statistics_body, None, None))


def test_quote_fixture_identity_must_match_the_target_match():
    with pytest.raises(ArchiveGateError, match="quote match ID does not match"):
        _validate(quote_match_id="different-target")


def test_provider_rights_manifest_must_name_big_balls():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    rights["provider"] = "Another Provider"
    with pytest.raises(ArchiveGateError, match="does not match Big Balls"):
        _validate((rights, archive, match_body, statistics_body, None, None))



def test_provider_stats_as_of_must_be_aware_post_match_before_receipt_and_quote():
    def validate_with(value=None, *, remove=False):
        rights, archive, match_body, statistics_body, _, statistics = _bundle()
        if remove:
            del statistics["data"]["home"]["stats_as_of"]
        else:
            statistics["data"]["home"]["stats_as_of"] = value
        statistics_body = _body(statistics)
        archive["statistics_body_sha256"] = hashlib.sha256(statistics_body).hexdigest()
        return _validate((rights, archive, match_body, statistics_body, None, None))

    with pytest.raises(ArchiveGateError, match="offset-aware UTC timestamp"):
        validate_with(remove=True)
    with pytest.raises(ArchiveGateError, match="offset-aware UTC timestamp"):
        validate_with("2026-11-10T20:04:00")
    with pytest.raises(ArchiveGateError, match="must follow source kickoff"):
        validate_with("2026-11-10T18:59:59Z")
    with pytest.raises(ArchiveGateError, match="later than local statistics receipt"):
        validate_with("2026-11-10T20:05:01Z")



def test_latest_upstream_rights_recheck_blocks_even_if_primary_manifest_is_approved():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    with patch.object(gate, "_load_verified_rights_manifest", return_value=rights):
        with pytest.raises(ArchiveGateError, match="upstream rights recheck decision is not APPROVED"):
            validate_private_prequote_archive(
                archive_manifest=archive,
                match_body=match_body,
                statistics_body=statistics_body,
                quote_match_id="target-match-1",
                quote_snapshot_time_utc="2026-11-11T08:00:00Z",
                quote_created_at_utc="2026-11-11T08:00:01Z",
                target_kickoff_utc="2026-11-11T18:00:00Z",
                expected_candidate_sha256=CANDIDATE_SHA,
            )


def test_upstream_field_level_sublicense_must_be_verified_even_after_decision_approval():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    recheck = _approved_upstream_rights_recheck()
    recheck["upstream"]["bigballs_field_level_sublicense_independently_verified"] = False
    with patch.object(gate, "_load_verified_rights_manifest", return_value=rights), \
         patch.object(gate, "_load_verified_upstream_rights_recheck", return_value=recheck):
        with pytest.raises(ArchiveGateError, match="source mapping and sublicensing are not independently verified"):
            validate_private_prequote_archive(
                archive_manifest=archive,
                match_body=match_body,
                statistics_body=statistics_body,
                quote_match_id="target-match-1",
                quote_snapshot_time_utc="2026-11-11T08:00:00Z",
                quote_created_at_utc="2026-11-11T08:00:01Z",
                target_kickoff_utc="2026-11-11T18:00:00Z",
                expected_candidate_sha256=CANDIDATE_SHA,
            )



def test_latest_official_recheck_blocks_even_if_older_rechecks_are_approved():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    with patch.object(gate, "_load_verified_rights_manifest", return_value=rights), \
         patch.object(gate, "_load_verified_upstream_rights_recheck", return_value=_approved_upstream_rights_recheck()):
        with pytest.raises(ArchiveGateError, match="latest official recheck decision is not APPROVED"):
            validate_private_prequote_archive(
                archive_manifest=archive,
                match_body=match_body,
                statistics_body=statistics_body,
                quote_match_id="target-match-1",
                quote_snapshot_time_utc="2026-11-11T08:00:00Z",
                quote_created_at_utc="2026-11-11T08:00:01Z",
                target_kickoff_utc="2026-11-11T18:00:00Z",
                expected_candidate_sha256=CANDIDATE_SHA,
            )


def test_latest_official_recheck_requires_current_upstream_mapping_and_sublicense():
    rights, archive, match_body, statistics_body, *_ = _bundle()
    latest = _approved_latest_official_recheck()
    latest["upstream_rights"]["per_field_upstream_mapping_published"] = False
    with patch.object(gate, "_load_verified_rights_manifest", return_value=rights), \
         patch.object(gate, "_load_verified_upstream_rights_recheck", return_value=_approved_upstream_rights_recheck()), \
         patch.object(gate, "_load_verified_latest_official_recheck", return_value=latest):
        with pytest.raises(ArchiveGateError, match="latest official per-field upstream mapping is not published"):
            validate_private_prequote_archive(
                archive_manifest=archive,
                match_body=match_body,
                statistics_body=statistics_body,
                quote_match_id="target-match-1",
                quote_snapshot_time_utc="2026-11-11T08:00:00Z",
                quote_created_at_utc="2026-11-11T08:00:01Z",
                target_kickoff_utc="2026-11-11T18:00:00Z",
                expected_candidate_sha256=CANDIDATE_SHA,
            )


def test_latest_official_recheck_git_blob_sha_mismatch_fails_closed(tmp_path, monkeypatch):
    copied = tmp_path / "latest-official-recheck.json"
    copied.write_bytes(gate.LATEST_OFFICIAL_RECHECK_PATH.read_bytes())
    monkeypatch.setattr(gate, "LATEST_OFFICIAL_RECHECK_PATH", copied)
    monkeypatch.setattr(gate, "LATEST_OFFICIAL_RECHECK_GIT_BLOB_SHA1", "0" * 40)
    with pytest.raises(ArchiveGateError, match="latest official provider recheck Git blob SHA-1 mismatch"):
        gate._load_verified_latest_official_recheck()


def test_upstream_rights_recheck_git_blob_sha_mismatch_fails_closed(tmp_path, monkeypatch):
    copied = tmp_path / "upstream-rights.json"
    copied.write_bytes(gate.UPSTREAM_RIGHTS_RECHECK_PATH.read_bytes())
    monkeypatch.setattr(gate, "UPSTREAM_RIGHTS_RECHECK_PATH", copied)
    monkeypatch.setattr(gate, "UPSTREAM_RIGHTS_RECHECK_GIT_BLOB_SHA1", "0" * 40)
    with pytest.raises(ArchiveGateError, match="upstream-rights recheck Git blob SHA-1 mismatch"):
        gate._load_verified_upstream_rights_recheck()
