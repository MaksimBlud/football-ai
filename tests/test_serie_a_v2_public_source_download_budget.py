from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import serie_a_v2_public_source_download_budget as budget


UTC = timezone.utc
SOURCE_PATH = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
DIAGNOSTIC_PATH = ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml"
SHA = "a" * 40


class FakeResponse:
    def __init__(self, url, payload, status=200):
        self.url = url
        self.payload = payload
        self.status_code = status

    def json(self):
        return self.payload


def test_first_download_is_allowed_without_any_marker():
    allowed, next_allowed = budget.decide_download_permission(
        now=datetime(2026, 11, 2, tzinfo=UTC), latest_attempt_at=None
    )
    assert allowed is True
    assert next_allowed is None


@pytest.mark.parametrize("hours,allowed", [(169, False), (169.99, False), (170, True), (240, True)])
def test_each_workflow_has_a_170_hour_cooldown(hours, allowed):
    latest = datetime(2026, 11, 1, tzinfo=UTC)
    now = latest + timedelta(hours=hours)
    actual, next_allowed = budget.decide_download_permission(
        now=now, latest_attempt_at=latest
    )
    assert actual is allowed
    assert next_allowed == latest + timedelta(hours=170)


def test_two_workflows_each_get_one_slot_per_seven_day_span_without_starvation():
    assert budget.MIN_DOWNLOAD_INTERVAL > timedelta(days=7)
    assert set(budget.ALLOWED_WORKFLOW_PATHS) == {SOURCE_PATH, DIAGNOSTIC_PATH}
    start = datetime(2026, 11, 2, 5, 50, tzinfo=UTC)
    diagnostic = start + timedelta(minutes=23)
    attempts = [
        (SOURCE_PATH, start),
        (DIAGNOSTIC_PATH, diagnostic),
        (SOURCE_PATH, start + budget.MIN_DOWNLOAD_INTERVAL),
        (DIAGNOSTIC_PATH, diagnostic + budget.MIN_DOWNLOAD_INTERVAL),
    ]
    for workflow_path in budget.ALLOWED_WORKFLOW_PATHS:
        times = [at for path, at in attempts if path == workflow_path]
        assert all((right - left) >= budget.MIN_DOWNLOAD_INTERVAL for left, right in zip(times, times[1:]))
    for window_start in (start, diagnostic, start + timedelta(days=1)):
        in_window = [at for _, at in attempts if window_start <= at < window_start + timedelta(days=7)]
        assert len(in_window) <= 2
    source_allowed, _ = budget.decide_download_permission(now=diagnostic, latest_attempt_at=start)
    diagnostic_allowed, _ = budget.decide_download_permission(now=diagnostic, latest_attempt_at=diagnostic - budget.MIN_DOWNLOAD_INTERVAL)
    assert source_allowed is False
    assert diagnostic_allowed is True


def test_offsetless_and_future_clocks_fail_closed():
    with pytest.raises(ValueError, match="real UTC offset"):
        budget.decide_download_permission(
            now=datetime(2026, 11, 2), latest_attempt_at=None
        )
    with pytest.raises(ValueError, match="future"):
        budget.decide_download_permission(
            now=datetime(2026, 11, 2, tzinfo=UTC),
            latest_attempt_at=datetime(2026, 11, 3, tzinfo=UTC),
        )


def test_marker_is_metadata_only_and_pins_approved_workflow():
    marker = budget.build_attempt_marker(
        now=datetime(2026, 11, 2, tzinfo=UTC),
        workflow_path=SOURCE_PATH,
        run_id=123,
        head_sha=SHA,
        latest_attempt_at=None,
    )
    assert marker["schema_version"] == "SERIE_A_V2_PUBLIC_SOURCE_DOWNLOAD_ATTEMPT_V1"
    assert marker["minimum_interval_hours"] == 170
    assert marker["no_paid_provider_calls"] is True
    assert marker["budget_guard_uses_supabase"] is False
    assert marker["budget_guard_reads_target_outcomes"] is False
    assert not any(key.lower() in {"score", "result", "home_goals", "away_goals", "ftr"} for key in marker)


def test_marker_rejects_unapproved_workflow_or_bad_identity():
    with pytest.raises(ValueError, match="not allowed"):
        budget.build_attempt_marker(
            now=datetime(2026, 11, 2, tzinfo=UTC),
            workflow_path=".github/workflows/other.yml",
            run_id=123,
            head_sha=SHA,
            latest_attempt_at=None,
        )
    with pytest.raises(ValueError, match="positive"):
        budget.build_attempt_marker(
            now=datetime(2026, 11, 2, tzinfo=UTC),
            workflow_path=SOURCE_PATH,
            run_id=0,
            head_sha=SHA,
            latest_attempt_at=None,
        )


