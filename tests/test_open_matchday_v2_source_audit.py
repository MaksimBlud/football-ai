import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/open_matchday_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/OPEN_MATCHDAY_V2_SOURCE_AUDIT_20261212.md"
WORKFLOW = ROOT / ".github/workflows/v2-open-matchday-source-audit.yml"
BRANCH = "research/v2-open-matchday-source-audit-20261212-run11"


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


def test_open_matchday_serie_a_coverage_is_only_a_candidate_claim():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = manifest["source"]
    assert source["reviewed_commit_sha"] == "13ff67568fb58b8920f7c1615ae6420066c10149"
    assert source["serie_a_folder"] == "ITA_1_serie-a"
    assert source["serie_a_sources"] == ["fixturedownload", "ESPN", "fd.co.uk"]
    assert source["refresh"]["stated_cadence"] == "daily at 00:00 UTC via GitHub Actions"
    assert source["schema"]["exact_serie_a_per_fixture_coverage_verified"] is False
    assert source["schema"]["exact_original_v2_19_feature_parity_verified"] is False
    assert source["schema"]["stats_coverage_claims"]["shots_fouls_cards"] == "approximately 19% of result rows"


def test_feature_source_and_time_provenance_are_not_overclaimed():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    schema = manifest["source"]["schema"]
    assert schema["row_source_field_semantics"] == "winning provider for the row; no documented per-field provenance"
    assert schema["per_record_first_observed_timestamp_documented"] is False
    assert schema["per_record_correction_timestamp_documented"] is False
    assert "fixed CET-1" in schema["summer_kickoff_time_warning"]


def test_noncommercial_compilation_terms_do_not_clear_upstream_rights():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    assert "non-commercial" in rights["compilation_use_scope"]
    assert rights["noncommercial_public_display_permitted_by_compilation_terms"] is True
    assert rights["commercial_use_permitted"] is False
    assert rights["upstream_rights_remain_with_publishers"] is True
    assert rights["third_party_upstream_rights_cleared"] is False
    assert rights["automated_source_capture_permission_documented"] is False
    assert rights["frozen_model_inference_permission_documented"] is False
    assert rights["ai_model_training_permission_documented"] is False
    assert rights["durable_private_raw_storage_retention_permission_documented"] is False
    assert rights["provider_issued_authorization"] is None


def test_local_source_before_quote_hash_is_not_upstream_first_seen_evidence():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rights = manifest["rights_and_provenance"]
    assert rights["local_source_before_quote_receipt_sha_feasible"] is True
    assert rights["local_source_before_quote_receipt_sha_tested"] is False
    assert rights["upstream_first_publication_and_correction_history_documented"] is False


def test_no_provider_or_protected_outcome_access_occurred():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    boundary = manifest["evidence_boundary"]
    for field in (
        "source_csv_or_dataset_asset_downloaded", "dataset_rows_opened",
        "account_or_api_key_created", "api_requests_made", "provider_contacted",
        "paid_provider_or_odds_api_used", "feature_calculation_run", "model_inference_run",
        "target_outcomes_read", "supabase_accessed", "supabase_written", "main_updated",
        "production_pickle_changed", "frozen_candidate_changed",
        "model_weights_or_contract_changed", "schedule_changed",
    ):
        assert boundary[field] is False
    assert manifest["decision"] == "HOLD_NONCOMMERCIAL_SCOPE_UPSTREAM_RIGHTS_FEATURE_COVERAGE_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED"
    assert "No source CSV" in AUDIT.read_text(encoding="utf-8")


def test_audit_workflow_is_offline_and_branch_scoped():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert BRANCH in workflow
    assert "schedule:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "The Odds API" not in workflow
    assert "upload-artifact" not in workflow
    assert "curl " not in workflow
