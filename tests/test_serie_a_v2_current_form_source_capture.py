from datetime import date, datetime, timedelta, timezone, tzinfo
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import sys

import pandas as pd
import pytest

from market_anchor_1x2_v2_shadow import FIRST_OUTCOME_READ_GATE, outcome_read_permitted

import market_anchor_v2_artifact_privacy as artifact_privacy
import market_anchor_v2_direct_access as direct_access
import serie_a_v2_current_form_source_capture as source_capture

from serie_a_v2_current_form_source_capture import (
    CURRENT_CODE,
    CURRENT_FILENAME,
    CURRENT_SEASON,
    CURRENT_URL,
    MANIFEST_FILENAME,
    MIN_COMPLETED_FEATURE_SOURCE_EVENTS,
    NUMERIC_COLUMNS,
    REQUIRED_COLUMNS,
    capture_source_archive,
    count_unique_completed_primary_events,
    read_completed_primary_event_count,
    read_completed_primary_event_summary,
    validate_current_season_csv,
    validate_preregistered_outcome_read_gate,
)
from serie_a_v2_live_diagnostic_report import _source_codes


def _synthetic_source_capture_access():
    return {
        "access_scope": "SOURCE_CAPTURE_ONLY",
        "rights": {
            "provider": "Football-Data.co.uk",
            "scope_status": "GRANTED",
            "rights_manifest_sha256": "a" * 64,
            "authorization_evidence_sha256": "b" * 64,
        },
        "artifact_privacy": {
            "repository": "MaksimBlud/football-ai",
            "private": True,
            "storage_policy": "PRIVATE_GITHUB_ACTIONS_ARTIFACTS",
        },
    }


@pytest.fixture(autouse=True)
def _allow_synthetic_source_capture_rights(monkeypatch):
    """Only offline tests receive a synthetic grant; repository manifest remains HOLD."""
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(
        source_capture,
        "require_v2_source_capture_access",
        _synthetic_source_capture_access,
    )


def event_rows(n=30):
    start = date(2026, 8, 1)
    return [
        {
            "match_date": (start + timedelta(days=i)).isoformat(),
            "home_team": f"Home {i}",
            "away_team": f"Away {i}",
        }
        for i in range(n)
    ]


class FakeQuery:
    def __init__(self, rows):
        self.rows = rows
        self.selected = None

    def table(self, _name):
        return self

    def select(self, columns):
        self.selected = columns
        return self

    def eq(self, *_args):
        return self

    def gte(self, *_args):
        return self

    def lt(self, *_args):
        return self

    def range(self, *_args):
        return self

    def execute(self):
        return SimpleNamespace(data=self.rows)


def current_csv(n=30, *, same_day=False, future_unplayed=False, future_completed=False):
    header = ",".join(REQUIRED_COLUMNS)
    rows = []
    start = date(2026, 8, 1)
    for i in range(n):
        day = start + timedelta(days=i)
        rows.append(
            f"{day.strftime('%d/%m/%Y')},Home {i},Away {i},1,0,H,5,3,2,1,0,0"
        )
    if same_day:
        rows.append("18/10/2026,Same Day Home,Same Day Away,1,1,D,4,4,1,1,0,0")
    if future_unplayed:
        rows.append("20/10/2026,Future Home,Future Away,,,,,,,,,")
    if future_completed:
        rows.append("20/10/2026,Future Home,Future Away,PROTECTED_NOT_OPENED,PROTECTED_NOT_OPENED,H,PROTECTED_NOT_OPENED,PROTECTED_NOT_OPENED,PROTECTED_NOT_OPENED,PROTECTED_NOT_OPENED,PROTECTED_NOT_OPENED,PROTECTED_NOT_OPENED")
    return (header + "\n" + "\n".join(rows) + "\n").encode()


def test_gate_counts_unique_primary_fixture_metadata_only_and_normalizes_aliases():
    rows = [
        {"match_date": "2026-10-01", "home_team": "Atalanta", "away_team": "Juventus"},
        {"match_date": "2026-10-01", "home_team": "Atalanta BC", "away_team": "Juventus"},
        {"match_date": "2026-10-02", "home_team": "Milan", "away_team": "Inter"},
        {"match_date": "2026-10-19", "home_team": "Roma", "away_team": "Napoli"},
    ]
    assert count_unique_completed_primary_events(
        rows, before_date=date(2026, 10, 18)
    ) == 2


def test_gate_rejects_reversed_duplicate_primary_fixture_metadata_after_alias_normalization():
    rows = [
        {"match_date": "2026-10-01", "home_team": "Atalanta BC", "away_team": "Juventus"},
        {"match_date": "2026-10-01", "home_team": "Juventus", "away_team": "Atalanta"},
    ]
    with pytest.raises(ValueError, match="reversed duplicate primary event identity"):
        count_unique_completed_primary_events(
            rows, before_date=date(2026, 10, 18)
        )


@pytest.mark.parametrize(
    ("first_home", "first_away", "second_home", "second_away"),
    [
        ("Atalanta BC", "Juventus", "Atalanta", "Milan"),
        ("Juventus", "Atalanta BC", "Milan", "Atalanta"),
        ("Roma", "Inter", "Inter", "Napoli"),
    ],
)
def test_gate_rejects_distinct_same_day_fixtures_reusing_a_canonical_team(
    first_home, first_away, second_home, second_away
):
    rows = [
        {
            "match_date": "2026-10-01",
            "home_team": first_home,
            "away_team": first_away,
        },
        {
            "match_date": "2026-10-01",
            "home_team": second_home,
            "away_team": second_away,
        },
    ]
    with pytest.raises(
        ValueError,
        match="multiple fixtures for a team on the same date in gate metadata",
    ):
        count_unique_completed_primary_events(
            rows, before_date=date(2026, 10, 18)
        )


def test_gate_deduplicates_identical_rows_and_allows_distinct_same_day_teams():
    rows = [
        {"match_date": "2026-10-01", "home_team": "Roma", "away_team": "Inter"},
        {"match_date": "2026-10-01", "home_team": "Milan", "away_team": "Napoli"},
        {"match_date": "2026-10-01", "home_team": "Roma", "away_team": "Inter"},
    ]
    assert count_unique_completed_primary_events(
        rows, before_date=date(2026, 10, 18)
    ) == 2


def test_gate_rejects_datetime_metadata_instead_of_counting_time_variants():
    rows = [
        {
            "match_date": datetime(2026, 10, 1, 10, tzinfo=timezone.utc),
            "home_team": "Atalanta",
            "away_team": "Juventus",
        }
    ]
    with pytest.raises(ValueError, match="date metadata must be date-only"):
        count_unique_completed_primary_events(
            rows, before_date=date(2026, 10, 18)
        )