@pytest.mark.parametrize("event", ["schedule", "workflow_run"])
def test_discovery_uses_only_exact_main_marker_and_verifies_parent_run(event):
    artifact_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    run_url = f"{budget.GITHUB_API}/actions/runs/123"
    artifact = {
        "id": 99,
        "name": budget.MARKER_ARTIFACT_NAME,
        "expired": False,
        "created_at": "2026-11-01T00:00:00Z",
        "workflow_run": {"id": 123, "head_branch": "main", "head_sha": SHA},
    }
    run = {
        "id": 123,
        "path": SOURCE_PATH,
        "head_branch": "main",
        "head_sha": SHA,
        "event": event,
        "status": "completed",
        "created_at": "2026-11-01T00:00:00Z",
        "updated_at": "2026-11-01T00:01:00Z",
    }
    calls = []

    def get(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse(url, {"total_count": 1, "artifacts": [artifact]} if url == artifact_url else run)

    latest = budget.discover_latest_download_attempt(token="test-token", workflow_path=SOURCE_PATH, get=get)
    assert latest == datetime(2026, 11, 1, tzinfo=UTC)
    assert [x[0] for x in calls] == [artifact_url, run_url]
    assert all(x[1]["allow_redirects"] is False for x in calls)


def test_other_workflow_marker_does_not_block_requested_workflow():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    source_run_url = f"{budget.GITHUB_API}/actions/runs/123"
    diagnostic_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name=serie-a-v2-free-real-quote-diagnostic"
        "&per_page=100&page=1"
    )
    marker = {
        "id": 99,
        "name": budget.MARKER_ARTIFACT_NAME,
        "expired": False,
        "created_at": "2026-11-02T05:50:00Z",
        "workflow_run": {"id": 123, "head_branch": "main", "head_sha": SHA},
    }
    source_run = {
        "id": 123,
        "path": SOURCE_PATH,
        "head_branch": "main",
        "head_sha": SHA,
        "event": "schedule",
        "status": "completed",
        "conclusion": "success",
        "created_at": "2026-11-02T05:50:00Z",
        "updated_at": "2026-11-02T05:51:00Z",
    }
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        if url == marker_url:
            return FakeResponse(url, {"total_count": 1, "artifacts": [marker]})
        if url == source_run_url:
            return FakeResponse(url, source_run)
        if url == diagnostic_url:
            return FakeResponse(url, {"total_count": 0, "artifacts": []})
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    assert budget.discover_latest_download_attempt(
        token="test-token", workflow_path=DIAGNOSTIC_PATH, get=get
    ) is None
    assert calls == [marker_url, source_run_url, diagnostic_url]


def test_discovery_ignores_non_main_artifact_without_run_lookup():
    artifact_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    artifact = {
        "id": 99,
        "name": budget.MARKER_ARTIFACT_NAME,
        "expired": False,
        "created_at": "2026-11-01T00:00:00Z",
        "workflow_run": {"id": 123, "head_branch": "feature", "head_sha": SHA},
    }
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        return FakeResponse(url, {"total_count": 1, "artifacts": [artifact]})

    assert budget.discover_latest_download_attempt(token="test-token", workflow_path=SOURCE_PATH, get=get) is None
    assert calls == [artifact_url, f"{budget.GITHUB_API}/actions/artifacts?name=serie-a-v2-current-form-source-capture&per_page=100&page=1"]


@pytest.mark.parametrize("mutation", ["wrong_path", "wrong_sha", "wrong_event", "push_event", "missing_parent"])
def test_bad_main_marker_parent_fails_closed(mutation):
    artifact_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    artifact = {
        "id": 99,
        "name": budget.MARKER_ARTIFACT_NAME,
        "expired": False,
        "created_at": "2026-11-01T00:00:00Z",
        "workflow_run": {"id": 123, "head_branch": "main", "head_sha": SHA},
    }
    run = {
        "id": 123,
        "path": SOURCE_PATH,
        "head_branch": "main",
        "head_sha": SHA,
        "event": "schedule",
        "status": "completed",
        "created_at": "2026-11-01T00:00:00Z",
        "updated_at": "2026-11-01T00:01:00Z",
    }
    if mutation == "wrong_path":
        run["path"] = ".github/workflows/unrelated.yml"
    elif mutation == "wrong_sha":
        run["head_sha"] = "b" * 40
    elif mutation == "wrong_event":
        run["event"] = "pull_request"
    elif mutation == "push_event":
        run["event"] = "push"
    elif mutation == "missing_parent":
        artifact["workflow_run"] = None

    def get(url, **kwargs):
        if url == artifact_url:
            return FakeResponse(url, {"total_count": 1, "artifacts": [artifact]})
        return FakeResponse(url, run)

    with pytest.raises(ValueError):
        budget.discover_latest_download_attempt(token="test-token", workflow_path=SOURCE_PATH, get=get)


