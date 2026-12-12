import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = json.loads(
    (ROOT / "research/source_rights/soccer_dataset_v2_candidate.json").read_text(
        encoding="utf-8"
    )
)


def test_original_market_anchor_v2_contract_is_unchanged():
    candidate = CANDIDATE["candidate"]
    assert candidate["experiment_id"] == "MARKET_ANCHOR_1X2_V2"
    assert candidate["artifact_sha256"] == (
        "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    )
    assert candidate["feature_count"] == 19
    assert candidate["weights_shape"] == [20, 2]
    assert candidate["active_lambda"] == 0
    assert candidate["shadow_residual_lambda"] == 1
    assert candidate["stability_gate_passed"] is False
    assert candidate["automatic_promotion"] is False


def test_candidate_remains_held_without_upstream_rights():
    assert CANDIDATE["decision"] == (
        "HOLD_UPSTREAM_RIGHTS_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED"
    )
    rights = CANDIDATE["rights_and_provenance"]
    assert rights["dataset_publisher_license_claim"] == "CC-BY-4.0"
    assert rights["upstream_rights_cleared"] is False
    assert rights["api_football_publication_or_redistribution_permission_documented"] is False
    assert rights["football_data_automated_ml_use_permission_documented"] is False
    assert rights["provider_issued_authorization"] is None


def test_candidate_cannot_pass_source_before_quote_or_sha_gate():
    source = CANDIDATE["source"]
    rights = CANDIDATE["rights_and_provenance"]
    assert source["reviewed_commit_sha"] == (
        "af71e692edbda9e4697ce1bda2e06b551f3a0052"
    )
    assert source["reviewed_commit_sha_verified"] is True
    assert source["reviewed_commit_date_utc"] == "2026-07-05T07:52:32Z"
    assert source["reviewed_file_blob_shas_verified"] is True
    assert source["reviewed_file_blob_shas"] == {
        "README.md": "7a893bb3ef14290ba99d62d3ea9ce0e2febe2c10",
        "docs/data_dictionary.md": "6e62c290e47b6fe0f8d25461a841ca3343668070",
        "docs/PIPELINE.md": "2a69242f16b7909fb6e5ebdf4fe9b2efd335c1e6",
        "QUALITY_REPORT.md": "806e78b0b9694951c371c452e33a81eefef72166",
        "LICENSE": "ed5575539ae83318a6726b0866b110a5e6b9737b",
    }
    assert source["schema"]["per_field_first_observed_timestamp_documented"] is False
    assert source["schema"]["per_field_correction_timestamp_documented"] is False
    assert source["schema"]["stats_known_at_semantics"] == (
        "documented as kickoff + 105 minutes, not provider first-observed time"
    )
    assert rights["source_before_quote_provenance_passed"] is False
    assert rights["source_first_observed_and_correction_history_verified"] is False
    # Git commit/blob IDs pin the docs only; no dataset-content SHA was obtained.
    assert rights["sha256_pinned_source_revision_verified"] is False


def test_candidate_is_not_integrated_or_used_for_protected_evaluation():
    boundary = CANDIDATE["evidence_boundary"]
    assert boundary["documentation_only_review"] is True
    assert boundary["source_csv_or_parquet_downloaded"] is False
    assert boundary["dataset_rows_opened"] is False
    assert boundary["api_requests_made"] is False
    assert boundary["paid_provider_or_odds_api_used"] is False
    assert boundary["feature_calculation_run"] is False
    assert boundary["model_inference_run"] is False
    assert boundary["target_outcomes_read"] is False
    assert boundary["supabase_written"] is False
    assert boundary["main_updated"] is False
    assert boundary["production_pickle_changed"] is False
    assert boundary["frozen_candidate_changed"] is False
    assert boundary["model_weights_or_contract_changed"] is False
    assert boundary["schedule_changed"] is False
