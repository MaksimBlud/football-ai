import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import market_anchor_1x2_v2_shadow as v2


ROOT = Path(__file__).resolve().parents[1]


def _artifact():
    features = list(v2.FEATURE_SETS[v2.FEATURE_VARIANT])
    body = {
        **v2.candidate_recipe(),
        "training_rows": 100,
        "training_fingerprint_sha256": "a" * 64,
        "imputer_medians": [0.0] * len(features),
        "scaler_mean": [0.0] * len(features),
        "scaler_scale": [1.0] * len(features),
        "weights": [[0.0, 0.0] for _ in range(len(features) + 1)],
    }
    body["artifact_sha256"] = v2._sha256_json(body)
    return body


def _row(**updates):
    row = {
        "experiment_id": v2.EXPERIMENT_ID,
        "evidence_class": v2.EVIDENCE_CLASS,
        "league": "SERIE_A",
        "event_id": "evt-1",
        "home_team": "Home",
        "away_team": "Away",
        "kickoff_utc": "2026-09-18T18:45:00Z",
        "capture_time_utc": "2026-09-18T17:00:00Z",
        "market_snapshot_time_utc": "2026-09-18T16:55:00Z",
        "incumbent_generated_at_utc": "2026-09-18T16:58:00Z",
        "candidate_generated_at_utc": "2026-09-18T16:59:00Z",
        "feature_history_cutoff_utc": "2026-09-18T16:50:00Z",
        "candidate_training_data_through_utc": "2026-06-30T23:59:59Z",
        "market_home_probability": 0.50,
        "market_draw_probability": 0.25,
        "market_away_probability": 0.25,
        "incumbent_home_probability": 0.48,
        "incumbent_draw_probability": 0.27,
        "incumbent_away_probability": 0.25,
        "candidate_home_probability": 0.50,
        "candidate_draw_probability": 0.25,
        "candidate_away_probability": 0.25,
        "shadow_residual_home_probability": 0.49,
        "shadow_residual_draw_probability": 0.26,
        "shadow_residual_away_probability": 0.25,
        "active_lambda": 0.0,
        "stability_gate_passed": False,
        "candidate_artifact_sha256": "b" * 64,
        "incumbent_model_sha256": v2.INCUMBENT_MODEL_SHA256,
        "code_commit_sha": "c" * 40,
    }
    row.update(updates)
    return row


def test_protocol_inherits_v1_residual_but_fails_closed_to_market():
    source = json.loads((ROOT / "experiments/market_anchor_1x2_v1_report.json").read_text())
    serie_a = next(x for x in source["league_reports"] if x["league"] == "SERIE_A")
    protocol = json.loads((ROOT / "experiments/market_anchor_1x2_v2_protocol.json").read_text())

    assert serie_a["selected_feature_variant"] == "ALL_FOOTBALL"
    assert serie_a["selected_lambda"] == 1.0
    assert protocol["candidate_recipe"]["feature_variant"] == serie_a["selected_feature_variant"]
    assert protocol["candidate_recipe"]["shadow_residual_lambda"] == serie_a["selected_lambda"]
    assert protocol["candidate_recipe"]["active_lambda"] == 0.0
    assert protocol["candidate_recipe"]["active_mode"] == "MARKET_FALLBACK"
    assert protocol["candidate_recipe"]["stability_gate_passed"] is False
    assert protocol["candidate_recipe"]["use_opened_2026_27_outcomes_for_fit_or_selection"] is False
    assert protocol["primary_cohort"]["league"] == "SERIE_A"
    assert protocol["first_outcome_read_gate"]["completed_primary_events"] == 30
    assert protocol["decision_policy"]["automatic_promotion"] is False
    assert protocol["decision_policy"]["result"] == "NO_BET"


def test_frozen_v1_robustness_fails_the_predeclared_stability_gate():
    report = json.loads((ROOT / "experiments/market_anchor_1x2_v1_robustness_report.json").read_text())
    gate = v2.stability_gate(report)
    protocol = json.loads((ROOT / "experiments/market_anchor_1x2_v2_protocol.json").read_text())

    assert gate["passed"] is False
    assert gate["observed"]["prior_seasons"] == 6
    assert gate["observed"]["prior_dual_metric_wins"] == 2
    assert gate["checks"]["min_prior_dual_metric_wins"] is False
    assert gate["checks"]["brier_ci95_entirely_better_than_market"] is False
    assert gate["checks"]["log_loss_ci95_entirely_better_than_market"] is False
    assert gate["checks"]["brier_probability_better_at_least_95pct"] is False
    assert gate["checks"]["log_loss_probability_better_at_least_95pct"] is False
    assert protocol["stability_gate"]["passed"] is False
    assert protocol["provenance"]["source_robustness_report_blob_sha"] == v2.SOURCE_ROBUSTNESS_REPORT_BLOB_SHA


