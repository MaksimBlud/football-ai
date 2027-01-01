"""Reproducibility contract for the original frozen V2 shadow CI runtime."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "research/locks/market-anchor-v2-frozen-shadow.lock"
WORKFLOW = ROOT / ".github/workflows/serie-a-frozen-v2-shadow-tests.yml"


def _requirements():
    rows = []
    for line in LOCK.read_text(encoding="utf-8").splitlines():
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        assert re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.+-]+", value), value
        name, version = value.split("==", 1)
        rows.append((name.lower().replace("_", "-"), version))
    names = [name for name, _ in rows]
    assert len(names) == len(set(names)), "duplicate package pin"
    return dict(rows)


def test_frozen_shadow_runtime_pins_the_original_numerical_stack():
    pins = _requirements()
    assert pins["numpy"] == "2.4.6"
    assert pins["scipy"] == "1.17.1"
    assert pins["pandas"] == "3.1.1"
    assert pins["scikit-learn"] == "1.9.1"
    assert pins["pytest"] == "9.2.0"
    assert pins["requests"] == "2.34.2"
    assert pins["supabase"] == "2.34.1"
    assert pins["python-dotenv"] == "1.2.4"
    assert len(pins) >= 40


def test_frozen_shadow_workflow_uses_same_lock_on_python_311_and_312():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert 'python-version: ["3.11", "3.12"]' in workflow
    assert "research/locks/market-anchor-v2-frozen-shadow.lock" in workflow
    assert "python -m pip install -r research/locks/market-anchor-v2-frozen-shadow.lock" in workflow
    assert "python -m pip check" in workflow
    assert "pip install numpy pandas scipy scikit-learn" not in workflow
    assert "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" in workflow
    assert "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" in workflow
    assert "persist-credentials: false" in workflow
    assert "fetch-depth: 0" in workflow
    assert "ref: ${{ github.event.pull_request.head.sha || github.sha }}" in workflow
    assert "EXPECTED_HEAD: ${{ github.event.pull_request.head.sha || github.sha }}" in workflow
    assert 'actual="$(git rev-parse HEAD)"' in workflow
    assert 'if [[ "$actual" != "$EXPECTED_HEAD" ]]' in workflow
    assert "FAIL_CLOSED: checkout does not match exact original V2 source head" in workflow


def test_frozen_shadow_workflow_guards_the_actual_pr_diff_for_production_pickles():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "git fetch origin main" in workflow
    assert "git fetch origin main --depth=1" not in workflow
    assert "git diff --exit-code origin/main...HEAD -- '*.pkl'" in workflow
    assert "tests/test_serie_a_v2_frozen_shadow_runtime_lock.py" in workflow
