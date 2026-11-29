"""Original frozen V2 forward-only capture, using only synthetic pre-2026/27 scores."""
import hashlib
from io import BytesIO
import json
from datetime import datetime, timezone
import zipfile

import pytest

from serie_a_v2_frozen_shadow_preview import parse_utc

from serie_a_v2_live_diagnostic_report import _source_codes, PUBLIC_BASE
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_forward_capture import (
    ARTIFACT_NAME, ARCHIVE_REPORT, SOURCE_DIR,
    discover_archives, prepare_forward_capture, verify_source_run,
    SOURCE_WORKFLOW_PATH, GITHUB_API, REPOSITORY, require_private_repository,
)

NOW = datetime(2026, 10, 14, 7, 0, tzinfo=timezone.utc)
AFTER_CAPTURE = datetime(2026, 10, 14, 6, 0, tzinfo=timezone.utc)


def quote(ts="2026-10-14T06:00:00Z"):
    return {
        "league": "SERIE_A", "event_id": "new-fixture-original-v2",
        "home_team": "Juventus", "away_team": "Napoli",
        "snapshot_time_utc": ts,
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
        return Response({"artifacts": [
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
        return Response({"artifacts": [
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
            return {"artifacts":[
                {"id": 234,"name":ARTIFACT_NAME,"expired":False,
                 "workflow_run":{"head_branch":"main"},
                 "digest":"sha256:"+"a"*64,
                 "created_at":"2026-10-13T15:00:00Z"},
            ]}
    with pytest.raises(ValueError,match="missing GitHub parent run identity"):
        discover_archives(token="test-token",
                          get=lambda url,headers,timeout:Response())


def _valid_prequote_source_attestation(now):
    from datetime import timedelta

    return {
        "schema_version": "SERIE_A_ORIGINAL_V2_REAL_SOURCE_ATTESTATION_V1",
        "mode": "SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET",
        "source_artifact_id": 123,
        "source_artifact_created_at_utc": (now - timedelta(seconds=3)).isoformat(),
        "source_artifact_sha256": "a" * 64,
        "source_run_id": 456,
        "source_run_provenance": {
            "run_completed_at_utc": (now - timedelta(seconds=2)).isoformat(),
        },
        "verified_pre_prospective_source_files": 10,
        "verified_original_v2_sha256": FROZEN_SHA,
        "source_archive_sha256_verified": True,
        "old_season_only": True,
        "protected_2026_27_results_read": False,
        "quotes_read": 0,
        "forecasts_created": 0,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "paid_provider_calls": 0,
        "supabase_reads": 0,
        "supabase_writes": 0,
        "model_refit_or_promotion": False,
    }


def test_main_blocks_live_quote_access_without_explicit_provider_clearance(tmp_path, monkeypatch):
    import sys
    import serie_a_v2_attest_real_source as attestor
    import serie_a_v2_forward_capture as forward_capture

    events = []
    monkeypatch.setenv("GITHUB_REPOSITORY", forward_capture.REPOSITORY)
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "false")
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setattr(attestor, "attest_latest_source",
                        lambda **kwargs: events.append("source_attestation"))
    monkeypatch.setattr(forward_capture, "fetch_saved_upcoming_serie_a_quotes",
                        lambda *args, **kwargs: events.append("saved_quote_read"))
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(tmp_path / "report.json"),
        "--sources-output-dir", str(tmp_path / "sources"),
    ])

    with pytest.raises(RuntimeError, match="disabled pending explicit provider-rights"):
        forward_capture.main()

    assert events == []


def test_main_attests_real_source_and_parent_before_database_import_or_quote_read(tmp_path, monkeypatch):
    import builtins
    import sys
    import types
    import serie_a_v2_attest_real_source as attestor
    import serie_a_v2_forward_capture as forward_capture

    events = []
    proof_holder = {}

    def fake_attest(*, token, now):
        assert token == "test-github-token"
        assert now.tzinfo is not None
        events.append("source_attestation")
        proof = _valid_prequote_source_attestation(now)
        proof_holder["proof"] = proof
        return proof

    original_import = builtins.__import__

    def tracked_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "database":
            events.append("database_import")
        return original_import(name, globals, locals, fromlist, level)

    fake_database = types.ModuleType("database")
    fake_database.supabase = object()

    def fake_quote_read(client, *, now):
        assert client is fake_database.supabase
        assert now.tzinfo is not None
        events.append("saved_quote_read")
        return []

    def fake_discover(*, token):
        assert token == "test-github-token"
        events.append("quote_archive_catalog")
        return []

    def fake_prepare(quotes, archives, **kwargs):
        assert quotes == [] and archives == []
        events.append("prepare_forward_capture")
        return {
            "mode": "RESTORED_ORIGINAL_V2_RESEARCH_ONLY_NO_BET",
            "quotes_seen": 0,
            "future_quotes_checked": 0,
            "v2_diagnostic_previews_captured": 0,
            "blocked_no_prior_source": 0,
            "eligible_for_frozen_prospective_cohort": False,
            "paid_provider_calls": 0,
            "supabase_writes": 0,
            "no_bet": True,
        }

    monkeypatch.setenv("GITHUB_REPOSITORY", forward_capture.REPOSITORY)
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "test-github-token")
    monkeypatch.setattr(forward_capture, "require_private_repository",
                        lambda **kwargs: events.append("private_repository_check") or {"repository": forward_capture.REPOSITORY, "private": True})
    monkeypatch.setitem(sys.modules, "database", fake_database)
    monkeypatch.setattr(builtins, "__import__", tracked_import)
    monkeypatch.setattr(attestor, "attest_latest_source", fake_attest)
    monkeypatch.setattr(forward_capture, "fetch_saved_upcoming_serie_a_quotes", fake_quote_read)
    monkeypatch.setattr(forward_capture, "discover_archives", fake_discover)
    monkeypatch.setattr(forward_capture, "prepare_forward_capture", fake_prepare)
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(tmp_path / "report.json"),
        "--sources-output-dir", str(tmp_path / "sources"),
    ])

    forward_capture.main()

    assert events == [
        "private_repository_check",
        "source_attestation",
        "database_import",
        "saved_quote_read",
        "quote_archive_catalog",
        "prepare_forward_capture",
    ]
    saved = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert saved["prequote_source_attestation"] == proof_holder["proof"]
    assert saved["prequote_source_attestation"]["source_archive_sha256_verified"] is True


def test_main_rejects_invalid_source_attestation_before_database_import_or_quote_read(tmp_path, monkeypatch):
    import builtins
    import sys
    import types
    import serie_a_v2_attest_real_source as attestor
    import serie_a_v2_forward_capture as forward_capture

    events = []
    original_import = builtins.__import__

    def tracked_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "database":
            events.append("database_import")
        return original_import(name, globals, locals, fromlist, level)

    fake_database = types.ModuleType("database")
    fake_database.supabase = object()

    def invalid_attestation(*, token, now):
        events.append("source_attestation")
        proof = _valid_prequote_source_attestation(now)
        proof["source_archive_sha256_verified"] = False
        return proof

    monkeypatch.setenv("GITHUB_REPOSITORY", forward_capture.REPOSITORY)
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "test-github-token")
    monkeypatch.setattr(forward_capture, "require_private_repository",
                        lambda **kwargs: events.append("private_repository_check") or {"repository": forward_capture.REPOSITORY, "private": True})
    monkeypatch.setitem(sys.modules, "database", fake_database)
    monkeypatch.setattr(builtins, "__import__", tracked_import)
    monkeypatch.setattr(attestor, "attest_latest_source", invalid_attestation)
    monkeypatch.setattr(forward_capture, "fetch_saved_upcoming_serie_a_quotes",
                        lambda *args, **kwargs: events.append("saved_quote_read"))
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(tmp_path / "report.json"),
        "--sources-output-dir", str(tmp_path / "sources"),
    ])

    with pytest.raises(ValueError, match="source-only contract"):
        forward_capture.main()

    assert events == ["private_repository_check", "source_attestation"]


