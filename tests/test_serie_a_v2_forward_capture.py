"""Original frozen V2 forward-only capture, using only synthetic pre-2026/27 scores."""
import ast
import hashlib
from io import BytesIO
import json
from datetime import datetime, timedelta, timezone
import sys
from types import SimpleNamespace
import zipfile

import pytest

import serie_a_v2_forward_capture as forward_capture
from serie_a_v2_frozen_shadow_preview import parse_utc
from serie_a_v2_artifact_catalog import validate_artifact_catalog_page

from serie_a_v2_live_diagnostic_report import _source_codes, PUBLIC_BASE
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_quote_receipt import (
    ARTIFACT_NAME as QUOTE_RECEIPT_ARTIFACT_NAME,
    FILENAME as QUOTE_RECEIPT_FILENAME,
    build_quote_receipt,
)
from h2h_bookmaker_snapshot import build_h2h_provider_update_metadata
import serie_a_v2_live_diagnostic_report as diagnostic
from serie_a_v2_forward_capture import (
    ARTIFACT_NAME, ARCHIVE_REPORT, SOURCE_DIR,
    discover_archives, prepare_forward_capture, verify_source_run,
    capture_forward_with_source_preflight, SOURCE_WORKFLOW_PATH,
    QUOTE_CAPTURE_WORKFLOW_FILE, QUOTE_CAPTURE_WORKFLOW_PATH,
    QUOTE_CAPTURE_WORKFLOW_NAME, QUOTE_CAPTURE_JOB_NAME,
    EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
    QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH,
    EXPECTED_QUOTE_CAPTURE_WRAPPER_SCRIPT_BLOB_SHA1,
    QUOTE_CAPTURE_WRITER_SCRIPT_PATH,
    EXPECTED_QUOTE_CAPTURE_WRITER_SCRIPT_BLOB_SHA1,
    QUOTE_CAPTURE_RUNTIME_LOCK_PATH,
    EXPECTED_QUOTE_CAPTURE_RUNTIME_LOCK_BLOB_SHA1,
    QUOTE_CAPTURE_COMPONENTS,
    discover_quote_capture_runs,
)


def _stream_json_response(response, *, url):
    """Adapt synthetic JSON fixtures to the exact production metadata contract."""
    body = json.dumps(response.json(), separators=(",", ":")).encode("utf-8")
    response.status_code = 200
    response.url = url
    response.history = []
    response.raise_for_status = lambda: None
    response.headers = {
        "Content-Length": str(len(body)),
        "Content-Type": "application/json",
    }
    response.iter_content = lambda chunk_size: iter([body])
    response.close = lambda: None
    return response


NOW = datetime(2026, 10, 14, 7, 0, tzinfo=timezone.utc)
AFTER_CAPTURE = datetime(2026, 10, 14, 6, 0, tzinfo=timezone.utc)

_REAL_REQUIRE_V2_FORWARD_ACCESS = forward_capture.require_v2_forward_access


