"""Original frozen V2 forward-only capture, using only synthetic pre-2026/27 scores."""
import hashlib
from io import BytesIO
import json
from datetime import datetime, timedelta, timezone
import zipfile
import inspect

import serie_a_v2_forward_capture as forward_capture

import pytest

from serie_a_v2_artifact_catalog import validate_artifact_catalog_page

from serie_a_v2_frozen_shadow_preview import (
    fetch_saved_upcoming_serie_a_quotes,
    parse_utc,
)

from serie_a_v2_live_diagnostic_report import _source_codes, PUBLIC_BASE
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_forward_capture import (
    ARTIFACT_NAME, ARCHIVE_REPORT, SOURCE_DIR,
    discover_archives, prepare_forward_capture, verify_source_run,
    capture_forward_with_source_preflight, SOURCE_WORKFLOW_PATH,
)

NOW = datetime(2026, 10, 14, 7, 0, tzinfo=timezone.utc)
AFTER_CAPTURE = datetime(2026, 10, 14, 6, 0, tzinfo=timezone.utc)


_REAL_REQUIRE_V2_FORWARD_ACCESS = forward_capture.require_v2_forward_access


@pytest.fixture(autouse=True)
def _allow_only_synthetic_forward_access(monkeypatch):
    """Fixture callbacks are synthetic; external V2 access remains default-deny."""
    monkeypatch.setattr(
        forward_capture,
        "require_v2_forward_access",
        lambda: {"status": "SYNTHETIC_TEST_ONLY"},
    )


def quote(ts="2026-10-14T06:00:00Z"):
    snapshot = parse_utc(ts)
    return {
        "league": "SERIE_A", "event_id": "new-fixture-original-v2",
        "home_team": "Juventus", "away_team": "Napoli",
        "snapshot_time_utc": ts,
        "created_at": (snapshot + timedelta(seconds=1)).isoformat(),
        "commence_time_utc": "2026-10-20T18:00:00Z",
        "home_odds": 1.92, "draw_odds": 3.45, "away_odds": 4.22,
    }


def make_source_archive():
    payloads = {}
    source_audits = []
    for code in _source_codes():
        year = 2000 + int(code[:2])
        body = (
            "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HC,AC,HY,AY,HR,AR\n"
            f"01/10/{year},Juventus,Napoli,2,1,H,7,3,2,1,0,0\n"
        ).encode()
        filename = f"serie_a_{code}.csv"
        payloads[SOURCE_DIR + filename] = body
        source_audits.append({
            "season_code": code,
            "source_url": f"{PUBLIC_BASE}/{code}/I1.csv",
            "archived_source_name": filename,
            "csv_sha256": hashlib.sha256(body).hexdigest(),
            "source_observed_at_utc": "2026-10-13T14:50:00Z",
            "completed_source_rows": 1,
        })
    report = {
        "frozen_candidate_sha256": FROZEN_SHA,
        "2026_27_public_results_downloaded": False,
        "protect_2026_27_prospective_outcomes": True,
        "public_source_files": source_audits,
    }
    bio = BytesIO()
    with zipfile.ZipFile(bio, "w") as z:
        z.writestr(ARCHIVE_REPORT, json.dumps(report))
        for path, payload in payloads.items():
            z.writestr(path, payload)
    raw = bio.getvalue()
    metadata = [{
        "artifact_id": 123,
        "run_id": 456,
        "head_sha": "a" * 40,
        "created_at": datetime(2026, 10, 13, 15, 0, tzinfo=timezone.utc),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }]
    return raw, metadata


def fake_verified_parent_run(archive, quote_time):
    assert archive["run_id"] == 456
    assert archive["head_sha"] == "a" * 40
    assert quote_time.tzinfo is not None
    return {"run_completed_at_utc": "2026-10-13T15:01:00Z",
            "workflow_path": SOURCE_WORKFLOW_PATH, "run_id": 456}



def test_forward_v2_scores_only_after_real_prior_archive_and_never_promotes():
    raw, metadata = make_source_archive()
    calls = []
    report = prepare_forward_capture(
        [quote()], metadata, as_of_utc=NOW,
        load_archive=lambda artifact_id: calls.append(artifact_id) or raw,
        verify_parent_run=fake_verified_parent_run,
    )
    assert calls == [123]
    assert report["quotes_seen"] == report["future_quotes_checked"] == 1
    assert report["v2_diagnostic_previews_captured"] == 1
    assert report["uses_2026_27_results"] is False
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["eligible_for_product_publication"] is False
    assert report["no_bet"] is True
    row = report["rows"][0]
    assert row["source_artifact_sha256"] == metadata[0]["sha256"]
    assert row["status"] == "SOURCE_BEFORE_QUOTE_V2_DIAGNOSTIC_ONLY"
    assert row["v2_preview"]["model_candidate_sha256"] == FROZEN_SHA
    assert row["v2_preview"]["market_1x2"] == pytest.approx(
        row["v2_preview"]["active_market_fallback_1x2"]
    )
    assert row["v2_preview"]["eligible_for_frozen_prospective_cohort"] is False


