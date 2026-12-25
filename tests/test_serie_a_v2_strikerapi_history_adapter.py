from __future__ import annotations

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
    stage="Regular Season",
    competition="Italian Serie A",
    status="final",
    home_id="A",
    away_id="B",
    home_goals=2,
    away_goals=1,
    home_corners=6,
    away_corners=4,
    home_name=None,
    away_name=None,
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
            "stage": stage,
            "competition": competition,
            "status": status,
            "home_team_id": home_id,
            "away_team_id": away_id,
            "home_team_name": home_name or NAMES.get(home_id, f"Provider {home_id}"),
            "away_team_name": away_name or NAMES.get(away_id, f"Provider {away_id}"),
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
    assert row["AwayTeam"] == "AS Roma"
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


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("status", "live", "match.status"),
        ("status", "scheduled", "match.status"),
        ("status", None, "match.status"),
        ("stage", "Cup", "match.stage"),
        ("stage", None, "match.stage"),
        ("competition", "English Premier League", "match.competition"),
        ("competition", "", "match.competition"),
    ],
)
def test_adapter_rechecks_final_serie_a_regular_season_scope(field, value, message):
    item = snapshot(**{field: value})
    with pytest.raises(StrikerApiHistoryAdapterError, match=message):
        build_strikerapi_history_frame(
            [item],
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_adapter_accepts_case_insensitive_provider_stage_and_competition():
    frame = build_strikerapi_history_frame(
        [snapshot(status="FINAL", stage="regular season", competition="italian serie a")],
        team_names_by_id=NAMES,
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    assert len(frame) == 1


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



def test_adapter_rows_feed_original_builder_with_15_core_features_and_four_missing_card_features():
    import numpy as np
    from historical_football_signal_lab import (
        FEATURE_SETS,
        add_difference_features,
        build_point_in_time_features,
    )

    names = {"A": "Atalanta", "B": "Roma"}
    matches = []
    for day_index in range(9):
        match_day = f"2026-11-{day_index + 1:02d}"
        for team_index, team_id in enumerate(("A", "B")):
            opponent_id = f"{team_id}-OPP-{day_index}"
            names[opponent_id] = f"{team_id} Opponent {day_index}"
            if day_index % 2 == 0:
                home_id, away_id = team_id, opponent_id
            else:
                home_id, away_id = opponent_id, team_id
            hour = 12 + team_index * 4
            matches.append(
                snapshot(
                    game_id=f"{team_id}-{day_index}",
                    match_date=match_day,
                    starts_at=f"{match_day}T{hour:02d}:00:00Z",
                    home_id=home_id,
                    away_id=away_id,
                    home_name=names[home_id],
                    away_name=names[away_id],
                    home_goals=day_index % 3,
                    away_goals=(day_index + 1) % 3,
                    home_corners=3 + day_index % 4,
                    away_corners=2 + (day_index + 1) % 4,
                )
            )
    matches.append(
        snapshot(
            game_id="A-B-final-history",
            match_date="2026-11-10",
            starts_at="2026-11-10T15:00:00Z",
            home_id="A",
            away_id="B",
            home_goals=2,
            away_goals=1,
            home_corners=7,
            away_corners=3,
        )
    )

    history = build_strikerapi_history_frame(
        matches,
        team_names_by_id=names,
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    built = add_difference_features(
        build_point_in_time_features(history, league="SERIE_A", season="2026-2027")
    )
    target = built.loc[
        (built["home_team"] == "Atalanta") & (built["away_team"] == "AS Roma")
    ]
    assert len(target) == 1

    frozen_features = FEATURE_SETS["ALL_FOOTBALL"]
    card_features = [name for name in frozen_features if "yellow" in name or "red" in name]
    core_features = [name for name in frozen_features if name not in card_features]
    assert len(frozen_features) == 19
    assert len(core_features) == 15
    assert len(card_features) == 4
    assert np.isfinite(target[core_features].to_numpy(dtype=float)).all()
    assert np.isnan(target[card_features].to_numpy(dtype=float)).all()

    # Changing synthetic provider card values cannot change any of the 15
    # supported features; the adapter itself always discards those fields.
    reference_history = history.copy()
    for index in range(len(reference_history)):
        reference_history.loc[index, "HY"] = index % 3
        reference_history.loc[index, "AY"] = (index + 1) % 3
        reference_history.loc[index, "HR"] = 0
        reference_history.loc[index, "AR"] = 0
    reference = add_difference_features(
        build_point_in_time_features(
            reference_history, league="SERIE_A", season="2026-2027"
        )
    )
    reference_target = reference.loc[
        (reference["home_team"] == "Atalanta") & (reference["away_team"] == "AS Roma")
    ]
    assert np.isfinite(reference_target[card_features].to_numpy(dtype=float)).all()
    assert np.allclose(
        target[core_features].to_numpy(dtype=float),
        reference_target[core_features].to_numpy(dtype=float),
        rtol=0.0,
        atol=1e-12,
    )


def test_validated_strikerapi_rows_feed_exact_frozen_manifest_and_shadow_with_card_medians():
    from datetime import date, timedelta

    from historical_football_signal_lab import FEATURE_SETS
    from serie_a_v2_asof_feature_manifest import (
        UNVERIFIED_CARD_FEATURES,
        build_manifest,
    )
    from serie_a_v2_frozen_shadow_preview import shadow_preview

    names = {"A": "Atalanta", "B": "Roma"}
    matches = []
    first_day = date(2026, 11, 1)
    for day_index in range(10):
        match_day = (first_day + timedelta(days=day_index)).isoformat()
        for team_index, team_id in enumerate(("A", "B")):
            opponent_id = f"{team_id}-OPP-{day_index}"
            names[opponent_id] = f"{team_id} Opponent {day_index}"
            is_home = (day_index + team_index) % 2 == 0
            home_id, away_id = (
                (team_id, opponent_id) if is_home else (opponent_id, team_id)
            )
            matches.append(
                snapshot(
                    game_id=f"{team_id}-history-{day_index}",
                    match_date=match_day,
                    starts_at=f"{match_day}T{14 + team_index:02d}:00:00Z",
                    home_id=home_id,
                    away_id=away_id,
                    home_name=names[home_id],
                    away_name=names[away_id],
                    home_goals=(day_index + team_index) % 4,
                    away_goals=(day_index + 1) % 3,
                    home_corners=3 + (day_index % 5),
                    away_corners=2 + ((day_index + team_index) % 4),
                )
            )

    history = build_strikerapi_history_frame(
        matches,
        team_names_by_id=names,
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    quote = {
        "event_id": "target-atalanta-roma",
        "league": "SERIE_A",
        "home_team": "Atalanta",
        "away_team": "Roma",
        "commence_time_utc": KICKOFF.isoformat(),
        "snapshot_time_utc": QUOTE.isoformat(),
        "home_odds": 2.1,
        "draw_odds": 3.4,
        "away_odds": 4.0,
    }

    # The adapter's missing card fields must not pass the strict default.
    with pytest.raises(ValueError, match="unverified or missing history stat"):
        build_manifest(history, [quote])

    report = build_manifest(
        history,
        [quote],
        ignore_unverified_card_stats=True,
    )
    row = report["feature_manifests"][0]
    assert report["candidate_sha256"] == "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    assert report["feature_count"] == 19
    assert list(row["features"]) == list(FEATURE_SETS["ALL_FOOTBALL"])
    assert row["observed_frozen_feature_count"] == 15
    assert row["median_imputed_frozen_feature_count"] == 4
    assert row["unverified_card_features_ignored"] == list(UNVERIFIED_CARD_FEATURES)
    assert all(row["features"][name] is None for name in UNVERIFIED_CARD_FEATURES)
    assert all(
        value is not None
        for name, value in row["features"].items()
        if name not in UNVERIFIED_CARD_FEATURES
    )
    assert report["card_stats_policy"] == (
        "IGNORE_UNVERIFIED_CARD_FIELDS_AND_USE_ORIGINAL_FROZEN_MEDIANS"
    )
    assert report["independently_attested_information_time"] is False
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["eligible_for_product_publication"] is False
    assert report["paid_provider_requests"] == report["database_writes"] == 0

    shadow = shadow_preview(
        [quote],
        report["feature_manifests"],
        as_of_utc=datetime(2026, 12, 2, 11, 5, tzinfo=UTC),
    )
    assert shadow["candidate_sha256"] == report["candidate_sha256"]
    assert shadow["active_lambda"] == 0.0
    assert shadow["scored"] == 1
    assert shadow["eligible_for_product_publication"] is False
    preview = shadow["previews"][0]
    assert preview["source_data_quality"] == "PARTIAL_MEDIAN_IMPUTATION"
    assert set(UNVERIFIED_CARD_FEATURES).issubset(
        preview["median_imputed_feature_names"]
    )
    assert preview["active_market_fallback_1x2"] == pytest.approx(
        preview["market_1x2"], abs=1e-12
    )
    assert preview["no_bet"] is True


def test_source_bound_provider_names_are_canonicalized_and_used_without_external_mapping():
    item = snapshot(home_name="Atalanta BC", away_name="Inter")
    frame = build_strikerapi_history_frame(
        [item],
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    row = frame.iloc[0]
    assert row["HomeTeam"] == "Atalanta"
    assert row["AwayTeam"] == "Inter Milan"
    assert row["_v2_home_team_name"] == "Atalanta"
    assert row["_v2_away_team_name"] == "Inter Milan"


def test_provider_names_are_cross_checked_against_optional_identity_map():
    item = snapshot(home_name="Atalanta BC", away_name="Roma")
    frame = build_strikerapi_history_frame(
        [item],
        team_names_by_id={"A": "Atalanta", "B": "Roma"},
        quote_time_utc=QUOTE,
        target_kickoff_utc=KICKOFF,
    )
    assert frame.iloc[0]["HomeTeam"] == "Atalanta"
    with pytest.raises(StrikerApiHistoryAdapterError, match="does not match the identity-only mapping"):
        build_strikerapi_history_frame(
            [item],
            team_names_by_id={"A": "Roma", "B": "Roma"},
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_missing_provider_name_is_rejected_even_when_external_mapping_exists():
    item = snapshot()
    del item["match"]["home_team_name"]
    with pytest.raises(StrikerApiHistoryAdapterError, match="match.home_team_name"):
        build_strikerapi_history_frame(
            [item],
            team_names_by_id=NAMES,
            quote_time_utc=QUOTE,
            target_kickoff_utc=KICKOFF,
        )


def test_adapter_alias_map_matches_original_v2_manifest_literal():
    import ast
    from pathlib import Path
    from serie_a_v2_strikerapi_history_adapter import V2_HISTORICAL_TEAM_ALIASES

    source = (Path(__file__).resolve().parents[1] / "serie_a_v2_asof_feature_manifest.py").read_text(encoding="utf-8")
    parsed = ast.parse(source)
    assignment = next(
        node for node in parsed.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "V2_HISTORICAL_TEAM_ALIASES" for target in node.targets)
    )
    assert ast.literal_eval(assignment.value) == V2_HISTORICAL_TEAM_ALIASES
