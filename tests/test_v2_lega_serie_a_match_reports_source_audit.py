import json
from pathlib import Path


CANDIDATE_PATH = (
    Path(__file__).resolve().parents[1]
    / "research"
    / "source_rights"
    / "lega_serie_a_match_reports_v2_candidate.json"
)


def test_lega_serie_a_reports_remain_denied_without_written_permission():
    candidate = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))

    assert candidate["candidate_id"] == "LEGA_SERIE_A_OFFICIAL_MATCH_REPORTS"
    assert candidate["decision"]["status"] == "HOLD_WRITTEN_PERMISSION_REQUIRED"

    rights = candidate["rights"]
    assert rights["official_tools_use_scope"] == "personal_and_non_commercial_only"
    assert rights["extraction_or_reuse_without_express_written_consent_prohibited"] is True
    assert rights["data_mining_robots_or_similar_extraction_tools_prohibited_without_written_consent"] is True
    assert rights["written_permission_for_football_ai"] is None
    assert rights["automated_capture_authorization"] is False
    assert rights["ai_inference_authorization"] is None
    assert rights["ai_training_authorization"] is None
    assert rights["commercial_use_authorization"] is None
    assert rights["upstream_provider_rights_verified"] is False

    provenance = candidate["provenance"]
    assert provenance["per_match_first_observed_timestamp_documented"] is False
    assert provenance["per_field_first_observed_timestamp_documented"] is False
    assert provenance["last_update_is_not_first_observed"] is True
    assert provenance["correction_or_revision_history_documented"] is False
    assert provenance["source_before_quote_proven"] is False

    compatibility = candidate["v2_compatibility"]
    assert compatibility["candidate_sha256"] == "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    assert compatibility["feature_count"] == 19
    assert compatibility["weights_shape"] == [20, 2]
    assert compatibility["active_lambda"] == 0
    assert compatibility["shadow_residual_lambda"] == 1
    assert compatibility["eligible_for_v2_source_capture"] is False
    assert compatibility["eligible_for_v2_inference"] is False
    assert compatibility["eligible_for_v2_training"] is False

    scope = candidate["audit_scope"]
    assert scope["match_report_pdfs_downloaded"] is False
    assert scope["2026_2027_match_report_contents_opened"] is False
    assert scope["match_rows_or_statistics_read"] is False
    assert scope["dataset_rows_downloaded"] is False
    assert scope["api_requests_made"] == 0
    assert scope["supabase_reads"] == 0
    assert scope["supabase_writes"] == 0
    assert scope["supabase_ddl"] == 0
    assert scope["paid_api_calls"] == 0
    assert scope["protected_2026_27_outcomes_read_or_scored"] == 0
    assert scope["production_pickle_changed"] is False
    assert scope["main_updated"] is False
