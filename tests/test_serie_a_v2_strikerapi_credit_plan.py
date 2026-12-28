from datetime import date, datetime, timedelta, timezone
import unittest

from serie_a_v2_strikerapi_credit_plan import (
    FREE_MONTHLY_CREDITS,
    FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
    FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
    FROZEN_HISTORY_WINDOW,
    FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
    FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
    GET_GAME_CREDITS,
    GET_LINE_MOVEMENT_CREDITS,
    GET_LINE_AT_TIME_CREDITS,
    plan_full_capture_budget,
    plan_at_time_capture_budget,
    plan_at_time_cohort_capture_budget,
    plan_cohort_capture_budget,
    plan_source_before_quote_window,
    LIST_GAMES_CREDITS,
    LIST_GAMES_DEFAULT_PAGE_SIZE,
    LIST_GAMES_MAX_PAGE_SIZE,
    plan_feature_window_calls,
    project_game_metadata,
    project_scheduled_fixture_response,
    bind_at_time_quote_fixture_identity,
    verify_original_feature_window_source,
)

UTC = timezone.utc
SERIE_A_CATALOG_SCOPE = {"league": "seriea", "stage": "league", "status": "final"}


def timestamp(day, hour):
    if day <= 30:
        return datetime(2026, 11, day, hour, tzinfo=UTC)
    return datetime(2026, 12, day - 30, hour, tzinfo=UTC)


def game(game_id, day, home, away, *, status="final", hour=12, season="2026", match_date=None):
    kickoff = (
        datetime.fromisoformat(f"{match_date}T{hour:02d}:00:00+00:00")
        if match_date is not None else timestamp(day, hour)
    )
    return {
        "game_id": str(game_id),
        "season": str(season),
        "kickoff_utc": kickoff.isoformat(),
        "match_date": kickoff.date().isoformat(),
        "status": status,
        "stage": "regular season",
        "home_team_id": str(home),
        "away_team_id": str(away),
        "home_team_key": str(home),
        "away_team_key": str(away),
    }


def upcoming(game_id, day, home, away, *, hour=15):
    return game(game_id, day, home, away, status="scheduled", hour=hour)


