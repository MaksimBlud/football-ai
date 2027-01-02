from pathlib import Path

WORKFLOW = Path(".github/workflows/serie-a-v2-current-form-source-capture.yml")


def test_daily_schedule_is_preserved_and_public_source_access_is_default_deny():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert 'cron: "50 5 * * *"' in text
    assert 'MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED: "false"' in text
    assert "workflow_dispatch:" in text
    assert "pull_request:" in text
    assert "ref: \${{ github.event.pull_request.head.sha || github.sha }}" in text
    assert 'echo "PASS: exact source HEAD $actual"' in text


def test_supabase_credentials_and_source_capture_are_inside_the_closed_gate():
    text = WORKFLOW.read_text(encoding="utf-8")
    job_header = text.split("    steps:", 1)[0]
    assert "SUPABASE_URL" not in job_header
    assert "SUPABASE_KEY" not in job_header

    capture = text.split(
        "- name: Capture frozen historical seasons plus gated current-form source",
        1,
    )[1].split(
        "- name: Archive source bytes and gate manifest for future quotes only",
        1,
    )[0]
    assert "MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED == 'true'" in capture
    assert "SUPABASE_URL: \${{ secrets.SUPABASE_URL }}" in capture
    assert "SUPABASE_KEY: \${{ secrets.SUPABASE_KEY }}" in capture

    skip = text.split(
        "- name: Keep public CSV source access disabled pending rights clearance",
        1,
    )[1].split(
        "- name: Capture frozen historical seasons plus gated current-form source",
        1,
    )[0]
    assert "MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED != 'true'" in skip


def test_source_artifact_upload_is_also_disabled_until_clearance():
    text = WORKFLOW.read_text(encoding="utf-8")
    archive = text.split(
        "- name: Archive source bytes and gate manifest for future quotes only",
        1,
    )[1]
    assert "success() && env.MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED == 'true'" in archive