def test_candidate_recipe_refits_only_pre_2026_27_history():
    recipe = v2.candidate_recipe()
    assert recipe["primary_league"] == "SERIE_A"
    assert recipe["feature_variant"] == "ALL_FOOTBALL"
    assert recipe["shadow_residual_lambda"] == 1.0
    assert recipe["active_lambda"] == 0.0
    assert recipe["stability_gate_passed"] is False
    assert recipe["l2_penalty"] == 1.0
    assert recipe["refit_seasons"][-1] == "2025-2026"
    assert "2026-2027" not in recipe["refit_seasons"]
    assert recipe["opened_2026_27_outcomes_used"] is False
    assert len(recipe["features"]) == 19


def test_active_candidate_is_exact_market_even_when_shadow_residual_moves():
    artifact = _artifact()
    artifact["weights"][0] = [0.35, -0.20]
    body = dict(artifact)
    body.pop("artifact_sha256")
    artifact["artifact_sha256"] = v2._sha256_json(body)
    v2.validate_candidate_artifact(artifact)

    market = np.array([[0.50, 0.25, 0.25], [0.30, 0.30, 0.40]])
    features = pd.DataFrame(np.zeros((2, 19)), columns=artifact["features"])
    active = v2.predict_candidate(market, features, artifact)
    shadow = v2.predict_shadow_residual(market, features, artifact)

    np.testing.assert_allclose(active, market, atol=1e-12)
    assert not np.allclose(shadow, market, atol=1e-12)

    broken = dict(artifact)
    broken["active_lambda"] = 1.0
    with pytest.raises(ValueError, match="frozen recipe"):
        v2.validate_candidate_artifact(broken)


def test_shadow_capture_accepts_only_pre_kickoff_outcome_free_serie_a_rows():
    assert v2.validate_shadow_capture_rows([_row()])[0]["event_id"] == "evt-1"

    with pytest.raises(ValueError, match="outcome fields"):
        v2.validate_shadow_capture_rows([_row(result="H")])
    with pytest.raises(ValueError, match="only Serie A"):
        v2.validate_shadow_capture_rows([_row(league="EPL")])
    with pytest.raises(ValueError, match="pre-kickoff"):
        v2.validate_shadow_capture_rows([_row(capture_time_utc="2026-09-18T19:00:00Z")])
    with pytest.raises(ValueError, match="backfilled"):
        v2.validate_shadow_capture_rows([
            _row(kickoff_utc="2026-09-15T18:45:00Z", capture_time_utc="2026-09-15T17:00:00Z")
        ])
    with pytest.raises(ValueError, match="backfilled prediction inputs"):
        v2.validate_shadow_capture_rows([_row(market_snapshot_time_utc="2026-09-15T23:59:00Z")])


def test_shadow_capture_enforces_closed_gate_and_exact_market_fallback():
    with pytest.raises(ValueError, match="stability gate state"):
        v2.validate_shadow_capture_rows([_row(stability_gate_passed=True)])
    with pytest.raises(ValueError, match="active lambda"):
        v2.validate_shadow_capture_rows([_row(active_lambda=1.0)])
    with pytest.raises(ValueError, match="must equal market"):
        v2.validate_shadow_capture_rows([
            _row(candidate_home_probability=0.49, candidate_draw_probability=0.26)
        ])


def test_shadow_capture_requires_frozen_training_and_incumbent_identity():
    with pytest.raises(ValueError, match="training cutoff"):
        v2.validate_shadow_capture_rows([_row(candidate_training_data_through_utc="2026-09-01T00:00:00Z")])
    with pytest.raises(ValueError, match="incumbent model sha"):
        v2.validate_shadow_capture_rows([_row(incumbent_model_sha256="d" * 64)])


def test_shadow_capture_batch_cannot_mix_residual_artifacts():
    row2 = _row(event_id="evt-2", candidate_artifact_sha256="d" * 64)
    with pytest.raises(ValueError, match="cannot mix candidate artifacts"):
        v2.validate_shadow_capture_rows([_row(), row2])


