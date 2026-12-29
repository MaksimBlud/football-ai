"""Offline regressions for the StrikerAPI source candidate; no network or credentials."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE_PATH = ROOT / "research" / "source_rights" / "strikerapi_v2_candidate.json"
FROZEN_PATH = ROOT / "research" / "models" / "market_anchor_v2_serie_a_frozen_candidate.json"
EVIDENCE_PATH = ROOT / "research" / "source_rights" / "evidence" / "strikerapi_usage_rights_timing_20261229.md"
EXPECTED_SHA256 = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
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


def candidate():
    return json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))


def frozen():
    return json.loads(FROZEN_PATH.read_text(encoding="utf-8"))


def test_candidate_fails_closed_without_live_access():
    data = candidate()
    assert data["decision"] == "HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED"
    assert data["free_plan"]["serie_a_2026_27_free_entitlement_verified"] is True
    assert data["free_plan"]["serie_a_2025_26_free_entitlement_verified"] is True
    assert data["source_capture_allowed"] is False
    assert data["frozen_inference_allowed"] is False
    assert data["project_model_training_allowed"] is False
    assert data["account_created"] is False
    assert data["api_key_created"] is False
    assert data["api_requests_performed"] is False
    assert data["paid_requests_performed"] is False
    assert data["the_odds_api_requests_performed"] == 0
    assert data["supabase_writes"] == 0
    assert data["target_outcomes_read"] is False


def test_feature_order_and_frozen_artifact_are_unchanged():
    data = candidate()
    original = frozen()
    assert data["feature_names"] == EXPECTED_FEATURES
    assert original["experiment_id"] == "MARKET_ANCHOR_1X2_V2"
    assert original["artifact_sha256"] == EXPECTED_SHA256
    assert original["features"] == EXPECTED_FEATURES
    assert len(original["weights"]) == 20
    assert all(len(row) == 2 for row in original["weights"])
    assert original["active_lambda"] == 0.0
    assert original["shadow_residual_lambda"] == 1.0
    assert original["automatic_promotion"] is False


def test_documented_get_game_fields_cover_the_candidate_mapping_but_not_proven_parity():
    data = candidate()
    mapping = data["feature_mapping"]
    assert sum(group["frozen_feature_count"] for group in mapping.values()) == 19
    assert mapping["points"]["frozen_feature_count"] == 3
    assert mapping["goals_rolling"]["frozen_feature_count"] == 4
    assert mapping["corners_rolling"]["frozen_feature_count"] == 4
    assert mapping["cards_rolling"]["frozen_feature_count"] == 4
    assert mapping["goals_venue"]["frozen_feature_count"] == 2
    assert mapping["corners_venue"]["frozen_feature_count"] == 2
    assert data["coverage"]["per_fixture_team_stats_completeness_confirmed"] is False
    assert data["coverage"]["second_yellow_card_accounting_confirmed"] is False
    assert mapping["cards_rolling"]["status"] == "POTENTIAL_SEMANTICS_UNVERIFIED"


def test_get_team_stats_aggregate_is_not_used_as_a_league_only_substitute():
    data = candidate()
    endpoint = data["endpoint_selection"]
    assert endpoint["selected_match_detail_endpoint"] == "POST /v1/get_game"
    assert endpoint["required_match_index_endpoint"] == "POST /v1/list_games"
    assert endpoint["league_only_filter"] == "stage=league"
    assert endpoint["excluded_aggregate_endpoint"] == "POST /v1/get_team_stats"
    assert "league and cup stages" in endpoint["excluded_aggregate_endpoint_reason"]
    assert endpoint["odds_payload_must_be_ignored"] is True


def test_free_credit_budget_is_explicit_and_never_uses_paid_topups():
    data = candidate()
    budget = data["credit_budget"]
    assert data["free_plan"]["monthly_credits"] == 500
    assert data["free_plan"]["no_credit_card"] is True
    assert data["credit_costs"]["POST /v1/get_game"] == 5
    assert data["credit_costs"]["POST /v1/list_games"] == 2
    assert budget["serie_a_2026_27_documented_match_count_as_of_2026_12_09"] == 140
    assert budget["get_game_credits_for_full_match_detail_backfill"] == 700
    assert budget["list_games_default_page_size"] == 50
    assert budget["list_games_max_page_size"] == 200
    assert budget["list_games_planned_page_size"] == 200
    assert budget["list_games_pages_at_default_page_size"] == 3
    assert budget["list_games_pages_at_max_page_size"] == 1
    assert budget["list_games_credits_for_140_matches_at_max_page_size"] == 2
    assert budget["minimum_credits_without_status_preflight"] == 702
    assert budget["get_data_status_preflight_calls"] == 1
    assert budget["get_data_status_preflight_credits"] == 1
    assert budget["minimum_credits_for_full_backfill_at_documented_rates"] == 703
    assert budget["max_get_game_calls_per_month_if_all_credits_used_for_get_game"] == 100
    assert budget["max_get_game_calls_after_one_list_games_page_and_preflight"] == 99
    assert budget["minimum_months_at_free_allowance_for_full_backfill"] == 2
    assert budget["paid_topups_or_paid_plan_allowed"] is False



def test_free_plan_history_is_limited_to_latest_two_seasons():
    data = candidate()
    free = data["free_plan"]
    coverage = data["coverage"]
    assert free["history_scope"] == "latest_two_seasons"
    assert free["history_season_count"] == 2
    assert free["older_seasons_require_paid_plan_or_credit_top_up"] is True
    assert free["history_scope_source_date"] == "2026-12-23"
    assert free["serie_a_2026_27_free_entitlement_verified"] is True
    assert free["serie_a_2025_26_free_entitlement_verified"] is True
    assert coverage["history_range_is_provider_wide_not_free_tier_entitlement"] is True
    assert data["supplemental_review_date_utc"] == "2026-12-23"


def test_matchday_16_identity_only_cohort_budget_is_not_admissible_or_within_500():
    cohort = candidate()["credit_budget"]["current_matchday_16_cohort"]
    assert cohort["canonical_completed_fixture_identity_count"] == 150
    assert cohort["raw_identity_rows"] == 153
    assert cohort["target_fixture_count"] == 8
    assert cohort["target_team_count"] == 16
    assert cohort["required_unique_history_matches"] == 100
    assert cohort["get_game_credits"] == 500
    assert cohort["list_games_max_limit"] == 200
    assert cohort["list_games_pages_assumed"] == 1
    assert cohort["list_games_credits"] == 2
    assert cohort["get_data_status_credits"] == 1
    assert cohort["total_credits_with_status_preflight"] == 503
    assert cohort["over_budget_by"] == 3
    assert cohort["first_seven_fixture_subset"]["required_unique_history_matches"] == 93
    assert cohort["first_seven_fixture_subset"]["total_credits"] == 468
    assert cohort["first_seven_fixture_subset"]["within_free_budget"] is True
    assert cohort["provider_match_ids_verified"] is False
    assert cohort["provider_list_games_match_count_verified"] is False
    assert cohort["api_requests_performed"] is False
    assert cohort["target_outcomes_read"] is False
    assert cohort["identity_source_query_fields"] == ["match_date", "home_team", "away_team"]
    assert cohort["source_before_quote_proof_status"] == "PLAN_ONLY_NOT_ATTESTED"
    assert cohort["supabase_writes"] == 0
    assert cohort["paid_provider_calls"] == 0
    assert cohort["decision"] == "OFFLINE_ESTIMATE_ONLY_PROVIDER_REMAINS_HOLD"


def test_provider_terms_allow_model_training_but_upstream_rights_remain_unresolved():
    license_info = candidate()["license"]
    assert license_info["terms_explicitly_allow_research"] is True
    assert license_info["terms_explicitly_allow_model_training"] is True
    assert license_info["terms_explicitly_allow_commercial_derived_outputs"] is True
    assert license_info["raw_data_dataset_feed_or_api_redistribution"] == "PROHIBITED"
    assert license_info["raw_odds_bulk_redistribution"] == "PROHIBITED"
    assert license_info["underlying_sources_disclosed_per_dataset"] is False
    assert license_info["third_party_source_restrictions_may_apply"] is True
    assert license_info["raw_data_dataset_feed_or_api_redistribution"] == "PROHIBITED"
    assert license_info["raw_odds_bulk_redistribution"] == "PROHIBITED"
    assert license_info["project_specific_upstream_rights_clearance"] is False
    assert license_info["provider_usage_rights_page_explicitly_allows_private_research_and_training"] is True
    assert license_info["provider_usage_rights_page_explicitly_allows_storage_while_account_active"] is True


def test_point_in_time_archive_requires_project_receipt_sha_and_completed_source_run():
    source_time = candidate()["source_time"]
    assert source_time["provider_first_observed_timestamp_per_record_documented"] is False
    assert source_time["provider_per_record_revision_history"] is False
    assert source_time["local_received_at_utc_required"] is True
    assert source_time["exact_raw_response_sha256_required"] is True
    assert source_time["immutable_private_archive_required"] is True
    assert source_time["source_artifact_created_at_utc_required"] is True
    assert source_time["source_workflow_completed_at_utc_required"] is True
    assert source_time["quote_snapshot_time_utc_required"] is True
    assert source_time["strict_source_before_quote_required"] is True


def test_credit_and_odds_fields_are_not_used_as_market_or_feature_inputs():
    data = candidate()
    endpoint = data["endpoint_selection"]
    assert endpoint["match_detail_response_contains_odds"] is True
    assert endpoint["odds_payload_must_be_ignored"] is True
    assert endpoint["odds_must_not_enter_features_or_be_published_as_raw_data"] is True
    assert data["the_odds_api_requests_performed"] == 0


def test_candidate_manifest_contains_no_account_secret_or_live_response():
    raw = CANDIDATE_PATH.read_text(encoding="utf-8").lower()
    assert '"api_key":' not in raw
    assert "x-api-key:" not in raw
    assert "bearer " not in raw
    assert "credits_remaining" not in raw
    assert "your_key" not in raw
    assert '"raw_response":' not in raw


def test_2026_12_23_free_entitlement_is_confirmed_but_data_quality_still_holds():
    data = candidate()
    coverage = data["coverage"]
    budget = data["credit_budget"]["current_full_backfill_2026_12_22"]
    assert coverage["documented_2026_27_match_count_as_of_2026_12_22"] == 160
    assert coverage["documented_2026_27_event_count_as_of_2026_12_22"] == 14775
    assert coverage["latest_public_page_updated_date"] == "2026-12-23"
    assert coverage["documented_2026_27_match_count_as_of_2026_12_23"] == 160
    assert coverage["documented_2026_27_event_count_as_of_2026_12_23"] == 14775
    assert coverage["documented_2025_26_match_count_as_of_2026_12_23"] == 380
    assert coverage["documented_2025_26_event_count_as_of_2026_12_23"] == 29262
    assert budget["public_page_match_count"] == 160
    assert budget["public_page_match_event_count"] == 14775
    assert budget["get_game_calls"] == 160
    assert budget["get_game_credits"] == 800
    assert budget["list_games_pages"] == 1
    assert budget["list_games_credits"] == 2
    assert budget["get_data_status_credits"] == 1
    assert budget["total_credits_with_status_preflight"] == 803
    assert budget["over_budget_by"] == 303
    assert budget["maximum_get_game_calls_after_one_list_page_and_preflight"] == 99
    assert budget["minimum_monthly_allowance_periods_for_full_backfill"] == 2
    assert budget["source_before_quote_proof_status"] == "PLAN_ONLY_NOT_ATTESTED"
    assert budget["api_requests_performed"] is False
    assert budget["paid_provider_calls"] == 0
    assert budget["supabase_writes"] == 0
    assert budget["target_outcomes_read"] is False
    assert budget["feature_calculation_performed"] is False
    assert budget["model_inference_performed"] is False
    assert data["decision"] == "HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED"
    assert data["source_capture_allowed"] is False
    assert data["frozen_inference_allowed"] is False
    assert data["project_model_training_allowed"] is False



def test_revision_openapi_exposes_team_scope_but_does_not_prove_team_stat_retrieval():
    source_time = candidate()["source_time"]
    assert source_time["provider_stat_changes_response_schema_present"] is True
    assert source_time["provider_stat_changes_scope_values"] == ["player", "team"]
    assert source_time["provider_team_stat_revision_query_contract_documented"] is False
    assert source_time["provider_team_stat_revision_live_response_verified"] is False
    assert "TEAM_RETRIEVAL_CONTRACT_UNDOCUMENTED" in source_time["get_game_revisions_scope"]



def test_dec24_corrections_log_preserves_point_in_time_hold():
    data = candidate()
    corrections = data["data_corrections"]
    assert corrections["reviewed_at_utc"] == "2026-12-24"
    assert corrections["provider_serves_current_record_version_only"] is True
    assert corrections["complete_revision_history_available"] is False
    assert len(corrections["examples"]) == 3
    assert corrections["examples"][0]["applies_to_serie_a_2026_27"] is False
    assert corrections["examples"][1]["applies_to_serie_a_2026_27"] is False
    assert corrections["examples"][2]["applies_to_serie_a_2026_27"] is False
    source_time = data["source_time"]
    assert source_time["provider_corrections_log_reviewed_at_utc"] == "2026-12-24"
    assert source_time["provider_serves_current_record_version_only"] is True
    assert source_time["provider_complete_historical_revision_history_available"] is False
    assert source_time["strict_point_in_time_odds_require_nonnull_captured_at"] is True
    assert source_time["strict_point_in_time_odds_require_minutes_before_scheduled_start_gt_zero"] is True
    assert source_time["null_captured_at_means_post_game_loaded_price_with_unknown_capture_time"] is True
    assert data["source_capture_allowed"] is False
    assert data["frozen_inference_allowed"] is False
    assert data["project_model_training_allowed"] is False
    assert data["decision"] == "HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED"



def test_dec25_public_docs_do_not_upgrade_card_or_team_revision_provenance():
    data = candidate()
    review = data["provider_doc_review_2026_12_25"]
    assert review["reviewed_at_utc_date"] == "2026-12-25"
    assert review["serie_a_page_updated_date"] == "2026-12-25"
    assert review["get_game_game_updated_at_field_present"] is True
    assert review["get_game_updated_at_first_observed_semantics_documented"] is False
    assert review["team_stats_yellow_cards_field_documented"] is True
    assert review["team_stats_red_cards_present_in_example"] is True
    assert review["team_stats_red_cards_field_documented"] is False
    assert review["get_game_revisions_team_id_filter_documented"] is False
    assert review["get_game_revisions_team_scope_response_schema_present"] is True
    assert review["get_game_revisions_team_scope_retrieval_contract_documented"] is False
    assert review["data_timing_guide_mentions_team_counting_stat_changes"] is True
    assert review["team_revision_docs_have_unresolved_retrieval_gap"] is True
    assert review["provider_calls_performed"] == 0
    assert review["free_credits_spent"] == 0
    assert review["target_outcomes_read"] is False
    assert data["source_capture_allowed"] is False
    assert data["frozen_inference_allowed"] is False
    assert data["project_model_training_allowed"] is False
    assert data["decision"] == "HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED"
    assert data["feature_mapping"]["cards_rolling"]["status"] == "POTENTIAL_SEMANTICS_UNVERIFIED"
    assert len(data["feature_names"]) == 19



def test_dec29_provider_rights_recheck_preserves_upstream_hold():
    data = candidate()
    review = data["provider_doc_review_2026_12_29"]
    raw = EVIDENCE_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == review["evidence_note_sha256"]
    assert review["reviewed_at_utc_date"] == "2026-12-29"
    assert review["terms_effective_date"] == "2026-10-17"
    assert review["terms_last_updated_date"] == "2026-12-07"
    assert data["free_plan"]["monthly_credit_top_up_target"] == 500
    assert data["free_plan"]["monthly_credit_top_up_is_guaranteed"] is False
    assert data["free_plan"]["monthly_credit_top_up_requires_verified_email"] is True
    assert data["free_plan"]["monthly_credit_top_up_requires_no_active_or_past_due_paid_subscription"] is True
    assert data["free_plan"]["monthly_credit_top_up_within_days_after_signup_anniversary"] == 3
    assert data["free_plan"]["monthly_credit_top_up_only_if_total_balance_below_target"] is True
    assert data["free_plan"]["monthly_credit_top_up_does_not_stack_or_roll_over"] is True
    assert data["credit_budget"]["free_monthly_credit_top_up"]["new_account_initial_free_credits"] == 500
    assert data["credit_budget"]["free_monthly_credit_top_up"]["top_up_is_guaranteed"] is False
    assert review["free_credits_monthly_top_up_target"] == 500
    assert review["free_credits_monthly_top_up_is_guaranteed"] is False
    assert review["free_credits_top_up_requires_verified_email"] is True
    assert review["free_credits_top_up_requires_no_active_or_past_due_paid_subscription"] is True
    assert review["free_credits_top_up_within_days_after_signup_anniversary"] == 3
    assert review["free_credits_top_up_only_if_total_balance_below_500"] is True
    assert review["free_credits_do_not_stack_or_roll_over"] is True
    assert review["same_terms_apply_on_free_plan"] is True
    assert review["storage_while_account_active_allowed"] is True
    assert review["research_backtesting_and_model_training_allowed"] is True
    assert review["standalone_dataset_feed_file_or_api_redistribution_prohibited"] is True
    assert review["raw_bulk_odds_redistribution_prohibited"] is True
    assert review["third_party_source_restrictions_may_apply"] is True
    assert review["provider_is_original_data_producer"] is False
    assert review["upstream_source_list_published_per_dataset"] is False
    assert review["project_specific_upstream_rights_clearance"] is False
    assert review["current_records_may_be_corrected_and_overwritten"] is True
    assert review["complete_per_record_revision_history_available"] is False
    assert review["strict_pregame_quote_requires_captured_at_nonnull"] is True
    assert review["strict_pregame_quote_requires_minutes_before_scheduled_start_gt_zero"] is True
    assert review["is_pregame_alone_sufficient"] is False
    assert review["list_games_summary_covers_all_final_matches_matching_filters_not_only_page"] is True
    assert review["get_line_at_time_credits_per_call"] == 5
    assert review["provider_calls_performed"] == 0
    assert review["free_credits_spent"] == 0
    assert review["target_outcomes_read"] is False
    assert data["source_capture_allowed"] is False
    assert data["frozen_inference_allowed"] is False
    assert data["project_model_training_allowed"] is False
    assert data["decision"] == "HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED"



def test_dec29_get_line_at_time_openapi_mismatch_fails_closed():
    data = candidate()
    review = data["provider_doc_review_2026_12_29"]
    raw = (ROOT / review["openapi_evidence_note_file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == review["openapi_evidence_note_sha256"]
    assert review["openapi_version"] == "3.1.0"
    assert review["get_line_at_time_openapi_at_time_prices_schema_type"] == "object"
    assert review["get_line_at_time_openapi_example_at_time_prices_type"] == "string"
    assert review["get_line_at_time_docs_example_at_time_prices_type"] == "string"
    assert review["get_line_at_time_prices_schema_example_consistent"] is False
    assert review["get_line_at_time_live_response_verified"] is False
    assert review["get_line_at_time_at_time_captured_at_required"] is True
    assert review["get_line_at_time_game_scheduled_start_nullable"] is True
    assert review["get_line_at_time_minutes_before_time_relative_to_requested_at"] is True
    assert review["strict_quote_gate_requires_captured_at_lt_game_scheduled_start"] is True
    assert review["strict_quote_gate_requires_both_timestamps_nonnull"] is True
    assert review["strict_quote_gate_uses_is_pregame"] is False
    assert review["strict_quote_gate_uses_minutes_before_time"] is False
    assert review["closing_block_excluded_from_asof_quote"] is True
    source_time = data["source_time"]
    assert source_time["get_line_at_time_prices_contract_consistent"] is False
    assert source_time["get_line_at_time_live_response_verified"] is False
    assert source_time["strict_quote_gate"] == "captured_at < game.scheduled_start; both UTC timestamps must be non-null"
    assert data["source_capture_allowed"] is False
    assert data["frozen_inference_allowed"] is False
    assert data["project_model_training_allowed"] is False
    assert data["decision"] == "HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED"
