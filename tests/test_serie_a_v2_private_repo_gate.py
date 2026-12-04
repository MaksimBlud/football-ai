"""Offline tests for the V2 private-source-artifact guard."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from verify_private_repo_before_v2_capture import verify_private_repository


ROOT = Path(__file__).resolve().parents[1]
FLAG = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"
FLAG_GATE = "${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}"
UPLOAD_GATE = "${{ success() && env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}"

WORKFLOWS = {
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": {
        "cron": "50 5 * * *",
        "live": ("Capture frozen historical seasons plus gated current-form source",),
        "upload": "Archive source bytes and gate manifest for future quotes only",
    },
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": {
        "cron": "18 8 * * *",
        "live": ("Generate read-only current-form V2 shadow from already saved quotes",),
        "upload": "Archive pre-kickoff V2 shadow and exact source ZIPs",
    },
    ".github/workflows/serie-a-v2-forward-preview.yml": {
        "cron": "8 8 * * *",
        "live": (
            "Attest original historical source ZIP from real GitHub Actions (no quotes read)",
            "Generate actual original frozen V2 source-verified read-only preview",
        ),
        "upload": "Save immutable original V2 predictions and exact older source bytes",
    },
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": {
        "cron": "13 6 * * *",
        "live": ("Fetch and SHA-archive public source, preview original frozen V2 diagnostics",),
        "upload": "Archive diagnostic and exact public CSV bytes for provenance",
    },
}


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


def _step_block(text: str, name: str) -> str:
    lines = text.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line == f"      - name: {name}"),
        None,
    )
    assert start is not None, f"workflow step missing: {name}"
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if lines[i].startswith("      - name: ")
            or lines[i].startswith("      - uses: ")
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])


def _step_index(text: str, name: str) -> int:
    lines = text.splitlines()
    return next(
        i for i, line in enumerate(lines) if line == f"      - name: {name}"
    )


def test_private_repository_preflight_accepts_only_exact_private_repository():
    calls = []

    def fake_open(request, timeout):
        calls.append((request, timeout))
        return FakeResponse({"full_name": "MaksimBlud/football-ai", "private": True})

    verify_private_repository(
        "MaksimBlud/football-ai",
        "test-token",
        opener=fake_open,
    )

    assert len(calls) == 1
    request, timeout = calls[0]
    assert request.full_url == "https://api.github.com/repos/MaksimBlud/football-ai"
    assert request.get_method() == "GET"
    assert request.get_header("Authorization") == "Bearer test-token"
    assert request.get_header("X-github-api-version") == "2022-11-28"
    assert timeout == 20


def test_private_repository_preflight_rejects_public_repository():
    def fake_open(_request, timeout):
        return FakeResponse({"full_name": "MaksimBlud/football-ai", "private": False})

    with pytest.raises(RuntimeError, match="public Actions artifacts"):
        verify_private_repository(
            "MaksimBlud/football-ai",
            "test-token",
            opener=fake_open,
        )


def test_private_repository_preflight_rejects_missing_or_mismatched_metadata():
    def missing_private(_request, timeout):
        return FakeResponse({"full_name": "MaksimBlud/football-ai"})

    def wrong_repository(_request, timeout):
        return FakeResponse({"full_name": "someone/else", "private": True})

    with pytest.raises(RuntimeError, match="private GitHub repository"):
        verify_private_repository(
            "MaksimBlud/football-ai",
            "test-token",
            opener=missing_private,
        )
    with pytest.raises(RuntimeError, match="did not match"):
        verify_private_repository(
            "MaksimBlud/football-ai",
            "test-token",
            opener=wrong_repository,
        )


@pytest.mark.parametrize(
    ("repository", "token", "message"),
    [
        ("", "test-token", "owner/name"),
        ("not-a-repository", "test-token", "owner/name"),
        ("MaksimBlud/football-ai", "", "GITHUB_TOKEN"),
    ],
)
def test_private_repository_preflight_rejects_invalid_inputs(repository, token, message):
    with pytest.raises(ValueError, match=message):
        verify_private_repository(repository, token, opener=lambda *_args, **_kwargs: None)


def test_all_source_workflows_check_private_repository_before_live_io_and_upload():
    for path, spec in WORKFLOWS.items():
        text = (ROOT / path).read_text(encoding="utf-8")
        assert f'env:\n  {FLAG}: "false"' in text, (
            f"{path}: live access must remain default-deny"
        )

        preflight_name = "Verify repository is private before V2 source access"
        preflight = _step_block(text, preflight_name)
        assert "id: private-repo" in preflight
        assert f"if: {FLAG_GATE}" in preflight
        assert "python verify_private_repo_before_v2_capture.py" in preflight
        assert "GITHUB_REPOSITORY: ${{ github.repository }}" in preflight
        assert "GITHUB_TOKEN: ${{ github.token }}" in preflight
        assert "SUPABASE_URL" not in preflight
        assert "SUPABASE_KEY" not in preflight
        assert "THE_ODDS_API_KEY" not in preflight
        assert "continue-on-error" not in preflight
        assert "always()" not in preflight

        preflight_index = _step_index(text, preflight_name)
        live_indices = []
        for live_name in spec["live"]:
            live_block = _step_block(text, live_name)
            assert f"if: {FLAG_GATE}" in live_block
            assert "continue-on-error" not in live_block
            assert "always()" not in live_block
            live_indices.append(_step_index(text, live_name))

        upload_recheck_name = "Recheck repository is private before V2 source artifact upload"
        upload_recheck = _step_block(text, upload_recheck_name)
        assert "id: private-repo-before-upload" in upload_recheck
        assert f"if: {FLAG_GATE}" in upload_recheck
        assert "python verify_private_repo_before_v2_capture.py" in upload_recheck
        assert "GITHUB_TOKEN: ${{ github.token }}" in upload_recheck
        assert "SUPABASE_URL" not in upload_recheck
        assert "SUPABASE_KEY" not in upload_recheck
        assert "continue-on-error" not in upload_recheck
        assert "always()" not in upload_recheck

        upload = _step_block(text, spec["upload"])
        assert f"if: {UPLOAD_GATE}" in upload
        assert "always()" not in upload
        upload_index = _step_index(text, spec["upload"])
        upload_recheck_index = _step_index(text, upload_recheck_name)

        assert preflight_index < min(live_indices), (
            f"{path}: private-repository check must precede every live step"
        )
        assert max(live_indices) < upload_recheck_index < upload_index, (
            f"{path}: privacy must be rechecked after live IO and before artifact upload"
        )


def test_existing_daily_schedules_are_unchanged():
    for path, spec in WORKFLOWS.items():
        text = (ROOT / path).read_text(encoding="utf-8")
        assert f'cron: "{spec["cron"]}"' in text, (
            f"{path}: existing schedule changed"
        )

def test_private_storage_guard_checks_committed_pickle_changes_against_main():
    """The guard must inspect committed branch changes, not only a clean worktree."""
    path = ".github/workflows/market-anchor-v2-private-source-storage-guard.yml"
    text = (ROOT / path).read_text(encoding="utf-8")
    lines = text.splitlines()
    checkout_index = next(
        i for i, line in enumerate(lines)
        if line == "      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"
    )
    checkout_end = next(
        (i for i in range(checkout_index + 1, len(lines)) if lines[i].startswith("      - ")),
        len(lines),
    )
    checkout_block = "\\n".join(lines[checkout_index:checkout_end])
    assert "fetch-depth: 0" in checkout_block
    assert "persist-credentials: false" in checkout_block
    assert "git rev-parse --verify 'origin/main^{commit}'" in text
    assert "git diff --name-only origin/main...HEAD -- '*.pkl'" in text
    assert "git diff --exit-code -- '*.pkl'" not in text
