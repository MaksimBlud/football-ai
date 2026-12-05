from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "research" / "locks" / "market-anchor-v2-forward-py312.lock"
WORKFLOWS = {
    ".github/workflows/serie-a-v2-forward-preview.yml": "8 8 * * *",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml": "50 5 * * *",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml": "18 8 * * *",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml": "13 6 * * *",
}
LOCK_INSTALL = "python -m pip install -r research/locks/market-anchor-v2-forward-py312.lock"
LOCK_TEST = "tests/test_serie_a_v2_live_runtime_lock.py"


def test_original_v2_python312_lock_is_exact_and_complete():
    entries = []
    for raw in LOCK.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        assert re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.+!-]+", line), line
        name, version = line.split("==", 1)
        entries.append((name.lower().replace("_", "-"), version))
    names = [name for name, _ in entries]
    assert len(entries) >= 45
    assert len(names) == len(set(names)), "duplicate package in original V2 lock"
    versions = dict(entries)
    assert versions["numpy"] == "2.4.6"
    assert versions["scipy"] == "1.17.1"
    for package in ("pandas", "scikit-learn", "requests", "supabase", "pytest"):
        assert package in versions


def test_all_original_v2_live_workflows_consume_the_same_exact_lock():
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        assert LOCK_INSTALL in workflow, relative
        assert "python -m pip check" in workflow, relative
        assert LOCK_TEST in workflow, relative
        assert "python -m pip install pandas numpy scipy scikit-learn requests supabase python-dotenv pytest" not in workflow, relative
        assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow, relative
        assert "market_anchor_v2_workflow_access_preflight.py" in workflow, relative
        assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in workflow, relative
        assert f'cron: "{WORKFLOWS[relative]}"' in workflow, relative


def test_lock_and_regression_test_are_in_each_workflow_path_filter():
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        assert "research/locks/market-anchor-v2-forward-py312.lock" in workflow, relative
        assert LOCK_TEST in workflow, relative
