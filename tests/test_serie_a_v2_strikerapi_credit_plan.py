from datetime import datetime, timezone
import unittest

from serie_a_v2_strikerapi_credit_plan import (
    FREE_MONTHLY_CREDITS,
    FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
    FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
    FROZEN_HISTORY_WINDOW,
    FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
    FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
    GET_GAME_CREDITS,
    LIST_GAMES_CREDITS,
    plan_feature_window_calls,
    project_game_metadata,
    verify_original_feature_window_source,
)

UTC = timezone.utc


def timestamp(day, hour):
    if day <= 30:
        return datetime(2026, 11, day, hour, tzinfo=UTC)
    return datetime(2026, 12, day - 30, hour, tzinfo=UTC)


def game(game_id, day, home, away, *, status="final", hour=12):
    return {
        "game_id": str(game_id),
        "kickoff_utc": timestamp(day, hour).isoformat(),
        "match_date": timestamp(day, hour).date().isoformat(),
        "status": status,
        "stage": "regular season",
        "home_team_id": str(home),
        "away_team_id": str(away),
        "home_team_key": str(home),
        "away_team_key": str(away),
    }


def upcoming(game_id, day, home, away, *, hour=15):
    return game(game_id, day, home, away, status="scheduled", hour=hour)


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
        self.assertIn("shared-ab", fixture["history_game_ids"])
        self.assertEqual(plan["get_game_calls"], 59)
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
                catalog_match_counts_by_season={"2026": 1},
            )

    def test_full_twenty_team_30_match_windows_cost_four_free_periods(self):
        teams = [f"T{i:02d}" for i in range(20)]
        history = []
        # Thirty completed rounds, ten matches per round: each of the 20 teams
        # has exactly 30 prior league matches, giving 300 unique match IDs.
        for round_index in range(30):
            rotated = teams[round_index % 19 :] + teams[: round_index % 19]
            for pair_index in range(10):
                home = rotated[pair_index]
                away = rotated[pair_index + 10]
                history.append(game(
                    f"r{round_index:02d}-m{pair_index:02d}",
                    round_index + 1,
                    home,
                    away,
                ))
        fixtures = [
            upcoming(f"target-{i:02d}", 33, teams[i], teams[i + 10])
            for i in range(10)
        ]
        plan = plan_feature_window_calls(
            history,
            fixtures,
            as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
            catalog_match_counts_by_season={"2026": 160, "2025": 380},
        )
        self.assertEqual(plan["get_game_calls"], 300)
        self.assertEqual(plan["get_game_credits"], 1500)
        self.assertEqual(plan["list_games_pages_by_season"], {"2025": 8, "2026": 4})
        self.assertEqual(plan["list_games_pages"], 12)
        self.assertEqual(plan["list_games_metadata_credits"], 24)
        self.assertEqual(plan["total_credits"], 1524)
        self.assertEqual(plan["months_needed_at_free_allowance"], 4)
        self.assertEqual([batch["detail_calls"] for batch in plan["monthly_batches"]], [95, 100, 100, 5])
        self.assertEqual(plan["monthly_batches"][0]["credits"], 499)

    def test_two_season_metadata_cost_is_included_in_credit_boundary(self):
        def make_plan(shared_count):
            history = []
            # Four target teams have 25 history appearances each. Shared A/B
            # games reduce the unique get_game count by exactly shared_count.
            for i in range(25):
                history.append(game(f"a-{i}", i + 1, "A", f"AX{i}"))
                history.append(game(f"b-{i}", i + 1, f"BX{i}", "B"))
                history.append(game(f"c-{i}", i + 1, "C", f"CX{i}"))
                history.append(game(f"d-{i}", i + 1, f"DX{i}", "D"))
            for i in range(shared_count):
                history.append(game(f"ab-shared-{i}", i + 1, "A", "B"))
            if shared_count:
                remove_ids = (
                    {f"a-{i}" for i in range(shared_count)}
                    | {f"b-{i}" for i in range(shared_count)}
                )
                history = [row for row in history if row["game_id"] not in remove_ids]
            fixtures = [
                upcoming("target-ab", 34, "A", "B"),
                upcoming("target-cd", 34, "C", "D"),
            ]
            return plan_feature_window_calls(
                history,
                fixtures,
                as_of_utc=datetime(2026, 12, 2, 9, tzinfo=UTC),
                catalog_match_counts_by_season={"2026": 160, "2025": 380},
            )

        fit = make_plan(5)
        self.assertEqual(fit["get_game_calls"], 95)
        self.assertEqual(fit["total_credits"], 499)
        self.assertEqual(fit["status"], "WITHIN_ONE_FREE_MONTH")
        over = make_plan(4)
        self.assertEqual(over["get_game_calls"], 96)
        self.assertEqual(over["total_credits"], 504)
        self.assertEqual(over["status"], "REQUIRES_MULTIPLE_FREE_MONTHS")
        near = make_plan(2)
        self.assertEqual(near["get_game_calls"], 98)
        self.assertEqual(near["total_credits"], 514)
        self.assertEqual(near["status"], "REQUIRES_MULTIPLE_FREE_MONTHS")
        higher = make_plan(1)
        self.assertEqual(higher["get_game_calls"], 99)
        self.assertEqual(higher["total_credits"], 519)
        self.assertEqual(higher["status"], "REQUIRES_MULTIPLE_FREE_MONTHS")


if __name__ == "__main__":
    unittest.main()