def test_original_october_13_quote_is_not_backfilled_from_later_archive():
    raw, metadata = make_source_archive()
    def cannot_download(_artifact_id):
        raise AssertionError("do not use archive after source quote")
    report = prepare_forward_capture(
        [quote("2026-10-13T14:48:53Z")], metadata,
        as_of_utc=NOW, load_archive=cannot_download,
        verify_parent_run=fake_verified_parent_run,
    )
    assert report["v2_diagnostic_previews_captured"] == 0
    assert report["blocked_no_prior_source"] == 1
    assert report["rows"][0]["v2_preview"] is None


def test_wrong_archive_bytes_fail_sha_gate():
    raw, metadata = make_source_archive()
    with pytest.raises(ValueError, match="digest mismatch"):
        prepare_forward_capture(
            [quote()], metadata, as_of_utc=NOW,
            load_archive=lambda _: raw+b"tampered",
            verify_parent_run=fake_verified_parent_run,
        )


def test_source_capture_refuses_protected_result_fields_before_any_download():
    raw, metadata = make_source_archive()
    with pytest.raises(ValueError, match="outcomes or settlement fields forbidden"):
        prepare_forward_capture(
            [{**quote(), "result": "H"}], metadata, as_of_utc=NOW,
            load_archive=lambda _: raw,
            verify_parent_run=fake_verified_parent_run,
        )


def test_future_quote_clock_rejected_without_external_requests():
    raw, metadata = make_source_archive()
    with pytest.raises(ValueError, match="invalid stored quote timing"):
        prepare_forward_capture(
            [quote("2026-10-15T06:00:00Z")], metadata, as_of_utc=NOW,
            load_archive=lambda _: raw,
            verify_parent_run=fake_verified_parent_run,
        )


def test_github_source_catalog_requires_main_sha_and_does_not_trust_missing_digest():
    class Response:
        def __init__(self, data):
            self.data=data
        def raise_for_status(self): pass
        def json(self): return self.data
    calls=[]
    def get(url,headers,timeout):
        calls.append(url)
        return Response({"total_count": 2, "artifacts": [
            {"id": 123, "name": ARTIFACT_NAME,"expired":False,
             "workflow_run":{"head_branch":"main", "id":456,"head_sha":"a"*40},
             "digest":"sha256:"+"a"*64,
             "created_at":"2026-10-13T15:00:00Z"},
            {"id": 124,"name":ARTIFACT_NAME,"expired":False,
             "workflow_run":{"head_branch":"research-tampered", "id":457,"head_sha":"b"*40},
             "digest":"sha256:"+"b"*64,
             "created_at":"2026-10-13T14:00:00Z"},
        ]})
    rows=discover_archives(token="test-token",get=get)
    assert [x["artifact_id"] for x in rows] == [123]
    assert len(calls) == 1

    def invalid(url,headers,timeout):
        return Response({"total_count": 1, "artifacts": [
            {"id": 125, "name": ARTIFACT_NAME,"expired":False,
             "workflow_run":{"head_branch":"main", "id":456,"head_sha":"a"*40},
             "digest":None, "created_at":"2026-10-13T15:00:00Z"},
        ]})
    with pytest.raises(ValueError,match="missing GitHub source archive SHA256 digest"):
        discover_archives(token="test-token",get=invalid)


