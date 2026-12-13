"""Original frozen V2 forward-only capture, using only synthetic pre-2026/27 scores."""
import hashlib
from io import BytesIO
import json
from datetime import datetime, timedelta, timezone
import zipfile
import sys
from pathlib import Path

import serie_a_v2_forward_capture as forward_capture
import market_anchor_v2_direct_access as v2_access
import market_anchor_v2_source_rights as inference_rights
import serie_a_v2_live_diagnostic_report as diagnostic
import pytest

from serie_a_v2_frozen_shadow_preview import parse_utc
from serie_a_v2_artifact_catalog import validate_artifact_catalog_page

from serie_a_v2_live_diagnostic_report import _source_codes, PUBLIC_BASE
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_forward_capture import (
    ARTIFACT_NAME, ARCHIVE_REPORT, SOURCE_DIR,
    QUOTE_CAPTURE_WORKFLOW_FILE, QUOTE_CAPTURE_WORKFLOW_PATH, QUOTE_CAPTURE_WORKFLOW_NAME,
    QUOTE_CAPTURE_JOB_NAME, EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1, _quote_row_sha256,
    capture_forward_with_source_preflight, discover_archives,
    discover_quote_capture_runs, prepare_forward_capture, verify_source_run, SOURCE_WORKFLOW_PATH,
    EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1, SOURCE_CAPTURE_SCRIPT_PATH,
    EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1,
    get_archive, require_private_repository,
)

NOW = datetime(2026, 10, 14, 7, 0, tzinfo=timezone.utc)
AFTER_CAPTURE = datetime(2026, 10, 14, 6, 0, tzinfo=timezone.utc)

_REAL_SOURCE_CAPTURE_RIGHTS = v2_access.require_v2_source_capture_access
_REAL_INFERENCE_RIGHTS = inference_rights.require_personal_research_inference_scope