def test_require_private_repository_rejects_missing_token_without_http(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []
    with pytest.raises(ValueError, match="token missing"):
        require_private_repository(token=" ", get=lambda *args, **kwargs: calls.append(args))
    assert calls == []


def test_require_private_repository_rejects_public_repository_before_source_or_quote_access(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        url = GITHUB_API
        status_code = 200
        def json(self):
            return {"full_name": REPOSITORY, "private": False}

    calls = []
    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        assert kwargs.get("allow_redirects") is False
        return Response()

    with pytest.raises(PermissionError, match="repository to be private"):
        require_private_repository(token="read-only-test-token", get=fake_get)
    assert len(calls) == 1
    assert calls[0][0] == GITHUB_API


def test_require_private_repository_rejects_wrong_repository_identity(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        url = GITHUB_API
        status_code = 200
        def json(self):
            return {"full_name": "someone-else/football-ai", "private": True}

    with pytest.raises(ValueError, match="identity mismatch"):
        require_private_repository(
            token="read-only-test-token",
            get=lambda url, **kwargs: Response(),
        )


def test_require_private_repository_rejects_redirect_or_non_200_response(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        url = "https://example.invalid/repository"
        status_code = 200
        def json(self):
            return {"full_name": REPOSITORY, "private": True}

    with pytest.raises(ValueError, match="response URL"):
        require_private_repository(
            token="read-only-test-token",
            get=lambda url, **kwargs: Response(),
        )


def test_main_rejects_public_repository_before_source_attestation(tmp_path, monkeypatch):
    import sys
    import serie_a_v2_attest_real_source as attestor
    import serie_a_v2_forward_capture as forward_capture

    events = []
    monkeypatch.setenv("GITHUB_REPOSITORY", forward_capture.REPOSITORY)
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "read-only-test-token")

    def reject_public_repository(*, token):
        assert token == "read-only-test-token"
        events.append("private_repository_check")
        raise PermissionError("original V2 source/quote access requires the exact GitHub repository to be private")

    monkeypatch.setattr(forward_capture, "require_private_repository", reject_public_repository)
    monkeypatch.setattr(attestor, "attest_latest_source",
                        lambda **kwargs: events.append("source_attestation"))
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_forward_capture.py",
        "--output", str(tmp_path / "report.json"),
        "--sources-output-dir", str(tmp_path / "sources"),
    ])

    with pytest.raises(PermissionError, match="repository to be private"):
        forward_capture.main()

    assert events == ["private_repository_check"]


def test_require_private_repository_accepts_exact_private_repository(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        url = GITHUB_API
        status_code = 200
        def json(self):
            return {"full_name": REPOSITORY, "private": True}

    def fake_get(url, **kwargs):
        assert url == GITHUB_API
        assert kwargs.get("allow_redirects") is False
        assert kwargs["headers"]["Authorization"] == "Bearer read-only-test-token"
        return Response()

    assert require_private_repository(
        token="read-only-test-token", get=fake_get,
    ) == {"repository": REPOSITORY, "private": True}


def test_require_private_repository_rejects_non_200_metadata_response(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        url = GITHUB_API
        status_code = 503
        def json(self):
            raise AssertionError("non-200 response body must not be trusted")

    with pytest.raises(ValueError, match="HTTP 503"):
        require_private_repository(
            token="read-only-test-token",
            get=lambda url, **kwargs: Response(),
        )
