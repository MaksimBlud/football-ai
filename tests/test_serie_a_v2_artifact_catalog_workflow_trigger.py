"""Keep shared V2 artifact-catalog edits inside the offline shadow CI path filter."""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "serie-a-frozen-v2-shadow-tests.yml"


def test_shared_artifact_catalog_helper_triggers_frozen_shadow_validation():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    pull_request = workflow.split("  pull_request:", 1)[1].split("\npermissions:", 1)[0]
    assert '"serie_a_v2_artifact_catalog.py"' in pull_request
    assert '"tests/test_serie_a_v2_artifact_catalog_workflow_trigger.py"' in pull_request
    assert "python -m pytest -q" in workflow
    pytest_command = workflow.split("python -m pytest -q", 1)[1].split("\n      - name:", 1)[0]
    assert "tests/test_serie_a_v2_artifact_catalog_workflow_trigger.py" in pytest_command
