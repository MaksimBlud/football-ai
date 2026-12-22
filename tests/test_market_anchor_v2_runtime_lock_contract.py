from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/market-anchor-1x2-v2-shadow-validation.yml"
LOCK = ROOT / "requirements/v2-core-py312.lock"


def _pins():
    rows = []
    for raw in LOCK.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)", line)
        assert match, f"runtime lock row is not an exact package pin: {raw!r}"
        rows.append((match.group(1).lower().replace("_", "-"), match.group(2)))
    names = [name for name, _ in rows]
    assert len(names) == len(set(names)), "runtime lock contains duplicate normalized package names"
    return dict(rows)


def test_original_shadow_validation_uses_the_shared_pinned_python312_runtime():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert 'python-version: "3.12"' in workflow
    assert "cache-dependency-path: requirements/v2-core-py312.lock" in workflow
    assert "python -m pip install --no-deps -r requirements/v2-core-py312.lock" in workflow
    assert "python -m pip check" in workflow
    assert "requirements/v2-core-py312.lock" in workflow
    assert "tests/test_market_anchor_v2_runtime_lock_contract.py" in workflow
    assert "pip install numpy pandas scipy scikit-learn requests pytest" not in workflow


def test_runtime_lock_pins_every_direct_shadow_validation_dependency():
    pins = _pins()
    required = {"numpy", "pandas", "scipy", "scikit-learn", "requests", "pytest"}
    assert required <= pins.keys()
    assert len(pins) >= len(required)


def test_validation_workflow_remains_offline_and_has_no_live_or_paid_entrypoint():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    for forbidden in (
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "THE_ODDS_API",
        "workflow_dispatch:",
        "schedule:",
        "upload-artifact",
    ):
        assert forbidden not in workflow
