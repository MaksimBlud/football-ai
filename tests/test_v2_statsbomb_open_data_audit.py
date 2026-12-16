import json
from pathlib import Path


CANDIDATE_PATH = (
    Path(__file__).resolve().parents[1]
    / "research"
    / "source_rights"
    / "statsbomb_open_data_candidate.json"
)


def test_statsbomb_candidate_remains_fail_closed_for_original_v2():
    candidate = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))

    assert candidate["decision"]["status"] == "HOLD"
    assert candidate["decision"]["eligible_for_v2_source_capture"] if "eligible_for_v2_source_capture" in candidate["decision"] else True
    assert candidate["v2_compatibility"]["eligible_for_v2_source_capture"] is False
    assert candidate["v2_compatibility"]["eligible_for_v2_inference"] is False
    assert candidate["v2_compatibility"]["eligible_for_v2_training"] is False

    rights = candidate["rights"]
    assert rights["authorization"] is None
    assert rights["user_agreement_reviewed"] is False
    assert rights["upstream_rights_verified"] is False
    assert rights["ai_training_authorization"] is None
    assert rights["commercial_use_authorization"] is None
    assert rights["raw_data_redistribution_authorization"] is None
    assert candidate["repository_metadata"]["license_spdx_id"] == "NOASSERTION"

    provenance = candidate["provenance"]
    assert provenance["first_observed_at_per_match_available"] is False
    assert provenance["last_updated_is_first_observed"] is False
    assert provenance["source_before_quote_proven"] is False

    coverage = candidate["coverage"]
    assert coverage["mens_serie_a"]["season_2026_27_available"] is False
    assert coverage["mens_serie_a"]["complete_2016_17_through_2025_26_panel"] is False
    seasons = coverage["mens_serie_a"]["seasons"]
    assert [(row["season"], row["matches"]) for row in seasons] == [
        ("2015/2016", 380),
        ("1986/1987", 1),
    ]
    assert coverage["womens_serie_a_2023_24"]["matches"] == 130
    assert coverage["womens_serie_a_2023_24"]["not_eligible_for_mens_primary_cohort"] is True

    scope = candidate["audit_scope"]
    assert scope["event_or_lineup_files_downloaded"] is False
    assert scope["bulk_parquet_release_downloaded"] is False
    assert scope["data_ingested_into_football_ai"] is False
    assert scope["supabase_writes"] == 0
    assert scope["paid_api_calls"] == 0
    assert scope["protected_2026_27_outcomes_read"] == 0