@pytest.fixture(autouse=True)
def _allow_only_synthetic_forward_access(monkeypatch):
    """All fixture callbacks are synthetic; live source/quote access stays denied."""
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(
        forward_capture,
        "require_v2_forward_access",
        lambda: {"status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        diagnostic, "require_v2_inference_access",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )


def quote(ts="2026-10-14T06:00:00Z"):
    snapshot = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    created = (snapshot + timedelta(minutes=1)).isoformat().replace("+00:00", "Z")
    return {
        "id": 1001,
        "league": "SERIE_A", "event_id": "new-fixture-original-v2",
        "home_team": "Juventus", "away_team": "Napoli",
        "snapshot_time_utc": ts,
        "created_at": created,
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


def _quote_receipt_archive(rows=None, *, artifact_created_at="2026-10-14T06:40:00Z"):
    selected_rows = [quote()] if rows is None else rows
    unique_rows = {}
    for row in selected_rows:
        unique_rows.setdefault(row["event_id"], row)
    events = []
    for row in unique_rows.values():
        snapshot = datetime.fromisoformat(row["snapshot_time_utc"].replace("Z", "+00:00"))
        outcomes = [
            {"name": row["home_team"], "price": row["home_odds"]},
            {"name": "Draw", "price": row["draw_odds"]},
            {"name": row["away_team"], "price": row["away_odds"]},
        ]
        bookmakers = []
        for index, seconds_before in enumerate((30, 20), start=1):
            bookmakers.append({
                "key": f"book-{index}",
                "title": f"Book {index}",
                "markets": [{
                    "key": "h2h",
                    "last_update": (snapshot - timedelta(seconds=seconds_before)).isoformat(),
                    "outcomes": outcomes,
                }],
            })
        events.append({
            "id": row["event_id"],
            "home_team": row["home_team"],
            "away_team": row["away_team"],
            "commence_time": row["commence_time_utc"],
            "bookmakers": bookmakers,
        })
    provider_metadata = build_h2h_provider_update_metadata(
        events, snapshot_time_utc=selected_rows[0]["snapshot_time_utc"]
    )
    receipt = build_quote_receipt(
        selected_rows,
        run_id=789,
        run_attempt=1,
        head_sha="c" * 40,
        provider_update_metadata_by_event=provider_metadata,
    )
    bio = BytesIO()
    with zipfile.ZipFile(bio, "w") as archive:
        archive.writestr(QUOTE_RECEIPT_FILENAME, json.dumps(receipt, sort_keys=True))
    raw = bio.getvalue()
    return raw, "sha256:" + hashlib.sha256(raw).hexdigest(), parse_utc(artifact_created_at)


def quote_capture_run(
    *, started="2026-10-14T05:30:00Z",
    completed="2026-10-14T06:45:00Z",
    receipt_rows=None,
):
    receipt_bytes, receipt_digest, receipt_created = _quote_receipt_archive(receipt_rows)
    return {
        "run_id": 789,
        "run_attempt": 1,
        "head_sha": "c" * 40,
        "workflow_path": QUOTE_CAPTURE_WORKFLOW_PATH,
        "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "workflow_blob_sha1": EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
        "wrapper_script_path": QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH,
        "wrapper_script_blob_sha1": EXPECTED_QUOTE_CAPTURE_WRAPPER_SCRIPT_BLOB_SHA1,
        "writer_script_path": QUOTE_CAPTURE_WRITER_SCRIPT_PATH,
        "writer_script_blob_sha1": EXPECTED_QUOTE_CAPTURE_WRITER_SCRIPT_BLOB_SHA1,
        "component_blob_sha1": {
            label: expected_sha for label, _path, expected_sha in QUOTE_CAPTURE_COMPONENTS
        },
        "receipt_artifact_id": 987,
        "receipt_artifact_digest": receipt_digest,
        "receipt_artifact_size": len(receipt_bytes),
        "receipt_artifact_created_at": receipt_created,
        "_receipt_archive_bytes": receipt_bytes,
        "head_branch": "main",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
        "run_created_at": parse_utc("2026-10-14T05:20:00Z"),
        "run_started_at": parse_utc("2026-10-14T05:25:00Z"),
        "job_id": 456,
        "job_name": QUOTE_CAPTURE_JOB_NAME,
        "job_run_attempt": 1,
        "job_head_sha": "c" * 40,
        "job_created_at": parse_utc("2026-10-14T05:29:00Z"),
        "job_started_at": parse_utc(started),
        "job_completed_at": parse_utc(completed),
    }


def _fully_verified_parent(
    archive, quote_time, completed="2026-10-13T15:01:00Z"
):
    return {
        "run_id": archive["run_id"],
        "run_head_sha": archive["head_sha"],
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "run_completed_at_utc": completed,
    }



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
    assert row["quote_row_created_at_utc"] == parse_utc(quote()["created_at"]).isoformat()
    assert row["quote_row_timestamp_order"] == "source_parent_completed < snapshot_time_utc < created_at < commence_time_utc"
    assert row["quote_row_sha256"] == forward_capture._quote_row_sha256(quote())
    assert len(row["quote_row_sha256"]) == 64
    assert row["source_parent_completed_at_utc"] == "2026-10-13T15:01:00+00:00"
    assert row["status"] == "SOURCE_BEFORE_QUOTE_V2_DIAGNOSTIC_ONLY"
    assert row["v2_preview"]["model_candidate_sha256"] == FROZEN_SHA
    assert row["v2_preview"]["market_1x2"] == pytest.approx(
        row["v2_preview"]["active_market_fallback_1x2"]
    )
    assert row["v2_preview"]["eligible_for_frozen_prospective_cohort"] is False



@pytest.mark.parametrize(
    ("bad_created_at", "error"),
    [
        (None, "missing created_at"),
        ("2026-10-14T06:00:00Z", "persisted at or before declared snapshot time"),
        ("2026-10-20T18:00:00Z", "persisted at or after kickoff"),
        ("2026-10-14T07:01:00Z", "persisted after capture clock"),
    ],
)
def test_original_forward_rejects_invalid_quote_row_persistence_order(bad_created_at, error):
    raw, metadata = make_source_archive()
    q = quote()
    if bad_created_at is None:
        q.pop("created_at")
    else:
        q["created_at"] = bad_created_at
    with pytest.raises(ValueError, match=error):
        prepare_forward_capture(
            [q], metadata, as_of_utc=NOW,
            load_archive=lambda _artifact_id: pytest.fail("invalid quote receipt must fail before archive read"),
            verify_parent_run=lambda *_args: pytest.fail("invalid quote receipt must fail before source verification"),
        )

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
    def get(url,headers,timeout, **kwargs):
        calls.append(url)
        return _stream_json_response(Response({"total_count": 2, "artifacts": [
            {"id": 123, "name": ARTIFACT_NAME,"expired":False,
             "workflow_run":{"head_branch":"main", "id":456,"head_sha":"a"*40},
             "digest":"sha256:"+"a"*64,
             "created_at":"2026-10-13T15:00:00Z"},
            {"id": 124,"name":ARTIFACT_NAME,"expired":False,
             "workflow_run":{"head_branch":"research-tampered", "id":457,"head_sha":"b"*40},
             "digest":"sha256:"+"b"*64,
             "created_at":"2026-10-13T14:00:00Z"},
        ]}), url=url)
    rows=discover_archives(token="test-token",get=get)
    assert [x["artifact_id"] for x in rows] == [123]
    assert len(calls) == 1

    def invalid(url,headers,timeout, **kwargs):
        return _stream_json_response(Response({"total_count": 1, "artifacts": [
            {"id": 125, "name": ARTIFACT_NAME,"expired":False,
             "workflow_run":{"head_branch":"main", "id":456,"head_sha":"a"*40},
             "digest":None, "created_at":"2026-10-13T15:00:00Z"},
        ]}), url=url)
    with pytest.raises(ValueError,match="missing GitHub source archive SHA256 digest"):
        discover_archives(token="test-token",get=invalid)


def test_exact_source_job_completion_and_frozen_source_blobs_are_required():
    _, artifacts = make_source_archive()
    meta = artifacts[0]
    quote_time = parse_utc("2026-10-14T06:00:00Z")

    class Response:
        def __init__(self, data):
            self.data = data

        def raise_for_status(self):
            pass

        def json(self):
            return self.data
    run = {
        "id": 456, "path": SOURCE_WORKFLOW_PATH,
        "name": forward_capture.SOURCE_CAPTURE_WORKFLOW_NAME,
        "head_branch": "main", "head_sha": "a" * 40,
        "status": "completed", "conclusion": "success",
        "event": "push", "run_attempt": 1,
        "created_at": "2026-10-13T14:40:00Z",
        "run_started_at": "2026-10-13T14:41:00Z",
        # Workflow finalization may be later; the job completion is authoritative.
        "updated_at": "2026-10-14T06:01:00Z",
    }
    job = {
        "id": 789, "name": forward_capture.SOURCE_CAPTURE_JOB_NAME,
        "workflow_name": forward_capture.SOURCE_CAPTURE_WORKFLOW_NAME,
        "run_id": 456, "run_attempt": 1,
        "head_branch": "main", "head_sha": "a" * 40,
        "status": "completed", "conclusion": "success",
        "created_at": "2026-10-13T14:41:30Z",
        "started_at": "2026-10-13T14:42:00Z",
        "completed_at": "2026-10-13T15:01:00Z",
    }
    workflow_blob = {
        "path": SOURCE_WORKFLOW_PATH, "type": "file",
        "sha": forward_capture.EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1,
    }
    script_blob = {
        "path": forward_capture.SOURCE_CAPTURE_SCRIPT_PATH, "type": "file",
        "sha": forward_capture.EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1,
    }
    run_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/456"
    jobs_url = run_url + "/jobs?per_page=100"
    workflow_url = (
        "https://api.github.com/repos/MaksimBlud/football-ai/contents/"
        + SOURCE_WORKFLOW_PATH + "?ref=" + "a" * 40
    )
    script_url = (
        "https://api.github.com/repos/MaksimBlud/football-ai/contents/"
        + forward_capture.SOURCE_CAPTURE_SCRIPT_PATH + "?ref=" + "a" * 40
    )
    hits = []

    def get(url, headers, timeout, **kwargs):
        hits.append(url)
        if url == run_url:
            data = run
        elif url == jobs_url:
            data = {"total_count": 1, "jobs": [job]}
        elif url == workflow_url:
            data = workflow_blob
        elif url == script_url:
            data = script_blob
        else:
            pytest.fail(f"unexpected GitHub metadata URL: {url}")
        return _stream_json_response(Response(data), url=url)

    result = verify_source_run(meta, quote_time=quote_time, token="test-token", get=get)
    assert hits == [run_url, jobs_url, workflow_url, script_url]
    assert result["workflow_path"] == SOURCE_WORKFLOW_PATH
    assert result["source_job_id"] == 789
    assert result["source_job_name"] == "free-diagnostic"
    assert result["source_workflow_blob_sha1"] == forward_capture.EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1
    assert result["source_capture_script_blob_sha1"] == forward_capture.EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1
    assert result["source_artifact_created_at_utc"] == "2026-10-13T15:00:00+00:00"
    assert result["source_job_completed_at_utc"] == "2026-10-13T15:01:00+00:00"
    assert result["run_completed_at_utc"] == "2026-10-13T15:01:00+00:00"

    def verify_with(run_data=run, job_data=None, workflow_data=workflow_blob,
                    script_data=script_blob, quote=quote_time, archive=meta):
        def bad_get(url, headers, timeout, **kwargs):
            if url == run_url:
                data = run_data
            elif url == jobs_url:
                data = {"total_count": 1, "jobs": [job]} if job_data is None else job_data
            elif url == workflow_url:
                data = workflow_data
            elif url == script_url:
                data = script_data
            else:
                pytest.fail(f"unexpected GitHub metadata URL: {url}")
            return _stream_json_response(Response(data), url=url)
        return verify_source_run(archive, quote_time=quote, token="test-token", get=bad_get)

    for altered in [
        {"path": ".github/workflows/other.yml"},
        {"name": "unrelated workflow"},
        {"head_sha": "b" * 40},
        {"conclusion": "failure"},
        {"status": "in_progress"},
        {"event": "workflow_run"},
    ]:
        with pytest.raises(ValueError, match="verified original V2 collector"):
            verify_with(run_data={**run, **altered})
    with pytest.raises(ValueError, match="job identity mismatch"):
        verify_with(run_data={**run, "run_attempt": 2})

    for altered in [
        {"name": "other-job"},
        {"workflow_name": "other workflow"},
        {"run_id": 999},
        {"run_attempt": 2},
        {"head_branch": "untrusted"},
        {"head_sha": "b" * 40},
    ]:
        with pytest.raises(ValueError, match="job identity mismatch"):
            verify_with(job_data={"total_count": 1, "jobs": [{**job, **altered}]})

    with pytest.raises(ValueError, match="job list is malformed or truncated"):
        verify_with(job_data={"total_count": 2, "jobs": [job]})
    with pytest.raises(ValueError, match="exactly one free-diagnostic job"):
        verify_with(job_data={"total_count": 2, "jobs": [job, job]})
    with pytest.raises(ValueError, match="lacks a successful free-diagnostic job"):
        verify_with(job_data={"total_count": 1, "jobs": [{**job, "conclusion": "failure"}]})
    with pytest.raises(ValueError, match="timestamps are not strictly ordered"):
        verify_with(job_data={"total_count": 1, "jobs": [{**job, "completed_at": "2026-10-13T14:41:00Z"}]})
    with pytest.raises(ValueError, match="not created inside its verified source job"):
        verify_with(archive={**meta, "created_at": parse_utc("2026-10-13T15:02:00Z")})
    with pytest.raises(ValueError, match="job was not successfully finished before quote"):
        verify_with(job_data={"total_count": 1, "jobs": [{**job, "completed_at": "2026-10-14T06:01:00Z"}]})
    with pytest.raises(ValueError, match="workflow YAML blob"):
        verify_with(workflow_data={**workflow_blob, "sha": "0" * 40})
    with pytest.raises(ValueError, match="capture script blob"):
        verify_with(script_data={**script_blob, "sha": "0" * 40})
    with pytest.raises(ValueError, match="quote time must be timezone-aware"):
        verify_with(quote=datetime(2026, 10, 14, 6, 0))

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
                          get=lambda url,headers,timeout, **kwargs:_stream_json_response(Response(), url=url))



def test_original_source_artifact_catalog_rejects_truncated_page_before_parent_lookup():
    class Response:
        def raise_for_status(self): pass
        def json(self):
            return {"total_count": 150, "artifacts": [{} for _ in range(50)]}

    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    calls = []

    def get(requested_url, headers, timeout, **kwargs):
        calls.append(requested_url)
        assert requested_url == url
        return _stream_json_response(Response(), url=requested_url)

    with pytest.raises(ValueError, match="pagination is incomplete or inconsistent"):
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
            {"id": i, "name": ARTIFACT_NAME, "expired": True}
            for i in range(1, 101)
        ]},
        second_url: {"total_count": 101, "artifacts": [
            {"id": 100, "name": ARTIFACT_NAME, "expired": False,
             "workflow_run": {"head_branch": "main", "id": 456, "head_sha": "a" * 40},
             "digest": "sha256:" + "a" * 64, "created_at": "2026-10-13T15:00:00Z"}
        ]},
    }
    calls = []

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        return _stream_json_response(Response(pages[url]), url=url)

    with pytest.raises(ValueError, match="duplicate GitHub artifact catalog id"):
        discover_archives(token="synthetic-token", get=get)
    assert calls == [first_url, second_url]


