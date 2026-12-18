import json
from pathlib import Path


CANDIDATE_PATH = (
    Path(__file__).resolve().parents[1]
    / "research"
    / "source_rights"
    / "footballapi_org_candidate.json"
)


def test_footballapi_org_complimentary_tier_is_not_admissible_for_original_serie_a_v2():
    candidate = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))

    assert candidate["decision"]["status"] == "HOLD_NOT_APPLICABLE_TO_SERIE_A_FREE_TIER"
    assert candidate["v2_compatibility"]["original_primary_league"] == "SERIE_A"
    assert candidate["v2_compatibility"]["free_tier_covers_original_primary_league"] is False
    assert candidate["v2_compatibility"]["eligible_for_v2_source_capture"] is False
    assert candidate["v2_compatibility"]["eligible_for_v2_inference"] is False
    assert candidate["v2_compatibility"]["eligible_for_v2_training"] is False

    access = candidate["access"]
    assert access["complimentary_competitions"] == ["Premier League"]
    assert access["serie_a_access"] == "membership_required"
    assert access["api_key_requested"] is False
    assert access["api_requests_made"] == 0
    assert access["paid_requests_made"] == 0

    rights = candidate["rights"]
    assert rights["terms_allow_use_in_own_work_apps_and_sites"] is True
    assert rights["terms_prohibit_raw_data_resale_or_redistribution"] is True
    assert rights["terms_prohibit_bulk_download_to_rebuild_collection"] is True
    assert rights["terms_prohibit_building_competing_product"] is True
    assert rights["football_ai_intended_inference_authorization"] is None
    assert rights["ai_training_authorization"] is None
    assert rights["commercial_use_authorization"] is None
    assert rights["raw_data_bulk_archive_authorization"] is False

    provenance = candidate["provenance"]
    assert provenance["response_level_data_as_of_example_documented"] is True
    assert provenance["per_record_first_observed_at_documented"] is False
    assert provenance["field_correction_history_documented"] is False
    assert provenance["source_before_quote_proven"] is False

    fields = set(candidate["field_coverage"]["documented_fields"])
    assert {"shots", "shots_on_target", "corners", "fouls", "yellow_cards", "red_cards"} <= fields
    assert candidate["field_coverage"]["exact_frozen_19_feature_mapping_validated"] is False
    assert candidate["field_coverage"]["serie_a_match_stats_available_on_complimentary_key"] is False

    scope = candidate["audit_scope"]
    assert scope["account_created"] is False
    assert scope["api_key_requested"] is False
    assert scope["api_requests_made"] == 0
    assert scope["data_downloaded"] is False
    assert scope["supabase_reads"] == 0
    assert scope["supabase_writes"] == 0
    assert scope["paid_api_calls"] == 0
    assert scope["protected_2026_27_outcomes_read"] == 0
