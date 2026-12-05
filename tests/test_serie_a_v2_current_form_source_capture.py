from datetime import date, datetime, timedelta, timezone, tzinfo
from pathlib import Path
from types import SimpleNamespace
import hashlib

import pandas as pd
import pytest

import serie_a_v2_current_form_source_capture as source_capture
from serie_a_v2_current_form_source_capture import (
    CURRENT_CODE,
    CURRENT_FILENAME,
    CURRENT_SEASON,
    CURRENT_URL,
    MANIFEST_FILENAME,
    MIN_COMPLETED_FEATURE_SOURCE_EVENTS,
    REQUIRED_COLUMNS,
    capture_source_archive,
    count_unique_completed_primary_events,
    read_completed_primary_event_count,
    validate_current_season_csv,
)
from serie_a_v2_live_diagnostic_report import _source_codes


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
        rows.append("20/10/2026,Future Home,Future Away,1,0,H,4,2,1,0,0,0")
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


def test_live_feature_gate_query_selects_only_fixture_metadata_not_scores():
    client = FakeQuery(event_rows(30))
    count = read_completed_primary_event_count(
        client, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert count == 30
    assert client.selected == "match_date,home_team,away_team"


def test_current_csv_uses_only_completed_rows_strictly_before_capture_day():
    raw = current_csv(n=30, same_day=True, future_unplayed=True)
    frame, excluded = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert set(frame.columns) == set(REQUIRED_COLUMNS)
    assert excluded == 2
    assert not frame["Date"].str.contains("18/10/2026").any()
    assert not frame["Date"].str.contains("20/10/2026").any()


def test_current_csv_rejects_completed_future_result_and_missing_stats():
    with pytest.raises(ValueError, match="completed result after capture date"):
        validate_current_season_csv(
            current_csv(n=30, future_completed=True),
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )
    broken = current_csv(n=30).decode().replace(
        "01/08/2026,Home 0,Away 0,1,0,H,5,3,2,1,0,0",
        "01/08/2026,Home 0,Away 0,1,0,H,,,,,,",
    ).encode()
    with pytest.raises(ValueError, match="missing/invalid HC"):
        validate_current_season_csv(
            broken, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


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


def test_gate_open_captures_11_sources_and_keeps_target_evaluation_closed(tmp_path):
    raw = current_csv(n=30)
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

    report = capture_source_archive(
        output_dir=tmp_path,
        client=FakeQuery(event_rows(30)),
        now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        get=lambda url, timeout: Response(),
        history_fetch=fake_history,
        clock=lambda: next(source_times),
    )
    assert report["feature_source_gate"]["passed"] is True
    assert report["feature_source_gate"]["observed_completed_primary_events"] == 30
    assert report["feature_source_gate"]["score_or_result_fields_selected_for_gate"] is False
    assert report["feature_source_gate"]["event_identity_sets_match"] is True
    assert report["feature_source_gate"]["matched_event_identity_count"] == 30
    assert report["feature_source_gate"]["metadata_event_identity_sha256"] == report["feature_source_gate"]["csv_event_identity_sha256"]
    assert report["historical_old_season_file_count"] == 10
    assert report["source_file_count"] == 11
    assert report["current_season_code"] == CURRENT_CODE == "2627"
    assert report["current_season"] == CURRENT_SEASON == "2026-2027"
    assert report["current_season_completed_prior_day_rows"] == 30
    assert report["current_season_source_sha256"] == hashlib.sha256(raw).hexdigest()
    assert (tmp_path / CURRENT_FILENAME).read_bytes() == raw
    assert (tmp_path / MANIFEST_FILENAME).exists()
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False
    assert report["target_outcome_evaluation_gate"]["outcome_gate_open"] is False
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0
    assert report["model_refit_or_promotion"] is False


class _NoOffsetTZ(tzinfo):
    def utcoffset(self, dt):
        return None

    def dst(self, dt):
        return None


def test_feature_source_gate_rejects_tzinfo_without_real_offset_before_supabase_access():
    calls = []

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            calls.append("table")
            raise AssertionError("Supabase must not be accessed with an invalid clock")

    invalid_clock = datetime(2026, 10, 18, 8, tzinfo=_NoOffsetTZ())
    with pytest.raises(ValueError, match="real UTC offset"):
        read_completed_primary_event_count(ForbiddenClient(), now=invalid_clock)

    assert calls == []


def test_current_season_csv_rejects_tzinfo_without_real_offset_before_parsing(monkeypatch):
    monkeypatch.setattr(
        source_capture.pd,
        "read_csv",
        lambda *_args, **_kwargs: pytest.fail("CSV parsing must not run with an invalid capture clock"),
    )
    invalid_clock = datetime(2026, 10, 18, 8, tzinfo=_NoOffsetTZ())
    with pytest.raises(ValueError, match="real UTC offset"):
        validate_current_season_csv(current_csv(n=30), captured_at=invalid_clock)


def test_source_capture_rejects_tzinfo_without_real_offset_before_supabase_or_io(tmp_path):
    output_dir = tmp_path / "must-not-exist"

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            pytest.fail("Supabase must not be accessed with an invalid source clock")

    with pytest.raises(ValueError, match="real UTC offset"):
        capture_source_archive(
            output_dir=output_dir,
            client=ForbiddenClient(),
            now=datetime(2026, 10, 18, 8, tzinfo=_NoOffsetTZ()),
            get=lambda *_args, **_kwargs: pytest.fail("HTTP must not run with an invalid source clock"),
            history_fetch=lambda **_kwargs: pytest.fail("history fetch must not run with an invalid source clock"),
        )

    assert not output_dir.exists()


def test_source_capture_rejects_invalid_observation_clock_before_current_source_publish(tmp_path):
    raw = current_csv(n=30)

    class Response:
        status_code = 200
        url = CURRENT_URL
        content = raw

        def raise_for_status(self):
            return None

    def fake_history(*, get, capture_dir):
        return pd.DataFrame([{"historical": 1}]), [
            {"season_code": code} for code in _source_codes()
        ]

    output_dir = tmp_path / "archive"
    with pytest.raises(ValueError, match="real UTC offset"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=lambda *_args, **_kwargs: Response(),
            history_fetch=fake_history,
            clock=lambda: datetime(2026, 10, 18, 8, tzinfo=_NoOffsetTZ()),
        )

    assert not (output_dir / CURRENT_FILENAME).exists()
    assert not (output_dir / MANIFEST_FILENAME).exists()


def test_source_capture_rejects_archive_clock_rollback_before_current_source_publish(tmp_path):
    raw = current_csv(n=30)
    clocks = iter([
        datetime(2026, 10, 18, 8, 2, tzinfo=timezone.utc),
        datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
    ])

    class Response:
        status_code = 200
        url = CURRENT_URL
        content = raw

        def raise_for_status(self):
            return None

    def fake_history(*, get, capture_dir):
        return pd.DataFrame([{"historical": 1}]), [
            {"season_code": code} for code in _source_codes()
        ]

    output_dir = tmp_path / "archive"
    with pytest.raises(ValueError, match="precedes current-season source observation"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=lambda *_args, **_kwargs: Response(),
            history_fetch=fake_history,
            clock=lambda: next(clocks),
        )

    assert not (output_dir / CURRENT_FILENAME).exists()
    assert not (output_dir / MANIFEST_FILENAME).exists()


def test_feature_source_gate_normalizes_valid_non_utc_offset_to_utc_day():
    rows = event_rows(30) + [{
        "match_date": "2026-10-18",
        "home_team": "UTC-day-boundary home",
        "away_team": "UTC-day-boundary away",
    }]
    client = FakeQuery(rows)
    local_clock = datetime(2026, 10, 19, 1, tzinfo=timezone(timedelta(hours=3)))

    assert read_completed_primary_event_count(client, now=local_clock) == 30



@pytest.mark.parametrize("metadata_count,csv_count", [(31, 30), (30, 31)])
def test_source_capture_rejects_metadata_csv_identity_mismatch_before_old_history_download(
    tmp_path, metadata_count, csv_count
):
    calls = []

    class Response:
        status_code = 200
        url = CURRENT_URL
        content = current_csv(n=csv_count)

        def raise_for_status(self):
            return None

    def forbidden_history(**_kwargs):
        calls.append("old-history")
        raise AssertionError("historical source must not be fetched after an identity mismatch")

    with pytest.raises(RuntimeError, match="fixture identity mismatch"):
        capture_source_archive(
            output_dir=tmp_path / "not-published",
            client=FakeQuery(event_rows(metadata_count)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=lambda *_args, **_kwargs: calls.append("current-csv") or Response(),
            history_fetch=forbidden_history,
            clock=lambda: datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
        )

    assert calls == ["current-csv"]
    assert not (tmp_path / "not-published").exists()


def test_source_capture_rejects_same_count_but_different_fixture_identity_before_old_history_download(
    tmp_path,
):
    # Equal counts must not conceal a different fixture set.
    raw = current_csv(n=30).replace(b"Home 29", b"Unexpected Home 29", 1)
    calls = []

    class Response:
        status_code = 200
        url = CURRENT_URL
        content = raw

        def raise_for_status(self):
            return None

    def forbidden_history(**_kwargs):
        calls.append("old-history")
        raise AssertionError("historical source must not be fetched after an identity mismatch")

    output_dir = tmp_path / "same-count-different-identities"
    with pytest.raises(RuntimeError, match="fixture identity mismatch"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=lambda *_args, **_kwargs: calls.append("current-csv") or Response(),
            history_fetch=forbidden_history,
            clock=lambda: datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
        )

    assert calls == ["current-csv"]
    assert not output_dir.exists()