def test_artifact_catalog_validator_rejects_total_drift_and_overflow():
    first = [{"id": i} for i in range(100)]
    page, total, more = validate_artifact_catalog_page(
        {"total_count": 101, "artifacts": first},
        page=1, page_size=100, max_pages=3, expected_total=None,
        label="original V2 source artifact",
    )
    assert page == first and total == 101 and more is True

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

def _source_preflight_metadata():
    return {
        "artifact_id": 123,
        "run_id": 456,
        "head_sha": "a" * 40,
        "created_at": datetime(2026, 10, 13, 15, 0, tzinfo=timezone.utc),
        "sha256": "b" * 64,
    }


def _source_preflight_parent():
    return {
        "run_id": 456,
        "run_head_sha": "a" * 40,
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "run_completed_at_utc": "2026-10-13T15:01:00Z",
    }


def _source_preflight_proof():
    return {
        "source_archive_prequote_ready": 1,
        "github_digest_matched": True,
        "archived_csv_count": 10,
        "historical_match_rows": 3800,
        "original_candidate_sha256": FROZEN_SHA,
        "quotes_checked": 0,
        "eligible_for_frozen_prospective_cohort": False,
        "no_bet": True,
    }


def test_source_first_preflight_verifies_parent_and_exact_zip_before_quote_read(monkeypatch):
    events = []
    metadata = _source_preflight_metadata()
    parent = _source_preflight_parent()
    raw = b"synthetic-source-zip"

    def verify_parent(archive, at):
        events.append("verify_parent")
        assert archive == metadata
        assert at == NOW
        return parent

    def load_archive(artifact_id):
        events.append("load_archive")
        assert artifact_id == 123
        return raw

    def verify_zip(path, quotes, **kwargs):
        events.append("verify_zip")
        assert quotes == []
        assert kwargs["github_artifact_sha256"] == "b" * 64
        assert kwargs["as_of_utc"] == NOW
        return _source_preflight_proof()

    def fetch_quotes():
        events.append("read_quotes")
        return [quote()]

    def prepare(quotes, archives, **kwargs):
        events.append("prepare")
        assert len(quotes) == 1
        assert {k: v for k, v in quotes[0].items() if k != "_verified_quote_capture_run"} == quote()
        assert quotes[0]["_verified_quote_capture_run"]["job_id"] == 456
        assert len(archives) == 1
        assert archives[0]["verified_parent_completed_at_utc"] == parse_utc(parent["run_completed_at_utc"]).isoformat()
        assert kwargs["load_archive"](123) == raw
        assert kwargs["verify_parent_run"](
            archives[0], parse_utc("2026-10-14T06:00:00Z")
        ) == parent
        return {
            "mode": "RESTORED_ORIGINAL_V2_RESEARCH_ONLY_NO_BET",
            "quotes_seen": 1,
            "future_quotes_checked": 1,
            "v2_diagnostic_previews_captured": 0,
            "blocked_no_prior_source": 1,
            "eligible_for_frozen_prospective_cohort": False,
            "paid_provider_calls": 0,
            "supabase_writes": 0,
            "no_bet": True,
        }

    monkeypatch.setattr(forward_capture, "verify_archive", verify_zip)
    monkeypatch.setattr(forward_capture, "prepare_forward_capture", prepare)

    report = capture_forward_with_source_preflight(
        [metadata],
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run()],
        fetch_quotes=fetch_quotes,
        load_archive=load_archive,
        verify_parent_run=verify_parent,
        load_quote_receipt=lambda run: events.append("read_quote_receipt") or run["_receipt_archive_bytes"],
    )

    assert events == [
        "verify_parent", "load_archive", "verify_zip",
        "read_quote_receipt", "read_quotes", "prepare",
    ]
    assert report["source_preflight"]["verified"] is True
    assert report["source_preflight"]["quotes_read_after_source_preflight"] is True
    assert report["source_preflight"]["original_candidate_sha256"] == FROZEN_SHA
    assert report["quote_read_skipped"] is False
    assert report["no_bet"] is True


def test_source_first_preflight_without_archive_never_reads_quotes():
    reads = []
    with pytest.raises(RuntimeError, match="no original V2 source archive before quote read"):
        capture_forward_with_source_preflight(
            [],
            as_of_utc=NOW,
            fetch_quotes=lambda: reads.append("quote") or [],
            load_archive=lambda _: pytest.fail("no source archive may be downloaded"),
            verify_parent_run=lambda *_: pytest.fail("no parent may be checked"),
        )
    assert reads == []


