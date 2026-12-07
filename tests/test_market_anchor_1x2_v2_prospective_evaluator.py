"""Offline tests for the gated original MARKET_ANCHOR_1X2_V2 evaluator."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import json
import math
from pathlib import Path

import pytest

import market_anchor_1x2_v2_prospective_evaluator as evaluator
import market_anchor_1x2_v2_completed_fixture_gate as gate_module
from market_anchor_1x2_v2_completed_fixture_gate import (
    _read_completed_fixture_gate_at,
    read_completed_fixture_gate,
)
from market_anchor_1x2_v2_prospective_evaluator import (
    EXPERIMENT_ID,
    FROZEN_CANDIDATE_SHA256,
    MIN_COMPLETED_ELIGIBLE_FORECASTS,
    COHORT_PREREGISTRATION_COMMIT_SHA,
    COHORT_FROZEN_AT_UTC,
    PRIMARY_SEASON_START,
    PRIMARY_SEASON_END,
    evaluate_after_gate,
)


def make_forecasts(n=30):
    rows = []
    start = date(2026, 10, 20)
    for i in range(n):
        match_date = (start + timedelta(days=i)).isoformat()
        rows.append({
            "experiment_id": EXPERIMENT_ID,
            "evidence_class": "PROSPECTIVE_SHADOW",
            "league": "SERIE_A",
            "event_id": f"provider-event-{i}",
            "match_date": match_date,
            "home_team": f"Home {i}",
            "away_team": f"Away {i}",
            "candidate_sha256": FROZEN_CANDIDATE_SHA256,
            "active_lambda": 0.0,
            "shadow_residual_lambda": 1.0,
            "no_bet": True,
            "eligible_for_current_form_forward_shadow": True,
            "eligible_for_product_publication": False,
            "shadow_evidence_status": "SOURCE_ARCHIVE_AND_PARENT_RUN_VERIFIED_BEFORE_QUOTE",
            "source_artifact_id": 123456,
            "source_archive_sha256": "a" * 64,
            "source_observed_at_utc": "2026-10-18T08:30:00Z",
            "source_archive_created_at_utc": "2026-10-18T08:35:00Z",
            "source_parent_run_id": 654321,
            "source_parent_run_sha": "b" * 40,
            "source_parent_run_completed_at_utc": "2026-10-18T08:40:00Z",
            "quote_time_utc": "2026-10-18T09:00:00Z",
            "forecast_captured_at_utc": "2026-10-18T09:01:00Z",
            "kickoff_utc": f"{match_date}T18:00:00Z",
            "market_1x2": [0.50, 0.30, 0.20],
            "active_market_fallback_1x2": [0.50, 0.30, 0.20],
            "incumbent_1x2": [0.55, 0.25, 0.20],
            "incumbent_evidence": {
                "league": "SERIE_A",
                "match_date": match_date,
                "home_team": f"Home {i}",
                "away_team": f"Away {i}",
                "kickoff_utc": f"{match_date}T18:00:00Z",
                "model_version": "frozen-incumbent-test-v1",
                "artifact_sha256": "c" * 64,
                "source_record_id": f"incumbent-snapshot-{i}",
                "generated_at_utc": "2026-10-18T08:55:00Z",
                "history_cutoff_utc": "2026-10-18T08:30:00Z",
            },
            "shadow_v2_residual_1x2": [0.70, 0.20, 0.10],
        })
    return rows


def identities(rows):
    return {(row["match_date"], row["home_team"], row["away_team"]) for row in rows}


def make_completed_gate_attestation(completed, *, captured_at_utc="2026-11-19T00:00:00Z"):
    normalized = {tuple(item) for item in completed}
    captured = evaluator._utc(captured_at_utc, "test captured_at_utc")
    return {
        "schema_version": evaluator.COMPLETED_FIXTURE_GATE_SCHEMA,
        "source_table": evaluator.COMPLETED_FIXTURE_GATE_SOURCE_TABLE,
        "selected_columns": list(evaluator.COMPLETED_FIXTURE_GATE_COLUMNS),
        "league": evaluator.PRIMARY_LEAGUE,
        "season": "2026-2027",
        "query_contract_id": evaluator.COMPLETED_FIXTURE_GATE_QUERY_CONTRACT_ID,
        "query_contract_sha256": evaluator.COMPLETED_FIXTURE_GATE_QUERY_CONTRACT_SHA256,
        "captured_at_utc": captured.isoformat().replace("+00:00", "Z"),
        "cutoff_date_exclusive_utc": captured.date().isoformat(),
        "completed_fixture_identity_count": len(normalized),
        "completed_fixture_identity_sha256": evaluator._sha_fixture_set(normalized),
        "outcome_columns_selected": False,
        "target_outcomes_read": False,
    }


def evaluate_with_gate_attestation(rows, completed, outcome_loader, *, attestation=None):
    completed_set = set(completed)
    evidence = (
        make_completed_gate_attestation(completed_set)
        if attestation is None else attestation
    )
    return evaluate_after_gate(
        rows,
        completed_set,
        outcome_loader,
        completed_fixture_gate_attestation=evidence,
    )


TEST_INCUMBENT_REFERENCE = {
    "model_version": "frozen-incumbent-test-v1",
    "artifact_sha256": "c" * 64,
}


def pin_test_incumbent(monkeypatch):
    monkeypatch.setattr(evaluator, "FROZEN_INCUMBENT_REFERENCE", dict(TEST_INCUMBENT_REFERENCE))


def test_missing_completed_fixture_gate_attestation_fails_before_outcome_read():
    rows = make_forecasts(30)
    called = []
    with pytest.raises(ValueError, match="explicit metadata-only attestation"):
        evaluate_after_gate(
            rows,
            identities(rows),
            lambda keys: called.append(keys) or {key: "H" for key in keys},
        )
    assert called == []


def test_completed_fixture_gate_attestation_rejects_future_fixture_identities():
    rows = make_forecasts(30)
    completed = identities(rows)
    attestation = make_completed_gate_attestation(
        completed, captured_at_utc="2026-10-28T03:00:00Z"
    )
    called = []
    with pytest.raises(ValueError, match="not completed before the metadata cutoff"):
        evaluate_after_gate(
            rows,
            completed,
            lambda keys: called.append(keys) or {key: "H" for key in keys},
            completed_fixture_gate_attestation=attestation,
        )
    assert called == []


def test_completed_fixture_gate_attestation_digest_and_query_contract_are_enforced():
    rows = make_forecasts(30)
    completed = identities(rows)
    called = []
    attestation = make_completed_gate_attestation(completed)
    attestation["completed_fixture_identity_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="digest does not match"):
        evaluate_after_gate(
            rows,
            completed,
            lambda keys: called.append(keys) or {key: "H" for key in keys},
            completed_fixture_gate_attestation=attestation,
        )
    assert called == []
    attestation = make_completed_gate_attestation(completed)
    attestation["selected_columns"] = ["match_date", "home_team", "away_team", "result"]
    with pytest.raises(ValueError, match="frozen identity-only query contract"):
        evaluate_after_gate(
            rows,
            completed,
            lambda keys: called.append(keys) or {key: "H" for key in keys},
            completed_fixture_gate_attestation=attestation,
        )
    assert called == []


def test_completed_fixture_query_contract_sha_is_pinned():
    assert evaluator.COMPLETED_FIXTURE_GATE_QUERY_CONTRACT_SHA256 == "181d76b75c092d46b57535591abbb4e625c3e54e9b0f876402c9a3e0ed2457fb"
    assert evaluator.COMPLETED_FIXTURE_GATE_QUERY_CONTRACT == (
        "SELECT match_date, home_team, away_team FROM public.league_finished_results "
        "WHERE league = 'SERIE_A' AND season = '2026-2027' "
        "AND match_date >= DATE '2026-07-01' AND match_date < :cutoff_date_exclusive"
    )


def test_29_completed_primary_forecasts_do_not_call_outcome_loader():
    rows = make_forecasts(30)
    called = []
    report = evaluate_with_gate_attestation(
        rows,
        identities(rows[:29]),
        lambda keys: called.append(keys) or {key: "H" for key in keys},
    )
    assert report["status"] == "OUTCOME_READ_GATE_CLOSED"
    assert report["eligible_completed_forecasts"] == 29
    assert report["outcome_read_gate_open"] is False
    assert report["target_outcomes_read"] is False
    assert report["metrics"] is None
    assert "paired_bootstrap_uncertainty" not in report
    assert called == []


def test_exact_30_gate_scores_all_three_frozen_comparators_after_lazy_read(monkeypatch):
    pin_test_incumbent(monkeypatch)
    rows = make_forecasts(30)
    called = []

    def loader(keys):
        called.append(keys)
        return {key: "H" for key in keys}

    report = evaluate_with_gate_attestation(rows, identities(rows), loader)
    assert len(called) == 1
    assert called[0] == frozenset(identities(rows))
    assert report["status"] == "EVALUATED_RESEARCH_ONLY"
    assert report["eligible_completed_forecasts"] == 30
    assert report["scored_forecasts"] == 30
    assert report["target_outcomes_read"] is True
    assert report["metrics"]["market"]["brier"] == pytest.approx(0.38)
    assert report["metrics"]["market"]["log_loss"] == pytest.approx(-math.log(0.50))
    assert report["metrics"]["incumbent"]["brier"] == pytest.approx(0.305)
    assert report["metrics"]["shadow"]["brier"] == pytest.approx(0.14)
    assert report["metrics"]["shadow"]["log_loss"] == pytest.approx(-math.log(0.70))
    uncertainty = report["paired_bootstrap_uncertainty"]
    assert uncertainty["resampling_unit"] == "fixture"
    assert uncertainty["bootstrap_replicates"] == 10_000
    assert uncertainty["descriptive_only"] is True
    assert uncertainty["not_used_for_review_signal_or_gate"] is True
    for metric in ("brier", "log_loss"):
        summary = uncertainty["vs_market"][metric]
        assert summary["n"] == 30
        assert summary["mean_paired_delta_shadow_minus_benchmark"] == pytest.approx(
            report["deltas_shadow_minus_market"][metric]
        )
        assert summary["percentile_95_ci_lower"] == pytest.approx(
            summary["mean_paired_delta_shadow_minus_benchmark"]
        )
        assert summary["percentile_95_ci_upper"] == pytest.approx(
            summary["mean_paired_delta_shadow_minus_benchmark"]
        )
        assert summary["bootstrap_fraction_mean_delta_below_zero"] == 1.0
    assert report["review_signal"] is True
    assert report["no_bet"] is True
    assert report["automatic_promotion"] is False
    assert '"H"' not in json.dumps(report)


def test_paired_bootstrap_summary_is_deterministic_and_resamples_fixture_differences():
    shadow = [0.10, 0.40, 0.20]
    market = [0.20, 0.30, 0.30]
    first = evaluator._paired_bootstrap_summary(
        shadow, market, seed=17, replicates=2_000
    )
    second = evaluator._paired_bootstrap_summary(
        shadow, market, seed=17, replicates=2_000
    )
    assert first == second
    assert first["n"] == 3
    assert first["mean_paired_delta_shadow_minus_benchmark"] == pytest.approx(-1.0 / 30.0)
    assert first["percentile_95_ci_lower"] <= first["mean_paired_delta_shadow_minus_benchmark"]
    assert first["percentile_95_ci_upper"] >= first["mean_paired_delta_shadow_minus_benchmark"]
    assert 0.0 <= first["bootstrap_fraction_mean_delta_below_zero"] <= 1.0


def test_paired_bootstrap_rejects_unpaired_and_nonfinite_inputs():
    with pytest.raises(ValueError, match="same non-zero length"):
        evaluator._paired_bootstrap_summary([0.1], [0.2, 0.3], seed=1)
    with pytest.raises(ValueError, match="finite"):
        evaluator._paired_bootstrap_summary([float("nan")], [0.2], seed=1)


def test_future_forecasts_do_not_count_toward_completed_gate():
    rows = make_forecasts(30)
    called = []
    report = evaluate_with_gate_attestation(
        rows,
        identities(rows[:20]),
        lambda keys: called.append(keys) or {key: "H" for key in keys},
    )
    assert report["eligible_completed_forecasts"] == 20
    assert report["outcome_read_gate_open"] is False
    assert called == []


@pytest.mark.parametrize("field,value", [
    ("candidate_sha256", "0" * 64),
    ("active_lambda", 1.0),
    ("shadow_residual_lambda", 0.0),
    ("no_bet", False),
    ("eligible_for_product_publication", True),
    ("shadow_evidence_status", "UNVERIFIED_SOURCE"),
    ("source_archive_sha256", "bad"),
])
def test_contract_or_source_provenance_drift_fails_before_outcome_read(field, value):
    rows = make_forecasts(30)
    rows[0][field] = value
    called = []
    with pytest.raises(ValueError):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_source_after_quote_fails_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["source_archive_created_at_utc"] = "2026-10-18T09:00:00Z"
    called = []
    with pytest.raises(ValueError, match="ordering"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_offsetless_clock_fails_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["quote_time_utc"] = "2026-09-02T01:00:00"
    called = []
    with pytest.raises(ValueError, match="UTC offset"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_precontract_quote_is_rejected_before_outcome_read():
    rows = make_forecasts(30)
    row = rows[0]
    row["source_observed_at_utc"] = "2026-10-18T07:30:00Z"
    row["source_archive_created_at_utc"] = "2026-10-18T07:35:00Z"
    row["source_parent_run_completed_at_utc"] = "2026-10-18T07:40:00Z"
    row["quote_time_utc"] = "2026-10-18T08:00:00Z"
    row["forecast_captured_at_utc"] = "2026-10-18T08:01:00Z"
    row["incumbent_evidence"]["history_cutoff_utc"] = "2026-10-18T07:25:00Z"
    row["incumbent_evidence"]["generated_at_utc"] = "2026-10-18T07:50:00Z"
    called = []
    with pytest.raises(ValueError, match="preregistration time"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_forecast_outside_frozen_2026_27_season_is_rejected_before_outcome_read():
    rows = make_forecasts(30)
    original_completed = identities(rows)
    rows[0]["match_date"] = "2027-07-01"
    rows[0]["kickoff_utc"] = "2027-07-01T18:00:00Z"
    called = []
    with pytest.raises(ValueError, match="outside the frozen 2026/27 primary season"):
        evaluate_after_gate(
            rows,
            original_completed,
            lambda keys: called.append(keys) or {},
            completed_fixture_gate_attestation=make_completed_gate_attestation(original_completed),
        )
    assert called == []


def test_preregistration_cutoff_and_season_are_explicitly_pinned():
    assert COHORT_PREREGISTRATION_COMMIT_SHA == "9df6f63db10e0128aff89c38fb8c6d88703ef8b8"
    assert COHORT_FROZEN_AT_UTC.isoformat() == "2026-10-18T08:15:32+00:00"
    assert PRIMARY_SEASON_START.isoformat() == "2026-07-01"
    assert PRIMARY_SEASON_END.isoformat() == "2027-06-30"


def test_kickoff_utc_date_must_match_fixture_identity_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["kickoff_utc"] = "2026-10-02T18:00:00Z"
    called = []
    with pytest.raises(ValueError, match="kickoff UTC date"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_stale_source_or_quote_fails_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["source_observed_at_utc"] = "2026-08-31T00:00:00Z"
    rows[0]["incumbent_evidence"]["history_cutoff_utc"] = "2026-08-30T00:00:00Z"
    called = []
    with pytest.raises(ValueError, match="24-hour"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_forecast_payload_with_outcome_fields_is_rejected_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["result"] = "H"
    called = []
    with pytest.raises(ValueError, match="outcome/score field"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


@pytest.mark.parametrize("key", [
    "home_goal", "away_goal", "goals_home", "goals_away",
    "home_ft_goals", "away_ft_goals",
    "full_time_home_goals", "full_time_away_goals",
    "final_home_goals", "final_away_goals",
    "winner", "winning_team", "match_winner",
    "home_win", "away_win", "is_draw", "draw",
])
def test_common_target_outcome_aliases_are_rejected_before_outcome_read(key):
    rows = make_forecasts(30)
    rows[0][key] = 1
    called = []
    with pytest.raises(ValueError, match="outcome/score field"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_duplicate_event_or_fixture_identity_fails_closed():
    rows = make_forecasts(30)
    rows[1]["event_id"] = rows[0]["event_id"]
    called = []
    with pytest.raises(ValueError, match="duplicate provider event_id"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []

    rows = make_forecasts(30)
    rows[1]["match_date"] = rows[0]["match_date"]
    rows[1]["home_team"] = rows[0]["home_team"]
    rows[1]["away_team"] = rows[0]["away_team"]
    rows[1]["kickoff_utc"] = rows[0]["kickoff_utc"]
    rows[1]["incumbent_evidence"]["league"] = rows[1]["league"]
    rows[1]["incumbent_evidence"]["match_date"] = rows[1]["match_date"]
    rows[1]["incumbent_evidence"]["home_team"] = rows[1]["home_team"]
    rows[1]["incumbent_evidence"]["away_team"] = rows[1]["away_team"]
    rows[1]["incumbent_evidence"]["kickoff_utc"] = rows[1]["kickoff_utc"]
    with pytest.raises(ValueError, match="duplicate canonical fixture"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_missing_incumbent_vector_is_not_silently_replaced_by_market(monkeypatch):
    pin_test_incumbent(monkeypatch)
    rows = make_forecasts(30)
    del rows[0]["incumbent_1x2"]
    called = []
    with pytest.raises(ValueError, match="missing required fields"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_market_fallback_must_equal_market_at_frozen_lambda_zero():
    rows = make_forecasts(30)
    rows[0]["active_market_fallback_1x2"] = [0.51, 0.29, 0.20]
    called = []
    with pytest.raises(ValueError, match="exactly the de-vigged market"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_review_signal_requires_shadow_to_beat_both_comparators_on_both_metrics(monkeypatch):
    pin_test_incumbent(monkeypatch)
    rows = make_forecasts(30)
    for row in rows:
        row["incumbent_1x2"] = [0.80, 0.10, 0.10]
    report = evaluate_with_gate_attestation(rows, identities(rows), lambda keys: {key: "H" for key in keys})
    assert report["shadow_beats_market_on_both_metrics"] is True
    assert report["shadow_beats_incumbent_on_both_metrics"] is False
    assert report["review_signal"] is False


def test_outcome_loader_must_return_exactly_the_gated_fixture_set(monkeypatch):
    pin_test_incumbent(monkeypatch)
    rows = make_forecasts(30)
    called = []
    def incomplete_loader(keys):
        called.append(keys)
        return {next(iter(keys)): "H"}
    with pytest.raises(ValueError, match="exactly one outcome"):
        evaluate_with_gate_attestation(rows, identities(rows), incomplete_loader)
    assert len(called) == 1


def test_30_completed_forecasts_do_not_read_outcomes_without_pinned_incumbent(monkeypatch):
    monkeypatch.setattr(evaluator, "FROZEN_INCUMBENT_REFERENCE", None)
    rows = make_forecasts(30)
    # Match the real current-form forward artifact: market + V2 shadow only.
    # No same-league incumbent exists, so no incumbent fields may be invented.
    for row in rows:
        row.pop("incumbent_1x2")
        row.pop("incumbent_evidence")
    called = []
    report = evaluate_with_gate_attestation(
        rows,
        identities(rows),
        lambda keys: called.append(keys) or {key: "H" for key in keys},
    )
    assert report["status"] == "EVALUATION_BLOCKED_UNPINNED_INCUMBENT"
    assert report["eligible_completed_forecasts"] == 30
    assert report["frozen_incumbent_reference_pinned"] is False
    assert report["outcome_read_gate_open"] is False
    assert report["target_outcomes_read"] is False
    assert report["metrics"] is None
    assert called == []


def test_incumbent_evidence_must_match_frozen_reference_before_outcome_read(monkeypatch):
    pin_test_incumbent(monkeypatch)
    rows = make_forecasts(30)
    rows[0]["incumbent_evidence"]["artifact_sha256"] = "d" * 64
    called = []
    with pytest.raises(ValueError, match="does not match the frozen incumbent reference"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_legacy_xgboost_incumbent_evidence_is_rejected_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["incumbent_evidence"]["model_version"] = "legacy-xgboost-production"
    called = []
    with pytest.raises(ValueError, match="legacy XGBoost incumbent evidence is forbidden"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_duplicate_incumbent_source_record_id_fails_closed(monkeypatch):
    pin_test_incumbent(monkeypatch)
    rows = make_forecasts(30)
    rows[1]["incumbent_evidence"]["source_record_id"] = rows[0]["incumbent_evidence"]["source_record_id"]
    called = []
    with pytest.raises(ValueError, match="duplicate incumbent source record ID"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_incumbent_prediction_must_not_follow_quote(monkeypatch):
    pin_test_incumbent(monkeypatch)
    rows = make_forecasts(30)
    rows[0]["incumbent_evidence"]["generated_at_utc"] = "2026-10-18T09:01:00Z"
    called = []
    with pytest.raises(ValueError, match="must not follow the quote"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_incumbent_history_cutoff_must_not_exceed_v2_source_observation():
    rows = make_forecasts(30)
    # This comparator was generated before the market quote, but its declared
    # history cutoff is later than the source observation used by V2.
    # It therefore has an information-time advantage and must fail closed.
    rows[0]["incumbent_evidence"]["history_cutoff_utc"] = "2026-10-18T08:31:00Z"
    called = []
    with pytest.raises(ValueError, match="same-information-time comparison"):
        evaluate_with_gate_attestation(rows, identities(rows), lambda keys: called.append(keys) or {})
    assert called == []


def test_current_form_policy_matches_evaluator_frozen_constants():
    root = Path(__file__).resolve().parents[1]
    policy = json.loads((root / "experiments/market_anchor_1x2_v2_current_form_policy.json").read_text())
    assert policy["experiment_id"] == EXPERIMENT_ID
    assert policy["frozen_original_candidate"]["artifact_sha256"] == FROZEN_CANDIDATE_SHA256
    assert policy["frozen_original_candidate"]["active_lambda"] == 0.0
    assert policy["frozen_original_candidate"]["shadow_residual_lambda"] == 1.0
    assert policy["target_outcome_evaluation_gate"]["minimum_completed_eligible_prospective_forecasts"] == MIN_COMPLETED_ELIGIBLE_FORECASTS
    assert evaluator.FROZEN_INCUMBENT_REFERENCE is None
    assert "frozen_incumbent_reference" not in policy["target_outcome_evaluation_gate"]
    assert set(policy["target_outcome_evaluation_gate"]["required_comparison"]) == {
        "DE_VIGGED_MARKET", "FROZEN_PRODUCTION_INCUMBENT", "INACTIVE_LAMBDA_1_RESIDUAL_SHADOW"
    }


@pytest.mark.parametrize("key", ["home_winner_flag", "home_won", "match_decision", "winner_code"])
def test_unknown_top_level_fields_fail_closed_before_outcome_read(key):
    rows = make_forecasts(30)
    rows[0][key] = True
    called = []
    with pytest.raises(ValueError, match="unapproved fields"):
        evaluate_with_gate_attestation(
            rows,
            identities(rows),
            lambda keys: called.append(keys) or {item: "H" for item in keys},
        )
    assert called == []


def test_unknown_nested_incumbent_evidence_fields_fail_closed_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["incumbent_evidence"]["home_winner_flag"] = True
    called = []
    with pytest.raises(ValueError, match="incumbent evidence contains unapproved fields"):
        evaluate_with_gate_attestation(
            rows,
            identities(rows),
            lambda keys: called.append(keys) or {item: "H" for item in keys},
        )
    assert called == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("league", "EPL"),
        ("match_date", "2026-10-25"),
        ("home_team", "Different Home"),
        ("away_team", "Different Away"),
    ],
)
def test_incumbent_evidence_must_match_same_canonical_fixture_before_outcome_read(field, value):
    rows = make_forecasts(30)
    rows[0]["incumbent_evidence"][field] = value
    called = []
    with pytest.raises(ValueError, match="incumbent evidence event identity does not match forecast"):
        evaluate_with_gate_attestation(
            rows,
            identities(rows),
            lambda keys: called.append(keys) or {item: "H" for item in keys},
        )
    assert called == []


def test_incumbent_evidence_kickoff_must_match_exact_forecast_event_before_outcome_read():
    rows = make_forecasts(30)
    rows[0]["incumbent_evidence"]["kickoff_utc"] = "2026-10-20T19:00:00Z"
    called = []
    with pytest.raises(ValueError, match="incumbent evidence event identity does not match forecast"):
        evaluate_with_gate_attestation(
            rows,
            identities(rows),
            lambda keys: called.append(keys) or {item: "H" for item in keys},
        )
    assert called == []


def test_incumbent_evidence_requires_explicit_fixture_identity_fields():
    rows = make_forecasts(30)
    del rows[0]["incumbent_evidence"]["home_team"]
    called = []
    with pytest.raises(ValueError, match="incumbent evidence missing fields"):
        evaluate_with_gate_attestation(
            rows,
            identities(rows),
            lambda keys: called.append(keys) or {item: "H" for item in keys},
        )
    assert called == []



class _GateResponse:
    def __init__(self, data, count):
        self.data = data
        self.count = count


class _GateQuery:
    def __init__(self, client):
        self.client = client
        self.start = 0
        self.end = 999

    def select(self, columns, count=None):
        self.client.select_calls.append(columns)
        self.client.select_count_calls.append(count)
        return self

    def eq(self, field, value):
        self.client.filters[field] = value
        return self

    def gte(self, field, value):
        self.client.filters[("gte", field)] = value
        return self

    def lt(self, field, value):
        self.client.filters[("lt", field)] = value
        return self

    def order(self, field, desc=False):
        self.client.order_calls.append((field, desc))
        return self

    def range(self, start, end):
        self.start, self.end = start, end
        self.client.ranges.append((start, end))
        return self

    def execute(self):
        data = self.client.page_rows_overrides.get(
            self.start, self.client.rows[self.start:self.end + 1]
        )
        count = self.client.page_count_overrides.get(self.start, len(self.client.rows))
        return _GateResponse(data, count)


class _GateClient:
    def __init__(self, rows):
        self.rows = list(rows)
        self.table_calls = []
        self.select_calls = []
        self.select_count_calls = []
        self.order_calls = []
        self.filters = {}
        self.ranges = []
        self.page_count_overrides = {}
        self.page_rows_overrides = {}

    def table(self, name):
        self.table_calls.append(name)
        return _GateQuery(self)


def _metadata_rows(count=30, *, match_day="2026-10-10"):
    return [
        {
            "match_date": (date.fromisoformat(match_day) + timedelta(days=i // 2)).isoformat(),
            "home_team": f"Gate Home {i}",
            "away_team": f"Gate Away {i}",
        }
        for i in range(count)
    ]


def test_supabase_gate_reader_builds_attestation_from_actual_identity_only_rows():
    rows = _metadata_rows()
    client = _GateClient(rows)
    captured_at = datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc)

    identities, attestation = _read_completed_fixture_gate_at(client, captured_at=captured_at)

    assert client.table_calls == ["league_finished_results"]
    assert client.select_calls == ["match_date,home_team,away_team"]
    assert client.select_count_calls == ["exact"]
    assert client.order_calls == [
        ("match_date", False),
        ("home_team", False),
        ("away_team", False),
    ]
    assert client.ranges == [(0, 999)]
    assert client.filters == {
        "league": "SERIE_A",
        "season": "2026-2027",
        ("gte", "match_date"): "2026-07-01",
        ("lt", "match_date"): "2026-10-28",
    }
    assert len(identities) == 30
    assert attestation["completed_fixture_identity_count"] == 30
    assert attestation["completed_fixture_identity_sha256"] == evaluator._sha_fixture_set(identities)
    assert attestation["selected_columns"] == ["match_date", "home_team", "away_team"]
    assert attestation["outcome_columns_selected"] is False
    assert attestation["target_outcomes_read"] is False
    assert evaluator._validate_completed_fixture_gate_attestation(attestation, identities)[
        "cutoff_date_exclusive_utc"
    ] == "2026-10-28"



def test_supabase_gate_reader_rejects_exact_duplicate_raw_fixture_identity():
    row = _metadata_rows(1)[0]
    duplicate = dict(row)
    duplicate["home_team"] = f" {row['home_team'].upper()} "
    duplicate["away_team"] = row["away_team"].lower()
    client = _GateClient([row, duplicate])

    with pytest.raises(ValueError, match="exact duplicate source identity"):
        _read_completed_fixture_gate_at(
            client,
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


def test_supabase_gate_reader_still_collapses_distinct_known_alias_rows():
    rows = [
        {"match_date": "2026-10-10", "home_team": "Atalanta BC", "away_team": "Sassuolo"},
        {"match_date": "2026-10-10", "home_team": "Atalanta", "away_team": "Sassuolo"},
    ]
    identities, attestation = _read_completed_fixture_gate_at(
        _GateClient(rows),
        captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
    )

    assert identities == {("2026-10-10", "Atalanta", "Sassuolo")}
    assert attestation["completed_fixture_identity_count"] == 1


def _many_metadata_rows(count):
    base = date(2026, 7, 1)
    return [
        {
            "match_date": (base + timedelta(days=i // 10)).isoformat(),
            "home_team": f"Page Home {i}",
            "away_team": f"Page Away {i}",
        }
        for i in range(count)
    ]


def test_supabase_gate_reader_uses_one_bounded_response_and_exact_count():
    rows = _many_metadata_rows(1000)
    client = _GateClient(rows)
    identities, attestation = _read_completed_fixture_gate_at(
        client, captured_at=datetime(2026, 11, 1, 4, 0, tzinfo=timezone.utc)
    )

    assert len(identities) == 1000
    assert attestation["completed_fixture_identity_count"] == 1000
    assert client.ranges == [(0, 999)]
    assert client.select_count_calls == ["exact"]
    assert client.order_calls == [
        ("match_date", False),
        ("home_team", False),
        ("away_team", False),
    ]


def test_supabase_gate_reader_rejects_sets_above_single_response_bound():
    client = _GateClient(_many_metadata_rows(1001))

    with pytest.raises(ValueError, match="single-response safety bound"):
        _read_completed_fixture_gate_at(
            client, captured_at=datetime(2026, 11, 1, 4, 0, tzinfo=timezone.utc)
        )

    assert client.ranges == [(0, 999)]


def test_supabase_gate_reader_rejects_incomplete_single_response():
    client = _GateClient(_metadata_rows(30))
    client.page_rows_overrides = {0: client.rows[:29]}

    with pytest.raises(ValueError, match="incomplete or oversized single response"):
        _read_completed_fixture_gate_at(
            client, captured_at=datetime(2026, 11, 1, 4, 0, tzinfo=timezone.utc)
        )

    assert client.ranges == [(0, 999)]


def test_supabase_gate_reader_rejects_missing_exact_total_count():
    client = _GateClient(_metadata_rows(1))
    client.page_count_overrides = {0: None}

    with pytest.raises(ValueError, match="exact total row count"):
        _read_completed_fixture_gate_at(
            client, captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc)
        )


def test_supabase_gate_reader_rejects_total_count_above_frozen_bound():
    client = _GateClient(_many_metadata_rows(10001))
    client.page_count_overrides = {0: 10001}

    with pytest.raises(ValueError, match="safety bound"):
        _read_completed_fixture_gate_at(
            client, captured_at=datetime(2027, 1, 1, 4, 0, tzinfo=timezone.utc)
        )


def test_public_supabase_gate_reader_samples_runtime_utc_clock(monkeypatch):
    monkeypatch.setattr(gate_module, "_require_completed_gate_access", lambda: None)
    captured_at = datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(gate_module, "_now_utc", lambda: captured_at)
    client = _GateClient(_metadata_rows())

    identities, attestation = read_completed_fixture_gate(client)

    assert len(identities) == 30
    assert attestation["captured_at_utc"] == "2026-10-28T04:00:00Z"
    assert attestation["cutoff_date_exclusive_utc"] == "2026-10-28"
    with pytest.raises(TypeError):
        read_completed_fixture_gate(client, captured_at=captured_at)


@pytest.mark.parametrize("team", ["Gate Home 0\x00Injected", "Gate Home 0\u0085Injected"])
def test_supabase_gate_reader_rejects_control_characters_in_team_identity(team):
    rows = _metadata_rows(1)
    rows[0]["home_team"] = team
    with pytest.raises(ValueError, match="control characters"):
        _read_completed_fixture_gate_at(
            _GateClient(rows),
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


def test_supabase_gate_reader_rejects_result_field_in_actual_response():
    rows = _metadata_rows(1)
    rows[0]["result"] = "H"
    client = _GateClient(rows)
    with pytest.raises(ValueError, match="outside the frozen identity-only allowlist"):
        _read_completed_fixture_gate_at(
            client,
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


def test_supabase_gate_reader_rejects_same_day_identity_even_if_query_returns_it():
    rows = _metadata_rows(1, match_day="2026-10-28")
    with pytest.raises(ValueError, match="same-day or future identity"):
        _read_completed_fixture_gate_at(
            _GateClient(rows),
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


@pytest.mark.parametrize(
    "match_date",
    [
        datetime(2026, 10, 10, 12, 0, tzinfo=timezone.utc),
        datetime(2026, 10, 10, 12, 0),
    ],
)
def test_supabase_gate_reader_rejects_datetime_match_date_metadata(match_date):
    rows = _metadata_rows(1)
    rows[0]["match_date"] = match_date
    with pytest.raises(ValueError, match="match_date must be date-only"):
        _read_completed_fixture_gate_at(
            _GateClient(rows),
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


def test_supabase_gate_reader_rejects_same_team_in_multiple_fixtures_on_one_day():
    rows = [
        {"match_date": "2026-10-10", "home_team": "Roma", "away_team": "Sassuolo"},
        {"match_date": "2026-10-10", "home_team": "Milan", "away_team": "Sassuolo"},
    ]
    with pytest.raises(ValueError, match="team in multiple fixtures on the same day"):
        _read_completed_fixture_gate_at(
            _GateClient(rows),
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


def test_supabase_gate_reader_canonicalizes_alias_before_same_day_team_uniqueness():
    rows = [
        {"match_date": "2026-10-10", "home_team": "Atalanta BC", "away_team": "Sassuolo"},
        {"match_date": "2026-10-10", "home_team": "Atalanta", "away_team": "Bologna"},
    ]
    with pytest.raises(ValueError, match="team in multiple fixtures on the same day"):
        _read_completed_fixture_gate_at(
            _GateClient(rows),
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


def test_supabase_gate_reader_rejects_reversed_duplicate_identity():
    rows = [
        {"match_date": "2026-10-10", "home_team": "Home", "away_team": "Away"},
        {"match_date": "2026-10-10", "home_team": "Away", "away_team": "Home"},
    ]
    with pytest.raises(ValueError, match="reversed duplicate identity"):
        _read_completed_fixture_gate_at(
            _GateClient(rows),
            captured_at=datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc),
        )


def test_supabase_gate_reader_requires_offset_aware_clock_before_query():
    client = _GateClient(_metadata_rows())
    with pytest.raises(ValueError, match="real UTC offset"):
        _read_completed_fixture_gate_at(client, captured_at=datetime(2026, 10, 28, 4, 0))
    assert client.table_calls == []

def test_supabase_gate_reader_collapses_live_atalanta_alias_duplicates_to_80_identities():
    # Mirrors the read-only live audit: 83 raw metadata rows include three
    # Atalanta BC/Atalanta aliases for the same three fixtures. The V2-local
    # canonicalizer must produce 80 identities, not inflate the gate count.
    rows = _metadata_rows(77, match_day="2026-07-10")
    rows.extend([
        {"match_date": "2026-08-23", "home_team": "Atalanta", "away_team": "Sassuolo"},
        {"match_date": "2026-08-23", "home_team": "Atalanta BC", "away_team": "Sassuolo"},
        {"match_date": "2026-08-31", "home_team": "Atalanta", "away_team": "Bologna"},
        {"match_date": "2026-08-31", "home_team": "Atalanta BC", "away_team": "Bologna"},
        {"match_date": "2026-09-05", "home_team": "AS Roma", "away_team": "Atalanta"},
        {"match_date": "2026-09-05", "home_team": "AS Roma", "away_team": "Atalanta BC"},
    ])
    assert len(rows) == 83
    client = _GateClient(rows)

    identities, attestation = _read_completed_fixture_gate_at(
        client,
        captured_at=datetime(2026, 10, 28, 9, 49, tzinfo=timezone.utc),
    )

    assert len(identities) == 80
    assert attestation["completed_fixture_identity_count"] == 80
    assert attestation["completed_fixture_identity_sha256"] == evaluator._sha_fixture_set(identities)
    assert client.select_calls == ["match_date,home_team,away_team"]
    assert attestation["outcome_columns_selected"] is False
    assert attestation["target_outcomes_read"] is False


@pytest.mark.parametrize("team", ["Home 0\x00Injected", "Home 0\u0085Injected"])
def test_forecast_identity_rejects_control_characters_before_outcome_read(team):
    rows = make_forecasts(30)
    completed = identities(rows)
    rows[0]["home_team"] = team
    called = []
    with pytest.raises(ValueError, match="control characters"):
        evaluate_with_gate_attestation(
            rows,
            completed,
            lambda keys: called.append(keys) or {key: "H" for key in keys},
        )
    assert called == []


def test_forecast_aliases_match_canonical_completed_gate_identities_before_outcome_gate():
    rows = make_forecasts(30)
    # Preserve provider-facing labels in each forecast and its incumbent evidence.
    # The metadata gate canonicalizes these two labels to the historic club name.
    rows[0]["home_team"] = "Atalanta BC"
    rows[0]["incumbent_evidence"]["home_team"] = "Atalanta BC"
    rows[1]["away_team"] = "Atalanta BC"
    rows[1]["incumbent_evidence"]["away_team"] = "Atalanta BC"

    completed = set()
    for row in rows:
        home = "Atalanta" if row["home_team"] == "Atalanta BC" else row["home_team"]
        away = "Atalanta" if row["away_team"] == "Atalanta BC" else row["away_team"]
        completed.add((row["match_date"], home, away))

    attestation = make_completed_gate_attestation(
        completed, captured_at_utc="2026-11-19T00:00:00Z"
    )
    outcome_calls = []

    report = evaluate_after_gate(
        rows,
        completed,
        lambda identities: outcome_calls.append(identities),
        completed_fixture_gate_attestation=attestation,
    )

    assert report["eligible_completed_forecasts"] == 30
    assert report["status"] == "EVALUATION_BLOCKED_UNPINNED_INCUMBENT"
    assert report["outcome_read_gate_open"] is False
    assert report["target_outcomes_read"] is False
    assert outcome_calls == []

def test_market_only_diagnostic_scores_against_market_only_after_30_gate():
    rows = make_forecasts(30)
    for row in rows:
        row.pop("incumbent_1x2")
        row.pop("incumbent_evidence")
    completed = identities(rows)
    calls = []

    def load_outcomes(keys):
        calls.append(keys)
        return {key: "H" for key in keys}

    report = evaluator.evaluate_market_only_after_gate(
        rows,
        completed,
        load_outcomes,
        completed_fixture_gate_attestation=make_completed_gate_attestation(completed),
    )

    assert len(calls) == 1
    assert calls[0] == frozenset(completed)
    assert report["status"] == "EVALUATED_MARKET_ONLY_DIAGNOSTIC"
    assert report["eligible_completed_forecasts"] == 30
    assert report["target_outcomes_read"] is True
    assert report["target_outcomes_scored"] is True
    assert set(report["metrics"]) == {"market", "shadow"}
    assert report["metrics"]["market"]["brier"] == pytest.approx(0.38)
    assert report["metrics"]["shadow"]["brier"] == pytest.approx(0.14)
    assert report["metrics"]["market"]["log_loss"] == pytest.approx(-math.log(0.50))
    assert report["metrics"]["shadow"]["log_loss"] == pytest.approx(-math.log(0.70))
    assert report["paired_bootstrap_uncertainty"]["vs_market"]["brier"]["n"] == 30
    assert report["shadow_beats_market_on_both_metrics"] is True
    assert report["review_signal"] is False
    assert report["review_signal_suppressed_reason"] == "FROZEN_INCUMBENT_REFERENCE_NOT_PINNED"
    assert report["full_three_way_evaluation_available"] is False
    assert report["no_bet"] is True
    assert report["automatic_promotion"] is False
    assert report["production_or_supabase_writes"] == 0


def test_market_only_diagnostic_keeps_outcomes_closed_below_30():
    rows = make_forecasts(29)
    for row in rows:
        row.pop("incumbent_1x2")
        row.pop("incumbent_evidence")
    completed = identities(rows)
    calls = []

    report = evaluator.evaluate_market_only_after_gate(
        rows,
        completed,
        lambda keys: calls.append(keys) or {key: "H" for key in keys},
        completed_fixture_gate_attestation=make_completed_gate_attestation(completed),
    )

    assert report["status"] == "OUTCOME_READ_GATE_CLOSED"
    assert report["eligible_completed_forecasts"] == 29
    assert report["target_outcomes_read"] is False
    assert report["metrics"] is None
    assert calls == []


def test_market_only_diagnostic_rejects_any_unpinned_incumbent_evidence_before_outcome_read():
    rows = make_forecasts(30)
    completed = identities(rows)
    calls = []

    with pytest.raises(ValueError, match="must not accept an unpinned incumbent"):
        evaluator.evaluate_market_only_after_gate(
            rows,
            completed,
            lambda keys: calls.append(keys) or {key: "H" for key in keys},
            completed_fixture_gate_attestation=make_completed_gate_attestation(completed),
        )
    assert calls == []