def test_outcome_gate_is_count_based_and_cannot_activate_v2_post_hoc():
    assert not v2.outcome_read_permitted(0)
    assert not v2.outcome_read_permitted(29)
    assert v2.outcome_read_permitted(30)
    assert v2.outcome_read_permitted(31)
    assert v2.ACTIVE_LAMBDA == 0.0
    assert v2.STABILITY_GATE_PASSED is False
    with pytest.raises(ValueError):
        v2.outcome_read_permitted(-1)


def test_v2_code_does_not_reference_production_pickle_paths():
    text = (ROOT / "market_anchor_1x2_v2_shadow.py").read_text()
    assert "football_model_xgboost_elo.pkl" not in text
    assert "joblib.dump" not in text
    assert "--production" not in text


def test_durable_candidate_matches_exact_frozen_19_feature_contract():
    candidate = json.loads(
        (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text()
    )

    # Validate the persisted research artifact against the live original V2 recipe,
    # including the exact ordered feature list, 20x2 weights, medians and scaler.
    # This combines the candidate-integrity assertions previously split across
    # overlapping direct-main PRs #1214 and #1294.
    v2.validate_candidate_artifact(candidate)

    assert candidate["artifact_sha256"] == (
        "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    )
    assert candidate["training_fingerprint_sha256"] == (
        "f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098"
    )
    assert candidate["training_rows"] == 3799
    assert candidate["training_data_through_utc"] == "2026-06-30T23:59:59+00:00"
    assert candidate["features"] == list(v2.FEATURE_SETS[v2.FEATURE_VARIANT])
    assert len(candidate["features"]) == 19
    assert len(candidate["weights"]) == 20
    assert all(len(row) == 2 for row in candidate["weights"])
    assert candidate["active_lambda"] == 0.0
    assert candidate["shadow_residual_lambda"] == 1.0
    assert candidate["stability_gate_passed"] is False
    assert candidate["research_only"] is True
    assert candidate["automatic_promotion"] is False
    assert candidate["opened_2026_27_outcomes_used"] is False
    assert not {
        "result", "outcome", "home_goals", "away_goals", "score", "final_score"
    }.intersection(candidate)



def _devigged(odds):
    inverse = 1.0 / np.asarray(odds, dtype=float)
    return inverse / inverse.sum()


def test_original_market_source_priority_is_frozen_b365_then_pinnacle_then_average():
    from historical_football_signal_lab import MARKET_TRIPLETS

    assert MARKET_TRIPLETS == [
        ("B365H", "B365D", "B365A"),
        ("PSH", "PSD", "PSA"),
        ("AvgH", "AvgD", "AvgA"),
    ]


def test_original_market_builder_prefers_complete_bet365_triple():
    from historical_football_signal_lab import _market_probabilities

    row = pd.Series({
        "B365H": 2.0, "B365D": 4.0, "B365A": 5.0,
        "PSH": 1.8, "PSD": 3.6, "PSA": 4.8,
        "AvgH": 2.1, "AvgD": 3.8, "AvgA": 4.7,
    })
    np.testing.assert_allclose(_market_probabilities(row), _devigged([2.0, 4.0, 5.0]), atol=1e-12)


def test_original_market_builder_falls_back_to_pinnacle_when_bet365_is_incomplete():
    from historical_football_signal_lab import _market_probabilities

    row = pd.Series({
        "B365H": 2.0, "B365D": np.nan, "B365A": 5.0,
        "PSH": 1.8, "PSD": 3.6, "PSA": 4.8,
        "AvgH": 2.1, "AvgD": 3.8, "AvgA": 4.7,
    })
    np.testing.assert_allclose(_market_probabilities(row), _devigged([1.8, 3.6, 4.8]), atol=1e-12)


def test_original_market_builder_uses_average_only_after_bet365_and_pinnacle_fail():
    from historical_football_signal_lab import _market_probabilities

    row = pd.Series({
        "B365H": 2.0, "B365D": 3.0, "B365A": np.inf,
        "PSH": 1.0, "PSD": 3.0, "PSA": 4.0,
        "AvgH": 2.2, "AvgD": 3.5, "AvgA": 4.0,
    })
    np.testing.assert_allclose(_market_probabilities(row), _devigged([2.2, 3.5, 4.0]), atol=1e-12)


def test_original_market_builder_returns_missing_when_all_market_triplets_are_invalid():
    from historical_football_signal_lab import _market_probabilities

    row = pd.Series({
        "B365H": 2.0, "B365D": 3.0, "B365A": np.nan,
        "PSH": 1.0, "PSD": 3.0, "PSA": 4.0,
        "AvgH": 2.0, "AvgD": 3.0, "AvgA": 1.0,
    })
    assert np.isnan(np.asarray(_market_probabilities(row), dtype=float)).all()
