import json
from pathlib import Path


CANDIDATE_PATH = (
    Path(__file__).resolve().parents[1]
    / "research"
    / "source_rights"
    / "footystats_api_v2_candidate.json"
)


def test_footystats_free_plan_is_not_admissible_for_original_serie_a_v2():
    candidate = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))

    assert candidate["candidate_id"] == "FOOTYSTATS_SOCCER_STATS_API"
    assert candidate["decision"]["status"] == "HOLD_NOT_APPLICABLE_TO_SERIE_A_FREE_TIER"

    access = candidate["access"]
    assert access["free_plan_price"] == 0
    assert access["free_plan_max_leagues"] == 1
    assert access["free_plan_league"] == "Premier League"
    assert access["free_plan_season_scope"] == "past seasons up to 2025/26"
    assert access["free_plan_covers_serie_a"] is False
    assert access["free_plan_covers_serie_a_2026_27"] is False
    assert access["account_created"] is False
    assert access["api_key_requested"] is False
    assert access["api_requests_made"] == 0
    assert access["paid_requests_made"] == 0

    rights = candidate["rights"]
    assert rights["api_terms_allow_use_in_own_apps_and_sites"] is True
    assert rights["api_faq_allows_ai_ml_and_prediction_model_use"] is True
    assert rights["api_faq_allows_storage_in_own_database"] is True
    assert rights["raw_data_resale_or_redistribution_allowed"] is False
    assert rights["football_ai_serie_a_free_tier_authorization"] is False

    provenance = candidate["provenance"]
    assert provenance["per_record_first_observed_timestamp_documented"] is False
    assert provenance["field_correction_history_documented"] is False
    assert provenance["source_before_quote_proven"] is False

    compatibility = candidate["v2_compatibility"]
    assert compatibility["original_primary_league"] == "SERIE_A"
    assert compatibility["free_tier_covers_original_primary_league"] is False
    assert compatibility["eligible_for_v2_source_capture"] is False
    assert compatibility["eligible_for_v2_inference"] is False
    assert compatibility["eligible_for_v2_training"] is False

    scope = candidate["audit_scope"]
    assert scope["account_created"] is False
    assert scope["api_key_requested"] is False
    assert scope["api_requests_made"] == 0
    assert scope["data_downloaded"] is False
    assert scope["supabase_reads"] == 0
    assert scope["supabase_writes"] == 0
    assert scope["supabase_ddl"] == 0
    assert scope["paid_api_calls"] == 0
    assert scope["protected_2026_27_outcomes_read"] == 0
    assert scope["main_updated"] is False
    assert scope["production_pickle_changed"] is False
