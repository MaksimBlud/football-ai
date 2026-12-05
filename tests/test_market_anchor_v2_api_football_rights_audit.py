import json
from pathlib import Path


MANIFEST = Path("experiments/market_anchor_1x2_v2_api_football_rights_manifest.json")


def load():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def test_audit_is_for_the_unchanged_original_v2_candidate():
    data = load()
    frozen = data["frozen_v2_contract"]
    assert frozen["experiment_id"] == "MARKET_ANCHOR_1X2_V2"
    assert frozen["candidate_sha256"] == (
        "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    )
    assert frozen["feature_count"] == 19
    assert frozen["corner_derived_feature_count"] == 6
    assert frozen["weight_matrix_shape"] == [20, 2]
    assert frozen["active_lambda"] == 0.0
    assert frozen["shadow_residual_lambda"] == 1.0
    assert frozen["stability_gate_passed"] is False
    assert frozen["automatic_promotion"] is False
    assert frozen["outcome_read_gate_completed_primary_events"] == 30
    assert frozen["outcome_read_gate_open"] is False


def test_free_quota_is_recorded_without_authorizing_api_use():
    data = load()
    free = data["free_plan"]
    assert free["monthly_price_usd"] == 0
    assert free["requests_per_day"] == 100
    assert free["requests_per_minute"] == 10
    assert free["season_access"] == "LIMITED_BUT_UNSPECIFIED_ON_REVIEWED_PRICING_PAGE"
    assert data["operations"]["api_requests"] == 0
    assert data["operations"]["accounts_created"] == 0
    assert data["operations"]["keys_created"] == 0


def test_documented_statistics_do_not_claim_serie_a_field_coverage():
    data = load()
    surface = data["feature_surface"]
    assert surface["corner_statistics_documented"] is True
    assert surface["yellow_and_red_cards_documented"] is True
    assert surface["shots_on_goal_documented"] is True
    assert surface["italy_serie_a_listed"] is True
    assert surface["serie_a_2026_2027_field_level_coverage_authenticated"] is False
    assert surface["serie_a_2016_2026_historical_season_entitlement_authenticated"] is False
    assert surface["exact_19_feature_semantic_parity_authenticated"] is False


def test_rights_and_source_timestamp_gaps_keep_provider_on_hold():
    data = load()
    assert data["decision"] == "HOLD_INCOMPLETE_SEASON_COVERAGE_AND_UPSTREAM_RIGHTS"
    rights = data["rights"]
    assert rights["raw_data_resale_permitted"] is False
    assert rights["internal_ml_training_right_explicitly_granted"] is False
    assert rights["internal_ml_inference_right_explicitly_granted"] is False
    assert rights["private_raw_archive_retention_right_explicitly_granted"] is False
    assert rights["betting_platform_use_may_require_additional_licenses"] is True
    assert rights["written_permission_for_betting_related_ml_confirmed"] is False
    provenance = data["provenance"]
    assert provenance["upstream_first_observed_timestamp_documented"] is False
    assert provenance["per_field_correction_timestamp_documented"] is False
    assert provenance["source_before_quote_can_be_proven_from_published_metadata"] is False
    assert data["operations"]["integration_authorized"] is False


def test_api_football_is_statistics_only_and_does_not_replace_market_anchor():
    data = load()
    intended = data["intended_use"]
    assert intended["candidate_source_role"] == "LAGGED_MATCH_STATISTICS_ONLY"
    assert intended["api_football_odds_endpoint_used"] is False
    assert intended["existing_multibook_market_anchor_unchanged"] is True
    assert intended["feature_contract_substitution_permitted"] is False


def test_audit_is_offline_only_and_does_not_touch_production_or_outcomes():
    data = load()
    operations = data["operations"]
    assert operations["api_requests"] == 0
    assert operations["downloads"] == 0
    assert operations["supabase_reads"] == 0
    assert operations["supabase_writes"] == 0
    assert operations["protected_outcomes_read"] is False
    assert operations["features_calculated"] is False
    assert operations["inference_run"] is False
    assert operations["training_or_refit"] is False
    assert operations["paid_provider_calls"] == 0
    assert operations["schedule_added"] is False
    assert operations["production_pickle_changed"] is False
    assert operations["main_changed"] is False
