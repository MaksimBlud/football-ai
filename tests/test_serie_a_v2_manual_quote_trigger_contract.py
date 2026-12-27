"""Prevent event wiring from accidentally turning V2 into paid automated odds calls.

These are static safety regressions complementing the existing paid workflow
budget contract. The V2 trigger observes a successful *already manual* run;
it MUST NOT schedule or dispatch a new paid odds workflow.
"""
from pathlib import Path
import re

PAID = Path(".github/workflows/serie-a-odds-snapshots.yml")
FREE = Path(".github/workflows/serie-a-v2-forward-preview.yml")


def test_original_paid_serie_a_collector_remains_dispatch_only():
    paid = PAID.read_text(encoding="utf-8")
    header = paid.split("concurrency:", 1)[0]
    assert "name: Serie A Odds Snapshots" in header
    assert "workflow_dispatch:" in header
    assert "schedule:" not in header
    assert "workflow_run:" not in header
    assert "push:" not in header
    assert "repository_dispatch:" not in header
    assert "odds_api_budget_guard.py --max-cost 1" in paid
    assert "THE_ODDS_API_KEY:" in paid


def test_free_original_v2_observes_manual_paid_result_without_starting_provider():
    free = FREE.read_text(encoding="utf-8")
    assert 'name: Serie A V2 Original Forward-Only Preview' in free
    assert 'workflow_run:' in free
    assert '"Serie A Odds Snapshots"' in free
    assert 'completed' in free
    assert "github.event.workflow_run.conclusion == 'success'" in free
    assert "github.event.workflow_run.head_branch == 'main'" in free
    assert "github.event.workflow_run.event == 'workflow_dispatch'" in free
    assert "github.event_name != 'workflow_run'" in free
    assert 'schedule:' in free
    assert 'actions: read' in free
    assert 'contents: read' in free
    assert 'THE_ODDS_API_KEY' not in free
    assert 'scheduled_serie_a_odds_snapshot.py' not in free
    assert 'odds_api_budget_guard.py' not in free
    assert 'requests.post' not in free


def test_free_original_v2_still_preserves_archive_proof_and_no_bet():
    free = FREE.read_text(encoding="utf-8")
    runner = Path("serie_a_v2_forward_capture.py").read_text(encoding="utf-8")
    assert "tests/test_serie_a_v2_forward_capture.py" in free
    assert "serie_a_v2_asof_feature_manifest.py" in free
    assert "tests/test_serie_a_v2_asof_feature_manifest.py" in free
    assert "serie_a_v2_forward_capture.py" in free
    assert "--sources-output-dir" in free
    assert "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02" in free
    assert "verify_archive(" in runner
    assert "github_artifact_sha256=" in runner
    assert '"eligible_for_frozen_prospective_cohort": False' in runner
    assert '"no_bet": True' in runner
    assert '"paid_provider_calls": 0' in runner
    assert '"supabase_writes": 0' in runner


def test_current_form_v2_is_a_separate_predeclared_forward_only_cohort():
    import json

    policy = json.loads(Path("experiments/market_anchor_1x2_v2_current_form_policy.json").read_text(encoding="utf-8"))
    assert policy["experiment_id"] == "MARKET_ANCHOR_1X2_V2_CURRENT_FORM_FORWARD_ONLY"
    assert policy["frozen_original_candidate"]["artifact_sha256"] == "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    assert policy["feature_source"]["current_season_results_allowed_only_as_lagged_inputs"] is True
    assert policy["feature_source"]["same_calendar_day_matches_excluded"] is True
    assert policy["feature_source"]["must_be_archived_before_quote"] is True
    assert policy["feature_input_gate"]["count_query_reads_score_or_result_fields"] is False
    assert policy["feature_input_gate"]["does_not_open_target_outcome_evaluation_gate"] is True
    assert policy["target_outcome_evaluation_gate"]["minimum_completed_eligible_prospective_forecasts"] == 30
    assert policy["target_outcome_evaluation_gate"]["target_outcomes_read_before_gate"] is False
    assert policy["target_outcome_evaluation_gate"]["review_signal_requires"].startswith("After 30 eligible forward forecasts")
    assert policy["safety"]["production_writes"] is False
    assert policy["safety"]["supabase_writes"] is False
    assert policy["safety"]["paid_provider_calls"] == 0


def test_current_form_source_capture_and_forward_preview_never_trigger_paid_odds():
    source = Path(".github/workflows/serie-a-v2-current-form-source-capture.yml").read_text(encoding="utf-8")
    forward = Path(".github/workflows/serie-a-v2-current-form-forward-preview.yml").read_text(encoding="utf-8")
    for workflow in (source, forward):
        assert "THE_ODDS_API_KEY" not in workflow
        assert "scheduled_serie_a_odds_snapshot.py" not in workflow
        assert "odds_api_budget_guard.py" not in workflow
        assert "requests.post" not in workflow
        assert "contents: read" in workflow
    assert "workflow_run:" in forward
    assert '"Serie A V2 Current-Form Source Capture"' in forward
    assert '"Serie A Odds Snapshots"' in forward
    assert "github.event.workflow_run.event == 'workflow_dispatch'" in forward
    assert 'schedule:' in source
    assert 'workflow_dispatch:' in source
    assert 'workflow_dispatch:' in forward
    assert 'push:' in forward
    assert '"serie_a_v2_current_form_forward_capture.py"' in forward


def _workflow_step_block(workflow: str, step_name: str) -> str:
    marker = f"      - name: {step_name}\n"
    assert marker in workflow
    return workflow.split(marker, 1)[1].split("\n      - name:", 1)[0]


