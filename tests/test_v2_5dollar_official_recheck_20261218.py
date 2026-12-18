from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research" / "source_rights" / "5dollar_official_recheck_20261218.json"
WORKFLOW = ROOT / ".github" / "workflows" / "v2-5dollar-official-recheck.yml"
EXPECTED_GIT_BLOB_SHA1 = "cb564d948d20ae02f19cd61fccb68b3cdf5cf436"
FROZEN_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"

EXPECTED_FEATURES = [
    "diff_points_5", "diff_points_10", "diff_points_venue5",
    "diff_goals_for_5", "diff_goals_for_10",
    "diff_goals_against_5", "diff_goals_against_10",
    "diff_corners_for_5", "diff_corners_for_10",
    "diff_corners_against_5", "diff_corners_against_10",
    "diff_yellow_5", "diff_yellow_10", "diff_red_5", "diff_red_10",
    "diff_goals_for_venue5", "diff_goals_against_venue5",
    "diff_corners_for_venue5", "diff_corners_against_venue5",
]


def git_blob_sha1(raw: bytes) -> str:
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return hashlib.sha1(header + raw).hexdigest()


def test_dec18_official_recheck_is_pinned_and_remains_hold():
    raw = AUDIT.read_bytes()
    assert git_blob_sha1(raw) == EXPECTED_GIT_BLOB_SHA1
    audit = json.loads(raw.decode("utf-8"))
    assert audit["schema_version"] == "MARKET_ANCHOR_1X2_V2_5DOLLAR_OFFICIAL_RECHECK_20261218_V1"

    free = audit["free_plan"]
    assert free["monthly_price_usd"] == 0
    assert free["requests_per_hour"] == 60
    assert free["results_history_months"] == 3
    assert free["top_five_leagues"] == ["EPL", "La Liga", "Serie A", "Bundesliga", "Ligue 1"]
    assert free["dedicated_serie_a_page_claims_free_statistics_and_odds"] is True
    assert free["data_quality_page_plan_labels"] == ["Pro", "Ultra"]
    assert free["authenticated_free_statistics_entitlement_verified"] is False
    assert free["free_statistics_entitlement"] == "UNRESOLVED_CONFLICT"

    community = audit["community_access"]
    assert community["monthly_price_usd"] == 0
    assert community["results_history_months"] == 12
    assert community["account_holder_eligibility_self_attestation_required"] is True
    assert community["activated"] is False
    assert community["eligibility_selected"] is False

    terms = audit["provider_terms"]
    assert terms["models_and_internal_tools_allowed"] is True
    assert terms["api_response_caching_allowed"] is True
    assert terms["raw_feed_resale_or_redistribution_allowed"] is False
    assert terms["upstream_provider_identities_disclosed"] is False
    assert terms["field_level_upstream_sublicensing_verified"] is False
    assert terms["private_raw_archive_retention_duration_explicit"] is False

    parity = audit["feature_parity"]
    assert parity["frozen_candidate_sha256"] == FROZEN_SHA
    assert parity["feature_count"] == 19
    assert parity["features"] == EXPECTED_FEATURES
    assert parity["exact_historical_keys_and_semantics_verified"] is False
    assert parity["second_yellow_convention_verified"] is False
    assert parity["per_fixture_free_plan_completeness_verified"] is False
    assert parity["complete_rolling_5_10_venue5_history_verified"] is False

    provenance = audit["provenance"]
    assert provenance["provider_per_fixture_first_observed_timestamp_documented"] is False
    assert provenance["provider_per_field_correction_history_documented"] is False
    assert provenance["local_receipt_utc_and_sha_prove_provider_first_observation"] is False
    assert provenance["private_immutable_archive_authorized"] is False

    incident = audit["access_control_incident"]
    assert incident["occurred"] is True
    assert incident["prior_2026_12_10_incident_already_recorded"] is True
    assert incident["page_included_individual_current_season_results"] is True
    assert incident["result_values_extracted"] is False
    assert incident["result_values_calculated"] is False
    assert incident["result_values_saved"] is False
    assert incident["result_values_used_for_v2"] is False
    assert incident["do_not_revisit_before_preregistered_target_outcome_gate"] is True

    actions = audit["project_actions"]
    assert actions["provider_api_requests"] == 0
    assert actions["provider_source_downloads"] == 0
    assert actions["supabase_read_only_pre_match_metadata_queries"] == 1
    assert actions["supabase_writes"] == 0
    assert actions["supabase_ddl"] == 0
    assert actions["supabase_odds_values_selected"] is False
    assert actions["supabase_outcome_or_score_columns_selected"] is False
    assert actions["feature_calculation_performed"] is False
    assert actions["inference_performed"] is False
    assert actions["supabase_target_outcome_fields_selected_or_read"] is False

    frozen = audit["frozen_v2"]
    assert frozen["candidate_sha256"] == FROZEN_SHA
    assert frozen["training_rows"] == 3799
    assert frozen["feature_count"] == 19
    assert frozen["weight_shape"] == [20, 2]
    assert frozen["active_lambda"] == 0
    assert frozen["shadow_residual_lambda"] == 1
    assert frozen["historical_stability_gate_passed"] is False
    assert frozen["prospective_completed_event_gate"] == "CLOSED_0_OF_30"
    assert frozen["automatic_promotion"] is False
    assert audit["decision"] == "HOLD_FREE_PLAN_ENTITLEMENT_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED"


def test_dec18_recheck_workflow_is_offline_only_and_unscheduled():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "push:" in workflow
    assert "pull_request:" in workflow
    assert "schedule:" not in workflow
    assert "workflow_dispatch:" not in workflow
    assert "tests/test_v2_5dollar_official_recheck_20261218.py" in workflow
    for secret in ("SUPABASE_URL", "SUPABASE_KEY", "ODDS_API_KEY", "5DOLLAR_API_KEY"):
        assert secret not in workflow
    for network_marker in ("curl ", "requests.get", "httpx.get"):
        assert network_marker not in workflow
    assert "persist-credentials: false" in workflow
