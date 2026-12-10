"""Offline tests for the original V2 provider inference-rights manifest."""
from datetime import datetime, timezone
import hashlib
import json

import pytest

from market_anchor_v2_source_rights import (
    DEFAULT_RIGHTS_MANIFEST_PATH,
    require_personal_research_inference_scope,
)

NOW = datetime(2026, 12, 10, 1, 5, 30, tzinfo=timezone.utc)


def _write_synthetic_grant(
    tmp_path,
    *,
    policy_page_updated_date="2026-12-03",
    evidence_url="https://football-data.co.uk/data",
    valid_from="2026-11-10T00:00:00Z",
    valid_until="2026-12-11T00:00:00Z",
    scope=None,
):
    evidence = tmp_path / "provider-permission.txt"
    evidence_bytes = b"synthetic provider-issued frozen inference permission for tests only"
    evidence.write_bytes(evidence_bytes)
    data_policy_evidence = tmp_path / "football_data_data_page.md"
    data_policy_evidence_bytes = (
        f"synthetic data-page policy evidence updated {policy_page_updated_date}".encode()
    )
    data_policy_evidence.write_bytes(data_policy_evidence_bytes)
    fair_use_policy_evidence = tmp_path / "football_data_contact_fair_use_20261204.md"
    fair_use_policy_evidence_bytes = b"synthetic fair-use policy evidence for tests only"
    fair_use_policy_evidence.write_bytes(fair_use_policy_evidence_bytes)
    manifest = {
        "schema_version": "FOOTBALL_AI_SOURCE_RIGHTS_V1",
        "provider": "Football-Data.co.uk",
        "policy_url": "https://football-data.co.uk/data",
        "policy_checked_at_utc": "2026-12-07T11:52:28Z",
        "policy_page_updated_date": policy_page_updated_date,
        "policy_evidence_file": data_policy_evidence.name,
        "policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "policy_evidence_sha256": hashlib.sha256(data_policy_evidence_bytes).hexdigest(),
        "fair_use_policy_url": "https://football-data.co.uk/contact.php",
        "fair_use_policy_checked_at_utc": "2026-12-07T11:52:28Z",
        "fair_use_policy_page_updated_date": "2026-12-04",
        "fair_use_policy_evidence_file": fair_use_policy_evidence.name,
        "fair_use_policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "fair_use_policy_evidence_sha256": hashlib.sha256(fair_use_policy_evidence_bytes).hexdigest(),
        "rights_status": "GRANTED",
        "research_use_permitted": True,
        "research_source_capture_permitted": False,
        "research_source_capture_scope": "NONE_PENDING_PROVIDER_CLARIFICATION",
        "research_inference_permitted": True,
        "research_inference_scope": "FROZEN_AI_INFERENCE_AND_NONCOMMERCIAL_RESEARCH",
        "ai_model_training_permitted": False,
        "provider_issued_ai_inference_license": True,
        "commercial_use_permitted": False,
        "public_product_use_permitted": False,
        "max_automated_download_sessions_per_week": 2,
        "download_budget_policy": "TWO_AUTOMATED_SESSIONS_PER_ROLLING_7_DAYS",
        "authorization": {
            "provider_issued": True,
            "kind": "written_permission",
            "license_name": "Synthetic test permission",
            "rights_holder": "Football-Data.co.uk",
            "scope": scope if scope is not None else ["FROZEN_AI_INFERENCE", "NONCOMMERCIAL_RESEARCH"],
            "evidence_url": evidence_url,
            "evidence_file": evidence.name,
            "evidence_sha256": hashlib.sha256(evidence_bytes).hexdigest(),
            "reviewed_by": "synthetic-test-reviewer",
            "reviewed_at_utc": "2026-12-05T12:00:00Z",
            "valid_from_utc": valid_from,
            "valid_until_utc": valid_until,
        },
    }
    path = tmp_path / "rights.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path, evidence


def test_current_repository_manifest_keeps_frozen_inference_closed():
    with pytest.raises(PermissionError, match="scope remains unresolved"):
        require_personal_research_inference_scope(
            DEFAULT_RIGHTS_MANIFEST_PATH,
            now=NOW,
        )


def test_missing_manifest_fails_closed(tmp_path):
    with pytest.raises(PermissionError, match="missing or invalid"):
        require_personal_research_inference_scope(
            tmp_path / "missing.json",
            repo_root=tmp_path,
            now=NOW,
        )


