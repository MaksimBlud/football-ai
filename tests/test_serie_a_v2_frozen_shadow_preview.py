"""Real original V2 JSON weights; strict read-only preview and refusal tests."""
from datetime import datetime, timedelta, timezone
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest

import market_anchor_1x2_v2_shadow as v2
import serie_a_v2_frozen_shadow_preview as v2_preview
import serie_a_v2_forward_capture as forward_capture

NOW = datetime(2026, 10, 13, 15, 0, tzinfo=timezone.utc)
KICKOFF = "2026-10-19T19:00:00Z"
QUOTE = "2026-10-13T14:00:00+00:00"
CUTOFF = "2026-10-13T13:00:00Z"


@pytest.fixture(autouse=True)
def allow_synthetic_saved_quote_rights(monkeypatch):
    monkeypatch.setattr(forward_capture, "require_v2_forward_access", lambda: None)


def saved_row(row_id: int, **overrides):
    row = {
        "id": row_id,
        **market(),
        "created_at": "2026-10-13T14:30:00Z",
    }
    row.update(overrides)
    return row


def read_saved(client, *, now=NOW):
    return v2_preview.fetch_saved_upcoming_serie_a_quotes(
        client, now=now,
        _authorization=forward_capture._ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
    )


def market(**overrides):
    row = {
        "league": "SERIE_A", "event_id": "event-serie-a-001",
        "home_team": "Inter", "away_team": "Napoli",
        "commence_time_utc": KICKOFF, "snapshot_time_utc": QUOTE,
        "home_odds": 2.4, "draw_odds": 3.2, "away_odds": 3.0,
    }
    row.update(overrides)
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


def test_fallback_uses_latest_qualified_observation_only():
    earlier = market(snapshot_time_utc="2026-10-13T12:00:00Z",home_odds=3.0)
    report = v2_preview.shadow_preview([market(),earlier], [features()], as_of_utc=NOW)
    assert report["scored"] == 1
    assert report["previews"][0]["market_snapshot_time_utc"] == QUOTE.replace("+00:00", "+00:00")
    with pytest.raises(ValueError, match="duplicate exact market observation"):
        v2_preview.shadow_preview([market(),market()], [features()], as_of_utc=NOW)


def test_read_only_saved_supabase_query_does_not_call_provider():
    class Result:
        data = [saved_row(7)]
    class Q:
        def __init__(self):
            self.calls = []
            self.selected = None
        def select(self, value):
            self.calls.append("select")
            self.selected = value
            return self
        def eq(self, key, value):
            self.calls.append("eq")
            assert (key, value) == ("league", "SERIE_A")
            return self
        def gt(self, key, value):
            self.calls.append("gt")
            assert key == "commence_time_utc"
            return self
        def order(self, key, **kwargs):
            self.calls.append("order")
            assert (key, kwargs) == ("id", {"desc": True})
            return self
        def limit(self, n):
            self.calls.append("limit")
            assert n == v2_preview.SAVED_QUOTE_PAGE_SIZE
            return self
        def execute(self):
            self.calls.append("execute")
            return Result()
    class DB:
        def __init__(self):
            self.query = Q()
        def table(self, name):
            assert name == "odds_snapshots"
            return self.query
    db = DB()
    assert read_saved(db) == [market() | {"created_at": "2026-10-13T14:30:00Z"}]
    assert db.query.selected.startswith("id,created_at,")
    assert db.query.calls == ["select", "eq", "gt", "order", "limit", "execute"]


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

def test_saved_quote_reader_requires_source_first_authority_before_database_access():
    calls = []

    class DB:
        def table(self, name):
            calls.append(name)
            raise AssertionError("database must not be accessed without source-first authority")

    with pytest.raises(PermissionError, match="unchecked original-forward helper is internal"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(DB(), now=NOW)
    assert calls == []


def test_saved_quote_reader_requires_provider_and_private_storage_rights_before_database_access(monkeypatch):
    calls = []

    def deny_rights():
        raise PermissionError("provider or private-storage preflight denied")

    monkeypatch.setattr(forward_capture, "require_v2_forward_access", deny_rights)

    class DB:
        def table(self, name):
            calls.append(name)
            raise AssertionError("database must not be accessed without rights")

    with pytest.raises(PermissionError, match="provider or private-storage preflight denied"):
        v2_preview.fetch_saved_upcoming_serie_a_quotes(
            DB(), now=NOW,
            _authorization=forward_capture._ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
        )
    assert calls == []


def test_standalone_frozen_shadow_cli_is_retired_before_database_import(monkeypatch):
    import builtins

    monkeypatch.setattr(forward_capture, "require_v2_forward_access", lambda: None)
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "database":
            raise AssertionError("retired standalone CLI must never import database")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    with pytest.raises(RuntimeError, match="standalone frozen-shadow CLI is retired"):
        v2_preview.main()

def test_saved_quote_reader_uses_stable_keyset_pages_without_truncation(monkeypatch):
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_PAGE_SIZE", 2)
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_MAX_ROWS", 4)
    pages = {
        None: [saved_row(9, event_id="event-9"), saved_row(8, event_id="event-8")],
        8: [saved_row(7, event_id="event-7")],
    }
    calls = []

    class Result:
        def __init__(self, data): self.data = data

    class Query:
        def __init__(self): self.cursor = None
        def select(self, value):
            assert value.startswith("id,created_at,")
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

    rows = read_saved(DB())
    assert [row["event_id"] for row in rows] == ["event-9", "event-8", "event-7"]
    assert calls == [None, 8]
    assert all("id" not in row for row in rows)
    assert all("created_at" in row for row in rows)


def test_saved_quote_reader_fails_closed_on_duplicate_or_non_monotone_page_ids(monkeypatch):
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_PAGE_SIZE", 2)
    pages = {
        None: [saved_row(9), saved_row(8, event_id="event-8")],
        8: [saved_row(8, event_id="duplicate-id")],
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
        read_saved(DB())


def test_saved_quote_reader_enforces_bounded_page_and_row_counts(monkeypatch):
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_PAGE_SIZE", 2)
    monkeypatch.setattr(v2_preview, "SAVED_QUOTE_MAX_ROWS", 3)
    pages = {
        None: [saved_row(9), saved_row(8, event_id="event-8")],
        8: [saved_row(7, event_id="event-7"), saved_row(6, event_id="event-6")],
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
        read_saved(DB())


def test_saved_quote_reader_rejects_naive_capture_clock():
    with pytest.raises(ValueError, match="real UTC offset"):
        read_saved(object(), now=datetime(2026, 10, 13, 15, 0))


def test_saved_quote_reader_rejects_missing_or_late_persistence_timestamp():
    class Result:
        def __init__(self, data): self.data = data
    class Query:
        def __init__(self, row): self.row = row
        def select(self, _value): return self
        def eq(self, *_args): return self
        def gt(self, *_args): return self
        def order(self, *_args, **_kwargs): return self
        def limit(self, _value): return self
        def execute(self): return Result([self.row])
    class DB:
        def __init__(self, row): self.row = row
        def table(self, _name): return Query(self.row)

    missing = saved_row(1)
    missing.pop("created_at")
    with pytest.raises(ValueError, match="missing created_at"):
        read_saved(DB(missing))
    late = saved_row(2, created_at=QUOTE)
    with pytest.raises(ValueError, match="persisted at or before snapshot time"):
        read_saved(DB(late))

