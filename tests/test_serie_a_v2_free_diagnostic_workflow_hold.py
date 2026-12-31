from pathlib import Path


WORKFLOW = Path(".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml")


def test_daily_schedule_is_preserved_but_source_access_is_disabled_by_default():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert 'cron: "13 6 * * *"' in text
    assert 'MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED: "false"' in text
    assert "workflow_dispatch:" in text
    assert "pull_request:" in text
    assert "ref: ${{ github.event.pull_request.head.sha || github.sha }}" in text
    assert 'echo "PASS: exact source HEAD $actual"' in text


def test_supabase_credentials_are_step_scoped_behind_the_source_gate():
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
    assert "MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED == 'true'" in fetch_step
    assert "SUPABASE_URL: ${{ secrets.SUPABASE_URL }}" in fetch_step
    assert "SUPABASE_KEY: ${{ secrets.SUPABASE_KEY }}" in fetch_step

    archive_step = text.split(
        "- name: Archive diagnostic and exact public CSV bytes for provenance",
        1,
    )[1]
    assert "always() && env.MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED == 'true'" in archive_step
