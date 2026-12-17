from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json

import pandas as pd
import pytest

import market_anchor_v2_direct_access as direct_access
import serie_a_v2_current_form_source_capture as source_capture
from serie_a_v2_current_form_source_capture import (
    CURRENT_CODE,
    CURRENT_FILENAME,
    CURRENT_SEASON,
    CURRENT_URL,
    MANIFEST_FILENAME,
    MAX_CURRENT_CSV_BYTES,
    MIN_COMPLETED_FEATURE_SOURCE_EVENTS,
    REQUIRED_COLUMNS,
    capture_source_archive,
    count_unique_completed_primary_events,
    current_season_event_identities,
    event_identity_set_sha256,
    read_completed_primary_event_count,
    validate_current_season_csv as _validate_current_season_csv,
)
from serie_a_v2_live_diagnostic_report import _source_codes


@pytest.fixture(autouse=True)
def allow_synthetic_source_access(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(
        direct_access, "require_v2_source_capture_access",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )


def synthetic_preregistered_gate(observed: int = 30) -> dict:
    return {
        **source_capture.validate_preregistered_outcome_read_gate(),
        "required_completed_primary_events": source_capture.FIRST_OUTCOME_READ_GATE,
        "observed_completed_primary_events": observed,
        "checked_at_utc": "2026-10-18T06:00:00+00:00",
        "metadata_fields_read": ["match_date", "home_team", "away_team"],
        "score_or_result_fields_selected_for_gate": False,
        "passed": source_capture.outcome_read_permitted(observed),
    }


def validate_current_season_csv(raw: bytes, *, captured_at: datetime):
    return _validate_current_season_csv(
        raw, captured_at=captured_at, preregistered_gate=synthetic_preregistered_gate()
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
        self.rows = list(rows)
        self.selected = None
        self.count_option = None
        self.count_override = len(self.rows)
        self.data_override = None
        self.ranges = []
        self.orders = []
        self.start = 0
        self.end = 999

    def table(self, _name):
        return self

    def select(self, columns, count=None):
        self.selected = columns
        self.count_option = count
        return self

    def eq(self, *_args):
        return self

    def gte(self, *_args):
        return self

    def lte(self, *_args):
        return self

    def lt(self, *_args):
        return self

    def order(self, field, desc=False):
        self.orders.append((field, desc))
        return self

    def range(self, start, end):
        self.start, self.end = start, end
        self.ranges.append((start, end))
        return self

    def execute(self):
        data = self.data_override if self.data_override is not None else self.rows[self.start:self.end + 1]
        return SimpleNamespace(data=data, count=self.count_override)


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
    assert client.count_option == "exact"
    assert client.ranges == [(0, 999)]
    assert client.orders == [("match_date", False), ("home_team", False), ("away_team", False)]


def test_current_csv_uses_only_completed_rows_strictly_before_capture_day():
    raw = current_csv(n=30, same_day=True, future_unplayed=True)
    frame, excluded, total_source_rows = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert set(frame.columns) == set(REQUIRED_COLUMNS)
    assert excluded == 2
    assert total_source_rows == 32
    assert not frame["Date"].str.contains("18/10/2026").any()
    assert not frame["Date"].str.contains("20/10/2026").any()


def test_current_csv_ignores_future_completed_rows_and_rejects_missing_stats():
    frame, excluded, total_source_rows = validate_current_season_csv(
        current_csv(n=30, future_completed=True),
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )
    assert len(frame) == 30
    assert excluded == 1
    assert total_source_rows == 31
    broken = current_csv(n=30).decode().replace(
        "01/08/2026,Home 0,Away 0,1,0,H,5,3,2,1,0,0",
        "01/08/2026,Home 0,Away 0,1,0,H,,,,,,",
    ).encode()
    with pytest.raises(ValueError, match="missing/invalid HC"):
        validate_current_season_csv(
            broken, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


def test_current_csv_does_not_tokenize_same_day_or_future_result_tails(monkeypatch):
    sentinel = "FUTURE_OUTCOME_SENTINEL"
    raw = current_csv(n=30).decode()
    raw += (
        f"18/10/2026,Same Day Home,Same Day Away,1,0,{sentinel},4,2,1,0,0,0\n"
        f"20/10/2026,Future Home,Future Away,1,0,{sentinel},4,2,1,0,0,0\n"
    )
    observed_reader_inputs = []
    original_reader = source_capture.csv.reader

    def guarded_reader(rows, *args, **kwargs):
        values = list(rows)
        if any(sentinel in value for value in values):
            pytest.fail("same-day/future result tail reached csv.reader")
        observed_reader_inputs.extend(values)
        return original_reader(values, *args, **kwargs)

    monkeypatch.setattr(source_capture.csv, "reader", guarded_reader)
    frame, excluded, total_source_rows = validate_current_season_csv(
        raw.encode(),
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )
    assert len(frame) == 30
    assert excluded == 2
    assert total_source_rows == 32
    assert all(sentinel not in value for value in observed_reader_inputs)


def test_current_csv_supports_optional_div_before_date_without_parsing_future_tail(monkeypatch):
    sentinel = "FUTURE_OUTCOME_SENTINEL"
    lines = current_csv(n=30).decode().splitlines()
    header = "Div," + lines[0]
    prior_rows = ["I1," + line for line in lines[1:]]
    prior_rows.append(
        f"I1,20/10/2026,Future Home,Future Away,1,0,{sentinel},4,2,1,0,0,0"
    )
    raw = (header + "\n" + "\n".join(prior_rows) + "\n").encode()
    original_reader = source_capture.csv.reader

    def guarded_reader(rows, *args, **kwargs):
        values = list(rows)
        if any(sentinel in value for value in values):
            pytest.fail("optional-Div future row tail reached csv.reader")
        return original_reader(values, *args, **kwargs)

    monkeypatch.setattr(source_capture.csv, "reader", guarded_reader)
    frame, excluded, total_source_rows = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert excluded == 1
    assert total_source_rows == 31


def test_current_csv_rejects_outcome_columns_before_date_before_reading_rows():
    header = ["FTR", "Date"] + [field for field in REQUIRED_COLUMNS if field not in {"FTR", "Date"}]
    raw = (
        ",".join(header)
        + "\nH,20/10/2026,Future Home,Future Away,1,0,4,2,1,0,0\n"
    ).encode()
    with pytest.raises(ValueError, match="Date column must follow only the optional Div field"):
        validate_current_season_csv(
            raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )




@pytest.mark.parametrize(
    "bad_token",
    ["5.5", "5.0", "5e0", "-1", "9223372036854775808", "01", "NaN"],
)
def test_current_csv_rejects_noncanonical_or_noninteger_source_counts(bad_token):
    raw = current_csv(n=30).decode().replace(
        ",5,3,2,1,0,0", f",{bad_token},3,2,1,0,0", 1
    ).encode()
    with pytest.raises(ValueError, match="missing/invalid HC"):
        validate_current_season_csv(
            raw,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )


@pytest.mark.parametrize(
    "bad_date",
    ["1/08/2026", "2026-08-01", "01/08/2026 12:00", "٠١/٠٨/٢٠٢٦"],
)
def test_current_csv_rejects_noncanonical_or_timestamp_date_tokens(bad_date):
    raw = current_csv(n=30).replace(b"01/08/2026", bad_date.encode("utf-8"), 1)
    with pytest.raises(ValueError, match="date-only DD/MM/YYYY"):
        validate_current_season_csv(
            raw,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )


def test_current_season_identity_helper_rejects_noncanonical_date_tokens():
    frame, _, _total_source_rows = validate_current_season_csv(
        current_csv(n=30),
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )
    frame.loc[frame.index[0], "Date"] = "1/08/2026"
    with pytest.raises(ValueError, match="identity date is invalid"):
        current_season_event_identities(frame)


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


def test_gate_open_captures_only_prior_day_rows_and_keeps_target_evaluation_closed(tmp_path, monkeypatch):
    raw_text = current_csv(n=30, same_day=True).decode()
    raw_text += "20/10/2026,Future Home,Future Away,1,0,FUTURE_OUTCOME_SENTINEL,4,2,1,0,0,0\n"
    raw = raw_text.encode()
    original_reader = source_capture.csv.reader
    def guard_future_result_tail(rows, *args, **kwargs):
        values = list(rows)
        if any("FUTURE_OUTCOME_SENTINEL" in value for value in values):
            pytest.fail("future result tail reached csv.reader during source capture")
        return original_reader(values, *args, **kwargs)
    monkeypatch.setattr(source_capture.csv, "reader", guard_future_result_tail)
    def forbidden_full_csv_parse(*_args, **_kwargs):
        pytest.fail("current-season raw CSV must not be re-parsed by pandas")
    monkeypatch.setattr(source_capture.pd, "read_csv", forbidden_full_csv_parse)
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
                "source_observed_at_utc": "2026-10-18T08:01:30+00:00",
                "completed_source_rows": 1,
            })
        return pd.DataFrame([{"historical": 1}]), audits

    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Length": str(len(raw))}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield raw

        def close(self):
            self.closed = True

    response = Response()
    report = capture_source_archive(
        output_dir=tmp_path,
        client=FakeQuery(event_rows(30)),
        now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        get=lambda url, timeout, **_kwargs: response,
        history_fetch=fake_history,
        clock=lambda: next(source_times),
    )
    assert response.closed is True
    assert report["feature_source_gate"]["passed"] is True
    assert report["feature_source_gate"]["observed_completed_primary_events"] == 30
    assert report["feature_source_gate"]["uses_exact_preregistered_outcome_read_gate"] is True
    assert report["preregistered_outcome_read_gate"]["protocol_blob_sha1"] == source_capture.PREREGISTERED_PROTOCOL_BLOB_SHA1
    assert report["preregistered_outcome_read_gate"]["passed"] is True
    assert report["current_season_completed_match_results_read_for_lagged_features"] is True
    assert "evaluation targets only" in report["target_outcomes_read_scope"]
    assert report["feature_source_gate"]["score_or_result_fields_selected_for_gate"] is False
    assert report["feature_source_gate"]["metadata_event_identity_sha256"] == report["feature_source_gate"]["csv_event_identity_sha256"]
    assert report["feature_source_gate"]["gate_fixture_identity_count"] == 30
    assert report["feature_source_gate"]["event_identity_sets_match"] is True
    assert report["historical_old_season_file_count"] == 10
    assert report["source_file_count"] == 11
    assert report["current_season_code"] == CURRENT_CODE == "2627"
    assert report["current_season"] == CURRENT_SEASON == "2026-2027"
    assert report["current_season_completed_prior_day_rows"] == 30
    assert report["current_season_total_csv_rows"] == 32
    assert report["current_season_excluded_incomplete_same_day_or_future_rows"] == 2
    assert report["current_season_archived_csv_rows"] == 30
    assert report["current_season_parser_mode"] == "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE"
    assert report["same_day_or_future_result_fields_tokenized"] is False
    assert report["current_season_raw_source_response_archived"] is False
    assert report["current_season_same_day_or_future_result_fields_archived"] is False
    assert report["current_season_archive_policy"] == "COMPLETED_PRIOR_DAY_ROWS_ONLY"
    assert report["source_files"][-1]["same_day_or_future_row_tails_tokenized"] is False
    assert report["source_files"][-1]["parser_mode"] == "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE"
    assert report["source_files"][-1]["raw_source_response_archived"] is False
    assert report["source_files"][-1]["same_day_or_future_result_fields_archived"] is False
    assert report["source_files"][-1]["archived_rows"] == 30
    assert report["current_season_source_sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["source_files"][-1]["source_response_sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["current_season_source_response_bytes"] == len(raw)
    expected_frame, _, _ = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc)
    )
    expected_archived_csv = expected_frame.to_csv(index=False, lineterminator="\n").encode("utf-8")
    archived_csv = (tmp_path / CURRENT_FILENAME).read_bytes()
    assert archived_csv == expected_archived_csv
    assert hashlib.sha256(archived_csv).hexdigest() == report["current_season_archived_csv_sha256"]
    assert report["source_files"][-1]["csv_sha256"] == report["current_season_archived_csv_sha256"]
    assert b"FUTURE_OUTCOME_SENTINEL" not in archived_csv
    assert b"18/10/2026" not in archived_csv
    assert (tmp_path / MANIFEST_FILENAME).exists()
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False
    assert report["target_outcome_evaluation_gate"]["outcome_gate_open"] is False
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0
    assert report["model_refit_or_promotion"] is False



