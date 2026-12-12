"""Offline tests for SHA-pinned official provider policy-page notes."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pytest

from market_anchor_v2_provider_policy_evidence import verify_fair_use_policy_evidence
from market_anchor_v2_source_rights import DEFAULT_RIGHTS_MANIFEST_PATH

NOW = datetime(2026, 12, 12, 2, 1, 32, tzinfo=timezone.utc)


def test_checked_in_two_page_policy_evidence_is_current_and_sha_pinned():
    manifest = json.loads(DEFAULT_RIGHTS_MANIFEST_PATH.read_text(encoding="utf-8"))
    result = verify_fair_use_policy_evidence(
        manifest,
        now_utc=NOW,
        repo_root=DEFAULT_RIGHTS_MANIFEST_PATH.parents[2],
    )
    assert result["policy_page_updated_date"] == "2026-12-11"
    assert result["fair_use_policy_page_updated_date"] == "2026-12-11"
    assert result["policy_evidence_sha256"] == manifest["policy_evidence_sha256"]
    assert result["fair_use_policy_evidence_sha256"] == manifest["fair_use_policy_evidence_sha256"]
    assert manifest["research_source_capture_permitted"] is False
    assert manifest["research_inference_permitted"] is False
    assert manifest["ai_model_training_permitted"] is False
    assert manifest["authorization"] is None


def test_tampered_fair_use_note_fails_closed(tmp_path):
    data_note = tmp_path / "data.md"
    fair_note = tmp_path / "fair.md"
    data_bytes = b"synthetic data page note"
    fair_bytes = b"synthetic fair-use note"
    data_note.write_bytes(data_bytes)
    fair_note.write_bytes(fair_bytes)
    manifest = {
        "policy_url": "https://football-data.co.uk/data",
        "policy_checked_at_utc": "2026-12-07T11:52:28Z",
        "policy_page_updated_date": "2026-12-03",
        "policy_evidence_file": "data.md",
        "policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "policy_evidence_sha256": hashlib.sha256(data_bytes).hexdigest(),
        "fair_use_policy_url": "https://football-data.co.uk/contact.php",
        "fair_use_policy_checked_at_utc": "2026-12-07T11:52:28Z",
        "fair_use_policy_page_updated_date": "2026-12-04",
        "fair_use_policy_evidence_file": "fair.md",
        "fair_use_policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "fair_use_policy_evidence_sha256": hashlib.sha256(fair_bytes).hexdigest(),
    }
    fair_note.write_text("tampered", encoding="utf-8")
    with pytest.raises(PermissionError, match="fair-use policy evidence SHA-256 mismatch"):
        verify_fair_use_policy_evidence(manifest, now_utc=NOW, repo_root=tmp_path)


def test_page_update_later_than_review_clock_fails_closed(tmp_path):
    data_note = tmp_path / "data.md"
    fair_note = tmp_path / "fair.md"
    data_bytes = b"synthetic data page note"
    fair_bytes = b"synthetic fair-use note"
    data_note.write_bytes(data_bytes)
    fair_note.write_bytes(fair_bytes)
    manifest = {
        "policy_url": "https://football-data.co.uk/data",
        "policy_checked_at_utc": "2026-12-07T11:52:28Z",
        "policy_page_updated_date": "2026-12-03",
        "policy_evidence_file": "data.md",
        "policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "policy_evidence_sha256": hashlib.sha256(data_bytes).hexdigest(),
        "fair_use_policy_url": "https://football-data.co.uk/contact.php",
        "fair_use_policy_checked_at_utc": "2026-12-07T11:52:28Z",
        "fair_use_policy_page_updated_date": "2026-12-11",
        "fair_use_policy_evidence_file": "fair.md",
        "fair_use_policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "fair_use_policy_evidence_sha256": hashlib.sha256(fair_bytes).hexdigest(),
    }
    with pytest.raises(PermissionError, match="fair-use policy page was updated later than policy review"):
        verify_fair_use_policy_evidence(manifest, now_utc=NOW, repo_root=tmp_path)


def test_policy_evidence_report_records_exact_review_timestamps_without_placeholders():
    manifest = json.loads(DEFAULT_RIGHTS_MANIFEST_PATH.read_text(encoding="utf-8"))
    repo_root = DEFAULT_RIGHTS_MANIFEST_PATH.parents[2]
    report_path = repo_root / "research" / "MARKET_ANCHOR_V2_PROVIDER_POLICY_EVIDENCE_20261211.md"
    report = report_path.read_text(encoding="utf-8")

    assert "${" not in report
    assert manifest["policy_checked_at_utc"] in report
    assert manifest["fair_use_policy_checked_at_utc"] in report
    assert manifest["policy_page_updated_date"] in report
    assert manifest["fair_use_policy_page_updated_date"] in report