def test_truncated_marker_catalog_fails_closed_before_budget_admission():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    partial = {
        "id": 99,
        "name": budget.MARKER_ARTIFACT_NAME,
        "expired": False,
        "created_at": "2026-11-01T00:00:00Z",
        "workflow_run": {"id": 123, "head_branch": "main", "head_sha": SHA},
    }

    def get(url, **kwargs):
        assert url == marker_url
        # A short response page must not be mistaken for a complete catalog
        # when GitHub says additional pages exist.
        return FakeResponse(url, {"total_count": 150, "artifacts": [partial] * 50})

    with pytest.raises(ValueError, match="pagination is incomplete"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )


def test_truncated_legacy_catalog_fails_closed_before_budget_admission():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    legacy_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name=serie-a-v2-current-form-source-capture"
        "&per_page=100&page=1"
    )
    legacy = {
        "id": 100,
        "name": "serie-a-v2-current-form-source-capture",
        "expired": False,
        "created_at": "2026-11-01T00:00:00Z",
        "workflow_run": {"id": 123, "head_branch": "main", "head_sha": SHA},
    }

    def get(url, **kwargs):
        if url == marker_url:
            return FakeResponse(url, {"total_count": 0, "artifacts": []})
        if url == legacy_url:
            return FakeResponse(url, {"total_count": 150, "artifacts": [legacy] * 50})
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    with pytest.raises(ValueError, match="pagination is incomplete"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )


def test_artifact_catalog_total_count_must_remain_stable_across_pages():
    first_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    second_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=2"
    )
    unrelated = {
        "name": budget.MARKER_ARTIFACT_NAME,
        "expired": False,
        "created_at": "2026-11-01T00:00:00Z",
        "workflow_run": {"id": 123, "head_branch": "feature", "head_sha": SHA},
    }
    first_page = [{**unrelated, "id": artifact_id} for artifact_id in range(1, 101)]
    second_page = [{**unrelated, "id": 101}, {**unrelated, "id": 102}]
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        if url == first_url:
            return FakeResponse(url, {"total_count": 101, "artifacts": first_page})
        if url == second_url:
            return FakeResponse(url, {"total_count": 102, "artifacts": second_page})
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    with pytest.raises(ValueError, match="total_count changed"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )
    assert calls == [first_url, second_url]


def test_artifact_catalog_requires_total_count():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )

    def get(url, **kwargs):
        assert url == marker_url
        return FakeResponse(url, {"artifacts": []})

    with pytest.raises(ValueError, match="invalid total_count"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )


def test_api_redirect_or_error_fails_closed():
    def redirect(url, **kwargs):
        return FakeResponse(url + "/redirect", {}, status=302)

    with pytest.raises(ValueError, match="unexpected URL"):
        budget.discover_latest_download_attempt(token="test-token", workflow_path=SOURCE_PATH, get=redirect)

    def error(url, **kwargs):
        return FakeResponse(url, {}, status=503)

    with pytest.raises(RuntimeError, match="HTTP 503"):
        budget.discover_latest_download_attempt(token="test-token", workflow_path=SOURCE_PATH, get=error)





