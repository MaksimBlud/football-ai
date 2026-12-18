from datetime import date, datetime, timedelta, timezone
from io import BytesIO
import hashlib
import json
import zipfile

import pytest
import serie_a_v2_current_form_forward_capture as forward_module

from serie_a_v2_current_form_forward_capture import (
    ARTIFACT_NAME,
    MANIFEST_FILENAME,
    SOURCE_WORKFLOW_PATH,
    prepare_forward_capture,
    verify_latest_source_archive,
)
from serie_a_v2_current_form_source_capture import (
    CURRENT_CODE, CURRENT_FILENAME, CURRENT_SEASON, CURRENT_URL, REQUIRED_COLUMNS,
)
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_live_diagnostic_report import PUBLIC_BASE, _source_codes


SOURCE_OBSERVED = "2026-10-18T06:25:00+00:00"
ARCHIVE_DECLARED = "2026-10-18T06:30:00+00:00"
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
            "source_observed_at_utc": "2026-10-18T06:10:00+00:00",
            "completed_source_rows": 1,
        })
    current = make_current_csv()
    files[CURRENT_FILENAME] = current
    source_files.append({
        "season_code": CURRENT_CODE,
        "season": CURRENT_SEASON,
        "source_url": CURRENT_URL,
        "archived_source_name": CURRENT_FILENAME,
        "csv_sha256": hashlib.sha256(current).hexdigest(),
        "source_observed_at_utc": SOURCE_OBSERVED,
        "completed_source_rows": 30,
        "total_source_rows": 30,
        "excluded_incomplete_or_same_day_rows": 0,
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
        "current_season_source_sha256": hashlib.sha256(current).hexdigest(),
        "current_season_source_observed_at_utc": SOURCE_OBSERVED,
        "current_season_completed_prior_day_rows": 30,
        "current_season_total_csv_rows": 30,
        "current_season_excluded_incomplete_or_same_day_rows": 0,
        "feature_source_gate": {
            "type": "CURRENT_FORM_FEATURE_INPUT_ONLY",
            "primary_league": "SERIE_A",
            "season": CURRENT_SEASON,
            "minimum_completed_primary_events": 30,
            "observed_completed_primary_events": 30,
            "checked_at_utc": "2026-10-18T06:00:00+00:00",
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "score_or_result_fields_selected_for_gate": False,
            "passed": True,
        },
        "feature_policy": {
            "use_current_season_matches_only_as_lagged_features": True,
            "same_calendar_day_matches_excluded": True,
            "future_or_unplayed_fixtures_used": False,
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


def test_current_form_v2_scores_only_future_quote_with_prequote_source_and_stays_no_bet(tmp_path):
    raw, archives = make_archive()
    report = prepare_forward_capture(
        [quote()], archives,
        as_of_utc=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc),
        load_archive=lambda artifact_id: raw,
        verify_parent_run=valid_parent,
        write_sources_to=tmp_path,
    )
    assert report["quotes_seen"] == 1
    assert report["v2_current_form_shadow_captured"] == 1
    row = report["rows"][0]
    assert row["status"] == "CURRENT_FORM_V2_SHADOW_CAPTURED_PREKICKOFF"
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


def _fake_github_metadata_response(
    body_chunks, *, url, headers, status_code=200, history=(), fail_on_read=False
):
    class Response:
        def __init__(self):
            self.url = url
            self.status_code = status_code
            self.history = history
            self.headers = headers
            self.closed = False
            self.read = False

        def raise_for_status(self):
            return None

        def iter_content(self, *, chunk_size):
            assert chunk_size == 64 * 1024
            if fail_on_read:
                raise AssertionError("invalid or oversized metadata must fail before body read")
            self.read = True
            yield from body_chunks

        def close(self):
            self.closed = True

    return Response()


def test_current_form_github_metadata_streams_bounded_identity_json_and_closes_response(monkeypatch):
    monkeypatch.setattr(forward_module, "MAX_GITHUB_METADATA_BYTES", 128)
    requested_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    body = json.dumps({"total_count": 0, "artifacts": []}, separators=(",", ":")).encode("utf-8")
    response = _fake_github_metadata_response(
        [body[:5], body[5:]],
        url=requested_url,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "Content-Encoding": "identity",
            "Content-Length": str(len(body)),
        },
    )
    calls = []

    def fake_get(url, *, headers, timeout, **kwargs):
        calls.append((url, headers, timeout, kwargs))
        return response

    assert forward_module._github_json(
        requested_url, token="synthetic-token", get=fake_get
    ) == {"total_count": 0, "artifacts": []}
    assert calls[0][0] == requested_url
    assert calls[0][1]["Accept-Encoding"] == "identity"
    assert calls[0][1]["Accept"] == "application/vnd.github+json"
    assert calls[0][2] == 30
    assert calls[0][3] == {"allow_redirects": False, "stream": True}
    assert response.read is True
    assert response.closed is True


@pytest.mark.parametrize(
    ("status_code", "response_url", "history"),
    [
        (302, f"{forward_module.GITHUB_API}/actions/artifacts", ()),
        (200, "https://attacker.example/forged", ()),
        (200, f"{forward_module.GITHUB_API}/actions/artifacts", (object(),)),
    ],
)
def test_current_form_github_metadata_rejects_redirects_and_noncanonical_responses(
    status_code, response_url, history
):
    requested_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _fake_github_metadata_response(
        [],
        url=response_url,
        status_code=status_code,
        history=history,
        headers={},
        fail_on_read=True,
    )
    with pytest.raises(ValueError, match="exact HTTP 200 without redirects"):
        forward_module._github_json(
            requested_url,
            token="synthetic-token",
            get=lambda *_args, **_kwargs: response,
        )
    assert response.read is False
    assert response.closed is True


def test_current_form_github_metadata_rejects_oversized_content_length_before_body_read(monkeypatch):
    monkeypatch.setattr(forward_module, "MAX_GITHUB_METADATA_BYTES", 32)
    requested_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _fake_github_metadata_response(
        [],
        url=requested_url,
        headers={
            "Content-Type": "application/json",
            "Content-Encoding": "identity",
            "Content-Length": "33",
        },
        fail_on_read=True,
    )
    with pytest.raises(ValueError, match="exceeds byte limit"):
        forward_module._github_json(
            requested_url,
            token="synthetic-token",
            get=lambda *_args, **_kwargs: response,
        )
    assert response.read is False
    assert response.closed is True


def test_current_form_github_metadata_rejects_streamed_overflow_and_length_mismatch(monkeypatch):
    monkeypatch.setattr(forward_module, "MAX_GITHUB_METADATA_BYTES", 8)
    requested_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    common = {"Content-Type": "application/json", "Content-Encoding": "identity"}

    overflow = _fake_github_metadata_response(
        [b'{"a":', b'"0123456789"}'],
        url=requested_url,
        headers=common,
    )
    with pytest.raises(ValueError, match="exceeds byte limit"):
        forward_module._github_json(
            requested_url,
            token="synthetic-token",
            get=lambda *_args, **_kwargs: overflow,
        )
    assert overflow.closed is True

    mismatch = _fake_github_metadata_response(
        [b'{"a":1}'],
        url=requested_url,
        headers={**common, "Content-Length": "6"},
    )
    with pytest.raises(ValueError, match="Content-Length mismatch"):
        forward_module._github_json(
            requested_url,
            token="synthetic-token",
            get=lambda *_args, **_kwargs: mismatch,
        )
    assert mismatch.closed is True


@pytest.mark.parametrize(
    ("headers", "message"),
    [
        (
            {"Content-Type": "application/json", "Content-Encoding": "gzip"},
            "content encoding is not identity",
        ),
        (
            {"Content-Type": "text/plain", "Content-Encoding": "identity"},
            "not application/json",
        ),
    ],
)
def test_current_form_github_metadata_rejects_compression_and_non_json_type_before_read(
    headers, message
):
    requested_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _fake_github_metadata_response(
        [],
        url=requested_url,
        headers=headers,
        fail_on_read=True,
    )
    with pytest.raises(ValueError, match=message):
        forward_module._github_json(
            requested_url,
            token="synthetic-token",
            get=lambda *_args, **_kwargs: response,
        )
    assert response.read is False
    assert response.closed is True


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (b"\xff", "not valid UTF-8 JSON"),
        (b"[]", "unexpected GitHub API response"),
    ],
)
def test_current_form_github_metadata_rejects_invalid_utf8_json_and_non_object(body, message):
    requested_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _fake_github_metadata_response(
        [body],
        url=requested_url,
        headers={
            "Content-Type": "application/json",
            "Content-Encoding": "identity",
            "Content-Length": str(len(body)),
        },
    )
    with pytest.raises(ValueError, match=message):
        forward_module._github_json(
            requested_url,
            token="synthetic-token",
            get=lambda *_args, **_kwargs: response,
        )
    assert response.closed is True


