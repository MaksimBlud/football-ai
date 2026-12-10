import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/footystats_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/FOOTYSTATS_V2_SOURCE_AUDIT_20261210.md"
WORKFLOW = ROOT / ".github/workflows/v2-footystats-source-audit.yml"
BRANCH = "research/v2-footystats-free-tier-audit-20261210-run11"


def test_original_v2_candidate_is_unchanged():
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


def test_free_tier_does_not_cover_current_serie_a():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    free = manifest["source"]["free_plan"]
    assert free["maximum_leagues"] == "Premier League only, old seasons"
    assert free["requests_per_hour"] == 180
    assert free["api_endpoints"] == "limited"
    assert free["current_serie_a_access"] is False
    assert free["current_2026_27_serie_a_access"] is False
    assert manifest["decision"] == "HOLD_NO_FREE_CURRENT_SERIE_A_ACCESS_AND_NO_PROJECT_SUBSCRIPTION"


def test_paid_plan_is_not_treated_as_authorized():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    paid = manifest["source"]["paid_plan"]
    rights = manifest["rights_and_provenance"]
    assert paid["hobby_price_gbp_per_month"] == 29.99
    assert paid["hobby_league_limit"] == 50
    assert rights["provider_issued_project_subscription_or_key"] is False
    assert rights["automated_source_capture_allowed_for_this_project"] is False
    assert rights["frozen_inference_allowed_for_this_project"] is False
    assert rights["ai_training_allowed_for_this_project"] is False
    assert rights["authorization_evidence"] is None


def test_api_rights_are_not_confused_with_public_redistribution():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    assert rights["api_data_use_for_ai_models_permitted_by_faq"] is True
    assert rights["api_data_storage_in_own_database_permitted_by_faq"] is True
    assert rights["retention_after_subscription_cancellation_permitted_by_faq"] is True
    assert rights["raw_api_data_redistribution_permitted"] is False
    assert rights["public_raw_artifact_upload_permitted"] is False
    assert rights["api_automated_access_excluded_from_site_scraping_prohibition"] is True


def test_match_schema_supports_asof_but_not_full_point_in_time_proof():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    match = manifest["source"]["match_endpoint"]
    assert match["path"] == "/league-matches"
    assert "complete" in match["status_values_documented"]
    assert match["max_time_query_parameter_supported"] is True
    assert match["per_record_first_observed_timestamp_documented"] is False
    assert match["per_record_correction_timestamp_documented"] is False
    assert match["exact_original_v2_19_feature_parity_verified"] is False
    assert match["serie_a_field_completeness_verified"] is False
    assert "team_a_corners" in match["documented_match_fields"]
    assert "team_a_shotsOnTarget" in match["documented_match_fields"]
    assert "team_a_yellow_cards" in match["documented_match_fields"]


def test_no_provider_access_or_protected_outcome_use():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["evidence_boundary"] == {
        "documentation_only_review": True,
        "example_api_key_used": False,
        "api_requests_made": False,
        "account_or_key_created": False,
        "dataset_assets_downloaded": False,
        "match_rows_opened": False,
        "2026_27_outcome_rows_read": False,
        "feature_calculation_run": False,
        "inference_run": False,
        "supabase_accessed": False,
        "paid_plan_or_provider_credit_used": False,
    }
    text = AUDIT.read_text(encoding="utf-8")
    assert "HOLD_NO_FREE_CURRENT_SERIE_A_ACCESS_AND_NO_PROJECT_SUBSCRIPTION" in text
    assert "No account/key was created" in text


def test_source_audit_workflow_is_offline_and_branch_scoped():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "schedule:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "The Odds API" not in workflow
    assert "upload-artifact" not in workflow
    assert "curl " not in workflow
    assert BRANCH in workflow
