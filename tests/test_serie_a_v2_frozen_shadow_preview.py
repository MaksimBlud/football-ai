"""Real original V2 JSON weights; strict read-only preview and refusal tests."""
from datetime import datetime, timedelta, timezone
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest

import market_anchor_1x2_v2_shadow as v2
import serie_a_v2_frozen_shadow_preview as v2_preview

NOW = datetime(2026, 10, 13, 15, 0, tzinfo=timezone.utc)
KICKOFF = "2026-10-19T19:00:00Z"
QUOTE = "2026-10-13T14:00:00+00:00"
CUTOFF = "2026-10-13T13:00:00Z"


def market(**overrides):
    row = {
        "league": "SERIE_A", "event_id": "event-serie-a-001",
        "home_team": "Inter", "away_team": "Napoli",
        "commence_time_utc": KICKOFF, "snapshot_time_utc": QUOTE,
        "home_odds": 2.4, "draw_odds": 3.2, "away_odds": 3.0,
    }
    row.update(overrides)
    if "created_at" not in overrides:
        row["created_at"] = (
            v2_preview.parse_utc(row["snapshot_time_utc"]) + timedelta(seconds=1)
        ).isoformat()
    return row


def features(**overrides):
    original = v2_preview.load_verified_original()
    row = {
        "event_id": "event-serie-a-001",
        "home_team": "Inter", "away_team": "Napoli",
        "commence_time_utc": KICKOFF,
        "feature_history_cutoff_utc": CUTOFF,
        "features": {k: (None if i % 6 == 0 else (i % 3 - 1) / 10)
                     for i, k in enumerate(original["features"])},
    }
    row.update(overrides)
    return row


def test_actual_sha_restored_candidate_is_used_and_shadow_is_not_active_market():
    original = v2_preview.load_verified_original()
    assert original["artifact_sha256"] == v2_preview.FROZEN_SHA
    assert original["training_rows"] == 3799
    assert original["active_lambda"] == 0
    report = v2_preview.shadow_preview([market()], [features()], as_of_utc=NOW)
    assert report["scored"] == 1
    assert report["mode"] == "READ_ONLY_DIAGNOSTIC_NOT_PROSPECTIVE"
    assert report["database_writes"] == report["paid_provider_calls"] == 0
    assert report["eligible_for_product_publication"] is False
    assert report["requires_independent_feature_provenance_and_incumbent_for_prospective_capture"]
    row = report["previews"][0]
    p, active, shadow = [row[k] for k in (
        "market_1x2", "active_market_fallback_1x2", "shadow_v2_residual_1x2",
    )]
    assert np.allclose(p, active, atol=1e-12, rtol=0)
    assert not np.allclose(p, shadow, atol=1e-6, rtol=0)
    # Frozen end-to-end reference vector: this pins the exact 19-feature order,
    # median imputation, scaler, original weights, market anchoring, and lambda=1.
    np.testing.assert_allclose(
        shadow,
        [0.3749396851899098, 0.3071031642078370, 0.3179571506022533],
        atol=1e-12,
        rtol=0,
    )
    assert sum(shadow) == pytest.approx(1)
    assert row["model_candidate_sha256"] == v2_preview.FROZEN_SHA
    assert row["quote_row_created_at_utc"] == market()["created_at"]
    assert row["eligible_for_frozen_prospective_cohort"] is False
    assert row["eligible_for_product_publication"] is False
    assert row["no_bet"] is True


def test_frozen_candidate_rejects_weight_tamper_with_stale_sha():
    original = v2_preview.load_verified_original()
    tampered = deepcopy(original)
    tampered["weights"][0][0] += 1e-12

    with pytest.raises(ValueError, match="candidate artifact sha256 mismatch"):
        v2.validate_candidate_artifact(tampered)


def test_absence_of_future_quotes_is_truthfully_empty():
    report = v2_preview.shadow_preview([], [], as_of_utc=NOW)
    assert report["scored"] == 0
    assert report["previews"] == []
    assert sum(report["blocked"].values()) == 0
    assert report["eligible_for_product_publication"] is False


@pytest.mark.parametrize("snapshot,status", [
    ("2026-10-10T14:00:00Z", "STALE_MARKET"),
    ("2026-10-13T16:00:00Z", "FUTURE_QUOTE"),
])
def test_bad_quote_age_is_not_published_or_scored(snapshot,status):
    report = v2_preview.shadow_preview(
        [market(snapshot_time_utc=snapshot)], [features()], as_of_utc=NOW
    )
    assert report["scored"] == 0
    assert report["blocked"][status] == 1


