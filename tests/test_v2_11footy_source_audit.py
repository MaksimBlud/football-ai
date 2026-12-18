import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/11footy_dataset_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/11FOOTY_DATASET_V2_SOURCE_AUDIT_20261209.md"
WORKFLOW = ROOT / ".github/workflows/v2-11footy-source-audit.yml"


def test_candidate_is_the_unchanged_original_v2_contract():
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
    assert candidate["opened_2026_27_outcomes_used"] is False


def test_11footy_candidate_is_explicitly_held():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["decision"] == "HOLD_RESEARCH_ONLY_NOT_INTEGRABLE"
    assert manifest["source"]["dataset_license"] == "CC BY-NC 4.0"
    assert manifest["source"]["noncommercial_only"] is True
    assert manifest["source"]["upstream_provider_names_disclosed"] is False
    assert manifest["source"]["per_record_first_observed_timestamp"] is False
    assert manifest["source"]["per_record_correction_timestamp"] is False
    assert manifest["source"]["release_sha256_manifest_published"] is True
    assert manifest["source"]["release_signature_asset_published"] is True
    assert manifest["source"]["release_signature_verified"] is False
    assert manifest["rights_and_provenance"]["project_noncommercial_scope_confirmed"] is False
    assert manifest["rights_and_provenance"]["upstream_provider_rights_verified"] is False
    assert manifest["rights_and_provenance"]["automated_capture_scope_cleared"] is False
    assert manifest["rights_and_provenance"]["frozen_inference_scope_cleared"] is False
    assert manifest["rights_and_provenance"]["public_artifact_upload_cleared"] is False
    assert manifest["rights_and_provenance"]["authorization_evidence"] is None


def test_schema_mapping_is_not_misrepresented_as_observed_coverage():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    mapping = manifest["schema_level_feature_mapping"]
    assert mapping["possible_original_v2_input_coverage"] is True
    assert mapping["row_level_19_feature_coverage_verified"] is False
    assert mapping["exact_original_v2_feature_builder_parity_verified"] is False


def test_no_dataset_rows_or_protected_outcomes_were_used():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    boundary = manifest["evidence_boundary"]
    assert boundary == {
        "dataset_assets_downloaded": False,
        "dataset_rows_opened": False,
        "2026_27_outcome_rows_read": False,
        "feature_calculation_run": False,
        "inference_run": False,
    }
    assert "HOLD_RESEARCH_ONLY_NOT_INTEGRABLE" in AUDIT.read_text(encoding="utf-8")


def test_audit_workflow_is_offline_only_and_branch_scoped():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "schedule:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "The Odds API" not in workflow
    assert "upload-artifact" not in workflow
    assert "curl " not in workflow
    assert "research/v2-continuity-refresh-20261207-run11" in workflow
