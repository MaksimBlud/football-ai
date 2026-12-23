from __future__ import annotations

import copy
from datetime import datetime, timezone

import pytest

from serie_a_v2_strikerapi_history_adapter import (
    StrikerApiHistoryAdapterError,
    build_strikerapi_history_frame,
)


UTC = timezone.utc
QUOTE = datetime(2026, 12, 2, 11, 0, tzinfo=UTC)
KICKOFF = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
NAMES = {"A": "Atalanta", "B": "Roma", "C": "Napoli"}


def snapshot(
    game_id="g1",
    *,
    match_date="2026-12-01",
    starts_at="2026-12-01T18:00:00Z",
    home_id="A",
    away_id="B",
    home_goals=2,
    away_goals=1,
    home_corners=6,
    away_corners=4,
    captured="2026-12-02T10:00:00Z",
    updated="2026-12-01T22:00:00Z",
):
    return {
        "source_receipt": {
            "provider": "StrikerAPI",
            "request_league": "seriea",
            "game_id": game_id,
            "raw_response_sha256": "a" * 64,
            "provider_updated_at_utc": updated,
            "captured_at_utc": captured,
            "quote_time_utc": QUOTE.isoformat(),
            "target_kickoff_utc": KICKOFF.isoformat(),
            "target_quote_is_pre_match": True,
            "source_before_quote": True,
            "provider_updated_before_capture": True,
        },
        "match": {
            "game_id": game_id,
            "date": match_date,
            "starts_at_utc": starts_at,
            "home_team_id": home_id,
            "away_team_id": away_id,
        },
        "team_stats": {
            "home": {
                "team_id": home_id,
                "goals": home_goals,
                "corners": home_corners,
                "yellow_cards": 98,
                "red_cards": 97,
            },
            "away": {
                "team_id": away_id,
                "goals": away_goals,
                "corners": away_corners,
                "yellow_cards": 96,
                "red_cards": 95,
            },
        },
    }


def test_maps_only_goals_corners_and_identity_into_original_history_columns():
    frame = build_strikerapi_history_frame(
        [snapshot()],
        team_names_by_id=NAMES,
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    row = frame.iloc[0]
    assert row["Date"] == "2026-12-01"
    assert row["HomeTeam"] == "Atalanta"
    assert row["AwayTeam"] == "Roma"
    assert (row["FTHG"], row["FTAG"], row["FTR"]) == (2, 1, "H")
    assert (row["HC"], row["AC"]) == (6, 4)
    assert all(row[field] is None for field in ("HY", "AY", "HR", "AR"))
    assert bool(row["_v2_unverified_card_fields_ignored"]) is True
    assert row["_v2_raw_response_sha256"] == "a" * 64


def test_card_values_are_never_consumed_and_missing_card_keys_are_accepted():
    item = snapshot()
    del item["team_stats"]["home"]["yellow_cards"]
    del item["team_stats"]["home"]["red_cards"]
    del item["team_stats"]["away"]["yellow_cards"]
    del item["team_stats"]["away"]["red_cards"]
    frame = build_strikerapi_history_frame(
        [item],
        team_names_by_id=NAMES,
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    assert all(frame.iloc[0][field] is None for field in ("HY", "AY", "HR", "AR"))


@pytest.mark.parametrize(
    ("receipt_change", "message"),
    [
        ({"source_before_quote": False}, "source-before-quote"),
        ({"target_quote_is_pre_match": False}, "pre-match"),
        ({"provider_updated_before_capture": False}, "provider-update"),
        ({"raw_response_sha256": "bad"}, "SHA-256"),
        ({"captured_at_utc": "2026-12-02T11:01:00Z"}, "chronology"),
        ({"provider_updated_at_utc": "2026-12-02T10:30:00Z"}, "chronology"),
        ({"request_league": "soccer"}, "seriea"),
    ],
)
def test_invalid_receipt_or_chronology_fails_closed(receipt_change, message):
    item = snapshot()
    item["source_receipt"].update(receipt_change)
    with pytest.raises(StrikerApiHistoryAdapterError, match=message):
        build_strikerapi_history_frame(
            [item],
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_same_day_prior_kickoff_is_still_excluded_by_date_only_contract():
    item = snapshot(match_date="2026-12-02", starts_at="2026-12-02T08:00:00Z")
    with pytest.raises(StrikerApiHistoryAdapterError, match="date-only"):
        build_strikerapi_history_frame(
            [item],
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_future_or_non_prior_historical_match_is_rejected():
    item = snapshot(starts_at="2026-12-02T11:30:00Z")
    with pytest.raises(StrikerApiHistoryAdapterError, match="prior"):
        build_strikerapi_history_frame(
            [item],
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_team_identity_and_required_core_statistics_are_checked():
    wrong_team = snapshot(home_id="X")
    with pytest.raises(StrikerApiHistoryAdapterError, match="team_names_by_id"):
        build_strikerapi_history_frame(
            [wrong_team],
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )
    missing_corners = snapshot()
    missing_corners["team_stats"]["home"]["corners"] = None
    with pytest.raises(StrikerApiHistoryAdapterError, match="non-negative integer"):
        build_strikerapi_history_frame(
            [missing_corners],
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_duplicate_game_ids_and_same_team_same_date_are_rejected():
    duplicate_id = [snapshot(), snapshot()]
    with pytest.raises(StrikerApiHistoryAdapterError, match="duplicate historical game ID"):
        build_strikerapi_history_frame(
            duplicate_id,
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )

    same_team_day = [
        snapshot(game_id="g1", match_date="2026-11-28", starts_at="2026-11-28T15:00:00Z"),
        snapshot(
            game_id="g2",
            match_date="2026-11-28",
            starts_at="2026-11-28T19:00:00Z",
            home_id="A",
            away_id="C",
        ),
    ]
    with pytest.raises(StrikerApiHistoryAdapterError, match="same-day"):
        build_strikerapi_history_frame(
            same_team_day,
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_grouped_batch_is_sorted_by_real_kickoff_and_contains_no_raw_provider_payload():
    later = snapshot(
        game_id="g2",
        match_date="2026-12-01",
        starts_at="2026-12-01T19:00:00Z",
        home_id="B",
        away_id="C",
        home_goals=0,
        away_goals=0,
    )
    earlier = snapshot(
        game_id="g1",
        match_date="2026-11-28",
        starts_at="2026-11-28T15:00:00Z",
        home_id="A",
        away_id="C",
        home_goals=0,
        away_goals=1,
    )
    grouped = {"batch_receipt": {}, "matches": {"g2": later, "g1": earlier}}
    frame = build_strikerapi_history_frame(
        grouped,
        team_names_by_id=NAMES,
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    assert frame["_v2_game_id"].tolist() == ["g1", "g2"]
    assert frame["FTR"].tolist() == ["A", "D"]
    assert not {"odds", "players", "key_events", "result", "home_score", "away_score"} & set(frame.columns)


def test_target_quote_must_precede_target_kickoff():
    with pytest.raises(StrikerApiHistoryAdapterError, match="strictly before"):
        build_strikerapi_history_frame(
            [snapshot()],
            team_names_by_id=NAMES,
            quote_time_utc=KICKOFF,
            target_kickoff_utc=KICKOFF,
        )
