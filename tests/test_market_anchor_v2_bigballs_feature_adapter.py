from __future__ import annotations

from datetime import date, timedelta
import json
from pathlib import Path

import pandas as pd
import pytest

from historical_football_signal_lab import (
    FEATURE_SETS,
    add_difference_features,
    build_point_in_time_features,
)
from market_anchor_v2_bigballs_feature_adapter import (
    BigBallsFeatureAdapterError,
    normalize_bigballs_match_for_original_v2,
)

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = json.loads(
    (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text(
        encoding="utf-8"
    )
)


def _response_pair(
    *,
    match_id: str,
    source_date: str,
    home_id: str,
    home_name: str,
    away_id: str,
    away_name: str,
    home_goals: int,
    away_goals: int,
    home_stats: dict,
    away_stats: dict,
) -> dict:
    match_body = json.dumps(
        {
            "data": {
                "id": match_id,
                "league": "Serie A",
                "status": "finished",
                "kickoff_utc": f"{source_date}T15:00:00Z",
                "home": {"id": home_id, "name": home_name},
                "away": {"id": away_id, "name": away_name},
                "score": {"home": home_goals, "away": away_goals},
            }
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    statistics_body = json.dumps(
        {
            "meta": {"available": True},
            "data": {
                "match_id": match_id,
                "home": {
                    "team_id": home_id,
                    "stats_as_of": f"{source_date}T18:00:00Z",
                    **home_stats,
                },
                "away": {
                    "team_id": away_id,
                    "stats_as_of": f"{source_date}T18:00:00Z",
                    **away_stats,
                },
            },
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return normalize_bigballs_match_for_original_v2(
        match_body,
        statistics_body,
        source_match_date=source_date,
        match_received_at_utc=f"{source_date}T18:01:00Z",
        statistics_received_at_utc=f"{source_date}T18:05:00Z",
    )


def test_bigballs_schema_maps_to_the_exact_unchanged_19_feature_contract():
    rows = []
    first = date(2026, 11, 1)
    for index in range(10):
        home_date = (first + timedelta(days=index * 2)).isoformat()
        away_date = (first + timedelta(days=index * 2 + 1)).isoformat()
        rows.append(
            _response_pair(
                match_id=f"home-history-{index}",
                source_date=home_date,
                home_id="team-home",
                home_name="Home",
                away_id=f"home-opponent-{index}",
                away_name=f"H Opponent {index}",
                home_goals=2,
                away_goals=0,
                home_stats={"corner_kicks": 5, "yellow_cards": 1, "red_cards": 0},
                away_stats={"corner_kicks": 1, "yellow_cards": 0, "red_cards": 0},
            )
        )
        rows.append(
            _response_pair(
                match_id=f"away-history-{index}",
                source_date=away_date,
                home_id=f"away-opponent-{index}",
                home_name=f"A Opponent {index}",
                away_id="team-away",
                away_name="Away",
                home_goals=2,
                away_goals=0,
                home_stats={"corner_kicks": 5, "yellow_cards": 0, "red_cards": 0},
                away_stats={"corner_kicks": 1, "yellow_cards": 2, "red_cards": 1},
            )
        )

    # Synthetic target row only: the original builder computes its features
    # before appending this placeholder's synthetic 0-0 result to team history.
    rows.append(
        {
            "Date": "01/12/2026",
            "HomeTeam": "Home",
            "AwayTeam": "Away",
            "FTHG": 0,
            "FTAG": 0,
            "FTR": "D",
            "HC": 0,
            "AC": 0,
            "HY": 0,
            "AY": 0,
            "HR": 0,
            "AR": 0,
        }
    )
    frame = pd.DataFrame(rows)
    features = add_difference_features(
        build_point_in_time_features(frame, "SERIE_A", "2026-2027")
    )
    target = features.iloc[-1]

    assert CANDIDATE["artifact_sha256"] == (
        "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    )
    assert CANDIDATE["features"] == FEATURE_SETS["ALL_FOOTBALL"]
    assert len(CANDIDATE["features"]) == 19
    assert len(CANDIDATE["weights"]) == 20
    assert all(len(row) == 2 for row in CANDIDATE["weights"])
    assert CANDIDATE["active_lambda"] == 0.0
    assert CANDIDATE["shadow_residual_lambda"] == 1.0
    assert CANDIDATE["stability_gate_passed"] is False
    assert CANDIDATE["automatic_promotion"] is False

    expected = {
        "diff_points_5": 3.0,
        "diff_points_10": 3.0,
        "diff_points_venue5": 3.0,
        "diff_goals_for_5": 2.0,
        "diff_goals_for_10": 2.0,
        "diff_goals_against_5": -2.0,
        "diff_goals_against_10": -2.0,
        "diff_corners_for_5": 4.0,
        "diff_corners_for_10": 4.0,
        "diff_corners_against_5": -4.0,
        "diff_corners_against_10": -4.0,
        "diff_yellow_5": -1.0,
        "diff_yellow_10": -1.0,
        "diff_red_5": -1.0,
        "diff_red_10": -1.0,
        "diff_goals_for_venue5": 2.0,
        "diff_goals_against_venue5": -2.0,
        "diff_corners_for_venue5": 4.0,
        "diff_corners_against_venue5": -4.0,
    }
    assert list(expected) == CANDIDATE["features"]
    for feature_name in CANDIDATE["features"]:
        assert pd.notna(target[feature_name])
        assert target[feature_name] == pytest.approx(expected[feature_name])


def test_bigballs_date_must_be_explicit_and_never_guessed_from_utc_kickoff():
    pair = _response_pair(
        match_id="source-1",
        source_date="2026-11-10",
        home_id="home",
        home_name="Home",
        away_id="away",
        away_name="Away",
        home_goals=1,
        away_goals=0,
        home_stats={"corner_kicks": 4, "yellow_cards": 1, "red_cards": 0},
        away_stats={"corner_kicks": 2, "yellow_cards": 0, "red_cards": 0},
    )
    # The normalizer's explicit date requirement is part of the frozen date-only
    # contract; a missing provider-local date cannot silently become a UTC date.
    match_body = json.dumps(
        {
            "data": {
                "id": "source-1",
                "league": "Serie A",
                "status": "finished",
                "kickoff_utc": "2026-11-10T15:00:00Z",
                "home": {"id": "home", "name": "Home"},
                "away": {"id": "away", "name": "Away"},
                "score": {"home": 1, "away": 0},
            }
        }
    ).encode("utf-8")
    stats_body = json.dumps(
        {
            "meta": {"available": True},
            "data": {
                "match_id": "source-1",
                "home": {
                    "team_id": "home",
                    "stats_as_of": "2026-11-10T18:00:00Z",
                    "corner_kicks": 4,
                    "yellow_cards": 1,
                    "red_cards": 0,
                },
                "away": {
                    "team_id": "away",
                    "stats_as_of": "2026-11-10T18:00:00Z",
                    "corner_kicks": 2,
                    "yellow_cards": 0,
                    "red_cards": 0,
                },
            },
        }
    ).encode("utf-8")
    assert pair["Date"] == "10/11/2026"
    with pytest.raises(BigBallsFeatureAdapterError, match="explicit source_match_date"):
        normalize_bigballs_match_for_original_v2(
            match_body,
            stats_body,
            source_match_date=None,
            match_received_at_utc="2026-11-10T18:01:00Z",
            statistics_received_at_utc="2026-11-10T18:05:00Z",
        )


def test_bigballs_adapter_rejects_missing_stats_instead_of_imputing_zero():
    match_body = json.dumps(
        {
            "data": {
                "id": "source-1",
                "league": "Serie A",
                "status": "finished",
                "kickoff_utc": "2026-11-10T15:00:00Z",
                "home": {"id": "home", "name": "Home"},
                "away": {"id": "away", "name": "Away"},
                "score": {"home": 1, "away": 0},
            }
        }
    ).encode("utf-8")
    stats_body = json.dumps(
        {
            "meta": {"available": True},
            "data": {
                "match_id": "source-1",
                "home": {
                    "team_id": "home",
                    "stats_as_of": "2026-11-10T18:00:00Z",
                    "corner_kicks": None,
                    "yellow_cards": 1,
                    "red_cards": 0,
                },
                "away": {
                    "team_id": "away",
                    "stats_as_of": "2026-11-10T18:00:00Z",
                    "corner_kicks": 2,
                    "yellow_cards": 0,
                    "red_cards": 0,
                },
            },
        }
    ).encode("utf-8")
    with pytest.raises(BigBallsFeatureAdapterError, match="missing values are not zero"):
        normalize_bigballs_match_for_original_v2(
            match_body,
            stats_body,
            source_match_date="2026-11-10",
            match_received_at_utc="2026-11-10T18:01:00Z",
            statistics_received_at_utc="2026-11-10T18:05:00Z",
        )


def test_bigballs_adapter_rejects_stats_as_of_after_local_receipt():
    match_body = json.dumps(
        {
            "data": {
                "id": "source-1",
                "league": "Serie A",
                "status": "finished",
                "kickoff_utc": "2026-11-10T15:00:00Z",
                "home": {"id": "home", "name": "Home"},
                "away": {"id": "away", "name": "Away"},
                "score": {"home": 1, "away": 0},
            }
        }
    ).encode("utf-8")
    stats_body = json.dumps(
        {
            "meta": {"available": True},
            "data": {
                "match_id": "source-1",
                "home": {
                    "team_id": "home",
                    "stats_as_of": "2026-11-10T18:06:00Z",
                    "corner_kicks": 4,
                    "yellow_cards": 1,
                    "red_cards": 0,
                },
                "away": {
                    "team_id": "away",
                    "stats_as_of": "2026-11-10T18:00:00Z",
                    "corner_kicks": 2,
                    "yellow_cards": 0,
                    "red_cards": 0,
                },
            },
        }
    ).encode("utf-8")
    with pytest.raises(BigBallsFeatureAdapterError, match="must not be later than local receipt"):
        normalize_bigballs_match_for_original_v2(
            match_body,
            stats_body,
            source_match_date="2026-11-10",
            match_received_at_utc="2026-11-10T18:01:00Z",
            statistics_received_at_utc="2026-11-10T18:05:00Z",
        )


def test_bigballs_adapter_rejects_team_identity_mismatch():
    match_body = json.dumps(
        {
            "data": {
                "id": "source-1",
                "league": "Serie A",
                "status": "finished",
                "kickoff_utc": "2026-11-10T15:00:00Z",
                "home": {"id": "home", "name": "Home"},
                "away": {"id": "away", "name": "Away"},
                "score": {"home": 1, "away": 0},
            }
        }
    ).encode("utf-8")
    stats_body = json.dumps(
        {
            "meta": {"available": True},
            "data": {
                "match_id": "source-1",
                "home": {
                    "team_id": "wrong-home",
                    "stats_as_of": "2026-11-10T18:00:00Z",
                    "corner_kicks": 4,
                    "yellow_cards": 1,
                    "red_cards": 0,
                },
                "away": {
                    "team_id": "away",
                    "stats_as_of": "2026-11-10T18:00:00Z",
                    "corner_kicks": 2,
                    "yellow_cards": 0,
                    "red_cards": 0,
                },
            },
        }
    ).encode("utf-8")
    with pytest.raises(BigBallsFeatureAdapterError, match="home statistics team ID"):
        normalize_bigballs_match_for_original_v2(
            match_body,
            stats_body,
            source_match_date="2026-11-10",
            match_received_at_utc="2026-11-10T18:01:00Z",
            statistics_received_at_utc="2026-11-10T18:05:00Z",
        )