def test_source_first_preflight_bad_digest_never_reads_quotes(monkeypatch):
    events = []
    metadata = _source_preflight_metadata()

    def bad_proof(*args, **kwargs):
        events.append("verify_zip")
        return {**_source_preflight_proof(), "github_digest_matched": False}

    monkeypatch.setattr(forward_capture, "verify_archive", bad_proof)
    with pytest.raises(ValueError, match="source archive preflight is incomplete"):
        capture_forward_with_source_preflight(
            [metadata],
            as_of_utc=NOW,
            fetch_quotes=lambda: events.append("read_quotes") or [],
            load_archive=lambda _: events.append("load_archive") or b"zip",
            verify_parent_run=lambda *_: _source_preflight_parent(),
        )
    assert events == ["load_archive", "verify_zip"]


def test_forward_access_defaults_to_denied_before_provider_or_private_storage_check(monkeypatch):
    monkeypatch.setattr(
        forward_capture, "require_v2_forward_access", _REAL_REQUIRE_V2_FORWARD_ACCESS
    )
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setattr(
        forward_capture,
        "require_v2_workflow_access",
        lambda: pytest.fail("provider/privacy preflight must not run while explicit hold is closed"),
    )
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true"):
        forward_capture.require_v2_forward_access()


def test_explicit_live_flag_still_requires_provider_and_private_storage_preflight(monkeypatch):
    monkeypatch.setattr(
        forward_capture, "require_v2_forward_access", _REAL_REQUIRE_V2_FORWARD_ACCESS
    )
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    def denied():
        raise PermissionError("provider or private storage clearance missing")

    monkeypatch.setattr(forward_capture, "require_v2_workflow_access", denied)
    with pytest.raises(PermissionError, match="provider or private storage clearance missing"):
        forward_capture.require_v2_forward_access()


def test_main_uses_source_first_helper_and_keeps_supabase_quote_reader_lazy(monkeypatch, tmp_path):
    events = []
    monkeypatch.setenv("GITHUB_REPOSITORY", forward_capture.REPOSITORY)
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-github-token")
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(tmp_path / "forward.json"),
        "--sources-output-dir", str(tmp_path / "sources"),
    ])
    monkeypatch.setitem(sys.modules, "database", SimpleNamespace(supabase=object()))
    monkeypatch.setattr(
        forward_capture,
        "require_v2_forward_access",
        lambda: events.append("rights_preflight") or {"status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        forward_capture,
        "discover_archives",
        lambda *, token: events.append("discover_source_metadata") or [],
    )
    monkeypatch.setattr(
        forward_capture,
        "discover_quote_capture_runs",
        lambda *, token: events.append("discover_quote_runs") or [quote_capture_run()],
    )
    monkeypatch.setattr(
        forward_capture,
        "fetch_saved_upcoming_serie_a_quotes",
        lambda client, *, now, _authorization=None: (
            events.append("read_saved_quotes")
            if _authorization is forward_capture._ORIGINAL_FORWARD_INTERNAL_AUTHORITY
            else pytest.fail("quote reader missing source-first capability")
        ) or [],
    )

    def fake_source_first(archives, **kwargs):
        assert archives == []
        assert kwargs["quote_capture_runs"] == [quote_capture_run()]
        events.append("source_first_helper")
        assert callable(kwargs["fetch_quotes"])
        quotes = kwargs["fetch_quotes"]()
        assert quotes == []
        return {
            "mode": "RESTORED_ORIGINAL_V2_RESEARCH_ONLY_NO_BET",
            "quotes_seen": 0,
            "future_quotes_checked": 0,
            "v2_diagnostic_previews_captured": 0,
            "blocked_no_prior_source": 0,
            "quote_capture_run_provenance_required": True,
            "quote_capture_runs_verified_after_source": 1,
            "quotes_read_from_supabase": 0,
            "quotes_blocked_without_verified_capture_run": 0,
            "eligible_for_frozen_prospective_cohort": False,
            "paid_provider_calls": 0,
            "supabase_writes": 0,
            "no_bet": True,
            "source_preflight": {"verified": True},
        }

    monkeypatch.setattr(forward_capture, "capture_forward_with_source_preflight", fake_source_first)
    forward_capture.main()

    assert events == [
        "rights_preflight",
        "discover_source_metadata",
        "discover_quote_runs",
        "source_first_helper",
        "read_saved_quotes",
    ]
    saved = json.loads((tmp_path / "forward.json").read_text(encoding="utf-8"))
    assert saved["source_preflight"]["verified"] is True


def test_main_default_deny_stops_before_source_metadata_or_supabase(monkeypatch, tmp_path):
    events = []
    monkeypatch.setattr(
        forward_capture, "require_v2_forward_access", _REAL_REQUIRE_V2_FORWARD_ACCESS
    )
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setenv("GITHUB_REPOSITORY", forward_capture.REPOSITORY)
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(tmp_path / "forward.json"),
        "--sources-output-dir", str(tmp_path / "sources"),
    ])
    monkeypatch.setattr(
        forward_capture,
        "discover_archives",
        lambda **_: events.append("discover") or pytest.fail("source metadata must not be read"),
    )
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true"):
        forward_capture.main()
    assert events == []


def test_forward_v2_blocks_quote_when_source_parent_finished_after_quote_before_zip_read():
    raw, metadata = make_source_archive()
    metadata[0]["verified_parent_completed_at_utc"] = "2026-10-14T06:01:00Z"
    downloads = []

    report = prepare_forward_capture(
        [quote("2026-10-14T06:00:00Z")],
        metadata,
        as_of_utc=NOW,
        load_archive=lambda _: downloads.append(True) or raw,
        verify_parent_run=lambda *_: pytest.fail(
            "a source parent completed after the quote must be blocked before archive load"
        ),
    )

    assert downloads == []
    assert report["v2_diagnostic_previews_captured"] == 0
    assert report["blocked_no_prior_source"] == 1
    assert report["rows"][0]["status"] == "NO_EARLIER_SOURCE_ARCHIVE"

def test_original_forward_unchecked_feature_helper_rejects_direct_call_before_side_effects(tmp_path):
    calls = []
    sources = tmp_path / "sources"
    with pytest.raises(PermissionError, match="unchecked original-forward helper is internal"):
        forward_capture._prepare_forward_capture_unchecked(
            [quote()], [], as_of_utc=NOW,
            load_archive=lambda *_args: calls.append("archive") or b"",
            verify_parent_run=lambda *_args: calls.append("parent"),
            write_archives_to=sources,
        )
    assert calls == []
    assert not sources.exists()


def test_original_forward_unchecked_pipeline_rejects_direct_call_before_callbacks(tmp_path):
    calls = []
    sources = tmp_path / "sources"
    with pytest.raises(PermissionError, match="unchecked original-forward helper is internal"):
        forward_capture._capture_forward_with_source_preflight_unchecked(
            [], as_of_utc=NOW,
            fetch_quotes=lambda: calls.append("quotes") or [],
            load_archive=lambda *_args: calls.append("archive") or b"",
            verify_parent_run=lambda *_args: calls.append("parent"),
            write_archives_to=sources,
        )
    assert calls == []
    assert not sources.exists()


def test_original_forward_cli_rejects_non_main_ref_before_any_live_access(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/research/untrusted")
    output = tmp_path / "output" / "forward.json"
    sources = tmp_path / "sources"
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(output),
        "--sources-output-dir", str(sources),
    ])
    calls = []

    def forbidden_live_access(*_args, **_kwargs):
        calls.append("live_access")
        raise AssertionError("non-main ref must be rejected before any live-access gate")

    monkeypatch.setattr(forward_capture, "require_v2_forward_access", forbidden_live_access)
    with pytest.raises(RuntimeError, match="must run from main"):
        forward_capture.main()
    assert calls == []
    assert not output.parent.exists()
    assert not sources.exists()



