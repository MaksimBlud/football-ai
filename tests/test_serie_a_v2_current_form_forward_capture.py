from datetime import date, datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
import hashlib
import json
import zipfile
from types import ModuleType

import pytest
import market_anchor_v2_direct_access as direct_access
import serie_a_v2_current_form_forward_capture as forward_module
import serie_a_v2_current_form_source_capture as source_capture

from serie_a_v2_current_form_forward_capture import (
    ARTIFACT_NAME,
    MANIFEST_FILENAME,
    SOURCE_WORKFLOW_PATH,
    SOURCE_CAPTURE_SCRIPT_PATH,
    SOURCE_CAPTURE_WORKFLOW_NAME,
    SOURCE_CAPTURE_JOB_NAME,
    GITHUB_API,
    discover_archives,
    EXPECTED_CURRENT_FORM_SOURCE_WORKFLOW_BLOB_SHA1,
    EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1,
    prepare_forward_capture,
    read_current_gate_identities,
    verify_latest_source_archive,
    verify_source_run,
)
from serie_a_v2_current_form_source_capture import (
    CURRENT_CODE, CURRENT_FILENAME, CURRENT_SEASON, CURRENT_URL, REQUIRED_COLUMNS,
    current_season_event_identities, event_identity_set_sha256,
    validate_current_season_csv as _validate_current_season_csv,
)
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1 = forward_module.EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1
QUOTE_CAPTURE_JOB_NAME = forward_module.QUOTE_CAPTURE_JOB_NAME
QUOTE_CAPTURE_WORKFLOW_NAME = forward_module.QUOTE_CAPTURE_WORKFLOW_NAME
QUOTE_CAPTURE_WORKFLOW_PATH = forward_module.QUOTE_CAPTURE_WORKFLOW_PATH
from serie_a_v2_live_diagnostic_report import PUBLIC_BASE, _source_codes


@pytest.fixture(autouse=True)
def _allow_synthetic_current_form_forward_rights(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-read-only-token")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(
        direct_access, "require_v2_source_capture_access",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        direct_access, "require_v2_inference_access",
        lambda: {"access_scope": "SYNTHETIC_TEST_ONLY"},
    )
    import serie_a_v2_forward_capture as original_forward_module
    monkeypatch.setattr(
        original_forward_module,
        "require_v2_workflow_access",
        lambda: {"access_scope": "SYNTHETIC_TEST_ONLY"},
    )


SOURCE_OBSERVED = "2026-10-18T06:25:00+00:00"
ARCHIVE_DECLARED = "2026-10-18T06:30:00+00:00"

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

ARTIFACT_CREATED = datetime(2026, 10, 18, 6, 31, tzinfo=timezone.utc)
PARENT_CREATED = "2026-10-18T06:00:00+00:00"
PARENT_COMPLETED = "2026-10-18T06:32:00+00:00"
HEAD = "a" * 40


def quote(
    snapshot="2026-10-19T05:30:00Z",
    kickoff="2026-10-19T18:00:00Z",
):
    return {
        "event_id": "v2-current-form-test-event",
        "league": "SERIE_A",
        "home_team": "Juventus",
        "away_team": "Napoli",
        "snapshot_time_utc": snapshot,
        "created_at": (
            datetime.fromisoformat(snapshot.replace("Z", "+00:00")) + timedelta(seconds=1)
        ).isoformat(),
        "commence_time_utc": kickoff,
        "home_odds": 2.2,
        "draw_odds": 3.4,
        "away_odds": 3.1,
    }


def make_current_csv():
    header = ",".join(REQUIRED_COLUMNS)
    rows = []
    start = date(2026, 8, 1)
    for i in range(30):
        day = start + timedelta(days=i)
        rows.append(
            f"{day.strftime('%d/%m/%Y')},Juventus,Napoli,1,0,H,5,3,2,1,0,0"
        )
    return (header + "\n" + "\n".join(rows) + "\n").encode()


def synthetic_current_gate_identities():
    frame, _excluded, _total = validate_current_season_csv(
        make_current_csv(), captured_at=datetime.fromisoformat(SOURCE_OBSERVED)
    )
    return current_season_event_identities(frame)



def valid_quote_capture_runs(item=None):
    item = item or quote()
    snapshot = datetime.fromisoformat(item["snapshot_time_utc"].replace("Z", "+00:00"))
    persisted = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
    job_started = snapshot - timedelta(seconds=10)
    job_completed = persisted + timedelta(seconds=10)
    return [{
        "run_id": 456, "run_attempt": 1, "head_sha": "b" * 40,
        "workflow_path": QUOTE_CAPTURE_WORKFLOW_PATH,
        "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
        "workflow_blob_sha1": EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
        "head_branch": "main", "event": "workflow_dispatch",
        "status": "completed", "conclusion": "success",
        "run_created_at": job_started - timedelta(seconds=20),
        "run_started_at": job_started - timedelta(seconds=10),
        "job_id": 789, "job_name": QUOTE_CAPTURE_JOB_NAME,
        "job_run_attempt": 1, "job_head_sha": "b" * 40,
        "job_created_at": job_started - timedelta(seconds=5),
        "job_started_at": job_started, "job_completed_at": job_completed,
    }]