def complete_catalog(history, counts_by_season):
    """Pad synthetic fixtures to exact provider summary.games counts."""
    rows = list(history)
    observed = {}
    for row in rows:
        season = str(row["season"])
        observed[season] = observed.get(season, 0) + 1
    for season, expected in counts_by_season.items():
        missing = expected - observed.get(str(season), 0)
        if missing < 0:
            raise ValueError("synthetic history exceeds its catalog count")
        base = date(2025, 8, 1) if str(season) == "2025" else date(2026, 7, 1)
        for index in range(missing):
            match_day = (base + timedelta(days=index // 10)).isoformat()
            rows.append(game(
                f"catalog-{season}-{index:03d}",
                1,
                f"CAT-{season}-HOME-{index:03d}",
                f"CAT-{season}-AWAY-{index:03d}",
                season=str(season),
                match_date=match_day,
            ))
    return rows


def synthetic_source_plan_for_fixture_count(target_fixture_count):
    teams = [f"T{i:02d}" for i in range(20)]
    history = []
    for round_index in range(30):
        rotated = teams[round_index % 20:] + teams[:round_index % 20]
        season = "2025" if round_index < 14 else "2026"
        match_date = (
            date(2026, 7, 1) + timedelta(days=(round_index - 14) * 7)
        ).isoformat()
        for pair_index in range(10):
            history.append(game(
                f"history-r{round_index:02d}-m{pair_index:02d}",
                round_index + 1,
                rotated[pair_index],
                rotated[pair_index + 10],
                season=season,
                match_date=match_date,
            ))
    history = complete_catalog(history, {"2025": 380, "2026": 160})
    fixtures = []
    for fixture_index in range(target_fixture_count):
        round_index = fixture_index // 10
        pair_index = fixture_index % 10
        rotated = teams[round_index % 20:] + teams[:round_index % 20]
        fixtures.append(upcoming(
            f"target-{fixture_index:02d}",
            32 + 7 * round_index,
            rotated[pair_index],
            rotated[pair_index + 10],
        ))
    return plan_feature_window_calls(
        history,
        fixtures,
        as_of_utc=datetime(2026, 11, 2, 9, tzinfo=UTC),
        catalog_query_scope=SERIE_A_CATALOG_SCOPE,
        catalog_match_counts_by_season={"2025": 380, "2026": 160},
    )


class FrozenFeatureWindowIdentityTests(unittest.TestCase):
    def test_documented_credit_constants(self):
        self.assertEqual(GET_GAME_CREDITS, 5)
        self.assertEqual(LIST_GAMES_CREDITS, 2)
        self.assertEqual(FREE_MONTHLY_CREDITS, 500)

    def test_planner_is_pinned_to_original_feature_builder_and_30_match_window(self):
        self.assertEqual(FROZEN_HISTORY_WINDOW, 30)
        self.assertEqual(
            FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
            "401b3a0893371bfa4a488ec92a4a54af2678c8f7",
        )
        self.assertEqual(
            FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
            "06393c494e454149e679b2a0826c194de94ed3f5",
        )
        self.assertEqual(
            FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
            "305472ca129459bda69a55a1c1c9501b3aea7b51",
        )
        self.assertEqual(
            FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
            "2bf99d6f80552021affff3a16c74019e3e78f633",
        )

    def test_changed_feature_builder_is_rejected(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            path = Path(directory) / "historical_football_signal_lab.py"
            manifest = Path(directory) / "serie_a_v2_asof_feature_manifest.py"
            runtime = Path(directory) / "serie_a_runtime_config.py"
            league = Path(directory) / "league_runtime_config.py"
            path.write_text("# changed source\n", encoding="utf-8")
            manifest.write_text("# unchanged test placeholder\n", encoding="utf-8")
            runtime.write_text("# unchanged test placeholder\n", encoding="utf-8")
            league.write_text("# unchanged test placeholder\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "source drift"):
                verify_original_feature_window_source(path, manifest, runtime, league)


class ProjectGameMetadataTests(unittest.TestCase):
    def test_projection_drops_scores_results_and_odds_without_copying_them(self):
        raw = {
            "game_id": "g-1",
            "season": 2026,
            "starts_at": "2026-11-20T15:00:00Z",
            "date": "2026-11-20",
            "status": "final",
            "stage": "Regular Season",
            "home": {"team_id": "1", "name": "Team A", "score": 2},
            "away": {"team_id": "2", "name": "Team B", "score": 0},
            "result": "H",
            "odds": [{"provider": "book", "home_ml_close": -120}],
        }
        projected = project_game_metadata(raw)
        self.assertEqual(projected, {
            "game_id": "g-1",
            "season": "2026",
            "kickoff_utc": "2026-11-20T15:00:00+00:00",
            "match_date": "2026-11-20",
            "status": "final",
            "stage": "regular season",
            "home_team_id": "1",
            "away_team_id": "2",
            "home_team_name": "Team A",
            "away_team_name": "Team B",
        })
        self.assertNotIn("result", projected)
        self.assertNotIn("odds", projected)
        self.assertNotIn("score", str(projected))

    def test_projection_rejects_naive_start_time(self):
        raw = {
            "game_id": "g-1",
            "season": 2026,
            "starts_at": "2026-11-20T15:00:00",
            "date": "2026-11-20",
            "status": "final",
            "stage": "Regular Season",
            "home": {"team_id": "1", "name": "Team A"},
            "away": {"team_id": "2", "name": "Team B"},
        }
        with self.assertRaisesRegex(ValueError, "explicit UTC offset"):
            project_game_metadata(raw)


class FeatureWindowPlannerTests(unittest.TestCase):
    def test_uses_exact_last_30_team_window_and_deduplicates_shared_match(self):
        history = []
        # Thirty-one matches for each side; the final A-v-B match is shared.
        for day in range(1, 31):
            history.append(game(f"a-{day}", day, "A", f"AX{day}"))
            history.append(game(f"b-{day}", day, f"BX{day}", "B"))
        history.append(game("shared-ab", 31, "A", "B"))
        as_of = datetime(2026, 12, 2, 9, tzinfo=UTC)
        target = {
            "game_id": "target-1",
            "season": "2026",
            "kickoff_utc": "2026-12-02T15:00:00Z",
            "match_date": "2026-12-02",
            "status": "scheduled",
            "stage": "regular season",
            "home_team_id": "A",
            "away_team_id": "B",
            "home_team_key": "A",
            "away_team_key": "B",
        }
        plan = plan_feature_window_calls(history, [target], as_of_utc=as_of)
        fixture = plan["fixture_plans"][0]
        self.assertEqual(fixture["home"]["history_matches_in_frozen_30_window"], 30)
        self.assertEqual(fixture["away"]["history_matches_in_frozen_30_window"], 30)
        self.assertNotIn("a-1", fixture["home"]["required_game_ids"])
        self.assertNotIn("b-1", fixture["away"]["required_game_ids"])
        self.assertIn("shared-ab", fixture["history_window_game_ids"])
        self.assertIn("shared-ab", fixture["history_game_ids"])
        self.assertEqual(len(fixture["history_window_game_ids"]), 59)
        self.assertEqual(len(fixture["history_game_ids"]), 19)
        self.assertEqual(plan["unique_history_window_match_count"], 59)
        self.assertEqual(plan["get_game_match_count"], 19)
        self.assertEqual(plan["get_game_calls"], 2)
        self.assertEqual(plan["get_game_max_ids_per_request"], 10)
        self.assertEqual(plan["get_game_batching_status"], "SUPPORTED_OPENAPI_BATCH")
        self.assertEqual(plan["get_events_calls"], 0)

    def test_same_or_later_scheduled_matches_are_not_used_as_history(self):
        history = [
            game("past", 1, "A", "X"),
            game("same-kickoff", 2, "A", "Y", status="scheduled", hour=15),
            game("later", 3, "A", "Z", status="scheduled"),
        ]
        target = upcoming("target", 2, "A", "B")
        plan = plan_feature_window_calls(
            history, [target], as_of_utc=datetime(2026, 11, 2, 9, tzinfo=UTC)
        )
        self.assertEqual(plan["unique_required_game_ids"], ["past"])

    def test_same_utc_calendar_day_is_excluded_even_if_match_started_before_quote(self):
        history = [
            game("previous-day", 1, "A", "X"),
            game("same-day-earlier", 2, "A", "Y", hour=12),
        ]
        target = upcoming("target", 3, "A", "B")
        target["feature_as_of_utc"] = "2026-11-02T19:00:00Z"
        plan = plan_feature_window_calls(
            history,
            [target],
            as_of_utc=datetime(2026, 11, 2, 18, tzinfo=UTC),
        )
        self.assertEqual(plan["unique_required_game_ids"], ["previous-day"])
        self.assertEqual(
            plan["fixture_plans"][0]["feature_history_cutoff_date_utc"],
            "2026-11-02",
        )

    def test_canonical_v2_team_key_matches_history_across_provider_id_change(self):
        history = [game("old-provider-id", 1, "A", "X")]
        history[0]["home_team_id"] = "provider-team-id-old"
        target = upcoming("target", 33, "A", "B")
        target["home_team_id"] = "provider-team-id-new"
        plan = plan_feature_window_calls(
            history,
            [target],
            as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
        )
        self.assertEqual(plan["unique_required_game_ids"], ["old-provider-id"])
        self.assertEqual(plan["fixture_plans"][0]["home"]["team_key"], "A")

    def test_uses_provider_date_field_not_utc_kickoff_date_for_history(self):
        row = game("prior-local-date", 2, "A", "X", hour=1)
        row["kickoff_utc"] = "2026-11-02T00:30:00Z"
        row["match_date"] = "2026-11-01"
        target = upcoming("target", 33, "A", "B")
        plan = plan_feature_window_calls(
            [row],
            [target],
            as_of_utc=datetime(2026, 11, 2, 18, tzinfo=UTC),
        )
        self.assertEqual(plan["unique_required_game_ids"], ["prior-local-date"])

    def test_planned_quote_snapshot_must_be_after_planning_clock_and_before_kickoff(self):
        history = [game("past", 1, "A", "X")]
        target = upcoming("target", 33, "A", "B")
        target["feature_as_of_utc"] = "2026-12-04T15:00:00Z"
        with self.assertRaisesRegex(ValueError, "strictly before kickoff"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
            )

    def test_completed_history_at_or_after_planning_clock_is_rejected(self):
        history = [game("future-final", 3, "A", "X")]
        target = upcoming("target", 4, "A", "B")
        with self.assertRaisesRegex(ValueError, "strictly before the planning clock"):
            plan_feature_window_calls(
                history, [target], as_of_utc=datetime(2026, 11, 2, 9, tzinfo=UTC)
            )

    def test_conflicting_duplicate_game_id_is_rejected(self):
        history = [
            game("same", 1, "A", "X"),
            game("same", 1, "A", "Y"),
        ]
        target = upcoming("target", 2, "A", "B")
        with self.assertRaisesRegex(ValueError, "conflicting duplicate history game id"):
            plan_feature_window_calls(
                history, [target], as_of_utc=datetime(2026, 11, 2, 9, tzinfo=UTC)
            )

    def test_duplicate_canonical_fixture_identity_with_different_game_ids_is_rejected(self):
        history = [
            game("provider-id-a", 1, "A", "X"),
            game("provider-id-b", 1, "A", "X"),
        ]
        target = upcoming("target", 2, "A", "B")
        with self.assertRaisesRegex(ValueError, "duplicate canonical fixture identity"):
            plan_feature_window_calls(
                history, [target], as_of_utc=datetime(2026, 11, 2, 9, tzinfo=UTC)
            )

    def test_feature_detail_calls_stay_inside_frozen_30_window(self):
        history = [game("old-home", 1, "A", "X")]
        history.extend(game(f"away-{day}", day, f"Y{day}", "A") for day in range(2, 28))
        history.extend(game(f"recent-home-{day}", day, "A", f"X{day}") for day in range(28, 32))
        target = upcoming("target", 33, "A", "B")
        plan = plan_feature_window_calls(
            history, [target], as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC)
        )
        home = plan["fixture_plans"][0]["home"]
        self.assertEqual(home["history_matches_in_frozen_30_window"], 30)
        self.assertEqual(home["target_venue_matches_in_frozen_30_window"], 4)
        self.assertEqual(home["target_venue_shortfall_to_5"], 1)
        self.assertEqual(len(home["required_game_ids"]), 10)
        self.assertNotIn("old-home", home["required_game_ids"])
        self.assertNotIn("old-home", plan["unique_required_game_ids"])
        self.assertEqual(len(home["history_window_game_ids"]), 30)

    def test_last_five_target_venue_matches_outside_last_ten_are_still_required(self):
        history = [game(f"away-old-{day}", day, f"Y{day}", "A") for day in range(1, 16)]
        history.extend(game(f"home-mid-{day}", day, "A", f"X{day}") for day in range(16, 21))
        history.extend(game(f"away-new-{day}", day, f"Y{day}", "A") for day in range(21, 31))
        target = upcoming("target", 33, "A", "B")
        plan = plan_feature_window_calls(
            history, [target], as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC)
        )
        home = plan["fixture_plans"][0]["home"]
        self.assertEqual(home["overall_matches_in_feature_window"], 10)
        self.assertEqual(home["target_venue_matches_in_feature_window"], 5)
        self.assertEqual(len(home["required_game_ids"]), 15)
        self.assertTrue(set(home["overall_feature_game_ids"]).isdisjoint(
            home["target_venue_feature_game_ids"]
        ))

    def test_catalog_counts_are_checked_per_season(self):
        history = [
            game("old-season", 1, "A", "X", season="2025"),
            game("current-season", 2, "A", "Y", season="2026"),
        ]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(ValueError, "history season count exceeds catalog count for season 2025"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_query_scope=SERIE_A_CATALOG_SCOPE,
                catalog_match_counts_by_season={"2025": 0, "2026": 2},
            )

    def test_history_season_must_be_present_in_catalog_counts(self):
        history = [game("old-season", 1, "A", "X", season="2025")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(ValueError, "history season 2025 is missing from catalog counts"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_query_scope=SERIE_A_CATALOG_SCOPE,
                catalog_match_counts_by_season={"2026": 1},
            )

    def test_catalog_counts_require_explicit_serie_a_query_scope(self):
        history = [game("current", 1, "A", "X", season="2026")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(ValueError, "catalog_query_scope must be provided"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_match_counts_by_season={"2025": 0, "2026": 1},
            )

    def test_catalog_query_scope_rejects_wrong_league(self):
        history = [game("current", 1, "A", "X", season="2026")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(ValueError, "exactly league=seriea, stage=league, status=final"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_match_counts_by_season={"2025": 0, "2026": 1},
                catalog_query_scope={"league": "soccer", "stage": "league", "status": "final"},
            )

    def test_catalog_query_scope_rejects_team_filtered_catalog(self):
        history = [game("current", 1, "A", "X", season="2026")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(ValueError, "only league, stage and status"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_match_counts_by_season={"2025": 0, "2026": 1},
                catalog_query_scope={"league": "seriea", "stage": "league", "status": "final", "team": "INT"},
            )

    def test_catalog_must_include_both_latest_free_plan_seasons(self):
        history = [game("current-season-only", 1, "A", "X", season="2026")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(
            ValueError,
            "catalog counts missing required latest-two free-plan seasons: 2025",
        ):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_query_scope=SERIE_A_CATALOG_SCOPE,
                catalog_match_counts_by_season={"2026": 1},
            )

    def test_catalog_rejects_seasons_outside_latest_two_free_plan_window(self):
        history = [game("older-season", 1, "A", "X", season="2024")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(
            ValueError,
            "catalog counts include seasons outside latest-two free-plan window: 2024",
        ):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_query_scope=SERIE_A_CATALOG_SCOPE,
                catalog_match_counts_by_season={"2024": 1, "2025": 0, "2026": 0},
            )

    def test_incomplete_catalog_pagination_is_rejected(self):
        history = [game("one-current-row", 1, "A", "X", season="2026")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(
            ValueError,
            "history season count does not match catalog count for season 2025: 0 != 1",
        ):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_query_scope=SERIE_A_CATALOG_SCOPE,
                catalog_match_counts_by_season={"2025": 1, "2026": 1},
            )

    def test_list_games_page_size_defaults_to_maximum(self):
        history = complete_catalog(
            [game("past", 1, "A", "X")],
            {"2025": 380, "2026": 160},
        )
        target = upcoming("target", 33, "A", "B")
        plan = plan_feature_window_calls(
            history,
            [target],
            as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
            catalog_query_scope=SERIE_A_CATALOG_SCOPE,
            catalog_match_counts_by_season={"2025": 380, "2026": 160},
        )
        self.assertEqual(LIST_GAMES_DEFAULT_PAGE_SIZE, 50)
        self.assertEqual(LIST_GAMES_MAX_PAGE_SIZE, 200)
        self.assertEqual(plan["list_games_requested_page_size"], 200)
        self.assertEqual(plan["list_games_pages_by_season"], {"2025": 2, "2026": 1})
        self.assertEqual(plan["list_games_metadata_credits"], 6)

    def test_list_games_page_size_above_documented_maximum_is_rejected(self):
        history = [game("past", 1, "A", "X")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(ValueError, "cannot exceed 200"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                list_games_page_size=201,
            )

    def test_non_league_stage_is_rejected(self):
        history = [game("cup", 1, "A", "X")]
        history[0]["stage"] = "knockout"
        target = upcoming("target", 3, "A", "B")
        with self.assertRaisesRegex(ValueError, "non-league stage"):
            plan_feature_window_calls(
                history, [target], as_of_utc=datetime(2026, 11, 2, 9, tzinfo=UTC)
            )

    def test_missing_catalog_counts_are_not_reported_as_a_complete_credit_plan(self):
        history = [game("past", 1, "A", "X")]
        target = upcoming("target", 33, "A", "B")
        plan = plan_feature_window_calls(
            history, [target], as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC)
        )
        self.assertFalse(plan["metadata_discovery_included"])
        self.assertFalse(plan["history_catalog_complete"])
        self.assertEqual(plan["list_games_pages"], 0)
        self.assertEqual(plan["status"], "METADATA_COST_NOT_INCLUDED")

    def test_season_catalog_counts_must_cover_all_unique_history_rows(self):
        history = [game("past-1", 1, "A", "X"), game("past-2", 2, "A", "Y")]
        target = upcoming("target", 33, "A", "B")
        with self.assertRaisesRegex(ValueError, "cannot be smaller"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_query_scope=SERIE_A_CATALOG_SCOPE,
                catalog_match_counts_by_season={"2026": 1},
            )

    def test_full_twenty_team_30_match_windows_need_two_nominal_500_credit_batches(self):
        teams = [f"T{i:02d}" for i in range(20)]
        history = []
        # Thirty completed rounds, ten matches per round: each of the 20 teams
        # has exactly 30 prior league matches, giving 300 unique match IDs.
        for round_index in range(30):
            rotated = teams[round_index % 19 :] + teams[: round_index % 19]
            if round_index < 14:
                season = "2025"
                match_date = (date(2025, 8, 1) + timedelta(days=round_index * 7)).isoformat()
            else:
                season = "2026"
                match_date = (date(2026, 7, 1) + timedelta(days=(round_index - 14) * 7)).isoformat()
            for pair_index in range(10):
                home = rotated[pair_index]
                away = rotated[pair_index + 10]
                history.append(game(
                    f"r{round_index:02d}-m{pair_index:02d}",
                    round_index + 1,
                    home,
                    away,
                    season=season,
                    match_date=match_date,
                ))
        history = complete_catalog(history, {"2025": 380, "2026": 160})
        fixtures = [
            upcoming(f"target-{i:02d}", 33, teams[i], teams[i + 10])
            for i in range(10)
        ]
        plan = plan_feature_window_calls(
            history,
            fixtures,
            as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
            catalog_query_scope=SERIE_A_CATALOG_SCOPE,
            catalog_match_counts_by_season={"2026": 160, "2025": 380},
        )
        self.assertEqual(plan["unique_history_window_match_count"], 300)
        self.assertEqual(plan["full_window_detail_matches_if_requested"], 300)
        self.assertEqual(plan["schema_version"], 3)
        self.assertEqual(plan["get_game_match_count"], 115)
        self.assertEqual(plan["get_game_calls"], 12)
        self.assertEqual(plan["get_game_max_ids_per_request"], 10)
        self.assertEqual(plan["get_game_batching_status"], "SUPPORTED_OPENAPI_BATCH")
        self.assertEqual(plan["get_game_credits"], 575)
        self.assertEqual(plan["list_games_pages_by_season"], {"2025": 2, "2026": 1})
        self.assertEqual(plan["list_games_pages"], 3)
        self.assertEqual(plan["list_games_metadata_credits"], 6)
        self.assertTrue(plan["history_catalog_complete"])
        self.assertEqual(plan["required_free_plan_seasons"], ["2025", "2026"])
        self.assertEqual(plan["total_credits"], 581)
        self.assertEqual(plan["credit_batches_needed_at_nominal_500_credit_ceiling"], 2)
        self.assertEqual(plan["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertFalse(plan["provider_credit_cycle_boundaries_verified"])
        self.assertTrue(plan["provider_credit_cycle_rule_verified"])
        self.assertEqual(plan["provider_credit_cycle_rule"], "MONTHLY_SIGNUP_ANNIVERSARY_TOP_UP_WITHIN_APPROX_3_DAYS")
        self.assertEqual(plan["provider_credit_reset_delay_days_approx"], 3)
        self.assertEqual(plan["provider_credit_top_up_rule"], "TOTAL_BALANCE_TOPPED_UP_TO_500_ONLY_IF_BELOW_500")
        self.assertTrue(plan["provider_free_credit_requires_verified_email"])
        self.assertTrue(plan["provider_free_credit_requires_no_active_or_past_due_paid_subscription"])
        self.assertTrue(plan["provider_top_up_counts_plan_and_wallet_balance"])
        self.assertFalse(plan["provider_free_credit_eligibility_verified"])
        self.assertFalse(plan["account_signup_anniversary_verified"])
        self.assertFalse(plan["actual_remaining_credit_balance_verified"])
        self.assertEqual([batch["detail_matches"] for batch in plan["monthly_batches"]], [98, 17])
        self.assertEqual([batch["get_game_calls"] for batch in plan["monthly_batches"]], [10, 2])
        self.assertEqual([batch["credits"] for batch in plan["monthly_batches"]], [496, 85])
        request_ids = [
            game_id
            for batch in plan["monthly_batches"]
            for request_batch in batch["get_game_request_batches"]
            for game_id in request_batch
        ]
        self.assertEqual(request_ids, plan["unique_required_game_ids"])
        self.assertTrue(all(
            1 <= len(request_batch) <= 10
            for batch in plan["monthly_batches"]
            for request_batch in batch["get_game_request_batches"]
        ))

    def test_two_season_metadata_cost_is_included_in_credit_boundary(self):
        def make_plan(missing_calls=0, extra_call=False):
            teams = [f"T{i:02d}" for i in range(14)]
            history = []
            # Seven target fixtures; each target team has seven unique matches
            # at its target venue. This yields 98 detail IDs before boundary edits.
            for team_index, team in enumerate(teams):
                for match_index in range(7):
                    if team_index < 7:
                        home, away = team, f"X{team_index}-{match_index}"
                    else:
                        home, away = f"Y{team_index}-{match_index}", team
                    history.append(game(
                        f"history-{team_index:02d}-{match_index:02d}",
                        match_index + 1,
                        home,
                        away,
                    ))
            if missing_calls:
                history = history[:-missing_calls]
            if extra_call:
                history.append(game("history-extra", 8, "T00", "X-extra"))
            history = complete_catalog(history, {"2025": 380, "2026": 160})
            fixtures = [
                upcoming(f"target-{i:02d}", 33, teams[i], teams[i + 7])
                for i in range(7)
            ]
            return plan_feature_window_calls(
                history,
                fixtures,
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_query_scope=SERIE_A_CATALOG_SCOPE,
                catalog_match_counts_by_season={"2026": 160, "2025": 380},
            )

        fit = make_plan(missing_calls=3)
        self.assertEqual(fit["get_game_match_count"], 95)
        self.assertEqual(fit["total_credits"], 481)
        self.assertEqual(fit["status"], "CREDIT_CYCLE_UNVERIFIED")
        next_fit = make_plan(missing_calls=2)
        self.assertEqual(next_fit["get_game_match_count"], 96)
        self.assertEqual(next_fit["total_credits"], 486)
        self.assertEqual(next_fit["status"], "CREDIT_CYCLE_UNVERIFIED")
        near = make_plan()
        self.assertEqual(near["get_game_match_count"], 98)
        self.assertEqual(near["total_credits"], 496)
        self.assertEqual(near["status"], "CREDIT_CYCLE_UNVERIFIED")
        higher = make_plan(extra_call=True)
        self.assertEqual(higher["get_game_match_count"], 99)
        self.assertEqual(higher["total_credits"], 501)
        self.assertEqual(higher["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertEqual([batch["detail_matches"] for batch in higher["monthly_batches"]], [98, 1])
        self.assertEqual([batch["get_game_calls"] for batch in higher["monthly_batches"]], [10, 1])
        self.assertEqual(higher["get_game_calls"], 11)


    def test_monthly_allowance_below_one_detail_match_fails_closed(self):
        history = [game("past", 1, "A", "X")]
        target = upcoming("target", 2, "A", "B")
        with self.assertRaisesRegex(ValueError, "cannot cover one get_game detail match"):
            plan_feature_window_calls(
                history,
                [target],
                as_of_utc=datetime(2026, 11, 2, 9, tzinfo=UTC),
                monthly_credit_allowance=4,
            )



class FullCaptureBudgetTests(unittest.TestCase):
    def setUp(self):
        self.source_plan = synthetic_source_plan_for_fixture_count(7)
        self.zero_source_plan = synthetic_source_plan_for_fixture_count(0)

    def test_documented_line_movement_price_is_ten_credits_per_call(self):
        self.assertEqual(GET_LINE_MOVEMENT_CREDITS, 10)
 
    def test_documented_at_time_quote_price_is_five_credits_per_call(self):
        self.assertEqual(GET_LINE_AT_TIME_CREDITS, 5)

    def test_seven_fixture_at_time_quote_batch_uses_five_credits_per_fixture(self):
        plan = plan_at_time_capture_budget(
            self.source_plan, 7, target_fixture_discovery_calls=1
        )
        self.assertEqual(plan["source_total_credits"], 406)
        self.assertEqual(plan["target_fixture_discovery_credits"], 2)
        self.assertEqual(plan["quote_endpoint"], "get_line_at_time")
        self.assertEqual(plan["quote_method"], "POST")
        self.assertEqual(plan["quote_api_path"], "/v1/get_line_at_time")
        self.assertEqual(plan["quote_credits_per_call"], 5)
        self.assertEqual(plan["quote_credits"], 35)
        self.assertEqual(plan["get_line_at_time_calls"], 7)
        self.assertEqual(plan["get_line_at_time_credits"], 35)
        self.assertEqual(plan["get_line_movement_calls"], 0)
        self.assertEqual(plan["get_line_movement_credits"], 0)
        self.assertEqual(plan["total_credits"], 443)
        self.assertEqual(plan["credit_batches_needed"], 1)
        self.assertEqual(plan["monthly_batches"][0]["quote_endpoint"], "get_line_at_time")
        self.assertEqual(plan["monthly_batches"][0]["remaining_credits"], 57)
        self.assertFalse(plan["quote_receipt_eligible_for_evaluation"])
        self.assertFalse(plan["quote_receipts_are_market_anchor"])
        self.assertFalse(plan["provider_calls_performed"])
        self.assertFalse(plan["prospective_evaluation_gate_open"])

    def test_eight_fixture_at_time_quote_batch_stays_under_nominal_500_credit_ceiling(self):
        source = synthetic_source_plan_for_fixture_count(8)
        self.assertEqual(source["total_credits"], 456)
        plan = plan_at_time_capture_budget(
            source, 8, target_fixture_discovery_calls=1
        )
        self.assertEqual(plan["quote_credits"], 40)
        self.assertEqual(plan["total_credits"], 498)
        self.assertEqual(plan["monthly_batches"][0]["remaining_credits"], 2)

    def test_nine_fixture_at_time_batch_fails_before_quote_capture(self):
        source = synthetic_source_plan_for_fixture_count(9)
        with self.assertRaisesRegex(ValueError, "source capture exceeds the nominal 500-credit ceiling"):
            plan_at_time_capture_budget(
                source, 9, target_fixture_discovery_calls=1
            )

    def test_seven_fixture_source_discovery_and_quote_batch_stays_under_nominal_500_credit_ceiling(self):
        self.assertEqual(self.source_plan["fixture_count"], 7)
        self.assertEqual(self.source_plan["get_game_match_count"], 80)
        self.assertEqual(self.source_plan["total_credits"], 406)
        plan = plan_full_capture_budget(
            self.source_plan, 7, target_fixture_discovery_calls=1
        )
        self.assertEqual(plan["source_total_credits"], 406)
        self.assertEqual(plan["target_fixture_discovery_calls"], 1)
        self.assertEqual(plan["target_fixture_discovery_credits"], 2)
        self.assertEqual(plan["get_line_movement_calls"], 7)
        self.assertEqual(plan["get_line_movement_credits"], 70)
        self.assertEqual(plan["total_credits"], 478)
        self.assertEqual(plan["credit_batches_needed"], 1)
        self.assertEqual(plan["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertFalse(plan["provider_credit_cycle_boundaries_verified"])
        self.assertTrue(plan["provider_credit_cycle_rule_verified"])
        self.assertEqual(plan["provider_credit_cycle_rule"], "MONTHLY_SIGNUP_ANNIVERSARY_TOP_UP_WITHIN_APPROX_3_DAYS")
        self.assertEqual(plan["provider_credit_reset_delay_days_approx"], 3)
        self.assertEqual(plan["provider_credit_top_up_rule"], "TOTAL_BALANCE_TOPPED_UP_TO_500_ONLY_IF_BELOW_500")
        self.assertTrue(plan["provider_free_credit_requires_verified_email"])
        self.assertTrue(plan["provider_free_credit_requires_no_active_or_past_due_paid_subscription"])
        self.assertTrue(plan["provider_top_up_counts_plan_and_wallet_balance"])
        self.assertFalse(plan["provider_free_credit_eligibility_verified"])
        self.assertFalse(plan["account_signup_anniversary_verified"])
        self.assertTrue(plan["source_and_quote_batch_under_nominal_500_credit_ceiling"])
        self.assertEqual([b["total_credits"] for b in plan["monthly_batches"]], [478])
        self.assertEqual(plan["monthly_batches"][0]["remaining_credits"], 22)
        self.assertEqual(plan["monthly_batches"][0]["target_fixture_discovery_calls"], 1)
        self.assertEqual(plan["monthly_batches"][0]["quote_calls"], 7)
        self.assertEqual(plan["source_capture_freshness_window_hours"], 24)
        self.assertTrue(plan["source_and_quote_batch_under_nominal_500_credit_ceiling"])
        self.assertTrue(plan["source_capture_completes_before_fixture_discovery"])
        self.assertTrue(plan["source_capture_completes_before_quote_capture"])
        self.assertFalse(plan["source_before_quote_runtime_verified"])
        self.assertFalse(plan["target_fixture_schedule_independently_verified"])
        self.assertFalse(plan["target_fixture_discovery_execution"])
        self.assertFalse(plan["provider_calls_performed"])
        self.assertFalse(plan["prospective_evaluation_gate_open"])

    def test_eight_fixture_batch_is_rejected_when_combined_cost_exceeds_nominal_500_credit_ceiling(self):
        source = synthetic_source_plan_for_fixture_count(8)
        self.assertEqual(source["total_credits"], 456)
        with self.assertRaisesRegex(ValueError, "exceeds the nominal 500-credit ceiling"):
            plan_full_capture_budget(source, 8, target_fixture_discovery_calls=1)

    def test_nine_fixture_source_batch_is_rejected_before_quote_capture(self):
        source = synthetic_source_plan_for_fixture_count(9)
        self.assertGreater(source["total_credits"], FREE_MONTHLY_CREDITS)
        with self.assertRaisesRegex(ValueError, "source capture exceeds the nominal 500-credit ceiling"):
            plan_full_capture_budget(source, 9, target_fixture_discovery_calls=1)

    def test_source_fixture_count_must_match_quote_count(self):
        with self.assertRaisesRegex(ValueError, "fixture_count must equal target_quote_count"):
            plan_full_capture_budget(self.source_plan, 6, target_fixture_discovery_calls=1)

    def test_multiple_scheduled_fixture_discovery_calls_remain_before_quotes(self):
        plan = plan_full_capture_budget(
            self.source_plan, 7, target_fixture_discovery_calls=5
        )
        self.assertEqual(plan["target_fixture_discovery_credits"], 10)
        self.assertEqual(plan["get_line_movement_credits"], 70)
        self.assertEqual(plan["total_credits"], 486)
        self.assertEqual(plan["credit_batches_needed"], 1)
        self.assertEqual(plan["monthly_batches"][0]["target_fixture_discovery_calls"], 5)
        self.assertEqual(plan["monthly_batches"][0]["quote_calls"], 7)
        self.assertEqual(plan["monthly_batches"][0]["remaining_credits"], 14)
        self.assertTrue(plan["target_fixture_discovery_before_quote_capture"])

    def test_target_fixture_discovery_requires_a_quote_cohort(self):
        with self.assertRaisesRegex(ValueError, "requires at least one target quote"):
            plan_full_capture_budget(
                self.zero_source_plan, 0, target_fixture_discovery_calls=1
            )

    def test_target_fixture_discovery_arguments_fail_closed(self):
        for value in (True, -1, 1.5, "1"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "non-negative integer"):
                    plan_full_capture_budget(
                        self.source_plan, 7, target_fixture_discovery_calls=value
                    )
        with self.assertRaisesRegex(ValueError, "list_games_credits must be a positive integer"):
            plan_full_capture_budget(
                self.source_plan, 7, target_fixture_discovery_calls=1, list_games_credits=0
            )
        with self.assertRaisesRegex(ValueError, "one scheduled fixture discovery call"):
            plan_full_capture_budget(
                self.source_plan, 7, target_fixture_discovery_calls=1, list_games_credits=501
            )

    def test_strikerapi_quote_receipts_never_replace_original_market_anchor(self):
        plan = plan_full_capture_budget(self.source_plan, 7, target_fixture_discovery_calls=1)
        self.assertIs(plan["strikerapi_quote_receipts_are_market_anchor"], False)
        self.assertEqual(plan["market_anchor"], "existing project-saved de-vigged market; active_lambda=0")
        self.assertEqual(plan["shadow_lambda"], 1.0)
        self.assertIs(plan["prospective_evaluation_gate_open"], False)

    def test_zero_quote_calls_do_not_create_a_credit_batch(self):
        plan = plan_full_capture_budget(self.zero_source_plan, 0)
        self.assertEqual(plan["total_credits"], 0)
        self.assertEqual(plan["credit_batches_needed"], 0)
        self.assertEqual(plan["monthly_batches"], [])
        self.assertEqual(plan["status"], "NO_QUOTES_REQUIRED")

    def test_incomplete_catalog_cannot_claim_a_combined_minimum_budget(self):
        source = dict(self.source_plan)
        source["history_catalog_complete"] = False
        with self.assertRaisesRegex(ValueError, "complete frozen history catalog"):
            plan_full_capture_budget(source, 7)

    def test_metadata_discovery_must_be_included(self):
        source = dict(self.source_plan)
        source["metadata_discovery_included"] = False
        with self.assertRaisesRegex(ValueError, "metadata discovery"):
            plan_full_capture_budget(source, 7)

    def test_source_month_credits_must_sum_to_source_total(self):
        source = dict(self.source_plan)
        source["monthly_batches"] = [dict(source["monthly_batches"][0])]
        source["monthly_batches"][0]["credits"] -= 1
        with self.assertRaisesRegex(ValueError, "do not sum"):
            plan_full_capture_budget(source, 7)

    def test_invalid_target_quote_count_fails_closed(self):
        for value in (True, -1, 1.5, "7"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "non-negative integer"):
                    plan_full_capture_budget(self.source_plan, value)

    def test_monthly_allowance_must_cover_one_quote_call(self):
        source = synthetic_source_plan_for_fixture_count(1)
        source["monthly_credit_allowance"] = 5
        with self.assertRaisesRegex(ValueError, "one quote call"):
            plan_full_capture_budget(source, 1)

    def test_source_batches_must_be_consecutive(self):
        source = dict(self.source_plan)
        first = dict(source["monthly_batches"][0])
        second = {
            "month_index": 3,
            "credits": 0,
            "match_count": 0,
            "get_game_calls": 0,
            "metadata_credits": 0,
        }
        source["monthly_batches"] = [first, second]
        with self.assertRaisesRegex(ValueError, "consecutive"):
            plan_full_capture_budget(source, 7)

    def test_thirty_event_cohort_uses_independent_nominal_credit_batches(self):
        source_plans = [
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(2),
        ]
        plan = plan_cohort_capture_budget(
            source_plans, target_fixture_discovery_calls_per_batch=1
        )
        self.assertEqual(plan["target_event_count"], 30)
        self.assertEqual(plan["batch_count"], 5)
        self.assertEqual(plan["total_credits"], 2075)
        self.assertEqual(plan["credit_batches_needed"], 5)
        self.assertEqual(
            [month["total_credits"] for month in plan["monthly_batches"]],
            [478, 478, 478, 478, 163],
        )
        self.assertEqual(
            [month["target_events"] for month in plan["monthly_batches"]],
            [7, 7, 7, 7, 2],
        )
        self.assertEqual(
            [month["batch_indices"] for month in plan["monthly_batches"]],
            [[1], [2], [3], [4], [5]],
        )
        self.assertTrue(plan["each_batch_under_nominal_500_credit_ceiling"])
        self.assertEqual(plan["source_capture_freshness_window_hours"], 24)
        self.assertFalse(plan["source_before_quote_runtime_verified"])
        self.assertFalse(plan["provider_calls_performed"])
        self.assertFalse(plan["target_outcomes_read"])
        self.assertFalse(plan["prospective_evaluation_gate_open"])

    def test_thirty_event_at_time_cohort_uses_endpoint_accurate_fresh_batches(self):
        source_plans = [
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(7),
            synthetic_source_plan_for_fixture_count(2),
        ]
        plan = plan_at_time_cohort_capture_budget(
            source_plans, target_fixture_discovery_calls_per_batch=1
        )
        self.assertEqual(plan["target_event_count"], 30)
        self.assertEqual(plan["batch_count"], 5)
        self.assertEqual(plan["quote_endpoint"], "get_line_at_time")
        self.assertEqual(plan["get_line_at_time_calls"], 30)
        self.assertEqual(plan["get_line_at_time_credits_per_call"], 5)
        self.assertEqual(plan["get_line_at_time_credits"], 150)
        self.assertEqual(plan["get_line_movement_calls"], 0)
        self.assertEqual(plan["get_line_movement_credits"], 0)
        self.assertEqual(plan["total_credits"], 1925)
        self.assertEqual(plan["credit_batches_needed"], 5)
        self.assertEqual(
            [month["total_credits"] for month in plan["monthly_batches"]],
            [443, 443, 443, 443, 153],
        )
        self.assertEqual(
            [month["get_line_at_time_credits_per_call"] for month in plan["monthly_batches"]],
            [5, 5, 5, 5, 5],
        )
        self.assertEqual(
            [month["get_line_at_time_credits"] for month in plan["monthly_batches"]],
            [35, 35, 35, 35, 10],
        )
        self.assertEqual(
            [month["batch_indices"] for month in plan["monthly_batches"]],
            [[1], [2], [3], [4], [5]],
        )
        self.assertTrue(plan["each_batch_under_nominal_500_credit_ceiling"])
        self.assertFalse(plan["quote_receipt_eligible_for_evaluation"])
        self.assertFalse(plan["quote_receipts_are_market_anchor"])
        self.assertFalse(plan["provider_calls_performed"])
        self.assertFalse(plan["target_outcomes_read"])
        self.assertFalse(plan["prospective_evaluation_gate_open"])

    def test_thirty_event_at_time_cohort_uses_four_nominal_credit_batches_with_8_8_8_6_split(self):
        source_plans = [
            synthetic_source_plan_for_fixture_count(8),
            synthetic_source_plan_for_fixture_count(8),
            synthetic_source_plan_for_fixture_count(8),
            synthetic_source_plan_for_fixture_count(6),
        ]
        self.assertEqual([source["total_credits"] for source in source_plans], [456, 456, 456, 356])
        plan = plan_at_time_cohort_capture_budget(
            source_plans, target_fixture_discovery_calls_per_batch=1
        )
        self.assertEqual(plan["target_event_count"], 30)
        self.assertEqual(plan["batch_count"], 4)
        self.assertEqual(plan["credit_batches_needed"], 4)
        self.assertEqual(
            [month["total_credits"] for month in plan["monthly_batches"]],
            [498, 498, 498, 388],
        )
        self.assertEqual(
            [month["target_events"] for month in plan["monthly_batches"]],
            [8, 8, 8, 6],
        )
        self.assertEqual(plan["total_credits"], 1882)
        self.assertEqual(plan["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertFalse(plan["provider_credit_cycle_boundaries_verified"])
        self.assertTrue(plan["provider_credit_cycle_rule_verified"])
        self.assertEqual(plan["provider_credit_cycle_rule"], "MONTHLY_SIGNUP_ANNIVERSARY_TOP_UP_WITHIN_APPROX_3_DAYS")
        self.assertEqual(plan["provider_credit_reset_delay_days_approx"], 3)
        self.assertEqual(plan["provider_credit_top_up_rule"], "TOTAL_BALANCE_TOPPED_UP_TO_500_ONLY_IF_BELOW_500")
        self.assertTrue(plan["provider_free_credit_requires_verified_email"])
        self.assertTrue(plan["provider_free_credit_requires_no_active_or_past_due_paid_subscription"])
        self.assertTrue(plan["provider_top_up_counts_plan_and_wallet_balance"])
        self.assertFalse(plan["provider_free_credit_eligibility_verified"])
        self.assertFalse(plan["account_signup_anniversary_verified"])
        self.assertFalse(plan["actual_remaining_credit_balance_verified"])
        self.assertEqual(
            plan["free_allowance_feasibility"],
            "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
        )
        self.assertTrue(all(month["total_credits"] <= 500 for month in plan["monthly_batches"]))
        self.assertTrue(all(not month["provider_credit_period_verified"] for month in plan["monthly_batches"]))
        self.assertFalse(plan["provider_calls_performed"])
        self.assertFalse(plan["target_outcomes_read"])
        self.assertFalse(plan["prospective_evaluation_gate_open"])


    def test_empty_at_time_cohort_is_a_no_op(self):
        plan = plan_at_time_cohort_capture_budget([])
        self.assertEqual(plan["target_event_count"], 0)
        self.assertEqual(plan["total_credits"], 0)
        self.assertEqual(plan["get_line_at_time_calls"], 0)
        self.assertEqual(plan["get_line_at_time_credits"], 0)
        self.assertEqual(plan["status"], "NO_BATCHES")
        self.assertFalse(plan["provider_calls_performed"])


    def test_cohort_packs_small_independent_batches_without_splitting_them(self):
        small = synthetic_source_plan_for_fixture_count(2)
        plan = plan_cohort_capture_budget(
            [small, small], target_fixture_discovery_calls_per_batch=1
        )
        self.assertEqual(plan["target_event_count"], 4)
        self.assertEqual(plan["batch_count"], 2)
        self.assertEqual(plan["credit_batches_needed"], 1)
        self.assertEqual(plan["monthly_batches"][0]["batch_indices"], [1, 2])
        self.assertEqual(plan["monthly_batches"][0]["total_credits"], 326)
        self.assertEqual(plan["monthly_batches"][0]["remaining_credits"], 174)



class SourceBeforeQuoteWindowTests(unittest.TestCase):
    MATCHDAY_17 = [
        {"fixture_id": "CAG-GEN", "kickoff_utc": "2027-01-02T11:30:00Z"},
        {"fixture_id": "FIO-LAZ", "kickoff_utc": "2027-01-02T14:00:00Z"},
        {"fixture_id": "TOR-VEN", "kickoff_utc": "2027-01-02T14:00:00Z"},
        {"fixture_id": "ROM-FRO", "kickoff_utc": "2027-01-02T17:00:00Z"},
        {"fixture_id": "MON-MIL", "kickoff_utc": "2027-01-02T19:45:00Z"},
        {"fixture_id": "INT-SAS", "kickoff_utc": "2027-01-03T11:30:00Z"},
        {"fixture_id": "COM-LEC", "kickoff_utc": "2027-01-03T14:00:00Z"},
        {"fixture_id": "UDI-ATA", "kickoff_utc": "2027-01-03T14:00:00Z"},
        {"fixture_id": "PAR-NAP", "kickoff_utc": "2027-01-03T17:00:00Z"},
        {"fixture_id": "BOL-JUV", "kickoff_utc": "2027-01-03T19:45:00Z"},
    ]

    def test_matchday_17_has_a_63h45m_common_four_day_quote_window(self):
        plan = plan_source_before_quote_window(self.MATCHDAY_17)
        self.assertEqual(plan["fixture_count"], 10)
        self.assertEqual(
            plan["common_quote_window_start_utc"],
            "2026-12-30T19:45:00+00:00",
        )
        self.assertEqual(
            plan["common_quote_window_end_exclusive_utc"],
            "2027-01-02T11:30:00+00:00",
        )
        self.assertEqual(plan["common_quote_window_duration_seconds"], 229500)
        self.assertEqual(
            plan["source_capture_window_start_inclusive_utc"],
            "2026-12-29T19:45:00+00:00",
        )
        self.assertEqual(plan["status"], "PLANNING_ONLY_NO_SOURCE_RECEIPT")

    def test_december_24_source_archive_is_too_old_for_matchday_17(self):
        plan = plan_source_before_quote_window(
            self.MATCHDAY_17,
            source_captured_at_utc="2026-12-24T12:50:59Z",
        )
        self.assertIs(plan["source_time_feasible"], False)
        self.assertEqual(plan["status"], "SOURCE_TOO_OLD_FOR_COMMON_WINDOW")
        self.assertIsNone(plan["quote_capture_window_start_inclusive_utc"])

    def test_fresh_source_before_common_window_allows_a_24_hour_quote_window(self):
        plan = plan_source_before_quote_window(
            self.MATCHDAY_17,
            source_captured_at_utc="2026-12-30T19:44:00Z",
        )
        self.assertIs(plan["source_time_feasible"], True)
        self.assertEqual(
            plan["quote_capture_window_start_inclusive_utc"],
            "2026-12-30T19:45:00+00:00",
        )
        self.assertEqual(
            plan["quote_capture_window_end_inclusive_utc"],
            "2026-12-31T19:44:00+00:00",
        )

    def test_source_exactly_24_hours_before_common_window_is_boundary_feasible(self):
        plan = plan_source_before_quote_window(
            self.MATCHDAY_17,
            source_captured_at_utc="2026-12-29T19:45:00Z",
        )
        self.assertIs(plan["source_time_feasible"], True)
        self.assertEqual(
            plan["quote_capture_window_start_inclusive_utc"],
            "2026-12-30T19:45:00+00:00",
        )
        self.assertEqual(
            plan["quote_capture_window_end_inclusive_utc"],
            "2026-12-30T19:45:00+00:00",
        )

    def test_source_one_microsecond_too_old_fails_closed(self):
        plan = plan_source_before_quote_window(
            self.MATCHDAY_17,
            source_captured_at_utc="2026-12-29T19:44:59.999999Z",
        )
        self.assertIs(plan["source_time_feasible"], False)
        self.assertEqual(plan["status"], "SOURCE_TOO_OLD_FOR_COMMON_WINDOW")

    def test_source_after_earliest_kickoff_fails_closed(self):
        plan = plan_source_before_quote_window(
            self.MATCHDAY_17,
            source_captured_at_utc="2027-01-02T11:30:00Z",
        )
        self.assertIs(plan["source_time_feasible"], False)
        self.assertEqual(plan["status"], "SOURCE_AFTER_EARLIEST_KICKOFF")

    def test_source_too_late_to_leave_any_pre_kickoff_quote_time_fails_closed(self):
        plan = plan_source_before_quote_window(
            self.MATCHDAY_17,
            source_captured_at_utc="2027-01-02T11:29:59.999999Z",
        )
        self.assertIs(plan["source_time_feasible"], False)
        self.assertEqual(plan["status"], "NO_QUOTE_TIME_AFTER_SOURCE")

    def test_fixture_batch_without_common_provider_window_is_rejected(self):
        fixtures = [
            {"fixture_id": "early", "kickoff_utc": "2027-01-02T11:30:00Z"},
            {"fixture_id": "late", "kickoff_utc": "2027-01-07T11:30:00Z"},
        ]
        with self.assertRaisesRegex(ValueError, "no common provider quote window"):
            plan_source_before_quote_window(fixtures)

    def test_duplicate_fixture_id_is_rejected(self):
        fixtures = [
            {"fixture_id": "same", "kickoff_utc": "2027-01-02T11:30:00Z"},
            {"fixture_id": "same", "kickoff_utc": "2027-01-02T12:30:00Z"},
        ]
        with self.assertRaisesRegex(ValueError, "duplicate fixture_id"):
            plan_source_before_quote_window(fixtures)

    def test_naive_kickoff_is_rejected(self):
        fixtures = [{"fixture_id": "naive", "kickoff_utc": "2027-01-02T11:30:00"}]
        with self.assertRaisesRegex(ValueError, "explicit UTC offset"):
            plan_source_before_quote_window(fixtures)

    def test_empty_fixtures_and_invalid_windows_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-empty sequence"):
            plan_source_before_quote_window([])
        for value in (True, 0, -1, 1.5, "96"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "provider_lookahead_hours"):
                    plan_source_before_quote_window(
                        self.MATCHDAY_17, provider_lookahead_hours=value
                    )
        with self.assertRaisesRegex(ValueError, "max_source_age_hours"):
            plan_source_before_quote_window(self.MATCHDAY_17, max_source_age_hours=0)

    def test_planner_never_claims_runtime_sha_or_market_anchor(self):
        plan = plan_source_before_quote_window(self.MATCHDAY_17)
        self.assertIs(plan["source_before_quote_runtime_verified"], False)
        self.assertIs(plan["source_sha_verified"], False)
        self.assertIs(plan["provider_calls_performed"], False)
        self.assertIs(plan["target_outcomes_read"], False)
        self.assertIs(plan["strikerapi_quote_receipts_are_market_anchor"], False)
        self.assertEqual(
            plan["market_anchor"],
            "existing project-saved de-vigged market; active_lambda=0",
        )
        self.assertIs(plan["prospective_evaluation_gate_open"], False)


def scheduled_provider_row(
    game_id="scheduled-1",
    *,
    starts_at="2027-01-02T15:00:00Z",
    status="scheduled",
):
    return {
        "game_id": game_id,
        "season": 2026,
        "stage": "Regular Season",
        "date": "2027-01-02",
        "starts_at": starts_at,
        "status": status,
        "home": {"team_id": "home-1", "abbrev": "HOM", "name": "Home FC", "score": None},
        "away": {"team_id": "away-1", "abbrev": "AWY", "name": "Away FC", "score": None},
        "result": None,
        "neutral_site": None,
        "venue": "Stadium",
        "city": "City",
        "attendance": None,
        "updated_at": "2026-12-24T10:00:00Z",
        "shot_coverage": None,
    }


class ScheduledFixtureResponseProjectionTests(unittest.TestCase):
    AS_OF = datetime(2026, 12, 24, 15, tzinfo=UTC)

    def payload(self, rows=None, summary=None, include_summary=True):
        rows = [scheduled_provider_row()] if rows is None else rows
        result = {"games": rows, "count": len(rows), "next_offset": len(rows)}
        if include_summary:
            result["summary"] = self.zero_summary() if summary is None else summary
        return result

    def zero_summary(self):
        return {
            "scope": "every final match the filters match, not only this page",
            "games": 0,
            "goals_per_game": 0,
            "over_1_5": 0,
            "over_2_5": 0,
            "over_3_5": 0,
            "both_teams_scored": 0,
            "home_win": 0,
            "draw": 0,
            "away_win": 0,
        }

    def test_future_scheduled_page_projects_only_identity_and_time(self):
        rows = project_scheduled_fixture_response(
            self.payload(), as_of_utc=self.AS_OF
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["game_id"], "scheduled-1")
        self.assertEqual(rows[0]["status"], "scheduled")
        self.assertEqual(rows[0]["home_team_name"], "Home FC")
        self.assertEqual(rows[0]["home_team_abbrev"], "HOM")
        self.assertEqual(rows[0]["away_team_abbrev"], "AWY")
        self.assertNotIn("result", rows[0])
        self.assertNotIn("score", str(rows[0]))
        self.assertNotIn("odds", rows[0])

    def source_fixture(self):
        return {
            "game_id": "scheduled-1",
            "home_team_id": "home-1",
            "away_team_id": "away-1",
            "kickoff_utc": "2027-01-02T15:00:00Z",
        }

    def test_at_time_identity_binding_derives_abbreviations_from_fixture_projection(self):
        projected = project_scheduled_fixture_response(
            self.payload(), as_of_utc=self.AS_OF
        )[0]
        bound = bind_at_time_quote_fixture_identity(self.source_fixture(), projected)
        self.assertEqual(bound["game_id"], "scheduled-1")
        self.assertEqual(bound["expected_home_abbrev"], "HOM")
        self.assertEqual(bound["expected_away_abbrev"], "AWY")
        self.assertEqual(bound["fixture_identity_source"], "OUTCOME_BLIND_LIST_GAMES_PROJECTION")
        self.assertFalse(bound["quote_receipt_eligible_for_evaluation"])
        self.assertEqual(bound["fixture_identity_payload"]["home_team_abbrev"], "HOM")
        self.assertEqual(bound["fixture_identity_payload"]["away_team_abbrev"], "AWY")
        self.assertEqual(len(bound["fixture_identity_sha256"]), 64)

    def test_at_time_identity_binding_rejects_swapped_home_away_team_ids(self):
        projected = project_scheduled_fixture_response(
            self.payload(), as_of_utc=self.AS_OF
        )[0]
        source = self.source_fixture()
        source["home_team_id"], source["away_team_id"] = (
            source["away_team_id"], source["home_team_id"]
        )
        with self.assertRaisesRegex(ValueError, "does not match the outcome-blind fixture projection"):
            bind_at_time_quote_fixture_identity(source, projected)

    def test_at_time_identity_binding_rejects_kickoff_mismatch(self):
        projected = project_scheduled_fixture_response(
            self.payload(), as_of_utc=self.AS_OF
        )[0]
        source = self.source_fixture()
        source["kickoff_utc"] = "2027-01-02T15:01:00Z"
        with self.assertRaisesRegex(ValueError, "does not match the outcome-blind fixture projection"):
            bind_at_time_quote_fixture_identity(source, projected)

    def test_at_time_identity_binding_rejects_missing_projected_abbreviation(self):
        projected = project_scheduled_fixture_response(
            self.payload(), as_of_utc=self.AS_OF
        )[0]
        del projected["home_team_abbrev"]
        with self.assertRaisesRegex(ValueError, "exact outcome-blind identity projection"):
            bind_at_time_quote_fixture_identity(self.source_fixture(), projected)

    def test_zero_completed_summary_is_accepted(self):
        rows = project_scheduled_fixture_response(
            self.payload(summary=self.zero_summary()), as_of_utc=self.AS_OF
        )
        self.assertEqual([row["game_id"] for row in rows], ["scheduled-1"])

    def test_nullable_terminal_next_offset_is_accepted(self):
        payload = self.payload()
        payload["next_offset"] = None
        rows = project_scheduled_fixture_response(payload, as_of_utc=self.AS_OF)
        self.assertEqual([row["game_id"] for row in rows], ["scheduled-1"])

    def test_invalid_next_offset_values_are_rejected(self):
        for value in (True, -1, "1", 1.5):
            payload = self.payload()
            payload["next_offset"] = value
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "next_offset must be"):
                    project_scheduled_fixture_response(payload, as_of_utc=self.AS_OF)

    def test_missing_summary_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing its documented completed-match summary"):
            project_scheduled_fixture_response(
                self.payload(include_summary=False), as_of_utc=self.AS_OF
            )

    def test_summary_scope_must_cover_all_matching_finals(self):
        summary = self.zero_summary()
        summary["scope"] = "this page only"
        with self.assertRaisesRegex(ValueError, "summary scope"):
            project_scheduled_fixture_response(
                self.payload(summary=summary), as_of_utc=self.AS_OF
            )

    def test_missing_summary_metric_is_rejected(self):
        summary = self.zero_summary()
        del summary["away_win"]
        with self.assertRaisesRegex(ValueError, "summary schema mismatch"):
            project_scheduled_fixture_response(
                self.payload(summary=summary), as_of_utc=self.AS_OF
            )

    def test_unknown_game_field_is_rejected(self):
        row = scheduled_provider_row()
        row["home_score_ht"] = None
        with self.assertRaisesRegex(ValueError, "undocumented fields"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )

    def test_missing_team_abbreviation_is_rejected(self):
        row = scheduled_provider_row()
        del row["home"]["abbrev"]
        with self.assertRaisesRegex(ValueError, "abbreviation must be"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )

    def test_missing_or_non_null_documented_null_placeholders_are_rejected(self):
        for field, value in (("neutral_site", True), ("attendance", 1), ("shot_coverage", "full")):
            row = scheduled_provider_row()
            row[field] = value
            with self.subTest(field=field, value=value):
                with self.assertRaisesRegex(ValueError, "documented JSON null placeholder"):
                    project_scheduled_fixture_response(
                        self.payload([row]), as_of_utc=self.AS_OF
                    )
        for field in ("neutral_site", "attendance", "shot_coverage"):
            row = scheduled_provider_row()
            del row[field]
            with self.subTest(missing=field):
                with self.assertRaisesRegex(ValueError, "documented JSON null placeholder"):
                    project_scheduled_fixture_response(
                        self.payload([row]), as_of_utc=self.AS_OF
                    )

    def test_unknown_nested_team_field_is_rejected(self):
        row = scheduled_provider_row()
        row["home"]["score_ht"] = None
        with self.assertRaisesRegex(ValueError, "undocumented fields"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )

    def test_nonzero_completed_summary_is_rejected_before_projection(self):
        summary = self.zero_summary()
        summary["games"] = 1
        summary["home_win"] = 1.0
        with self.assertRaisesRegex(ValueError, "summary exposes completed matches"):
            project_scheduled_fixture_response(
                self.payload(summary=summary), as_of_utc=self.AS_OF
            )

    def test_nonzero_summary_metric_is_rejected_even_with_zero_game_count(self):
        summary = self.zero_summary()
        summary["over_2_5"] = 0.25
        with self.assertRaisesRegex(ValueError, "non-zero outcome metric"):
            project_scheduled_fixture_response(
                self.payload(summary=summary), as_of_utc=self.AS_OF
            )

    def test_unknown_summary_fields_fail_closed(self):
        summary = self.zero_summary()
        summary["recent_results"] = ["H", "D"]
        with self.assertRaisesRegex(ValueError, "unrecognized fields"):
            project_scheduled_fixture_response(
                self.payload(summary=summary), as_of_utc=self.AS_OF
            )

    def test_non_null_result_or_score_is_rejected(self):
        for path in ("result", "home.score", "away.score"):
            row = scheduled_provider_row()
            if path == "result":
                row["result"] = "H"
            elif path == "home.score":
                row["home"]["score"] = 1
            else:
                row["away"]["score"] = 0
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "forbidden outcome field|JSON null placeholder"):
                    project_scheduled_fixture_response(
                        self.payload([row]), as_of_utc=self.AS_OF
                    )

    def test_alternate_outcome_fields_are_rejected(self):
        row = scheduled_provider_row()
        row["home_goals"] = 2
        with self.assertRaisesRegex(ValueError, "forbidden outcome field"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )

    def test_market_fields_are_rejected(self):
        row = scheduled_provider_row()
        row["bookmakers"] = []
        with self.assertRaisesRegex(ValueError, "forbidden market field"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )

    def test_final_rows_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "scheduled rows only"):
            project_scheduled_fixture_response(
                self.payload([scheduled_provider_row(status="final")]),
                as_of_utc=self.AS_OF,
            )

    def test_kickoff_at_or_before_planning_clock_is_rejected(self):
        row = scheduled_provider_row(starts_at="2026-12-24T15:00:00Z")
        with self.assertRaisesRegex(ValueError, "strictly after"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )

    def test_missing_null_placeholder_is_rejected(self):
        row = scheduled_provider_row()
        del row["result"]
        with self.assertRaisesRegex(ValueError, "result must be"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )

    def test_page_count_must_match_rows(self):
        payload = self.payload()
        payload["count"] = 2
        with self.assertRaisesRegex(ValueError, "count must equal"):
            project_scheduled_fixture_response(payload, as_of_utc=self.AS_OF)

    def test_duplicate_game_ids_and_fixture_identity_fail_closed(self):
        row = scheduled_provider_row()
        duplicate_id = scheduled_provider_row()
        with self.assertRaisesRegex(ValueError, "duplicate game IDs"):
            project_scheduled_fixture_response(
                self.payload([row, duplicate_id]), as_of_utc=self.AS_OF
            )
        different_id_same_fixture = scheduled_provider_row(game_id="scheduled-2")
        with self.assertRaisesRegex(ValueError, "duplicate fixture identities"):
            project_scheduled_fixture_response(
                self.payload([row, different_id_same_fixture]), as_of_utc=self.AS_OF
            )

    def test_unexpected_top_level_fields_fail_closed(self):
        payload = self.payload()
        payload["predictions"] = []
        with self.assertRaisesRegex(ValueError, "unexpected top-level fields"):
            project_scheduled_fixture_response(payload, as_of_utc=self.AS_OF)


    def test_page_larger_than_documented_maximum_is_rejected(self):
        rows = [
            scheduled_provider_row(game_id=f"scheduled-{index}")
            for index in range(LIST_GAMES_MAX_PAGE_SIZE + 1)
        ]
        with self.assertRaisesRegex(ValueError, "maximum page size"):
            project_scheduled_fixture_response(
                self.payload(rows), as_of_utc=self.AS_OF
            )

    def test_singular_market_and_price_fields_are_rejected(self):
        for key in ("market", "line", "price", "bookmaker", "win_probability"):
            row = scheduled_provider_row()
            row[key] = "unexpected"
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "forbidden market field"):
                    project_scheduled_fixture_response(
                        self.payload([row]), as_of_utc=self.AS_OF
                    )

    def test_same_team_ids_and_non_numeric_seasons_are_rejected(self):
        row = scheduled_provider_row()
        row["away"]["team_id"] = row["home"]["team_id"]
        with self.assertRaisesRegex(ValueError, "identical home and away"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )
        row = scheduled_provider_row()
        row["season"] = "2026/27"
        with self.assertRaisesRegex(ValueError, "numeric start year"):
            project_scheduled_fixture_response(
                self.payload([row]), as_of_utc=self.AS_OF
            )


    def test_duplicate_fixture_names_with_changed_provider_ids_are_rejected(self):
        first = scheduled_provider_row(game_id="scheduled-a")
        second = scheduled_provider_row(game_id="scheduled-b")
        second["home"]["team_id"] = "new-provider-home-id"
        second["away"]["team_id"] = "new-provider-away-id"
        with self.assertRaisesRegex(ValueError, "duplicate fixture identities"):
            project_scheduled_fixture_response(
                self.payload([first, second]), as_of_utc=self.AS_OF
            )


if __name__ == "__main__":
    unittest.main()
