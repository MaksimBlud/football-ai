"""Pin the external GitHub Actions used by original V2 workflows to verified release commits."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = (
    ".github/workflows/serie-a-v2-forward-preview.yml",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml",
    ".github/workflows/market-anchor-1x2-v2-shadow-validation.yml",
    ".github/workflows/serie-a-v2-python312-runtime-lock.yml",
)
# Verified against the upstream refs/tags API on 2026-12-22.
VERIFIED_RELEASE_COMMITS = {
    "actions/checkout": "11bd71901bbe5b1630ceea73d27597364c9af683",  # v4.2.2
    "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",  # v5.6.0
    "actions/upload-artifact": "ea165f8d65b6e75b540449e92b4886f43607fa02",  # v4.6.2
}


def test_original_v2_workflows_use_only_verified_full_sha_action_refs():
    for relative in WORKFLOWS:
        text = (ROOT / relative).read_text(encoding="utf-8")
        refs = re.findall(r"(?m)^\\s*(?:-\\s*)?uses:\\s*([^\\s#]+)", text)
        assert refs, f"no external actions found in {relative}"
        for ref in refs:
            if ref.startswith("./"):
                continue
            action, separator, commit = ref.rpartition("@")
            assert separator, f"action ref is not pinned: {relative}: {ref}"
            assert re.fullmatch(r"[0-9a-f]{40}", commit), f"action ref is not a full SHA: {relative}: {ref}"
            assert VERIFIED_RELEASE_COMMITS.get(action) == commit, f"unreviewed action commit: {relative}: {ref}"