def test_current_form_archive_download_validates_signed_redirect_and_streams_without_token(monkeypatch):
    monkeypatch.setattr(forward_module, "MAX_ARCHIVE_BYTES", 128)
    artifact_id = 123
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/{artifact_id}/zip"
    location = "https://productionresultssa1.blob.core.windows.net/actions-results/signed/archive.zip?sig=synthetic"
    body = b"synthetic-zip-payload"
    api_response = _fake_github_metadata_response(
        [],
        url=api_url,
        status_code=302,
        headers={"Location": location},
        fail_on_read=True,
    )
    download_response = _fake_github_metadata_response(
        [body[:4], body[4:]],
        url=location,
        headers={
            "Content-Encoding": "identity",
            "Content-Length": str(len(body)),
        },
    )
    calls = []

    def fake_get(url, *, headers=None, timeout, **kwargs):
        calls.append((url, headers, timeout, kwargs))
        if url == api_url:
            return api_response
        if url == location:
            return download_response
        raise AssertionError("unexpected artifact download URL")

    assert forward_module.get_archive(
        artifact_id, token="synthetic-token", get=fake_get
    ) == body
    assert len(calls) == 2
    assert calls[0][0] == api_url
    assert calls[0][1]["Authorization"] == "Bearer synthetic-token"
    assert calls[0][3] == {"allow_redirects": False}
    assert calls[1][0] == location
    assert calls[1][1] == {"Accept-Encoding": "identity"}
    assert "Authorization" not in calls[1][1]
    assert calls[1][3] == {"allow_redirects": False, "stream": True}
    assert api_response.closed is True
    assert download_response.closed is True