def test_missing_features_no_invented_probabilities():
    report = v2_preview.shadow_preview([market()], [], as_of_utc=NOW)
    assert report["scored"] == 0
    assert report["blocked"]["NO_FEATURES"] == 1


def test_feature_time_after_quote_is_ineligible():
    report = v2_preview.shadow_preview(
        [market()], [features(feature_history_cutoff_utc="2026-10-13T14:01:00Z")], as_of_utc=NOW
    )
    assert report["scored"] == 0
    assert report["blocked"]["INVALID_FEATURE_CUTOFF"] == 1


def test_actual_kickoff_must_be_future():
    report = v2_preview.shadow_preview(
        [market(commence_time_utc="2026-10-12T19:00:00Z",
                snapshot_time_utc="2026-10-12T12:00:00Z")], [], as_of_utc=NOW
    )
    assert report["scored"] == 0
    assert report["blocked"]["EXPIRED_FIXTURE"] == 1


@pytest.mark.parametrize("tamper", [
    {"league": "EPL"},
    {"snapshot_time_utc": KICKOFF},
    {"commence_time_utc": "2026-10-19T19:00:00"},
    {"home_odds": 1.0},
    {"home_odds": "NaN"},
    {"home_team": "Napoli", "away_team": "Napoli"},
    {"result": "H"},
])
def test_market_invalid_inputs_fail_or_are_blocked(tamper):
    if "home_odds" in tamper:
        report = v2_preview.shadow_preview([market(**tamper)], [features()], as_of_utc=NOW)
        assert report["scored"] == 0
        assert report["blocked"]["INVALID_MARKET"] == 1
    else:
        with pytest.raises(ValueError):
            v2_preview.shadow_preview([market(**tamper)], [features()], as_of_utc=NOW)


def test_feature_identity_and_frozen_feature_list_cannot_be_guessed():
    missing = features(features={"diff_points_5": 1.0})
    with pytest.raises(ValueError, match="19-feature original"):
        v2_preview.shadow_preview([market()], [missing], as_of_utc=NOW)
    fake = features()
    fake["features"]["result"] = "H"
    with pytest.raises(ValueError, match="result fields"):
        v2_preview.shadow_preview([market()], [fake], as_of_utc=NOW)
    with pytest.raises(ValueError, match="duplicate feature identity"):
        v2_preview.shadow_preview([market()], [features(), features()], as_of_utc=NOW)


@pytest.mark.parametrize(
    "tamper",
    [
        {"away_team": "Roma"},
        {"commence_time_utc": "2026-10-20T19:00:00Z"},
    ],
)
def test_market_event_id_cannot_be_reused_for_a_conflicting_fixture(tamper):
    with pytest.raises(ValueError, match="conflicting market fixture identity for event_id"):
        v2_preview.shadow_preview(
            [market(), market(**tamper)], [features()], as_of_utc=NOW
        )


@pytest.mark.parametrize(
    "tamper",
    [
        {"away_team": "Roma"},
        {"commence_time_utc": "2026-10-20T19:00:00Z"},
    ],
)
def test_feature_event_id_cannot_be_reused_for_a_conflicting_fixture(tamper):
    with pytest.raises(ValueError, match="conflicting feature fixture identity for event_id"):
        v2_preview.shadow_preview(
            [market()], [features(), features(**tamper)], as_of_utc=NOW
        )


def test_fallback_uses_latest_qualified_observation_only():
    earlier = market(snapshot_time_utc="2026-10-13T12:00:00Z",home_odds=3.0)
    report = v2_preview.shadow_preview([market(),earlier], [features()], as_of_utc=NOW)
    assert report["scored"] == 1
    assert report["previews"][0]["market_snapshot_time_utc"] == QUOTE.replace("+00:00", "+00:00")
    with pytest.raises(ValueError, match="duplicate exact market observation"):
        v2_preview.shadow_preview([market(),market()], [features()], as_of_utc=NOW)


def _authorize_source_first_saved_quote_read(monkeypatch):
    import serie_a_v2_forward_capture as forward_capture

    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-token")
    monkeypatch.setattr(forward_capture, "require_original_forward_rights", lambda: None)
    monkeypatch.setattr(forward_capture, "require_private_repository", lambda *, token: None)
    return forward_capture._ORIGINAL_FORWARD_INTERNAL_AUTHORITY


