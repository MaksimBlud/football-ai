"""Synthetic audit for date-only same-day training/serving feature parity.

This intentionally records a limitation without changing the frozen builder.
"""
import unittest

import pandas as pd

from historical_football_signal_lab import (
    add_difference_features,
    build_point_in_time_features,
)
from serie_a_v2_asof_feature_manifest import build_manifest


QUOTE = {
    "event_id": "synthetic-same-day-parity",
    "league": "SERIE_A",
    "home_team": "Alpha",
    "away_team": "Beta",
    "commence_time_utc": "2025-10-13T19:00:00+00:00",
    "snapshot_time_utc": "2025-10-13T15:00:00+00:00",
    "home_odds": 2.1,
    "draw_odds": 3.4,
    "away_odds": 4.0,
}

BASE_STATS = {
    "HC": 4,
    "AC": 2,
    "HY": 1,
    "AY": 0,
    "HR": 0,
    "AR": 0,
}


def _row(date, home, away, home_goals, away_goals, result):
    return {
        **BASE_STATS,
        "Date": date,
        "HomeTeam": home,
        "AwayTeam": away,
        "FTHG": home_goals,
        "FTAG": away_goals,
        "FTR": result,
    }


def _same_day_history():
    return pd.DataFrame(
        [
            _row("12/10/2025", "Beta", "Delta", 2, 0, "H"),
            _row("13/10/2025", "Alpha", "Gamma", 3, 0, "H"),
        ]
    )


def _training_target(same_day_first):
    target = _row("13/10/2025", "Alpha", "Beta", 0, 0, "D")
    same_day = _row("13/10/2025", "Alpha", "Gamma", 3, 0, "H")
    prior = _row("12/10/2025", "Beta", "Delta", 2, 0, "H")
    rows = [prior, same_day, target] if same_day_first else [prior, target, same_day]
    return pd.DataFrame(rows)


def _original_target_features(training_rows):
    built = build_point_in_time_features(
        training_rows,
        league="SERIE_A",
        season="SYNTHETIC_ONLY",
    )
    target = built.loc[
        (built["home_team"] == "Alpha") & (built["away_team"] == "Beta")
    ].iloc[0]
    return add_difference_features(built).loc[target.name]


class SameDayTrainingServingParityAuditTests(unittest.TestCase):
    def test_original_builder_can_consume_same_day_result_before_target_row(self):
        target = _original_target_features(_training_target(same_day_first=True))
        self.assertEqual(target["home_prior_matches"], 1.0)
        self.assertEqual(target["home_points_5"], 3.0)
        self.assertEqual(target["away_prior_matches"], 1.0)
        self.assertEqual(target["away_points_5"], 3.0)
        self.assertEqual(target["diff_points_5"], 0.0)

        manifest = build_manifest(_same_day_history(), [QUOTE])
        row = manifest["feature_manifests"][0]
        self.assertEqual(
            row["history_coverage"]["home"]["prior_matches_in_frozen_30_match_window"],
            0,
        )
        self.assertIsNone(row["features"]["diff_points_5"])

    def test_original_builder_result_depends_on_equal_date_source_order(self):
        first_order = _original_target_features(_training_target(same_day_first=True))
        second_order = _original_target_features(_training_target(same_day_first=False))

        self.assertEqual(first_order["home_prior_matches"], 1.0)
        self.assertEqual(second_order["home_prior_matches"], 0.0)
        self.assertEqual(first_order["diff_points_5"], 0.0)
        self.assertTrue(pd.isna(second_order["diff_points_5"]))

        manifest_a = build_manifest(_same_day_history(), [QUOTE])
        reversed_history = _same_day_history().iloc[::-1].reset_index(drop=True)
        manifest_b = build_manifest(reversed_history, [QUOTE])
        self.assertEqual(
            manifest_a["feature_manifests"][0]["features"],
            manifest_b["feature_manifests"][0]["features"],
        )
        self.assertIsNone(
            manifest_a["feature_manifests"][0]["features"]["diff_points_5"]
        )


if __name__ == "__main__":
    unittest.main()
