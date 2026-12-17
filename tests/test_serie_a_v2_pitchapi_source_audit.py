import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _manifest():
    return json.loads(
        (ROOT / "research/source_rights/pitchapi.json").read_text(encoding="utf-8")
    )


def test_pitchapi_terms_are_permissive_but_upstream_rights_remain_uncleared():
    manifest = _manifest()
    assert manifest["terms_url"] == "https://pitchapi.dev/terms"
    assert manifest["terms_last_updated"] == "2026-12-11"
    assert manifest["provider_terms_allow_commercial_products"] is True
    assert manifest["provider_terms_allow_internal_tools"] is True
    assert manifest["provider_terms_allow_research"] is True
    assert manifest["provider_terms_allow_publishing"] is True
    assert manifest["provider_terms_allow_redistribution"] is True
    assert manifest["provider_terms_no_field_of_use_restriction"] is True
    assert manifest["provider_terms_no_derivative_work_restriction"] is True
    assert manifest["provider_terms_disclaim_ownership_of_third_party_competition_data"] is True
    assert manifest["upstream_competition_data_rights_established"] is False
    assert manifest["not_licensed_for_broadcast_or_betting_integration"] is True
    assert manifest["provider_says_does_not_resell_proprietary_dataset"] is True
    assert manifest["upstream_provider_identity_disclosed"] is False
    assert manifest["upstream_rights_granted_or_cleared"] is False
    assert manifest["approval_status"] == "HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED"
    assert manifest["integration_authorized"] is False


def test_pitchapi_free_season_depth_and_quota_are_not_overstated():
    manifest = _manifest()
    assert manifest["free_price_eur"] == 0
    assert manifest["free_daily_request_limit"] == 15000
    assert manifest["free_sustained_requests_per_minute"] == 600
    assert manifest["free_live_snapshot_requests_per_minute"] == 60
    assert manifest["free_leagues_claimed"] == 77
    assert manifest["free_all_data_endpoints_claimed"] is True
    assert manifest["free_season_scope"] == "current_and_previous_only"
    assert manifest["free_current_serie_a_season"] == "2026/2027"
    assert manifest["free_previous_serie_a_season"] == "2025/2026"
    assert manifest["free_full_archive_from_year_claimed"] is None
    assert manifest["pro_monthly_price_eur"] == 4.99
    assert manifest["pro_archive_from_year_claimed"] == 2021


def test_match_stat_families_are_documented_but_exact_frozen_parity_is_not():
    manifest = _manifest()
    assert manifest["documented_match_score_fields"] is True
    assert manifest["team_statistics_endpoint_documented"] is True
    assert manifest["documented_team_match_stats_include_corners_at_high_level"] is True
    assert manifest["documented_team_match_stats_include_cards_at_high_level"] is True
    assert manifest["documented_corners_field_key"] is False
    assert manifest["match_stats_response_schema_present"] is True
    assert manifest["match_stats_key_is_dynamic_unconstrained_string"] is True
    assert manifest["match_stats_key_enum_present"] is False
    assert manifest["match_stats_title_enum_present"] is False
    assert manifest["openapi_literal_corner_token_present"] is False
    assert manifest["exact_corner_key_verified"] is False
    assert manifest["exact_yellow_red_stat_keys_verified"] is False
    assert manifest["documented_yellow_card_event"] is True
    assert manifest["documented_red_card_event"] is True
    assert manifest["match_stats_per_half_and_full_match"] is True
    assert manifest["match_stats_values_are_display_strings_with_format_type"] is True
    assert manifest["serie_a_2025_26_field_coverage_verified"] is False
    assert manifest["serie_a_2026_27_field_coverage_verified"] is False
    assert manifest["frozen_v2_19_feature_parity_verified"] is False


def test_source_before_quote_requires_local_immutable_capture_not_documentation_claims():
    manifest = _manifest()
    assert manifest["historical_per_match_first_observed_timestamp"] is False
    assert manifest["historical_correction_timestamp"] is False
    assert manifest["local_receipt_utc_and_sha_capture_possible"] is True
    assert manifest["local_immutable_source_capture_implemented"] is False
    assert manifest["source_before_quote_proven"] is False
    assert manifest["finished_match_data_arrival_claim"] == "within_a_few_hours_after_final_whistle"


def test_pitchapi_audit_performs_no_live_or_model_operation():
    manifest = _manifest()
    assert manifest["api_requests_made"] == 0
    assert manifest["api_key_created"] is False
    assert manifest["data_downloads"] == 0
    assert manifest["supabase_accessed"] is False
    assert manifest["supabase_writes"] == 0
    assert manifest["supabase_ddl"] == 0
    assert manifest["protected_outcomes_read"] is False
    assert manifest["feature_calculations"] == 0
    assert manifest["inference_runs"] == 0
    assert manifest["production_pickle_changed"] is False


def test_pitchapi_audit_does_not_change_the_original_v2_candidate():
    candidate = json.loads(
        (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text(
            encoding="utf-8"
        )
    )
    assert candidate["artifact_sha256"] == (
        "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    )
    assert len(candidate["features"]) == 19
    assert len(candidate["weights"]) == 20
    assert all(len(row) == 2 for row in candidate["weights"])
    assert candidate["active_lambda"] == 0.0
    assert candidate["shadow_residual_lambda"] == 1.0
    assert candidate["research_only"] is True

def test_pitchapi_2026_12_17_recheck_keeps_corner_parity_and_upstream_rights_on_hold():
    manifest = _manifest()
    assert manifest["reviewed_at_utc"] == "2026-12-17T23:53:30Z"
    assert manifest["terms_last_updated"] == "2026-12-11"
    assert manifest["openapi_reviewed_at_utc"] == "2026-12-17"
    assert manifest["pricing_reviewed_at_utc"] == "2026-12-17"
    assert manifest["free_bulk_exports_available"] is False
    assert manifest["bulk_exports_plan"] == "Data"
    assert manifest["live_snapshot_fetched_at_documented"] is True
    assert manifest["live_snapshot_fetched_at_is_historical_first_observed"] is False
    assert manifest["historical_match_stats_first_observed_timestamp"] is False
    assert manifest["historical_match_stats_correction_timestamp"] is False
    assert manifest["event_type_enum_present"] is False
    assert manifest["corner_event_documented"] is False
    assert manifest["open_api_corner_literal_absent"] is True
    assert manifest["frozen_v2_corner_feature_count"] == 6
    assert manifest["frozen_v2_corner_feature_names"] == [
        "diff_corners_for_5",
        "diff_corners_for_10",
        "diff_corners_against_5",
        "diff_corners_against_10",
        "diff_corners_for_venue5",
        "diff_corners_against_venue5",
    ]
    assert manifest["upstream_rights_granted_or_cleared"] is False
    assert manifest["source_before_quote_proven"] is False
    assert manifest["integration_authorized"] is False
    assert manifest["api_requests_made"] == 0
    assert manifest["api_key_created"] is False
    assert manifest["data_downloads"] == 0
    assert manifest["protected_outcomes_read"] is False
    assert manifest["feature_calculations"] == 0
    assert manifest["inference_runs"] == 0
