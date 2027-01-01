from pathlib import Path

WORKFLOW = Path(".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml")


def test_daily_schedule_is_preserved_and_source_access_defaults_to_hold():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert 'cron: "13 6 * * *"' in text
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in text
    assert "workflow_dispatch:" in text
    assert "pull_request:" in text
    assert "ref: ${{ github.event.pull_request.head.sha || github.sha }}" in text
    assert 'echo "PASS: exact source HEAD $actual"' in text


def test_source_fetch_and_artifact_upload_remain_fail_closed_and_secrets_step_scoped():
    text = WORKFLOW.read_text(encoding="utf-8")
    before_steps = text.split("    steps:", 1)[0]
    assert "SUPABASE_URL" not in before_steps
    assert "SUPABASE_KEY" not in before_steps

    fetch_step = text.split(
        "- name: Fetch and SHA-archive public source, preview original frozen V2 diagnostics",
        1,
    )[1].split(
        "- name: Archive diagnostic and exact public CSV bytes for provenance",
        1,
    )[0]
    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in fetch_step
    assert "SUPABASE_URL: ${{ secrets.SUPABASE_URL }}" in fetch_step
    assert "SUPABASE_KEY: ${{ secrets.SUPABASE_KEY }}" in fetch_step

    archive_step = text.split(
        "- name: Archive diagnostic and exact public CSV bytes for provenance",
        1,
    )[1]
    assert "if: ${{ success() && env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in archive_step


def test_exact_head_checkout_is_pinned_and_credentials_are_not_persisted():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" in text
    checkout = text.split("      - uses: actions/checkout@", 1)[1].split(
        "      - name: Verify exact source HEAD", 1
    )[0]
    assert "persist-credentials: false" in checkout
    assert "ref: ${{ github.event.pull_request.head.sha || github.sha }}" in checkout