@pytest.fixture(autouse=True)
def _synthetic_original_forward_rights(monkeypatch):
    """Keep legacy numerical tests offline; dedicated tests exercise real deny gates."""
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-token")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(
        v2_access, "require_v2_source_capture_access",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        inference_rights, "require_personal_research_inference_scope",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        forward_capture, "require_private_repository",
        lambda *, token, get=None: {"repository": "MaksimBlud/football-ai", "private": True},
    )
    monkeypatch.setattr(
        diagnostic, "require_v2_inference_access",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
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


def quote_capture_run(
    *, started="2026-10-14T05:30:00Z",
    completed="2026-10-14T06:45:00Z",
):
    return {
        "run_id": 789,
        "run_attempt": 1,
        "head_sha": "c" * 40,
        "workflow_path": QUOTE_CAPTURE_WORKFLOW_PATH,
        "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "workflow_blob_sha1": EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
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
    assert row["quote_row_created_at_utc"] == quote()["created_at"]
    assert row["source_artifact_sha256"] == metadata[0]["sha256"]
    assert row["status"] == "SOURCE_BEFORE_QUOTE_V2_DIAGNOSTIC_ONLY"
    assert row["v2_preview"]["model_candidate_sha256"] == FROZEN_SHA
    assert row["v2_preview"]["market_1x2"] == pytest.approx(
        row["v2_preview"]["active_market_fallback_1x2"]
    )
    assert row["v2_preview"]["eligible_for_frozen_prospective_cohort"] is False


@pytest.mark.parametrize(
    ("created_at", "message"),
    [
        (None, "missing created_at"),
        ("2026-10-14T05:59:59Z", "persisted at or before declared snapshot time"),
        ("2026-10-14T06:00:00Z", "persisted at or before declared snapshot time"),
        ("2026-10-14T07:00:01Z", "persisted after capture clock"),
        ("2026-10-20T18:00:00Z", "persisted at or after kickoff"),
    ],
)
def test_forward_capture_rejects_invalid_quote_persistence_before_archive_io(created_at, message):
    _, metadata = make_source_archive()
    q = quote()
    if created_at is None:
        del q["created_at"]
    else:
        q["created_at"] = created_at
    calls = []
    with pytest.raises(ValueError, match=message):
        prepare_forward_capture(
            [q], metadata, as_of_utc=NOW,
            load_archive=lambda _artifact_id: calls.append("archive") or b"",
            verify_parent_run=lambda *_args: calls.append("parent"),
        )
    assert calls == []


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


@pytest.mark.parametrize(
    ("status_code", "response_url", "history"),
    [
        (302, f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1", ()),
        (200, "https://attacker.example/forged-github-metadata", (object(),)),
        (200, f"{forward_capture.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1", (object(),)),
    ],
)
def test_github_source_metadata_rejects_redirects_and_noncanonical_responses(
    monkeypatch, status_code, response_url, history
):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        def __init__(self):
            self.status_code = status_code
            self.url = response_url
            self.history = history

        def raise_for_status(self):
            pass

        def json(self):
            raise AssertionError("redirected or noncanonical metadata must not be parsed")

    calls = []

    def redirect_get(url, headers, timeout, **kwargs):
        calls.append((url, kwargs))
        return Response()

    with pytest.raises(ValueError, match="exact HTTP 200 without redirects"):
        discover_archives(token="synthetic-token", get=redirect_get)

    assert len(calls) == 1
    assert calls[0][1] == {"allow_redirects": False}


def test_github_source_catalog_requires_main_sha_and_does_not_trust_missing_digest(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    class Response:
        def __init__(self, data):
            self.data=data
        def raise_for_status(self): pass
        def json(self): return self.data
    calls=[]
    def get(url,headers,timeout, **kwargs):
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

    def invalid(url,headers,timeout, **kwargs):
        return Response({"total_count": 1, "artifacts": [
            {"id": 125, "name": ARTIFACT_NAME,"expired":False,
             "workflow_run":{"head_branch":"main", "id":456,"head_sha":"a"*40},
             "digest":None, "created_at":"2026-10-13T15:00:00Z"},
        ]})
    with pytest.raises(ValueError,match="missing GitHub source archive SHA256 digest"):
        discover_archives(token="test-token",get=invalid)


def test_successful_exact_source_workflow_and_prequote_completion_required(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    _, artifacts = make_source_archive()
    meta = artifacts[0]

    class Response:
        def __init__(self, data):
            self.data = data
        def raise_for_status(self):
            pass
        def json(self):
            return self.data

    valid_run = {
        "id": 456, "path": SOURCE_WORKFLOW_PATH,
        "name": "Serie A V2 Free Real-Quote Diagnostic",
        "head_branch": "main", "head_sha": "a" * 40,
        "status": "completed", "conclusion": "success",
        "event": "push", "run_attempt": 1,
        "created_at": "2026-10-13T14:40:00Z",
        "run_started_at": "2026-10-13T14:40:01Z",
        # A later workflow update must not replace the exact job boundary.
        "updated_at": "2026-10-14T06:01:00Z",
    }
    valid_job = {
        "id": 789, "name": "free-diagnostic",
        "workflow_name": "Serie A V2 Free Real-Quote Diagnostic",
        "run_id": 456, "run_attempt": 1,
        "head_branch": "main", "head_sha": "a" * 40,
        "status": "completed", "conclusion": "success",
        "created_at": "2026-10-13T14:40:02Z",
        "started_at": "2026-10-13T14:40:05Z",
        "completed_at": "2026-10-13T15:00:00Z",
    }
    valid_workflow_blob = {
        "path": SOURCE_WORKFLOW_PATH,
        "type": "file",
        "sha": EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1,
    }
    workflow_blob_url = (
        "https://api.github.com/repos/MaksimBlud/football-ai/contents/"
        + SOURCE_WORKFLOW_PATH + "?ref=" + "a" * 40
    )
    valid_script_blob = {
        "path": SOURCE_CAPTURE_SCRIPT_PATH,
        "type": "file",
        "sha": EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1,
    }
    script_blob_url = (
        "https://api.github.com/repos/MaksimBlud/football-ai/contents/"
        + SOURCE_CAPTURE_SCRIPT_PATH + "?ref=" + "a" * 40
    )
    hits = []

    def get(url, headers, timeout, **kwargs):
        hits.append(url)
        if url.endswith("/actions/runs/456"):
            return Response(valid_run)
        if url.endswith("/actions/runs/456/jobs?per_page=100"):
            return Response({"total_count": 1, "jobs": [valid_job]})
        if url == workflow_blob_url:
            return Response(valid_workflow_blob)
        if url == script_blob_url:
            return Response(valid_script_blob)
        raise AssertionError("unexpected GitHub URL: " + url)

    result = verify_source_run(
        meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
        token="test-token", get=get,
    )
    assert hits == [
        "https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/456",
        "https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/456/jobs?per_page=100",
        workflow_blob_url,
        script_blob_url,
    ]
    assert result["workflow_path"] == SOURCE_WORKFLOW_PATH
    assert result["source_workflow_blob_sha1"] == EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1
    assert result["source_capture_script_path"] == SOURCE_CAPTURE_SCRIPT_PATH
    assert result["source_capture_script_blob_sha1"] == EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1
    assert result["workflow_name"] == "Serie A V2 Free Real-Quote Diagnostic"
    assert result["source_job_id"] == 789
    assert result["source_job_name"] == "free-diagnostic"
    assert result["source_job_completed_at_utc"] == "2026-10-13T15:00:00+00:00"
    assert result["run_completed_at_utc"] == result["source_job_completed_at_utc"]

    for altered, expected in [
        ({"path": ".github/workflows/other.yml"}, "verified original V2 collector"),
        ({"head_sha": "b" * 40}, "verified original V2 collector"),
        ({"conclusion": "failure"}, "verified original V2 collector"),
        ({"status": "in_progress"}, "verified original V2 collector"),
        ({"event": "workflow_run"}, "verified original V2 collector"),
        ({"run_attempt": 0}, "invalid attempt"),
    ]:
        def bad_run_get(url, headers, timeout, **kwargs):
            if url.endswith("/actions/runs/456"):
                return Response({**valid_run, **altered})
            return Response({"total_count": 1, "jobs": [valid_job]})
        with pytest.raises(ValueError, match=expected):
            verify_source_run(
                meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
                token="test-token", get=bad_run_get,
            )

    for altered, expected in [
        ({"name": "other-job"}, "job identity mismatch"),
        ({"workflow_name": "Other Workflow"}, "job identity mismatch"),
        ({"run_id": 999}, "job identity mismatch"),
        ({"run_attempt": 2}, "job identity mismatch"),
        ({"head_branch": "research"}, "job identity mismatch"),
        ({"head_sha": "b" * 40}, "job identity mismatch"),
        ({"status": "in_progress"}, "lacks a successful"),
        ({"conclusion": "failure"}, "lacks a successful"),
        ({"id": 0}, "invalid id"),
        ({"completed_at": "2026-10-14T06:00:00Z"}, "finished before quote"),
    ]:
        def bad_job_get(url, headers, timeout, **kwargs):
            if url.endswith("/actions/runs/456"):
                return Response(valid_run)
            return Response({"total_count": 1, "jobs": [{**valid_job, **altered}]})
        with pytest.raises(ValueError, match=expected):
            verify_source_run(
                meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
                token="test-token", get=bad_job_get,
            )

    for altered in [
        {"path": ".github/workflows/other.yml"},
        {"type": "dir"},
        {"sha": "0" * 40},
    ]:
        def bad_workflow_get(url, headers, timeout, **kwargs):
            if url.endswith("/actions/runs/456"):
                return Response(valid_run)
            if url.endswith("/actions/runs/456/jobs?per_page=100"):
                return Response({"total_count": 1, "jobs": [valid_job]})
            if url == workflow_blob_url:
                return Response({**valid_workflow_blob, **altered})
            if url == script_blob_url:
                return Response(valid_script_blob)
            raise AssertionError("unexpected GitHub URL: " + url)
        with pytest.raises(ValueError, match="source workflow YAML blob"):
            verify_source_run(
                meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
                token="test-token", get=bad_workflow_get,
            )

    for altered in [
        {"path": "other_source.py"},
        {"type": "dir"},
        {"sha": "0" * 40},
    ]:
        def bad_script_get(url, headers, timeout, **kwargs):
            if url.endswith("/actions/runs/456"):
                return Response(valid_run)
            if url.endswith("/actions/runs/456/jobs?per_page=100"):
                return Response({"total_count": 1, "jobs": [valid_job]})
            if url == workflow_blob_url:
                return Response(valid_workflow_blob)
            return Response({**valid_script_blob, **altered})
        with pytest.raises(ValueError, match="source capture script blob"):
            verify_source_run(
                meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
                token="test-token", get=bad_script_get,
            )

    def truncated_jobs_get(url, headers, timeout, **kwargs):
        if url.endswith("/actions/runs/456"):
            return Response(valid_run)
        return Response({"total_count": 2, "jobs": [valid_job]})
    with pytest.raises(ValueError, match="malformed or truncated"):
        verify_source_run(
            meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
            token="test-token", get=truncated_jobs_get,
        )

    def duplicate_jobs_get(url, headers, timeout, **kwargs):
        if url.endswith("/actions/runs/456"):
            return Response(valid_run)
        return Response({"total_count": 2, "jobs": [valid_job, valid_job]})
    with pytest.raises(ValueError, match="exactly one"):
        verify_source_run(
            meta, quote_time=parse_utc("2026-10-14T06:00:00Z"),
            token="test-token", get=duplicate_jobs_get,
        )

    late_artifact = {**meta, "created_at": parse_utc("2026-10-13T15:00:01Z")}
    with pytest.raises(ValueError, match="not created inside"):
        verify_source_run(
            late_artifact, quote_time=parse_utc("2026-10-14T06:00:00Z"),
            token="test-token", get=get,
        )

    artifact_at_job_start = {**meta, "created_at": parse_utc("2026-10-13T14:40:05Z")}
    with pytest.raises(ValueError, match="not created inside"):
        verify_source_run(
            artifact_at_job_start, quote_time=parse_utc("2026-10-14T06:00:00Z"),
            token="test-token", get=get,
        )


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


def test_catalog_rejects_missing_parent_run_identity_even_with_valid_digest(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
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
                          get=lambda url,headers,timeout, **kwargs:Response())


def _fully_verified_parent(archive, quote_time, completed="2026-10-13T15:01:00Z"):
    return {
        "run_id": archive["run_id"],
        "run_head_sha": archive["head_sha"],
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "run_completed_at_utc": completed,
    }


def test_original_forward_live_access_defaults_to_denied_before_any_callback(monkeypatch):
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    calls = []
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true"):
        capture_forward_with_source_preflight(
            [],
            as_of_utc=NOW,
            quote_capture_runs=[quote_capture_run()],
            fetch_quotes=lambda: calls.append("quotes") or [quote()],
            load_archive=lambda _artifact_id: calls.append("archive"),
            verify_parent_run=lambda *_args: calls.append("parent"),
        )
    assert calls == []


def test_original_forward_verifies_parent_and_zip_sha_before_saved_quote_reader(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    events = []

    def verify_parent(archive, quote_time):
        events.append("parent")
        return _fully_verified_parent(archive, quote_time)

    def load_archive(artifact_id):
        events.append("archive")
        assert artifact_id == metadata[0]["artifact_id"]
        return raw

    def fetch_quotes():
        events.append("quotes")
        return [quote()]

    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run()],
        fetch_quotes=fetch_quotes,
        load_archive=load_archive,
        verify_parent_run=verify_parent,
    )

    assert events == ["parent", "archive", "quotes"]
    assert report["source_preflight"]["verified"] is True
    assert report["source_preflight"]["source_artifact_sha256"] == metadata[0]["sha256"]
    assert report["source_preflight"]["original_candidate_sha256"] == FROZEN_SHA
    assert report["source_preflight"]["quotes_read_after_source_preflight"] is True
    quote_provenance = report["rows"][0]["quote_capture_run_provenance"]
    assert quote_provenance["job_id"] == 456
    assert quote_provenance["job_completed_at_utc"] == "2026-10-14T06:45:00+00:00"
    assert quote_provenance["quote_row_sha256"] == _quote_row_sha256(quote())
    assert report["v2_diagnostic_previews_captured"] == 1
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["no_bet"] is True
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0


def test_original_forward_does_not_read_quotes_when_source_parent_is_invalid(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    calls = []

    def reject_parent(_archive, _quote_time):
        calls.append("parent")
        raise ValueError("source artifact parent run is not the verified original V2 collector")

    with pytest.raises(ValueError, match="verified original V2 collector"):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            quote_capture_runs=[quote_capture_run()],
            fetch_quotes=lambda: calls.append("quotes") or [quote()],
            load_archive=lambda _artifact_id: calls.append("archive") or raw,
            verify_parent_run=reject_parent,
        )
    assert calls == ["parent"]


def test_original_forward_does_not_read_quotes_when_source_zip_sha_fails(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    calls = []

    with pytest.raises(ValueError, match="archive digest mismatch"):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            quote_capture_runs=[quote_capture_run()],
            fetch_quotes=lambda: calls.append("quotes") or [quote()],
            load_archive=lambda _artifact_id: calls.append("archive") or raw + b"tampered",
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent") or _fully_verified_parent(archive, quote_time)
            ),
        )
    assert calls == ["parent", "archive"]


def test_original_forward_blocks_quote_when_parent_completed_after_quote(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    parent = _fully_verified_parent(
        metadata[0], NOW, completed="2026-10-14T06:30:00Z"
    )
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run()],
        fetch_quotes=lambda: [quote("2026-10-14T06:00:00Z")],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=lambda _archive, _quote_time: parent,
    )
    assert report["source_preflight"]["verified"] is True
    assert report["quote_read_skipped"] is True
    assert report["quotes_read_from_supabase"] == 0
    assert report["quotes_seen"] == 0
    assert report["v2_diagnostic_previews_captured"] == 0
    assert report["rows"] == []


def test_original_forward_does_not_fallback_to_older_archive_when_newest_sha_is_invalid(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    older = metadata[0]
    newer = {
        **older,
        "artifact_id": 124,
        "created_at": NOW - timedelta(minutes=1),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    calls = []

    def verify_parent(archive, quote_time):
        calls.append(("parent", archive["artifact_id"]))
        return _fully_verified_parent(archive, quote_time)

    def load_archive(artifact_id):
        calls.append(("archive", artifact_id))
        return raw + b"tampered" if artifact_id == 124 else raw

    with pytest.raises(ValueError, match="archive digest mismatch"):
        capture_forward_with_source_preflight(
            [older, newer],
            as_of_utc=NOW,
            quote_capture_runs=[quote_capture_run()],
            fetch_quotes=lambda: calls.append(("quotes", None)) or [quote()],
            load_archive=load_archive,
            verify_parent_run=verify_parent,
        )

    # The newest source is authoritative for this attempt. Its failed digest
    # must stop the pipeline rather than silently falling back to older bytes.
    assert calls == [("parent", 124), ("archive", 124)]



def test_original_forward_cli_default_denies_before_archive_discovery_or_database_import(
    monkeypatch, tmp_path
):
    """Exercise main(), not only its helper: a default-deny CLI must touch no live boundary."""
    import builtins
    import sys
    import types
    import serie_a_v2_forward_capture as forward_module

    events = []
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-token")
    monkeypatch.setattr(
        forward_module,
        "discover_archives",
        lambda **_kwargs: events.append("archive_discovery") or [],
    )
    monkeypatch.setitem(sys.modules, "database", types.SimpleNamespace(supabase=object()))

    real_import = builtins.__import__

    def tracked_import(name, *args, **kwargs):
        if name == "database":
            events.append("database_import")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", tracked_import)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "serie_a_v2_forward_capture.py",
            "--output", str(tmp_path / "report.json"),
            "--sources-output-dir", str(tmp_path / "sources"),
        ],
    )

    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true"):
        forward_module.main()

    assert events == []
    assert not (tmp_path / "report.json").exists()


def test_original_forward_cli_verifies_parent_and_zip_before_lazy_database_import(
    monkeypatch, tmp_path
):
    """Pin the real CLI wiring: source provenance and ZIP SHA precede DB import and quote read."""
    import builtins
    import sys
    import types
    import serie_a_v2_forward_capture as forward_module

    class FrozenNow(datetime):
        @classmethod
        def now(cls, tz=None):
            assert tz is timezone.utc
            return cls(2026, 10, 14, 7, 0, tzinfo=timezone.utc)

    raw, metadata = make_source_archive()
    metadata[0]["created_at"] = FrozenNow(2026, 10, 13, 15, 0, tzinfo=timezone.utc)
    events = []
    fake_supabase = object()

    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-token")
    monkeypatch.setattr(forward_module, "datetime", FrozenNow)

    def allow_private_repository(*, token):
        events.append("private_repository_check")
        assert token == "synthetic-token"
        return {"repository": "MaksimBlud/football-ai", "private": True}

    monkeypatch.setattr(forward_module, "require_private_repository", allow_private_repository)

    def discover_archives(*, token):
        events.append("archive_discovery")
        assert token == "synthetic-token"
        return metadata

    def verify_parent(archive, *, quote_time, token):
        events.append("parent_verification")
        assert archive["artifact_id"] == 123
        assert token == "synthetic-token"
        assert quote_time == FrozenNow(2026, 10, 14, 7, 0, tzinfo=timezone.utc)
        return {
            "run_id": archive["run_id"],
            "run_head_sha": archive["head_sha"],
            "workflow_path": SOURCE_WORKFLOW_PATH,
            "run_completed_at_utc": "2026-10-13T15:01:00Z",
        }

    def download_archive(artifact_id, *, token):
        events.append("archive_download_and_sha_input")
        assert artifact_id == 123
        assert token == "synthetic-token"
        return raw

    def read_quotes(client, *, now, _authorization=None):
        events.append("saved_quote_reader")
        assert client is fake_supabase
        assert now == FrozenNow(2026, 10, 14, 7, 0, tzinfo=timezone.utc)
        assert _authorization is forward_module._ORIGINAL_FORWARD_INTERNAL_AUTHORITY
        return [quote()]

    monkeypatch.setattr(forward_module, "discover_archives", discover_archives)

    def discover_quote_runs(*, token):
        events.append("quote_run_discovery")
        assert token == "synthetic-token"
        return [quote_capture_run()]

    monkeypatch.setattr(forward_module, "discover_quote_capture_runs", discover_quote_runs)
    monkeypatch.setattr(forward_module, "verify_source_run", verify_parent)
    monkeypatch.setattr(forward_module, "get_archive", download_archive)
    monkeypatch.setattr(forward_module, "fetch_saved_upcoming_serie_a_quotes", read_quotes)
    monkeypatch.setitem(sys.modules, "database", types.SimpleNamespace(supabase=fake_supabase))

    real_import = builtins.__import__

    def tracked_import(name, *args, **kwargs):
        if name == "database":
            events.append("database_import")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", tracked_import)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "serie_a_v2_forward_capture.py",
            "--output", str(tmp_path / "report.json"),
            "--sources-output-dir", str(tmp_path / "sources"),
        ],
    )

    forward_module.main()

    assert events == [
        "private_repository_check",
        "archive_discovery",
        "quote_run_discovery",
        "parent_verification",
        "archive_download_and_sha_input",
        "database_import",
        "saved_quote_reader",
    ]
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["source_preflight"]["verified"] is True
    assert report["source_preflight"]["source_artifact_sha256"] == metadata[0]["sha256"]
    assert report["quotes_seen"] == 1
    assert report["v2_diagnostic_previews_captured"] == 1
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["no_bet"] is True
    assert report["paid_provider_calls"] == 0
    assert report["supabase_writes"] == 0


