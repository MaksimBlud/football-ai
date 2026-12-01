"""Tests for actual historical-source + stored-market, always research-only."""
from datetime import datetime, timezone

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
        "created_at":"2026-10-13T14:00:01Z",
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


def test_public_free_history_never_downloads_protected_2026_27_outcomes():
    # The current-season CSV includes frozen-prospective outcomes and must
    # NOT be fetched, even if its rows might later be filtered in-memory.
    current = "2627"
    assert current not in _source_codes()
    assert len(_source_codes()) == 10
    csv_completed = history_fixture().to_csv(index=False).encode()
    calls = []
    class Response:
        status_code = 200
        content = csv_completed
    def fake_get(url, timeout):
        calls.append((url, timeout))
        assert url.startswith(PUBLIC_BASE + "/") and url.endswith("/I1.csv")
        assert f"/{current}/" not in url
        return Response()
    history, audit = fetch_public_history(get=fake_get)
    assert len(calls) == 10
    assert len(audit) == len(calls)
    assert len(history) == 3*len(calls)
    assert all(x["csv_sha256"] and x["source_observed_at_utc"] for x in audit)


def test_upstream_status_failure_is_not_filled_with_guessed_data():
    class BadResponse:
        status_code=503
        content=b""
    with pytest.raises(RuntimeError,match="unavailable"):
        fetch_public_history(get=lambda url,timeout: BadResponse())


def test_public_history_requires_provider_source_rights_before_http_or_filesystem(monkeypatch, tmp_path):
    calls = []

    def deny_source_rights():
        raise PermissionError("provider source-capture rights unresolved")

    monkeypatch.setattr(diagnostic, "require_v2_source_capture_access", deny_source_rights)
    output = tmp_path / "must-not-be-created"
    with pytest.raises(PermissionError, match="provider source-capture rights unresolved"):
        fetch_public_history(
            get=lambda url, timeout: calls.append((url, timeout)),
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


def test_current_football_data_manifest_denies_automated_capture_and_frozen_inference():
    import market_anchor_v2_source_capture_rights as capture_rights
    import market_anchor_v2_source_rights as inference_rights

    with pytest.raises(PermissionError, match="automated source capture is not permitted"):
        capture_rights.require_personal_research_source_capture_scope()
    with pytest.raises(PermissionError, match="frozen-inference scope remains unresolved"):
        inference_rights.require_personal_research_inference_scope()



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



def test_original_v2_live_diagnostic_gate_defaults_to_deny(monkeypatch):
    import serie_a_v2_live_diagnostic_report as diagnostic
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    with pytest.raises(PermissionError, match="source/quote access is held"):
        diagnostic.require_v2_live_access()


def test_original_v2_live_diagnostic_private_repository_gate_rejects_public_repo(monkeypatch):
    import serie_a_v2_live_diagnostic_report as diagnostic
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")

    class Response:
        url = diagnostic.GITHUB_API
        status_code = 200
        def json(self):
            return {"full_name": diagnostic.REPOSITORY, "private": False}

    with pytest.raises(PermissionError, match="repository to be private"):
        diagnostic.require_private_repository(
            token="read-token", get=lambda url, **kwargs: Response()
        )


def test_original_v2_live_diagnostic_private_repository_gate_requires_exact_metadata(monkeypatch):
    import serie_a_v2_live_diagnostic_report as diagnostic
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    calls = []

    class Response:
        url = diagnostic.GITHUB_API
        status_code = 200
        def json(self):
            return {"full_name": diagnostic.REPOSITORY, "private": True}

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return Response()

    result = diagnostic.require_private_repository(token="read-token", get=fake_get)
    assert result == {"repository": diagnostic.REPOSITORY, "private": True}
    assert len(calls) == 1
    assert calls[0][0] == diagnostic.GITHUB_API
    assert calls[0][1]["allow_redirects"] is False
    assert calls[0][1]["headers"]["Authorization"] == "Bearer read-token"


def test_original_v2_live_diagnostic_main_denies_before_database_or_io(monkeypatch):
    import builtins
    import sys
    import serie_a_v2_live_diagnostic_report as diagnostic
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_live_diagnostic_report.py",
        "--output", "unused.json", "--raw-source-dir", "unused-sources",
    ])
    original_import = builtins.__import__
    def guarded_import(name, *args, **kwargs):
        if name == "database":
            raise AssertionError("database import occurred before live-access gate")
        return original_import(name, *args, **kwargs)
    monkeypatch.setattr(builtins, "__import__", guarded_import)
    monkeypatch.setattr(diagnostic, "fetch_public_history",
                        lambda *a, **k: (_ for _ in ()).throw(AssertionError("source download")))
    with pytest.raises(PermissionError, match="source/quote access is held"):
        diagnostic.main()


def test_original_v2_live_diagnostic_main_is_retired_before_database_or_io(monkeypatch):
    import builtins
    import sys

    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_live_diagnostic_report.py",
        "--output", "unused.json", "--raw-source-dir", "unused-sources",
    ])
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "database":
            raise AssertionError("retired diagnostic CLI must never import database")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    monkeypatch.setattr(
        diagnostic, "fetch_public_history",
        lambda *a, **k: pytest.fail("retired diagnostic CLI downloaded provider source"),
    )
    monkeypatch.setattr(
        diagnostic.requests, "get",
        lambda *a, **k: pytest.fail("retired diagnostic CLI made an HTTP request"),
    )
    with pytest.raises(RuntimeError, match="standalone free diagnostic CLI is retired"):
        diagnostic.main()


def test_original_v2_source_archive_workflow_scopes_github_token_to_gated_steps():
    from pathlib import Path
    workflow = (Path(__file__).resolve().parents[1] /
                ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml").read_text(encoding="utf-8")
    rights_step = workflow.split(
        "      - name: Preflight original V2 source rights before shared download budget", 1
    )[1].split("      - name: Check shared public-source download budget", 1)[0]
    budget_step = workflow.split(
        "      - name: Check shared public-source download budget", 1
    )[1].split("      - name: Upload shared public-source download attempt marker", 1)[0]
    source_step = workflow.split(
        "      - name: Capture original V2 historical source archive only", 1
    )[1].split("      - name: Archive diagnostic and exact public CSV bytes for provenance", 1)[0]
    job_header = workflow.split("    steps:", 1)[0]
    for step in (rights_step, budget_step, source_step):
        assert "GITHUB_TOKEN: ${{ github.token }}" in step
        assert "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true'" in step
        assert "steps.private-storage.outputs.is_private == 'true'" in step
        assert "github.ref == 'refs/heads/main'" in step
        assert "github.event_name != 'push'" in step
    assert "steps.rights_preflight.outputs.allowed == 'true'" in budget_step
    assert "steps.public_source_budget.outputs.allowed == 'true'" in source_step
    assert "steps.upload_public_source_budget.outcome == 'success'" in source_step
    assert workflow.count("GITHUB_TOKEN:") == 3
    assert "SUPABASE_URL" not in workflow
    assert "SUPABASE_KEY" not in workflow
    assert "serie_a_v2_original_source_capture.py" in source_step
    assert "serie_a_v2_live_diagnostic_report.py" not in source_step
    assert "GITHUB_TOKEN" not in job_header