class _BoundedArtifactResponse:
    def __init__(self, status_code, url, *, headers=None, chunks=(), history=()):
        self.status_code = status_code
        self.url = url
        self.headers = {"Content-Type": "application/json"} if headers is None else headers
        self.history = history
        self.chunks = list(chunks)
        self.closed = False
        self.iterated = False
        self.content_accessed = False
        self.chunks_consumed = 0
        self.json_called = False

    @property
    def content(self):
        self.content_accessed = True
        raise AssertionError("bounded artifact transport must not read .content")

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        self.json_called = True
        raise AssertionError("redirected metadata must not be parsed")

    def iter_content(self, chunk_size):
        self.iterated = True
        assert chunk_size == 64 * 1024
        for chunk in self.chunks:
            self.chunks_consumed += 1
            yield chunk

    def close(self):
        self.closed = True


def test_original_forward_metadata_rejects_redirect_before_json(monkeypatch):
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _BoundedArtifactResponse(302, url)
    calls = []

    def fake_get(requested_url, **kwargs):
        calls.append((requested_url, kwargs))
        return response

    with pytest.raises(ValueError, match="exact HTTP 200 without redirects"):
        forward_capture._github_json(url, token="synthetic-token", get=fake_get)
    assert calls[0][0] == url
    assert calls[0][1]["allow_redirects"] is False
    assert response.json_called is False
    assert response.closed is True


