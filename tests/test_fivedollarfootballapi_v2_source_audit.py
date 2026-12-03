"""Offline contract tests for the 5DollarFootballAPI source audit.

These tests do not contact the provider, create an account, read outcomes,
access Supabase, calculate features, or run the frozen candidate.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research/providers/market_anchor_v2_5dollarfootballapi_rights_manifest.json"
REPORT_PATH = ROOT / "research/reports/FIVEDOLLARFOOTBALLAPI_V2_SOURCE_AUDIT.md"
WORKFLOW_PATH = ROOT / ".github/workflows/serie-a-v2-5dollarfootballapi-source-audit.yml"


def manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def test_audit_is_pinned_to_the_original_frozen_v2_candidate():
    m = manifest()
    candidate = m["candidate"]
    assert candidate["name"] == "MARKET_ANCHOR_1X2_V2"
    assert candidate["artifact_sha256"] == (
        "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    )
    assert candidate["feature_count"] == 19
    assert candidate["weight_shape"] == [20, 2]
    assert candidate["active_lambda"] == 0
    assert candidate["shadow_lambda"] == 1
    assert candidate["historical_stability_gate"] == "FAILED"
    assert candidate["prospective_outcome_gate"] == "CLOSED"
    original = json.loads(
        (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text(encoding="utf-8")
    )
    assert candidate["feature_names"] == original["features"]
    candidate_path = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
    builder_path = ROOT / "historical_football_signal_lab.py"
    assert candidate["git_blob_sha1"] == "ac1303f6b096664983fbf52443bd0a381b23ba21"
    assert candidate["feature_builder_path"] == "historical_football_signal_lab.py"
    assert candidate["feature_builder_git_blob_sha1"] == "401b3a0893371bfa4a488ec92a4a54af2678c8f7"
    assert git_blob_sha1(candidate_path) == candidate["git_blob_sha1"]
    assert git_blob_sha1(builder_path) == candidate["feature_builder_git_blob_sha1"]
    asof_source = (ROOT / "serie_a_v2_asof_feature_manifest.py").read_text(encoding="utf-8")
    assert f'FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA = "{candidate["feature_builder_git_blob_sha1"]}"' in asof_source
    assert candidate["feature_names"] == [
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
        "diff_corners_against_venue5"
    ]


def test_terms_allow_internal_models_and_cache_but_not_raw_feed_redistribution():
    rights = manifest()["rights"]
    assert rights["internal_models_allowed"] is True
    assert rights["internal_tools_allowed"] is True
    assert rights["api_response_caching_allowed"] is True
    assert rights["raw_feed_resale_or_redistribution_allowed"] is False
    assert rights["free_public_product_attribution_required"] is True
    assert rights["private_internal_attribution_required"] is False


def test_free_and_community_limits_are_recorded_without_assuming_eligibility():
    m = manifest()
    free = m["free_plan"]
    community = m["community_access"]
    assert free["price_usd_per_month"] == 0
    assert free["requests_per_hour"] == 60
    assert free["requests_per_minute_cap"] == 20
    assert free["history_window_months"] == 3
    assert free["batch_fixture_odds_available"] is False
    assert free["serie_a_entitlement"] == "TOP5_FREE_ACCESS_DOCUMENTED; FINISHED_STATS_ACCESS_NOT_AUTHENTICATED"
    assert community["price_usd_per_month"] == 0
    assert community["requests_per_hour"] == 300
    assert community["history_window_months"] == 12
    assert community["eligibility_is_self_attested"] is True
    assert community["user_eligibility_assumed"] is False
    assert community["activated"] is False


def test_serie_a_free_access_is_documented_but_field_level_access_is_unverified():
    s = manifest()["serie_a_public_evidence"]
    assert s["dedicated_page_claims_free_tier"] is True
    assert s["dedicated_page_full_stats_and_odds_claimed_free"] is True
    assert s["pricing_page_top5_includes_serie_a"] is True
    assert s["pricing_page_free_results_history_months"] == 3
    assert s["data_quality_page_minimum_plan"] == "Pro and Ultra"
    assert s["dedicated_page_finished_matches_last_12_months"] == 381
    assert s["data_quality_page_finished_matches_last_12_months"] == 380
    assert "not proof" in s["plan_scope_note"].lower()


def test_documented_fixture_fields_are_only_schema_level_not_proven_free_coverage():
    f = manifest()["fixture_schema"]
    assert f["full_time_goals_available_in_documented_fixture_response"] is True
    assert f["full_time_corners_available_in_documented_fixture_response"] is True
    assert f["full_time_cards_available_in_documented_fixture_response"] is True
    assert f["event_timeline_includes_goals_corners_yellow_red_cards"] is True
    assert len(f["original_v2_required_feature_families"]) == 5
    assert f["exact_19_feature_semantic_parity_verified"] is False
    assert f["current_season_per_fixture_completeness_verified"] is False
    assert f["free_plan_finished_fixture_stats_verified"] is False



def test_all_19_frozen_features_have_a_schema_level_provider_field_map():
    m = manifest()
    names = m["candidate"]["feature_names"]
    mapping = m["fixture_schema"]["provider_field_mapping"]
    assert len(names) == 19
    assert len(set(names)) == 19
    assert list(mapping.keys()) == names
    assert m["fixture_schema"]["schema_level_mapping_possible"] is True
    assert m["fixture_schema"]["documented_team_ids_and_names_available"] is True
    assert m["fixture_schema"]["documented_kickoff_utc_and_finished_status_available"] is True
    assert m["fixture_schema"]["finished_fixture_filter_supported"] is True
    assert m["fixture_schema"]["free_plan_finished_fixture_stats_verified"] is False
    assert m["fixture_schema"]["exact_19_feature_semantic_parity_verified"] is False

def test_free_quote_timestamp_contract_fails_closed():
    q = manifest()["quote_timing"]
    assert q["one_x_two_opening_opened_at_documented"] is True
    assert q["odds_history_recorded_at_documented"] is True
    assert q["odds_history_minimum_plan"] == "Ultra"
    assert q["odds_history_available_on_free"] is False
    assert q["odds_history_available_on_pro"] is False
    assert q["current_pre_match_price_timestamp_documented"] is False
    assert q["current_quote_freshness_semantics_verified"] is False


def test_client_receipt_and_sha_are_a_future_design_not_an_activated_capture():
    s = manifest()["source_observation"]
    assert s["provider_first_observed_timestamp_documented"] is False
    assert s["per_field_correction_timestamp_documented"] is False
    assert s["client_response_received_at_can_be_recorded"] is True
    assert s["raw_response_sha256_can_be_recorded"] is True
    assert s["source_before_quote_can_be_enforced_by_sequential_capture"] is True
    assert s["sequential_capture_protocol_activated"] is False
    assert s["trust_center_event_delay_probe_is_independent_clock"] is False
    assert s["trust_center_reports_live_stat_age_not_historical_per_field_correction_time"] is True


def test_no_live_access_or_model_changes_are_authorized():
    m = manifest()
    assert m["research_decision"] == "HOLD_UNVERIFIED_FREE_STATISTICS_AND_CURRENT_QUOTE_TIMESTAMP"
    assert m["automated_capture_authorized"] is False
    assert m["frozen_inference_authorized"] is False
    assert m["integration_allowed"] is False
    assert m["account_created"] is False
    assert m["api_key_created"] is False
    assert m["provider_api_calls"] == 0
    assert m["provider_data_downloads"] == 0
    assert m["supabase_reads"] == 0
    assert m["supabase_writes"] == 0
    assert m["protected_2026_27_target_outcomes_read"] is False
    assert m["model_or_weight_changes"] == 0
    assert m["production_pkl_changes"] == 0
    assert m["schedule_changes"] == 0


def test_report_and_offline_only_workflow_are_present_and_safe():
    report = REPORT_PATH.read_text(encoding="utf-8")
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    assert "HOLD_UNVERIFIED_FREE_STATISTICS_AND_CURRENT_QUOTE_TIMESTAMP" in report
    assert "source_response_received_at < quote_response_received_at < kickoff" in report
    assert "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6" in report
    assert "pull_request:" in workflow
    assert "schedule:" not in workflow
    assert "workflow_dispatch:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "THE_ODDS_API" not in workflow
    assert "api.5dollarfootballapi.com" not in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "persist-credentials: false" in workflow
    assert "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" in workflow
    assert "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" in workflow


def test_2026_12_03_official_recheck_keeps_free_statistics_entitlement_on_hold():
    m = manifest()
    review = m["latest_official_recheck"]
    assert m["reviewed_at_utc"] == "2026-12-03T18:56:40Z"
    assert review["pricing_page"]["top_five_leagues"] == ["EPL", "La Liga", "Serie A", "Bundesliga", "Ligue 1"]
    assert review["pricing_page"]["free_results_history_months"] == 3
    assert review["serie_a_dedicated_page"]["claims_free_tier"] is True
    assert review["serie_a_dedicated_page"]["claims_statistics_and_full_odds_free"] is True
    assert review["serie_a_data_quality_page"]["minimum_plan_label"] == "Pro and Ultra"
    season = review["serie_a_data_quality_page"]["season_2026_27"]
    assert season["fixtures"] == 130
    assert season["finished"] == 130
    assert season["corners_percent"] == 100
    assert season["cards_percent"] == 100
    assert season["odds_percent"] == 100
    assert m["free_plan"]["history_window_months"] == 3
    assert m["community_access"]["history_window_months"] == 12
    assert m["community_access"]["user_eligibility_assumed"] is False
    assert m["fixture_schema"]["free_plan_finished_fixture_stats_verified"] is False
    assert m["research_decision"] == "HOLD_UNVERIFIED_FREE_STATISTICS_AND_CURRENT_QUOTE_TIMESTAMP"


def test_free_per_fixture_opening_time_is_not_a_current_quote_time():
    q = manifest()["quote_timing"]
    assert q["free_per_fixture_odds_endpoint_documented"] is True
    assert q["one_x_two_opening_opened_at_documented"] is True
    assert q["odds_history_minimum_plan"] == "Ultra"
    assert q["odds_history_available_on_free"] is False
    assert q["current_pre_match_price_timestamp_documented"] is False
    assert q["current_quote_freshness_semantics_verified"] is False


def test_free_bet365_quote_cannot_replace_original_multi_book_market_anchor():
    m = manifest()
    compat = m["frozen_market_quote_compatibility"]
    assert compat["original_quote_provider"] == "The Odds API"
    assert compat["original_snapshot_time_semantics"] == "local UTC time recorded after the provider response returns"
    assert compat["original_market_aggregation"].startswith("arithmetic mean")
    assert compat["original_bookmakers_count_persisted"] is True
    assert compat["free_5dollar_bookmakers"] == ["bet365"]
    assert compat["other_5dollar_bookmakers_minimum_plan"] == "Ultra"
    assert compat["free_bet365_quote_can_replace_frozen_market_anchor"] is False
    assert compat["client_receipt_time_can_prove_project_source_before_quote_order"] is True
    assert compat["provider_quote_freshness_verified"] is False
    assert compat["no_market_contract_or_weight_change"] is True

    collector = (ROOT / "save_serie_a_odds_snapshot.py").read_text(encoding="utf-8")
    service = (ROOT / "the_odds_service.py").read_text(encoding="utf-8")
    assert collector.index('result = get_h2h_odds(SPORT_KEY, regions=REGION)') < collector.index(
        'snapshot_time = datetime.now(timezone.utc).isoformat()'
    )
    assert "avg_home = sum(home_prices) / len(" in service
    assert "avg_draw = sum(draw_prices) / len(" in service
    assert "avg_away = sum(away_prices) / len(" in service
    assert '"bookmakers_count": len(' in service
    assert '"last_update": market.get(' in service

    report = REPORT_PATH.read_text(encoding="utf-8")
    assert "not interchangeable" in report
    assert "existing multi-book market quote" in report
    assert "feature-source candidate" in report


def test_latest_official_report_preserves_the_unresolved_plan_and_timing_limits():
    report = REPORT_PATH.read_text(encoding="utf-8")
    assert "**Review date:** 2026-12-03" in report
    assert "130 finished" in report
    assert "Free top-five league set" in report
    assert "Pro and Ultra" in report
    assert "require **Ultra**" in report
    assert "source_response_received_at < quote_response_received_at < kickoff" in report
    assert "No authenticated Free response was reviewed" in report



def test_2026_12_03_free_statistics_entitlement_conflict_fails_closed():
    m = manifest()
    review = m["latest_official_recheck"]
    pricing = review["pricing_page"]
    serie_a = review["serie_a_dedicated_page"]
    quality = review["serie_a_data_quality_page"]
    assert pricing["match_statistics_explicitly_listed"] is False
    assert pricing["corner_and_card_match_statistics_explicitly_listed"] is False
    assert serie_a["claims_statistics_and_full_odds_free"] is True
    assert quality["minimum_plan_label"] == "Pro and Ultra"
    assert quality["season_2026_27"]["fixtures"] == 130
    assert quality["season_2026_27"]["finished"] == 130
    assert quality["season_2026_27"]["corners_percent"] == 100
    assert quality["season_2026_27"]["cards_percent"] == 100
    assert m["free_plan"]["free_match_statistics_entitlement_verified"] is False
    assert m["research_decision"] == "HOLD_UNVERIFIED_FREE_STATISTICS_AND_CURRENT_QUOTE_TIMESTAMP"
    assert m["automated_capture_authorized"] is False
    assert m["frozen_inference_authorized"] is False
    assert m["integration_allowed"] is False
    assert m["provider_api_calls"] == 0
    assert m["provider_data_downloads"] == 0


def test_current_fixture_endpoints_do_not_prove_free_plan_statistics_access():
    e = manifest()["latest_official_recheck"]["endpoints"]
    assert e["fixture_detail"]["documented_full_time_fields"] == ["goals", "corners", "cards"]
    assert e["fixture_detail"]["plan_entitlement_documented"] is False
    assert e["fixture_events"]["documented_event_types"] == [
        "goal", "corner", "yellow_card", "red_card", "period_score"
    ]
    assert e["fixture_events"]["plan_entitlement_documented"] is False
    assert e["fixture_statistics"]["describes_live_match_statistics"] is True
    assert e["fixture_statistics"]["does_not_document_full_time_goals_corners_cards"] is True
    assert e["corner_stats_product"]["statement"] == "From $5/mo"
    assert manifest()["research_decision"] == "HOLD_UNVERIFIED_FREE_STATISTICS_AND_CURRENT_QUOTE_TIMESTAMP"