def make_archive():
    files = {}
    source_files = []
    for code in _source_codes():
        filename = f"serie_a_{code}.csv"
        body = (
            "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HC,AC,HY,AY,HR,AR\n"
            f"01/10/{2000 + int(code[:2])},Juventus,Napoli,1,0,H,5,3,2,1,0,0\n"
        ).encode()
        files[filename] = body
        source_files.append({
            "season_code": code,
            "source_url": f"{PUBLIC_BASE}/{code}/I1.csv",
            "archived_source_name": filename,
            "csv_sha256": hashlib.sha256(body).hexdigest(),
            "source_observed_at_utc": "2026-10-18T06:27:00+00:00",
            "completed_source_rows": 1,
        })
    source_response = make_current_csv().decode()
    source_response += "20/10/2026,Future Home,Future Away,1,0,FUTURE_OUTCOME_SENTINEL,4,2,1,0,0,0\n"
    source_response = source_response.encode()
    current_frame, source_excluded_rows, source_total_rows = validate_current_season_csv(
        source_response, captured_at=datetime.fromisoformat(SOURCE_OBSERVED)
    )
    current_identities = current_season_event_identities(current_frame)
    current_identity_sha256 = event_identity_set_sha256(current_identities)
    current = current_frame.to_csv(index=False, lineterminator="\n").encode("utf-8")
    source_response_sha256 = hashlib.sha256(source_response).hexdigest()
    archived_current_sha256 = hashlib.sha256(current).hexdigest()
    files[CURRENT_FILENAME] = current
    source_files.append({
        "season_code": CURRENT_CODE,
        "season": CURRENT_SEASON,
        "source_url": CURRENT_URL,
        "archived_source_name": CURRENT_FILENAME,
        "csv_sha256": archived_current_sha256,
        "source_response_sha256": source_response_sha256,
        "source_response_bytes": len(source_response),
        "raw_source_response_archived": False,
        "same_day_or_future_result_fields_archived": False,
        "archived_rows": len(current_frame),
        "source_observed_at_utc": SOURCE_OBSERVED,
        "completed_source_rows": len(current_frame),
        "total_source_rows": source_total_rows,
        "excluded_incomplete_same_day_or_future_rows": source_excluded_rows,
        "parser_mode": "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE",
        "same_day_or_future_row_tails_tokenized": False,
    })
    manifest = {
        "schema_version": "SERIE_A_V2_CURRENT_FORM_SOURCE_CAPTURE_V1",
        "experiment_id": "MARKET_ANCHOR_1X2_V2_CURRENT_FORM_FORWARD_ONLY",
        "mode": "RESEARCH_ONLY_CURRENT_FORM_SOURCE_ARCHIVE",
        "repository": "MaksimBlud/football-ai",
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "git_sha": HEAD,
        "workflow_run_id": "123",
        "source_archive_created_at_utc": ARCHIVE_DECLARED,
        "frozen_candidate_sha256": FROZEN_SHA,
        "original_feature_builder_git_blob_sha1": "401b3a0893371bfa4a488ec92a4a54af2678c8f7",
        "feature_count": 19,
        "historical_season_codes": list(_source_codes()),
        "current_season_code": CURRENT_CODE,
        "current_season": CURRENT_SEASON,
        "current_season_source_url": CURRENT_URL,
        "current_season_source_sha256": source_response_sha256,
        "current_season_source_response_bytes": len(source_response),
        "current_season_raw_source_response_archived": False,
        "current_season_same_day_or_future_result_fields_archived": False,
        "current_season_archive_policy": "COMPLETED_PRIOR_DAY_ROWS_ONLY",
        "current_season_archived_csv_sha256": archived_current_sha256,
        "current_season_archived_csv_rows": len(current_frame),
        "current_season_source_observed_at_utc": SOURCE_OBSERVED,
        "current_season_completed_prior_day_rows": len(current_frame),
        "current_season_total_csv_rows": source_total_rows,
        "current_season_excluded_incomplete_same_day_or_future_rows": source_excluded_rows,
        "current_season_parser_mode": "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE",
        "same_day_or_future_result_fields_tokenized": False,
        "preregistered_outcome_read_gate": synthetic_preregistered_gate(),
        "feature_source_gate": {
            "type": "CURRENT_FORM_FEATURE_INPUT_ONLY",
            "primary_league": "SERIE_A",
            "season": CURRENT_SEASON,
            "minimum_completed_primary_events": 30,
            "required_completed_primary_events": source_capture.FIRST_OUTCOME_READ_GATE,
            "uses_exact_preregistered_outcome_read_gate": True,
            "protocol_blob_sha1": source_capture.PREREGISTERED_PROTOCOL_BLOB_SHA1,
            "observed_completed_primary_events": 30,
            "checked_at_utc": "2026-10-18T06:00:00+00:00",
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "score_or_result_fields_selected_for_gate": False,
            "metadata_event_identity_sha256": current_identity_sha256,
            "csv_event_identity_sha256": current_identity_sha256,
            "gate_fixture_identity_count": len(current_identities),
            "gate_fixture_identity_sha256": current_identity_sha256,
            "event_identity_sets_match": True,
            "passed": True,
        },
        "feature_policy": {
            "use_current_season_matches_only_as_lagged_features": True,
            "completed_current_season_match_results_read_for_lagged_features": True,
            "same_calendar_day_matches_excluded": True,
            "future_or_unplayed_fixtures_used": False,
            "same_day_or_future_result_fields_archived": False,
            "model_weights_or_feature_definitions_changed": False,
            "model_refit": False,
            "model_selection": False,
        },
        "target_outcome_evaluation_gate": {
            "minimum_completed_eligible_prospective_forecasts": 30,
            "outcomes_read_for_evaluation": False,
            "outcome_gate_open": False,
            "purpose_after_gate": "diagnostic review only; no fitting, selection, or promotion",
        },
        "source_files": source_files,
        "historical_old_season_file_count": 10,
        "source_file_count": 11,
        "eligible_for_frozen_old_season_cohort": False,
        "eligible_for_current_form_forward_shadow": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "paid_provider_calls": 0,
        "supabase_reads": 1,
        "supabase_writes": 0,
        "current_season_completed_match_results_read_for_lagged_features": True,
        "target_outcomes_read_scope": (
            "evaluation targets only; strictly prior-day completed current-season rows "
            "are separate lagged feature inputs after the frozen 30-primary-event gate"
        ),
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "model_refit_or_promotion": False,
    }
    files[MANIFEST_FILENAME] = (json.dumps(manifest, sort_keys=True) + "\n").encode()
    bio = BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z:
        for name, body in files.items():
            z.writestr(name, body)
    raw = bio.getvalue()
    meta = {
        "artifact_id": 9876,
        "run_id": 123,
        "head_sha": HEAD,
        "created_at": ARTIFACT_CREATED,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    return raw, [meta]


def test_current_form_source_archive_keeps_raw_response_digest_but_not_raw_future_rows():
    raw, _archives = make_archive()
    with zipfile.ZipFile(BytesIO(raw), "r") as archive:
        current_csv = archive.read(CURRENT_FILENAME)
        manifest = json.loads(archive.read(MANIFEST_FILENAME))
    current_item = manifest["source_files"][-1]
    assert b"FUTURE_OUTCOME_SENTINEL" not in current_csv
    assert hashlib.sha256(current_csv).hexdigest() == manifest["current_season_archived_csv_sha256"]
    assert current_item["csv_sha256"] == manifest["current_season_archived_csv_sha256"]
    assert current_item["source_response_sha256"] == manifest["current_season_source_sha256"]
    assert current_item["source_response_bytes"] == manifest["current_season_source_response_bytes"]
    assert current_item["raw_source_response_archived"] is False
    assert current_item["same_day_or_future_result_fields_archived"] is False
    assert manifest["current_season_raw_source_response_archived"] is False
    assert manifest["current_season_same_day_or_future_result_fields_archived"] is False
    assert manifest["current_season_archive_policy"] == "COMPLETED_PRIOR_DAY_ROWS_ONLY"
    assert manifest["current_season_total_csv_rows"] == 31
    assert manifest["current_season_excluded_incomplete_same_day_or_future_rows"] == 1
    assert manifest["current_season_archived_csv_rows"] == 30


def test_current_form_forward_rejects_same_day_or_future_rows_in_archived_csv():
    raw, archives = make_archive()
    with zipfile.ZipFile(BytesIO(raw), "r") as source_zip:
        entries = {name: source_zip.read(name) for name in source_zip.namelist()}
    manifest = json.loads(entries[MANIFEST_FILENAME])
    bad_current = entries[CURRENT_FILENAME] + (
        b"20/10/2026,Future Home,Future Away,1,0,FUTURE_OUTCOME_SENTINEL,4,2,1,0,0,0\n"
    )
    bad_digest = hashlib.sha256(bad_current).hexdigest()
    entries[CURRENT_FILENAME] = bad_current
    manifest["current_season_archived_csv_sha256"] = bad_digest
    manifest["source_files"][-1]["csv_sha256"] = bad_digest
    entries[MANIFEST_FILENAME] = (json.dumps(manifest, sort_keys=True) + "\n").encode()
    bio = BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as target_zip:
        for name, body in entries.items():
            target_zip.writestr(name, body)
    tampered_archive = bio.getvalue()
    tampered_meta = {**archives[0], "sha256": hashlib.sha256(tampered_archive).hexdigest()}
    with pytest.raises(ValueError, match="archived current-form CSV contains non-lagged or incomplete rows"):
        forward_module.verify_and_load_archive(
            tampered_archive,
            tampered_meta,
            valid_parent(tampered_meta, quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)),
        )


def valid_parent(archive, *, quote_time):
    assert archive["run_id"] == 123
    assert quote_time.tzinfo is not None
    return {
        "run_id": 123,
        "run_head_sha": HEAD,
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "run_created_at_utc": PARENT_CREATED,
        "run_completed_at_utc": PARENT_COMPLETED,
    }


def _github_response(payload, *, url):
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    class Response:
        status_code = 200
        history = []

        def __init__(self):
            self.url = url
            self.headers = {
                "Content-Type": "application/json; charset=utf-8",
                "Content-Encoding": "identity",
                "Content-Length": str(len(body)),
            }
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            yield body

        def close(self):
            self.closed = True

    return Response()


def _source_run_payload(**altered):
    return {
        "id": 123,
        "name": SOURCE_CAPTURE_WORKFLOW_NAME,
        "path": SOURCE_WORKFLOW_PATH,
        "head_branch": "main",
        "head_sha": HEAD,
        "status": "completed",
        "conclusion": "success",
        "event": "schedule",
        "run_attempt": 1,
        "created_at": PARENT_CREATED,
        "run_started_at": "2026-10-18T06:00:02+00:00",
        "updated_at": PARENT_COMPLETED,
        **altered,
    }


def _source_job_payload(**altered):
    return {
        "id": 456,
        "name": SOURCE_CAPTURE_JOB_NAME,
        "workflow_name": SOURCE_CAPTURE_WORKFLOW_NAME,
        "run_id": 123,
        "run_attempt": 1,
        "head_branch": "main",
        "head_sha": HEAD,
        "status": "completed",
        "conclusion": "success",
        "created_at": "2026-10-18T06:00:05+00:00",
        "started_at": "2026-10-18T06:00:10+00:00",
        "completed_at": PARENT_COMPLETED,
        **altered,
    }


def _source_jobs_payload(job=None, *, total_count=1):
    return {"total_count": total_count, "jobs": [_source_job_payload() if job is None else job]}


def _source_component_metadata(component_path, **altered):
    expected = (
        EXPECTED_CURRENT_FORM_SOURCE_WORKFLOW_BLOB_SHA1
        if component_path == SOURCE_WORKFLOW_PATH
        else EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1
    )
    return {"path": component_path, "type": "file", "sha": expected, **altered}


def test_verify_source_run_pins_exact_workflow_and_capture_script_at_parent_commit():
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": ARTIFACT_CREATED}
    responses = {
        f"https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/123":
            _source_run_payload(),
        f"https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/123/jobs?per_page=100":
            _source_jobs_payload(),
        f"https://api.github.com/repos/MaksimBlud/football-ai/contents/{SOURCE_WORKFLOW_PATH}?ref={HEAD}":
            _source_component_metadata(SOURCE_WORKFLOW_PATH),
        f"https://api.github.com/repos/MaksimBlud/football-ai/contents/{SOURCE_CAPTURE_SCRIPT_PATH}?ref={HEAD}":
            _source_component_metadata(SOURCE_CAPTURE_SCRIPT_PATH),
    }
    calls = []

    def get(url, headers, timeout, **kwargs):
        calls.append(url)
        assert headers["Accept"] == "application/vnd.github+json"
        assert timeout == 30
        return _github_response(responses[url], url=url)

    quote_time = datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)
    cache = {}
    proof = verify_source_run(
        archive, quote_time=quote_time, token="synthetic-github-token",
        get=get, blob_cache=cache,
    )
    assert proof["source_workflow_blob_sha1"] == EXPECTED_CURRENT_FORM_SOURCE_WORKFLOW_BLOB_SHA1
    assert proof["source_job_id"] == 456
    assert proof["source_job_name"] == SOURCE_CAPTURE_JOB_NAME
    assert proof["source_job_completed_at_utc"] == PARENT_COMPLETED
    assert proof["run_completed_at_utc"] == PARENT_COMPLETED
    assert proof["source_capture_script_path"] == SOURCE_CAPTURE_SCRIPT_PATH
    assert proof["source_capture_script_blob_sha1"] == EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1
    assert calls == list(responses)
    assert cache == {
        (HEAD, SOURCE_WORKFLOW_PATH): EXPECTED_CURRENT_FORM_SOURCE_WORKFLOW_BLOB_SHA1,
        (HEAD, SOURCE_CAPTURE_SCRIPT_PATH): EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1,
    }