def test_read_only_saved_supabase_query_does_not_call_provider(monkeypatch):
    import serie_a_v2_forward_capture as forward_capture

    timeline = []
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-token")
    monkeypatch.setattr(
        forward_capture, "require_original_forward_rights",
        lambda: timeline.append(("provider-rights-gate",)),
    )
    monkeypatch.setattr(
        forward_capture, "require_private_repository",
        lambda *, token: timeline.append(("private-repository-gate", token)),
    )

    class Result:
        data = [{"id": 7, **market()}]
    class Q:
        def __init__(self): self.calls = []
        def select(self, v):
            timeline.append(("select", v))
            self.calls.append(("select", v))
            assert v.startswith("id,") and "created_at" in v.split(",")
            return self
        def eq(self, k, v): self.calls.append("eq");assert (k,v)==("league","SERIE_A");return self
        def gt(self, k, v): self.calls.append("gt"); assert k=="commence_time_utc";return self
        def order(self, k, **kw):
            self.calls.append("order")
            assert (k, kw)==("id", {"desc": True})
            return self
        def limit(self, n):
            self.calls.append("limit")
            assert n==v2_preview.SAVED_QUOTE_PAGE_SIZE
            return self
        def execute(self): self.calls.append("execute");return Result()
    class DB:
        def __init__(self): self.query=Q()
        def table(self, name):
            timeline.append(("table", name))
            assert name=="odds_snapshots"
            return self.query
    db=DB()
    assert v2_preview.fetch_saved_upcoming_serie_a_quotes(
        db, now=NOW, _authorization=forward_capture._ORIGINAL_FORWARD_INTERNAL_AUTHORITY
    ) == [market()]
    assert timeline[:3] == [
        ("provider-rights-gate",),
        ("private-repository-gate", "synthetic-token"),
        ("table", "odds_snapshots"),
    ]
    assert [call[0] if isinstance(call, tuple) else call for call in db.query.calls] == [
        "select", "eq", "gt", "order", "limit", "execute"
    ]