def test_synthetic_provider_issued_frozen_inference_permission_is_sha_verified(tmp_path):
    path, evidence = _write_synthetic_grant(tmp_path)
    result = require_personal_research_inference_scope(
        path,
        repo_root=tmp_path,
        now=NOW,
    )
    assert result["scope_status"] == "GRANTED"
    assert result["research_inference_scope"] == "FROZEN_AI_INFERENCE_AND_NONCOMMERCIAL_RESEARCH"
    assert result["authorization_evidence_sha256"] == hashlib.sha256(evidence.read_bytes()).hexdigest()
    assert result["authorization_valid_from_utc"] == "2026-11-10T00:00:00+00:00"
    assert result["authorization_valid_until_utc"] == "2026-12-11T00:00:00+00:00"
    assert result["ai_model_training_permitted"] is False
    assert result["commercial_use_permitted"] is False
    assert result["public_product_use_permitted"] is False


def test_tampered_provider_permission_evidence_fails_sha_check(tmp_path):
    path, evidence = _write_synthetic_grant(tmp_path)
    evidence.write_text("tampered", encoding="utf-8")
    with pytest.raises(PermissionError, match="evidence SHA-256 mismatch"):
        require_personal_research_inference_scope(
            path,
            repo_root=tmp_path,
            now=NOW,
        )


@pytest.mark.parametrize("field", ["valid_from_utc", "valid_until_utc"])
def test_missing_inference_validity_bound_fails_closed(tmp_path, field):
    path, _ = _write_synthetic_grant(tmp_path)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    del manifest["authorization"][field]
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(PermissionError, match="requires both valid_from_utc and valid_until_utc"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)


def test_expired_inference_permission_fails_closed(tmp_path):
    path, _ = _write_synthetic_grant(tmp_path, valid_until="2026-11-18T00:00:00Z")
    with pytest.raises(PermissionError, match="authorization has expired"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)


def test_reversed_inference_validity_window_fails_closed(tmp_path):
    path, _ = _write_synthetic_grant(
        tmp_path,
        valid_from="2026-12-02T00:00:00Z",
        valid_until="2026-12-01T00:00:00Z",
    )
    with pytest.raises(PermissionError, match="validity window is empty or reversed"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)


def test_inference_evidence_must_be_on_provider_domain(tmp_path):
    path, _ = _write_synthetic_grant(tmp_path, evidence_url="https://example.com/provider-permission.pdf")
    with pytest.raises(PermissionError, match="on the provider domain"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)


def test_malformed_inference_scope_fails_closed_without_type_error(tmp_path):
    path, _ = _write_synthetic_grant(tmp_path, scope=[["FROZEN_AI_INFERENCE"], "NONCOMMERCIAL_RESEARCH"])
    with pytest.raises(PermissionError, match="does not cover frozen AI inference"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)


def test_policy_page_update_cannot_postdate_its_review(tmp_path):
    path, _ = _write_synthetic_grant(tmp_path, policy_page_updated_date="2026-12-06")
    with pytest.raises(PermissionError, match="later than policy review"):
        require_personal_research_inference_scope(
            path,
            repo_root=tmp_path,
            now=NOW,
        )


def test_current_manifest_pins_updated_fair_use_page_and_keeps_all_ai_permissions_closed():
    manifest = json.loads(DEFAULT_RIGHTS_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["fair_use_policy_url"] == "https://football-data.co.uk/contact.php"
    assert manifest["fair_use_policy_page_updated_date"] == "2026-12-09"
    assert manifest["policy_page_updated_date"] == "2026-12-09"
    assert manifest["policy_evidence_kind"] == "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES"
    assert manifest["fair_use_policy_evidence_kind"] == "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES"
    assert manifest["policy_evidence_file"].endswith("football_data_data_page_20261209.md")
    assert manifest["fair_use_policy_evidence_file"].endswith("football_data_contact_fair_use_20261209.md")
    assert manifest["research_source_capture_permitted"] is False
    assert manifest["research_inference_permitted"] is False
    assert manifest["ai_model_training_permitted"] is False
    assert manifest["provider_issued_source_capture_license"] is False
    assert manifest["provider_issued_ai_inference_license"] is False
    assert manifest["authorization"] is None


def test_fair_use_policy_evidence_sha_mismatch_fails_closed(tmp_path):
    path, _ = _write_synthetic_grant(tmp_path)
    (tmp_path / "football_data_contact_fair_use_20261204.md").write_text("tampered", encoding="utf-8")
    with pytest.raises(PermissionError, match="fair-use policy evidence SHA-256 mismatch"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)


def test_data_page_policy_evidence_sha_mismatch_fails_closed(tmp_path):
    path, _ = _write_synthetic_grant(tmp_path)
    (tmp_path / "football_data_data_page.md").write_text("tampered", encoding="utf-8")
    with pytest.raises(PermissionError, match="data-page policy evidence SHA-256 mismatch"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)


def test_fair_use_page_update_cannot_postdate_its_review(tmp_path):
    path, _ = _write_synthetic_grant(tmp_path)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["fair_use_policy_page_updated_date"] = "2026-12-06"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(PermissionError, match="updated later than policy review"):
        require_personal_research_inference_scope(path, repo_root=tmp_path, now=NOW)