@pytest.mark.parametrize(
    "location",
    [
        "https://evil.example/actions-results/a.zip?sig=x",
        "https://productionresultssa1.blob.core.windows.net.evil.example/actions-results/a.zip?sig=x",
        "https://user@productionresultssa1.blob.core.windows.net/actions-results/a.zip?sig=x",
        "https://productionresultssa1.blob.core.windows.net/other/a.zip?sig=x",
        "https://productionresultssa1.blob.core.windows.net/actions-results/a.zip",
        "https://productionresultssa1.blob.core.windows.net/actions-results/../a.zip?sig=x",
        "https://productionresultssa1.blob.core.windows.net/actions-results/%2e%2e/a.zip?sig=x",
        "http://productionresultssa1.blob.core.windows.net/actions-results/a.zip?sig=x",
    ],
)
def test_current_form_archive_download_rejects_untrusted_signed_locations(location):
    artifact_id = 123
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/{artifact_id}/zip"
    api_response = _fake_github_metadata_response(
        [],
        url=api_url,
        status_code=302,
        headers={"Location": location},
        fail_on_read=True,
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return api_response

    with pytest.raises(ValueError, match="redirect origin or URL shape is not allowed"):
        forward_module.get_archive(
            artifact_id, token="synthetic-token", get=fake_get
        )
    assert calls == [api_url]
    assert api_response.closed is True





@pytest.mark.parametrize(
    ("status_code", "response_url", "history"),
    [
        (200, f"{forward_module.GITHUB_API}/actions/artifacts/123/zip", ()),
        (302, "https://attacker.example/actions/artifacts/123/zip", ()),
        (302, f"{forward_module.GITHUB_API}/actions/artifacts/123/zip", (object(),)),
    ],
)
def test_current_form_archive_download_rejects_noncanonical_api_redirect_response(
    status_code, response_url, history
):
    artifact_id = 123
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/{artifact_id}/zip"
    response = _fake_github_metadata_response(
        [],
        url=response_url,
        status_code=status_code,
        history=history,
        headers={"Location": "https://productionresultssa1.blob.core.windows.net/actions-results/a.zip?sig=x"},
        fail_on_read=True,
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return response

    with pytest.raises(ValueError, match="one un-followed HTTP 302"):
        forward_module.get_archive(
            artifact_id, token="synthetic-token", get=fake_get
        )
    assert calls == [api_url]
    assert response.closed is True


def test_current_form_archive_download_rejects_oversize_stream_overflow_and_length_mismatch(monkeypatch):
    monkeypatch.setattr(forward_module, "MAX_ARCHIVE_BYTES", 8)
    artifact_id = 123
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/{artifact_id}/zip"
    location = "https://productionresultssa1.blob.core.windows.net/actions-results/signed/archive.zip?sig=synthetic"
    api_headers = {"Location": location}

    def run_download(response, message, *, fail_on_read=False):
        api_response = _fake_github_metadata_response(
            [],
            url=api_url,
            status_code=302,
            headers=api_headers,
            fail_on_read=True,
        )
        calls = []

        def fake_get(url, **kwargs):
            calls.append(url)
            return api_response if url == api_url else response

        with pytest.raises(ValueError, match=message):
            forward_module.get_archive(
                artifact_id, token="synthetic-token", get=fake_get
            )
        assert calls == [api_url, location]
        assert api_response.closed is True
        assert response.closed is True

    oversized = _fake_github_metadata_response(
        [],
        url=location,
        headers={"Content-Encoding": "identity", "Content-Length": "9"},
        fail_on_read=True,
    )
    run_download(oversized, "source archive is too large")

    overflow = _fake_github_metadata_response(
        [b"12345", b"67890"],
        url=location,
        headers={"Content-Encoding": "identity"},
    )
    run_download(overflow, "source archive is too large")

    mismatch = _fake_github_metadata_response(
        [b"1234567"],
        url=location,
        headers={"Content-Encoding": "identity", "Content-Length": "6"},
    )
    run_download(mismatch, "Content-Length mismatch")


def test_current_form_archive_download_rejects_redirected_or_compressed_blob_response(monkeypatch):
    monkeypatch.setattr(forward_module, "MAX_ARCHIVE_BYTES", 128)
    artifact_id = 123
    api_url = f"{forward_module.GITHUB_API}/actions/artifacts/{artifact_id}/zip"
    location = "https://productionresultssa1.blob.core.windows.net/actions-results/signed/archive.zip?sig=synthetic"

    api_response = _fake_github_metadata_response(
        [],
        url=api_url,
        status_code=302,
        headers={"Location": location},
        fail_on_read=True,
    )
    blob_response = _fake_github_metadata_response(
        [],
        url=location,
        history=(object(),),
        headers={"Content-Encoding": "gzip"},
        fail_on_read=True,
    )
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return api_response if url == api_url else blob_response

    with pytest.raises(ValueError, match="one un-followed HTTP 200"):
        forward_module.get_archive(
            artifact_id, token="synthetic-token", get=fake_get
        )
    assert calls == [api_url, location]
    assert api_response.closed is True
    assert blob_response.closed is True

    api_response = _fake_github_metadata_response(
        [],
        url=api_url,
        status_code=302,
        headers={"Location": location},
        fail_on_read=True,
    )
    blob_response = _fake_github_metadata_response(
        [b"zip"],
        url=location,
        headers={"Content-Encoding": "gzip", "Content-Length": "3"},
    )

    def compressed_get(url, **kwargs):
        return api_response if url == api_url else blob_response

    with pytest.raises(ValueError, match="content encoding is not identity"):
        forward_module.get_archive(
            artifact_id, token="synthetic-token", get=compressed_get
        )
    assert api_response.closed is True
    assert blob_response.closed is True


def _rewrite_synthetic_archive_member(raw, filename, body):
    """Rebuild a small synthetic fixture ZIP with one replaced member."""
    with zipfile.ZipFile(BytesIO(raw), "r") as source:
        entries = {
            info.filename: source.read(info.filename)
            for info in source.infolist()
        }
    entries[filename] = body
    output = BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as target:
        for name, value in entries.items():
            target.writestr(name, value)
    return output.getvalue()


def test_current_form_archive_rejects_oversized_member_before_decompression(monkeypatch):
    raw, archives = make_archive()
    filename = f"serie_a_{_source_codes()[0]}.csv"
    oversized = _rewrite_synthetic_archive_member(
        raw,
        filename,
        b"x" * (forward_module.MAX_ARCHIVE_CSV_MEMBER_BYTES + 1),
    )
    archive = {**archives[0], "sha256": hashlib.sha256(oversized).hexdigest()}

    def forbidden_open(*_args, **_kwargs):
        pytest.fail("ZIP member decompression must not start before size validation")

    monkeypatch.setattr(zipfile.ZipFile, "open", forbidden_open)
    with pytest.raises(ValueError, match="member exceeds uncompressed byte limit"):
        forward_module.verify_and_load_archive(
            oversized,
            archive,
            valid_parent(archive, quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)),
        )


def test_current_form_archive_rejects_aggregate_expansion_before_decompression(monkeypatch):
    raw, archives = make_archive()
    with zipfile.ZipFile(BytesIO(raw), "r") as source:
        declared_total = sum(info.file_size for info in source.infolist())
    archive = archives[0]
    monkeypatch.setattr(
        forward_module, "MAX_ARCHIVE_UNCOMPRESSED_BYTES", declared_total - 1
    )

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


def test_current_form_archive_reads_manifest_and_every_csv_with_bounded_member_reader(monkeypatch):
    raw, archives = make_archive()
    original = forward_module._read_bounded_zip_member
    reads = []

    def recording_reader(archive, filename, *, max_bytes):
        reads.append((filename, max_bytes))
        return original(archive, filename, max_bytes=max_bytes)

    monkeypatch.setattr(forward_module, "_read_bounded_zip_member", recording_reader)
    forward_module.verify_and_load_archive(
        raw,
        archives[0],
        valid_parent(archives[0], quote_time=datetime(2026, 10, 19, 5, 40, tzinfo=timezone.utc)),
    )
    assert len(reads) == 12
    assert (MANIFEST_FILENAME, forward_module.MAX_ARCHIVE_MANIFEST_MEMBER_BYTES) in reads
    assert all(
        limit == forward_module.MAX_ARCHIVE_CSV_MEMBER_BYTES
        for filename, limit in reads
        if filename != MANIFEST_FILENAME
    )
    assert {filename for filename, _limit in reads} == {
        MANIFEST_FILENAME,
        CURRENT_FILENAME,
        *(f"serie_a_{code}.csv" for code in _source_codes()),
    }


@pytest.mark.parametrize(
    ("headers", "message"),
    [
        ({"Content-Encoding": "identity"}, "Content-Type is missing or malformed"),
        ({"Content-Type": None, "Content-Encoding": "identity"}, "Content-Type is missing or malformed"),
        ({"Content-Type": "", "Content-Encoding": "identity"}, "Content-Type is missing or malformed"),
        ({"Content-Type": "   ", "Content-Encoding": "identity"}, "Content-Type is missing or malformed"),
        ({"Content-Type": 123, "Content-Encoding": "identity"}, "Content-Type is missing or malformed"),
        ({"Content-Type": "text/plain", "Content-Encoding": "identity"}, "not application/json"),
    ],
)
def test_current_form_github_metadata_requires_explicit_json_content_type_before_body_read(
    headers, message
):
    requested_url = f"{forward_module.GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}&per_page=100&page=1"
    response = _fake_github_metadata_response(
        [],
        url=requested_url,
        headers=headers,
        fail_on_read=True,
    )
    with pytest.raises(ValueError, match=message):
        forward_module._github_json(
            requested_url,
            token="synthetic-token",
            get=lambda *_args, **_kwargs: response,
        )
    assert response.read is False
    assert response.closed is True