@pytest.mark.parametrize(
    ("path", "altered", "message"),
    [
        (SOURCE_WORKFLOW_PATH, {"path": ".github/workflows/other.yml"}, "source workflow blob"),
        (SOURCE_WORKFLOW_PATH, {"type": "dir"}, "source workflow blob"),
        (SOURCE_WORKFLOW_PATH, {"sha": "0" * 40}, "source workflow blob"),
        (SOURCE_CAPTURE_SCRIPT_PATH, {"path": "other.py"}, "source capture script blob"),
        (SOURCE_CAPTURE_SCRIPT_PATH, {"type": "dir"}, "source capture script blob"),
        (SOURCE_CAPTURE_SCRIPT_PATH, {"sha": "0" * 40}, "source capture script blob"),
    ],
)
def test_verify_source_run_rejects_changed_source_workflow_or_capture_script(path, altered, message):
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": ARTIFACT_CREATED}
    responses = [
        _source_run_payload(),
        _source_jobs_payload(),
        _source_component_metadata(SOURCE_WORKFLOW_PATH, **(
            altered if path == SOURCE_WORKFLOW_PATH else {}
        )),
    ]
    if path == SOURCE_CAPTURE_SCRIPT_PATH:
        responses.append(_source_component_metadata(SOURCE_CAPTURE_SCRIPT_PATH, **altered))

    def get(_url, headers, timeout, **kwargs):
        return _github_response(responses.pop(0), url=_url)

    quote_time = datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)
    with pytest.raises(ValueError, match=message):
        verify_source_run(
            archive, quote_time=quote_time, token="synthetic-github-token", get=get
        )



def test_verify_source_run_uses_exact_source_job_completion_not_workflow_updated_at():
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": ARTIFACT_CREATED}
    quote_time = datetime(2026, 10, 18, 6, 32, 0, 500000, tzinfo=timezone.utc)
    responses = {
        f"https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/123":
            _source_run_payload(updated_at="2026-10-18T06:32:01+00:00"),
        f"https://api.github.com/repos/MaksimBlud/football-ai/actions/runs/123/jobs?per_page=100":
            _source_jobs_payload(),
        f"https://api.github.com/repos/MaksimBlud/football-ai/contents/{SOURCE_WORKFLOW_PATH}?ref={HEAD}":
            _source_component_metadata(SOURCE_WORKFLOW_PATH),
        f"https://api.github.com/repos/MaksimBlud/football-ai/contents/{SOURCE_CAPTURE_SCRIPT_PATH}?ref={HEAD}":
            _source_component_metadata(SOURCE_CAPTURE_SCRIPT_PATH),
    }

    def get(url, headers, timeout, **kwargs):
        return _github_response(responses[url], url=url)

    proof = verify_source_run(
        archive, quote_time=quote_time, token="synthetic-github-token", get=get
    )
    assert proof["run_completed_at_utc"] == PARENT_COMPLETED
    assert proof["source_job_completed_at_utc"] == PARENT_COMPLETED
    assert datetime.fromisoformat(proof["run_completed_at_utc"]) < quote_time


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("name", "unexpected-job", "job identity mismatch"),
        ("workflow_name", "unexpected-workflow", "job identity mismatch"),
        ("run_id", 999, "job identity mismatch"),
        ("run_attempt", 2, "job identity mismatch"),
        ("head_branch", "feature", "job identity mismatch"),
        ("head_sha", "0" * 40, "job identity mismatch"),
        ("status", "in_progress", "not completed successfully"),
        ("conclusion", "failure", "not completed successfully"),
    ],
)
def test_verify_source_run_rejects_wrong_or_unsuccessful_source_job(field, value, message):
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": ARTIFACT_CREATED}
    responses = [
        _source_run_payload(),
        _source_jobs_payload(_source_job_payload(**{field: value})),
    ]

    def get(_url, headers, timeout, **kwargs):
        return _github_response(responses.pop(0), url=_url)

    with pytest.raises(ValueError, match=message):
        verify_source_run(
            archive,
            quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            token="synthetic-github-token",
            get=get,
        )


@pytest.mark.parametrize(
    ("jobs_payload", "message"),
    [
        ({"total_count": 0, "jobs": []}, "exactly one capture job"),
        ({"total_count": 2, "jobs": [_source_job_payload(), _source_job_payload()]}, "exactly one capture job"),
        ({"total_count": 2, "jobs": [_source_job_payload()]}, "malformed or truncated"),
        ({"total_count": 1, "jobs": None}, "malformed or truncated"),
    ],
)
def test_verify_source_run_fails_closed_on_ambiguous_or_truncated_job_catalog(jobs_payload, message):
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": ARTIFACT_CREATED}
    responses = [_source_run_payload(), jobs_payload]

    def get(_url, headers, timeout, **kwargs):
        return _github_response(responses.pop(0), url=_url)

    with pytest.raises(ValueError, match=message):
        verify_source_run(
            archive,
            quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            token="synthetic-github-token",
            get=get,
        )


@pytest.mark.parametrize(
    ("artifact_created", "quote_time", "message"),
    [
        (
            datetime(2026, 10, 18, 6, 0, 9, tzinfo=timezone.utc),
            datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            "not created inside its verified job",
        ),
        (
            datetime(2026, 10, 18, 6, 32, 1, tzinfo=timezone.utc),
            datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            "not created inside its verified job",
        ),
        (
            ARTIFACT_CREATED,
            datetime(2026, 10, 18, 6, 32, tzinfo=timezone.utc),
            "did not finish strictly before quote",
        ),
    ],
)
def test_verify_source_run_requires_artifact_inside_job_and_job_before_quote(
    artifact_created, quote_time, message
):
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": artifact_created}
    responses = [_source_run_payload(), _source_jobs_payload()]

    def get(_url, headers, timeout, **kwargs):
        return _github_response(responses.pop(0), url=_url)

    with pytest.raises(ValueError, match=message):
        verify_source_run(
            archive, quote_time=quote_time,
            token="synthetic-github-token", get=get,
        )


def test_verify_source_run_rejects_missing_or_naive_artifact_timestamp():
    quote_time = datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)
    for artifact_created in (None, datetime(2026, 10, 18, 6, 31)):
        archive = {"run_id": 123, "head_sha": HEAD, "created_at": artifact_created}
        responses = [_source_run_payload(), _source_jobs_payload()]

        def get(_url, headers, timeout, **kwargs):
            return _github_response(responses.pop(0), url=_url)

        with pytest.raises(ValueError, match="timezone-aware"):
            verify_source_run(
                archive, quote_time=quote_time,
                token="synthetic-github-token", get=get,
            )


def test_verify_source_run_rejects_missing_or_naive_quote_time_before_network():
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": ARTIFACT_CREATED}
    calls = []
    for quote_time in (None, datetime(2026, 10, 19, 5, 40)):
        with pytest.raises(ValueError, match="timezone-aware"):
            verify_source_run(
                archive, quote_time=quote_time,
                token="synthetic-github-token",
                get=lambda *args, **kwargs: calls.append((args, kwargs)),
            )
    assert calls == []


def test_verify_source_run_rejects_missing_or_invalid_source_job_timestamps():
    archive = {"run_id": 123, "head_sha": HEAD, "created_at": ARTIFACT_CREATED}
    quote_time = datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)
    for job in (
        _source_job_payload(completed_at=None),
        _source_job_payload(started_at="not-a-time"),
        _source_job_payload(created_at=None),
    ):
        responses = [_source_run_payload(), _source_jobs_payload(job)]

        def get(_url, headers, timeout, **kwargs):
            return _github_response(responses.pop(0), url=_url)

        with pytest.raises(ValueError, match="timestamps are missing or invalid"):
            verify_source_run(
                archive, quote_time=quote_time,
                token="synthetic-github-token", get=get,
            )


def test_current_form_source_workflow_and_capture_script_constants_match_git_blobs():
    root = Path(__file__).resolve().parents[1]

    def git_blob_sha1(path):
        data = (root / path).read_bytes()
        header = b"blob " + str(len(data)).encode("ascii") + bytes([0])
        return hashlib.sha1(header + data).hexdigest()

    assert git_blob_sha1(SOURCE_WORKFLOW_PATH) == EXPECTED_CURRENT_FORM_SOURCE_WORKFLOW_BLOB_SHA1
    assert (
        git_blob_sha1(SOURCE_CAPTURE_SCRIPT_PATH)
        == EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1
    )


