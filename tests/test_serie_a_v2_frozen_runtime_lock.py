from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "research" / "locks" / "market-anchor-v2-forward-py312.lock"
WORKFLOWS = (
    ".github/workflows/market-anchor-1x2-v2-shadow-validation.yml",
    ".github/workflows/serie-a-frozen-v2-shadow-tests.yml",
)
LOCK_INSTALL = "python -m pip install -r research/locks/market-anchor-v2-forward-py312.lock"
CHECKOUT = "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"
SETUP_PYTHON = "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065"


def _lock_versions():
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
    assert len(names) == len(set(names)), "duplicate package in frozen V2 runtime lock"
    return dict(entries)


def test_frozen_original_v2_runtime_lock_matches_forward_numeric_core():
    versions = _lock_versions()
    assert versions["numpy"] == "2.4.6"
    assert versions["scipy"] == "1.17.1"
    assert versions["pandas"] == "3.1.1"
    assert versions["scikit-learn"] == "1.9.1"
    assert versions["requests"] == "2.34.2"
    assert versions["supabase"] == "2.34.1"
    assert versions["pytest"] == "9.2.0"


def test_original_frozen_shadow_validation_workflows_use_the_same_pinned_runtime():
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        assert 'python-version: "3.12"' in workflow, relative
        assert LOCK_INSTALL in workflow, relative
        assert "python -m pip check" in workflow, relative
        assert CHECKOUT in workflow, relative
        assert SETUP_PYTHON in workflow, relative
        assert "persist-credentials: false" in workflow, relative
        assert "research/locks/market-anchor-v2-forward-py312.lock" in workflow, relative
        assert "tests/test_serie_a_v2_frozen_runtime_lock.py" in workflow, relative
        assert "pip install --upgrade pip" not in workflow, relative
        assert "pip install numpy pandas scipy scikit-learn requests pytest" not in workflow, relative
        assert "schedule:" not in workflow, relative



def test_frozen_shadow_workflow_push_and_pr_path_filters_list_runtime_tests_individually():
    workflow = (ROOT / WORKFLOWS[1]).read_text(encoding="utf-8")
    newline = chr(10)
    push_paths = workflow.split("  push:" + newline, 1)[1].split("  pull_request:" + newline, 1)[0]
    pull_request_paths = workflow.split("  pull_request:" + newline, 1)[1].split(newline + "permissions:" + newline, 1)[0]

    for section_name, section in (
        ("push", push_paths),
        ("pull_request", pull_request_paths),
    ):
        assert '      - "tests/test_serie_a_v2_workflow_external_access_hold.py"' + newline in section, section_name
        assert '      - "tests/test_serie_a_v2_frozen_runtime_lock.py"' + newline in section, section_name
        assert '      - "tests/test_serie_a_v2_workflow_external_access_hold.py tests/test_serie_a_v2_frozen_runtime_lock.py"' not in section, section_name