def test_original_forward_cli_invalid_archive_sha_blocks_database_import_and_quote_read(
    monkeypatch, tmp_path
):
    """Exercise main(): a bad source ZIP digest must stop before DB import or quotes."""
    import builtins
    import sys
    import serie_a_v2_forward_capture as forward_module

    class FrozenNow(datetime):
        @classmethod
        def now(cls, tz=None):
            assert tz is timezone.utc
            return cls(2026, 10, 14, 7, 0, tzinfo=timezone.utc)

    raw, metadata = make_source_archive()
    metadata[0]["created_at"] = FrozenNow(2026, 10, 13, 15, 0, tzinfo=timezone.utc)
    events = []

    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-token")
    monkeypatch.setattr(forward_module, "datetime", FrozenNow)

    def allow_private_repository(*, token):
        events.append("private_repository_check")
        assert token == "synthetic-token"
        return {"repository": "MaksimBlud/football-ai", "private": True}

    monkeypatch.setattr(forward_module, "require_private_repository", allow_private_repository)

    def discover_archives(*, token):
        events.append("archive_discovery")
        assert token == "synthetic-token"
        return metadata

    def verify_parent(archive, quote_time, token):
        events.append("parent_verification")
        assert token == "synthetic-token"
        return _fully_verified_parent(
            archive, quote_time, completed="2026-10-13T15:01:00Z"
        )

    def tampered_archive(artifact_id, *, token):
        events.append("archive_download_and_sha_input")
        assert artifact_id == metadata[0]["artifact_id"]
        assert token == "synthetic-token"
        return raw + b"tampered"

    def forbidden_quote_read(*_args, **_kwargs):
        raise AssertionError("invalid source ZIP SHA must block saved quote access")

    monkeypatch.setattr(forward_module, "discover_archives", discover_archives)

    def discover_quote_runs(*, token):
        events.append("quote_run_discovery")
        assert token == "synthetic-token"
        return [quote_capture_run()]

    monkeypatch.setattr(forward_module, "discover_quote_capture_runs", discover_quote_runs)
    monkeypatch.setattr(forward_module, "verify_source_run", verify_parent)
    monkeypatch.setattr(forward_module, "get_archive", tampered_archive)
    monkeypatch.setattr(
        forward_module, "fetch_saved_upcoming_serie_a_quotes", forbidden_quote_read
    )

    real_import = builtins.__import__

    def tracked_import(name, *args, **kwargs):
        if name == "database":
            events.append("database_import")
            raise AssertionError("invalid source ZIP SHA must block database import")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", tracked_import)
    output = tmp_path / "report.json"
    sources = tmp_path / "sources"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "serie_a_v2_forward_capture.py",
            "--output",
            str(output),
            "--sources-output-dir",
            str(sources),
        ],
    )

    with pytest.raises(ValueError, match="archive digest mismatch"):
        forward_module.main()

    assert events == [
        "private_repository_check",
        "archive_discovery",
        "quote_run_discovery",
        "parent_verification",
        "archive_download_and_sha_input",
    ]
    assert not output.exists()
    assert not sources.exists()