def test_successful_exact_source_workflow_and_prequote_completion_required():
    _, artifacts = make_source_archive()
    meta = artifacts[0]
    class Response:
        def __init__(self, data): self.data = data
        def raise_for_status(self): pass
        def json(self): return self.data
    valid = {
        "id": 456, "path": SOURCE_WORKFLOW_PATH,
        "head_branch": "main", "head_sha": "a"*40,
        "status": "completed", "conclusion": "success",
        "event": "push",
        "created_at": "2026-10-13T14:40:00Z",
        "updated_at": "2026-10-13T15:01:00Z",
    }
    hits = []
    def get(url, headers, timeout):
        hits.append(url)
        return Response(valid)
    result = verify_source_run(meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
                               token="test-token", get=get)
    assert hits == ["https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/456"]
    assert result["workflow_path"] == SOURCE_WORKFLOW_PATH
    assert result["run_completed_at_utc"] == "2026-10-13T15:01:00+00:00"
    for altered, expected in [
        ({"path":".github/workflows/other.yml"}, "verified original V2 collector"),
        ({"head_sha":"b"*40}, "verified original V2 collector"),
        ({"conclusion":"failure"}, "verified original V2 collector"),
        ({"status":"in_progress"}, "verified original V2 collector"),
        ({"event":"workflow_run"}, "verified original V2 collector"),
        ({"updated_at":"2026-10-14T06:01:00Z"}, "not successfully finished before quote"),
    ]:
        def bad_get(url,headers,timeout):
            return Response({**valid,**altered})
        with pytest.raises(ValueError, match=expected):
            verify_source_run(meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
                              token="test-token", get=bad_get)


def test_forward_v2_refuses_unknown_or_late_parent_workflow_before_zip_download():
    raw, metadata = make_source_archive()
    download = []
    with pytest.raises(ValueError, match="verified source workflow provenance"):
        prepare_forward_capture(
            [quote()], metadata, as_of_utc=NOW,
            load_archive=lambda _: download.append(True) or raw,
            verify_parent_run=lambda a, qt: None,
        )
    assert download == []
    with pytest.raises(ValueError, match="source workflow finished after another quote"):
        prepare_forward_capture(
            [quote()], metadata, as_of_utc=NOW,
            load_archive=lambda _: download.append(True) or raw,
            verify_parent_run=lambda a, qt:
                {"run_completed_at_utc":"2026-10-14T06:01:00Z"},
        )
    assert download == []


def test_catalog_rejects_missing_parent_run_identity_even_with_valid_digest():
    class Response:
        def raise_for_status(self): pass
        def json(self):
            return {"total_count": 1, "artifacts":[
                {"id": 234,"name":ARTIFACT_NAME,"expired":False,
                 "workflow_run":{"head_branch":"main"},
                 "digest":"sha256:"+"a"*64,
                 "created_at":"2026-10-13T15:00:00Z"},
            ]}
    with pytest.raises(ValueError,match="missing GitHub parent run identity"):
        discover_archives(token="test-token",
                          get=lambda url,headers,timeout:Response())

def test_source_preflight_completes_parent_and_archive_proof_before_quote_reader():
    raw, metadata = make_source_archive()
    order = []

    def verify_parent(archive, before_time):
        order.append("parent")
        assert archive["artifact_id"] == 123
        assert before_time == NOW
        return {
            "run_id": 456,
            "run_head_sha": "a" * 40,
            "workflow_path": SOURCE_WORKFLOW_PATH,
            "run_completed_at_utc": "2026-10-13T15:01:00Z",
        }

    def load_archive(artifact_id):
        order.append("archive")
        assert artifact_id == 123
        return raw

    def fetch_quotes(as_of_utc, source_after_utc):
        order.append("quotes")
        assert as_of_utc == NOW
        assert source_after_utc == parse_utc("2026-10-13T15:01:00Z")
        return [quote()]

    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        fetch_quotes=fetch_quotes,
        load_archive=load_archive,
        verify_parent_run=verify_parent,
    )

    assert order == ["parent", "archive", "quotes"]
    assert report["source_preflight"]["verified"] is True
    assert report["source_preflight"]["source_artifact_sha256"] == metadata[0]["sha256"]
    assert report["source_preflight"]["quote_reader_invoked_after_source_preflight"] is True
    assert report["source_preflight"]["quote_reader_as_of_utc"] == NOW.isoformat()
    assert report["source_preflight"]["quote_snapshot_lower_bound_utc"] == parse_utc("2026-10-13T15:01:00Z").isoformat()
    assert report["source_preflight"]["all_returned_quote_snapshots_after_source"] is True
    assert report["source_preflight"]["quotes_read"] == 1
    assert report["v2_diagnostic_previews_captured"] == 1
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["no_bet"] is True