def test_original_forward_preview_is_default_denied_and_credentials_are_step_scoped():
    free = FREE.read_text(encoding="utf-8")
    workflow_header = free.split("jobs:", 1)[0]
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow_header

    job_environment = free.split("jobs:", 1)[1].split("steps:", 1)[0]
    assert "SUPABASE_URL:" not in job_environment
    assert "SUPABASE_KEY:" not in job_environment
    assert "GITHUB_TOKEN:" not in job_environment

    source_step = _workflow_step_block(
        free, "Attest original historical source ZIP from real GitHub Actions (no quotes read)"
    )
    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in source_step
    assert "GITHUB_TOKEN: ${{ github.token }}" in source_step

    capture_step = _workflow_step_block(
        free, "Generate actual original frozen V2 source-verified read-only preview"
    )
    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in capture_step
    assert "SUPABASE_URL: ${{ secrets.SUPABASE_URL }}" in capture_step
    assert "SUPABASE_KEY: ${{ secrets.SUPABASE_KEY }}" in capture_step
    assert "GITHUB_TOKEN: ${{ github.token }}" in capture_step

    upload_step = _workflow_step_block(
        free, "Save immutable original V2 predictions and exact older source bytes"
    )
    assert "if: ${{ success() && env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in upload_step
    assert "always()" not in upload_step
    assert "if: always()" not in free


CURRENT_FORM_SOURCE = Path(".github/workflows/serie-a-v2-current-form-source-capture.yml")
CURRENT_FORM_FORWARD = Path(".github/workflows/serie-a-v2-current-form-forward-preview.yml")
FREE_DIAGNOSTIC = Path(".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml")


def _assert_default_denied_live_steps(
    workflow: str,
    *,
    live_step_name: str,
    upload_step_name: str,
    step_credentials: tuple[str, ...],
):
    workflow_header = workflow.split("jobs:", 1)[0]
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow_header

    job_environment = workflow.split("jobs:", 1)[1].split("steps:", 1)[0]
    for credential in ("SUPABASE_URL:", "SUPABASE_KEY:", "GITHUB_TOKEN:"):
        assert credential not in job_environment

    live_step = _workflow_step_block(workflow, live_step_name)
    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in live_step
    for credential in step_credentials:
        assert credential in live_step

    upload_step = _workflow_step_block(workflow, upload_step_name)
    assert "if: ${{ success() && env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in upload_step
    assert "always()" not in upload_step
    assert "if: always()" not in workflow


def test_all_original_v2_source_workflows_are_default_denied_and_keep_their_schedules():
    cases = (
        (
            FREE,
            "Attest original historical source ZIP from real GitHub Actions (no quotes read)",
            "Save immutable original V2 predictions and exact older source bytes",
            ("GITHUB_TOKEN: ${{ github.token }}",),
            'cron: "8 8 * * *"',
        ),
        (
            CURRENT_FORM_SOURCE,
            "Capture frozen historical seasons plus gated current-form source",
            "Archive source bytes and gate manifest for future quotes only",
            ("SUPABASE_URL: ${{ secrets.SUPABASE_URL }}", "SUPABASE_KEY: ${{ secrets.SUPABASE_KEY }}"),
            'cron: "50 5 * * *"',
        ),
        (
            CURRENT_FORM_FORWARD,
            "Generate read-only current-form V2 shadow from already saved quotes",
            "Archive pre-kickoff V2 shadow and exact source ZIPs",
            ("SUPABASE_URL: ${{ secrets.SUPABASE_URL }}", "SUPABASE_KEY: ${{ secrets.SUPABASE_KEY }}", "GITHUB_TOKEN: ${{ github.token }}"),
            'cron: "18 8 * * *"',
        ),
        (
            FREE_DIAGNOSTIC,
            "Fetch and SHA-archive public source, preview original frozen V2 diagnostics",
            "Archive diagnostic and exact public CSV bytes for provenance",
            ("SUPABASE_URL: ${{ secrets.SUPABASE_URL }}", "SUPABASE_KEY: ${{ secrets.SUPABASE_KEY }}"),
            'cron: "13 6 * * *"',
        ),
    )
    for path, live_step, upload_step, credentials, cron in cases:
        workflow = path.read_text(encoding="utf-8")
        _assert_default_denied_live_steps(
            workflow,
            live_step_name=live_step,
            upload_step_name=upload_step,
            step_credentials=credentials,
        )
        assert cron in workflow


IMMUTABLE_ACTION_PINS = {
    "actions/checkout": "11bd71901bbe5b1630ceea73d27597364c9af683",
    "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
    "actions/upload-artifact": "ea165f8d65b6e75b540449e92b4886f43607fa02",
}

ORIGINAL_V2_LIVE_WORKFLOWS = (
    FREE,
    CURRENT_FORM_SOURCE,
    CURRENT_FORM_FORWARD,
    FREE_DIAGNOSTIC,
)


def test_all_original_v2_live_workflows_use_immutable_action_pins():
    for path in ORIGINAL_V2_LIVE_WORKFLOWS:
        workflow = path.read_text(encoding="utf-8")
        action_refs = re.findall(r"^\s*(?:-\s*)?uses:\s*([^\s]+)", workflow, re.MULTILINE)
        expected = [
            f"actions/checkout@{IMMUTABLE_ACTION_PINS['actions/checkout']}",
            f"actions/setup-python@{IMMUTABLE_ACTION_PINS['actions/setup-python']}",
            f"actions/upload-artifact@{IMMUTABLE_ACTION_PINS['actions/upload-artifact']}",
        ]
        assert action_refs == expected, (str(path), action_refs)
        assert (
            f"uses: actions/checkout@{IMMUTABLE_ACTION_PINS['actions/checkout']}\n"
            "        with:\n"
            "          persist-credentials: false"
        ) in workflow