def test_original_v2_source_workflows_share_fail_closed_download_budget():
    root = Path(__file__).resolve().parents[1]
    source = (root / SOURCE_PATH).read_text(encoding="utf-8")
    diagnostic = (root / DIAGNOSTIC_PATH).read_text(encoding="utf-8")
    historical_capture = (root / "serie_a_v2_historical_source_capture.py").read_text(encoding="utf-8")
    current_forward = (root / ".github/workflows/serie-a-v2-current-form-forward-preview.yml").read_text(encoding="utf-8")

    assert 'cron: "50 5 * * *"' in source
    assert 'cron: "13 6 * * *"' in diagnostic
    for workflow in (source, diagnostic):
        assert "group: serie-a-v2-public-source-download-budget" in workflow
        assert "actions: read" in workflow
        assert "contents: read" in workflow
        assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow
        assert "github.event_name != 'push'" in workflow
        assert "github.ref == 'refs/heads/main'" in workflow
        assert "persist-credentials: false" in workflow
        assert "serie_a_v2_public_source_download_budget.py" in workflow
        assert "serie-a-v2-public-source-download-attempt" in workflow
        assert "Check shared public-source download budget" in workflow
        assert "Upload shared public-source download attempt marker" in workflow
        assert "steps.rights_preflight.outputs.allowed == 'true'" in workflow
        assert "steps.public_source_budget.outputs.allowed == 'true'" in workflow
        assert "steps.upload_public_source_budget.outcome == 'success'" in workflow
        assert "The Odds API" not in workflow
        assert "ODDS_API_KEY" not in workflow
        marker_pos = workflow.index("Upload shared public-source download attempt marker")
        capture_name = (
            "Fetch and SHA-archive pre-freeze public source only (no quotes or inference)"
            if "Fetch and SHA-archive pre-freeze public source only (no quotes or inference)" in workflow
            else "Capture frozen historical seasons plus gated current-form source"
        )
        capture_pos = workflow.index(capture_name)
        assert marker_pos < capture_pos
        assert "if-no-files-found: error" in workflow

    source_budget = source.split("      - name: Check shared public-source download budget", 1)[1].split(
        "      - name: Upload shared public-source download attempt marker", 1
    )[0]
    diagnostic_budget = diagnostic.split("      - name: Check shared public-source download budget", 1)[1].split(
        "      - name: Upload shared public-source download attempt marker", 1
    )[0]
    assert '--workflow-path ".github/workflows/serie-a-v2-current-form-source-capture.yml"' in source_budget
    assert '--workflow-path ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml"' in diagnostic_budget
    assert "GITHUB_TOKEN: ${{ github.token }}" in source_budget
    assert "GITHUB_TOKEN: ${{ github.token }}" in diagnostic_budget

    assert "serie_a_v2_historical_source_capture.py" in diagnostic
    assert "serie_a_v2_live_diagnostic_report.py \\" not in diagnostic
    assert "2026_27_public_results_downloaded" in historical_capture
    assert "target_outcomes_read" in historical_capture
    assert "SUPABASE_URL" not in historical_capture
    assert "SUPABASE_KEY" not in historical_capture
    assert "fetch_saved_upcoming_serie_a_quotes" not in historical_capture
    assert "CURRENT_URL" not in historical_capture

    assert "github.event.workflow_run.event == 'schedule'" in current_forward
    assert "github.event.workflow_run.event == 'workflow_dispatch'" in current_forward
    assert "github.event.workflow_run.event != 'pull_request'" not in current_forward



def test_duplicate_marker_artifact_ids_across_pages_fail_closed():
    marker_url_page_1 = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    marker_url_page_2 = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=2"
    )
    first_page = [
        {"id": artifact_id, "name": budget.MARKER_ARTIFACT_NAME, "expired": True}
        for artifact_id in range(1, 101)
    ]
    second_page = [
        {"id": 100, "name": budget.MARKER_ARTIFACT_NAME, "expired": True}
    ]
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        if url == marker_url_page_1:
            return FakeResponse(url, {"total_count": 101, "artifacts": first_page})
        if url == marker_url_page_2:
            return FakeResponse(url, {"total_count": 101, "artifacts": second_page})
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    with pytest.raises(ValueError, match="duplicate artifact id"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )
    assert calls == [marker_url_page_1, marker_url_page_2]


def test_duplicate_legacy_artifact_ids_across_pages_fail_closed():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    legacy_url_page_1 = (
        f"{budget.GITHUB_API}/actions/artifacts?name=serie-a-v2-current-form-source-capture"
        "&per_page=100&page=1"
    )
    legacy_url_page_2 = (
        f"{budget.GITHUB_API}/actions/artifacts?name=serie-a-v2-current-form-source-capture"
        "&per_page=100&page=2"
    )
    first_page = [
        {"id": artifact_id, "name": "serie-a-v2-current-form-source-capture", "expired": True}
        for artifact_id in range(1, 101)
    ]
    second_page = [
        {"id": 100, "name": "serie-a-v2-current-form-source-capture", "expired": True}
    ]
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        if url == marker_url:
            return FakeResponse(url, {"total_count": 0, "artifacts": []})
        if url == legacy_url_page_1:
            return FakeResponse(url, {"total_count": 101, "artifacts": first_page})
        if url == legacy_url_page_2:
            return FakeResponse(url, {"total_count": 101, "artifacts": second_page})
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    with pytest.raises(ValueError, match="duplicate artifact id"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )
    assert calls == [marker_url, legacy_url_page_1, legacy_url_page_2]


@pytest.mark.parametrize("artifact_id", [True, 0, -1, "99", None])
def test_malformed_marker_artifact_id_fails_closed(artifact_id):
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    artifact = {
        "id": artifact_id,
        "name": budget.MARKER_ARTIFACT_NAME,
        "expired": True,
    }

    def get(url, **kwargs):
        assert url == marker_url
        return FakeResponse(url, {"total_count": 1, "artifacts": [artifact]})

    with pytest.raises(ValueError, match="malformed artifact id"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )
