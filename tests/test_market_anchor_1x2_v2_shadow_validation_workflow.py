"""Static safety contract for the original V2 shadow-validation workflow.

This test reads only the workflow text. It does not open match outcomes,
download source data, call providers, access Supabase, or execute inference.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github/workflows/market-anchor-1x2-v2-shadow-validation.yml"
LOCK_PATH = ROOT / "research/locks/market-anchor-v2-frozen-shadow.lock"
TEST_PATH = "tests/test_market_anchor_1x2_v2_shadow_validation_workflow.py"


def workflow_text() -> str:
    return WORKFLOW_PATH.read_text(encoding="utf-8")


def test_original_v2_shadow_validation_is_pull_request_only():
    text = workflow_text()
    trigger_block = text.split("permissions:", 1)[0]
    assert re.search(r"(?m)^on:\n  pull_request:", trigger_block)
    for event in ("schedule", "workflow_dispatch", "push", "workflow_run"):
        assert not re.search(rf"(?m)^  {event}:", trigger_block), event


def test_workflow_uses_immutable_actions_without_persisted_checkout_credentials():
    text = workflow_text()
    refs = re.findall(r"(?m)^      - uses: ([^\s]+)", text)
    assert refs == [
        "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683",
        "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
    ]
    lines = text.splitlines()
    checkout = next(i for i, line in enumerate(lines) if line.startswith("      - uses: actions/checkout@"))
    checkout_end = next(
        (i for i in range(checkout + 1, len(lines)) if lines[i].startswith("      - ")),
        len(lines),
    )
    checkout_block = "\n".join(lines[checkout:checkout_end])
    assert "ref: ${{ github.event.pull_request.head.sha || github.sha }}" in checkout_block
    assert "fetch-depth: 0" in checkout_block
    assert "persist-credentials: false" in checkout_block
    assert "EXPECTED_HEAD: ${{ github.event.pull_request.head.sha || github.sha }}" in text
    assert 'actual="$(git rev-parse HEAD)"' in text
    assert 'test "$actual" = "$EXPECTED_HEAD"' in text or 'if [[ "$actual" != "$EXPECTED_HEAD" ]]' in text
    assert "FAIL_CLOSED: checkout does not match exact original V2 PR head" in text


def test_workflow_has_no_live_provider_or_database_access_or_artifact_publication():
    text = workflow_text()
    forbidden = (
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "ODDS_API_KEY",
        "api.the-odds-api.com",
        "upload-artifact",
        "market_anchor_v2_saved_cohort_replay.py",
    )
    for token in forbidden:
        assert token not in text, token
    assert "permissions:\n  contents: read" in text


def test_workflow_runs_this_guard_and_keeps_the_production_pickle_diff_check():
    text = workflow_text()
    assert TEST_PATH in text
    assert "tests/test_market_anchor_1x2_v2_shadow_validation_workflow.py" in text
    assert "git diff --name-only origin/main...HEAD -- '*.pkl'" in text


def test_workflow_uses_shared_exact_runtime_lock_and_checks_dependency_integrity():
    text = workflow_text()
    assert "research/locks/market-anchor-v2-frozen-shadow.lock" in text.split("permissions:", 1)[0]
    assert "python -m pip install -r research/locks/market-anchor-v2-frozen-shadow.lock" in text
    assert "python -m pip check" in text
    assert "pip install numpy pandas scipy scikit-learn requests pytest" not in text
    pins = {}
    for line in LOCK_PATH.read_text(encoding="utf-8").splitlines():
        value = line.strip()
        if value and not value.startswith("#"):
            name, version = value.split("==", 1)
            pins[name.lower().replace("_", "-")] = version
    for name in ("numpy", "pandas", "scipy", "scikit-learn", "requests", "pytest"):
        assert name in pins, f"missing exact runtime pin: {name}"
