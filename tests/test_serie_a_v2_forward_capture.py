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
    SOURCE_WORKFLOW_PATH,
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


def test_canonical_quote_writer_never_supplies_client_created_at(monkeypatch):
    """The database, not the collector payload, must assign persisted_at.

    The live odds_snapshots schema has created_at DEFAULT now() and no
    created_at trigger. Keep the canonical writer from accepting a caller-
    supplied/backdated created_at value when it upserts a pre-match quote.
    """
    import importlib.util
    import sys
    from pathlib import Path
    from types import ModuleType, SimpleNamespace

    import pandas as pd

    # Load the writer without importing the real provider/config module:
    # this regression must stay offline and must not require API secrets.
    provider_stub = ModuleType("the_odds_service")
    provider_stub.aggregate_event_h2h = lambda _event: None
    provider_stub.get_epl_h2h_odds = lambda: None
    provider_stub.get_h2h_odds = lambda *_args, **_kwargs: None
    monkeypatch.setitem(sys.modules, "the_odds_service", provider_stub)

    source = Path(__file__).resolve().parents[1] / "save_odds_snapshot.py"
    spec = importlib.util.spec_from_file_location(
        "_v2_test_save_odds_snapshot", source
    )
    saver = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(saver)

    captured = {}

    class Query:
        def upsert(self, rows, *, on_conflict):
            captured["rows"] = rows
            captured["on_conflict"] = on_conflict
            return self

        def execute(self):
            return SimpleNamespace(data=captured["rows"])

    class Client:
        def table(self, name):
            captured["table"] = name
            return Query()

    row = {
        "league": "EPL",
        "snapshot_time_utc": "2026-11-30T05:00:00+00:00",
        "event_id": "synthetic-v2-created-at-contract",
        "commence_time_utc": "2026-12-01T18:00:00+00:00",
        "home_team": "Alpha",
        "away_team": "Beta",
        "bookmakers_count": 1,
        "home_odds": 2.0,
        "draw_odds": 3.0,
        "away_odds": 4.0,
        "home_probability": 0.5,
        "draw_probability": 0.3,
        "away_probability": 0.2,
        # A caller-supplied timestamp must never reach the DB upsert.
        "created_at": "2026-01-01T00:00:00+00:00",
    }

    assert "created_at" not in saver.DB_COLUMNS
    assert saver.save_supabase(
        pd.DataFrame([row]),
        supabase_client=Client(),
    ) == 1
    assert captured["table"] == "odds_snapshots"
    assert captured["on_conflict"] == "league,snapshot_time_utc,event_id"
    assert len(captured["rows"]) == 1
    assert "created_at" not in captured["rows"][0]
    assert captured["rows"][0]["snapshot_time_utc"] == row["snapshot_time_utc"]
    assert captured["rows"][0]["commence_time_utc"] == row["commence_time_utc"]

    # The original Serie A collector has its own build_db_rows/save_supabase
    # implementation, but it imports the same frozen DB column contract.
    monkeypatch.setitem(sys.modules, "save_odds_snapshot", saver)
    serie_a_source = Path(__file__).resolve().parents[1] / "save_serie_a_odds_snapshot.py"
    serie_a_spec = importlib.util.spec_from_file_location(
        "_v2_test_save_serie_a_odds_snapshot", serie_a_source
    )
    serie_a_saver = importlib.util.module_from_spec(serie_a_spec)
    assert serie_a_spec.loader is not None
    serie_a_spec.loader.exec_module(serie_a_saver)

    serie_a_row = {**row, "league": "SERIE_A"}
    captured.clear()
    assert "created_at" not in serie_a_saver.DB_COLUMNS
    assert serie_a_saver.save_supabase(
        pd.DataFrame([serie_a_row]),
        supabase_client=Client(),
    ) == 1
    assert captured["table"] == "odds_snapshots"
    assert captured["on_conflict"] == "league,snapshot_time_utc,event_id"
    assert "created_at" not in captured["rows"][0]
    assert captured["rows"][0]["league"] == "SERIE_A"
    assert captured["rows"][0]["snapshot_time_utc"] == row["snapshot_time_utc"]