class _FakeArtifactResponse:
    def __init__(self, status_code, url, *, headers=None, content=b"", history=(), chunks=None):
        self.status_code = status_code
        self.url = url
        self.headers = headers or {}
        self._content = content
        self._chunks = list(chunks) if chunks is not None else None
        self.history = list(history)
        self.closed = False
        self.content_accessed = False
        self.iterated = False
        self.chunks_consumed = 0

    @property
    def content(self):
        self.content_accessed = True
        return self._content

    def iter_content(self, chunk_size):
        self.iterated = True
        if self._chunks is not None:
            for chunk in self._chunks:
                self.chunks_consumed += 1
                yield chunk
            return
        for start in range(0, len(self._content), chunk_size):
            self.chunks_consumed += 1
            yield self._content[start:start + chunk_size]

    def close(self):
        self.closed = True

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

class _FakeRepositoryResponse:
    def __init__(self, url, *, private=True, full_name="MaksimBlud/football-ai"):
        self.url = url
        self.status_code = 200
        self.data = {"full_name": full_name, "private": private}

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


REPOSITORY_API_URL = "https://api.github.com/repos/MaksimBlud/football-ai"

def _with_private_repository(fake_get, *, private=True, full_name="MaksimBlud/football-ai"):
    def get(url, **kwargs):
        if url == REPOSITORY_API_URL:
            assert kwargs.get("allow_redirects") is False
            return _FakeRepositoryResponse(url, private=private, full_name=full_name)
        return fake_get(url, **kwargs)
    return get

def test_get_archive_requires_private_repository_before_source_zip_download(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []

    def public_repository_get(url, **kwargs):
        calls.append((url, kwargs))
        if url == REPOSITORY_API_URL:
            return _FakeRepositoryResponse(url, private=False)
        raise AssertionError("source ZIP must not be requested for a public repository")

    monkeypatch.setattr(forward_capture, "require_private_repository", require_private_repository)
    with pytest.raises(PermissionError, match="requires the exact GitHub repository to be private"):
        get_archive(123, token="synthetic-token", get=public_repository_get)

    assert len(calls) == 1
    assert calls[0][0] == REPOSITORY_API_URL
    assert calls[0][1]["allow_redirects"] is False

def test_get_archive_fetches_signed_storage_url_without_forwarding_github_token(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    archive_bytes = bytes.fromhex("504b0304") + b"synthetic-zip"
    calls = []
    api_response = _FakeArtifactResponse(
        302, api_url, headers={"Location": signed_url}
    )
    download_response = _FakeArtifactResponse(
        200, signed_url, headers={"Content-Length": str(len(archive_bytes))},
        content=archive_bytes,
    )

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response if len(calls) == 1 else download_response

    assert get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get)) == archive_bytes
    assert len(calls) == 2
    assert calls[0][0] == api_url
    assert calls[0][1]["allow_redirects"] is False
    assert calls[0][1]["headers"]["Authorization"] == "Bearer synthetic-token"
    assert api_response.closed is True
    assert calls[1][0] == signed_url
    assert calls[1][1]["allow_redirects"] is False
    assert calls[1][1]["stream"] is True
    assert "headers" not in calls[1][1]
    assert download_response.iterated is True
    assert download_response.content_accessed is False
    assert download_response.closed is True


