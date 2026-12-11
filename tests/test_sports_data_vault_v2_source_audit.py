import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/sports_data_vault_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/SPORTS_DATA_VAULT_V2_SOURCE_AUDIT_20261211.md"
WORKFLOW = ROOT / ".github/workflows/v2-sports-data-vault-source-audit.yml"
BRANCH = "research/v2-sports-data-vault-free-sample-audit-20261211-run11"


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


def test_free_sample_is_not_misrepresented_as_full_season_history():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    sample = manifest["source"]["free_sample"]
    full = manifest["source"]["full_current_season"]
    assert sample["price_usd"] == 0
    assert sample["stated_window_days"] == 7
    assert sample["stated_size_mb"] == 9.9
    assert sample["includes_full_season_history"] is False
    assert sample["exact_serie_a_coverage_verified"] is False
    assert full["single_season_price_usd"] == 19
    assert full["monthly_price_usd"] == 10
    assert full["full_archive_price_usd"] == 99
    assert full["published_match_stats_rows"] == 29778
    assert manifest["decision"] == "HOLD_FREE_SAMPLE_SCOPE_AND_AUTOMATION_RIGHTS_AND_HISTORY_COVERAGE_UNVERIFIED"


def test_feature_schema_is_only_a_candidate_not_exact_v2_parity():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    schema = manifest["source"]["schema"]
    assert schema["matches_include_kickoff_utc_and_full_time_score"] is True
    assert schema["match_stats_include_corners_and_cards"] is True
    assert schema["top_five_league_coverage_back_to"] == "2025-08"
    assert schema["all_competition_coverage_from"] == "2026-09"
    assert schema["exact_serie_a_per_fixture_coverage_verified"] is False
    assert schema["exact_original_v2_19_feature_parity_verified"] is False
    assert schema["per_record_first_observed_timestamp_documented"] is False
    assert schema["per_record_correction_timestamp_documented"] is False


def test_rights_and_automation_remain_default_deny():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    assert rights["data_page_claims_single_user_research_use"] is True
    assert rights["data_page_prohibits_redistribution_resale_public_rehosting"] is True
    assert rights["free_sample_specific_license_scope_explicit"] is False
    assert rights["internal_ai_ml_research_permission_documented"] is False
    assert rights["frozen_model_inference_permission_documented"] is False
    assert rights["durable_private_raw_storage_retention_permission_documented"] is False
    assert rights["automated_daily_capture_permission_documented"] is False
    assert rights["third_party_upstream_rights_cleared"] is False
    assert rights["authorization_evidence"] is None


def test_local_source_before_quote_receipt_is_not_claimed_as_upstream_provenance():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    assert rights["source_before_quote_local_receipt_sha_feasible"] is True
    assert rights["source_before_quote_local_receipt_sha_tested"] is False
    assert rights["upstream_first_publication_and_correction_history_documented"] is False


def test_no_provider_or_protected_outcome_access_occurred():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    evidence = manifest["evidence_boundary"]
    assert evidence["account_or_key_created"] is False
    assert evidence["api_requests_made"] is False
    assert evidence["free_sample_downloaded"] is False
    assert evidence["paid_plan_or_provider_credit_used"] is False
    assert evidence["dataset_assets_downloaded"] is False
    assert evidence["match_rows_opened"] is False
    assert evidence["feature_calculation_run"] is False
    assert evidence["inference_run"] is False
    assert evidence["supabase_accessed"] is False
    assert evidence["target_outcomes_read"] is False
    assert evidence["main_updated"] is False
    assert evidence["production_pickle_changed"] is False
    text = AUDIT.read_text(encoding="utf-8")
    assert "HOLD_FREE_SAMPLE_SCOPE_AND_AUTOMATION_RIGHTS_AND_HISTORY_COVERAGE_UNVERIFIED" in text
    assert "No account, sample download" in text


def test_source_audit_workflow_is_offline_and_branch_scoped():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "schedule:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "The Odds API" not in workflow
    assert "upload-artifact" not in workflow
    assert "curl " not in workflow
    assert BRANCH in workflow