def test_original_forward_artifact_download_streams_signed_url_without_github_headers():
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    archive = b"PK\\x03\\x04synthetic-original-v2-archive"
    api_response = _BoundedArtifactResponse(302, api_url, headers={"Location": signed_url})
    download_response = _BoundedArtifactResponse(
        200, signed_url, headers={"Content-Length": str(len(archive))},
        chunks=[archive[:7], archive[7:]],
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response if len(calls) == 1 else download_response

    assert forward_capture.get_archive(123, token="synthetic-token", get=fake_get) == archive
    assert len(calls) == 2
    assert calls[0][0] == api_url
    assert calls[0][1]["allow_redirects"] is False
    assert calls[0][1]["headers"]["Authorization"] == "Bearer synthetic-token"
    assert calls[1][0] == signed_url
    assert calls[1][1]["allow_redirects"] is False
    assert calls[1][1]["stream"] is True
    assert "headers" not in calls[1][1]
    assert api_response.closed is True
    assert download_response.iterated is True
    assert download_response.content_accessed is False
    assert download_response.closed is True


def test_original_forward_artifact_download_rejects_declared_oversize_before_streaming(monkeypatch):
    monkeypatch.setattr(forward_capture, "MAX_ZIP_BYTES", 16)
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    api_response = _BoundedArtifactResponse(302, api_url, headers={"Location": signed_url})
    download_response = _BoundedArtifactResponse(
        200, signed_url, headers={"Content-Length": "17"}, chunks=[b"x" * 17]
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response if len(calls) == 1 else download_response

    with pytest.raises(ValueError, match="oversized source archive"):
        forward_capture.get_archive(123, token="synthetic-token", get=fake_get)
    assert download_response.iterated is False
    assert download_response.closed is True
    assert api_response.closed is True


def test_original_forward_artifact_download_stops_chunked_overflow_and_closes(monkeypatch):
    monkeypatch.setattr(forward_capture, "MAX_ZIP_BYTES", 16)
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    api_response = _BoundedArtifactResponse(302, api_url, headers={"Location": signed_url})
    download_response = _BoundedArtifactResponse(
        200, signed_url, chunks=[b"a" * 8, b"b" * 9, b"c"]
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response if len(calls) == 1 else download_response

    with pytest.raises(ValueError, match="oversized source archive"):
        forward_capture.get_archive(123, token="synthetic-token", get=fake_get)
    assert download_response.chunks_consumed == 2
    assert download_response.closed is True
    assert api_response.closed is True


def test_original_forward_artifact_download_rejects_short_body_and_closes(monkeypatch):
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    api_response = _BoundedArtifactResponse(302, api_url, headers={"Location": signed_url})
    download_response = _BoundedArtifactResponse(
        200, signed_url, headers={"Content-Length": "10"}, chunks=[b"short"]
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response if len(calls) == 1 else download_response

    with pytest.raises(ValueError, match="Content-Length mismatch"):
        forward_capture.get_archive(123, token="synthetic-token", get=fake_get)
    assert download_response.closed is True
    assert api_response.closed is True


def test_original_forward_artifact_download_rejects_untrusted_signed_host():
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    api_response = _BoundedArtifactResponse(
        302, api_url,
        headers={"Location": "https://attacker.example/actions-results/container.zip?sig=x"},
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response

    with pytest.raises(ValueError, match="origin or URL shape is not allowed"):
        forward_capture.get_archive(123, token="synthetic-token", get=fake_get)
    assert len(calls) == 1
    assert api_response.closed is True


@pytest.mark.parametrize(
    ("location", "message"),
    [
        (
            "http://productionresultssa0.blob.core.windows.net/actions-results/archive.zip?sig=x",
            "origin or URL shape is not allowed",
        ),
        (
            "https://user:secret@productionresultssa0.blob.core.windows.net/actions-results/archive.zip?sig=x",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net:444/actions-results/archive.zip?sig=x",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net/actions-results/archive.zip?sig=x#fragment",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net/not-actions-results/archive.zip?sig=x",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net/actions-results/../archive.zip?sig=x",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net/actions-results/archive.zip",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net.evil.example/actions-results/archive.zip?sig=x",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net./actions-results/archive.zip?sig=x",
            "origin or URL shape is not allowed",
        ),
        (
            "https://productionresultssa0.blob.core.windows.net:not-a-port/actions-results/archive.zip?sig=x",
            "malformed",
        ),
    ],
)
def test_original_forward_artifact_redirect_rejects_untrusted_url_shapes(location, message):
    with pytest.raises(ValueError, match=message):
        forward_capture._validated_artifact_download_location(location)


@pytest.mark.parametrize("location", [None, "", 7, "x" * 4097])
def test_original_forward_artifact_redirect_rejects_missing_or_oversized_location(location):
    with pytest.raises(ValueError, match="missing or invalid"):
        forward_capture._validated_artifact_download_location(location)


def test_original_forward_artifact_redirect_accepts_only_expected_azure_origin_with_https_443():
    location = (
        "https://productionresultssa0.blob.core.windows.net:443/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    assert forward_capture._validated_artifact_download_location(location) == location


def test_original_forward_metadata_streams_bounded_json_without_using_response_json():
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    body = b'{"total_count":0,"artifacts":[]}'
    response = _BoundedArtifactResponse(
        200, url,
        headers={"Content-Length": str(len(body)), "Content-Type": "application/json"},
        chunks=[body[:9], body[9:]],
    )
    calls = []

    def fake_get(requested_url, **kwargs):
        calls.append((requested_url, kwargs))
        return response

    assert forward_capture._github_json(url, token="synthetic-token", get=fake_get) == {
        "total_count": 0, "artifacts": []
    }
    assert calls[0][0] == url
    assert calls[0][1]["stream"] is True
    assert calls[0][1]["allow_redirects"] is False
    assert calls[0][1]["headers"]["Accept-Encoding"] == "identity"
    assert response.iterated is True
    assert response.json_called is False
    assert response.content_accessed is False
    assert response.closed is True


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Content-Type": None},
        {"Content-Type": ""},
        {"Content-Type": "   "},
        {"Content-Type": "text/plain"},
    ],
)
def test_original_forward_metadata_requires_explicit_json_content_type_before_streaming(headers):
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _BoundedArtifactResponse(200, url, headers=headers, chunks=[b"{}"])
    with pytest.raises(ValueError, match="Content-Type is missing or malformed|not application/json"):
        forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
    assert response.iterated is False
    assert response.closed is True


def test_original_forward_metadata_requires_exact_status_url_and_redirect_history():
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    for field in ("status_code", "url", "history"):
        response = _BoundedArtifactResponse(200, url, chunks=[b"{}"])
        delattr(response, field)
        with pytest.raises(ValueError, match="exact HTTP 200 without redirects"):
            forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
        assert response.iterated is False
        assert response.closed is True

    for field, value in (("status_code", True), ("status_code", "200"), ("history", {}), ("history", [object()])):
        response = _BoundedArtifactResponse(200, url, chunks=[b"{}"])
        setattr(response, field, value)
        with pytest.raises(ValueError, match="exact HTTP 200 without redirects"):
            forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
        assert response.iterated is False
        assert response.closed is True


def test_original_forward_metadata_rejects_declared_oversize_before_streaming(monkeypatch):
    monkeypatch.setattr(forward_capture, "MAX_GITHUB_METADATA_BYTES", 16)
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _BoundedArtifactResponse(
        200, url, headers={"Content-Type": "application/json", "Content-Length": "17"}, chunks=[b"x" * 17]
    )
    with pytest.raises(ValueError, match="exceeds byte limit"):
        forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
    assert response.iterated is False
    assert response.closed is True


def test_original_forward_metadata_stops_actual_chunked_overflow_and_closes(monkeypatch):
    monkeypatch.setattr(forward_capture, "MAX_GITHUB_METADATA_BYTES", 16)
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _BoundedArtifactResponse(200, url, chunks=[b"x" * 16, b"y"])
    with pytest.raises(ValueError, match="exceeds byte limit"):
        forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
    assert response.iterated is True
    assert response.chunks_consumed == 2
    assert response.closed is True


def test_original_forward_metadata_rejects_content_length_mismatch_and_closes():
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _BoundedArtifactResponse(
        200, url, headers={"Content-Type": "application/json", "Content-Length": "10"}, chunks=[b"{}"]
    )
    with pytest.raises(ValueError, match="Content-Length mismatch"):
        forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
    assert response.closed is True


def test_original_forward_metadata_rejects_compressed_body_before_streaming():
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _BoundedArtifactResponse(
        200, url, headers={"Content-Type": "application/json", "Content-Encoding": "gzip"}, chunks=[b"{}"]
    )
    with pytest.raises(ValueError, match="content encoding is not identity"):
        forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
    assert response.iterated is False
    assert response.closed is True


def test_original_forward_metadata_rejects_invalid_json_and_closes():
    url = f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    body = b"not-json"
    response = _BoundedArtifactResponse(
        200, url, headers={"Content-Type": "application/json", "Content-Length": str(len(body))}, chunks=[body]
    )
    with pytest.raises(ValueError, match="not valid UTF-8 JSON"):
        forward_capture._github_json(url, token="synthetic-token", get=lambda *_args, **_kwargs: response)
    assert response.closed is True


def _quote_collector_api_responses(*, wrong_blob_path=None):
    run = {
        "id": 789,
        "run_attempt": 1,
        "name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "path": QUOTE_CAPTURE_WORKFLOW_PATH,
        "head_branch": "main",
        "head_sha": "c" * 40,
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
        "created_at": "2026-10-14T05:20:00Z",
        "run_started_at": "2026-10-14T05:25:00Z",
        "updated_at": "2026-10-14T07:30:00Z",
    }
    job = {
        "id": 456,
        "run_id": 789,
        "run_attempt": 1,
        "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "name": QUOTE_CAPTURE_JOB_NAME,
        "head_branch": "main",
        "head_sha": "c" * 40,
        "status": "completed",
        "conclusion": "success",
        "created_at": "2026-10-14T05:29:00Z",
        "started_at": "2026-10-14T05:30:00Z",
        "completed_at": "2026-10-14T06:45:00Z",
    }
    blobs = [
        {"path": path, "type": "file", "sha": expected_sha}
        for _label, path, expected_sha in QUOTE_CAPTURE_COMPONENTS
    ]
    if wrong_blob_path is not None:
        for blob in blobs:
            if blob["path"] == wrong_blob_path:
                blob["sha"] = "0" * 40
    receipt_artifact = {
        "id": 987,
        "name": QUOTE_RECEIPT_ARTIFACT_NAME,
        "size_in_bytes": 512,
        "digest": "sha256:" + "d" * 64,
        "expired": False,
        "created_at": "2026-10-14T06:40:00Z",
    }
    return [
        {"total_count": 1, "workflow_runs": [run]},
        {"total_count": 1, "jobs": [job]},
        *blobs,
        {"total_count": 1, "artifacts": [receipt_artifact]},
    ]


def test_discover_quote_capture_runs_uses_exact_successful_snapshot_job_and_script_blobs():
    responses = _quote_collector_api_responses()
    calls = []

    class Response:
        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        return _stream_json_response(Response(responses.pop(0)), url=url)

    rows = discover_quote_capture_runs(token="synthetic-token", get=get)
    assert len(rows) == 1
    row = rows[0]
    assert row["run_id"] == 789
    assert row["job_id"] == 456
    assert row["job_name"] == "snapshot"
    assert row["job_started_at"] == parse_utc("2026-10-14T05:30:00Z")
    assert row["job_completed_at"] == parse_utc("2026-10-14T06:45:00Z")
    assert row["workflow_blob_sha1"] == EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1
    assert row["wrapper_script_blob_sha1"] == EXPECTED_QUOTE_CAPTURE_WRAPPER_SCRIPT_BLOB_SHA1
    assert row["writer_script_blob_sha1"] == EXPECTED_QUOTE_CAPTURE_WRITER_SCRIPT_BLOB_SHA1
    assert row["component_blob_sha1"] == {
        label: expected_sha for label, _path, expected_sha in QUOTE_CAPTURE_COMPONENTS
    }
    assert row["receipt_artifact_id"] == 987
    assert row["receipt_artifact_digest"] == "sha256:" + "d" * 64
    assert row["receipt_artifact_created_at"] == parse_utc("2026-10-14T06:40:00Z")
    assert calls == [
        f"{forward_capture.GITHUB_API}/actions/workflows/{QUOTE_CAPTURE_WORKFLOW_FILE}/runs?per_page=100",
        f"{forward_capture.GITHUB_API}/actions/runs/789/jobs?per_page=100",
        *[
            f"{forward_capture.GITHUB_API}/contents/{component_path}?ref={'c' * 40}"
            for _label, component_path, _expected_sha in QUOTE_CAPTURE_COMPONENTS
        ],
        f"{forward_capture.GITHUB_API}/actions/runs/789/artifacts?per_page=100",
    ]



def test_discover_quote_capture_runs_skips_successful_legacy_run_without_receipt_artifact():
    responses = _quote_collector_api_responses()
    responses[-1] = {"total_count": 0, "artifacts": []}

    class Response:
        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    def get(url, headers, timeout, **kwargs):
        return _stream_json_response(Response(responses.pop(0)), url=url)

    assert discover_quote_capture_runs(token="synthetic-token", get=get) == []


def test_discover_quote_capture_runs_rejects_duplicate_or_bad_receipt_artifact_metadata():
    responses = _quote_collector_api_responses()
    responses[-1]["artifacts"].append(dict(responses[-1]["artifacts"][0]))
    responses[-1]["total_count"] = 2

    class Response:
        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    def get(url, headers, timeout, **kwargs):
        return _stream_json_response(Response(responses.pop(0)), url=url)

    with pytest.raises(ValueError, match="exactly one immutable receipt artifact"):
        discover_quote_capture_runs(token="synthetic-token", get=get)


def test_discover_quote_capture_runs_skips_default_denied_manual_job_without_blob_reads():
    responses = _quote_collector_api_responses()
    responses[1]["jobs"][0]["conclusion"] = "skipped"
    calls = []

    class Response:
        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        return _stream_json_response(Response(responses.pop(0)), url=url)

    assert discover_quote_capture_runs(token="synthetic-token", get=get) == []
    assert calls == [
        f"{forward_capture.GITHUB_API}/actions/workflows/{QUOTE_CAPTURE_WORKFLOW_FILE}/runs?per_page=100",
        f"{forward_capture.GITHUB_API}/actions/runs/789/jobs?per_page=100",
    ]


def test_discover_quote_capture_runs_rejects_truncated_run_catalog_before_job_lookup():
    responses = [{"total_count": 2, "workflow_runs": [{"id": 789}]}]
    calls = []

    class Response:
        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        return _stream_json_response(Response(responses.pop(0)), url=url)

    with pytest.raises(ValueError, match="run list is malformed or truncated"):
        discover_quote_capture_runs(token="synthetic-token", get=get)
    assert len(calls) == 1


@pytest.mark.parametrize(
    "wrong_path",
    [path for _label, path, _expected_sha in QUOTE_CAPTURE_COMPONENTS],
)
def test_discover_quote_capture_runs_skips_successful_run_with_unpinned_collector_revision(wrong_path):
    responses = _quote_collector_api_responses(wrong_blob_path=wrong_path)

    class Response:
        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    def get(url, headers, timeout, **kwargs):
        return _stream_json_response(Response(responses.pop(0)), url=url)

    # A successful historical main run using a different collector revision is
    # not admissible. It is skipped so it cannot hide a later exact pinned run.
    assert discover_quote_capture_runs(token="synthetic-token", get=get) == []


def test_source_first_binds_quote_row_to_verified_collector_job_and_sha():
    raw, metadata = make_source_archive()
    quote_row = quote()
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run()],
        fetch_quotes=lambda: [quote_row],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=lambda archive, quote_time: _fully_verified_parent(archive, quote_time),
    )
    row = report["rows"][0]
    expected_sha = forward_capture._quote_row_sha256(quote_row)
    assert report["quote_capture_run_provenance_required"] is True
    assert report["quote_capture_runs_verified_after_source"] == 1
    assert report["quotes_read_from_supabase"] == 1
    assert report["quotes_blocked_without_verified_capture_run"] == 0
    assert report["quote_read_skipped"] is False
    assert row["quote_row_sha256"] == expected_sha
    assert row["quote_capture_run_provenance"]["quote_row_sha256"] == expected_sha
    assert row["quote_capture_run_provenance"]["job_id"] == 456
    assert row["quote_row_timestamp_order"] == (
        "source_parent_completed < quote_job_started < snapshot_time_utc "
        "< created_at < receipt_artifact_created_at <= quote_job_completed; "
        "created_at < commence_time_utc"
    )
    assert row["quote_capture_run_provenance"]["receipt_artifact_id"] == 987
    assert row["quote_capture_run_provenance"]["receipt_row_sha256"] == expected_sha
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0



def test_source_first_blocks_saved_quote_mutated_after_collector_receipt():
    raw, metadata = make_source_archive()
    changed = quote()
    changed["home_odds"] = 1.91
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run()],
        fetch_quotes=lambda: [changed],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=_fully_verified_parent,
    )
    assert report["quotes_read_from_supabase"] == 1
    assert report["quotes_blocked_without_verified_capture_run"] == 1
    assert report["blocked_quote_rows"][0]["status"] == "QUOTE_ROW_NOT_MATCHED_TO_IMMUTABLE_RECEIPT"
    assert report["rows"] == []
    assert report["v2_diagnostic_previews_captured"] == 0


