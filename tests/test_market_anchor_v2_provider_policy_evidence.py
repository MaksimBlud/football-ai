"""Offline regression tests for both SHA-pinned Football-Data policy pages."""
from datetime import datetime, timezone
import hashlib
from pathlib import Path

import pytest

from market_anchor_v2_provider_policy_evidence import (
    verify_checked_in_policy_evidence,
    verify_fair_use_policy_evidence,
)
from market_anchor_v2_source_rights import DEFAULT_RIGHTS_MANIFEST_PATH

NOW = datetime(2026, 12, 28, 23, 53, 52, tzinfo=timezone.utc)


def _write_note(root: Path, name: str, content: bytes) -> str:
    (root / name).write_bytes(content)
    return hashlib.sha256(content).hexdigest()


def _manifest(root: Path, *, data_date="2026-12-21", fair_date="2026-12-24",
              data_checked="2026-12-23T15:52:34Z", fair_checked="2026-12-26T19:54:09Z"):
    data = b"synthetic data-page policy note"
    fair = b"synthetic fair-use policy note"
    data_sha = _write_note(root, "data.md", data)
    fair_sha = _write_note(root, "fair.md", fair)
    return {
        "policy_url": "https://football-data.co.uk/data",
        "policy_checked_at_utc": data_checked,
        "policy_page_updated_date": data_date,
        "policy_evidence_file": "data.md",
        "policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "policy_evidence_sha256": data_sha,
        "fair_use_policy_url": "https://football-data.co.uk/contact.php",
        "fair_use_policy_checked_at_utc": fair_checked,
        "fair_use_policy_page_updated_date": fair_date,
        "fair_use_policy_evidence_file": "fair.md",
        "fair_use_policy_evidence_kind": "LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES",
        "fair_use_policy_evidence_sha256": fair_sha,
    }


def test_checked_in_policy_pages_are_current_sha_pinned_and_still_deny_access():
    manifest = __import__("json").loads(DEFAULT_RIGHTS_MANIFEST_PATH.read_text(encoding="utf-8"))
    result = verify_checked_in_policy_evidence(now_utc=NOW)
    assert result["policy_page_updated_date"] == "2026-12-28"
    assert result["fair_use_policy_page_updated_date"] == "2026-12-28"
    assert result["fair_use_policy_checked_at_utc"] == "2026-12-28T23:53:52+00:00"
    assert result["policy_evidence_sha256"] == manifest["policy_evidence_sha256"]
    assert result["fair_use_policy_evidence_sha256"] == manifest["fair_use_policy_evidence_sha256"]
    data_note_path = DEFAULT_RIGHTS_MANIFEST_PATH.parents[2] / manifest["policy_evidence_file"]
    data_note_text = data_note_path.read_text(encoding="utf-8")
    assert "The page header displayed `Updated: 28/12/26`" in data_note_text
    assert "Retrieved and reviewed: 2026-12-28T23:53:52Z." in data_note_text
    note_path = DEFAULT_RIGHTS_MANIFEST_PATH.parents[2] / manifest["fair_use_policy_evidence_file"]
    note_text = note_path.read_text(encoding="utf-8")
    assert "The contact page header displayed `Updated: 28/12/26`" in note_text
    assert "Retrieved and reviewed: 2026-12-28T23:53:52Z." in note_text
    assert "did not expose a page-header update date" not in note_text
    assert manifest["research_source_capture_permitted"] is False
    assert manifest["research_inference_permitted"] is False
    assert manifest["ai_model_training_permitted"] is False
    assert manifest["authorization"] is None


def test_tampered_data_page_note_fails_sha_check(tmp_path):
    manifest = _manifest(tmp_path)
    (tmp_path / "data.md").write_text("tampered", encoding="utf-8")
    with pytest.raises(PermissionError, match="data-page policy evidence SHA-256 mismatch"):
        verify_fair_use_policy_evidence(manifest, now_utc=NOW, repo_root=tmp_path)


def test_tampered_fair_use_note_fails_sha_check(tmp_path):
    manifest = _manifest(tmp_path)
    (tmp_path / "fair.md").write_text("tampered", encoding="utf-8")
    with pytest.raises(PermissionError, match="fair-use policy evidence SHA-256 mismatch"):
        verify_fair_use_policy_evidence(manifest, now_utc=NOW, repo_root=tmp_path)


def test_page_update_later_than_review_fails_closed(tmp_path):
    manifest = _manifest(tmp_path, fair_date="2026-12-24", fair_checked="2026-12-23T15:52:33Z")
    with pytest.raises(PermissionError, match="fair-use policy page was updated later than policy review"):
        verify_fair_use_policy_evidence(manifest, now_utc=NOW, repo_root=tmp_path)


def test_stale_policy_review_fails_closed(tmp_path):
    manifest = _manifest(tmp_path, data_date="2026-08-31", data_checked="2026-09-01T00:00:00Z")
    with pytest.raises(PermissionError, match="data-page policy review is stale"):
        verify_fair_use_policy_evidence(manifest, now_utc=NOW, repo_root=tmp_path)


def test_policy_note_path_traversal_fails_closed(tmp_path):
    manifest = _manifest(tmp_path)
    manifest["policy_evidence_file"] = "../outside.md"
    with pytest.raises(PermissionError, match="must stay inside the repository"):
        verify_fair_use_policy_evidence(manifest, now_utc=NOW, repo_root=tmp_path)


def test_missing_checked_in_manifest_fails_closed(tmp_path):
    with pytest.raises(PermissionError, match="provider rights manifest is missing or invalid"):
        verify_checked_in_policy_evidence(now_utc=NOW, repo_root=tmp_path)
