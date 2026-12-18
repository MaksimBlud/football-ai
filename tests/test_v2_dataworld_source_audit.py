import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/source_rights/dataworld_v2_candidate.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
AUDIT = ROOT / "research/DATAWORLD_SPORTS_V2_SOURCE_AUDIT_20261211.md"
WORKFLOW = ROOT / ".github/workflows/v2-11footy-source-audit.yml"


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def test_dataworld_is_not_misrepresented_as_a_free_continuous_source():
    manifest = load_manifest()
    source = manifest["source"]

    assert manifest["decision"] == "HOLD_NO_FREE_CONTINUOUS_SOURCE_AUTHORIZED"
    assert source["free_sample_license_scope_explicit"] is False
    assert source["free_sample_exact_date_span_documented"] is False
    assert source["published_current_season_snapshot_price_usd"] == 12
    assert source["purchased_file_new_matches_after_purchase_included"] is False
    assert source["newer_build_requires_new_purchase"] is True


def test_purchased_terms_do_not_clear_public_data_product_or_upstream_rights():
    manifest = load_manifest()
    source = manifest["source"]

    assert "own models" in source["purchased_file_license"]
    assert source["purchased_file_redistribution_allowed"] is False
    assert source["purchased_file_competing_data_product_allowed"] is False
    assert source["upstream_provider_names_disclosed_on_public_pages"] is False
    assert source["public_terms_state_not_affiliated_or_licensed_by_upstream"] is True


def test_schema_mapping_is_not_misrepresented_as_feature_parity():
    manifest = load_manifest()
    compatibility = manifest["feature_compatibility"]

    assert compatibility["schema_level_mapping_possible"] is True
    assert compatibility["original_feature_count"] == 19
    assert compatibility["per_fixture_19_feature_completeness_verified"] is False
    assert compatibility["exact_original_v2_field_definition_parity_verified"] is False
    assert compatibility["historical_training_archive_2016_17_to_2025_26_available_as_free_product"] is False
    assert compatibility["odds_or_market_quotes_provided"] is False


def test_source_before_quote_and_sha_are_not_claimed_without_a_capture():
    manifest = load_manifest()
    source = manifest["source"]
    evidence = manifest["evidence_boundary"]

    assert source["source_before_quote_proven"] is False
    assert source["per_record_first_observed_timestamp_documented"] is False
    assert source["per_record_correction_timestamp_documented"] is False
    assert source["public_sha256_manifest_verified"] is False
    assert evidence == {
        "free_sample_downloaded": False,
        "paid_product_purchased": False,
        "dataset_assets_downloaded": False,
        "dataset_rows_opened": False,
        "provider_api_requested": False,
        "supabase_accessed": False,
        "feature_calculation_run": False,
        "inference_run": False,
        "target_outcomes_read": False,
    }


def test_frozen_original_candidate_and_safety_boundary_are_unchanged():
    manifest = load_manifest()
    candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
    frozen = manifest["candidate"]

    assert candidate["experiment_id"] == frozen["experiment_id"]
    assert candidate["artifact_sha256"] == frozen["artifact_sha256"]
    assert len(candidate["features"]) == frozen["feature_count"] == 19
    assert len(candidate["weights"]) == frozen["weights_shape"][0] == 20
    assert all(len(row) == frozen["weights_shape"][1] for row in candidate["weights"])
    assert candidate["active_lambda"] == frozen["active_lambda"] == 0.0
    assert candidate["shadow_residual_lambda"] == frozen["shadow_residual_lambda"] == 1.0
    assert candidate["stability_gate_passed"] is False
    assert candidate["automatic_promotion"] is False
    assert candidate["opened_2026_27_outcomes_used"] is False
    assert "HOLD_NO_FREE_CONTINUOUS_SOURCE_AUTHORIZED" in AUDIT.read_text(encoding="utf-8")


def test_audit_workflow_is_offline_only():
    workflow = WORKFLOW.read_text(encoding="utf-8")

    assert "schedule:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "The Odds API" not in workflow
    assert "upload-artifact" not in workflow
    assert "curl " not in workflow
