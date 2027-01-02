from pathlib import Path

WORKFLOW = Path(".github/workflows/serie-a-v2-current-form-source-capture.yml")
FLAG = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"
LIVE_GATE = "${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}"
UPLOAD_GATE = "${{ success() && env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}"


def test_daily_schedule_and_pull_request_validation_are_preserved_under_root_hold():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert 'cron: "50 5 * * *"' in text
    assert f'{FLAG}: "false"' in text
    assert "workflow_dispatch:" in text
    assert "pull_request:" in text
    assert "schedule:" in text
    assert "push:" in text
    assert "ref: ${{ github.event.pull_request.head.sha || github.sha }}" in text
    assert "EXPECTED_HEAD: ${{ github.event.pull_request.head.sha || github.sha }}" in text
    assert 'echo "PASS: exact source HEAD $actual"' in text
    assert "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" in text
    assert "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" in text
    assert "persist-credentials: false" in text


def test_supabase_credentials_are_step_scoped_behind_the_shared_root_hold():
    text = WORKFLOW.read_text(encoding="utf-8")
    job_header = text.split("    steps:", 1)[0]
    assert "SUPABASE_URL" not in job_header
    assert "SUPABASE_KEY" not in job_header
    assert "MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED" not in text

    capture = text.split(
        "- name: Capture frozen historical seasons plus gated current-form source",
        1,
    )[1].split(
        "- name: Archive source bytes and gate manifest for future quotes only",
        1,
    )[0]
    assert f"if: {LIVE_GATE}" in capture
    assert "SUPABASE_URL: ${{ secrets.SUPABASE_URL }}" in capture
    assert "SUPABASE_KEY: ${{ secrets.SUPABASE_KEY }}" in capture

    skip = text.split(
        "- name: Keep public CSV source access disabled pending rights clearance",
        1,
    )[1].split(
        "- name: Capture frozen historical seasons plus gated current-form source",
        1,
    )[0]
    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED != 'true' }}" in skip


def test_source_artifact_upload_is_gated_and_uses_immutable_action_sha():
    text = WORKFLOW.read_text(encoding="utf-8")
    archive = text.split(
        "- name: Archive source bytes and gate manifest for future quotes only",
        1,
    )[1]
    assert f"if: {UPLOAD_GATE}" in archive
    assert "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02" in archive
    assert "actions/upload-artifact@v4" not in archive
