import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/football_charts_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/FOOTBALL_CHARTS_V2_FREE_TIER_SOURCE_AUDIT_20261209.md"
WORKFLOW = ROOT / ".github/workflows/v2-football-charts-source-audit.yml"


def test_original_v2_contract_is_unchanged():
    candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
    assert candidate["experiment_id"] == "MARKET_ANCHOR_1X2_V2"
    assert candidate["artifact_sha256"] == "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    assert len(candidate["features"]) == 19
    assert len(candidate["weights"]) == 20
    assert all(len(row) == 2 for row in candidate["weights"])
    assert candidate["active_lambda"] == 0.0
    assert candidate["shadow_residual_lambda"] == 1.0
    assert candidate["stability_gate_passed"] is False
    assert candidate["automatic_promotion"] is False


def test_free_tier_is_held_because_ten_original_features_need_paid_stats():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    mapping = manifest["schema_level_feature_mapping"]
    assert manifest["decision"] == "HOLD_INSUFFICIENT_FREE_FEATURE_COVERAGE"
    assert mapping["total_original_v2_features"] == 19
    assert mapping["potentially_derivable_count"] == 9
    assert mapping["unavailable_count"] == 10
    assert mapping["row_level_coverage_verified"] is False
    assert mapping["exact_original_feature_builder_parity_verified"] is False
    assert set(mapping["unavailable_without_paid_match_statistics"]) == {
        "diff_corners_for_5", "diff_corners_for_10",
        "diff_corners_against_5", "diff_corners_against_10",
        "diff_yellow_5", "diff_yellow_10",
        "diff_red_5", "diff_red_10",
        "diff_corners_for_venue5", "diff_corners_against_venue5",
    }


def test_paid_plans_are_not_authorized_and_free_tier_is_not_overstated():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = manifest["source"]
    free = source["free_tier"]
    assert free["per_match_team_statistics"] is False
    assert free["corners"] is False
    assert free["cards"] is False
    assert free["shots"] is False
    assert free["bookmaker_odds"] is False
    assert free["requests_per_day_after_email_confirmation"] == 200
    assert free["permitted_use"] == "personal analysis, research, learning and private projects"
    assert free["local_response_storage_allowed"] is True
    assert free["local_response_storage_duration"] == "no_time_limit"
    assert free["private_model_training_allowed"] is True
    assert source["terms_last_updated"] == "2026-12-29"
    assert source["paid_tiers"]["personal"]["price_eur_per_month"] == 19
    assert source["paid_tiers"]["personal"]["allowed_by_user"] == "false"
    assert source["paid_tiers"]["commercial"]["price_eur_per_month"] == 39
    assert source["paid_tiers"]["commercial"]["allowed_by_user"] == "false"
    assert manifest["rights_and_provenance"]["public_app_or_website_use_cleared"] is False


def test_open_dataset_is_results_only_and_ends_before_2026_27():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    dataset = manifest["source"]["open_dataset"]
    assert dataset["license"] == "CC BY 4.0"
    assert dataset["matches"] == 76991
    assert dataset["leagues"] == 92
    assert dataset["coverage"] == "2023-02 through 2026-07"
    assert dataset["per_match_team_statistics"] is False
    assert dataset["bookmaker_odds"] is False


def test_no_provider_or_protected_data_was_accessed():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    boundary = manifest["evidence_boundary"]
    assert boundary["api_key_created"] is False
    assert boundary["api_calls"] == 0
    assert boundary["dataset_assets_downloaded"] is False
    assert boundary["dataset_rows_opened"] is False
    assert boundary["supabase_access"] is False
    assert boundary["protected_2026_27_target_outcomes_read"] is False
    assert boundary["feature_calculation_run"] is False
    assert boundary["inference_run"] is False
    assert "HOLD_INSUFFICIENT_FREE_FEATURE_COVERAGE" in AUDIT.read_text(encoding="utf-8")


def test_audit_workflow_is_offline_and_branch_scoped():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "schedule:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "The Odds API" not in workflow
    assert "upload-artifact" not in workflow
    assert "curl " not in workflow
    assert "research/v2-football-charts-source-audit-20261209-run11" in workflow


def test_continuity_links_this_exact_source_audit_pr():
    continuity = (ROOT / "PROJECT_CONTINUITY.md").read_text(encoding="utf-8")
    assert "[#1147](https://github.com/MaksimBlud/football-ai/pull/1147)" in continuity
    assert "[#TBD]" not in continuity[:3000]


def test_paid_serie_a_statistics_do_not_cover_current_v2_seasons():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    stats = manifest["source"]["serie_a_match_statistics"]
    assert stats["league_code"] == "italy1"
    assert stats["coverage_start_season"] == "2015-2016"
    assert stats["coverage_end_season"] == "2022-2023"
    assert stats["matches_with_statistics"] == 3959
    assert stats["matches_total"] == 3960
    assert stats["current_2025_26_or_2026_27_statistics_documented"] is False
    red = manifest["source"]["global_red_card_coverage_from_2020"]
    assert red["matches_with_red_card_field"] == 46309
    assert red["matches_with_statistics"] == 178378
    assert red["approximate_coverage_fraction"] == 0.26
    assert red["null_means"] == "not recorded, not zero"


def test_terms_recheck_allows_private_research_storage_and_training_but_not_raw_redistribution():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    assert rights["free_private_research_use_documented"] is True
    assert rights["private_model_training_allowed"] is True
    assert rights["local_response_storage_allowed"] is True
    assert rights["local_response_storage_duration"] == "no_time_limit"
    assert rights["private_retention_duration_explicitly_documented"] is True
    assert rights["raw_response_redistribution_permitted"] is False
    assert rights["upstream_rights_chain_independently_verified"] is False
    assert rights["source_before_quote_runtime_proven"] is False
