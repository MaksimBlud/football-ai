from __future__ import annotations

from importlib import metadata
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "requirements" / "v2-source-py312.lock"
WORKFLOWS = (
    ".github/workflows/serie-a-v2-forward-preview.yml",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml",
)


def _canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _parse_lock() -> dict[str, tuple[str, str]]:
    entries: dict[str, tuple[str, str]] = {}
    for raw in LOCK.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.+!-]+", line):
            raise AssertionError(f"source runtime lock is not exact: {line!r}")
        name, version = line.split("==", 1)
        key = _canonical(name)
        if key in entries:
            raise AssertionError(f"duplicate source runtime package: {name}")
        entries[key] = (name, version)
    return entries


def test_source_runtime_lock_matches_the_observed_successful_python_31216_run() -> None:
    versions = {key: version for key, (_, version) in _parse_lock().items()}
    assert len(versions) == 48
    expected = {
        "numpy": "2.5.5",
        "pandas": "3.1.2",
        "scipy": "1.18.1",
        "scikit-learn": "1.10.0",
        "requests": "2.34.2",
        "supabase": "2.34.1",
        "python-dotenv": "1.2.4",
        "pytest": "9.2.0",
    }
    for package, version in expected.items():
        assert versions.get(package) == version


def test_every_locked_source_runtime_package_is_installed_at_the_exact_version() -> None:
    for key, (name, expected) in _parse_lock().items():
        actual = metadata.version(name)
        assert actual == expected, f"{key}: expected {expected}, found {actual}"


def test_all_original_v2_source_workflows_use_the_same_exact_runtime() -> None:
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        assert 'python-version: "3.12.16"' in workflow, relative
        assert "python -m pip install -r requirements/v2-source-py312.lock" in workflow, relative
        assert "python -m pip check" in workflow, relative
        assert "python -m pip freeze --all | sort" in workflow, relative
        assert "tests/test_v2_source_runtime_lock.py" in workflow, relative
        assert "python -m pip install pandas numpy scipy scikit-learn requests supabase python-dotenv pytest" not in workflow, relative


def test_all_source_workflow_push_filters_include_lock_and_regression_test() -> None:
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        assert '- "requirements/v2-source-py312.lock"' in workflow, relative
        assert '- "tests/test_v2_source_runtime_lock.py"' in workflow, relative


def test_original_v2_source_workflows_pin_third_party_actions() -> None:
    pinned = {
        "actions/checkout": "11bd71901bbe5b1630ceea73d27597364c9af683",
        "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
    }
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        for action, expected_sha in pinned.items():
            assert f"uses: {action}@{expected_sha}" in workflow, relative
        assert "persist-credentials: false" in workflow, relative
