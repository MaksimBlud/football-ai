from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "requirements" / "v2-core-py311.lock"
WORKFLOW = ROOT / ".github" / "workflows" / "serie-a-frozen-v2-shadow-tests.yml"


def _parse_lock() -> dict[str, str]:
    entries: dict[str, str] = {}
    for raw in LOCK.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.+!-]+", line):
            raise AssertionError(f"runtime lock contains a non-exact requirement: {line}")
        name, version = line.split("==", 1)
        key = re.sub(r"[-_.]+", "-", name).lower()
        if key in entries:
            raise AssertionError(f"runtime lock contains duplicate package: {name}")
        entries[key] = version
    return entries


def test_saved_quote_pagination_runtime_lock_is_exact_and_complete() -> None:
    versions = _parse_lock()
    expected = {
        "numpy": "2.4.6",
        "pandas": "3.1.2",
        "scipy": "1.17.1",
        "scikit-learn": "1.9.1",
        "requests": "2.34.2",
        "pytest": "9.2.0",
    }
    assert len(versions) >= 40
    for package, version in expected.items():
        assert versions.get(package) == version


def test_saved_quote_pagination_workflow_uses_the_locked_runtime() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert 'python-version: "3.11.18"' in workflow
    assert "python -m pip install -r requirements/v2-core-py311.lock" in workflow
    assert "python -m pip check" in workflow
    assert "python -m pip freeze --all | sort" in workflow
    assert "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" in workflow
    assert "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" in workflow
    assert "persist-credentials: false" in workflow
    assert "python -m pip install --upgrade pip" not in workflow
    assert "python -m pip install pytest numpy pandas scipy scikit-learn requests supabase" not in workflow
    assert "tests/test_v2_saved_quote_runtime_lock.py" in workflow
    assert "git diff --exit-code origin/main...HEAD -- research/models/market_anchor_v2_serie_a_frozen_candidate.json" in workflow
    assert "git diff --name-only origin/main...HEAD -- '*.pkl'" in workflow

LIVE_WORKFLOWS = (
    ROOT / ".github" / "workflows" / "serie-a-v2-current-form-source-capture.yml",
    ROOT / ".github" / "workflows" / "serie-a-v2-current-form-forward-preview.yml",
    ROOT / ".github" / "workflows" / "serie-a-v2-forward-preview.yml",
    ROOT / ".github" / "workflows" / "serie-a-v2-free-real-quote-diagnostic.yml",
)


def test_all_live_original_v2_workflows_use_the_same_locked_runtime() -> None:
    for path in LIVE_WORKFLOWS:
        workflow = path.read_text(encoding="utf-8")
        assert 'python-version: "3.11.18"' in workflow
        assert "cache-dependency-path: requirements/v2-core-py311.lock" in workflow
        assert "python -m pip install -r requirements/v2-core-py311.lock" in workflow
        assert "python -m pip check" in workflow
        assert "python -m pip freeze --all | sort" in workflow
        assert "python -m pip install pandas numpy scipy scikit-learn requests supabase python-dotenv pytest" not in workflow
        assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow
        assert "tests/test_v2_saved_quote_runtime_lock.py" in workflow