def test_current_form_v2_scores_only_future_quote_with_prequote_source_and_stays_no_bet(tmp_path):
    raw, archives = make_archive()
    report = prepare_forward_capture(
        [quote()], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda artifact_id: raw,
        verify_parent_run=valid_parent,
        quote_capture_runs=valid_quote_capture_runs(quote()),
        current_gate_identities=synthetic_current_gate_identities(),
        write_sources_to=tmp_path,
    )
    assert report["quotes_seen"] == 1
    assert report["v2_current_form_shadow_captured"] == 1
    row = report["rows"][0]
    assert row["status"] == "CURRENT_FORM_V2_SHADOW_CAPTURED_PREKICKOFF"
    assert row["quote_row_created_at_utc"] == quote()["created_at"]
    preview = row["v2_preview"]
    assert preview["model_candidate_sha256"] == FROZEN_SHA
    assert preview["eligible_for_current_form_forward_shadow"] is True
    assert preview["eligible_for_frozen_prospective_cohort"] is False
    assert preview["no_bet"] is True
    assert preview["observed_frozen_feature_count"] == 19
    assert preview["median_imputed_frozen_feature_count"] == 0
    assert preview["market_1x2"] == pytest.approx(preview["active_market_fallback_1x2"])
    assert sum(preview["shadow_v2_residual_1x2"]) == pytest.approx(1.0)
    assert row["source_age_at_quote_seconds"] < 24 * 60 * 60
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False
    assert report["target_outcome_evaluation_gate_open"] is False
    assert report["model_refit_or_selection"] is False
    assert report["production_or_supabase_writes"] == 0
    assert report["paid_provider_calls"] == 0
    assert len(list(tmp_path.glob("current-form-source-artifact-*.zip"))) == 1


@pytest.mark.parametrize(
    ("created_at", "message"),
    [
        (None, "missing created_at"),
        ("2026-10-19T05:29:59Z", "persisted at or before declared snapshot time"),
        ("2026-10-19T05:30:00Z", "persisted at or before declared snapshot time"),
        ("2026-10-19T05:40:01Z", "persisted after capture clock"),
        ("2026-10-19T18:00:00Z", "persisted at or after kickoff"),
    ],
)
def test_current_form_rejects_bad_persistence_before_any_source_io_or_output(
    created_at, message, tmp_path
):
    raw, archives = make_archive()
    item = quote()
    if created_at is None:
        del item["created_at"]
    else:
        item["created_at"] = created_at
    calls = []
    output_dir = tmp_path / "must-not-be-created"
    with pytest.raises(ValueError, match=message):
        prepare_forward_capture(
            [item], archives,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda _artifact_id: calls.append("load") or raw,
            verify_parent_run=lambda archive, *, quote_time: (
                calls.append("parent") or valid_parent(archive, quote_time=quote_time)
            ),
            write_sources_to=output_dir,
        )
    assert calls == []
    assert not output_dir.exists()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("away_team", "Roma"),
        ("commence_time_utc", "2026-10-19T20:00:00Z"),
    ],
)
def test_current_form_rejects_conflicting_event_id_fixture_before_source_io_or_output(
    field, value, tmp_path
):
    raw, archives = make_archive()
    first = quote()
    conflicting = quote()
    conflicting[field] = value
    calls = []
    output_dir = tmp_path / "must-not-be-created"
    with pytest.raises(ValueError, match="conflicting current-form fixture identity for event_id"):
        prepare_forward_capture(
            [first, conflicting], archives,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda _artifact_id: calls.append("load") or raw,
            verify_parent_run=lambda archive, *, quote_time: (
                calls.append("parent") or valid_parent(archive, quote_time=quote_time)
            ),
            write_sources_to=output_dir,
        )
    assert calls == []
    assert not output_dir.exists()


def test_current_form_rejects_identical_home_away_before_source_io():
    raw, archives = make_archive()
    item = quote()
    item["away_team"] = item["home_team"]
    calls = []
    with pytest.raises(ValueError, match="identical home/away team identities"):
        prepare_forward_capture(
            [item], archives,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda _artifact_id: calls.append("load") or raw,
            verify_parent_run=lambda archive, *, quote_time: (
                calls.append("parent") or valid_parent(archive, quote_time=quote_time)
            ),
        )
    assert calls == []



def test_current_form_quote_requires_a_successful_pinned_collector_run_after_source_parent():
    raw, archives = make_archive()
    calls = []
    report = prepare_forward_capture(
        [quote()], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: calls.append("load") or raw,
        verify_parent_run=lambda archive, *, quote_time: (
            calls.append("parent") or valid_parent(archive, quote_time=quote_time)
        ),
        quote_capture_runs=[],
    )
    assert report["v2_current_form_shadow_captured"] == 0
    assert report["blocked"]["QUOTE_CAPTURE_RUN_UNVERIFIED"] == 1
    assert report["rows"][0]["status"] == "QUOTE_CAPTURE_RUN_UNVERIFIED"
    assert calls == ["parent"]


def test_current_form_rejects_quote_collector_workflow_yaml_sha_tampering():
    raw, archives = make_archive()
    run = valid_quote_capture_runs(quote())[0]
    run["workflow_blob_sha1"] = "0" * 40
    with pytest.raises(ValueError, match="frozen YAML SHA"):
        prepare_forward_capture(
            [quote()], archives,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda _artifact_id: raw,
            verify_parent_run=valid_parent,
            quote_capture_runs=[run],
        )


def test_current_form_collector_job_must_start_after_source_parent_completion():
    raw, archives = make_archive()
    run = valid_quote_capture_runs(quote())[0]
    source_completed = datetime.fromisoformat(PARENT_COMPLETED)
    run["run_created_at"] = source_completed - timedelta(minutes=2)
    run["run_started_at"] = source_completed - timedelta(minutes=1)
    run["job_created_at"] = source_completed - timedelta(seconds=30)
    run["job_started_at"] = source_completed - timedelta(seconds=10)
    run["job_completed_at"] = datetime(2026, 10, 19, 5, 31, tzinfo=timezone.utc)
    report = prepare_forward_capture(
        [quote()], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=valid_parent,
        quote_capture_runs=[run],
    )
    assert report["v2_current_form_shadow_captured"] == 0
    assert report["blocked"]["QUOTE_CAPTURE_RUN_UNVERIFIED"] == 1
    assert report["rows"][0]["status"] == "QUOTE_CAPTURE_RUN_UNVERIFIED"


