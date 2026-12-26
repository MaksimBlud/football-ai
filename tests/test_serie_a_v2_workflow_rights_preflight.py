"""Offline tests for the original V2 workflow rights/private-storage preflight."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import pytest
import market_anchor_v2_workflow_access_preflight as gate


def test_checked_in_provider_rights_manifest_is_exactly_pinned_and_denies_automation():
    raw = gate.RIGHTS_MANIFEST_PATH.read_bytes()
    git_blob = hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    assert git_blob == gate.EXPECTED_RIGHTS_MANIFEST_GIT_BLOB_SHA1
    manifest = json.loads(raw)
    assert manifest["research_source_capture_permitted"] is False
    assert manifest["research_inference_permitted"] is False
    assert manifest["ai_model_training_permitted"] is False
    assert manifest["provider_issued_ai_inference_license"] is False
    assert manifest["policy_page_updated_date"] == "2026-12-24"
    assert manifest["fair_use_policy_page_updated_date"] == "2026-12-24"
    assert manifest["fair_use_policy_checked_at_utc"] == "2026-12-26T19:54:09Z"
    assert manifest["policy_evidence_file"].endswith("football_data_data_page_20261224.md")
    assert manifest["fair_use_policy_evidence_file"].endswith("football_data_contact_fair_use_20261226.md")
    assert manifest["authorization"] is None


def test_actual_current_provider_manifest_blocks_before_private_lookup(monkeypatch):
    monkeypatch.setattr(
        gate,
        "require_private_repository_for_source_artifacts",
        lambda: pytest.fail("private-repository lookup must not run while provider rights are denied"),
    )
    with pytest.raises(PermissionError) as error:
        gate.require_v2_workflow_access()
    assert "source capture:" in str(error.value)
    assert "frozen inference:" in str(error.value)


def test_preflight_reports_both_provider_rights_denials_before_private_lookup(monkeypatch):
    def deny_capture():
        raise PermissionError("capture remains denied")
    def deny_inference():
        raise PermissionError("inference remains denied")
    monkeypatch.setattr(gate, "require_personal_research_source_capture_scope", deny_capture)
    monkeypatch.setattr(gate, "require_personal_research_inference_scope", deny_inference)
    monkeypatch.setattr(gate, "require_private_repository_for_source_artifacts",
                        lambda: pytest.fail("private-repository lookup must not run while rights are denied"))
    with pytest.raises(PermissionError) as error:
        gate.require_v2_workflow_access()
    assert "capture remains denied" in str(error.value)
    assert "inference remains denied" in str(error.value)


def test_manifest_blob_mismatch_blocks_before_rights_or_network(monkeypatch, tmp_path):
    changed = tmp_path / "rights.json"
    changed.write_text('{"rights_status":"GRANTED"}', encoding="utf-8")
    monkeypatch.setattr(gate, "RIGHTS_MANIFEST_PATH", changed)
    monkeypatch.setattr(gate, "require_personal_research_source_capture_scope",
                        lambda: pytest.fail("capture gate ran after manifest pin mismatch"))
    monkeypatch.setattr(gate, "require_personal_research_inference_scope",
                        lambda: pytest.fail("inference gate ran after manifest pin mismatch"))
    monkeypatch.setattr(gate, "require_private_repository_for_source_artifacts",
                        lambda: pytest.fail("network ran after manifest pin mismatch"))
    with pytest.raises(PermissionError, match="Git blob SHA-1 changed"):
        gate.require_v2_workflow_access()


def test_private_storage_is_checked_only_after_both_provider_rights_pass(monkeypatch):
    calls = []
    monkeypatch.setattr(gate, "require_personal_research_source_capture_scope",
                        lambda: calls.append("capture") or {"scope_status": "SYNTHETIC_TEST_ONLY"})
    monkeypatch.setattr(gate, "require_personal_research_inference_scope",
                        lambda: calls.append("inference") or {"scope_status": "SYNTHETIC_TEST_ONLY"})
    def deny_privacy():
        calls.append("privacy")
        raise PermissionError("repository is public")
    monkeypatch.setattr(gate, "require_private_repository_for_source_artifacts", deny_privacy)
    with pytest.raises(PermissionError, match="repository is public"):
        gate.require_v2_workflow_access()
    assert calls == ["capture", "inference", "privacy"]


def test_preflight_passes_only_when_all_three_independent_gates_pass(monkeypatch):
    monkeypatch.setattr(gate, "require_personal_research_source_capture_scope",
                        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"})
    monkeypatch.setattr(gate, "require_personal_research_inference_scope",
                        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"})
    monkeypatch.setattr(gate, "require_private_repository_for_source_artifacts",
                        lambda: {"private": True, "storage_policy": "SYNTHETIC_TEST_ONLY"})
    result = gate.require_v2_workflow_access()
    assert result["status"] == "CLEARED"
    assert result["rights_manifest_git_blob_sha1"] == gate.EXPECTED_RIGHTS_MANIFEST_GIT_BLOB_SHA1
    assert result["artifact_storage"]["private"] is True


WORKFLOWS = {
    ".github/workflows/serie-a-v2-forward-preview.yml": "Attest original historical source ZIP from real GitHub Actions (no quotes read)",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": "Fetch and SHA-archive public source, preview original frozen V2 diagnostics",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": "Generate read-only current-form V2 shadow from already saved quotes",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": "Capture frozen historical seasons plus gated current-form source",
    ".github/workflows/recover-market-anchor-v2-candidate.yml": "Rebuild September candidate from fixed 2016-2026 training input only",
}

LAST_LIVE_STEPS = {
    ".github/workflows/serie-a-v2-forward-preview.yml": "Generate actual original frozen V2 source-verified read-only preview",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": "Fetch and SHA-archive public source, preview original frozen V2 diagnostics",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": "Generate read-only current-form V2 shadow from already saved quotes",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": "Capture frozen historical seasons plus gated current-form source",
    ".github/workflows/recover-market-anchor-v2-candidate.yml": "Prove frozen checksum, immutable recipe and research-only status",
}

UPLOAD_STEPS = {
    ".github/workflows/serie-a-v2-forward-preview.yml": "Save immutable original V2 predictions and exact older source bytes",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": "Archive diagnostic and exact public CSV bytes for provenance",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": "Archive pre-kickoff V2 shadow and exact source ZIPs",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": "Archive source bytes and gate manifest for future quotes only",
    ".github/workflows/recover-market-anchor-v2-candidate.yml": "Archive recovered frozen V2 research candidate",
}


def test_every_live_v2_workflow_has_rights_and_private_storage_preflight_before_live_step():
    expected_step = "Verify provider rights and private archive storage before any live access"
    expected_condition = "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}"
    for path, first_live_step in WORKFLOWS.items():
        text = Path(path).read_text(encoding="utf-8")
        assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in text, path
        preflight_at = text.index(f"- name: {expected_step}")
        live_at = text.index(f"- name: {first_live_step}")
        assert preflight_at < live_at, path
        preflight_block = text[preflight_at:live_at]
        assert expected_condition in preflight_block, path
        assert "GITHUB_REPOSITORY: ${{ github.repository }}" in preflight_block, path
        assert "GITHUB_TOKEN: ${{ github.token }}" in preflight_block, path
        assert "python market_anchor_v2_workflow_access_preflight.py" in preflight_block, path
        assert "continue-on-error" not in preflight_block, path
        last_live_at = text.index(f"- name: {LAST_LIVE_STEPS[path]}")
        recheck_at = text.index("- name: Recheck provider rights and private archive storage before any source artifact upload")
        upload_at = text.index(f"- name: {UPLOAD_STEPS[path]}")
        assert preflight_at < live_at <= last_live_at < recheck_at < upload_at, path
        recheck_block = text[recheck_at:upload_at]
        assert expected_condition in recheck_block, path
        assert "GITHUB_REPOSITORY: ${{ github.repository }}" in recheck_block, path
        assert "GITHUB_TOKEN: ${{ github.token }}" in recheck_block, path
        assert "python market_anchor_v2_workflow_access_preflight.py" in recheck_block, path
        assert "continue-on-error" not in recheck_block, path


def test_preflight_checks_both_policy_pages_before_rights_or_private_storage(monkeypatch):
    calls = []
    monkeypatch.setattr(
        gate,
        "verify_checked_in_policy_evidence",
        lambda **kwargs: calls.append("policy") or {"verified": True},
    )
    monkeypatch.setattr(
        gate,
        "require_personal_research_source_capture_scope",
        lambda: calls.append("capture") or {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        gate,
        "require_personal_research_inference_scope",
        lambda: calls.append("inference") or {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )
    def deny_privacy():
        calls.append("privacy")
        raise PermissionError("repository is public")
    monkeypatch.setattr(gate, "require_private_repository_for_source_artifacts", deny_privacy)
    with pytest.raises(PermissionError, match="repository is public"):
        gate.require_v2_workflow_access()
    assert calls == ["policy", "capture", "inference", "privacy"]


def test_policy_evidence_failure_blocks_before_rights_and_private_lookup(monkeypatch):
    monkeypatch.setattr(
        gate,
        "verify_checked_in_policy_evidence",
        lambda **kwargs: (_ for _ in ()).throw(PermissionError("policy evidence SHA-256 mismatch")),
    )
    monkeypatch.setattr(
        gate,
        "require_personal_research_source_capture_scope",
        lambda: pytest.fail("capture rights must not be checked after policy evidence failure"),
    )
    monkeypatch.setattr(
        gate,
        "require_personal_research_inference_scope",
        lambda: pytest.fail("inference rights must not be checked after policy evidence failure"),
    )
    monkeypatch.setattr(
        gate,
        "require_private_repository_for_source_artifacts",
        lambda: pytest.fail("private-storage lookup must not run after policy evidence failure"),
    )
    with pytest.raises(PermissionError, match="policy evidence SHA-256 mismatch"):
        gate.require_v2_workflow_access()