@pytest.mark.parametrize(
    "match_date",
    [
        "2026-10-01T00:00:00Z",
        "2026-10-01 trailing",
        "20261001",
        " 2026-10-01",
    ],
)
def test_gate_rejects_noncanonical_date_strings_instead_of_truncating_or_coercing(
    match_date,
):
    rows = [
        {
            "match_date": match_date,
            "home_team": "Atalanta",
            "away_team": "Juventus",
        }
    ]
    with pytest.raises(ValueError, match="canonical ISO date-only"):
        count_unique_completed_primary_events(
            rows, before_date=date(2026, 10, 18)
        )


def test_live_feature_gate_query_selects_only_fixture_metadata_not_scores():
    client = FakeQuery(event_rows(30))
    count = read_completed_primary_event_count(
        client, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert count == 30
    assert client.selected == "match_date,home_team,away_team"


def test_live_feature_gate_returns_canonical_identity_sha_without_reading_results():
    client = FakeQuery(event_rows(30))
    audit = read_completed_primary_event_summary(
        client, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert audit["canonical_unique_fixture_identities"] == 30
    digest = audit["canonical_fixture_identity_set_sha256"]
    assert len(digest) == 64
    assert set(digest) <= set("0123456789abcdef")
    assert client.selected == "match_date,home_team,away_team"


def test_feature_source_gate_is_exactly_the_preregistered_v2_outcome_read_gate():
    protocol_path = Path(__file__).resolve().parents[1] / "experiments" / "market_anchor_1x2_v2_protocol.json"
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    assert FIRST_OUTCOME_READ_GATE == 30
    assert MIN_COMPLETED_FEATURE_SOURCE_EVENTS == FIRST_OUTCOME_READ_GATE
    assert protocol["first_outcome_read_gate"]["completed_primary_events"] == FIRST_OUTCOME_READ_GATE
    assert protocol["first_outcome_read_gate"]["outcome_read_before_gate"] is False
    assert protocol["primary_cohort"]["league"] == "SERIE_A"
    assert protocol["primary_cohort"]["other_leagues_count_toward_gate"] is False
    assert outcome_read_permitted(29) is False
    assert outcome_read_permitted(30) is True
    contract = validate_preregistered_outcome_read_gate()
    assert contract["protocol_blob_sha1"] == source_capture.PREREGISTERED_PROTOCOL_BLOB_SHA1
    assert contract["required_completed_primary_events"] == 30


def test_changed_preregistered_protocol_fails_before_metadata_or_source_access(tmp_path, monkeypatch):
    bad_protocol = tmp_path / "protocol.json"
    bad_protocol.write_text('{"first_outcome_read_gate":{"completed_primary_events":29}}', encoding="utf-8")
    monkeypatch.setattr(source_capture, "PROTOCOL_PATH", bad_protocol)

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            raise AssertionError("Supabase metadata must not be read after protocol mismatch")

    def forbidden_history(**_kwargs):
        raise AssertionError("historical source must not be downloaded after protocol mismatch")

    def forbidden_get(*_args, **_kwargs):
        raise AssertionError("current-season outcomes must not be requested after protocol mismatch")

    with pytest.raises(RuntimeError, match="protocol blob changed"):
        capture_source_archive(
            output_dir=tmp_path / "out",
            client=ForbiddenClient(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=forbidden_get,
            history_fetch=forbidden_history,
        )


def test_capture_denies_before_metadata_http_or_archive_creation(monkeypatch, tmp_path):
    calls = []

    def deny():
        raise PermissionError("source-capture scope unresolved")

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            calls.append("supabase_metadata")
            raise AssertionError("Supabase metadata must not be read before source rights")

    def forbidden_get(*_args, **_kwargs):
        calls.append("current_source_http")
        raise AssertionError("current-season source must not be requested before source rights")

    def forbidden_history(**_kwargs):
        calls.append("historical_source_http")
        raise AssertionError("historical source must not be requested before source rights")

    monkeypatch.setattr(source_capture, "require_v2_source_capture_access", deny)
    output_dir = tmp_path / "must-not-exist"
    with pytest.raises(PermissionError, match="source-capture scope unresolved"):
        capture_source_archive(
            output_dir=output_dir,
            client=ForbiddenClient(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=forbidden_get,
            history_fetch=forbidden_history,
        )
    assert calls == []
    assert not output_dir.exists()


def test_metadata_helper_denies_before_supabase_client_access(monkeypatch):
    def deny():
        raise PermissionError("source-capture scope unresolved")

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            pytest.fail("Supabase metadata was accessed before source rights")

    monkeypatch.setattr(source_capture, "require_v2_source_capture_access", deny)
    with pytest.raises(PermissionError, match="source-capture scope unresolved"):
        read_completed_primary_event_count(
            ForbiddenClient(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )


def test_cli_denies_before_supabase_client_creation(monkeypatch, tmp_path):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    def deny():
        raise PermissionError("source-capture scope unresolved")

    monkeypatch.setattr(source_capture, "require_v2_source_capture_access", deny)
    monkeypatch.setattr(
        source_capture,
        "create_client",
        lambda *_args, **_kwargs: pytest.fail("Supabase client created before source rights"),
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["serie_a_v2_current_form_source_capture.py", "--output-dir", str(tmp_path / "out")],
    )
    with pytest.raises(PermissionError, match="source-capture scope unresolved"):
        source_capture.main()


def test_repository_source_capture_rights_remain_held_before_private_storage_lookup(monkeypatch):
    calls = []
    monkeypatch.setattr(
        artifact_privacy.requests,
        "get",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    with pytest.raises(PermissionError, match="automated source capture is not permitted"):
        direct_access.require_v2_source_capture_access()
    assert calls == []


def test_current_csv_uses_only_completed_rows_strictly_before_capture_day():
    raw = current_csv(n=30, same_day=True, future_unplayed=True)
    frame, excluded, total_rows = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert set(frame.columns) == set(REQUIRED_COLUMNS)
    assert excluded == 2
    assert total_rows == 32
    assert not frame["Date"].str.contains("18/10/2026").any()
    assert not frame["Date"].str.contains("20/10/2026").any()


def test_current_csv_ignores_future_result_fields_and_rejects_missing_past_stats():
    raw = current_csv(n=30, future_completed=True)
    changed_future_payload = (
        raw.replace(b"PROTECTED_NOT_OPENED", b"999999")
        .replace(b",H,999999", b",INVALID_RESULT,999999")
    )
    captured_at = datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    frame, excluded, total_rows = validate_current_season_csv(
        raw, captured_at=captured_at
    )
    changed_frame, changed_excluded, changed_total = validate_current_season_csv(
        changed_future_payload, captured_at=captured_at
    )
    assert frame.to_dict(orient="records") == changed_frame.to_dict(orient="records")
    assert (excluded, total_rows) == (1, 31)
    assert (changed_excluded, changed_total) == (1, 31)
    assert len(frame) == 30
    assert not frame["Date"].str.contains("20/10/2026").any()

    broken = current_csv(n=30).decode().replace(
        "01/08/2026,Home 0,Away 0,1,0,H,5,3,2,1,0,0",
        "01/08/2026,Home 0,Away 0,1,0,H,,,,,,",
    ).encode()
    with pytest.raises(ValueError, match="missing/invalid HC"):
        validate_current_season_csv(
            broken, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


def test_current_csv_does_not_use_full_frame_reader_for_future_rows(monkeypatch):
    monkeypatch.setattr(
        source_capture.pd,
        "read_csv",
        lambda *_args, **_kwargs: pytest.fail(
            "future result/stat columns must not be materialized by pandas"
        ),
    )
    frame, excluded, total_rows = validate_current_season_csv(
        current_csv(n=30, future_completed=True),
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )
    assert len(frame) == 30
    assert excluded == 1
    assert total_rows == 31



def test_future_row_tails_are_not_tokenized_by_csv_reader(monkeypatch):
    raw = current_csv(n=30, future_completed=True)
    parsed_inputs = []
    real_reader = source_capture.csv.reader

    def guarded_reader(lines, *args, **kwargs):
        materialized = list(lines)
        assert not any("PROTECTED_NOT_OPENED" in line for line in materialized)
        parsed_inputs.extend(materialized)
        return real_reader(materialized, *args, **kwargs)

    monkeypatch.setattr(source_capture.csv, "reader", guarded_reader)
    frame, excluded, total_rows = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert (excluded, total_rows) == (1, 31)
    assert not any("20/10/2026" in line for line in parsed_inputs)
    assert all("PROTECTED_NOT_OPENED" not in line for line in parsed_inputs)


def test_future_row_tails_are_not_tokenized_when_date_is_second_column(monkeypatch):
    lines = current_csv(n=30, future_completed=True).decode().splitlines()
    raw = ("\n".join(["Div," + lines[0]] + ["I1," + line for line in lines[1:]]) + "\n").encode()
    parsed_inputs = []
    real_reader = source_capture.csv.reader

    def guarded_reader(lines, *args, **kwargs):
        materialized = list(lines)
        assert not any("PROTECTED_NOT_OPENED" in line for line in materialized)
        parsed_inputs.extend(materialized)
        return real_reader(materialized, *args, **kwargs)

    monkeypatch.setattr(source_capture.csv, "reader", guarded_reader)
    frame, excluded, total_rows = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert (excluded, total_rows) == (1, 31)
    assert not any("20/10/2026" in line for line in parsed_inputs)
    assert all("PROTECTED_NOT_OPENED" not in line for line in parsed_inputs)


def test_closed_feature_source_gate_stops_before_any_public_download(tmp_path):
    calls = []
    def forbidden_history(**_kwargs):
        calls.append("old-history")
        raise AssertionError("history must not be downloaded before gate")
    def forbidden_get(*_args, **_kwargs):
        calls.append("current-season")
        raise AssertionError("current source must not be requested before gate")
    with pytest.raises(RuntimeError, match="feature-source gate closed"):
        capture_source_archive(
            output_dir=tmp_path,
            client=FakeQuery(event_rows(MIN_COMPLETED_FEATURE_SOURCE_EVENTS - 1)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=forbidden_get,
            history_fetch=forbidden_history,
        )
    assert calls == []


def test_gate_open_captures_11_sources_and_keeps_target_evaluation_closed(tmp_path, monkeypatch):
    # Include a protected future-row tail: the full capture path must count rows
    # without invoking pandas' full-frame parser on the raw current-season CSV.
    raw = current_csv(n=30, future_completed=True)
    source_times = iter([
        datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
        datetime(2026, 10, 18, 8, 2, tzinfo=timezone.utc),
    ])
    def fake_history(*, get, capture_dir):
        audits = []
        for code in _source_codes():
            filename = f"serie_a_{code}.csv"
            body = (
                "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HC,AC,HY,AY,HR,AR\n"
                f"01/10/{2000 + int(code[:2])},Juventus,Napoli,1,0,H,5,3,2,1,0,0\n"
            ).encode()
            (capture_dir / filename).write_bytes(body)
            audits.append({
                "season_code": code,
                "source_url": f"https://www.football-data.co.uk/mmz4281/{code}/I1.csv",
                "archived_source_name": filename,
                "csv_sha256": hashlib.sha256(body).hexdigest(),
                "source_observed_at_utc": "2026-10-18T08:00:00+00:00",
                "completed_source_rows": 1,
            })
        return pd.DataFrame([{"historical": 1}]), audits

    class Response:
        status_code = 200
        url = CURRENT_URL
        content = raw
        def raise_for_status(self):
            return None

    monkeypatch.setattr(
        source_capture.pd,
        "read_csv",
        lambda *_args, **_kwargs: pytest.fail(
            "full current-season CSV parsing is forbidden during source capture"
        ),
    )
    report = capture_source_archive(
        output_dir=tmp_path,
        client=FakeQuery(event_rows(30)),
        now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        get=lambda url, timeout, allow_redirects=False: Response(),
        history_fetch=fake_history,
        clock=lambda: next(source_times),
    )
    assert report["feature_source_gate"]["passed"] is True
    assert report["feature_source_gate"]["observed_completed_primary_events"] == 30
    assert report["feature_source_gate"]["score_or_result_fields_selected_for_gate"] is False
    gate_identity_audit = report["feature_source_gate"]["identity_audit"]
    assert gate_identity_audit["canonical_unique_fixture_identities"] == 30
    assert report["current_season_source_identity_audit"] == gate_identity_audit
    assert report["preregistered_outcome_read_gate"]["identity_audit"] == gate_identity_audit
    assert report["source_files"][-1]["current_season_source_identity_audit"] == gate_identity_audit
    assert report["feature_source_gate"]["uses_exact_preregistered_outcome_read_gate"] is True
    assert report["preregistered_outcome_read_gate"]["passed"] is True
    assert report["preregistered_outcome_read_gate"]["required_completed_primary_events"] == 30
    assert report["preregistered_outcome_read_gate"]["observed_completed_primary_events"] == 30
    assert report["current_season_completed_match_results_read_for_lagged_features"] is True
    assert report["future_dated_current_season_result_fields_used_as_features"] is False
    assert report["future_dated_current_season_rows_used_as_features"] == 0
    assert report["source_files"][-1]["future_dated_rows_excluded_by_date_only"] is True
    assert report["target_outcomes_read_for_evaluation"] is False
    assert "after the preregistered 30-primary-event gate" in report["target_outcomes_read_scope"]
    assert report["source_capture_access"]["provider_rights_status"] == "GRANTED"
    assert report["source_capture_access"]["artifact_repository_private"] is True
    assert report["source_capture_access"]["artifact_storage_policy"] == "PRIVATE_GITHUB_ACTIONS_ARTIFACTS"
    assert report["historical_old_season_file_count"] == 10
    assert report["source_file_count"] == 11
    assert report["current_season_code"] == CURRENT_CODE == "2627"
    assert report["current_season"] == CURRENT_SEASON == "2026-2027"
    assert report["current_season_completed_prior_day_rows"] == 30
    assert report["current_season_total_csv_rows"] == 31
    assert report["source_files"][-1]["total_source_rows"] == 31
    assert report["current_season_excluded_incomplete_or_same_day_rows"] == 1
    assert report["source_files"][-1]["excluded_incomplete_or_same_day_rows"] == 1
    assert report["current_season_source_sha256"] == hashlib.sha256(raw).hexdigest()
    assert (tmp_path / CURRENT_FILENAME).read_bytes() == raw
    assert (tmp_path / MANIFEST_FILENAME).exists()
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False
    assert report["target_outcome_evaluation_gate"]["outcome_gate_open"] is False
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0
    assert report["model_refit_or_promotion"] is False


def test_capture_rejects_same_count_source_identity_mismatch_before_archive_publication(tmp_path):
    raw = current_csv(n=30).replace(b"Home 0", b"Different Home 0", 1)
    source_times = iter([
        datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
        datetime(2026, 10, 18, 8, 2, tzinfo=timezone.utc),
    ])

    def fake_history(*, get, capture_dir):
        audits = []
        for code in _source_codes():
            filename = f"serie_a_{code}.csv"
            body = (
                "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HC,AC,HY,AY,HR,AR\n"
                f"01/10/{2000 + int(code[:2])},Juventus,Napoli,1,0,H,5,3,2,1,0,0\n"
            ).encode()
            (capture_dir / filename).write_bytes(body)
            audits.append({
                "season_code": code,
                "source_url": f"https://www.football-data.co.uk/mmz4281/{code}/I1.csv",
                "archived_source_name": filename,
                "csv_sha256": hashlib.sha256(body).hexdigest(),
                "source_observed_at_utc": "2026-10-18T08:00:00+00:00",
                "completed_source_rows": 1,
            })
        return pd.DataFrame([{"historical": 1}]), audits

    class Response:
        status_code = 200
        url = CURRENT_URL
        content = raw

        def raise_for_status(self):
            return None

    output_dir = tmp_path / "must-not-publish"
    with pytest.raises(ValueError, match="identity set"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=lambda url, timeout, allow_redirects=False: Response(),
            history_fetch=fake_history,
            clock=lambda: next(source_times),
        )
    assert not output_dir.exists()
    assert list(tmp_path.iterdir()) == []


def test_source_capture_workflow_is_default_deny_and_preserves_existing_schedule():
    """The scheduled workflow may run tests, but cannot fetch or publish source by default."""
    workflow_path = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "serie-a-v2-current-form-source-capture.yml"
    )
    workflow = workflow_path.read_text(encoding="utf-8")

    assert 'cron: "50 5 * * *"' in workflow
    assert "  workflow_dispatch:" in workflow
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow

    private_step = workflow.split(
        "- name: Verify private repository storage before live V2 access", 1
    )[1].split(
        "- name: Capture frozen historical seasons plus gated current-form source", 1
    )[0]
    capture_step = workflow.split(
        "- name: Capture frozen historical seasons plus gated current-form source", 1
    )[1].split(
        "- name: Archive source bytes and gate manifest for future quotes only", 1
    )[0]
    upload_step = workflow.split(
        "- name: Archive source bytes and gate manifest for future quotes only", 1
    )[1]

    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' }}" in private_step
    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' && steps.private-storage.outputs.is_private == 'true' }}" in capture_step
    assert "if: ${{ success() && env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' && steps.private-storage.outputs.is_private == 'true' }}" in upload_step
    assert "rights_preflight" not in workflow
    assert "public_source_budget" not in workflow

def test_current_form_capture_scopes_github_token_only_to_gated_capture_step():
    workflow_path = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "serie-a-v2-current-form-source-capture.yml"
    )
    workflow = workflow_path.read_text(encoding="utf-8")
    private_step = workflow.split(
        "- name: Verify private repository storage before live V2 access", 1
    )[1].split(
        "- name: Capture frozen historical seasons plus gated current-form source", 1
    )[0]
    capture_step = workflow.split(
        "- name: Capture frozen historical seasons plus gated current-form source", 1
    )[1].split(
        "- name: Archive source bytes and gate manifest for future quotes only", 1
    )[0]
    upload_step = workflow.split(
        "- name: Archive source bytes and gate manifest for future quotes only", 1
    )[1]
    job_header = workflow.split("    steps:", 1)[0]

    assert "GH_TOKEN: ${{ github.token }}" in private_step
    assert "GITHUB_TOKEN: ${{ github.token }}" in capture_step
    assert "GITHUB_TOKEN" not in private_step
    assert "GITHUB_TOKEN" not in upload_step
    assert workflow.count("GITHUB_TOKEN:") == 1
    assert "GITHUB_TOKEN" not in job_header
    assert "if: ${{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' && steps.private-storage.outputs.is_private == 'true' }}" in capture_step

def test_current_form_source_capture_rights_validation_is_covered_by_source_first_ci():
    workflow_path = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "market-anchor-v2-original-forward-source-first-validation.yml"
    )
    workflow = workflow_path.read_text(encoding="utf-8")
    assert "research/v2-current-form-source-capture-rights-atomic-on-1036-20261201-run11" in workflow
    assert '"serie_a_v2_current_form_source_capture.py"' in workflow
    assert '"tests/test_serie_a_v2_current_form_source_capture.py"' in workflow
    assert '"serie_a_v2_live_diagnostic_report.py"' in workflow
    assert '"tests/test_serie_a_v2_live_diagnostic_report.py"' in workflow
    assert "serie_a_v2_live_diagnostic_report.py" in workflow.split(
        "name: Compile original V2 source-first modules", 1
    )[1].split("      - name: Run original V2 source-first and frozen-contract regressions", 1)[0]
    assert "serie_a_v2_current_form_source_capture.py" in workflow.split(
        "name: Compile original V2 source-first modules", 1
    )[1].split("      - name: Run original V2 source-first and frozen-contract regressions", 1)[0]
    assert "tests/test_serie_a_v2_live_diagnostic_report.py" in workflow.split(
        "      - name: Run original V2 source-first and frozen-contract regressions", 1
    )[1].split("      - name: Guard production model binaries", 1)[0]
    assert "tests/test_serie_a_v2_current_form_source_capture.py" in workflow.split(
        "      - name: Run original V2 source-first and frozen-contract regressions", 1
    )[1].split("      - name: Guard production model binaries", 1)[0]
    assert "persist-credentials: false" in workflow
    assert "contents: read" in workflow
    assert "secrets." not in workflow
    assert "SUPABASE_" not in workflow
    assert "GITHUB_TOKEN" not in workflow
    assert "actions/upload-artifact" not in workflow
    assert "actions/download-artifact" not in workflow
    assert "git diff --exit-code origin/main...HEAD -- '*.pkl'" in workflow


def _write_historical_capture_sources(*, get, capture_dir):
    audits = []
    for code in _source_codes():
        filename = f"serie_a_{code}.csv"
        body = (
            "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HC,AC,HY,AY,HR,AR\n"
            f"01/10/{2000 + int(code[:2])},Juventus,Napoli,1,0,H,5,3,2,1,0,0\n"
        ).encode()
        (capture_dir / filename).write_bytes(body)
        audits.append({
            "season_code": code,
            "source_url": f"https://www.football-data.co.uk/mmz4281/{code}/I1.csv",
            "archived_source_name": filename,
            "csv_sha256": hashlib.sha256(body).hexdigest(),
            "source_observed_at_utc": "2026-10-18T08:00:00+00:00",
            "completed_source_rows": 1,
        })
    return pd.DataFrame([{"historical": 1}]), audits


def test_source_capture_clock_rejects_naive_or_offsetless_datetime():
    class NoOffset(tzinfo):
        def utcoffset(self, _dt):
            return None

        def dst(self, _dt):
            return None

    values = [
        datetime(2026, 10, 18, 8, 1),
        datetime(2026, 10, 18, 8, 1, tzinfo=NoOffset()),
    ]
    for value in values:
        with pytest.raises(ValueError, match="timezone-aware"):
            source_capture._clock_utc(lambda value=value: value, field="test source clock")


def test_source_capture_clock_normalizes_explicit_offset_to_utc():
    local = datetime(2026, 10, 18, 11, 1, tzinfo=timezone(timedelta(hours=3)))
    assert source_capture._clock_utc(
        lambda: local, field="test source clock"
    ) == datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc)


def test_source_archive_creation_clock_cannot_precede_source_observation():
    observed = datetime(2026, 10, 18, 8, 2, tzinfo=timezone.utc)
    earlier = datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="precedes source observation"):
        source_capture._archive_creation_utc(lambda: earlier, observed_at=observed)
    assert source_capture._archive_creation_utc(
        lambda: observed, observed_at=observed
    ) == observed


def test_source_archive_rejects_naive_entry_clock_before_metadata_or_io(tmp_path):
    def forbidden(*_args, **_kwargs):
        pytest.fail("invalid source clock must fail before metadata or source access")

    with pytest.raises(ValueError, match="timezone-aware"):
        source_capture._capture_source_archive(
            output_dir=tmp_path / "published",
            client=object(),
            now=datetime(2026, 10, 18, 8),
            access=_synthetic_source_capture_access(),
            get=forbidden,
            history_fetch=forbidden,
        )
    assert not (tmp_path / "published").exists()


def test_source_archive_refuses_symlink_or_occupied_output_before_metadata_or_io(tmp_path):
    def forbidden(*_args, **_kwargs):
        pytest.fail("unsafe output destination must fail before metadata or source access")

    occupied = tmp_path / "occupied"
    occupied.mkdir()
    sentinel = occupied / "preserve.txt"
    sentinel.write_text("previous evidence", encoding="utf-8")
    with pytest.raises(FileExistsError, match="must be absent or empty"):
        source_capture._capture_source_archive(
            output_dir=occupied,
            client=object(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            access=_synthetic_source_capture_access(),
            get=forbidden,
            history_fetch=forbidden,
        )
    assert sentinel.read_text(encoding="utf-8") == "previous evidence"
    assert list(occupied.iterdir()) == [sentinel]

    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "symlink-destination"
    link.symlink_to(target, target_is_directory=True)
    with pytest.raises(ValueError, match="cannot be a symlink"):
        source_capture._capture_source_archive(
            output_dir=link,
            client=object(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            access=_synthetic_source_capture_access(),
            get=forbidden,
            history_fetch=forbidden,
        )
    assert list(target.iterdir()) == []


def test_source_archive_discards_partial_history_after_current_source_redirect(tmp_path):
    output_dir = tmp_path / "published"
    events = []

    class RedirectResponse:
        status_code = 302
        url = "https://redirect.invalid/current-season.csv"

        @property
        def content(self):
            raise AssertionError("redirect body must not be read")

        def raise_for_status(self):
            events.append("response_checked")

    def fake_get(url, timeout, allow_redirects=False):
        assert url == CURRENT_URL
        assert timeout == 30
        assert allow_redirects is False
        events.append("request")
        return RedirectResponse()

    with pytest.raises(RuntimeError, match="requires HTTP 200 without redirects"):
        source_capture._capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            access=_synthetic_source_capture_access(),
            get=fake_get,
            history_fetch=_write_historical_capture_sources,
            clock=lambda: pytest.fail("observation clock must not be read after redirect"),
        )

    assert events == ["request", "response_checked"]
    assert not output_dir.exists()
    assert not list(tmp_path.glob(".published.staging-*"))


def test_source_archive_rejects_unexpected_current_final_url_before_body_or_clock(tmp_path):
    output_dir = tmp_path / "published"

    class RedirectedSuccess:
        status_code = 200
        url = "https://redirect.invalid/current-season.csv"

        @property
        def content(self):
            raise AssertionError("unexpected response body must not be read")

        def raise_for_status(self):
            return None

    def fake_get(url, timeout, allow_redirects=False):
        assert url == CURRENT_URL
        assert allow_redirects is False
        return RedirectedSuccess()

    with pytest.raises(ValueError, match="response URL differs from configured URL"):
        source_capture._capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            access=_synthetic_source_capture_access(),
            get=fake_get,
            history_fetch=_write_historical_capture_sources,
            clock=lambda: pytest.fail("observation clock must not be read after unexpected URL"),
        )
    assert not output_dir.exists()
    assert not list(tmp_path.glob(".published.staging-*"))


def test_source_archive_publishes_complete_source_set_atomically(tmp_path):
    output_dir = tmp_path / "published"
    raw = current_csv(n=30)
    events = []
    clock_values = iter([
        datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
        datetime(2026, 10, 18, 8, 2, tzinfo=timezone.utc),
    ])

    class Response:
        status_code = 200
        url = CURRENT_URL

        @property
        def content(self):
            events.append("body_read")
            return raw

        def raise_for_status(self):
            events.append("response_checked")

    def fake_get(url, timeout, allow_redirects=False):
        assert url == CURRENT_URL
        assert timeout == 30
        assert allow_redirects is False
        events.append("request")
        return Response()

    def clock():
        events.append(f"clock_{len([item for item in events if item.startswith('clock_')]) + 1}")
        return next(clock_values)

    report = source_capture._capture_source_archive(
        output_dir=output_dir,
        client=FakeQuery(event_rows(30)),
        now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        access=_synthetic_source_capture_access(),
        get=fake_get,
        history_fetch=_write_historical_capture_sources,
        clock=clock,
    )

    expected = {f"serie_a_{code}.csv" for code in _source_codes()}
    expected.update({CURRENT_FILENAME, MANIFEST_FILENAME})
    assert output_dir.is_dir()
    assert {path.name for path in output_dir.iterdir()} == expected
    assert report["source_file_count"] == 11
    assert report["current_season_source_sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["source_archive_created_at_utc"] == "2026-10-18T08:02:00+00:00"
    assert events[-5:] == ["request", "response_checked", "body_read", "clock_1", "clock_2"]
    assert not list(tmp_path.glob(".published.staging-*"))


def test_source_archive_rejects_backwards_archive_clock_without_publication(tmp_path):
    output_dir = tmp_path / "published"
    raw = current_csv(n=30)
    clock_values = iter([
        datetime(2026, 10, 18, 8, 2, tzinfo=timezone.utc),
        datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
    ])

    class Response:
        status_code = 200
        url = CURRENT_URL
        content = raw

        def raise_for_status(self):
            return None

    with pytest.raises(ValueError, match="precedes source observation"):
        source_capture._capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            access=_synthetic_source_capture_access(),
            get=lambda url, timeout, allow_redirects=False: Response(),
            history_fetch=_write_historical_capture_sources,
            clock=lambda: next(clock_values),
        )
    assert not output_dir.exists()
    assert not list(tmp_path.glob(".published.staging-*"))


def test_source_cli_holds_before_rights_or_supabase_when_live_flag_false(monkeypatch, tmp_path):
    import sys

    output_dir = tmp_path / "source-output"
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setenv("GITHUB_REPOSITORY", source_capture.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-read-only-token")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "synthetic")
    monkeypatch.setattr(
        source_capture,
        "require_v2_source_capture_access",
        lambda: pytest.fail("rights/privacy checks must not run while live access is held"),
    )
    monkeypatch.setattr(
        source_capture,
        "create_client",
        lambda *_args, **_kwargs: pytest.fail("Supabase client must not be created while live access is held"),
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["serie_a_v2_current_form_source_capture.py", "--output-dir", str(output_dir)],
    )
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"):
        source_capture.main()
    assert not output_dir.exists()


def test_source_capture_workflow_checkout_does_not_persist_github_credentials():
    workflow_path = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "serie-a-v2-current-form-source-capture.yml"
    )
    workflow = workflow_path.read_text(encoding="utf-8")
    checkout = workflow.split("- uses: actions/checkout@", 1)[1].split(
        "- uses: actions/setup-python", 1
    )[0]
    assert "persist-credentials: false" in checkout


def test_current_form_source_private_helpers_require_rights_before_metadata_http_or_filesystem(monkeypatch, tmp_path):
    calls = []

    def denied():
        calls.append("provider_rights")
        raise PermissionError("source-capture scope unresolved")

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            pytest.fail("Supabase metadata was accessed before source-capture rights")

    def forbidden_io(*_args, **_kwargs):
        pytest.fail("source bytes or filesystem staging were accessed before source-capture rights")

    monkeypatch.setattr(source_capture, "require_v2_source_capture_access", denied)
    now = datetime(2026, 10, 18, 8, tzinfo=timezone.utc)

    with pytest.raises(PermissionError, match="source-capture scope unresolved"):
        source_capture._read_completed_primary_event_count(ForbiddenClient(), now=now)
    with pytest.raises(PermissionError, match="source-capture scope unresolved"):
        source_capture._capture_source_archive(
            output_dir=tmp_path / "archive",
            client=ForbiddenClient(),
            now=now,
            access=_synthetic_source_capture_access(),
            get=forbidden_io,
            history_fetch=forbidden_io,
        )
    with pytest.raises(PermissionError, match="source-capture scope unresolved"):
        source_capture._capture_source_archive_contents(
            output_dir=tmp_path / "staging",
            at=now,
            preregistered_gate={"passed": True},
            gate_count=30,
            access=_synthetic_source_capture_access(),
            get=forbidden_io,
            history_fetch=forbidden_io,
        )

    assert calls == ["provider_rights", "provider_rights", "provider_rights"]
    assert not (tmp_path / "archive").exists()
    assert not (tmp_path / "staging").exists()


def test_current_form_source_direct_helpers_respect_owner_hold_before_provider_rights(monkeypatch):
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setattr(
        source_capture,
        "require_v2_source_capture_access",
        lambda: pytest.fail("provider rights must not be read while the owner live-access hold is active"),
    )
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"):
        source_capture._read_completed_primary_event_count(
            object(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )


def test_current_form_source_archive_wrapper_recomputes_gate_and_ignores_forged_access(monkeypatch, tmp_path):
    output_dir = tmp_path / "must-not-publish"
    client = FakeQuery([])
    now = datetime(2026, 10, 18, 8, tzinfo=timezone.utc)

    def forbidden_io(*_args, **_kwargs):
        pytest.fail("source download must not occur while the recomputed feature gate is closed")

    with pytest.raises(RuntimeError, match="feature-source gate closed"):
        source_capture._capture_source_archive(
            output_dir=output_dir,
            client=client,
            now=now,
            access={"access_scope": "FORGED", "rights": {}, "artifact_privacy": {}},
            get=forbidden_io,
            history_fetch=forbidden_io,
        )
    assert not output_dir.exists()


def test_current_form_source_staging_helper_cannot_accept_a_caller_forged_30_event_gate(tmp_path):
    with pytest.raises(PermissionError, match="staging helper is internal"):
        source_capture._capture_source_archive_contents(
            output_dir=tmp_path / "must-not-exist",
            at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            preregistered_gate={"passed": True},
            gate_count=30,
            access=_synthetic_source_capture_access(),
        )
    assert not (tmp_path / "must-not-exist").exists()


def test_unchecked_current_form_source_helpers_require_internal_capability_before_metadata_or_io(tmp_path):
    now = datetime(2026, 10, 18, 8, tzinfo=timezone.utc)

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            pytest.fail("Supabase metadata was queried without the source orchestrator capability")

    def forbidden_io(*_args, **_kwargs):
        pytest.fail("source HTTP or staging ran without the source orchestrator capability")

    with pytest.raises(PermissionError, match="unchecked current-form source helper is internal"):
        source_capture._read_completed_primary_event_count_unchecked(ForbiddenClient(), now=now)
    with pytest.raises(PermissionError, match="unchecked current-form source helper is internal"):
        source_capture._capture_source_archive_unchecked(
            output_dir=tmp_path / "archive",
            client=ForbiddenClient(),
            now=now,
            access=_synthetic_source_capture_access(),
            get=forbidden_io,
            history_fetch=forbidden_io,
        )
    with pytest.raises(PermissionError, match="unchecked current-form source helper is internal"):
        source_capture._capture_source_archive_contents_unchecked(
            output_dir=tmp_path / "staging",
            at=now,
            preregistered_gate={"passed": True},
            gate_count=30,
            access=_synthetic_source_capture_access(),
            get=forbidden_io,
            history_fetch=forbidden_io,
        )
    assert not (tmp_path / "archive").exists()
    assert not (tmp_path / "staging").exists()


def test_current_csv_rejects_reordered_headers_that_put_match_fields_before_date(monkeypatch):
    lines = current_csv(n=30, future_completed=True).decode().splitlines()
    original_header = lines[0].split(",")
    # Case A: move Date after FTR, so the date-prefix scan would otherwise
    # tokenize protected outcome fields before learning that the row is future-dated.
    date_after_result = [field for field in original_header if field != "Date"]
    date_after_result.insert(date_after_result.index("FTR") + 1, "Date")
    # Case B: keep Date second but put FTR in the optional-prefix position.
    # Position alone is insufficient; only the harmless Div code may precede Date.
    result_before_date = ["FTR", "Date"] + [
        field for field in original_header if field not in {"FTR", "Date"}
    ]
    original_reader = source_capture.csv.reader
    parsed_csv_inputs = []

    def recording_reader(values, *args, **kwargs):
        materialized = list(values)
        parsed_csv_inputs.extend(materialized)
        return original_reader(materialized, *args, **kwargs)

    monkeypatch.setattr(source_capture.csv, "reader", recording_reader)
    for reordered_header in (date_after_result, result_before_date):
        order = [original_header.index(field) for field in reordered_header]
        reordered_lines = [",".join(reordered_header)]
        for line in lines[1:]:
            fields = line.split(",")
            reordered_lines.append(",".join(fields[index] for index in order))
        raw = ("\n".join(reordered_lines) + "\n").encode()
        parsed_csv_inputs.clear()
        with pytest.raises(
            ValueError,
            match="Date column must follow only the optional Div field",
        ):
            validate_current_season_csv(
                raw,
                captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            )
        # Header is the sole CSV-reader input; no match row is parsed after
        # the schema is found to put a match field before Date.
        assert len(parsed_csv_inputs) == 1
        assert parsed_csv_inputs[0].startswith(",".join(reordered_header))


@pytest.mark.parametrize(
    "field",
    ["FTHG", "FTAG", "HC", "AC", "HY", "AY", "HR", "AR"],
)
@pytest.mark.parametrize(
    "bad_value",
    ["1.5", "inf", "-inf", "nan", "9223372036854775808"],
)
def test_current_csv_rejects_nonfinite_fractional_or_unrepresentable_count_fields(
    field, bad_value
):
    lines = current_csv(n=30).decode().splitlines()
    row = lines[1].split(",")
    row[REQUIRED_COLUMNS.index(field)] = bad_value
    lines[1] = ",".join(row)
    raw = ("\n".join(lines) + "\n").encode()

    with pytest.raises(ValueError, match=f"missing/invalid {field}"):
        validate_current_season_csv(
            raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


@pytest.mark.parametrize("bad_value", ["1_000", "1e0", "+1", "-0", "١"])
def test_current_csv_rejects_noncanonical_ascii_count_tokens(bad_value):
    lines = current_csv(n=30).decode().splitlines()
    row = lines[1].split(",")
    row[REQUIRED_COLUMNS.index("HC")] = bad_value
    lines[1] = ",".join(row)
    raw = ("\n".join(lines) + "\n").encode()

    with pytest.raises(ValueError, match="missing/invalid HC"):
        validate_current_season_csv(
            raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


def test_current_csv_materializes_all_original_stat_counts_as_integers():
    frame, _excluded, _total = validate_current_season_csv(
        current_csv(n=30),
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )
    count_fields = ("FTHG", "FTAG", "HC", "AC", "HY", "AY", "HR", "AR")
    assert all(pd.api.types.is_integer_dtype(frame[field].dtype) for field in count_fields)



def test_current_csv_rejects_reversed_duplicate_fixtures_after_v2_alias_normalization():
    lines = current_csv(n=30).decode().splitlines()
    lines[1] = "01/08/2026,Atalanta BC,Juventus,1,0,H,5,3,2,1,0,0"
    lines.append("01/08/2026,Juventus,Atalanta,0,1,A,3,5,1,2,0,0")
    raw = ("\n".join(lines) + "\n").encode()

    with pytest.raises(
        ValueError, match="reversed duplicate fixture identities"
    ):
        validate_current_season_csv(
            raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )

def test_current_csv_preserves_large_integer_count_when_another_row_uses_decimal_notation():
    lines = current_csv(n=30).decode().splitlines()
    large = lines[1].split(",")
    decimal = lines[2].split(",")
    large[REQUIRED_COLUMNS.index("HC")] = "9007199254740993"
    decimal[REQUIRED_COLUMNS.index("HC")] = "1.0"
    lines[1] = ",".join(large)
    lines[2] = ",".join(decimal)
    raw = ("\n".join(lines) + "\n").encode()

    frame, _excluded, _total = validate_current_season_csv(
        raw,
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )

    assert int(frame.iloc[0]["HC"]) == 9007199254740993
    assert int(frame.iloc[1]["HC"]) == 1
    assert pd.api.types.is_integer_dtype(frame["HC"].dtype)

@pytest.mark.parametrize(
    "date_text",
    [
        "01/08/2026 23:30",
        "01/08/2026 23:30-02:00",
        "1/8/2026",
        "2026-08-01",
        "01/08/26",
    ],
)
def test_current_csv_rejects_noncanonical_date_only_fields(date_text):
    raw = current_csv(n=30).replace(
        b"01/08/2026", date_text.encode("utf-8"), 1
    )
    with pytest.raises(ValueError, match="canonical DD/MM/YYYY date-only"):
        validate_current_season_csv(
            raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


@pytest.mark.parametrize(
    ("first_home", "first_away", "second_home", "second_away"),
    [
        ("Home 0", "Away 0", "Home 0", "Different Away"),
        ("Home 0", "Away 0", "Different Home", "Away 0"),
        ("Atalanta BC", "Away 0", "Atalanta", "Different Away"),
    ],
)
def test_current_csv_rejects_a_team_with_two_fixtures_on_the_same_date_after_alias_normalization(
    first_home, first_away, second_home, second_away
):
    lines = current_csv(n=30).decode().splitlines()
    first = lines[1].split(",")
    second = lines[2].split(",")
    second[0] = first[0]
    first[1], first[2] = first_home, first_away
    second[1], second[2] = second_home, second_away
    lines[1] = ",".join(first)
    lines[2] = ",".join(second)
    raw = ("\n".join(lines) + "\n").encode()

    with pytest.raises(
        ValueError,
        match="multiple fixtures for a team on the same date",
    ):
        validate_current_season_csv(
            raw,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )


def test_current_csv_allows_different_teams_to_play_on_the_same_date():
    lines = current_csv(n=30).decode().splitlines()
    first = lines[1].split(",")
    second = lines[2].split(",")
    second[0] = first[0]
    second[1], second[2] = "Other Home", "Other Away"
    lines[2] = ",".join(second)
    raw = ("\n".join(lines) + "\n").encode()

    frame, _excluded, _total = validate_current_season_csv(
        raw,
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )

    assert len(frame) == 30



@pytest.mark.parametrize(
    ("repository", "ref", "message"),
    [
        (
            "attacker/football-ai",
            "refs/heads/main",
            "original GitHub repository",
        ),
        (
            "MaksimBlud/football-ai",
            "refs/heads/research/untrusted",
            "refs/heads/main",
        ),
    ],
)
def test_current_form_source_capture_rejects_noncanonical_context_before_rights_or_io(
    monkeypatch, tmp_path, repository, ref, message
):
    monkeypatch.setenv("GITHUB_REPOSITORY", repository)
    monkeypatch.setenv("GITHUB_REF", ref)
    calls = []

    monkeypatch.setattr(
        source_capture,
        "_require_current_form_source_capture_access",
        lambda: calls.append("rights"),
    )

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            calls.append("supabase_metadata")
            raise AssertionError("metadata must not be read outside canonical main")

    def forbidden_io(*_args, **_kwargs):
        calls.append("source_http_or_filesystem")
        raise AssertionError("source I/O must not run outside canonical main")

    with pytest.raises(RuntimeError, match=message):
        capture_source_archive(
            output_dir=tmp_path / "must-not-exist",
            client=ForbiddenClient(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=forbidden_io,
            history_fetch=forbidden_io,
        )

    assert calls == []
    assert not (tmp_path / "must-not-exist").exists()


def test_current_form_source_cli_rejects_nonmain_before_owner_rights_or_supabase(
    monkeypatch,
):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/research/untrusted")
    monkeypatch.setattr(
        source_capture,
        "_require_current_form_source_capture_access",
        lambda: pytest.fail("owner/provider rights must not be inspected outside canonical main"),
    )
    monkeypatch.setattr(
        source_capture,
        "create_client",
        lambda *_args, **_kwargs: pytest.fail("Supabase client must not be created outside canonical main"),
    )

    with pytest.raises(RuntimeError, match="refs/heads/main"):
        source_capture.main()


@pytest.mark.parametrize("bad_result", ["", "X", "P"])
def test_current_csv_rejects_prior_day_populated_counts_without_valid_result(bad_result):
    lines = current_csv(n=30).decode().splitlines()
    row = lines[1].split(",")
    row[REQUIRED_COLUMNS.index("FTR")] = bad_result
    lines[1] = ",".join(row)
    raw = ("\n".join(lines) + "\n").encode()

    with pytest.raises(
        ValueError,
        match="populated score/stat fields but no valid H/D/A result",
    ):
        validate_current_season_csv(
            raw,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )


def test_current_csv_skips_prior_day_row_only_when_result_and_all_counts_are_blank():
    lines = current_csv(n=30).decode().splitlines()
    row = lines[1].split(",")
    row[REQUIRED_COLUMNS.index("FTR")] = ""
    for field in NUMERIC_COLUMNS:
        row[REQUIRED_COLUMNS.index(field)] = ""
    lines[1] = ",".join(row)
    raw = ("\n".join(lines) + "\n").encode()

    frame, excluded, total = validate_current_season_csv(
        raw,
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )

    assert len(frame) == 29
    assert excluded == 1
    assert total == 30
    assert "Home 0" not in set(frame["HomeTeam"])


@pytest.mark.parametrize(
    "replacement",
    [
        "1,0,D",
        "1,1,H",
        "1,1,A",
    ],
)
def test_current_csv_rejects_every_home_draw_away_result_mismatch(replacement):
    raw = current_csv(n=30)
    original = b"01/08/2026,Home 0,Away 0,1,0,H,5,3,2,1,0,0"
    malformed = raw.replace(
        original,
        b"01/08/2026,Home 0,Away 0," + replacement.encode() + b",5,3,2,1,0,0",
        1,
    )
    assert malformed != raw

    with pytest.raises(ValueError, match="result does not match full-time goals"):
        validate_current_season_csv(
            malformed,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )

@pytest.mark.parametrize(
    ("canonical", "malformed"),
    [
        ("01/08/2026", "1/08/2026"),
        ("01/08/2026", "01/8/2026"),
    ],
)
def test_current_season_csv_rejects_unpadded_date_tokens(canonical, malformed):
    raw = current_csv(n=30).replace(canonical.encode(), malformed.encode(), 1)
    with pytest.raises(ValueError, match="canonical DD/MM/YYYY"):
        validate_current_season_csv(
            raw,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )
