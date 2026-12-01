from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys

import pytest

import serie_a_v2_public_source_download_budget as budget


UTC = timezone.utc
SOURCE_PATH = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
LEGACY_ARTIFACT = "serie-a-v2-current-form-source-capture"
SHA = "a" * 40


class FakeResponse:
    def __init__(self, url, payload, status=200, response_url=None):
        self.url = response_url or url
        self.payload = payload
        self.status_code = status

    def json(self):
        return self.payload


def _artifact(name, created, run_id=123, branch="main", sha=SHA):
    return {
        "id": run_id + 1000,
        "name": name,
        "expired": False,
        "created_at": created,
        "workflow_run": {
            "id": run_id,
            "head_branch": branch,
            "head_sha": sha,
        },
    }


def _run(run_id=123, *, event="schedule", path=SOURCE_PATH, sha=SHA,
         branch="main", status="completed", created="2026-11-01T00:00:00Z",
         updated="2026-11-01T00:02:00Z"):
    return {
        "id": run_id,
        "path": path,
        "head_branch": branch,
        "head_sha": sha,
        "event": event,
        "status": status,
        "created_at": created,
        "updated_at": updated,
    }


def test_first_download_is_allowed_without_any_marker():
    allowed, next_allowed = budget.decide_download_permission(
        now=datetime(2026, 11, 2, tzinfo=UTC), latest_attempt_at=None
    )
    assert allowed is True
    assert next_allowed is None


@pytest.mark.parametrize(
    ("hours", "allowed"),
    [(84, False), (84.99, False), (85, True), (168, True), (240, True)],
)
def test_single_workflow_uses_an_85_hour_cooldown(hours, allowed):
    latest = datetime(2026, 11, 1, tzinfo=UTC)
    actual, next_allowed = budget.decide_download_permission(
        now=latest + timedelta(hours=hours), latest_attempt_at=latest
    )
    assert actual is allowed
    assert next_allowed == latest + timedelta(hours=85)


def test_85_hour_spacing_never_exceeds_two_attempts_in_any_rolling_week():
    assert budget.MIN_DOWNLOAD_INTERVAL == timedelta(hours=85)
    assert budget.ALLOWED_WORKFLOW_PATHS == {SOURCE_PATH}
    start = datetime(2026, 11, 2, 5, 50, tzinfo=UTC)
    attempts = [start + budget.MIN_DOWNLOAD_INTERVAL * index for index in range(6)]
    for offset in (0, 1, 83, 84, 85, 86, 167, 168, 169, 170, 171, 254, 255):
        window_start = start + timedelta(hours=offset)
        in_window = [
            at for at in attempts
            if window_start <= at < window_start + timedelta(days=7)
        ]
        assert len(in_window) <= 2, (window_start, in_window)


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


def test_marker_is_metadata_only_and_pins_exact_source_workflow():
    marker = budget.build_attempt_marker(
        now=datetime(2026, 11, 2, tzinfo=UTC),
        workflow_path=SOURCE_PATH,
        run_id=123,
        head_sha=SHA,
        latest_attempt_at=None,
    )
    assert marker["schema_version"] == "SERIE_A_V2_PUBLIC_SOURCE_DOWNLOAD_ATTEMPT_V2"
    assert marker["minimum_interval_hours"] == 85
    assert marker["max_sessions_per_rolling_7_days"] == 2
    assert marker["no_paid_provider_calls"] is True
    assert marker["budget_guard_uses_supabase"] is False
    assert marker["budget_guard_reads_target_outcomes"] is False
    assert marker["workflow_path"] == SOURCE_PATH
    assert marker["git_sha"] == SHA
    assert not any(
        key.lower() in {"score", "result", "home_goals", "away_goals", "ftr"}
        for key in marker
    )


def test_marker_rejects_unapproved_workflow_or_bad_identity():
    with pytest.raises(ValueError, match="not allowed"):
        budget.build_attempt_marker(
            now=datetime(2026, 11, 2, tzinfo=UTC),
            workflow_path=".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml",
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
    with pytest.raises(ValueError, match="40-character"):
        budget.build_attempt_marker(
            now=datetime(2026, 11, 2, tzinfo=UTC),
            workflow_path=SOURCE_PATH,
            run_id=123,
            head_sha="bad",
            latest_attempt_at=None,
        )
    with pytest.raises(ValueError, match="cooldown"):
        budget.build_attempt_marker(
            now=datetime(2026, 11, 2, tzinfo=UTC),
            workflow_path=SOURCE_PATH,
            run_id=123,
            head_sha=SHA,
            latest_attempt_at=datetime(2026, 11, 1, tzinfo=UTC),
        )


@pytest.mark.parametrize("event", ["schedule", "workflow_dispatch"])
def test_discovery_uses_exact_main_marker_and_verifies_parent_run(event):
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    run_url = f"{budget.GITHUB_API}/actions/runs/123"
    artifact = _artifact(
        budget.MARKER_ARTIFACT_NAME,
        "2026-11-01T00:01:00Z",
    )
    parent = _run(event=event)
    calls = []

    def get(url, **kwargs):
        calls.append((url, kwargs))
        if url == marker_url:
            return FakeResponse(url, {"total_count": 1, "artifacts": [artifact]})
        if url == run_url:
            return FakeResponse(url, parent)
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    latest = budget.discover_latest_download_attempt(
        token="test-token", workflow_path=SOURCE_PATH, get=get
    )
    assert latest == datetime(2026, 11, 1, 0, 1, tzinfo=UTC)
    assert [item[0] for item in calls] == [marker_url, run_url]
    assert all(item[1]["allow_redirects"] is False for item in calls)


def test_marker_from_push_event_is_rejected():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    run_url = f"{budget.GITHUB_API}/actions/runs/123"
    artifact = _artifact(
        budget.MARKER_ARTIFACT_NAME,
        "2026-11-01T00:01:00Z",
    )

    def get(url, **kwargs):
        if url == marker_url:
            return FakeResponse(url, {"artifacts": [artifact]})
        if url == run_url:
            return FakeResponse(url, _run(event="push"))
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    with pytest.raises(ValueError, match="approved main source workflow"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )


def test_discovery_ignores_non_main_marker_without_run_lookup():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    legacy_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={LEGACY_ARTIFACT}"
        "&per_page=100&page=1"
    )
    artifact = _artifact(
        budget.MARKER_ARTIFACT_NAME,
        "2026-11-01T00:01:00Z",
        branch="feature",
    )
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        if url == marker_url:
            return FakeResponse(url, {"artifacts": [artifact]})
        if url == legacy_url:
            return FakeResponse(url, {"artifacts": []})
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    assert budget.discover_latest_download_attempt(
        token="test-token", workflow_path=SOURCE_PATH, get=get
    ) is None
    assert calls == [marker_url, legacy_url]


def test_bad_marker_parent_sha_fails_closed():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    run_url = f"{budget.GITHUB_API}/actions/runs/123"
    artifact = _artifact(
        budget.MARKER_ARTIFACT_NAME,
        "2026-11-01T00:01:00Z",
    )

    def get(url, **kwargs):
        if url == marker_url:
            return FakeResponse(url, {"artifacts": [artifact]})
        if url == run_url:
            return FakeResponse(url, _run(sha="b" * 40))
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    with pytest.raises(ValueError, match="approved main source workflow"):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )


@pytest.mark.parametrize(
    ("status", "response_url"),
    [(302, None), (200, "https://api.github.com/repos/elsewhere/repo/actions/artifacts")],
)
def test_api_redirect_or_error_fails_closed(status, response_url):
    requested = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )

    def get(url, **kwargs):
        return FakeResponse(url, {"artifacts": []}, status=status, response_url=response_url)

    with pytest.raises((ValueError, RuntimeError)):
        budget.discover_latest_download_attempt(
            token="test-token", workflow_path=SOURCE_PATH, get=get
        )


def test_discovery_bootstraps_from_latest_existing_main_source_artifact():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    legacy_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={LEGACY_ARTIFACT}"
        "&per_page=100&page=1"
    )
    run_url = f"{budget.GITHUB_API}/actions/runs/456"
    legacy = [
        _artifact(LEGACY_ARTIFACT, "2026-11-03T13:02:59Z", run_id=455),
        _artifact(LEGACY_ARTIFACT, "2026-11-04T13:19:46Z", run_id=456),
    ]
    parent = _run(
        run_id=456,
        event="schedule",
        created="2026-11-04T13:18:00Z",
        updated="2026-11-04T13:21:00Z",
    )
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        if url == marker_url:
            return FakeResponse(url, {"artifacts": []})
        if url == legacy_url:
            return FakeResponse(url, {"artifacts": legacy})
        if url == run_url:
            return FakeResponse(url, parent)
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    latest = budget.discover_latest_download_attempt(
        token="test-token", workflow_path=SOURCE_PATH, get=get
    )
    assert latest == datetime(2026, 11, 4, 13, 19, 46, tzinfo=UTC)
    assert calls == [marker_url, legacy_url, run_url]


def test_legacy_push_source_capture_is_counted_during_bootstrap():
    marker_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={budget.MARKER_ARTIFACT_NAME}"
        "&per_page=100&page=1"
    )
    legacy_url = (
        f"{budget.GITHUB_API}/actions/artifacts?name={LEGACY_ARTIFACT}"
        "&per_page=100&page=1"
    )
    run_url = f"{budget.GITHUB_API}/actions/runs/123"
    artifact = _artifact(LEGACY_ARTIFACT, "2026-11-01T00:01:00Z")
    parent = _run(event="push")

    def get(url, **kwargs):
        if url == marker_url:
            return FakeResponse(url, {"artifacts": []})
        if url == legacy_url:
            return FakeResponse(url, {"artifacts": [artifact]})
        if url == run_url:
            return FakeResponse(url, parent)
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    assert budget.discover_latest_download_attempt(
        token="test-token", workflow_path=SOURCE_PATH, get=get
    ) == datetime(2026, 11, 1, 0, 1, tzinfo=UTC)