def test_live_access_flag_is_default_denied_before_provider_or_privacy_checks(monkeypatch):
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    calls = []
    monkeypatch.setattr(
        direct_access, "require_v2_source_capture_access",
        lambda: calls.append("source-rights") or {},
    )
    with pytest.raises(PermissionError, match="default-denied"):
        source_capture.require_current_form_source_capture_access()
    assert calls == []


def test_source_metadata_entrypoint_denies_before_touching_supabase(monkeypatch):
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setattr(
        direct_access, "require_v2_source_capture_access",
        lambda: pytest.fail("provider/privacy checks must not run while owner flag is denied"),
    )

    class NeverRead:
        def table(self, _name):
            pytest.fail("Supabase must not be touched before live source-capture clearance")

    with pytest.raises(PermissionError, match="default-denied"):
        source_capture.read_completed_primary_event_count(
            NeverRead(), now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


def test_live_feature_gate_rejects_missing_exact_total_count():
    client = FakeQuery(event_rows(30))
    client.count_override = None

    with pytest.raises(ValueError, match="exact total row count"):
        read_completed_primary_event_count(
            client, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )

    assert client.ranges == [(0, 999)]


def test_live_feature_gate_rejects_sets_above_single_response_bound():
    client = FakeQuery(event_rows(1001))

    with pytest.raises(ValueError, match="single-response safety bound"):
        read_completed_primary_event_count(
            client, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )

    assert client.ranges == [(0, 999)]


def test_live_feature_gate_rejects_incomplete_single_response():
    client = FakeQuery(event_rows(30))
    client.data_override = client.rows[:29]

    with pytest.raises(ValueError, match="incomplete or oversized single response"):
        read_completed_primary_event_count(
            client, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )

    assert client.ranges == [(0, 999)]


def test_completed_identity_parser_rejects_noncanonical_dates_and_datetimes():
    rows = event_rows(1)
    rows[0]["match_date"] = datetime(2026, 8, 1, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match="date-only"):
        source_capture.completed_primary_event_identities(
            rows, before_date=date(2026, 10, 18)
        )

    rows = event_rows(1)
    rows[0]["match_date"] = "2026-08-01T00:00:00Z"
    with pytest.raises(ValueError, match="canonical YYYY-MM-DD"):
        source_capture.completed_primary_event_identities(
            rows, before_date=date(2026, 10, 18)
        )


def test_completed_identity_parser_rejects_duplicate_and_conflicting_fixture_rows():
    row = event_rows(1)[0]
    with pytest.raises(ValueError, match="exact duplicate source identity"):
        source_capture.completed_primary_event_identities(
            [row, dict(row)], before_date=date(2026, 10, 18)
        )

    reversed_rows = [
        {"match_date": "2026-10-01", "home_team": "Atalanta", "away_team": "Juventus"},
        {"match_date": "2026-10-01", "home_team": "Juventus", "away_team": "Atalanta"},
    ]
    with pytest.raises(ValueError, match="reversed duplicate"):
        source_capture.completed_primary_event_identities(
            reversed_rows, before_date=date(2026, 10, 18)
        )

    same_team_twice = [
        {"match_date": "2026-10-01", "home_team": "Atalanta", "away_team": "Juventus"},
        {"match_date": "2026-10-01", "home_team": "Atalanta", "away_team": "Milan"},
    ]
    with pytest.raises(ValueError, match="multiple fixtures on one day"):
        source_capture.completed_primary_event_identities(
            same_team_twice, before_date=date(2026, 10, 18)
        )



def test_current_season_identity_hash_is_canonical_and_order_independent():
    frame, _, _total_source_rows = validate_current_season_csv(
        current_csv(n=30),
        captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
    )
    identities = current_season_event_identities(frame)
    assert len(identities) == 30
    assert event_identity_set_sha256(identities) == event_identity_set_sha256(set(reversed(sorted(identities))))


def test_source_capture_rejects_same_count_different_fixture_identity_before_history_download(tmp_path):
    raw = current_csv(n=30).replace(b"Home 29", b"Unexpected Home 29", 1)
    calls = []

    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Length": str(len(raw))}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield raw

        def close(self):
            self.closed = True

    response = Response()

    def forbidden_history(**_kwargs):
        calls.append("history")
        raise AssertionError("historical CSV download must not run after identity mismatch")

    output_dir = tmp_path / "identity-mismatch"
    with pytest.raises(RuntimeError, match="fixture identity mismatch"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=lambda url, timeout, **_kwargs: calls.append("current-csv") or response,
            history_fetch=forbidden_history,
        )

    assert calls == ["current-csv"]
    assert response.closed is True
    assert not output_dir.exists()


@pytest.mark.parametrize("bad_date", ["NA", "N/A", "NULL", "NaN"])
def test_current_csv_rejects_default_na_sentinel_date_tokens(bad_date):
    raw = current_csv(n=30).replace(b"01/08/2026", bad_date.encode("ascii"), 1)
    with pytest.raises(ValueError, match="invalid date-only DD/MM/YYYY"):
        validate_current_season_csv(
            raw,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )


def test_current_csv_rejects_completed_row_with_blank_date():
    raw = current_csv(n=30).replace(b"01/08/2026", b"", 1)
    with pytest.raises(ValueError, match="missing fixture date"):
        validate_current_season_csv(
            raw,
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )

@pytest.mark.parametrize(
    ("repository", "ref", "message"),
    [
        ("attacker/football-ai", "refs/heads/main", "original GitHub repository"),
        ("MaksimBlud/football-ai", "refs/heads/research/untrusted", "refs/heads/main"),
    ],
)
def test_current_form_source_capture_rejects_noncanonical_context_before_rights_or_io(
    monkeypatch, tmp_path, repository, ref, message
):
    calls = []
    monkeypatch.setenv("GITHUB_REPOSITORY", repository)
    monkeypatch.setenv("GITHUB_REF", ref)
    monkeypatch.setattr(
        source_capture.direct_access,
        "require_v2_source_capture_access",
        lambda: calls.append("rights"),
    )

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            calls.append("supabase")
            raise AssertionError("Supabase metadata must not be read outside canonical main")

    def forbidden_io(*_args, **_kwargs):
        calls.append("source-io")
        raise AssertionError("source I/O must not run outside canonical main")

    output_dir = tmp_path / "must-not-exist"
    with pytest.raises(RuntimeError, match=message):
        capture_source_archive(
            output_dir=output_dir,
            client=ForbiddenClient(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=forbidden_io,
            history_fetch=forbidden_io,
        )

    assert calls == []
    assert not output_dir.exists()

def test_current_form_identity_metadata_reader_rejects_noncanonical_context_before_rights_or_supabase(monkeypatch):
    calls = []
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/research/untrusted")
    monkeypatch.setattr(
        source_capture.direct_access,
        "require_v2_source_capture_access",
        lambda: calls.append("rights"),
    )

    class ForbiddenClient:
        def table(self, *_args, **_kwargs):
            calls.append("supabase")
            raise AssertionError("Supabase identity metadata must not be read outside canonical main")

    with pytest.raises(RuntimeError, match="refs/heads/main"):
        source_capture.read_completed_primary_event_metadata(
            ForbiddenClient(),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        )

    assert calls == []



@pytest.mark.parametrize(
    "response_kind",
    ["http_downgrade", "cross_host", "different_path", "missing_url", "redirect_status", "redirect_history"],
)
def test_current_form_source_rejects_redirected_response_before_body_or_archive(
    tmp_path, response_kind
):
    expected_url = CURRENT_URL
    if response_kind == "http_downgrade":
        response_url, status_code = expected_url.replace("https://", "http://", 1), 200
    elif response_kind == "cross_host":
        response_url, status_code = expected_url.replace(
            "www.football-data.co.uk", "untrusted.example", 1
        ), 200
    elif response_kind == "different_path":
        response_url, status_code = expected_url.replace("/I1.csv", "/other.csv", 1), 200
    elif response_kind == "missing_url":
        response_url, status_code = None, 200
    elif response_kind == "redirect_history":
        response_url, status_code = expected_url, 200
    else:
        response_url, status_code = expected_url, 302

    calls = []

    class RedirectedResponse:
        def __init__(self):
            self.status_code = status_code
            self.url = response_url
            self.headers = {}
            self.history = [object()] if response_kind == "redirect_history" else []
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, chunk_size):
            pytest.fail("redirected response body must not be read")

        def close(self):
            self.closed = True

    redirected_response = RedirectedResponse()

    def fake_get(url, *, headers, timeout, allow_redirects, stream):
        calls.append((url, headers, timeout, allow_redirects, stream))
        assert headers == {"Accept-Encoding": "identity"}
        assert allow_redirects is False
        assert stream is True
        return redirected_response

    def forbidden_history(**_kwargs):
        pytest.fail("historical CSV downloads must not start after source-origin failure")

    output_dir = tmp_path / "redirected-current-source"
    with pytest.raises(ValueError, match="source response URL or status mismatch"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=forbidden_history,
        )

    assert calls == [(CURRENT_URL, {"Accept-Encoding": "identity"}, 30, False, True)]
    assert redirected_response.closed is True
    assert not output_dir.exists()


def test_current_source_rejects_oversized_content_length_before_reading_body(tmp_path):
    calls = []

    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Length": str(MAX_CURRENT_CSV_BYTES + 1)}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, chunk_size):
            calls.append("body-read")
            pytest.fail("oversized Content-Length must be rejected before body streaming")

        def close(self):
            self.closed = True

    response = Response()

    def fake_get(url, *, headers, timeout, allow_redirects, stream):
        calls.append((url, headers, timeout, allow_redirects, stream))
        assert headers == {"Accept-Encoding": "identity"}
        return response

    output_dir = tmp_path / "oversized-content-length"
    with pytest.raises(ValueError, match="exceeds byte limit"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=lambda **_kwargs: pytest.fail("history download must not start"),
        )

    assert calls == [(CURRENT_URL, {"Accept-Encoding": "identity"}, 30, False, True)]
    assert response.closed is True
    assert not output_dir.exists()


def test_current_source_rejects_oversized_chunked_body_at_first_excess_chunk(tmp_path):
    expected_chunk_size = 64 * 1024
    expected_chunks = MAX_CURRENT_CSV_BYTES // expected_chunk_size + 1
    state = {"yielded": 0}

    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == expected_chunk_size
            for _ in range(expected_chunks + 5):
                state["yielded"] += 1
                yield b"x" * expected_chunk_size

        def close(self):
            self.closed = True

    response = Response()

    def fake_get(url, *, headers, timeout, allow_redirects, stream):
        assert headers == {"Accept-Encoding": "identity"}
        assert (url, timeout, allow_redirects, stream) == (CURRENT_URL, 30, False, True)
        return response

    output_dir = tmp_path / "oversized-chunked-body"
    with pytest.raises(ValueError, match="exceeds byte limit"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=lambda **_kwargs: pytest.fail("history download must not start"),
        )

    assert state["yielded"] == expected_chunks
    assert response.closed is True
    assert not output_dir.exists()


@pytest.mark.parametrize(
    ("declared_length", "body"),
    [("4", b"abc"), ("2", b"abc")],
)
def test_current_source_rejects_declared_content_length_mismatch_before_history_or_archive(
    tmp_path, declared_length, body
):
    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Length": declared_length}

        def __init__(self):
            self.closed = False
            self.body_read = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            self.body_read = True
            yield body

        def close(self):
            self.closed = True

    response = Response()

    def fake_get(url, *, headers, timeout, allow_redirects, stream):
        assert url == CURRENT_URL
        assert headers == {"Accept-Encoding": "identity"}
        assert (timeout, allow_redirects, stream) == (30, False, True)
        return response

    output_dir = tmp_path / "content-length-mismatch"
    with pytest.raises(ValueError, match="Content-Length mismatch"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=lambda **_kwargs: pytest.fail(
                "historical source download must not start after current-source byte mismatch"
            ),
        )

    assert response.body_read is True
    assert response.closed is True
    assert not output_dir.exists()


def test_current_source_rejects_compressed_response_before_body_read_or_archive(tmp_path):
    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Encoding": "gzip", "Content-Length": "3"}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            pytest.fail("compressed source response must be rejected before decoding or reading")

        def close(self):
            self.closed = True

    response = Response()

    def fake_get(url, *, headers, timeout, allow_redirects, stream):
        assert url == CURRENT_URL
        assert headers == {"Accept-Encoding": "identity"}
        assert (timeout, allow_redirects, stream) == (30, False, True)
        return response

    output_dir = tmp_path / "compressed-current-source"
    with pytest.raises(ValueError, match="content encoding is not identity"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=lambda **_kwargs: pytest.fail(
                "historical source download must not start after compressed current-source response"
            ),
        )

    assert response.closed is True
    assert not output_dir.exists()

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
    for field in source_capture.NUMERIC_COLUMNS:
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



def test_preregistered_outcome_read_gate_matches_frozen_protocol():
    gate = source_capture.validate_preregistered_outcome_read_gate()
    assert gate["protocol_blob_sha1"] == source_capture.PREREGISTERED_PROTOCOL_BLOB_SHA1
    assert gate["required_completed_primary_events"] == 30
    assert gate["primary_league"] == "SERIE_A"
    assert gate["other_leagues_count_toward_gate"] is False
    assert gate["outcome_read_before_gate"] is False


def test_preregistered_outcome_read_gate_rejects_protocol_blob_drift(tmp_path, monkeypatch):
    payload = json.loads(source_capture.PROTOCOL_PATH.read_text(encoding="utf-8"))
    payload["first_outcome_read_gate"]["completed_primary_events"] = 31
    changed = tmp_path / "changed_protocol.json"
    changed.write_text(json.dumps(payload), encoding="utf-8")
    monkeypatch.setattr(source_capture, "PROTOCOL_PATH", changed)
    with pytest.raises(ValueError, match="protocol blob SHA-1 mismatch"):
        source_capture.validate_preregistered_outcome_read_gate()


def test_public_current_csv_parser_requires_valid_preregistered_gate_before_parse(monkeypatch):
    invalid_gate = synthetic_preregistered_gate()
    invalid_gate["passed"] = False
    monkeypatch.setattr(
        source_capture,
        "_validate_current_season_csv_unchecked",
        lambda *_args, **_kwargs: pytest.fail("CSV result fields must not be parsed before the gate attestation"),
    )
    with pytest.raises(PermissionError, match="exact preregistered 30-primary-event gate"):
        source_capture.validate_current_season_csv(
            b"Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HC,AC,HY,AY,HR,AR\n",
            captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            preregistered_gate=invalid_gate,
        )
