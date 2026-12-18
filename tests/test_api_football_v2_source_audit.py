import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/api_football_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/API_FOOTBALL_V2_SOURCE_AUDIT_20261210.md"
WORKFLOW = ROOT / ".github/workflows/v2-api-football-source-audit.yml"
BRANCH = "research/v2-api-football-free-source-audit-20261210-run11"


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


def test_free_tier_limit_and_serie_a_entitlement_are_not_overstated():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    free = manifest["source"]["free_plan"]
    assert free["price_usd_per_month"] == 0
    assert free["requests_per_day"] == 100
    assert free["requests_per_minute"] == 10
    assert free["seasons_limited"] is True
    assert free["free_season_start_years_as_of_2026"] == [2022, 2023, 2024]
    assert free["free_season_window_published_at"] == "2026-10-26"
    assert free["free_season_window_reference"] == "https://www.api-football.com/news/post/how-to-get-all-data-from-a-league-with-api-football"
    assert free["italy_serie_a_listed_on_public_coverage_page"] is True
    assert free["current_2026_27_serie_a_free_entitlement"] == "NOT_INCLUDED_BY_DOCUMENTED_YEAR_WINDOW"
    assert free["previous_2025_26_serie_a_free_entitlement"] == "NOT_INCLUDED_BY_DOCUMENTED_YEAR_WINDOW"
    assert manifest["decision"] == "HOLD_FREE_PLAN_EXCLUDES_CURRENT_AND_PREVIOUS_SERIE_A_SEASONS_AND_RIGHTS_UNRESOLVED"


def test_documented_fixture_schema_is_not_claimed_as_exact_v2_parity():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    schema = manifest["source"]["fixture_schema"]
    assert schema["fixture_id_stable"] is True
    assert schema["goals_documented"] is True
    assert "Corner Kicks" in schema["per_fixture_statistics_documented"]
    assert "Yellow Cards" in schema["per_fixture_statistics_documented"]
    assert "Red Cards" in schema["per_fixture_statistics_documented"]
    assert schema["multi_fixture_ids_max"] == 20
    assert schema["coverage_true_guarantees_100_percent"] is False
    assert schema["exact_original_v2_19_feature_parity_verified"] is False
    assert schema["serie_a_2026_27_field_completeness_verified"] is False


def test_request_budget_is_only_an_unmeasured_estimate():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    budget = manifest["source"]["estimated_request_budget"]
    assert budget["estimated_calls"] == 6
    assert budget["free_daily_limit"] == 100
    assert budget["measured"] is False
    assert budget["decision_use"] == "feasibility estimate only; not permission or live proof"


def test_rights_and_storage_remain_default_deny():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    assert rights["data_resale_permitted"] is False
    assert rights["internal_ai_ml_research_permission_documented"] is False
    assert rights["frozen_model_inference_permission_documented"] is False
    assert rights["durable_private_storage_or_retention_permission_documented"] is False
    assert rights["public_raw_data_artifact_permission_documented"] is False
    assert rights["third_party_competition_rights_cleared"] is False
    assert rights["provider_issued_project_authorization"] is False
    assert rights["automated_source_capture_allowed_for_this_project"] is False
    assert rights["frozen_inference_allowed_for_this_project"] is False
    assert rights["ai_training_allowed_for_this_project"] is False
    assert rights["authorization_evidence"] is None


def test_source_before_quote_requires_local_receipt_provenance_and_no_upstream_claim():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    schema = manifest["source"]["fixture_schema"]
    assert rights["source_before_quote_local_receipt_sha_feasible"] is True
    assert rights["upstream_first_publication_and_correction_history_documented"] is False
    assert schema["per_record_first_observed_timestamp_documented"] is False
    assert schema["per_record_correction_timestamp_documented"] is False


def test_no_provider_access_or_protected_outcome_use():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["evidence_boundary"] == {
        "documentation_only_review": True,
        "account_or_key_created": False,
        "api_requests_made": False,
        "free_quota_used": 0,
        "paid_plan_or_provider_credit_used": False,
        "dataset_assets_downloaded": False,
        "match_rows_opened": False,
        "2026_27_outcome_rows_read": False,
        "feature_calculation_run": False,
        "inference_run": False,
        "supabase_accessed": False,
        "main_updated": False,
        "production_pickle_changed": False,
    }
    text = AUDIT.read_text(encoding="utf-8")
    assert "HOLD_FREE_PLAN_EXCLUDES_CURRENT_AND_PREVIOUS_SERIE_A_SEASONS_AND_RIGHTS_UNRESOLVED" in text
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
