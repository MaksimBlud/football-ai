"""Pin original V2 workflow actions to verified upstream release commits."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = {
    ".github/workflows/serie-a-v2-forward-preview.yml": "8 8 * * *",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": "50 5 * * *",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": "18 8 * * *",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": "13 6 * * *",
    ".github/workflows/market-anchor-1x2-v2-shadow-validation.yml": None,
    ".github/workflows/serie-a-v2-python312-runtime-lock.yml": None,
}
# Verified from upstream refs/tags/v4.2.2, v5.6.0 and v4.6.2 on 2026-12-22.
VERIFIED_RELEASE_COMMITS = {
    "actions/checkout": "11bd71901bbe5b1630ceea73d27597364c9af683",
    "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
    "actions/upload-artifact": "ea165f8d65b6e75b540449e92b4886f43607fa02",
}


def test_original_v2_workflows_use_only_verified_full_sha_action_refs():
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        refs = []
        for raw_line in workflow.splitlines():
            line = raw_line.strip()
            if line.startswith("- uses:"):
                refs.append(line[len("- uses:"):].split("#", 1)[0].strip())
            elif line.startswith("uses:"):
                refs.append(line[len("uses:"):].split("#", 1)[0].strip())
        assert refs, f"no external actions found in {relative}"
        for ref in refs:
            if ref.startswith("./"):
                continue
            action, separator, commit = ref.rpartition("@")
            assert separator, f"action ref is not pinned: {relative}: {ref}"
            assert len(commit) == 40 and all(c in "0123456789abcdef" for c in commit), (
                f"action ref is not a full SHA: {relative}: {ref}"
            )
            assert VERIFIED_RELEASE_COMMITS.get(action) == commit, (
                f"unreviewed action commit: {relative}: {ref}"
            )


def test_original_v2_schedules_are_unchanged():
    for relative, expected_cron in WORKFLOWS.items():
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        actual = [
            line.strip()[len("- cron:"):].strip().strip('"')
            for line in workflow.splitlines()
            if line.strip().startswith("- cron:")
        ]
        expected = [] if expected_cron is None else [expected_cron]
        assert actual == expected, relative
