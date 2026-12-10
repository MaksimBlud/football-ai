from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research" / "source_rights" / "5dollar_official_recheck_20261210.json"
WORKFLOW = ROOT / ".github" / "workflows" / "v2-5dollar-official-recheck.yml"
EXPECTED_GIT_BLOB_SHA1 = "bde7a5ac297f41cead48bac1f7814838e2642a98"


def git_blob_sha1(raw: bytes) -> str:
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return hashlib.sha1(header + raw).hexdigest()


def test_official_recheck_is_pinned_and_current_coverage_is_aggregate_only():
    raw = AUDIT.read_bytes()
    assert git_blob_sha1(raw) == EXPECTED_GIT_BLOB_SHA1
    audit = json.loads(raw.decode("utf-8"))

    coverage = audit["coverage"]
    assert coverage["season"] == "2026/27"
    assert coverage["finished_matches"] == coverage["fixtures_recorded"] == 140
    assert coverage["first_match_date"] == "2026-08-23"
    assert coverage["last_match_date"] == "2026-12-08"
    assert set(coverage["field_coverage_percent"].values()) == {100}
    assert coverage["data_quality_page_plan_labels"] == ["Pro", "Ultra"]

    free = audit["free_plan"]
    assert free["monthly_price_usd"] == 0
    assert free["requests_per_hour"] == 60
    assert free["requests_per_minute_ceiling"] == 20
    assert free["top_five_leagues"] == ["EPL", "La Liga", "Serie A", "Bundesliga", "Ligue 1"]
    assert free["results_history_months"] == 3
    assert free["authenticated_free_statistics_entitlement_verified"] is False
    assert free["free_statistics_entitlement"] == "UNRESOLVED_CONFLICT"
    window = free["results_window"]
    assert window["approximate_lookback_start_date"] == "2026-09-10"
    assert window["current_season_start_date"] == "2026-08-23"
    assert window["season_days_before_lookback_start"] == 18
    assert window["per_team_last10_window_coverage_verified"] is False
    assert window["per_team_venue5_window_coverage_verified"] is False
    assert window["complete_19_feature_history_within_free_window_verified"] is False

    terms = audit["provider_terms"]
    assert terms["models_and_internal_tools_allowed"] is True
    assert terms["api_response_caching_allowed"] is True
    assert terms["raw_feed_resale_or_redistribution_allowed"] is False
    assert terms["upstream_provider_identities_disclosed"] is False
    assert terms["field_level_upstream_sublicensing_verified"] is False

    identities = coverage["supabase_identity_metadata"]
    assert identities["selected_columns"] == ["match_date", "home_team", "away_team"]
    assert identities["raw_identity_rows"] == identities["unique_exact_identities"] == 143
    assert identities["last_match_date"] == "2026-12-07"
    assert identities["outcome_or_score_columns_selected"] is False
    assert coverage["aggregate_identity_count_difference"] == 3
    assert coverage["exact_identity_set_comparison_performed"] is False

    market = coverage["supabase_pre_match_quote_metadata"]
    assert market["total_snapshot_rows"] == 625
    assert market["strict_pre_match_rows"] == 620
    assert market["strict_pre_match_events"] == 63
    assert market["future_strict_pre_match_rows"] == 0
    assert market["latest_strict_pre_match_snapshot_utc"] == "2026-10-13T14:48:53Z"
    assert market["odds_values_selected"] is False

    actions = audit["project_actions"]
    assert actions["provider_api_requests"] == 0
    assert actions["provider_source_downloads"] == 0
    assert actions["supabase_writes"] == 0
    assert actions["supabase_ddl"] == 0
    assert actions["feature_calculation_performed"] is False
    assert actions["inference_performed"] is False
    assert actions["project_target_outcome_fields_selected_or_read"] is False
    assert audit["access_control_incident"]["public_outcome_content_was_displayed"] is True
    assert actions["provider_product_page_outcome_values_copied_recorded_or_used"] is False
    assert audit["access_control_incident"]["occurred"] is True
    assert audit["access_control_incident"]["values_used"] is False

    frozen = audit["frozen_v2"]
    assert frozen["candidate_sha256"] == "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    assert frozen["feature_count"] == 19
    assert frozen["weight_shape"] == [20, 2]
    assert frozen["active_lambda"] == 0
    assert frozen["shadow_residual_lambda"] == 1
    assert frozen["historical_stability_gate_passed"] is False
    assert frozen["prospective_completed_event_gate"] == "CLOSED_0_OF_30"
    assert frozen["automatic_promotion"] is False
    assert audit["decision"] == "HOLD_FREE_STATISTICS_ENTITLEMENT_UPSTREAM_RIGHTS_AND_FIXTURE_IDENTITY_PARITY_UNVERIFIED"


def test_recheck_workflow_is_offline_only_and_unscheduled():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "push:" in workflow
    assert "pull_request:" in workflow
    assert "schedule:" not in workflow
    assert "workflow_dispatch:" not in workflow
    for secret in ("SUPABASE_URL", "SUPABASE_KEY", "ODDS_API_KEY", "5DOLLAR_API_KEY"):
        assert secret not in workflow
    for network_marker in ("curl ", "requests.get", "httpx.get"):
        assert network_marker not in workflow
    assert "persist-credentials: false" in workflow