def test_real_archive_verification_is_reported_even_without_any_fresh_quote(tmp_path):
    raw, archives = make_archive()
    report = verify_latest_source_archive(
        archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda artifact_id: raw,
        verify_parent_run=valid_parent,
        write_sources_to=tmp_path,
    )
    assert report["status"] == "VERIFIED"
    assert report["verified"] is True
    assert report["artifact_id"] == 9876
    assert report["artifact_sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["feature_input_gate_count"] == 30
    assert report["historical_old_season_file_count"] == 10
    assert report["source_file_count"] == 11
    assert report["current_season_history_rows"] == 30
    assert report["fresh_for_new_quote"] is True
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False
    assert report["paid_provider_calls"] == report["supabase_writes"] == 0
    assert len(list(tmp_path.glob("current-form-source-artifact-*.zip"))) == 1


def test_missing_source_artifact_is_explicitly_reported_without_reading_outcomes():
    report = verify_latest_source_archive(
        [],
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: (_ for _ in ()).throw(
            AssertionError("no source artifact should be downloaded")
        ),
        verify_parent_run=valid_parent,
    )
    assert report["status"] == "NO_SOURCE_ARCHIVE"
    assert report["verified"] is False
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False


def test_precontract_quote_is_never_backfilled_from_a_later_source_archive():
    raw, archives = make_archive()
    old_quote = quote(
        snapshot="2026-10-13T14:00:00Z",
        kickoff="2026-10-25T18:00:00Z",
    )
    report = prepare_forward_capture(
        [old_quote], archives,
        as_of_utc=datetime(2026, 10, 14, 10, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: (_ for _ in ()).throw(
            AssertionError("a later source archive must never be downloaded for an earlier quote")
        ),
        verify_parent_run=valid_parent,
    )
    assert report["v2_current_form_shadow_captured"] == 0
    assert report["blocked"]["NO_EARLIER_SOURCE_ARCHIVE"] == 1
    assert report["rows"][0]["status"] == "NO_EARLIER_SOURCE_ARCHIVE"


def test_source_archive_digest_tampering_fails_closed():
    raw, archives = make_archive()
    with pytest.raises(ValueError, match="artifact SHA256 mismatch"):
        prepare_forward_capture(
            [quote()], archives,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda _artifact_id: raw + b"tampered",
            verify_parent_run=valid_parent,
            quote_capture_runs=valid_quote_capture_runs(quote()),
        )


def test_current_form_quote_cannot_contain_target_outcome_fields():
    raw, archives = make_archive()
    malicious = {**quote(), "result": "H"}
    with pytest.raises(ValueError, match="outcomes or settlement fields forbidden"):
        prepare_forward_capture(
            [malicious], archives,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda _artifact_id: raw,
            verify_parent_run=valid_parent,
        )


def test_current_form_source_older_than_24h_at_quote_is_blocked():
    raw, archives = make_archive()
    # Source was observed on Oct 18 at 06:25, while the quote is later than 24h.
    stale_quote = quote(snapshot="2026-10-19T07:00:00Z", kickoff="2026-10-19T18:00:00Z")
    report = prepare_forward_capture(
        [stale_quote], archives,
        as_of_utc=datetime(2026, 10, 19, 7, 5, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=valid_parent,
        quote_capture_runs=valid_quote_capture_runs(stale_quote),
    )
    assert report["v2_current_form_shadow_captured"] == 0
    assert report["blocked"]["SOURCE_ARCHIVE_TOO_OLD"] == 1
    assert report["rows"][0]["status"] == "SOURCE_ARCHIVE_TOO_OLD"


def test_unverified_parent_cannot_admit_quote():
    raw, archives = make_archive()
    report = prepare_forward_capture(
        [quote()], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=lambda *_args, **_kwargs: (_ for _ in ()).throw(
            ValueError("parent run not verified")
        ),
    )
    assert report["v2_current_form_shadow_captured"] == 0
    assert report["blocked"]["SOURCE_PARENT_UNVERIFIED"] == 1
    assert report["rows"][0]["status"] == "SOURCE_PARENT_UNVERIFIED"




def test_current_form_forward_cli_reads_saved_supabase_quotes_only_after_source_preflight(
    monkeypatch, tmp_path
):
    import sys
    import serie_a_v2_current_form_forward_capture as forward_module

    output = tmp_path / "forward.json"
    sources = tmp_path / "sources"
    raw, archives = make_archive()
    archive = archives[0]
    now = datetime.now(timezone.utc)
    parent = valid_parent(archive, quote_time=now)
    saved_quote = quote(
        snapshot=(now - timedelta(hours=1)).isoformat().replace("+00:00", "Z"),
        kickoff=(now + timedelta(hours=6)).isoformat().replace("+00:00", "Z"),
    )
    calls = []
    client = object()
    fake_supabase = ModuleType("supabase")
    fake_supabase.create_client = lambda *_args, **_kwargs: client

    monkeypatch.setenv("GITHUB_REPOSITORY", forward_module.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-read-only-token")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "synthetic")
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_current_form_forward_capture.py", "--output", str(output),
        "--sources-output-dir", str(sources),
    ])
    monkeypatch.setitem(sys.modules, "supabase", fake_supabase)
    monkeypatch.setattr(forward_module, "MAX_SOURCE_AGE", timedelta(days=365))
    monkeypatch.setattr(forward_module, "discover_archives", lambda **_kwargs: archives)

    def verify_source(*_args, **_kwargs):
        calls.append("source_verified")
        return {
            "status": "VERIFIED", "verified": True, "fresh_for_new_quote": True,
            "artifact_id": archive["artifact_id"], "parent_run": parent,
        }

    def read_identities(_client, *, now):
        calls.append("identity_gate")
        return synthetic_current_gate_identities()

    def read_saved_quotes(_client, *, now):
        calls.append("saved_quotes")
        return [saved_quote]

    monkeypatch.setattr(forward_module, "verify_latest_source_archive", verify_source)
    monkeypatch.setattr(forward_module, "get_archive", lambda *_args, **_kwargs: raw)
    monkeypatch.setattr(forward_module, "read_current_gate_identities", read_identities)
    monkeypatch.setattr(forward_module, "fetch_saved_upcoming_serie_a_quotes", read_saved_quotes)
    monkeypatch.setattr(
        forward_module, "discover_quote_capture_runs",
        lambda **_kwargs: pytest.fail("paid odds-snapshot workflow discovery must not run"),
    )

    forward_module.main()
    report = json.loads(output.read_text(encoding="utf-8"))
    assert calls == ["source_verified", "identity_gate", "saved_quotes"]
    assert report["quote_read_skipped"] is False
    assert report["quote_read_skip_reason"] is None
    assert report["quotes_read_from_supabase"] == 1
    assert report["quote_capture_runs_verified_after_source"] == 0
    assert report["quote_read_mode"] == "SAVED_SUPABASE_QUOTES_AFTER_SOURCE_PREFLIGHT"
    assert report["quotes_seen"] == 1
    assert report["v2_current_form_shadow_captured"] == 1
    assert report["rows"][0]["quote_provenance_mode"] == "SAVED_SUPABASE_ROW_TIMESTAMPS"
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False



def test_current_form_forward_cli_skips_collector_discovery_and_supabase_when_source_is_stale(
    monkeypatch, tmp_path
):
    import builtins
    import sys
    import serie_a_v2_current_form_forward_capture as forward_module

    output = tmp_path / "forward.json"
    sources = tmp_path / "sources"
    raw, archives = make_archive()
    archive = archives[0]
    parent = valid_parent(archive, quote_time=datetime.now(timezone.utc))
    monkeypatch.setenv("GITHUB_REPOSITORY", forward_module.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-read-only-token")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "synthetic")
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(
        sys, "argv",
        ["serie_a_v2_current_form_forward_capture.py", "--output", str(output),
         "--sources-output-dir", str(sources)],
    )
    monkeypatch.setattr(forward_module, "discover_archives", lambda **_kwargs: archives)
    monkeypatch.setattr(
        forward_module, "verify_latest_source_archive",
        lambda *_args, **_kwargs: {
            "status": "VERIFIED", "verified": True, "fresh_for_new_quote": False,
            "artifact_id": archive["artifact_id"], "parent_run": parent,
        },
    )
    monkeypatch.setattr(
        forward_module, "discover_quote_capture_runs",
        lambda **_kwargs: pytest.fail("collector catalog must not be queried for a stale source"),
    )
    monkeypatch.setattr(
        forward_module, "fetch_saved_upcoming_serie_a_quotes",
        lambda *_args, **_kwargs: pytest.fail("saved quotes must not be read for a stale source"),
    )
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "supabase":
            raise AssertionError("Supabase must not be imported for a stale source archive")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    forward_module.main()
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["quote_read_skipped"] is True
    assert report["quote_read_skip_reason"] == "SOURCE_ARCHIVE_NOT_FRESH"
    assert report["quotes_read_from_supabase"] == 0
    assert report["quote_capture_runs_verified_after_source"] == 0
    assert report["quotes_seen"] == 0
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False


def test_current_form_forward_cli_holds_before_archive_or_supabase_access(monkeypatch, tmp_path):
    import builtins
    import sys
    import serie_a_v2_current_form_forward_capture as forward_module

    output = tmp_path / "forward.json"
    sources = tmp_path / "sources"
    monkeypatch.setenv("GITHUB_REPOSITORY", forward_module.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-read-only-token")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "synthetic")
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setattr(
        sys, "argv",
        ["serie_a_v2_current_form_forward_capture.py", "--output", str(output),
         "--sources-output-dir", str(sources)],
    )
    monkeypatch.setattr(
        forward_module, "discover_archives",
        lambda **_kwargs: pytest.fail("archive discovery must not run while live access is held"),
    )
    monkeypatch.setattr(
        forward_module, "verify_latest_source_archive",
        lambda *_args, **_kwargs: pytest.fail("source verification must not run while live access is held"),
    )
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "supabase":
            raise AssertionError("Supabase must not be imported while current-form access is held")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"):
        forward_module.main()
    assert not output.exists()
    assert not sources.exists()

    # Even an explicitly enabled flag must pass the exact private-repository
    # preflight before source artifacts, Supabase, or saved quotes are touched.
    events = []
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    def reject_public_repository():
        events.append("inference_private_preflight")
        raise PermissionError("exact repository is public")

    monkeypatch.setattr(direct_access, "require_v2_inference_access", reject_public_repository)
    with pytest.raises(PermissionError, match="exact repository is public"):
        forward_module.main()
    assert events == ["inference_private_preflight"]
    assert not output.exists()
    assert not sources.exists()


class _UntouchableForwardInput:
    def __iter__(self):
        raise AssertionError("caller input was inspected before provider-rights preflight")

    def __bool__(self):
        raise AssertionError("caller input truthiness was inspected before provider-rights preflight")

    def __len__(self):
        raise AssertionError("caller input length was inspected before provider-rights preflight")

    def get(self, *_args, **_kwargs):
        raise AssertionError("caller mapping was inspected before provider-rights preflight")


def test_current_form_forward_direct_helpers_require_owner_hold_before_rights_or_inputs(monkeypatch):
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setattr(
        direct_access, "require_v2_source_capture_access",
        lambda: pytest.fail("provider source rights must not be read while owner live-access is held"),
    )
    monkeypatch.setattr(
        direct_access, "require_v2_inference_access",
        lambda: pytest.fail("provider inference rights must not be read while owner live-access is held"),
    )
    untouched = _UntouchableForwardInput()
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"):
        forward_module.prepare_forward_capture(
            untouched, untouched,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda *_args, **_kwargs: pytest.fail("archive callback ran while live access was held"),
            verify_parent_run=lambda *_args, **_kwargs: pytest.fail("parent callback ran while live access was held"),
        )


def test_current_form_forward_rejects_noncanonical_context_before_provider_rights(monkeypatch):
    cases = [
        ("untrusted/fork", "refs/heads/main", "original GitHub repository"),
        ("MaksimBlud/football-ai", "refs/heads/research/untrusted", "run from main"),
    ]
    for repository, ref, message in cases:
        monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
        monkeypatch.setenv("GITHUB_REPOSITORY", repository)
        monkeypatch.setenv("GITHUB_REF", ref)
        monkeypatch.setattr(
            direct_access, "require_v2_source_capture_access",
            lambda: pytest.fail("provider source rights must not be checked outside canonical main"),
        )
        monkeypatch.setattr(
            direct_access, "require_v2_inference_access",
            lambda: pytest.fail("provider inference rights must not be checked outside canonical main"),
        )
        untouched = _UntouchableForwardInput()
        with pytest.raises(RuntimeError, match=message):
            forward_module.prepare_forward_capture(
                untouched, untouched,
                as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
                load_archive=lambda *_args, **_kwargs: pytest.fail("archive callback ran outside canonical main"),
                verify_parent_run=lambda *_args, **_kwargs: pytest.fail("parent callback ran outside canonical main"),
            )


@pytest.mark.parametrize(
    ("blocked_scope", "expected_calls"),
    [
        ("source_capture", ["source_capture"]),
        ("inference", ["source_capture", "inference"]),
    ],
)
def test_current_form_prepare_requires_both_provider_scopes_before_quotes_or_callbacks(
    monkeypatch, tmp_path, blocked_scope, expected_calls
):
    calls = []

    def source_rights():
        calls.append("source_capture")
        if blocked_scope == "source_capture":
            raise PermissionError("source capture rights unresolved")
        return {"scope_status": "SYNTHETIC_TEST_ONLY"}

    def inference_rights():
        calls.append("inference")
        if blocked_scope == "inference":
            raise PermissionError("frozen inference rights unresolved")
        return {"scope_status": "SYNTHETIC_TEST_ONLY"}

    monkeypatch.setattr(direct_access, "require_v2_source_capture_access", source_rights)
    monkeypatch.setattr(direct_access, "require_v2_inference_access", inference_rights)
    output_dir = tmp_path / "must-not-be-created"

    with pytest.raises(PermissionError, match="rights unresolved"):
        forward_module.prepare_forward_capture(
            _UntouchableForwardInput(),
            _UntouchableForwardInput(),
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda *_args, **_kwargs: pytest.fail("archive callback ran before rights"),
            verify_parent_run=lambda *_args, **_kwargs: pytest.fail("parent callback ran before rights"),
            write_sources_to=output_dir,
        )

    assert calls == expected_calls
    assert not output_dir.exists()


def test_current_form_artifact_discovery_and_download_require_provider_rights_before_network(monkeypatch):
    calls = []
    network_calls = []

    def denied_source_rights():
        calls.append("source_capture")
        raise PermissionError("source capture rights unresolved")

    monkeypatch.setattr(direct_access, "require_v2_source_capture_access", denied_source_rights)
    monkeypatch.setattr(
        direct_access, "require_v2_inference_access",
        lambda: pytest.fail("inference rights checked after source rights were denied"),
    )

    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module.discover_archives(
            token="synthetic-token",
            get=lambda *args, **kwargs: network_calls.append((args, kwargs)),
        )
    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module.get_archive(
            123,
            token="synthetic-token",
            get=lambda *args, **kwargs: network_calls.append((args, kwargs)),
        )

    assert calls == ["source_capture", "source_capture"]
    assert network_calls == []


def test_current_form_archive_parsing_and_parent_verification_require_rights_before_inputs(monkeypatch):
    def denied_source_rights():
        raise PermissionError("source capture rights unresolved")

    monkeypatch.setattr(direct_access, "require_v2_source_capture_access", denied_source_rights)
    monkeypatch.setattr(
        direct_access, "require_v2_inference_access",
        lambda: pytest.fail("inference rights checked after source rights were denied"),
    )
    untouched = _UntouchableForwardInput()

    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module.verify_and_load_archive(untouched, untouched, untouched)
    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module.verify_source_run(
            untouched,
            quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            token="synthetic-token",
            get=lambda *_args, **_kwargs: pytest.fail("GitHub API was called before rights"),
        )
    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module.verify_latest_source_archive(
            untouched,
            as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
            load_archive=lambda *_args, **_kwargs: pytest.fail("archive callback ran before rights"),
            verify_parent_run=lambda *_args, **_kwargs: pytest.fail("parent callback ran before rights"),
        )


def test_current_form_forward_cli_requires_provider_rights_before_argument_or_credential_access(monkeypatch):
    def denied_source_rights():
        raise PermissionError("source capture rights unresolved")

    monkeypatch.setattr(direct_access, "require_v2_source_capture_access", denied_source_rights)
    monkeypatch.setattr(
        direct_access, "require_v2_inference_access",
        lambda: pytest.fail("inference rights checked after source rights were denied"),
    )

    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module.main()


def test_current_form_github_json_and_component_blob_helpers_require_rights_before_network_or_cache(monkeypatch):
    calls = []
    network_calls = []
    cache_calls = []

    def denied_source_rights():
        calls.append("source_capture")
        raise PermissionError("source capture rights unresolved")

    def forbidden_get(*_args, **_kwargs):
        network_calls.append(True)
        raise AssertionError("GitHub metadata HTTP ran before provider-rights preflight")

    class ForbiddenCache:
        def __contains__(self, _key):
            cache_calls.append(True)
            raise AssertionError("source-component cache was inspected before provider-rights preflight")

    monkeypatch.setattr(direct_access, "require_v2_source_capture_access", denied_source_rights)
    monkeypatch.setattr(
        direct_access, "require_v2_inference_access",
        lambda: pytest.fail("inference rights must not be checked after source rights are denied"),
    )

    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module._github_json(
            "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts",
            token="synthetic-token",
            get=forbidden_get,
        )
    with pytest.raises(PermissionError, match="source capture rights unresolved"):
        forward_module._verify_source_component_blob(
            "workflow.yml",
            "a" * 40,
            head_sha=HEAD,
            token="synthetic-token",
            get=forbidden_get,
            blob_cache=ForbiddenCache(),
            component="test component",
        )

    assert calls == ["source_capture", "source_capture"]
    assert network_calls == []
    assert cache_calls == []


def test_unchecked_current_form_forward_helpers_require_internal_capability_before_http_or_cache():
    network_calls = []
    cache_calls = []

    def forbidden_get(*_args, **_kwargs):
        network_calls.append(True)
        raise AssertionError("GitHub metadata HTTP ran without the forward orchestrator capability")

    class ForbiddenCache:
        def __contains__(self, _key):
            cache_calls.append(True)
            raise AssertionError("source-component cache was inspected without the forward capability")

    with pytest.raises(PermissionError, match="unchecked current-form forward helper is internal"):
        forward_module._github_json_unchecked(
            "https://api.github.com/repos/MaksimBlud/football-ai/actions/artifacts",
            token="synthetic-token",
            get=forbidden_get,
        )
    with pytest.raises(PermissionError, match="unchecked current-form forward helper is internal"):
        forward_module._verify_source_component_blob_unchecked(
            "workflow.yml",
            "a" * 40,
            head_sha=HEAD,
            token="synthetic-token",
            get=forbidden_get,
            blob_cache=ForbiddenCache(),
            component="test component",
        )

    assert network_calls == []
    assert cache_calls == []



def test_current_form_quote_reader_uses_only_saved_row_reader_after_internal_preflight(monkeypatch):
    calls = []
    client = object()
    now = datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)

    def fake_reader(received_client, *, now):
        calls.append((received_client, now))
        return []

    monkeypatch.setattr(
        forward_module, "fetch_saved_upcoming_serie_a_quotes", fake_reader
    )
    assert forward_module._fetch_saved_quotes_after_source_preflight(
        client, now=now, _authorization=forward_module._FORWARD_INTERNAL_AUTHORITY
    ) == []
    assert calls == [(client, now)]

    calls.clear()
    with pytest.raises(PermissionError, match="unchecked current-form forward helper"):
        forward_module._fetch_saved_quotes_after_source_preflight(client, now=now)
    assert calls == []


def test_current_form_main_calls_capability_reader_only_after_source_preflight():
    source = Path(forward_module.__file__).read_text(encoding="utf-8")
    main = source[source.index("def main()"):]
    assert "quotes = _fetch_saved_quotes_after_source_preflight(" in main
    assert "_authorization=_FORWARD_INTERNAL_AUTHORITY" in main
    assert main.index("verify_latest_source_archive(") < main.index(
        "_fetch_saved_quotes_after_source_preflight("
    )



def test_current_form_archive_rejects_inconsistent_metadata_identity_attestation():
    raw, archives = make_archive()
    files = {}
    with zipfile.ZipFile(BytesIO(raw), "r") as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    manifest = json.loads(files[MANIFEST_FILENAME])
    manifest["feature_source_gate"]["metadata_event_identity_sha256"] = "0" * 64
    files[MANIFEST_FILENAME] = (json.dumps(manifest, sort_keys=True) + "\n").encode()
    bio = BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, body in files.items():
            archive.writestr(name, body)
    altered = bio.getvalue()
    metadata = {**archives[0], "sha256": hashlib.sha256(altered).hexdigest()}

    with pytest.raises(ValueError, match="fixture identity attestation"):
        forward_module.verify_and_load_archive(
            altered,
            metadata,
            valid_parent(metadata, quote_time=datetime(2026, 10, 19, 5, 30, tzinfo=timezone.utc)),
        )


def test_current_form_source_artifact_catalog_rejects_truncated_page_before_parent_lookup(monkeypatch):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)

    url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"

    body = json.dumps({"total_count": 150, "artifacts": [{} for _ in range(50)]}).encode("utf-8")

    class Response:
        status_code = 200
        history = []

        def __init__(self):
            self.url = url
            self.headers = {
                "Content-Type": "application/json",
                "Content-Encoding": "identity",
                "Content-Length": str(len(body)),
            }
            self.closed = False

        def raise_for_status(self): pass
        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            yield body
        def close(self): self.closed = True
    calls = []

    def get(requested_url, headers, timeout, **kwargs):
        calls.append(requested_url)
        assert requested_url == url
        return Response()

    with pytest.raises(ValueError, match="pagination is incomplete"):
        forward_module.discover_archives(token="test-token", get=get)
    assert calls == [url]


def test_current_form_source_artifact_catalog_rejects_duplicate_ids_across_pages(monkeypatch):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)

    first_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    second_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=2"

    class Response:
        status_code = 200
        history = []

        def __init__(self, data, response_url):
            self.url = response_url
            self.body = json.dumps(data, separators=(",", ":")).encode("utf-8")
            self.headers = {
                "Content-Type": "application/json",
                "Content-Encoding": "identity",
                "Content-Length": str(len(self.body)),
            }
            self.closed = False

        def raise_for_status(self): pass
        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            yield self.body
        def close(self): self.closed = True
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
        return Response(pages[url], url)

    with pytest.raises(ValueError, match="duplicate current-form artifact catalog id"):
        forward_module.discover_archives(token="synthetic-token", get=get)
    assert calls == [first_url, second_url]

@pytest.mark.parametrize(
    ("repository", "ref", "message"),
    [
        ("attacker/football-ai", "refs/heads/main", "original GitHub repository"),
        ("MaksimBlud/football-ai", "refs/heads/research/untrusted", "refs/heads/main"),
    ],
)
def test_current_form_source_archive_download_rejects_noncanonical_context_before_rights_or_http(monkeypatch, repository, ref, message):
    calls = []
    monkeypatch.setenv("GITHUB_REPOSITORY", repository)
    monkeypatch.setenv("GITHUB_REF", ref)
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: calls.append("rights"))
    with pytest.raises(RuntimeError, match=message):
        forward_module.get_archive(123, token="synthetic-token", get=lambda *_args, **_kwargs: calls.append("http"))
    assert calls == []