def test_source_first_skips_quote_read_when_collector_started_before_source_job_completed():
    raw, metadata = make_source_archive()
    calls = []

    def late_parent(archive, quote_time):
        calls.append("parent")
        return _fully_verified_parent(
            archive, quote_time, completed="2026-10-14T05:31:00Z"
        )

    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run(started="2026-10-14T05:30:00Z")],
        fetch_quotes=lambda: calls.append("quotes") or [quote()],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=late_parent,
    )
    assert report["quote_read_skipped"] is True
    assert report["quotes_read_from_supabase"] == 0
    assert report["quote_capture_runs_verified_after_source"] == 0
    assert calls == ["parent"]


def test_source_first_skips_saved_quote_read_when_no_pinned_collector_run_exists():
    raw, metadata = make_source_archive()
    calls = []
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[],
        fetch_quotes=lambda: calls.append("quotes") or [quote()],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=_fully_verified_parent,
    )
    assert report["quote_read_skipped"] is True
    assert report["quotes_read_from_supabase"] == 0
    assert report["v2_diagnostic_previews_captured"] == 0
    assert calls == []


def test_source_first_blocks_quote_outside_authenticated_collector_job_window():
    raw, metadata = make_source_archive()
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run(
            started="2026-10-14T06:01:00Z", receipt_rows=[quote("2026-10-14T06:30:00Z")]
        )],
        fetch_quotes=lambda: [quote()],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=_fully_verified_parent,
    )
    assert report["quotes_read_from_supabase"] == 1
    assert report["quotes_blocked_without_verified_capture_run"] == 1
    assert report["v2_diagnostic_previews_captured"] == 0
    assert report["blocked_quote_rows"][0]["status"] == "NO_VERIFIED_QUOTE_CAPTURE_RUN"
    assert report["rows"] == []


def test_source_first_uses_snapshot_job_completed_at_not_workflow_updated_at():
    raw, metadata = make_source_archive()
    late_quote = quote("2026-10-14T06:45:30Z")
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run(completed="2026-10-14T06:45:00Z")],
        fetch_quotes=lambda: [late_quote],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=_fully_verified_parent,
    )
    assert report["quotes_read_from_supabase"] == 1
    assert report["quotes_blocked_without_verified_capture_run"] == 1
    assert report["v2_diagnostic_previews_captured"] == 0
    assert report["blocked_quote_rows"][0]["status"] == "NO_VERIFIED_QUOTE_CAPTURE_RUN"


def test_source_first_rejects_unpinned_quote_workflow_before_archive_download_or_quote_read():
    raw, metadata = make_source_archive()
    run = quote_capture_run()
    run["workflow_blob_sha1"] = "0" * 40
    calls = []

    with pytest.raises(ValueError, match="quote capture workflow YAML blob"):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            quote_capture_runs=[run],
            fetch_quotes=lambda: calls.append("quotes") or [quote()],
            load_archive=lambda _artifact_id: calls.append("archive") or raw,
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent") or _fully_verified_parent(archive, quote_time)
            ),
        )
    assert calls == ["parent"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("away_team", "Roma"),
        ("commence_time_utc", "2026-10-21T18:00:00Z"),
    ],
)
def test_original_forward_rejects_conflicting_event_id_before_archive_io_or_output(
    field, value, tmp_path
):
    raw, metadata = make_source_archive()
    first = quote()
    conflicting = quote("2026-10-14T06:30:00Z")
    conflicting[field] = value
    calls = []
    output_dir = tmp_path / "must-not-be-created"

    with pytest.raises(ValueError, match="conflicting forward fixture identity for event_id"):
        prepare_forward_capture(
            [first, conflicting],
            metadata,
            as_of_utc=NOW,
            load_archive=lambda _artifact_id: calls.append("download") or raw,
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent") or fake_verified_parent_run(archive, quote_time)
            ),
            write_archives_to=output_dir,
        )
    assert calls == []
    assert not output_dir.exists()