def test_saved_quote_reader_rejects_created_at_equal_to_snapshot(monkeypatch):
    authorization = _authorize_source_first_saved_quote_read(monkeypatch)

    class Result:
        data = [{"id": 7, **market(created_at=QUOTE)}]

    class Query:
        def select(self, _value): return self
        def eq(self, *_args): return self
        def gt(self, *_args): return self
        def order(self, *_args, **_kwargs): return self
        def limit(self, _value): return self
        def execute(self): return Result()

    class DB:
        def table(self, _name): return Query()

    with pytest.raises(ValueError, match="persisted at or before snapshot time"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(
            DB(), now=NOW, _authorization=authorization
        )


def test_saved_quote_reader_uses_stable_keyset_pages_without_truncation(monkeypatch):
    authorization = _authorize_source_first_saved_quote_read(monkeypatch)
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_PAGE_SIZE", 2)
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_MAX_ROWS", 4)
    pages = {
        None: [{"id": 9, **market(event_id="event-9")},
               {"id": 8, **market(event_id="event-8")}],
        8: [{"id": 7, **market(event_id="event-7")}],
    }
    calls = []

    class Result:
        def __init__(self, data): self.data = data

    class Query:
        def __init__(self): self.cursor = None
        def select(self, value):
            assert value.startswith("id,") and "created_at" in value
            return self
        def eq(self, *_args): return self
        def gt(self, *_args): return self
        def order(self, key, **kwargs):
            assert key == "id" and kwargs == {"desc": True}
            return self
        def limit(self, value):
            assert value == 2
            return self
        def lt(self, key, value):
            assert key == "id"
            self.cursor = value
            return self
        def execute(self):
            calls.append(self.cursor)
            return Result(pages.get(self.cursor, []))

    class DB:
        def table(self, _name): return Query()

    rows = v2_preview.fetch_saved_upcoming_serie_a_quotes(
        DB(), now=NOW, _authorization=authorization
    )
    assert [row["event_id"] for row in rows] == ["event-9", "event-8", "event-7"]
    assert calls == [None, 8]
    assert all("id" not in row for row in rows)


def test_saved_quote_reader_fails_closed_on_duplicate_or_non_monotone_page_ids(monkeypatch):
    authorization = _authorize_source_first_saved_quote_read(monkeypatch)
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_PAGE_SIZE", 2)
    pages = {
        None: [{"id": 9, **market()}, {"id": 8, **market(event_id="event-8")}],
        8: [{"id": 8, **market(event_id="duplicate-id")}],
    }

    class Result:
        def __init__(self, data): self.data = data

    class Query:
        def __init__(self): self.cursor = None
        def select(self, _value): return self
        def eq(self, *_args): return self
        def gt(self, *_args): return self
        def order(self, *_args, **_kwargs): return self
        def limit(self, _value): return self
        def lt(self, _key, value): self.cursor = value; return self
        def execute(self): return Result(pages.get(self.cursor, []))

    class DB:
        def table(self, _name): return Query()

    with pytest.raises(ValueError, match="duplicate or non-monotone id"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(
            DB(), now=NOW, _authorization=authorization
        )


@pytest.mark.parametrize("bad_id", [None, 0, -1, True, "7"])
def test_saved_quote_reader_rejects_missing_or_invalid_primary_key(monkeypatch, bad_id):
    authorization = _authorize_source_first_saved_quote_read(monkeypatch)

    class Result:
        data = [{"id": bad_id, **market()}]

    class Query:
        def select(self, _value): return self
        def eq(self, *_args): return self
        def gt(self, *_args): return self
        def order(self, *_args, **_kwargs): return self
        def limit(self, _value): return self
        def execute(self): return Result()

    class DB:
        def table(self, _name): return Query()

    with pytest.raises(ValueError, match="invalid primary key"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(
            DB(), now=NOW, _authorization=authorization
        )


def test_saved_quote_reader_enforces_bounded_page_and_row_counts(monkeypatch):
    authorization = _authorize_source_first_saved_quote_read(monkeypatch)
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_PAGE_SIZE", 2)
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_MAX_ROWS", 3)
    pages = {
        None: [{"id": 9, **market()}, {"id": 8, **market(event_id="event-8")}],
        8: [{"id": 7, **market(event_id="event-7")},
            {"id": 6, **market(event_id="event-6")}],
    }

    class Result:
        def __init__(self, data): self.data = data

    class Query:
        def __init__(self): self.cursor = None
        def select(self, _value): return self
        def eq(self, *_args): return self
        def gt(self, *_args): return self
        def order(self, *_args, **_kwargs): return self
        def limit(self, _value): return self
        def lt(self, _key, value): self.cursor = value; return self
        def execute(self): return Result(pages.get(self.cursor, []))

    class DB:
        def table(self, _name): return Query()

    with pytest.raises(ValueError, match="pagination safety limit exceeded"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(
            DB(), now=NOW, _authorization=authorization
        )


def test_saved_quote_reader_rejects_naive_capture_clock(monkeypatch):
    authorization = _authorize_source_first_saved_quote_read(monkeypatch)
    with pytest.raises(ValueError, match="real UTC offset"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(
            object(), now=datetime(2026, 10, 13, 15, 0), _authorization=authorization
        )


def test_saved_quote_reader_requires_internal_source_first_capability_before_database_access():
    calls = []

    class DB:
        def table(self, name):
            calls.append(name)
            raise AssertionError("database must not be accessed without source-first authority")

    with pytest.raises(PermissionError, match="unchecked original-forward helper is internal"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(DB(), now=NOW)
    assert calls == []


def test_saved_quote_reader_requires_provider_rights_before_database_access(monkeypatch):
    import serie_a_v2_forward_capture as forward_capture

    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-token")
    calls = []

    def deny_provider_rights():
        raise PermissionError("provider rights denied")

    monkeypatch.setattr(forward_capture, "require_original_forward_rights", deny_provider_rights)
    monkeypatch.setattr(forward_capture, "require_private_repository", lambda **_kwargs: None)

    class DB:
        def table(self, name):
            calls.append(name)
            raise AssertionError("database must not be accessed without provider rights")

    with pytest.raises(PermissionError, match="provider rights denied"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(
            DB(), now=NOW, _authorization=forward_capture._ORIGINAL_FORWARD_INTERNAL_AUTHORITY
        )
    assert calls == []


def test_shadow_preview_rejects_missing_or_not_strictly_after_snapshot_persistence():
    missing = market()
    del missing["created_at"]
    with pytest.raises(ValueError, match="missing created_at"):
        v2_preview.shadow_preview([missing], [features()], as_of_utc=NOW)

    for created_at in ("2026-10-13T13:59:59Z", QUOTE):
        with pytest.raises(ValueError, match="persisted at or before snapshot time"):
            v2_preview.shadow_preview(
                [market(created_at=created_at)], [features()], as_of_utc=NOW
            )

    with pytest.raises(ValueError, match="persisted at or after kickoff"):
        v2_preview.shadow_preview(
            [market(created_at=KICKOFF)], [features()], as_of_utc=NOW
        )


def test_quote_persisted_after_capture_clock_is_blocked():
    report = v2_preview.shadow_preview(
        [market(created_at="2026-10-13T16:00:00Z")], [features()], as_of_utc=NOW
    )
    assert report["scored"] == 0
    assert report["blocked"]["FUTURE_QUOTE"] == 1




def test_research_no_promotion_or_outcome_read_source():
    src = Path("serie_a_v2_frozen_shadow_preview.py").read_text(encoding="utf-8")
    for forbidden in ("api.the-odds-api.com",".upsert(", ".insert(", ".update(", ".delete(",
                      "pickle.dump(", "joblib.dump(", "product_prediction_snapshots"):
        assert forbidden not in src
    assert '"eligible_for_frozen_prospective_cohort": False' in src
    assert '"eligible_for_product_publication": False' in src
    assert '"market_fallback_is_ai_model": False' in src



def test_entirely_imputed_inputs_are_not_treated_as_real_v2_forecasts():
    candidate = v2_preview.load_verified_original()
    missing = features(features={name: None for name in candidate["features"]})
    report = v2_preview.shadow_preview([market()], [missing], as_of_utc=NOW)
    assert report["scored"] == 0
    assert report["blocked"]["ALL_FEATURES_MEDIAN_IMPUTED"] == 1
    assert report["previews"] == []
    assert report["no_bet"] is True


def test_preserve_exact_frozen_predictions_with_explicit_imputation_diagnostics():
    report = v2_preview.shadow_preview([market()], [features()], as_of_utc=NOW)
    row = report["previews"][0]
    original = v2_preview.load_verified_original()
    assert row["observed_frozen_feature_count"] == 15
    assert row["median_imputed_frozen_feature_count"] == 4
    assert row["observed_frozen_feature_count"] + row["median_imputed_frozen_feature_count"] == len(original["features"])
    assert row["source_data_quality"] == "PARTIAL_MEDIAN_IMPUTATION"
    assert row["median_imputed_feature_names"] == [original["features"][i] for i in (0, 6, 12, 18)]
    assert row["historical_team_coverage"] is None
    assert row["market_1x2"] == pytest.approx(row["active_market_fallback_1x2"])
    assert row["no_bet"] is True


def test_cli_default_denies_before_database_import(monkeypatch, tmp_path):
    import builtins
    import sys
    import serie_a_v2_frozen_shadow_preview as preview

    features = tmp_path / "features.json"
    features.write_text("[]", encoding="utf-8")
    monkeypatch.setenv("GITHUB_TOKEN", "")
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_frozen_shadow_preview.py",
        "--features-json", str(features),
        "--saved-supabase-quotes",
    ])
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "database":
            raise AssertionError("database must not be imported while V2 live access is held")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    with pytest.raises(PermissionError, match="MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"):
        preview.main()


def test_cli_rejects_public_repository_before_database_import(monkeypatch, tmp_path):
    import builtins
    import sys
    import serie_a_v2_forward_capture as forward
    import serie_a_v2_frozen_shadow_preview as preview

    features = tmp_path / "features.json"
    features.write_text("[]", encoding="utf-8")
    events = []
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-read-only-token")
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(sys, "argv", [
        "serie_a_v2_frozen_shadow_preview.py",
        "--features-json", str(features),
        "--saved-supabase-quotes",
    ])

    def reject_public_repository(*, token):
        events.append(("private_repository_check", token))
        raise PermissionError("exact repository is public")

    monkeypatch.setattr(forward, "require_original_forward_rights", lambda: None)
    monkeypatch.setattr(forward, "require_private_repository", reject_public_repository)
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "database":
            raise AssertionError("database must not be imported for a public repository")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    with pytest.raises(PermissionError, match="exact repository is public"):
        preview.main()
    assert events == [("private_repository_check", "synthetic-read-only-token")]


def test_standalone_frozen_shadow_cli_refuses_non_source_first_quote_reads(monkeypatch):
    import builtins
    import serie_a_v2_forward_capture as forward
    import serie_a_v2_frozen_shadow_preview as preview

    events = []
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-read-only-token")
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setattr(forward, "require_original_forward_rights",
                        lambda: events.append("provider-rights"))
    monkeypatch.setattr(forward, "require_private_repository",
                        lambda *, token: events.append(("private-repository", token)))
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "database":
            raise AssertionError("retired standalone CLI must never import database")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    with pytest.raises(RuntimeError, match="standalone frozen-shadow CLI is retired"):
        preview.main()
    assert events == ["provider-rights", ("private-repository", "synthetic-read-only-token")]