def test_current_form_get_archive_uses_validated_bare_redirect_and_bounded_stream(monkeypatch):
    raw = b"PK\\x03\\x04synthetic-current-form-archive"
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/123/zip"
    location = (
        "https://productionresultssa1.blob.core.windows.net/"
        "actions-results/synthetic/archive.zip?sig=synthetic-signature"
    )

    class ApiResponse:
        status_code = 302
        url = api_url
        history = ()
        headers = {"Location": location}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def close(self):
            self.closed = True

    class StorageResponse:
        status_code = 200
        url = location
        history = ()
        headers = {"Content-Length": str(len(raw))}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            yield raw

        def close(self):
            self.closed = True

    api_response = ApiResponse()
    storage_response = StorageResponse()
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        if url == api_url:
            return api_response
        if url == location:
            return storage_response
        pytest.fail("unexpected artifact download URL")

    assert forward_module.get_archive(123, token="synthetic-token", get=fake_get) == raw
    assert len(calls) == 2
    assert calls[0][0] == api_url
    assert calls[0][1]["allow_redirects"] is False
    assert calls[0][1]["stream"] is True
    assert calls[0][1]["headers"]["Authorization"] == "Bearer synthetic-token"
    assert calls[1][0] == location
    assert calls[1][1]["allow_redirects"] is False
    assert calls[1][1]["stream"] is True
    assert "headers" not in calls[1][1]
    assert api_response.closed is True
    assert storage_response.closed is True


