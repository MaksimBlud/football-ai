"""Tests for actual historical-source + stored-market, always research-only."""
from datetime import datetime, timezone
import hashlib

import pandas as pd
import pytest

import serie_a_v2_live_diagnostic_report as diagnostic
_REAL_SOURCE_FIRST_AUTHORITY = diagnostic._require_original_forward_source_first_authority

from serie_a_v2_live_diagnostic_report import (
    PUBLIC_BASE, _source_codes, fetch_public_history, make_report,
)

NOW = datetime(2026,10,13,15,1,tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def allow_synthetic_rights(monkeypatch):
    """Keep these fixtures offline; production manifests remain default-deny."""
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(
        diagnostic, "require_v2_source_capture_access",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        diagnostic, "require_v2_inference_access",
        lambda: {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )
    monkeypatch.setattr(
        diagnostic, "_require_original_forward_source_first_authority",
        lambda _authorization=None: None,
    )


def history_fixture():
    rows = []
    for date, home, away, home_goals, away_goals, result in [
        ("10/10/2025","Inter Milan","Genoa",2,0,"H"),
        ("11/10/2025","Napoli","Lecce",1,1,"D"),
        ("13/10/2025","Inter Milan","Lecce",4,0,"H"),
    ]:
        rows.append({
            "Date":date, "HomeTeam":home, "AwayTeam":away,
            "FTHG":home_goals,"FTAG":away_goals,"FTR":result,
            "HC":5,"AC":4,"HY":2,"AY":1,"HR":0,"AR":0,
        })
    return pd.DataFrame(rows)


def quote():
    return {
        "league":"SERIE_A","event_id":"real-research-fixture-1",
        "home_team":"Inter Milan","away_team":"Napoli",
        "commence_time_utc":"2026-10-19T19:00:00Z",
        "snapshot_time_utc":"2026-10-13T14:00:00Z",
        "home_odds":1.8,"draw_odds":3.9,"away_odds":5.0,
    }


def source_audit(observed_at="2026-10-13T15:00:00Z"):
    return [{
        "season_code": code,
        "source_url": f"{PUBLIC_BASE}/{code}/I1.csv",
        "archived_source_name": f"serie_a_{code}.csv",
        "source_observed_at_utc": observed_at,
        "csv_sha256": "f" * 64,
        "completed_source_rows": 3,
    } for code in _source_codes()]


def test_real_frozen_model_diagnostic_never_relabels_later_source_as_prospective():
    report = make_report([quote()], history_fixture(),source_audit(),as_of_utc=NOW)
    assert report["diagnostic_scored"]==1
    assert report["feature_count"]==19
    assert report["quotes_with_source_observed_after_quote"]==1
    assert report["paid_provider_requests"]==report["supabase_writes"]==0
    assert report["independently_attested_feature_availability_at_quote"] is False
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["eligible_for_product_publication"] is False
    assert report["no_bet"] is True
    assert report["protect_2026_27_prospective_outcomes"] is True
    assert report["2026_27_public_results_downloaded"] is False
    assert report["history_stale_without_2026_27_form"] is True
    row = report["diagnostic_previews"][0]
    assert row["market_1x2"]==pytest.approx(row["active_market_fallback_1x2"])
    assert row["model_candidate_sha256"]==report["frozen_candidate_sha256"]


def test_injected_2026_27_results_are_rejected_before_v2_prediction():
    modified = history_fixture()
    modified.loc[2, "Date"] = "13/10/2026"
    with pytest.raises(ValueError, match="protected Serie A 2026/27 outcomes"):
        make_report([quote()], modified, source_audit(), as_of_utc=NOW)


def test_injected_protected_season_audit_rejected_without_source_use():
    bad_audit = source_audit()
    bad_audit[-1] = {**bad_audit[-1], "season_code": "2627",
                     "source_url": f"{PUBLIC_BASE}/2627/I1.csv",
                     "archived_source_name": "serie_a_2627.csv"}
    with pytest.raises(ValueError, match="protected or duplicate season"):
        make_report([quote()], history_fixture(), bad_audit, as_of_utc=NOW)


def test_missing_or_forged_source_audit_fails_closed():
    with pytest.raises(ValueError, match="exact pre-freeze seasons"):
        make_report([quote()], history_fixture(), source_audit()[:-1], as_of_utc=NOW)
    bad = source_audit()
    bad[0]["csv_sha256"] = "bad"
    with pytest.raises(ValueError, match="invalid SHA256"):
        make_report([quote()], history_fixture(), bad, as_of_utc=NOW)
    wrong_url = source_audit()
    wrong_url[0]["source_url"] = "https://example.invalid/1617/I1.csv"
    with pytest.raises(ValueError, match="unexpected URL"):
        make_report([quote()], history_fixture(), wrong_url, as_of_utc=NOW)


def test_future_source_observation_is_not_claimed_as_known():
    with pytest.raises(ValueError, match="observation in the future"):
        make_report([quote()], history_fixture(),
                    source_audit("2026-10-14T15:00:00Z"), as_of_utc=NOW)


def test_first_protected_2026_27_day_is_an_excluded_result():
    modified = history_fixture()
    modified.loc[0, "Date"] = "01/07/2026"
    with pytest.raises(ValueError, match="protected Serie A 2026/27 outcomes"):
        make_report([quote()], modified, source_audit(), as_of_utc=NOW)


def test_missing_source_stats_fail_closed_and_do_not_impute_fake_history():
    with pytest.raises(ValueError,match="required football stats"):
        make_report([quote()],history_fixture().drop(columns=["HC"]),source_audit(),as_of_utc=NOW)


def test_public_free_history_never_downloads_protected_2026_27_outcomes(tmp_path):
    # The current-season CSV includes frozen-prospective outcomes and must
    # NOT be fetched, even if its rows might later be filtered in-memory.
    current = "2627"
    assert current not in _source_codes()
    assert len(_source_codes()) == 10
    csv_completed = history_fixture().to_csv(index=False).encode()
    calls = []
    responses = []

    class Response:
        status_code = 200
        headers = {"Content-Length": str(len(csv_completed))}
        history = ()
        def __init__(self, url):
            self.url = url
            self.closed = False
        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield csv_completed
        def close(self):
            self.closed = True

    def fake_get(url, timeout, allow_redirects, stream):
        calls.append((url, timeout, allow_redirects, stream))
        assert allow_redirects is False
        assert stream is True
        assert url.startswith(PUBLIC_BASE + "/") and url.endswith("/I1.csv")
        assert f"/{current}/" not in url
        response = Response(url)
        responses.append(response)
        return response

    history, audit = fetch_public_history(get=fake_get, capture_dir=tmp_path)
    assert len(calls) == 10
    assert all(call[2] is False and call[3] is True for call in calls)
    assert len(audit) == len(calls)
    assert len(history) == 3 * len(calls)
    assert all(x["csv_sha256"] and x["source_observed_at_utc"] for x in audit)
    assert all(response.closed for response in responses)
    for row in audit:
        archived = tmp_path / row["archived_source_name"]
        assert hashlib.sha256(archived.read_bytes()).hexdigest() == row["csv_sha256"]


def test_upstream_status_failure_is_not_filled_with_guessed_data():
    class BadResponse:
        status_code = 503
        url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"
        headers = {}
        history = ()
        closed = False
        def close(self):
            self.closed = True

    response = BadResponse()
    def fail_get(url, timeout, allow_redirects, stream):
        assert allow_redirects is False
        assert stream is True
        return response

    with pytest.raises(RuntimeError, match="unavailable"):
        fetch_public_history(get=fail_get)
    assert response.closed is True


def test_real_quote_diagnostic_distinguishes_original_v2_partial_imputation():
    report = make_report([quote()], history_fixture(), source_audit(), as_of_utc=NOW)
    assert report["feature_rows_with_missing_values"] == 1
    assert report["feature_rows_all_median_imputed"] == 0
    assert report["feature_rows_with_all_19_observed"] == 0
    coverage = report["per_fixture_feature_coverage"][0]
    assert coverage["event_id"] == quote()["event_id"]
    assert coverage["observed_frozen_feature_count"] > 0
    assert coverage["observed_frozen_feature_count"] < 19
    assert coverage["median_imputed_frozen_feature_count"] + coverage["observed_frozen_feature_count"] == 19
    assert report["diagnostic_previews"][0]["median_imputed_frozen_feature_count"] == coverage["median_imputed_frozen_feature_count"]
    assert report["diagnostic_previews"][0]["no_bet"] is True


def test_real_quote_diagnostic_refuses_both_teams_without_prior_match_history():
    unseen = {**quote(), "home_team": "Unseen Home", "away_team": "Unseen Away"}
    report = make_report([unseen], history_fixture(), source_audit(), as_of_utc=NOW)
    assert report["quoted_fixtures"] == 1
    assert report["feature_rows_with_missing_values"] == 1
    assert report["feature_rows_all_median_imputed"] == 1
    assert report["diagnostic_scored"] == 0
    assert report["diagnostic_blocked"]["ALL_FEATURES_MEDIAN_IMPUTED"] == 1
    assert report["per_fixture_feature_coverage"][0]["observed_frozen_feature_count"] == 0
    assert report["no_bet"] is True
    assert report["supabase_writes"] == report["paid_provider_requests"] == 0

def test_public_history_requires_provider_source_rights_before_http_or_filesystem(monkeypatch, tmp_path):
    calls = []

    def deny_source_rights():
        raise PermissionError("provider source-capture rights unresolved")

    monkeypatch.setattr(diagnostic, "require_v2_source_capture_access", deny_source_rights)
    output = tmp_path / "must-not-be-created"
    with pytest.raises(PermissionError, match="provider source-capture rights unresolved"):
        fetch_public_history(
            get=lambda url, timeout, **kwargs: calls.append((url, timeout, kwargs)),
            capture_dir=output,
        )
    assert calls == []
    assert not output.exists()


def test_make_report_requires_provider_inference_rights_before_feature_build(monkeypatch):
    def deny_inference_rights():
        raise PermissionError("provider frozen-inference rights unresolved")

    monkeypatch.setattr(diagnostic, "require_v2_inference_access", deny_inference_rights)
    monkeypatch.setattr(
        diagnostic, "build_manifest",
        lambda *_args, **_kwargs: pytest.fail("feature construction ran without inference rights"),
    )
    with pytest.raises(PermissionError, match="provider frozen-inference rights unresolved"):
        make_report([quote()], history_fixture(), source_audit(), as_of_utc=NOW)


def test_make_report_requires_source_first_internal_authority_before_feature_build(monkeypatch):
    monkeypatch.setattr(
        diagnostic, "_require_original_forward_source_first_authority",
        _REAL_SOURCE_FIRST_AUTHORITY,
    )
    monkeypatch.setattr(
        diagnostic, "build_manifest",
        lambda *_args, **_kwargs: pytest.fail(
            "feature construction ran without original source-first authority"
        ),
    )
    for authorization in (None, object()):
        with pytest.raises(
            PermissionError, match="unchecked original-forward helper is internal"
        ):
            make_report(
                [quote()], history_fixture(), source_audit(),
                as_of_utc=NOW, _authorization=authorization,
            )


def test_standalone_live_diagnostic_cli_is_retired_before_database_or_network(monkeypatch):
    import builtins

    monkeypatch.setattr(diagnostic, "require_v2_live_access", lambda: None)
    monkeypatch.setattr(
        diagnostic.requests, "get",
        lambda *args, **kwargs: pytest.fail("retired CLI must not make HTTP requests"),
    )
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "database":
            raise AssertionError("retired diagnostic CLI must never import database")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    with pytest.raises(RuntimeError, match="standalone free diagnostic CLI is retired"):
        diagnostic.main()




def test_public_history_rejects_oversized_content_length_before_streaming(monkeypatch):
    monkeypatch.setattr(diagnostic, "MAX_HISTORICAL_CSV_BYTES", 10)
    url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"

    class Response:
        status_code = 200
        headers = {"Content-Length": "11"}
        history = ()
        def __init__(self):
            self.url = url
            self.closed = False
            self.iterated = False
        @property
        def content(self):
            raise AssertionError("bounded source reader must not access response.content")
        def iter_content(self, chunk_size):
            self.iterated = True
            yield b"x" * 11
        def close(self):
            self.closed = True

    response = Response()
    def fake_get(requested, timeout, allow_redirects, stream):
        assert requested == url and allow_redirects is False and stream is True
        return response

    with pytest.raises(ValueError, match="exceeds byte limit"):
        fetch_public_history(get=fake_get)
    assert response.iterated is False
    assert response.closed is True


def test_public_history_stops_chunked_body_at_first_over_limit_chunk(monkeypatch):
    monkeypatch.setattr(diagnostic, "MAX_HISTORICAL_CSV_BYTES", 10)
    url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"

    class Response:
        status_code = 200
        headers = {}
        history = ()
        def __init__(self):
            self.url = url
            self.closed = False
            self.chunks_read = 0
        @property
        def content(self):
            raise AssertionError("bounded source reader must not access response.content")
        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            for chunk in (b"123456", b"78901", b"must-not-be-read"):
                self.chunks_read += 1
                yield chunk
        def close(self):
            self.closed = True

    response = Response()
    def fake_get(requested, timeout, allow_redirects, stream):
        assert requested == url and allow_redirects is False and stream is True
        return response

    with pytest.raises(ValueError, match="exceeds byte limit"):
        fetch_public_history(get=fake_get)
    assert response.chunks_read == 2
    assert response.closed is True


def test_public_history_rejects_malformed_content_length_and_closes_response(monkeypatch):
    url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"

    class Response:
        status_code = 200
        headers = {"Content-Length": "10, 10"}
        history = ()
        def __init__(self):
            self.url = url
            self.closed = False
            self.iterated = False
        @property
        def content(self):
            raise AssertionError("bounded source reader must not access response.content")
        def iter_content(self, chunk_size):
            self.iterated = True
            yield b"123"
        def close(self):
            self.closed = True

    response = Response()
    def fake_get(requested, timeout, allow_redirects, stream):
        assert requested == url and allow_redirects is False and stream is True
        return response

    with pytest.raises(ValueError, match="invalid Content-Length"):
        fetch_public_history(get=fake_get)
    assert response.iterated is False
    assert response.closed is True


@pytest.mark.parametrize("wrong_url_kind", ["http_downgrade", "cross_host", "different_path"])
def test_public_history_rejects_redirected_response_url_before_archiving(tmp_path, wrong_url_kind):
    expected_url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"
    if wrong_url_kind == "http_downgrade":
        response_url = expected_url.replace("https://", "http://", 1)
    elif wrong_url_kind == "cross_host":
        response_url = expected_url.replace("www.football-data.co.uk", "evil.example", 1)
    else:
        response_url = expected_url.replace("/I1.csv", "/unexpected.csv", 1)

    class RedirectedResponse:
        status_code = 200
        headers = {}
        history = ()
        closed = False
        def __init__(self):
            self.url = response_url
        @property
        def content(self):
            raise AssertionError("redirected source body must not be read")
        def iter_content(self, chunk_size):
            pytest.fail("redirected source body must not be streamed")
        def close(self):
            self.closed = True

    response = RedirectedResponse()
    def fake_get(url, timeout, allow_redirects, stream):
        assert url == expected_url
        assert allow_redirects is False and stream is True
        return response

    with pytest.raises(RuntimeError, match="response URL mismatch"):
        fetch_public_history(get=fake_get, capture_dir=tmp_path)
    assert response.closed is True
    assert list(tmp_path.iterdir()) == []


def test_public_history_rejects_redirect_history_even_if_final_url_matches(tmp_path):
    expected_url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"
    csv_bytes = history_fixture().to_csv(index=False).encode()

    class RedirectedResponse:
        status_code = 200
        url = expected_url
        headers = {"Content-Length": str(len(csv_bytes))}
        history = (object(),)
        closed = False
        def iter_content(self, chunk_size):
            pytest.fail("redirected source body must not be streamed")
        def close(self):
            self.closed = True

    response = RedirectedResponse()
    def fake_get(url, timeout, allow_redirects, stream):
        assert url == expected_url and allow_redirects is False and stream is True
        return response

    with pytest.raises(RuntimeError, match="response URL mismatch"):
        fetch_public_history(get=fake_get, capture_dir=tmp_path)
    assert response.closed is True
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("declared_delta", [-1, 1])
def test_public_history_rejects_identity_content_length_mismatch_before_archiving(
    tmp_path, declared_delta
):
    csv_bytes = history_fixture().to_csv(index=False).encode()
    expected_length = len(csv_bytes) + declared_delta
    url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"

    class Response:
        status_code = 200
        headers = {"Content-Length": str(expected_length)}
        history = ()
        def __init__(self):
            self.url = url
            self.closed = False
        @property
        def content(self):
            raise AssertionError("bounded source reader must not access response.content")
        def iter_content(self, chunk_size):
            assert chunk_size == 64 * 1024
            yield csv_bytes
        def close(self):
            self.closed = True

    response = Response()
    def fake_get(requested, timeout, allow_redirects, stream):
        assert requested == url and allow_redirects is False and stream is True
        return response

    with pytest.raises(ValueError, match="Content-Length mismatch"):
        fetch_public_history(get=fake_get, capture_dir=tmp_path)
    assert response.closed is True
    assert list(tmp_path.iterdir()) == []


def test_public_history_rejects_zero_content_length_before_streaming():
    url = f"{PUBLIC_BASE}/{_source_codes()[0]}/I1.csv"

    class Response:
        status_code = 200
        headers = {"Content-Length": "0"}
        history = ()
        def __init__(self):
            self.url = url
            self.closed = False
            self.iterated = False
        def iter_content(self, chunk_size):
            self.iterated = True
            pytest.fail("zero-length source response must be rejected before streaming")
        def close(self):
            self.closed = True

    response = Response()
    def fake_get(requested, timeout, allow_redirects, stream):
        assert requested == url and allow_redirects is False and stream is True
        return response

    with pytest.raises(ValueError, match="empty Content-Length"):
        fetch_public_history(get=fake_get)
    assert response.iterated is False
    assert response.closed is True


def test_public_history_keeps_compressed_content_length_separate_from_decoded_cap():
    csv_bytes = history_fixture().to_csv(index=False).encode()

    class Response:
        headers = {"Content-Length": "5", "Content-Encoding": "gzip"}
        def iter_content(self, chunk_size):
            yield csv_bytes

    assert diagnostic._read_bounded_public_csv(Response()) == csv_bytes