def test_source_parent_identity_failure_stops_before_archive_or_quote_read():
    _, metadata = make_source_archive()
    order = []

    with pytest.raises(ValueError, match="source parent workflow identity mismatch"):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            fetch_quotes=lambda _as_of_utc, _source_after_utc: order.append("quotes") or [quote()],
            load_archive=lambda _artifact_id: order.append("archive") or b"unused",
            verify_parent_run=lambda _archive, _now: order.append("parent") or {
                "run_id": 999,
                "run_head_sha": "b" * 40,
                "workflow_path": SOURCE_WORKFLOW_PATH,
                "run_completed_at_utc": "2026-10-13T15:01:00Z",
            },
        )

    assert order == ["parent"]


def test_source_archive_sha_failure_stops_before_quote_read():
    raw, metadata = make_source_archive()
    order = []

    with pytest.raises(ValueError, match="archive digest mismatch"):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            fetch_quotes=lambda _as_of_utc, _source_after_utc: order.append("quotes") or [quote()],
            load_archive=lambda _artifact_id: order.append("archive") or raw + b"tampered",
            verify_parent_run=lambda archive, _now: order.append("parent") or {
                "run_id": archive["run_id"],
                "run_head_sha": archive["head_sha"],
                "workflow_path": SOURCE_WORKFLOW_PATH,
                "run_completed_at_utc": "2026-10-13T15:01:00Z",
            },
        )

    assert order == ["parent", "archive"]


def test_missing_prior_source_stops_before_quote_read():
    _, metadata = make_source_archive()
    future_metadata = [{
        **metadata[0],
        "created_at": NOW.replace(hour=8),
    }]
    calls = []

    with pytest.raises(RuntimeError, match="no original V2 source archive before quote read"):
        capture_forward_with_source_preflight(
            future_metadata,
            as_of_utc=NOW,
            fetch_quotes=lambda _as_of_utc, _source_after_utc: calls.append("quotes") or [quote()],
            load_archive=lambda _artifact_id: calls.append("archive") or b"",
            verify_parent_run=lambda *_args: calls.append("parent") or {},
        )

    assert calls == []


def test_quote_older_than_verified_source_is_excluded_by_quote_reader_cutoff():
    raw, metadata = make_source_archive()
    stale = quote("2026-10-13T14:48:53Z")

    def fetch_quotes(_as_of_utc, source_after_utc):
        # The real Supabase reader applies this strict predicate server-side.
        return [stale] if parse_utc(stale["snapshot_time_utc"]) > source_after_utc else []

    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        fetch_quotes=fetch_quotes,
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=lambda archive, _now: {
            "run_id": archive["run_id"],
            "run_head_sha": archive["head_sha"],
            "workflow_path": SOURCE_WORKFLOW_PATH,
            "run_completed_at_utc": "2026-10-13T15:01:00Z",
        },
    )
    assert report["quotes_seen"] == 0
    assert report["future_quotes_checked"] == 0
    assert report["rows"] == []


def test_quote_between_artifact_creation_and_parent_completion_is_excluded_server_side():
    raw, metadata = make_source_archive()
    quote_during_parent_run = quote("2026-10-13T15:00:30Z")
    parent_completed = parse_utc("2026-10-13T15:01:00Z")
    cutoffs = []

    def fetch_quotes(_as_of_utc, source_after_utc):
        cutoffs.append(source_after_utc)
        return (
            [quote_during_parent_run]
            if parse_utc(quote_during_parent_run["snapshot_time_utc"]) > source_after_utc
            else []
        )

    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        fetch_quotes=fetch_quotes,
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=lambda archive, _now: {
            "run_id": archive["run_id"],
            "run_head_sha": archive["head_sha"],
            "workflow_path": SOURCE_WORKFLOW_PATH,
            "run_completed_at_utc": parent_completed.isoformat(),
        },
    )

    assert cutoffs == [parent_completed]
    assert report["source_preflight"]["quotes_read"] == 0
    assert report["quotes_seen"] == 0
    assert report["v2_diagnostic_previews_captured"] == 0


def test_preflight_rejects_quote_reader_that_returns_snapshot_before_parent_completion():
    raw, metadata = make_source_archive()
    with pytest.raises(ValueError, match="not strictly after verified source workflow completion"):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            fetch_quotes=lambda _as_of_utc, _source_after_utc: [
                quote("2026-10-13T15:00:30Z")
            ],
            load_archive=lambda _artifact_id: raw,
            verify_parent_run=lambda archive, _now: {
                "run_id": archive["run_id"],
                "run_head_sha": archive["head_sha"],
                "workflow_path": SOURCE_WORKFLOW_PATH,
                "run_completed_at_utc": "2026-10-13T15:01:00Z",
            },
        )