def test_current_form_get_archive_rejects_untrusted_redirect_before_storage_request():
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/123/zip"

    class ApiResponse:
        status_code = 302
        url = api_url
        history = ()
        headers = {"Location": "https://evil.example/attacker.zip?sig=x"}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def close(self):
            self.closed = True

    api_response = ApiResponse()
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return api_response

    with pytest.raises(ValueError, match="redirect origin or URL shape is not allowed"):
        forward_module.get_archive(123, token="synthetic-token", get=fake_get)

    assert calls == [api_url]
    assert api_response.closed is True


def test_current_form_get_archive_rejects_oversized_content_length_before_body_read(monkeypatch):
    monkeypatch.setattr(forward_module, "MAX_ARCHIVE_BYTES", 128)
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/123/zip"
    location = (
        "https://productionresultssa1.blob.core.windows.net/"
        "actions-results/synthetic/large.zip?sig=synthetic-signature"
    )

    class ApiResponse:
        status_code = 302
        url = api_url
        history = ()
        headers = {"Location": location}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def close(self):
            self.closed = True

    class StorageResponse:
        status_code = 200
        url = location
        history = ()
        headers = {"Content-Length": "129"}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            pytest.fail("oversized Content-Length must be rejected before body read")

        def close(self):
            self.closed = True

    api_response = ApiResponse()
    storage_response = StorageResponse()
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return api_response if url == api_url else storage_response

    with pytest.raises(ValueError, match="exceeds byte limit"):
        forward_module.get_archive(123, token="synthetic-token", get=fake_get)

    assert calls == [api_url, location]
    assert api_response.closed is True
    assert storage_response.closed is True


def test_current_form_get_archive_stops_chunked_body_at_first_excess_chunk(monkeypatch):
    max_bytes = 70_000
    monkeypatch.setattr(forward_module, "MAX_ARCHIVE_BYTES", max_bytes)
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/123/zip"
    location = (
        "https://productionresultssa1.blob.core.windows.net/"
        "actions-results/synthetic/chunked.zip?sig=synthetic-signature"
    )
    expected_chunks = max_bytes // (64 * 1024) + 1
    state = {"yielded": 0}

    class ApiResponse:
        status_code = 302
        url = api_url
        history = ()
        headers = {"Location": location}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def close(self):
            self.closed = True

    class StorageResponse:
        status_code = 200
        url = location
        history = ()
        headers = {}

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            for _ in range(expected_chunks + 3):
                state["yielded"] += 1
                yield b"x" * chunk_size

        def close(self):
            self.closed = True

    api_response = ApiResponse()
    storage_response = StorageResponse()

    def fake_get(url, **kwargs):
        return api_response if url == api_url else storage_response

    with pytest.raises(ValueError, match="exceeds byte limit"):
        forward_module.get_archive(123, token="synthetic-token", get=fake_get)

    assert state["yielded"] == expected_chunks
    assert api_response.closed is True
    assert storage_response.closed is True


@pytest.mark.parametrize(
    ("status_code", "response_url", "history"),
    [
        (302, f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1", []),
        (200, "https://attacker.example/forged-github-metadata", [object()]),
        (200, f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1", [object()]),
        (200, None, []),
    ],
)
def test_current_form_github_metadata_rejects_redirects_and_noncanonical_responses(
    monkeypatch, status_code, response_url, history
):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)
    requested_url = f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"

    class Response:
        def __init__(self):
            self.status_code = status_code
            self.url = response_url
            self.history = history
            self.headers = {"Content-Type": "application/json", "Content-Encoding": "identity"}
            self.closed = False

        def raise_for_status(self):
            raise AssertionError("invalid metadata response must fail before status parsing")

        def iter_content(self, *, chunk_size):
            raise AssertionError("invalid metadata response must not be read")

        def close(self):
            self.closed = True

    calls = []

    def fake_get(url, *, headers, timeout, **kwargs):
        calls.append((url, timeout, kwargs))
        return Response()

    with pytest.raises(ValueError, match="exact HTTP 200 without redirects"):
        discover_archives(token="synthetic-token", get=fake_get)

    assert len(calls) == 1
    assert calls[0][0] == requested_url
    assert calls[0][1] == 30
    assert calls[0][2] == {"allow_redirects": False, "stream": True}


def test_current_form_github_metadata_accepts_exact_nonredirected_response(monkeypatch):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)
    requested_url = f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"

    body = json.dumps({"total_count": 0, "artifacts": []}).encode("utf-8")

    class Response:
        status_code = 200
        url = requested_url
        history = []

        def __init__(self):
            self.headers = {
                "Content-Type": "application/json",
                "Content-Encoding": "identity",
                "Content-Length": str(len(body)),
            }
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            yield body

        def close(self):
            self.closed = True

    response = Response()

    calls = []

    def fake_get(url, *, headers, timeout, **kwargs):
        calls.append((url, headers, timeout, kwargs))
        return response

    assert discover_archives(token="synthetic-token", get=fake_get) == []
    assert len(calls) == 1
    assert calls[0][0] == requested_url
    assert calls[0][1]["Accept-Encoding"] == "identity"
    assert calls[0][2] == 30
    assert calls[0][3] == {"allow_redirects": False, "stream": True}
    assert response.closed is True





def test_current_form_github_metadata_streams_bounded_identity_json_and_closes_response(monkeypatch):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)
    requested_url = f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    body = json.dumps({"total_count": 0, "artifacts": []}, separators=(",", ":")).encode("utf-8")

    class Response:
        status_code = 200
        url = requested_url
        history = []

        def __init__(self):
            self.headers = {
                "Content-Type": "application/json; charset=utf-8",
                "Content-Encoding": "identity",
                "Content-Length": str(len(body)),
            }
            self.closed = False
            self.read = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            self.read = True
            yield body[:7]
            yield body[7:]

        def close(self):
            self.closed = True

    response = Response()
    calls = []

    def fake_get(url, *, headers, timeout, **kwargs):
        calls.append((url, headers, timeout, kwargs))
        return response

    assert discover_archives(token="synthetic-token", get=fake_get) == []
    assert calls[0][0] == requested_url
    assert calls[0][1]["Accept-Encoding"] == "identity"
    assert calls[0][1]["Accept"] == "application/vnd.github+json"
    assert calls[0][2] == 30
    assert calls[0][3] == {"allow_redirects": False, "stream": True}
    assert response.read is True
    assert response.closed is True


def test_current_form_github_metadata_rejects_oversized_content_length_before_body_read(monkeypatch):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)
    monkeypatch.setattr(forward_module, "MAX_GITHUB_METADATA_BYTES", 32)
    requested_url = f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"

    class Response:
        status_code = 200
        url = requested_url
        history = []
        headers = {
            "Content-Type": "application/json",
            "Content-Encoding": "identity",
            "Content-Length": "33",
        }

        def __init__(self):
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            raise AssertionError("oversized metadata must fail before body read")

        def close(self):
            self.closed = True

    response = Response()
    with pytest.raises(ValueError, match="exceeds byte limit"):
        discover_archives(
            token="synthetic-token",
            get=lambda *_args, **_kwargs: response,
        )
    assert response.closed is True