def test_original_forward_rejects_identical_home_away_before_archive_io():
    raw, metadata = make_source_archive()
    item = quote()
    item["away_team"] = item["home_team"]
    calls = []
    with pytest.raises(ValueError, match="identical home/away team identities"):
        prepare_forward_capture(
            [item],
            metadata,
            as_of_utc=NOW,
            load_archive=lambda _artifact_id: calls.append("download") or raw,
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent") or fake_verified_parent_run(archive, quote_time)
            ),
        )
    assert calls == []


def test_original_forward_allows_multiple_snapshots_for_one_unchanged_fixture():
    raw, metadata = make_source_archive()
    first = quote()
    second = quote("2026-10-14T06:30:00Z")
    calls = []
    report = prepare_forward_capture(
        [first, second],
        metadata,
        as_of_utc=NOW,
        load_archive=lambda _artifact_id: calls.append("archive") or raw,
        verify_parent_run=lambda archive, quote_time: (
            calls.append("parent") or fake_verified_parent_run(archive, quote_time)
        ),
    )
    assert calls == ["parent", "archive"]
    assert report["quotes_seen"] == 2
    assert report["future_quotes_checked"] == 2
    assert report["v2_diagnostic_previews_captured"] == 2


@pytest.mark.parametrize("field", ["event_id", "home_team", "away_team"])
def test_original_forward_rejects_missing_fixture_identity_before_archive_io_or_output(
    field, tmp_path
):
    raw, metadata = make_source_archive()
    item = quote()
    item[field] = " "
    calls = []
    output_dir = tmp_path / "must-not-be-created"
    with pytest.raises(ValueError, match="forward quote fixture identity is incomplete"):
        prepare_forward_capture(
            [item],
            metadata,
            as_of_utc=NOW,
            load_archive=lambda _artifact_id: calls.append("download") or raw,
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent") or fake_verified_parent_run(archive, quote_time)
            ),
            write_archives_to=output_dir,
        )
    assert calls == []
    assert not output_dir.exists()


def test_original_forward_rejects_duplicate_exact_event_snapshot_before_archive_io_or_output(
    tmp_path
):
    raw, metadata = make_source_archive()
    item = quote()
    duplicate = dict(item)
    calls = []
    output_dir = tmp_path / "must-not-be-created"
    with pytest.raises(ValueError, match="duplicate saved quote observation"):
        prepare_forward_capture(
            [item, duplicate],
            metadata,
            as_of_utc=NOW,
            load_archive=lambda _artifact_id: calls.append("download") or raw,
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent") or fake_verified_parent_run(archive, quote_time)
            ),
            write_archives_to=output_dir,
        )
    assert calls == []
    assert not output_dir.exists()


def test_source_first_rejects_conflicting_event_id_after_quote_read_before_feature_construction(
    monkeypatch, tmp_path
):
    raw, metadata = make_source_archive()
    first = quote()
    conflicting = quote("2026-10-14T06:30:00Z")
    conflicting["away_team"] = "Roma"
    calls = []
    output_dir = tmp_path / "must-not-be-created"

    def verify_parent(archive, quote_time):
        calls.append("parent")
        return _fully_verified_parent(archive, quote_time)

    def load_archive(artifact_id):
        calls.append("archive")
        assert artifact_id == metadata[0]["artifact_id"]
        return raw

    def fetch_quotes():
        calls.append("quotes")
        return [first, conflicting]

    monkeypatch.setattr(
        forward_capture,
        "make_report",
        lambda *_args, **_kwargs: pytest.fail(
            "conflicting event identity must stop before feature construction"
        ),
    )
    with pytest.raises(ValueError, match="conflicting forward fixture identity for event_id"):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            quote_capture_runs=[quote_capture_run()],
            fetch_quotes=fetch_quotes,
            load_archive=load_archive,
            verify_parent_run=verify_parent,
            write_archives_to=output_dir,
        )
    assert calls == ["parent", "archive", "quotes"]
    assert not output_dir.exists()


def test_original_forward_cli_discovers_quote_capture_runs_before_source_preflight():
    from pathlib import Path

    source = (
        Path(__file__).resolve().parents[1] / "serie_a_v2_forward_capture.py"
    ).read_text(encoding="utf-8")
    main = source.split("def main()", 1)[1]
    assert main.index("discover_archives(token=token)") < main.index(
        "discover_quote_capture_runs(token=token)"
    )
    assert main.index("discover_quote_capture_runs(token=token)") < main.index(
        "capture_forward_with_source_preflight("
    )


def test_quote_capture_workflow_and_writer_script_blob_pins_match_exact_repository_bytes():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    for _label, relative_path, expected_sha in QUOTE_CAPTURE_COMPONENTS:
        data = (root / relative_path).read_bytes()
        actual_sha = hashlib.sha1(
            b"blob " + str(len(data)).encode() + b"\0" + data
        ).hexdigest()
        assert actual_sha == expected_sha, relative_path


def test_quote_capture_runtime_lock_is_part_of_collector_provenance_closure():
    assert (
        "runtime_lock",
        QUOTE_CAPTURE_RUNTIME_LOCK_PATH,
        EXPECTED_QUOTE_CAPTURE_RUNTIME_LOCK_BLOB_SHA1,
    ) in QUOTE_CAPTURE_COMPONENTS


def test_quote_capture_dependency_manifest_covers_all_local_imports():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    pinned = {relative_path for _label, relative_path, _sha in QUOTE_CAPTURE_COMPONENTS}
    workflow_path = root / QUOTE_CAPTURE_WORKFLOW_PATH
    workflow_text = workflow_path.read_text(encoding="utf-8")
    assert QUOTE_CAPTURE_RUNTIME_LOCK_PATH in pinned
    assert f"cache-dependency-path: {QUOTE_CAPTURE_RUNTIME_LOCK_PATH}" in workflow_text
    assert f"python -m pip install -r {QUOTE_CAPTURE_RUNTIME_LOCK_PATH}" in workflow_text
    for invoked_script in ("odds_api_budget_guard.py", QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH):
        assert invoked_script in pinned
        assert f"python {invoked_script}" in workflow_text

    pending = [
        QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH,
        QUOTE_CAPTURE_WRITER_SCRIPT_PATH,
        "odds_api_budget_guard.py",
    ]
    visited = set()
    while pending:
        relative_path = pending.pop()
        if relative_path in visited:
            continue
        visited.add(relative_path)
        tree = ast.parse((root / relative_path).read_text(encoding="utf-8"))
        imported_modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_modules.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                imported_modules.append(node.module)
        for module in imported_modules:
            candidate = root / (module.replace(".", "/") + ".py")
            if not candidate.is_file():
                continue
            dependency = candidate.relative_to(root).as_posix()
            assert dependency in pinned, f"unattested local quote-collector dependency: {dependency}"
            pending.append(dependency)


def test_quote_collector_snapshot_clock_is_recorded_after_provider_response():
    from pathlib import Path

    source = (
        Path(__file__).resolve().parents[1] / QUOTE_CAPTURE_WRITER_SCRIPT_PATH
    ).read_text(encoding="utf-8")
    main = source.split("def main()", 1)[1]
    assert main.index("get_h2h_odds(") < main.index("snapshot_time = datetime.now")
    assert main.index("snapshot_time = datetime.now") < main.index("save_supabase(")