@pytest.mark.parametrize(
    "location",
    [
        "http://productionresultssa0.blob.core.windows.net/actions-results/a.zip?sig=x",
        "https://evil.example/actions-results/a.zip?sig=x",
        "https://productionresults.evil.blob.core.windows.net/actions-results/a.zip?sig=x",
        "https://productionresultssa0.blob.core.windows.net/other/a.zip?sig=x",
        "https://user@productionresultssa0.blob.core.windows.net/actions-results/a.zip?sig=x",
        "https://productionresultssa0.blob.core.windows.net:444/actions-results/a.zip?sig=x",
        "https://productionresultssa0.blob.core.windows.net/actions-results/a.zip",
        "https://productionresultssa0.blob.core.windows.net/actions-results/../a.zip?sig=x",
    ],
)

def test_get_archive_rejects_untrusted_or_malformed_redirect_without_following(
    monkeypatch, location
):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return _FakeArtifactResponse(302, api_url, headers={"Location": location})

    with pytest.raises(ValueError, match="redirect"):
        get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get))
    assert len(calls) == 1
    assert calls[0][1]["allow_redirects"] is False

def test_get_archive_rejects_missing_location_before_storage_request(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return _FakeArtifactResponse(302, api_url)

    with pytest.raises(ValueError, match="Location"):
        get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get))
    assert calls == [api_url]

def test_get_archive_rejects_api_200_instead_of_documented_redirect(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return _FakeArtifactResponse(200, api_url, content=b"not-a-redirect")

    with pytest.raises(ValueError, match="HTTP 302"):
        get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get))
    assert calls == [api_url]

def test_get_archive_rejects_second_redirect_without_following_or_token(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        if len(calls) == 1:
            return _FakeArtifactResponse(302, api_url, headers={"Location": signed_url})
        return _FakeArtifactResponse(
            302, signed_url, headers={"Location": "https://evil.example/next"}
        )

    with pytest.raises(ValueError, match="HTTP 200"):
        get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get))
    assert len(calls) == 2
    assert "headers" not in calls[1][1]
    assert calls[1][1]["allow_redirects"] is False