def test_main_does_not_query_github_when_source_rights_are_denied(monkeypatch, tmp_path):
    import market_anchor_v2_direct_access

    def denied():
        raise PermissionError("provider source-capture rights unresolved")

    monkeypatch.setattr(market_anchor_v2_direct_access, "require_v2_source_capture_access", denied)
    monkeypatch.setenv("GITHUB_REPOSITORY", budget.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_SHA", SHA)
    output = tmp_path / "github-output.txt"
    marker = tmp_path / "attempt.json"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.setattr(
        budget,
        "discover_latest_download_attempt",
        lambda **kwargs: pytest.fail("GitHub budget API must not run before source rights"),
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["budget", "--workflow-path", SOURCE_PATH, "--output", str(marker)],
    )

    budget.main()

    assert "allowed=false" in output.read_text(encoding="utf-8")
    assert not marker.exists()


def test_main_rejects_push_before_source_rights_or_github_api(monkeypatch, tmp_path):
    import market_anchor_v2_direct_access

    monkeypatch.setattr(
        market_anchor_v2_direct_access,
        "require_v2_source_capture_access",
        lambda: pytest.fail("push validation must remain offline"),
    )
    monkeypatch.setenv("GITHUB_REPOSITORY", budget.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "push")
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_SHA", SHA)
    monkeypatch.setattr(
        sys,
        "argv",
        ["budget", "--workflow-path", SOURCE_PATH, "--output", str(tmp_path / "attempt.json")],
    )

    with pytest.raises(RuntimeError, match="schedule or workflow_dispatch"):
        budget.main()


def test_main_writes_marker_only_after_rights_and_budget_pass(monkeypatch, tmp_path):
    import market_anchor_v2_direct_access

    monkeypatch.setattr(
        market_anchor_v2_direct_access,
        "require_v2_source_capture_access",
        lambda: {"access_scope": "SOURCE_CAPTURE_ONLY"},
    )
    monkeypatch.setattr(budget, "discover_latest_download_attempt", lambda **kwargs: None)
    monkeypatch.setenv("GITHUB_REPOSITORY", budget.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "workflow_dispatch")
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_SHA", SHA)
    output = tmp_path / "github-output.txt"
    marker_path = tmp_path / "attempt.json"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.setattr(
        sys,
        "argv",
        ["budget", "--workflow-path", SOURCE_PATH, "--output", str(marker_path)],
    )

    budget.main()

    marker = json.loads(marker_path.read_text(encoding="utf-8"))
    assert marker["workflow_run_id"] == 123
    assert marker["git_sha"] == SHA
    assert marker["max_sessions_per_rolling_7_days"] == 2
    assert "allowed=true" in output.read_text(encoding="utf-8")


def test_workflow_budget_guard_is_before_source_capture_and_keeps_schedule():
    root = Path(__file__).resolve().parents[1]
    path = root / SOURCE_PATH
    workflow = path.read_text(encoding="utf-8")

    assert 'cron: "50 5 * * *"' in workflow
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow
    assert "group: serie-a-v2-public-source-download-budget" in workflow
    assert "actions: read" in workflow and "contents: read" in workflow
    assert "GITHUB_TOKEN: ${{ github.token }}" in workflow
    assert "--workflow-path \".github/workflows/serie-a-v2-current-form-source-capture.yml\"" in workflow
    assert workflow.index("Check shared public-source download budget") < workflow.index(
        "Upload shared current-form source download attempt marker"
    ) < workflow.index("Capture frozen historical seasons plus gated current-form source")
    budget_step = workflow.split("      - name: Check shared public-source download budget", 1)[1].split(
        "      - name:", 1
    )[0]
    assert "SUPABASE_URL" not in budget_step and "SUPABASE_KEY" not in budget_step
    assert "GITHUB_TOKEN: ${{ github.token }}" in budget_step
    assert "github.event_name != 'push'" in budget_step
    marker_step = workflow.split("      - name: Upload shared current-form source download attempt marker", 1)[1].split(
        "      - name:", 1
    )[0]
    assert "actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f" in marker_step
    assert "always()" not in marker_step
    capture_step = workflow.split("      - name: Capture frozen historical seasons plus gated current-form source", 1)[1].split(
        "      - name:", 1
    )[0]
    assert "steps.public_source_budget.outputs.allowed == 'true'" in capture_step
    assert "steps.upload_public_source_budget.outcome == 'success'" in capture_step
    assert "github.event_name != 'push'" in capture_step