def test_current_form_github_metadata_rejects_streamed_overflow_and_content_length_mismatch(monkeypatch):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)
    monkeypatch.setattr(forward_module, "MAX_GITHUB_METADATA_BYTES", 8)
    requested_url = f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"

    class Response:
        status_code = 200
        url = requested_url
        history = []

        def __init__(self, chunks, declared_length=None):
            self.chunks = chunks
            self.headers = {
                "Content-Type": "application/json",
                "Content-Encoding": "identity",
            }
            if declared_length is not None:
                self.headers["Content-Length"] = str(declared_length)
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            yield from self.chunks

        def close(self):
            self.closed = True

    overflow = Response([b'{"a":', b'"0123456789"}'])
    with pytest.raises(ValueError, match="exceeds byte limit"):
        discover_archives(
            token="synthetic-token",
            get=lambda *_args, **_kwargs: overflow,
        )
    assert overflow.closed is True

    mismatch = Response([b'{"a":1}'], declared_length=6)
    with pytest.raises(ValueError, match="Content-Length mismatch"):
        discover_archives(
            token="synthetic-token",
            get=lambda *_args, **_kwargs: mismatch,
        )
    assert mismatch.closed is True


def test_current_form_github_metadata_rejects_compression_and_non_json_content_type_before_read(monkeypatch):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)
    requested_url = f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"

    class Response:
        status_code = 200
        url = requested_url
        history = []

        def __init__(self, headers):
            self.headers = headers
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            raise AssertionError("invalid metadata encoding/type must fail before body read")

        def close(self):
            self.closed = True

    for headers, message in [
        ({"Content-Type": "application/json", "Content-Encoding": "gzip"}, "content encoding is not identity"),
        ({"Content-Type": "text/plain", "Content-Encoding": "identity"}, "not application/json"),
    ]:
        response = Response(headers)
        with pytest.raises(ValueError, match=message):
            discover_archives(
                token="synthetic-token",
                get=lambda *_args, **_kwargs: response,
            )
        assert response.closed is True


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (b"\\xff", "not valid UTF-8 JSON"),
        (b"[]", "unexpected GitHub API response"),
    ],
)
def test_current_form_github_metadata_rejects_invalid_utf8_json_and_non_object(monkeypatch, body, message):
    monkeypatch.setattr(forward_module, "_require_current_form_forward_rights", lambda: None)
    requested_url = f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"

    class Response:
        status_code = 200
        url = requested_url
        history = []

        def __init__(self):
            self.headers = {
                "Content-Type": "application/json",
                "Content-Encoding": "identity",
                "Content-Length": str(len(body)),
            }
            self.closed = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            yield body

        def close(self):
            self.closed = True

    response = Response()
    with pytest.raises(ValueError, match=message):
        discover_archives(
            token="synthetic-token",
            get=lambda *_args, **_kwargs: response,
        )
    assert response.closed is True


def _rewrite_synthetic_archive_member(raw, filename, payload):
    with zipfile.ZipFile(BytesIO(raw), "r") as source:
        members = [
            (info.filename, source.read(info.filename))
            for info in source.infolist()
        ]
    replaced = False
    output = BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:
        for name, body in members:
            if name == filename:
                body = payload
                replaced = True
            target.writestr(name, body)
    assert replaced
    return output.getvalue()


def test_current_form_archive_rejects_oversized_member_before_decompression(monkeypatch):
    raw, archives = make_archive()
    filename = f"serie_a_{_source_codes()[0]}.csv"
    oversized = _rewrite_synthetic_archive_member(
        raw,
        filename,
        b"x" * (forward_module.MAX_ARCHIVE_CSV_MEMBER_BYTES + 1),
    )
    archive = dict(archives[0])
    archive["sha256"] = hashlib.sha256(oversized).hexdigest()

    def forbidden_open(*_args, **_kwargs):
        pytest.fail("ZIP member decompression must not start before size validation")

    monkeypatch.setattr(zipfile.ZipFile, "open", forbidden_open)
    with pytest.raises(ValueError, match="member exceeds uncompressed byte limit"):
        forward_module.verify_and_load_archive(
            oversized,
            archive,
            valid_parent(archive, quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)),
        )


def test_current_form_archive_rejects_aggregate_uncompressed_size_before_decompression(monkeypatch):
    raw, archives = make_archive()
    archive = dict(archives[0])
    archive["sha256"] = hashlib.sha256(raw).hexdigest()
    monkeypatch.setattr(forward_module, "MAX_ARCHIVE_UNCOMPRESSED_BYTES", 1)

    def forbidden_open(*_args, **_kwargs):
        pytest.fail("ZIP member decompression must not start before aggregate size validation")

    monkeypatch.setattr(zipfile.ZipFile, "open", forbidden_open)
    with pytest.raises(ValueError, match="aggregate uncompressed byte limit"):
        forward_module.verify_and_load_archive(
            raw,
            archive,
            valid_parent(archive, quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)),
        )


def test_current_form_zip_member_stream_stops_at_first_actual_expansion_overflow():
    class FakeStream:
        def __init__(self):
            self.chunks = [b"123456", b"78901", b"must-not-be-read"]
            self.read_sizes = []

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self, size):
            self.read_sizes.append(size)
            return self.chunks.pop(0) if self.chunks else b""

    class FakeArchive:
        def __init__(self, stream):
            self.stream = stream

        def open(self, filename, mode):
            assert filename == "synthetic.csv"
            assert mode == "r"
            return self.stream

    stream = FakeStream()
    with pytest.raises(ValueError, match="member exceeds uncompressed byte limit"):
        forward_module._read_bounded_zip_member(
            FakeArchive(stream), "synthetic.csv", max_bytes=10
        )
    assert stream.read_sizes == [11, 5]
    assert stream.chunks == [b"must-not-be-read"]



def test_current_form_forward_blocks_a_missing_fixture_completed_before_quote_date():
    raw, archives = make_archive()
    current_gate = synthetic_current_gate_identities() | {
        ("2026-08-31", "JUVENTUS", "NAPOLI")
    }
    item = quote()
    report = prepare_forward_capture(
        [item], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=valid_parent,
        quote_capture_runs=valid_quote_capture_runs(item),
        current_gate_identities=current_gate,
    )
    assert report["v2_current_form_shadow_captured"] == 0
    assert report["blocked"]["CURRENT_FORM_SOURCE_IDENTITY_STALE"] == 1
    row = report["rows"][0]
    assert row["status"] == "CURRENT_FORM_SOURCE_IDENTITY_STALE"
    assert row["source_identity_freshness"]["reason"] == "SOURCE_ARCHIVE_MISSING_CURRENT_GATE_FIXTURES"
    assert row["source_identity_freshness"]["missing_identity_count"] == 1
    assert row["source_identity_freshness"]["cutoff_date_exclusive_utc"] == "2026-10-19"
    assert row["source_identity_freshness"]["target_outcomes_read"] is False
    assert report["target_outcomes_read"] is False


def test_current_form_forward_does_not_require_fixtures_completed_after_quote_before_kickoff():
    raw, archives = make_archive()
    item = quote(kickoff="2026-10-22T18:00:00Z")
    current_gate = synthetic_current_gate_identities() | {
        ("2026-10-20", "JUVENTUS", "NAPOLI")
    }
    report = prepare_forward_capture(
        [item], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=valid_parent,
        quote_capture_runs=valid_quote_capture_runs(item),
        current_gate_identities=current_gate,
    )
    assert report["v2_current_form_shadow_captured"] == 1
    freshness = report["rows"][0]["source_identity_freshness"]
    assert freshness["fresh"] is True
    assert freshness["cutoff_date_exclusive_utc"] == "2026-10-19"
    assert freshness["current_gate_identity_count"] == 30
    assert freshness["missing_identity_count"] == 0
    assert freshness["target_outcomes_read"] is False


def test_current_form_forward_fails_closed_when_current_identity_gate_is_missing():
    raw, archives = make_archive()
    item = quote()
    report = prepare_forward_capture(
        [item], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda _artifact_id: raw,
        verify_parent_run=valid_parent,
        quote_capture_runs=valid_quote_capture_runs(item),
        current_gate_identities=None,
    )
    assert report["v2_current_form_shadow_captured"] == 0
    assert report["blocked"]["CURRENT_FORM_SOURCE_IDENTITY_STALE"] == 1
    assert report["rows"][0]["source_identity_freshness"]["reason"] == "CURRENT_GATE_NOT_SUPPLIED"
    assert report["rows"][0]["source_identity_freshness"]["target_outcomes_read"] is False


def test_read_current_gate_identities_uses_only_completed_pre_quote_fixture_metadata(monkeypatch):
    client = object()
    now = datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)
    calls = []
    rows = [
        {"match_date": "2026-08-01", "home_team": "Juventus", "away_team": "Napoli"},
        {"match_date": "2026-10-19", "home_team": "Same Day", "away_team": "Fixture"},
    ]
    monkeypatch.setattr(
        forward_module, "read_completed_primary_event_metadata",
        lambda received_client, *, now: calls.append((received_client, now)) or rows,
    )
    identities = read_current_gate_identities(client, now=now)
    assert calls == [(client, now)]
    assert len(identities) == 1
    assert next(iter(identities))[0] == "2026-08-01"
