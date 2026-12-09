import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/open_matchday_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/OPEN_MATCHDAY_V2_SOURCE_AUDIT_20261209.md"
WORKFLOW = ROOT / ".github/workflows/v2-open-matchday-source-audit.yml"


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


def test_open_matchday_is_held_for_noncommercial_and_upstream_rights():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = manifest["source"]
    rights = manifest["rights_and_provenance"]
    assert manifest["decision"] == "HOLD_NONCOMMERCIAL_AND_UPSTREAM_RIGHTS_AND_ROW_LEVEL_PROVENANCE_UNRESOLVED"
    assert source["dataset_license"] == "CUSTOM_INFORMATIONAL_NON_COMMERCIAL_TERMS"
    assert source["noncommercial_only"] is True
    assert source["osi_approved_license_file_present"] is False
    assert source["no_sale_or_sublicensing"] is True
    assert source["provider_rights_remain_with_upstream_publishers"] is True
    assert rights["noncommercial_scope_confirmed"] is False
    assert rights["upstream_provider_rights_verified"] is False
    assert rights["automated_capture_scope_cleared"] is False
    assert rights["frozen_inference_scope_cleared"] is False
    assert rights["ai_training_scope_cleared"] is False
    assert rights["public_artifact_upload_cleared"] is False
    assert rights["authorization_evidence"] is None


def test_per_row_source_is_not_misrepresented_as_point_in_time_provenance():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = manifest["source"]
    assert source["per_row_winning_provider_field"] is True
    assert source["per_field_upstream_mapping"] is False
    assert source["per_record_first_observed_timestamp"] is False
    assert source["per_record_correction_timestamp"] is False
    assert source["release_level_build_timestamp_documented"] is True
    assert source["release_level_data_sha256_manifest_documented"] is False
    assert source["release_signature_documented"] is False


def test_serie_a_coverage_is_only_metadata_and_not_row_level_proof():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = manifest["source"]
    assert source["published_build_generated_utc"] == "2026-12-08T10:30:47Z"
    assert source["serie_a_latest_date_in_build_summary"] == "2026-12-07"
    assert source["serie_a_results_row_count_metadata_only"] == 140
    assert source["serie_a_fixture_row_count_metadata_only"] == 240
    assert source["overall_match_statistics_coverage_approx_percent"] == 19
    assert source["serie_a_row_level_field_coverage_verified"] is False
    assert source["exact_original_v2_feature_builder_parity_verified"] is False


def test_no_dataset_rows_or_protected_2026_27_outcomes_were_used():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["evidence_boundary"] == {
        "documentation_only_review": True,
        "dataset_assets_downloaded": False,
        "results_rows_opened": False,
        "fixtures_rows_opened": False,
        "goals_rows_opened": False,
        "match_pages_opened": False,
        "2026_27_outcome_rows_read": False,
        "feature_calculation_run": False,
        "inference_run": False,
    }
    text = AUDIT.read_text(encoding="utf-8")
    assert "HOLD_NONCOMMERCIAL_AND_UPSTREAM_RIGHTS_AND_ROW_LEVEL_PROVENANCE_UNRESOLVED" in text
    assert "No dataset CSV, match page, or outcome-bearing row was opened" in text


def test_audit_workflow_is_offline_and_branch_scoped():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "schedule:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "The Odds API" not in workflow
    assert "upload-artifact" not in workflow
    assert "curl " not in workflow
    assert "research/v2-continuity-refresh-20261207-run11" in workflow