def test_prepare_forward_capture_rejects_non_strict_database_prematch_timestamp():
    missing = quote()
    del missing["created_at"]
    with pytest.raises(ValueError, match="lacks database created_at"):
        prepare_forward_capture(
            [missing], [], as_of_utc=NOW,
            load_archive=lambda _artifact_id: b"",
            verify_parent_run=lambda *_args: {},
        )

    bad = quote()
    bad["created_at"] = bad["snapshot_time_utc"]
    with pytest.raises(ValueError, match="not strictly pre-match"):
        prepare_forward_capture(
            [bad], [], as_of_utc=NOW,
            load_archive=lambda _artifact_id: b"",
            verify_parent_run=lambda *_args: {},
        )


def test_saved_quote_reader_applies_source_cutoff_server_side_and_selects_created_at():
    from types import SimpleNamespace

    class Query:
        def __init__(self):
            self.selected = ""
            self.filters = []
            self.limit_value = None

        def select(self, fields):
            self.selected = fields
            return self

        def eq(self, *args):
            self.filters.append(("eq", *args))
            return self

        def gt(self, *args):
            self.filters.append(("gt", *args))
            return self

        def lt(self, *args):
            self.filters.append(("lt", *args))
            return self

        def order(self, *args, **kwargs):
            return self

        def limit(self, value):
            self.limit_value = value
            return self

        def execute(self):
            return SimpleNamespace(data=[])

    class Client:
        def __init__(self):
            self.query = Query()
            self.table_name = None

        def table(self, name):
            self.table_name = name
            return self.query

    client = Client()
    rows = fetch_saved_upcoming_serie_a_quotes(
        client, now=NOW, source_after_utc=AFTER_CAPTURE
    )
    assert rows == []
    assert client.table_name == "odds_snapshots"
    assert "created_at" in client.query.selected.split(",")
    assert ("gt", "snapshot_time_utc", AFTER_CAPTURE.isoformat()) in client.query.filters
    assert ("gt", "created_at", AFTER_CAPTURE.isoformat()) in client.query.filters
    assert ("lt", "snapshot_time_utc", NOW.isoformat()) in client.query.filters
    assert ("lt", "created_at", NOW.isoformat()) in client.query.filters
    assert ("gt", "commence_time_utc", NOW.isoformat()) in client.query.filters
    assert client.query.limit_value == 1000


def test_live_forward_access_requires_three_explicit_manual_clearances(monkeypatch):
    monkeypatch.setattr(
        forward_capture,
        "require_v2_forward_access",
        _REAL_REQUIRE_V2_FORWARD_ACCESS,
    )
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.delenv("MARKET_ANCHOR_V2_PROVIDER_RIGHTS_CLEARED", raising=False)
    monkeypatch.delenv("MARKET_ANCHOR_V2_PRIVATE_STORAGE_CLEARED", raising=False)
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_PROVIDER_RIGHTS_CLEARED"):
        forward_capture.require_v2_forward_access()

    monkeypatch.setenv("MARKET_ANCHOR_V2_PROVIDER_RIGHTS_CLEARED", "true")
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_PRIVATE_STORAGE_CLEARED"):
        forward_capture.require_v2_forward_access()

    monkeypatch.setenv("MARKET_ANCHOR_V2_PRIVATE_STORAGE_CLEARED", "true")
    result = forward_capture.require_v2_forward_access()
    assert result["status"] == "EXPLICIT_MANUAL_CLEARANCE_PRESENT"
    assert result["live_access_allowed"] is True


def test_external_archive_discovery_is_blocked_before_http_without_clearance(monkeypatch):
    monkeypatch.setattr(
        forward_capture,
        "require_v2_forward_access",
        _REAL_REQUIRE_V2_FORWARD_ACCESS,
    )
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    calls = []

    with pytest.raises(PermissionError, match="original V2 forward access is held"):
        forward_capture.discover_archives(
            token="synthetic-token",
            get=lambda *args, **kwargs: calls.append((args, kwargs)),
        )

    assert calls == []


def test_main_checks_access_then_discovers_and_preflights_source_before_quote_callback():
    source = inspect.getsource(forward_capture.main)
    assert source.index("require_v2_forward_access()") < source.index("discover_archives")
    assert source.index("archives = discover_archives") < source.index(
        "capture_forward_with_source_preflight"
    )
    assert "def fetch_quotes_after_source_preflight" in source
    assert "fetch_saved_upcoming_serie_a_quotes(" in source
    assert "source_after_utc=source_created_at_utc" in source
    assert "from database import supabase" in source



