"""Offline audit regressions for the Live Football API V2 source candidate."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE_PATH = ROOT / "research" / "source_rights" / "live_football_api_v2_candidate.json"
FROZEN_PATH = ROOT / "research" / "models" / "market_anchor_v2_serie_a_frozen_candidate.json"
EXPECTED_ARTIFACT_SHA256 = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
EXPECTED_FEATURES = [
    "diff_points_5",
    "diff_points_10",
    "diff_points_venue5",
    "diff_goals_for_5",
    "diff_goals_for_10",
    "diff_goals_against_5",
    "diff_goals_against_10",
    "diff_corners_for_5",
    "diff_corners_for_10",
    "diff_corners_against_5",
    "diff_corners_against_10",
    "diff_yellow_5",
    "diff_yellow_10",
    "diff_red_5",
    "diff_red_10",
    "diff_goals_for_venue5",
    "diff_goals_against_venue5",
    "diff_corners_for_venue5",
    "diff_corners_against_venue5",
]


def load_candidate():
    return json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))


def test_candidate_is_explicitly_held_without_any_live_access():
    candidate = load_candidate()
    assert candidate["decision"] == "HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED"
    assert candidate["source_capture_allowed"] is False
    assert candidate["frozen_inference_allowed"] is False
    assert candidate["ai_model_training_allowed"] is False
    assert candidate["account_created"] is False
    assert candidate["api_requests_performed"] is False
    assert candidate["paid_requests_performed"] is False
    assert candidate["supabase_writes"] == 0
    assert candidate["target_outcomes_read"] is False


def test_audit_maps_exactly_nineteen_frozen_features_without_changing_contract():
    candidate = load_candidate()
    mapping = candidate["feature_mapping"]
    assert mapping["results_points_and_goals"]["frozen_feature_count"] == 9
    assert mapping["corners_for_and_against"]["frozen_feature_count"] == 6
    assert mapping["yellow_and_red_cards"]["frozen_feature_count"] == 4
    assert sum(item["frozen_feature_count"] for item in mapping.values()) == 19

    frozen = json.loads(FROZEN_PATH.read_text(encoding="utf-8"))
    assert frozen["experiment_id"] == "MARKET_ANCHOR_1X2_V2"
    assert frozen["artifact_sha256"] == EXPECTED_ARTIFACT_SHA256
    assert frozen["features"] == EXPECTED_FEATURES
    assert len(frozen["weights"]) == 20
    assert all(len(row) == 2 for row in frozen["weights"])
    assert frozen["active_lambda"] == 0.0
    assert frozen["shadow_residual_lambda"] == 1.0
    assert frozen["automatic_promotion"] is False


def test_free_endpoint_and_premium_endpoint_are_not_conflated():
    candidate = load_candidate()
    assert candidate["free_new_account_credits"] == 500
    assert candidate["credit_costs"]["GET /league_fixtures"] == 1
    assert candidate["credit_costs"]["GET /live_match_details"] == 1
    assert candidate["credit_costs"]["GET /match_stats_pro"] == 5
    assert candidate["premium_match_stats_endpoint"] == "/match_stats_pro"
    assert "corners" in candidate["free_match_stats_documented"]
    assert "yellow_card" in candidate["free_match_events_documented"]
    assert "red_card" in candidate["free_match_events_documented"]


def test_feature_parity_remains_unverified_for_cards_and_historical_serie_a():
    candidate = load_candidate()
    assert candidate["exact_19_feature_parity_confirmed"] is False
    assert candidate["historical_serie_a_match_stats_coverage_confirmed"] is False
    cards = candidate["feature_mapping"]["yellow_and_red_cards"]
    assert cards["status"] == "POTENTIAL_SEMANTICS_UNVERIFIED"
    assert cards["second_yellow_flag_documented"] is True
    assert cards["second_yellow_counting_semantics_confirmed"] is False
    assert any("second-yellow" in item for item in cards["unresolved"])


def test_upstream_rights_and_ai_training_are_not_inferred_from_api_terms():
    candidate = load_candidate()
    license_info = candidate["license"]
    assert license_info["commercial_use"] == "TERMS_GRANT"
    assert license_info["storage"] == "TERMS_GRANT_WHILE_ACCOUNT_ACTIVE"
    assert license_info["resale_and_redistribution"] == "TERMS_GRANT_WHILE_ACCOUNT_ACTIVE"
    assert license_info["third_party_upstream_providers_mentioned"] is True
    assert license_info["upstream_provider_identity_disclosed"] is False
    assert license_info["upstream_sublicensing_rights_confirmed"] is False
    assert license_info["ai_model_training_permission_explicitly_addressed"] is False
    assert "12 months" in license_info["license_activity_rule"]
    assert "30 days" in license_info["post_termination_retention_rule"]


def test_source_before_quote_requires_local_receipt_sha_and_artifact_proof():
    source_time = load_candidate()["source_time"]
    assert source_time["provider_first_observed_timestamp_documented"] is False
    assert source_time["response_last_updated_field_documented"] is True
    assert source_time["response_timestamp_field_documented"] is True
    assert source_time["local_received_at_utc_required"] is True
    assert source_time["exact_raw_response_sha256_required"] is True
    assert source_time["github_artifact_created_at_utc_required"] is True
    assert source_time["source_run_completed_at_utc_required"] is True
    assert source_time["strict_source_before_quote_required"] is True


def test_no_provider_secret_or_real_response_is_stored_in_candidate_manifest():
    raw = CANDIDATE_PATH.read_text(encoding="utf-8")
    lowered = raw.lower()
    assert '"api_key":' not in lowered
    assert "api_key=" not in lowered
    assert "your_key" not in lowered
    assert "bearer " not in lowered
    assert "x-rapidapi-key" not in lowered
    assert "credits_remaining" not in lowered
    assert "home.score" in raw and "away.score" in raw


def test_api_key_query_parameter_must_be_redacted_and_never_archived():
    auth = load_candidate()["authentication"]
    assert auth["api_key_transport"] == "query_parameter"
    assert auth["raw_request_url_must_never_be_logged_or_archived"] is True
    assert auth["credential_storage"] == "GitHub Actions secret or equivalent secret store only"
    assert auth["audit_state"] == "NO_ACCOUNT_OR_KEY_CREATED"


def test_december_22_refresh_does_not_promote_historical_stats_or_rights():
    candidate = load_candidate()
    refresh = candidate["audit_refresh"]
    assert refresh["reviewed_at"] == "2026-12-22"
    assert refresh["historical_fixture_lookup_via_team_matches_documented"] is True
    assert refresh["live_match_details_match_id_source_documented"] == "GET /matches"
    assert refresh["historical_team_matches_ids_accepted_by_live_match_details_documented"] is False
    assert refresh["historical_live_match_details_stats_access_verified"] is False
    assert refresh["historical_live_match_details_stats_access_verified"] is False
    assert refresh["second_yellow_flag_documented"] is True
    assert refresh["second_yellow_counting_semantics_confirmed"] is False
    assert refresh["provider_guarantees_completeness_accuracy_timeliness"] is False
    assert candidate["free_new_account_credits"] == 500
    assert candidate["free_new_account_credits_recurring"] is False
    assert candidate["free_new_account_credits_expire"] == "never"
    assert candidate["historical_fixture_endpoint"] == "GET /team_matches"
    assert candidate["historical_live_match_details_stats_access_verified"] is False
    assert candidate["live_match_details_match_id_source_documented"] == "GET /matches"
    assert candidate["historical_team_matches_ids_accepted_by_live_match_details_documented"] is False
    assert candidate["license"]["terms_data_completeness_accuracy_timeliness_warranty"] is False
    assert candidate["source_capture_allowed"] is False
    assert candidate["frozen_inference_allowed"] is False
    assert candidate["decision"] == "HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED"


def test_source_audit_workflow_is_node24_pinned_and_runs_this_candidate():
    workflow = (ROOT / ".github" / "workflows" / "v2-live-football-api-source-audit.yml").read_text(encoding="utf-8")
    assert "name: V2 Source Candidate Audit" in workflow
    assert "pull_request:" in workflow
    assert "research/v2-live-football-api-source-audit-20261209-run11" in workflow
    assert "actions/checkout@8e8c483db84b4bee98b60c0593521ed34d9990e8" in workflow
    assert "actions/setup-python@83679a892e2d95755f2dac6acb0bfd1e9ac5d548" in workflow
    assert '"research/source_rights/live_football_api_v2_candidate.json"' in workflow
    assert '"research/LIVE_FOOTBALL_API_V2_SOURCE_AUDIT_20261209.md"' in workflow
    assert '"tests/test_v2_live_football_api_source_audit.py"' in workflow
    assert '"research/source_rights/strikerapi_v2_candidate.json"' in workflow
    assert '"tests/test_v2_strikerapi_source_audit.py"' in workflow
    assert "tests/test_v2_strikerapi_source_audit.py" in workflow
    assert "if: github.event_name == 'pull_request'" in workflow
    assert "schedule:" not in workflow
