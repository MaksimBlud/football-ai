from datetime import date, datetime, timedelta, timezone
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
    completed_primary_event_identities,
    current_season_event_identities,
    event_identity_set_sha256,
    read_completed_primary_event_identity_set,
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
    def __init__(self, rows, *, reported_count=None):
        self.rows = rows
        self.reported_count = len(rows) if reported_count is None else reported_count
        self.selected = None
        self.select_kwargs = {}
        self.orders = []
        self.range_args = None

    def table(self, _name):
        return self

    def select(self, columns, **kwargs):
        self.selected = columns
        self.select_kwargs = kwargs
        return self

    def eq(self, *_args):
        return self

    def gte(self, *_args):
        return self

    def lte(self, *_args):
        return self

    def lt(self, *_args):
        return self

    def order(self, column):
        self.orders.append(column)
        return self

    def range(self, start, end):
        self.range_args = (start, end)
        return self

    def execute(self):
        return SimpleNamespace(data=self.rows, count=self.reported_count)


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
    identities = read_completed_primary_event_identity_set(
        client, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(identities) == 30
    assert read_completed_primary_event_count(
        FakeQuery(event_rows(30)), now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    ) == 30
    assert client.selected == "match_date,home_team,away_team"
    assert client.select_kwargs == {"count": "exact"}
    assert client.orders == ["match_date", "home_team", "away_team"]
    assert client.range_args == (0, 999)


def test_current_csv_uses_only_completed_rows_strictly_before_capture_day():
    raw = current_csv(n=30, same_day=True, future_unplayed=True)
    frame, excluded, total = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert set(frame.columns) == set(REQUIRED_COLUMNS)
    assert excluded == 2
    assert total == 32
    assert not frame["Date"].str.contains("18/10/2026").any()
    assert not frame["Date"].str.contains("20/10/2026").any()


def test_current_csv_does_not_tokenize_same_day_or_future_result_tails(monkeypatch):
    raw = current_csv(n=30, same_day=True, future_unplayed=True, future_completed=True)
    raw = raw.replace(
        b"20/10/2026,Future Home,Future Away,1,0,H",
        b"20/10/2026,Future Home,Future Away,1,0,FUTURE_OUTCOME_SENTINEL",
    )
    original_reader = source_capture.csv.reader

    def guarded_reader(rows, *args, **kwargs):
        materialized = list(rows)
        if any("FUTURE_OUTCOME_SENTINEL" in line for line in materialized):
            pytest.fail("future result tail reached csv.reader")
        return original_reader(materialized, *args, **kwargs)

    monkeypatch.setattr(source_capture.csv, "reader", guarded_reader)
    frame, excluded, total = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert excluded == 3
    assert total == 33
    assert not frame["Date"].str.contains("18/10/2026").any()
    assert not frame["Date"].str.contains("20/10/2026").any()


def test_current_csv_does_not_decode_same_day_or_future_result_tails(monkeypatch):
    raw = current_csv(n=30, same_day=True, future_unplayed=True, future_completed=True)
    raw = raw.replace(
        b"18/10/2026,Same Day Home,Same Day Away,1,1,D",
        b"18/10/2026,Same Day Home,Same Day Away,1,1,\\xffSAME_DAY_OUTCOME_SENTINEL",
    )
    raw = raw.replace(
        b"20/10/2026,Future Home,Future Away,1,0,H",
        b"20/10/2026,Future Home,Future Away,1,0,\\xffFUTURE_OUTCOME_SENTINEL",
    )
    decoded_rows = []
    decoded_prefix_fields = []
    original_row_decoder = source_capture._decode_current_source_row
    original_field_decoder = source_capture._decode_current_source_field

    def guarded_row_decoder(line):
        assert b"OUTCOME_SENTINEL" not in line
        decoded_rows.append(line)
        return original_row_decoder(line)

    def guarded_field_decoder(value):
        assert b"OUTCOME_SENTINEL" not in value
        decoded_prefix_fields.append(value)
        return original_field_decoder(value)

    monkeypatch.setattr(source_capture, "_decode_current_source_row", guarded_row_decoder)
    monkeypatch.setattr(source_capture, "_decode_current_source_field", guarded_field_decoder)
    frame, excluded, total = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    assert len(frame) == 30
    assert excluded == 3
    assert total == 33
    assert len(decoded_rows) == 30
    assert all(b"OUTCOME_SENTINEL" not in line for line in decoded_rows)
    assert all(b"OUTCOME_SENTINEL" not in field for field in decoded_prefix_fields)


def test_current_csv_rejects_missing_prior_day_statistics():
    broken = current_csv(n=30).decode().replace(
        "01/08/2026,Home 0,Away 0,1,0,H,5,3,2,1,0,0",
        "01/08/2026,Home 0,Away 0,1,0,H,,,,,,",
    ).encode()
    with pytest.raises(ValueError, match="missing/invalid HC"):
        validate_current_season_csv(
            broken, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


def test_current_csv_rejects_prior_day_populated_stats_without_valid_result():
    raw = current_csv(n=30).decode().replace(
        "01/08/2026,Home 0,Away 0,1,0,H,5,3,2,1,0,0",
        "01/08/2026,Home 0,Away 0,1,0,X,5,3,2,1,0,0",
    ).encode()
    with pytest.raises(
        ValueError,
        match="populated score/stat fields but no valid H/D/A result",
    ):
        validate_current_season_csv(
            raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )



@pytest.mark.parametrize(
    ("status_code", "url", "history"),
    [
        (302, CURRENT_URL, [object()]),
        (200, "https://redirect.invalid/serie-a.csv", []),
        (200, CURRENT_URL, [object()]),
        (404, CURRENT_URL, []),
    ],
)
def test_current_source_requires_exact_unredirected_http_200(status_code, url, history):
    response = SimpleNamespace(status_code=status_code, url=url, history=history)
    with pytest.raises(ValueError, match="exact HTTP 200 without redirects"):
        source_capture._validate_current_source_response(response)


def test_current_source_rejects_encoded_body_before_streaming():
    class Response:
        headers = {"Content-Encoding": "gzip"}

        def iter_content(self, chunk_size):
            pytest.fail("encoded source body must be rejected before reading")

    with pytest.raises(ValueError, match="unsupported Content-Encoding"):
        source_capture._read_bounded_current_source_response(Response())


@pytest.mark.parametrize(("body", "declared_length"), [(b"abc", "2"), (b"ab", "3")])
def test_current_source_rejects_content_length_mismatch(body, declared_length):
    class Response:
        headers = {"Content-Length": declared_length}

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield body

    with pytest.raises(ValueError, match="Content-Length does not match received bytes"):
        source_capture._read_bounded_current_source_response(Response())


def test_current_source_rejects_malformed_or_oversized_content_length_before_streaming():
    class Response:
        headers = {"Content-Length": str(source_capture.MAX_CURRENT_CSV_BYTES + 1)}

        def iter_content(self, chunk_size):
            pytest.fail("oversized source must be rejected before reading")

    with pytest.raises(ValueError, match="exceeds byte limit"):
        source_capture._read_bounded_current_source_response(Response())

    Response.headers = {"Content-Length": "2.5"}
    with pytest.raises(ValueError, match="invalid Content-Length"):
        source_capture._read_bounded_current_source_response(Response())


def test_current_source_rejects_oversized_chunked_body_at_first_excess_chunk():
    class Response:
        headers = {}

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield b"x" * source_capture.MAX_CURRENT_CSV_BYTES
            yield b"y"

    with pytest.raises(ValueError, match="exceeds byte limit"):
        source_capture._read_bounded_current_source_response(Response())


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


def test_gate_open_archives_only_prior_day_rows_and_keeps_target_evaluation_closed(tmp_path, monkeypatch):
    raw = current_csv(n=30, same_day=True, future_unplayed=True, future_completed=True)
    raw = raw.replace(
        b"20/10/2026,Future Home,Future Away,1,0,H",
        b"20/10/2026,Future Home,Future Away,1,0,FUTURE_OUTCOME_SENTINEL",
    )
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
        history = []
        headers = {"Content-Length": str(len(raw))}

        def __init__(self):
            self.closed = False

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield raw

        def close(self):
            self.closed = True

    response = Response()

    def fake_get(url, *, timeout, allow_redirects, stream, headers):
        assert url == CURRENT_URL
        assert timeout == 30
        assert allow_redirects is False
        assert stream is True
        assert headers == {"Accept-Encoding": "identity"}
        return response

    monkeypatch.setattr(
        source_capture.pd,
        "read_csv",
        lambda *_args, **_kwargs: pytest.fail("raw current-season CSV must not be parsed by pandas"),
    )
    report = capture_source_archive(
        output_dir=tmp_path,
        client=FakeQuery(event_rows(30)),
        now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
        get=fake_get,
        history_fetch=fake_history,
        clock=lambda: next(source_times),
    )
    assert response.closed is True
    expected_frame, expected_excluded, expected_total = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc)
    )
    expected_archived_csv = expected_frame.to_csv(index=False, lineterminator="\n").encode("utf-8")
    archived_csv = (tmp_path / CURRENT_FILENAME).read_bytes()

    assert report["feature_source_gate"]["passed"] is True
    assert report["feature_source_gate"]["observed_completed_primary_events"] == 30
    assert report["feature_source_gate"]["score_or_result_fields_selected_for_gate"] is False
    assert report["feature_source_gate"]["event_identity_sets_match"] is True
    assert report["feature_source_gate"]["gate_fixture_identity_count"] == 30
    assert report["feature_source_gate"]["metadata_event_identity_sha256"] == (
        report["feature_source_gate"]["csv_event_identity_sha256"]
    )
    assert report["feature_source_gate"]["gate_fixture_identity_sha256"] == (
        report["feature_source_gate"]["metadata_event_identity_sha256"]
    )
    assert report["historical_old_season_file_count"] == 10
    assert report["source_file_count"] == 11
    assert report["current_season_code"] == CURRENT_CODE == "2627"
    assert report["current_season"] == CURRENT_SEASON == "2026-2027"
    assert report["current_season_completed_prior_day_rows"] == 30
    assert report["current_season_total_csv_rows"] == expected_total == 33
    assert report["current_season_excluded_incomplete_same_day_or_future_rows"] == expected_excluded == 3
    assert report["current_season_archived_csv_rows"] == 30
    assert report["current_season_parser_mode"] == "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE"
    assert report["same_day_or_future_result_fields_tokenized"] is False
    assert report["current_season_raw_source_response_archived"] is False
    assert report["current_season_same_day_or_future_result_fields_archived"] is False
    assert report["current_season_archive_policy"] == "COMPLETED_PRIOR_DAY_ROWS_ONLY"
    assert report["current_season_source_sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["current_season_source_response_bytes"] == len(raw)
    assert report["current_season_archived_csv_sha256"] == hashlib.sha256(archived_csv).hexdigest()
    assert archived_csv == expected_archived_csv
    assert b"FUTURE_OUTCOME_SENTINEL" not in archived_csv
    assert b"18/10/2026" not in archived_csv
    assert report["source_files"][-1]["source_response_sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["source_files"][-1]["csv_sha256"] == report["current_season_archived_csv_sha256"]
    assert report["source_files"][-1]["raw_source_response_archived"] is False
    assert report["source_files"][-1]["same_day_or_future_result_fields_archived"] is False
    assert report["source_files"][-1]["same_day_or_future_row_tails_tokenized"] is False
    assert (tmp_path / MANIFEST_FILENAME).exists()
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False
    assert report["target_outcome_evaluation_gate"]["outcome_gate_open"] is False
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0
    assert report["model_refit_or_promotion"] is False


@pytest.mark.parametrize(
    "clock_values, expected_message",
    [
        (
            [datetime(2026, 10, 18, 7, 59, tzinfo=timezone.utc)],
            "predates feature-source gate check",
        ),
        (
            [
                datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
                datetime(2026, 10, 18, 8, 0, 59, tzinfo=timezone.utc),
            ],
            "archive creation time predates current-season source observation",
        ),
    ],
)
def test_source_capture_rejects_non_monotonic_capture_clocks_before_current_archive_write(
    tmp_path, clock_values, expected_message
):
    raw = current_csv(n=30)
    output_dir = tmp_path / "non-monotonic-clock"

    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Length": str(len(raw))}

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield raw

        def close(self):
            return None

    def fake_get(url, *, timeout, allow_redirects, stream, headers):
        assert url == CURRENT_URL
        assert timeout == 30
        assert allow_redirects is False
        assert stream is True
        assert headers == {"Accept-Encoding": "identity"}
        return Response()

    history_calls = []

    def fake_history(*, get, capture_dir):
        history_calls.append(True)
        audits = [
            {
                "season_code": code,
                "source_url": f"https://www.football-data.co.uk/mmz4281/{code}/I1.csv",
                "archived_source_name": f"serie_a_{code}.csv",
                "csv_sha256": "a" * 64,
                "source_observed_at_utc": "2026-10-18T08:00:00+00:00",
                "completed_source_rows": 1,
            }
            for code in source_capture._source_codes()
        ]
        return pd.DataFrame([{"historical": 1}]), audits

    clock_iter = iter(clock_values)
    with pytest.raises(ValueError, match=expected_message):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(event_rows(30)),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=fake_history,
            clock=lambda: next(clock_iter),
        )

    assert not (output_dir / CURRENT_FILENAME).exists()
    assert not (output_dir / MANIFEST_FILENAME).exists()
    if len(clock_values) == 1:
        assert history_calls == []
        assert not output_dir.exists()
    else:
        assert history_calls == [True]
        assert output_dir.is_dir()
        assert list(output_dir.iterdir()) == []


def test_source_capture_rejects_same_count_different_fixture_set_before_history_download_or_output_dir(tmp_path):
    raw = current_csv(n=30)
    gate_rows = event_rows(30)
    gate_rows[0] = {**gate_rows[0], "away_team": "Different Away"}

    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Length": str(len(raw))}

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield raw

        def close(self):
            return None

    def fake_get(url, *, timeout, allow_redirects, stream, headers):
        assert url == CURRENT_URL
        assert timeout == 30
        assert allow_redirects is False
        assert stream is True
        assert headers == {"Accept-Encoding": "identity"}
        return Response()

    def forbidden_history_fetch(**_kwargs):
        pytest.fail("historical CSV downloads must not start before fixture identity parity")

    with pytest.raises(RuntimeError, match="fixture identity mismatch"):
        capture_source_archive(
            output_dir=tmp_path / "not-created-before-parity",
            client=FakeQuery(gate_rows),
            now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=forbidden_history_fetch,
            clock=lambda: datetime(2026, 10, 18, 8, 1, tzinfo=timezone.utc),
        )

    assert not (tmp_path / "not-created-before-parity").exists()


def test_metadata_gate_rejects_timestamp_suffixed_and_datetime_dates():
    for value in ("2026-10-01T00:00:00Z", "2026-10-01-extra", datetime(2026, 10, 1)):
        with pytest.raises(ValueError, match="date-only|canonical"):
            completed_primary_event_identities(
                [{"match_date": value, "home_team": "Juventus", "away_team": "Napoli"}],
                before_date=date(2026, 10, 18),
            )


def test_metadata_gate_rejects_reversed_fixture_and_same_day_team_collision():
    reversed_rows = [
        {"match_date": "2026-10-01", "home_team": "Juventus", "away_team": "Napoli"},
        {"match_date": "2026-10-01", "home_team": "Napoli", "away_team": "Juventus"},
    ]
    with pytest.raises(ValueError, match="reversed duplicate"):
        completed_primary_event_identities(reversed_rows, before_date=date(2026, 10, 18))

    same_day_rows = [
        {"match_date": "2026-10-01", "home_team": "Juventus", "away_team": "Napoli"},
        {"match_date": "2026-10-01", "home_team": "Juventus", "away_team": "Milan"},
    ]
    with pytest.raises(ValueError, match="multiple fixtures"):
        completed_primary_event_identities(same_day_rows, before_date=date(2026, 10, 18))


def test_metadata_gate_rejects_incomplete_single_response_and_over_limit_count():
    rows = event_rows(30)
    incomplete = FakeQuery(rows, reported_count=31)
    with pytest.raises(ValueError, match="incomplete or oversized"):
        read_completed_primary_event_identity_set(
            incomplete, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )
    oversized = FakeQuery(rows, reported_count=1001)
    with pytest.raises(ValueError, match="exceeded the frozen single-response"):
        read_completed_primary_event_identity_set(
            oversized, now=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
        )


def test_current_season_source_identity_rejects_same_day_team_collision():
    raw = current_csv(n=30)
    raw += b"01/08/2026,Home 0,Another Away,1,0,H,4,3,1,0,0,0\n"
    frame, _, _ = validate_current_season_csv(
        raw, captured_at=datetime(2026, 10, 18, 8, tzinfo=timezone.utc)
    )
    with pytest.raises(ValueError, match="multiple fixtures"):
        current_season_event_identities(frame)


def test_source_capture_rejects_metadata_csv_count_mismatch_before_history_download_or_output_dir(tmp_path):
    # Synthetic fail-closed regression for a count divergence seen across separate snapshots:
    # the fresh Supabase metadata query returned 163 identities, while the
    # 13:12 UTC source-capture log reported 160 metadata-gate identities and
    # 160 prior-day CSV rows. This does not claim a same-time identity mismatch.
    # No real fixture rows, scores, results, odds or protected outcomes are used.
    raw = current_csv(n=160)
    gate_rows = event_rows(163)

    class Response:
        status_code = 200
        url = CURRENT_URL
        history = []
        headers = {"Content-Length": str(len(raw))}

        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield raw

        def close(self):
            return None

    def fake_get(url, *, timeout, allow_redirects, stream, headers):
        assert url == CURRENT_URL
        assert timeout == 30
        assert allow_redirects is False
        assert stream is True
        assert headers == {"Accept-Encoding": "identity"}
        return Response()

    def forbidden_history_fetch(**_kwargs):
        pytest.fail("historical CSV downloads must not start before fixture identity parity")

    output_dir = tmp_path / "count-mismatch-must-fail-closed"
    with pytest.raises(RuntimeError, match="fixture identity mismatch"):
        capture_source_archive(
            output_dir=output_dir,
            client=FakeQuery(gate_rows),
            now=datetime(2027, 2, 1, 8, tzinfo=timezone.utc),
            get=fake_get,
            history_fetch=forbidden_history_fetch,
            clock=lambda: datetime(2027, 2, 1, 8, 1, tzinfo=timezone.utc),
        )

    assert not output_dir.exists()
