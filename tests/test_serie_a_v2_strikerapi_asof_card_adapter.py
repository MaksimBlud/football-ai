from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import inspect

import pandas as pd
import pytest

from serie_a_v2_asof_feature_manifest import build_manifest
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA, load_verified_original
from serie_a_v2_strikerapi_asof_card_adapter import (
    CARD_STATS_POLICY,
    UNVERIFIED_CARD_COLUMNS,
    UNVERIFIED_CARD_FEATURES,
    StrikerApiAsOfCardAdapterError,
    build_manifest_with_unverified_card_stats_omitted,
)

QUOTE = {
    "event_id": "at-time-card-adapter-test",
    "league": "SERIE_A",
    "home_team": "Alpha",
    "away_team": "Beta",
    "commence_time_utc": "2026-12-10T19:00:00Z",
    "snapshot_time_utc": "2026-12-09T15:00:00Z",
    # These market fields must be projected out before the original builder.
    "home_odds": 2.1,
    "draw_odds": 3.4,
    "away_odds": 4.0,
    "home_probability": 0.45,
    "target_result": "H",
}


def history() -> pd.DataFrame:
    rows = [
        ("01/12/2026", "Alpha", "Gamma", 2, 0, "H"),
        ("02/12/2026", "Beta", "Delta", 0, 1, "A"),
        ("03/12/2026", "Alpha", "Delta", 1, 1, "D"),
        ("04/12/2026", "Beta", "Gamma", 3, 0, "H"),
        ("05/12/2026", "Alpha", "Beta", 2, 1, "H"),
        ("06/12/2026", "Gamma", "Beta", 0, 1, "A"),
    ]
    return pd.DataFrame([
        {
            "Date": day,
            "HomeTeam": home,
            "AwayTeam": away,
            "FTHG": hg,
            "FTAG": ag,
            "FTR": result,
            "HC": 3 + index,
            "AC": 2 + (index % 3),
            "HY": index % 4,
            "AY": (index + 1) % 4,
            "HR": index % 2,
            "AR": (index + 1) % 2,
        }
        for index, (day, home, away, hg, ag, result) in enumerate(rows)
    ])


def feature_report(frame: pd.DataFrame):
    return build_manifest_with_unverified_card_stats_omitted(frame, [QUOTE])


def test_original_asof_manifest_remains_strict_and_has_no_card_override_parameter():
    assert "ignore_unverified_card_stats" not in inspect.signature(build_manifest).parameters
    with pytest.raises(ValueError, match="required football stats"):
        build_manifest(history().drop(columns=["HY"]), [QUOTE])


def test_adapter_uses_original_frozen_candidate_and_marks_only_four_card_features_missing():
    report = feature_report(history())
    original = load_verified_original()
    row = report["feature_manifests"][0]

    assert report["candidate_sha256"] == FROZEN_SHA
    assert report["feature_count"] == 19
    assert list(row["features"]) == list(original["features"])
    assert set(UNVERIFIED_CARD_FEATURES).issubset(original["features"])
    assert all(row["features"][name] is None for name in UNVERIFIED_CARD_FEATURES)
    assert row["unverified_card_features_ignored"] == list(UNVERIFIED_CARD_FEATURES)
    assert row["unverified_card_stats_consumed"] is False
    assert row["observed_frozen_feature_count"] + row["median_imputed_frozen_feature_count"] == 19
    assert report["card_stats_policy"] == CARD_STATS_POLICY
    assert report["unverified_card_stats_consumed"] is False
    assert report["card_input_placeholder_used_only_for_validation"] is True
    assert report["independently_attested_information_time"] is False
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["eligible_for_product_publication"] is False
    assert report["paid_provider_requests"] == 0
    assert report["database_writes"] == 0


def test_provider_card_values_and_missing_card_columns_cannot_change_any_output_feature():
    baseline = feature_report(history())
    noisy = history()
    for field in UNVERIFIED_CARD_COLUMNS:
        noisy[field] = 999999
    noisy_report = feature_report(noisy)
    missing = history().drop(columns=list(UNVERIFIED_CARD_COLUMNS))
    missing_report = feature_report(missing)

    baseline_features = baseline["feature_manifests"][0]["features"]
    assert noisy_report["feature_manifests"][0]["features"] == baseline_features
    assert missing_report["feature_manifests"][0]["features"] == baseline_features
    assert all(baseline_features[name] is None for name in UNVERIFIED_CARD_FEATURES)


def test_market_and_outcome_fields_are_not_projected_into_original_feature_builder():
    baseline = feature_report(history())
    without_market_fields = {
        key: QUOTE[key]
        for key in (
            "event_id",
            "league",
            "home_team",
            "away_team",
            "commence_time_utc",
            "snapshot_time_utc",
        )
    }
    projected = build_manifest_with_unverified_card_stats_omitted(
        history(),
        [without_market_fields],
    )
    assert projected["feature_manifests"][0]["features"] == (
        baseline["feature_manifests"][0]["features"]
    )


def test_quote_identity_and_time_fields_are_required_and_fail_closed():
    bad = dict(QUOTE)
    del bad["snapshot_time_utc"]
    with pytest.raises(StrikerApiAsOfCardAdapterError, match="lacks required identity/time"):
        build_manifest_with_unverified_card_stats_omitted(history(), [bad])

    with pytest.raises(StrikerApiAsOfCardAdapterError, match="at least one"):
        build_manifest_with_unverified_card_stats_omitted(history(), [])


def test_adapter_does_not_mutate_caller_history():
    frame = history()
    before = frame.copy(deep=True)
    feature_report(frame)
    pd.testing.assert_frame_equal(frame, before)


if __name__ == "__main__":
    pytest.main([__file__])
