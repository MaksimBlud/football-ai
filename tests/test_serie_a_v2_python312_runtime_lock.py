from __future__ import annotations

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
LOCK_PATH = ROOT / "requirements" / "v2-core-py312.lock"
WORKFLOWS = (
    ".github/workflows/serie-a-v2-forward-preview.yml",
    ".github/workflows/serie-a-v2-current-form-source-capture.yml",
    ".github/workflows/serie-a-v2-current-form-forward-preview.yml",
    ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml",
)
REQUIRED_DISTRIBUTIONS = {
    "numpy", "pandas", "scipy", "scikit-learn", "requests", "supabase",
    "python-dotenv", "pytest", "postgrest", "realtime", "storage3",
    "supabase-auth", "supabase-functions", "six",
}


def _normalized_name(value: str) -> str:
    return re.sub(r"[-_.]+", "-", value).lower()


def _lock_lines() -> list[str]:
    return [
        line.strip()
        for line in LOCK_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def test_python312_lock_contains_unique_exact_version_pins() -> None:
    lines = _lock_lines()
    assert lines
    assert lines == sorted(lines)
    names = []
    for line in lines:
        match = re.fullmatch(
            r"([A-Za-z0-9][A-Za-z0-9_.-]*)==([A-Za-z0-9][A-Za-z0-9_.+!-]*)",
            line,
        )
        assert match, f"non-exact or unsupported lock entry: {line}"
        names.append(_normalized_name(match.group(1)))
    assert len(names) == len(set(names))
    assert REQUIRED_DISTRIBUTIONS <= set(names)


def test_all_live_original_v2_python312_workflows_use_the_same_lock() -> None:
    install = "python -m pip install --no-deps -r requirements/v2-core-py312.lock"
    for relative in WORKFLOWS:
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        assert 'python-version: "3.12"' in workflow, relative
        assert "cache-dependency-path: requirements/v2-core-py312.lock" in workflow, relative
        assert install in workflow, relative
        assert "python -m pip check" in workflow, relative
        assert "python -m pip install pandas numpy scipy scikit-learn requests supabase python-dotenv pytest" not in workflow
