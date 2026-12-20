from __future__ import annotations

import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research" / "source_rights" / "11footy_dataset.json"


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def test_11footy_source_candidate_remains_fail_closed():
    data = load_manifest()
    assert data["candidate_id"] == "11FOOTY_DATASET"
    assert data["decision"] == "HOLD_NO_INTEGRATION"
    assert data["license"]["identifier"] == "CC-BY-NC-4.0"
    assert data["license"]["commercial_use_allowed"] is False
    assert data["license"]["upstream_rights_separately_documented"] is False
    assert data["authorization"]["automated_capture_allowed"] is False
    assert data["authorization"]["frozen_v2_inference_allowed"] is False
    assert data["authorization"]["provider_issued_authorization_evidence"] is None


def test_release_hashes_are_sha256_but_not_claimed_as_download_verified():
    data = load_manifest()
    release = data["release_snapshot"]
    assert re.fullmatch(r"[0-9a-f]{64}", release["serie_a_csv_asset_sha256"])
    assert re.fullmatch(r"[0-9a-f]{64}", release["serie_a_sqlite_asset_sha256"])
    assert release["sha256sums_signature_asset_present"] is True
    assert release["signing_key_fingerprint_documented"] is False
    assert release["asset_bytes_downloaded_or_verified"] is False


def test_release_level_build_clock_does_not_claim_field_level_source_before_quote():
    data = load_manifest()["point_in_time_provenance"]
    assert data["release_level_built_at_available"] is True
    assert data["release_level_sha256_available"] is True
    assert data["release_level_snapshot_before_quote_possible"] is True
    assert data["release_snapshot_clock_is_not_upstream_field_first_seen"] is True
    assert data["provider_names_exposed_in_vdf"] is False
    assert data["row_level_first_seen_timestamp"] is False
    assert data["per_field_source_observed_timestamp"] is False
    assert data["field_level_upstream_provenance_sufficient"] is False


def test_schema_level_feature_possibility_is_not_exact_19_feature_parity():
    data = load_manifest()["schema_coverage"]
    assert len(data["potentially_represented_original_v2_feature_families"]) == 19
    assert data["exact_19_feature_coverage_verified"] is False
    assert data["per_fixture_feature_completeness_reported"] is False


def test_no_provider_or_database_operation_was_performed():
    data = load_manifest()["safety"]
    assert data["api_calls"] == 0
    assert data["dataset_downloads"] == 0
    assert data["supabase_reads_for_candidate_audit"] == 0
    assert data["supabase_writes"] == 0
    assert data["protected_2026_27_target_outcomes_read"] is False
    assert data["model_inference"] is False
    assert data["model_refit"] is False
    assert data["production_artifact_changes"] is False