def test_artifact_catalog_validator_rejects_truncation_and_total_count_drift():
    first = [{"id": i} for i in range(100)]
    page, total, more = validate_artifact_catalog_page(
        {"total_count": 101, "artifacts": first},
        page=1, page_size=100, max_pages=3, expected_total=None,
        label="original V2 source artifact",
    )
    assert page == first and total == 101 and more is True
    with pytest.raises(ValueError, match="pagination is incomplete"):
        validate_artifact_catalog_page(
            {"total_count": 101, "artifacts": first[:99]},
            page=1, page_size=100, max_pages=3, expected_total=None,
            label="original V2 source artifact",
        )
    with pytest.raises(ValueError, match="total_count changed"):
        validate_artifact_catalog_page(
            {"total_count": 102, "artifacts": [{"id": 100}, {"id": 101}]},
            page=2, page_size=100, max_pages=3, expected_total=101,
            label="original V2 source artifact",
        )
    with pytest.raises(ValueError, match="safety bound"):
        validate_artifact_catalog_page(
            {"total_count": 301, "artifacts": []},
            page=1, page_size=100, max_pages=3, expected_total=None,
            label="original V2 source artifact",
        )
    with pytest.raises(ValueError, match="invalid total_count"):
        validate_artifact_catalog_page(
            {"total_count": True, "artifacts": []},
            page=1, page_size=100, max_pages=3, expected_total=None,
            label="original V2 source artifact",
        )


def test_original_source_artifact_catalog_rejects_truncated_page_before_parent_lookup():
    class Response:
        def raise_for_status(self): pass
        def json(self): return {"total_count": 150, "artifacts": [{} for _ in range(50)]}

    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    calls = []

    def get(requested_url, headers, timeout):
        calls.append(requested_url)
        assert requested_url == url
        return Response()

    with pytest.raises(ValueError, match="pagination is incomplete"):
        discover_archives(token="synthetic-token", get=get)
    assert calls == [url]


def test_original_source_artifact_catalog_rejects_duplicate_ids_across_pages():
    class Response:
        def __init__(self, data): self.data = data
        def raise_for_status(self): pass
        def json(self): return self.data

    first_url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    second_url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=2"
    pages = {
        first_url: {"total_count": 101, "artifacts": [
            {"id": i, "name": ARTIFACT_NAME, "expired": True} for i in range(1, 101)
        ]},
        second_url: {"total_count": 101, "artifacts": [
            {"id": 100, "name": ARTIFACT_NAME, "expired": False,
             "workflow_run": {"head_branch": "main", "id": 456, "head_sha": "a" * 40},
             "digest": "sha256:" + "a" * 64, "created_at": "2026-10-13T15:00:00Z"}
        ]},
    }
    calls = []

    def get(url, headers, timeout):
        calls.append(url)
        return Response(pages[url])

    with pytest.raises(ValueError, match="duplicate GitHub artifact catalog id"):
        discover_archives(token="synthetic-token", get=get)
    assert calls == [first_url, second_url]


def test_artifact_catalog_helper_is_covered_by_offline_validation_workflow():
    with open(".github/workflows/serie-a-frozen-v2-shadow-tests.yml", encoding="utf-8") as source:
        workflow = source.read()
    assert workflow.count('"serie_a_v2_artifact_catalog.py"') >= 2
    compile_start = workflow.index("python -m py_compile")
    compile_end = workflow.index("\n      - name:", compile_start)
    assert "serie_a_v2_artifact_catalog.py" in workflow[compile_start:compile_end]



def test_original_forward_second_pass_uses_bounded_archive_member_reader(monkeypatch):
    raw, metadata = make_source_archive()
    calls = []
    real_reader = forward_capture._read_bounded_zip_member

    def recording_reader(z, filename, *, max_bytes):
        calls.append((filename, max_bytes))
        return real_reader(z, filename, max_bytes=max_bytes)

    monkeypatch.setattr(forward_capture, "_read_bounded_zip_member", recording_reader)
    report = prepare_forward_capture(
        [quote()], metadata,
        as_of_utc=NOW,
        load_archive=lambda artifact_id: raw,
        verify_parent_run=fake_verified_parent_run,
    )
    assert report["v2_diagnostic_previews_captured"] == 1
    assert len(calls) == 1 + len(_source_codes())
    assert calls[0] == (ARCHIVE_REPORT, forward_capture.MAX_ARCHIVE_REPORT_BYTES)
    assert all(limit == forward_capture.MAX_CSV_BYTES for _, limit in calls[1:])