def test_private_repository_guard_accepts_only_exact_private_repository(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    url_value = "https://api.github.com/repos/MaksimBlud/football-ai"
    calls = []

    class Response:
        status_code = 200
        def __init__(self, data):
            self.url = url_value
            self.data = data
        def json(self):
            return self.data

    def get(requested_url, headers, timeout, allow_redirects):
        calls.append((requested_url, headers, timeout, allow_redirects))
        assert headers["Authorization"] == "Bearer test-token"
        return Response({"full_name": "MaksimBlud/football-ai", "private": True})

    assert require_private_repository(token="test-token", get=get) == {
        "repository": "MaksimBlud/football-ai", "private": True
    }
    assert len(calls) == 1
    assert calls[0][0] == url_value
    assert calls[0][3] is False

def test_private_repository_guard_rejects_public_repository_before_source_access(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    url_value = "https://api.github.com/repos/MaksimBlud/football-ai"

    class Response:
        status_code = 200
        url = url_value
        def json(self):
            return {"full_name": "MaksimBlud/football-ai", "private": False}

    with pytest.raises(PermissionError, match="requires the exact GitHub repository to be private"):
        require_private_repository(
            token="test-token",
            get=lambda requested_url, headers, timeout, allow_redirects: Response(),
        )

def test_private_repository_guard_rejects_wrong_repository_identity(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    url_value = "https://api.github.com/repos/MaksimBlud/football-ai"

    class Response:
        status_code = 200
        url = url_value
        def json(self):
            return {"full_name": "attacker/other-repo", "private": True}

    with pytest.raises(ValueError, match="identity mismatch"):
        require_private_repository(
            token="test-token",
            get=lambda requested_url, headers, timeout, allow_redirects: Response(),
        )

def test_private_repository_guard_rejects_redirect_without_parsing_body(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    url_value = "https://api.github.com/repos/MaksimBlud/football-ai"

    class Response:
        status_code = 302
        url = url_value
        def json(self):
            raise AssertionError("redirect body must not be parsed")

    with pytest.raises(ValueError, match="HTTP 302"):
        require_private_repository(
            token="test-token",
            get=lambda requested_url, headers, timeout, allow_redirects: Response(),
        )

def test_private_repository_guard_rejects_unexpected_final_url(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        status_code = 200
        url = "https://evil.example/repos/MaksimBlud/football-ai"
        def json(self):
            raise AssertionError("unexpected response URL must be rejected before parsing")

    with pytest.raises(ValueError, match="response URL"):
        require_private_repository(
            token="test-token",
            get=lambda requested_url, headers, timeout, allow_redirects: Response(),
        )

def test_original_forward_cli_checks_private_repository_before_archive_discovery(monkeypatch, tmp_path):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    output = tmp_path / "output" / "forward.json"
    sources = tmp_path / "sources"
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(output),
        "--sources-output-dir", str(sources),
    ])
    calls = []

    def reject_public_repository(*, token):
        calls.append(("privacy", token))
        raise PermissionError("repository is public")

    def forbidden_discovery(*, token):
        calls.append(("archives", token))
        raise AssertionError("archive discovery must not run for a public repository")

    monkeypatch.setattr(forward_capture, "require_private_repository", reject_public_repository)
    monkeypatch.setattr(forward_capture, "discover_archives", forbidden_discovery)

    with pytest.raises(PermissionError, match="repository is public"):
        forward_capture.main()

    assert calls == [("privacy", "test-token")]
    assert not output.parent.exists()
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

    monkeypatch.setattr(
        forward_capture, "require_v2_live_access", forbidden_live_access
    )
    with pytest.raises(RuntimeError, match="must run from main"):
        forward_capture.main()

    assert calls == []
    assert not output.parent.exists()
    assert not sources.exists()


def test_original_forward_cli_keeps_live_access_gate_before_private_metadata(monkeypatch, tmp_path):
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    output = tmp_path / "output" / "forward.json"
    sources = tmp_path / "sources"
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(output),
        "--sources-output-dir", str(sources),
    ])
    calls = []

    def forbidden(*_args, **_kwargs):
        calls.append("called")
        raise AssertionError("no metadata or archive access before live-access approval")

    monkeypatch.setattr(forward_capture, "require_private_repository", forbidden)
    monkeypatch.setattr(forward_capture, "discover_archives", forbidden)

    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true"):
        forward_capture.main()

    assert calls == []
    assert not output.parent.exists()
    assert not sources.exists()



def test_discover_quote_capture_runs_uses_exact_successful_snapshot_job_window(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    valid = {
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
        # Deliberately later than the job completion. It is not used as proof.
        "updated_at": "2026-10-14T07:30:00Z",
    }
    ignored = [
        {**valid, "id": 790, "event": "schedule"},
        {**valid, "id": 791, "head_branch": "research/untrusted"},
        {**valid, "id": 792, "conclusion": "failure"},
    ]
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
    workflow_blob = {
        "path": QUOTE_CAPTURE_WORKFLOW_PATH,
        "type": "file",
        "sha": EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
    }
    responses = [
        {"total_count": len(ignored) + 1, "workflow_runs": [*ignored, valid]},
        {"total_count": 1, "jobs": [job]},
        workflow_blob,
    ]
    calls = []

    class Response:
        def __init__(self, data):
            self.data = data
        def raise_for_status(self): pass
        def json(self): return self.data

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        return Response(responses.pop(0))

    rows = discover_quote_capture_runs(token="test-token", get=get)
    assert calls == [
        "https://api.github.com/repos/MaksimBlud/football-ai/actions/workflows/"
        + QUOTE_CAPTURE_WORKFLOW_FILE + "/runs?per_page=100",
        "https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/789/jobs?per_page=100",
        "https://api.github.com/repos/MaksimBlud/football-ai/contents/"
        + QUOTE_CAPTURE_WORKFLOW_PATH + "?ref=" + "c" * 40,
    ]
    assert len(rows) == 1
    assert rows[0]["run_id"] == 789
    assert rows[0]["job_id"] == 456
    assert rows[0]["job_name"] == "snapshot"
    assert rows[0]["job_started_at"] == parse_utc("2026-10-14T05:30:00Z")
    assert rows[0]["job_completed_at"] == parse_utc("2026-10-14T06:45:00Z")
    assert rows[0]["workflow_blob_sha1"] == EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1


@pytest.mark.parametrize(
    "catalog",
    [
        {"workflow_runs": []},
        {"total_count": 2, "workflow_runs": [{"id": 789}]},
        {"total_count": 0, "workflow_runs": [{"id": 789}]},
    ],
)
def test_discover_quote_capture_runs_rejects_incomplete_run_catalog_before_job_lookup(monkeypatch, catalog):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []

    class Response:
        def raise_for_status(self):
            pass
        def json(self):
            return catalog

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        return Response()

    with pytest.raises(ValueError, match="run list is malformed or truncated"):
        discover_quote_capture_runs(token="test-token", get=get)

    assert len(calls) == 1
    assert calls[0].endswith("/actions/workflows/" + QUOTE_CAPTURE_WORKFLOW_FILE + "/runs?per_page=100")


@pytest.mark.parametrize("change", ["run_id", "run_attempt", "head_sha", "name", "conclusion"])
def test_discover_quote_capture_runs_rejects_mismatched_snapshot_job(monkeypatch, change):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    valid = {
        "id": 789, "run_attempt": 1, "name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "path": QUOTE_CAPTURE_WORKFLOW_PATH, "head_branch": "main",
        "head_sha": "c" * 40, "event": "workflow_dispatch",
        "status": "completed", "conclusion": "success",
        "created_at": "2026-10-14T05:20:00Z",
        "run_started_at": "2026-10-14T05:25:00Z",
    }
    job = {
        "id": 456, "run_id": 789, "run_attempt": 1,
        "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "name": QUOTE_CAPTURE_JOB_NAME, "head_branch": "main",
        "head_sha": "c" * 40, "status": "completed", "conclusion": "success",
        "created_at": "2026-10-14T05:29:00Z",
        "started_at": "2026-10-14T05:30:00Z",
        "completed_at": "2026-10-14T06:45:00Z",
    }
    job_changes = {
        "run_id": {"run_id": 790},
        "run_attempt": {"run_attempt": 2},
        "head_sha": {"head_sha": "d" * 40},
        "name": {"name": "other-job"},
        "conclusion": {"conclusion": "failure"},
    }
    job.update(job_changes[change])
    responses = [{"total_count": 1, "workflow_runs": [valid]}, {"total_count": 1, "jobs": [job]}]

    class Response:
        def __init__(self, data): self.data = data
        def raise_for_status(self): pass
        def json(self): return self.data

    def get(*_args, **_kwargs):
        return Response(responses.pop(0))

    with pytest.raises(ValueError, match="snapshot job"):
        discover_quote_capture_runs(token="test-token", get=get)


def test_discover_quote_capture_runs_rejects_truncated_job_pagination(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    valid = {
        "id": 789, "run_attempt": 1, "name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "path": QUOTE_CAPTURE_WORKFLOW_PATH, "head_branch": "main",
        "head_sha": "c" * 40, "event": "workflow_dispatch",
        "status": "completed", "conclusion": "success",
        "created_at": "2026-10-14T05:20:00Z",
        "run_started_at": "2026-10-14T05:25:00Z",
    }
    job = {
        "id": 456, "run_id": 789, "run_attempt": 1,
        "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "name": QUOTE_CAPTURE_JOB_NAME, "head_branch": "main",
        "head_sha": "c" * 40, "status": "completed", "conclusion": "success",
        "created_at": "2026-10-14T05:29:00Z",
        "started_at": "2026-10-14T05:30:00Z",
        "completed_at": "2026-10-14T06:45:00Z",
    }
    responses = [{"total_count": 1, "workflow_runs": [valid]}, {"total_count": 2, "jobs": [job]}]

    class Response:
        def __init__(self, data): self.data = data
        def raise_for_status(self): pass
        def json(self): return self.data

    def get(*_args, **_kwargs):
        return Response(responses.pop(0))

    with pytest.raises(ValueError, match="truncated"):
        discover_quote_capture_runs(token="test-token", get=get)


def test_quote_row_sha256_is_canonical_and_content_sensitive():
    row = quote()
    digest = _quote_row_sha256(row)
    assert len(digest) == 64
    assert _quote_row_sha256(dict(reversed(list(row.items())))) == digest
    changed = {**row, "home_odds": 1.91}
    assert _quote_row_sha256(changed) != digest
    with pytest.raises(ValueError, match="canonical JSON"):
        _quote_row_sha256({**row, "invalid": float("nan")})



def test_original_forward_blocks_quote_outside_authenticated_collector_run(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    run = quote_capture_run(started="2026-10-14T06:01:00Z")
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[run],
        fetch_quotes=lambda: [quote("2026-10-14T06:00:00Z")],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=lambda archive, quote_time: _fully_verified_parent(archive, quote_time),
    )
    assert report["quotes_read_from_supabase"] == 1
    assert report["quotes_blocked_without_verified_capture_run"] == 1
    assert report["v2_diagnostic_previews_captured"] == 0
    assert report["blocked_quote_rows"][0]["status"] == "NO_VERIFIED_QUOTE_CAPTURE_RUN"
    assert report["rows"] == []


def test_original_forward_uses_job_completed_at_not_later_workflow_updated_at(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    run = quote_capture_run(completed="2026-10-14T06:45:00Z")
    # The quote is after the collector job completed but before the later
    # workflow updated_at that the old implementation treated as completion.
    late_quote = quote("2026-10-14T06:45:30Z")
    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[run],
        fetch_quotes=lambda: [late_quote],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=lambda archive, quote_time: _fully_verified_parent(archive, quote_time),
    )
    assert report["quotes_read_from_supabase"] == 1
    assert report["quotes_blocked_without_verified_capture_run"] == 1
    assert report["v2_diagnostic_previews_captured"] == 0
    assert report["blocked_quote_rows"][0]["status"] == "NO_VERIFIED_QUOTE_CAPTURE_RUN"
    assert report["rows"] == []


def test_original_forward_requires_source_parent_completion_before_quote_run_start(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    raw, metadata = make_source_archive()
    calls = []

    def late_parent(archive, quote_time):
        calls.append(("parent", quote_time))
        return _fully_verified_parent(
            archive, quote_time, completed="2026-10-14T05:31:00Z"
        )

    report = capture_forward_with_source_preflight(
        metadata,
        as_of_utc=NOW,
        quote_capture_runs=[quote_capture_run(started="2026-10-14T05:30:00Z")],
        fetch_quotes=lambda: calls.append(("quotes", None)) or [quote()],
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=late_parent,
    )
    assert report["quote_read_skipped"] is True
    assert report["quotes_read_from_supabase"] == 0
    assert calls == [("parent", NOW)]


def test_serie_a_quote_snapshot_clock_is_recorded_after_provider_response():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "save_serie_a_odds_snapshot.py").read_text(encoding="utf-8")
    main = source.split("def main()", 1)[1]
    assert main.index("get_h2h_odds(") < main.index("snapshot_time = datetime.now")
    assert main.index("snapshot_time = datetime.now") < main.index("save_supabase(")


def test_original_forward_cli_discovers_quote_capture_runs_before_source_preflight():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "serie_a_v2_forward_capture.py").read_text(encoding="utf-8")
    main = source.split("def main()", 1)[1]
    assert main.index("discover_archives(token=token)") < main.index("discover_quote_capture_runs(token=token)")
    assert main.index("discover_quote_capture_runs(token=token)") < main.index("_capture_forward_with_source_preflight_unchecked(")
    assert "quote_capture_runs=quote_capture_runs" in main


def test_original_source_workflow_blob_pin_matches_exact_repository_bytes():
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / SOURCE_WORKFLOW_PATH
    data = path.read_bytes()
    actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    assert EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1 == actual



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

    with pytest.raises(
        ValueError, match="conflicting forward fixture identity for event_id"
    ):
        prepare_forward_capture(
            [first, conflicting],
            metadata,
            as_of_utc=NOW,
            load_archive=lambda _artifact_id: calls.append("download") or raw,
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent")
                or fake_verified_parent_run(archive, quote_time)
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
                calls.append("parent")
                or fake_verified_parent_run(archive, quote_time)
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
            calls.append("parent")
            or fake_verified_parent_run(archive, quote_time)
        ),
    )

    assert calls == ["parent", "archive"]
    assert report["quotes_seen"] == 2
    assert report["future_quotes_checked"] == 2
    assert report["v2_diagnostic_previews_captured"] == 2
    assert {row["event_id"] for row in report["rows"]} == {first["event_id"]}


def test_source_first_rejects_conflicting_event_id_after_quote_read_before_quote_processing(
    monkeypatch, tmp_path
):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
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

    with pytest.raises(
        ValueError, match="conflicting forward fixture identity for event_id"
    ):
        capture_forward_with_source_preflight(
            metadata,
            as_of_utc=NOW,
            quote_capture_runs=[quote_capture_run()],
            fetch_quotes=fetch_quotes,
            load_archive=load_archive,
            verify_parent_run=verify_parent,
            write_archives_to=output_dir,
        )

    # The source artifact is deliberately preflighted before quote reading.
    # The invalid quote batch must not proceed to per-quote processing/output.
    assert calls == ["parent", "archive", "quotes"]
    assert not output_dir.exists()



@pytest.mark.parametrize("field", ["event_id", "home_team", "away_team"])
def test_original_forward_rejects_missing_fixture_identity_before_archive_io_or_output(
    field, tmp_path
):
    raw, metadata = make_source_archive()
    item = quote()
    item[field] = " "
    calls = []
    output_dir = tmp_path / "must-not-be-created"

    with pytest.raises(
        ValueError, match="forward quote fixture identity is incomplete"
    ):
        prepare_forward_capture(
            [item],
            metadata,
            as_of_utc=NOW,
            load_archive=lambda _artifact_id: calls.append("download") or raw,
            verify_parent_run=lambda archive, quote_time: (
                calls.append("parent")
                or fake_verified_parent_run(archive, quote_time)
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
                calls.append("parent")
                or fake_verified_parent_run(archive, quote_time)
            ),
            write_archives_to=output_dir,
        )

    assert calls == []
    assert not output_dir.exists()


@pytest.mark.parametrize(
    "altered",
    [
        {"path": ".github/workflows/other.yml"},
        {"type": "dir"},
        {"sha": "0" * 40},
    ],
)
def test_discover_quote_capture_runs_rejects_quote_workflow_blob_mismatch(monkeypatch, altered):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    valid = {
        "id": 789, "run_attempt": 1, "name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "path": QUOTE_CAPTURE_WORKFLOW_PATH, "head_branch": "main",
        "head_sha": "c" * 40, "event": "workflow_dispatch",
        "status": "completed", "conclusion": "success",
        "created_at": "2026-10-14T05:20:00Z",
        "run_started_at": "2026-10-14T05:25:00Z",
    }
    job = {
        "id": 456, "run_id": 789, "run_attempt": 1,
        "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME, "name": QUOTE_CAPTURE_JOB_NAME,
        "head_branch": "main", "head_sha": "c" * 40,
        "status": "completed", "conclusion": "success",
        "created_at": "2026-10-14T05:29:00Z",
        "started_at": "2026-10-14T05:30:00Z",
        "completed_at": "2026-10-14T06:45:00Z",
    }
    blob = {
        "path": QUOTE_CAPTURE_WORKFLOW_PATH,
        "type": "file",
        "sha": EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
        **altered,
    }
    responses = [
        {"total_count": 1, "workflow_runs": [valid]},
        {"total_count": 1, "jobs": [job]},
        blob,
    ]
    class Response:
        def __init__(self, data): self.data = data
        def raise_for_status(self): pass
        def json(self): return self.data
    def get(_url, headers, timeout, **kwargs): return Response(responses.pop(0))
    with pytest.raises(ValueError, match="quote capture workflow YAML blob"):
        discover_quote_capture_runs(token="test-token", get=get)


def test_original_forward_rejects_unpinned_quote_workflow_before_saved_quote_read(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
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


def test_quote_capture_workflow_blob_pin_matches_exact_repository_bytes():
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / QUOTE_CAPTURE_WORKFLOW_PATH
    data = path.read_bytes()
    actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    assert EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1 == actual


def test_original_forward_metadata_helper_blocks_on_real_provider_hold_before_private_or_http(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []
    def forbidden_private(*, token, get=None):
        calls.append("private")
        raise AssertionError("private metadata must not be queried before provider rights")
    def forbidden_http(*args, **kwargs):
        calls.append("http")
        raise AssertionError("GitHub metadata HTTP must not run while provider rights are held")
    monkeypatch.setattr(forward_capture, "require_private_repository", forbidden_private)
    monkeypatch.setattr(v2_access, "require_v2_source_capture_access", _REAL_SOURCE_CAPTURE_RIGHTS)
    monkeypatch.setattr(inference_rights, "require_personal_research_inference_scope", _REAL_INFERENCE_RIGHTS)
    with pytest.raises(PermissionError, match="automated source capture is not permitted"):
        forward_capture._github_json(
            "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts",
            token="synthetic-token", get=forbidden_http,
        )
    assert calls == []


def test_original_forward_rights_gate_requires_separate_inference_scope_after_source_capture(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []
    monkeypatch.setattr(v2_access, "require_v2_source_capture_access", lambda: calls.append("source") or {"scope_status": "SYNTHETIC"})
    def deny_inference():
        calls.append("inference")
        raise PermissionError("frozen inference scope unresolved")
    monkeypatch.setattr(inference_rights, "require_personal_research_inference_scope", deny_inference)
    with pytest.raises(PermissionError, match="frozen inference scope unresolved"):
        forward_capture.require_original_forward_rights()
    assert calls == ["source", "inference"]


def test_original_forward_callback_entrypoint_blocks_before_any_callback_when_rights_are_denied(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []
    private_calls = []
    monkeypatch.setattr(forward_capture, "require_original_forward_rights", lambda: (_ for _ in ()).throw(PermissionError("provider rights denied")))
    monkeypatch.setattr(forward_capture, "require_private_repository", lambda **kwargs: private_calls.append("private"))
    with pytest.raises(PermissionError, match="provider rights denied"):
        capture_forward_with_source_preflight(
            [], as_of_utc=NOW,
            fetch_quotes=lambda: calls.append("quotes"),
            load_archive=lambda _id: calls.append("archive"),
            verify_parent_run=lambda *_args: calls.append("parent"),
        )
    assert calls == []
    assert private_calls == []


def test_original_forward_feature_helper_blocks_before_archive_callback_or_output_creation(monkeypatch, tmp_path):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []
    private_calls = []
    output = tmp_path / "source-bytes"
    monkeypatch.setattr(forward_capture, "require_original_forward_rights", lambda: (_ for _ in ()).throw(PermissionError("provider rights denied")))
    monkeypatch.setattr(forward_capture, "require_private_repository", lambda **kwargs: private_calls.append("private"))
    with pytest.raises(PermissionError, match="provider rights denied"):
        prepare_forward_capture(
            [], [], as_of_utc=NOW,
            load_archive=lambda _id: calls.append("archive"),
            verify_parent_run=lambda *_args: calls.append("parent"),
            write_archives_to=output,
        )
    assert calls == []
    assert private_calls == []
    assert not output.exists()


def test_original_forward_archive_helper_blocks_before_private_metadata_or_download_when_rights_are_denied(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []
    monkeypatch.setattr(forward_capture, "require_original_forward_rights", lambda: calls.append("rights") or (_ for _ in ()).throw(PermissionError("provider rights denied")))
    monkeypatch.setattr(forward_capture, "require_private_repository", lambda **kwargs: calls.append("private"))
    def forbidden_http(*args, **kwargs):
        calls.append("http")
        raise AssertionError("source archive HTTP must not run")
    with pytest.raises(PermissionError, match="provider rights denied"):
        get_archive(123, token="synthetic-token", get=forbidden_http)
    assert calls == ["rights"]


def test_original_forward_cli_rights_gate_blocks_before_private_metadata_or_archive_discovery(monkeypatch, tmp_path):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    output = tmp_path / "output" / "forward.json"
    sources = tmp_path / "sources"
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(output),
        "--sources-output-dir", str(sources),
    ])
    calls = []
    def deny_rights():
        calls.append("rights")
        raise PermissionError("provider rights denied")
    monkeypatch.setattr(forward_capture, "require_original_forward_rights", deny_rights)
    monkeypatch.setattr(forward_capture, "require_private_repository", lambda **kwargs: calls.append("private"))
    monkeypatch.setattr(forward_capture, "discover_archives", lambda **kwargs: calls.append("archives"))
    with pytest.raises(PermissionError, match="provider rights denied"):
        forward_capture.main()
    assert calls == ["rights"]
    assert not output.parent.exists()
    assert not sources.exists()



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
            quote_capture_runs=[],
            write_archives_to=sources,
        )

    assert calls == []
    assert not sources.exists()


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

    def get(requested_url, headers, timeout, **kwargs):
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

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        return Response(pages[url])

    with pytest.raises(ValueError, match="duplicate GitHub artifact catalog id"):
        discover_archives(token="synthetic-token", get=get)
    assert calls == [first_url, second_url]


def test_artifact_catalog_helper_is_covered_by_offline_validation_workflows():
    shadow_path = Path(".github/workflows/serie-a-frozen-v2-shadow-tests.yml")
    source_first_path = Path(".github/workflows/market-anchor-v2-original-forward-source-first-restack-validation.yml")
    for path, minimum_path_entries in ((shadow_path, 2), (source_first_path, 1)):
        workflow = path.read_text(encoding="utf-8")
        assert workflow.count('"serie_a_v2_artifact_catalog.py"') >= minimum_path_entries
        compile_start = workflow.index("python -m py_compile")
        compile_end = workflow.index("\n      - name:", compile_start)
        assert "serie_a_v2_artifact_catalog.py" in workflow[compile_start:compile_end]


def test_original_forward_second_pass_uses_bounded_archive_member_reader(monkeypatch):
    raw, metadata = make_source_archive()
    observed = []
    real_reader = forward_capture._read_bounded_zip_member

    def recording_reader(z, filename, *, max_bytes):
        observed.append((filename, max_bytes))
        return real_reader(z, filename, max_bytes=max_bytes)

    monkeypatch.setattr(forward_capture, "_read_bounded_zip_member", recording_reader)
    report = forward_capture._prepare_forward_capture_unchecked(
        [quote()], metadata, as_of_utc=NOW,
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=fake_verified_parent_run,
        _authorization=forward_capture._ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
    )

    assert report["v2_diagnostic_previews_captured"] == 1
    assert len(observed) == len(_source_codes()) + 1
    assert observed[0] == (ARCHIVE_REPORT, forward_capture.MAX_ARCHIVE_REPORT_BYTES)
    assert all(
        max_bytes == forward_capture.MAX_CSV_BYTES
        for _filename, max_bytes in observed[1:]
    )


def test_get_archive_rejects_oversized_content_length_before_streaming(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(forward_capture, "MAX_ZIP_BYTES", 16)
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    api_response = _FakeArtifactResponse(302, api_url, headers={"Location": signed_url})
    download_response = _FakeArtifactResponse(
        200, signed_url, headers={"Content-Length": "17"}, chunks=[b"x" * 17]
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response if len(calls) == 1 else download_response

    with pytest.raises(ValueError, match="oversized source archive"):
        get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get))

    assert len(calls) == 2
    assert calls[1][1]["stream"] is True
    assert download_response.iterated is False
    assert download_response.closed is True
    assert api_response.closed is True


def test_get_archive_stops_chunked_stream_at_actual_zip_limit(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(forward_capture, "MAX_ZIP_BYTES", 16)
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    api_response = _FakeArtifactResponse(302, api_url, headers={"Location": signed_url})
    download_response = _FakeArtifactResponse(
        200, signed_url, chunks=[b"a" * 8, b"b" * 9, b"c"]
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return api_response if len(calls) == 1 else download_response

    with pytest.raises(ValueError, match="oversized source archive"):
        get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get))

    assert download_response.chunks_consumed == 2
    assert download_response.content_accessed is False
    assert download_response.closed is True
    assert api_response.closed is True


def test_get_archive_rejects_truncated_stream_and_closes_response(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(forward_capture, "MAX_ZIP_BYTES", 16)
    api_url = "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts/123/zip"
    signed_url = (
        "https://productionresultssa0.blob.core.windows.net/"
        "actions-results/container/archive.zip?sig=synthetic"
    )
    api_response = _FakeArtifactResponse(302, api_url, headers={"Location": signed_url})
    download_response = _FakeArtifactResponse(
        200, signed_url, headers={"Content-Length": "10"}, chunks=[b"short"]
    )

    def fake_get(url, **kwargs):
        return api_response if url == api_url else download_response

    with pytest.raises(ValueError, match="Content-Length mismatch"):
        get_archive(123, token="synthetic-token", get=_with_private_repository(fake_get))

    assert download_response.closed is True
    assert api_response.closed is True
