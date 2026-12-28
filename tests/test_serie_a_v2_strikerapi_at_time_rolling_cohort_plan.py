from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from math import ceil
import unittest

from serie_a_v2_strikerapi_credit_plan import (
    FREE_MONTHLY_CREDITS,
    GET_GAME_CREDITS,
    GET_GAME_MAX_IDS_PER_REQUEST,
    LIST_GAMES_CREDITS,
    plan_feature_window_calls,
    FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
    FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
    FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
    FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
)
from serie_a_v2_strikerapi_at_time_rolling_cohort_plan import (
    AtTimeRollingCohortPlanError,
    FROZEN_FEATURE_WINDOW,
    MAX_SOURCE_AGE_SECONDS,
    plan_at_time_rolling_cohort_capture_budget,
)

UTC = timezone.utc


def iso(value: datetime) -> str:
    return value.astimezone(UTC).isoformat()


def source_plan(targets, quote_as_of, *, detail_count=60, metadata_pages=3, allowance=500):
    detail_ids = [f"history-{len(targets)}-{i}" for i in range(detail_count)]
    side_keys = [(index, role) for index in range(len(targets)) for role in ("home", "away")]
    assigned = {key: [] for key in side_keys}
    for index, game_id in enumerate(detail_ids):
        assigned[side_keys[index % len(side_keys)]].append(game_id)

    fixture_plans = []
    all_window_ids = set()
    for index, target in enumerate(targets):
        sides = {}
        for role in ("home", "away"):
            ids = assigned[(index, role)]
            venue_ids = ids[:1]
            sides[role] = {
                "team_id": f"{role}-id-{index}",
                "team_key": f"{role}-key-{index}",
                "history_matches_in_frozen_30_window": len(ids),
                "history_shortfall_to_30": max(0, 30 - len(ids)),
                "overall_matches_in_feature_window": len(ids),
                "target_venue_matches_in_frozen_30_window": len(venue_ids),
                "target_venue_matches_in_feature_window": len(venue_ids),
                "target_venue_shortfall_to_5": max(0, 5 - len(venue_ids)),
                "history_window_game_ids": list(ids),
                "overall_feature_game_ids": list(ids),
                "target_venue_feature_game_ids": list(venue_ids),
                "required_game_ids": sorted(set(ids) | set(venue_ids)),
            }
        fixture_window_ids = sorted(
            set(sides["home"]["history_window_game_ids"])
            | set(sides["away"]["history_window_game_ids"])
        )
        fixture_required_ids = sorted(
            set(sides["home"]["required_game_ids"])
            | set(sides["away"]["required_game_ids"])
        )
        all_window_ids.update(fixture_window_ids)
        fixture_plans.append({
            "fixture_id": target["game_id"],
            "kickoff_utc": target["kickoff_utc"],
            "feature_as_of_utc": iso(quote_as_of),
            "home_team_id": sides["home"]["team_id"],
            "away_team_id": sides["away"]["team_id"],
            "home_team_key": sides["home"]["team_key"],
            "away_team_key": sides["away"]["team_key"],
            "history_window_game_ids": fixture_window_ids,
            "history_game_ids": fixture_required_ids,
            "home": sides["home"],
            "away": sides["away"],
            "both_sides_have_full_30_match_window": (
                len(sides["home"]["history_window_game_ids"]) == 30
                and len(sides["away"]["history_window_game_ids"]) == 30
            ),
        })

    metadata_credits = metadata_pages * LIST_GAMES_CREDITS
    detail_credits = detail_count * GET_GAME_CREDITS
    total = detail_credits + metadata_credits
    calls = ceil(detail_count / GET_GAME_MAX_IDS_PER_REQUEST)
    return {
        "schema_version": 2,
        "as_of_utc": iso(quote_as_of),
        "feature_builder_git_blob_sha": FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
        "asof_manifest_git_blob_sha": FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
        "serie_a_runtime_config_git_blob_sha": FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
        "league_runtime_config_git_blob_sha": FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
        "feature_window": dict(FROZEN_FEATURE_WINDOW),
        "fixture_count": len(targets),
        "fixture_plans": fixture_plans,
        "unique_history_window_game_ids": sorted(all_window_ids),
        "unique_history_window_match_count": len(all_window_ids),
        "unique_required_game_ids": detail_ids,
        "get_game_match_count": detail_count,
        "get_game_calls": calls,
        "get_game_max_ids_per_request": GET_GAME_MAX_IDS_PER_REQUEST,
        "get_game_credits": detail_credits,
        "list_games_pages": metadata_pages,
        "list_games_metadata_credits": metadata_credits,
        "total_credits": total,
        "monthly_credit_allowance": allowance,
        "monthly_batches": [{
            "month_index": 1,
            "credits": total,
            "match_count": detail_count,
            "get_game_calls": calls,
            "metadata_credits": metadata_credits,
            "game_ids": detail_ids,
        }],
        "metadata_discovery_included": True,
        "history_catalog_complete": True,
        "provider_calls_performed": False,
        "odds_fields_projected": False,
        "model_contract_changed": False,
        "target_outcomes_read": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
    }

def window(
    index: int,
    source_start: datetime,
    *,
    target_count: int = 10,
    detail_count: int = 60,
    source_age_seconds: int = 3600,
    kickoff_days: int = 8,
    schedule_pages: int = 1,
):
    latest = source_start + timedelta(minutes=30)
    source_end = latest + timedelta(minutes=1)
    source_witness = source_end + timedelta(minutes=1)
    schedule_start = source_witness + timedelta(minutes=1)
    schedule_end = schedule_start + timedelta(minutes=1)
    schedule_witness = schedule_end + timedelta(minutes=1)
    quote_as_of = latest + timedelta(seconds=source_age_seconds)
    if schedule_witness >= quote_as_of:
        raise AssertionError("synthetic schedule witness must precede quote_as_of")
    quote_request_start = quote_as_of + timedelta(minutes=1)
    quote_request_end = quote_request_start + timedelta(minutes=1)
    kickoff = quote_as_of + timedelta(days=kickoff_days)
    targets = [
        {"game_id": f"target-{index}-{i}", "kickoff_utc": iso(kickoff + timedelta(minutes=i))}
        for i in range(target_count)
    ]
    return {
        "window_id": f"window-{index}",
        "source_capture_started_at_utc": iso(source_start),
        "latest_source_capture_at_utc": iso(latest),
        "source_capture_completed_at_utc": iso(source_end),
        "source_witness_created_at_utc": iso(source_witness),
        "schedule_discovery_started_at_utc": iso(schedule_start),
        "schedule_discovery_completed_at_utc": iso(schedule_end),
        "schedule_witness_created_at_utc": iso(schedule_witness),
        "quote_as_of_utc": iso(quote_as_of),
        "quote_request_started_at_utc": iso(quote_request_start),
        "quote_request_completed_at_utc": iso(quote_request_end),
        "target_fixtures": targets,
        "source_plan": source_plan(targets, quote_as_of, detail_count=detail_count),
        "schedule_discovery_pages": schedule_pages,
        "target_outcomes_read": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
    }


class AtTimeRollingCohortPlanTests(unittest.TestCase):
    def test_30_event_partial_history_scenario_recharges_source_per_window_and_aggregates_utc_month_estimates(self):
        # Three synthetic prior matches per side: this 1,074-credit case is not a full 30-match history budget.
        windows = [
            window(1, datetime(2026, 12, 1, 8, tzinfo=UTC)),
            window(2, datetime(2027, 1, 1, 8, tzinfo=UTC)),
            window(3, datetime(2027, 2, 1, 8, tzinfo=UTC)),
        ]
        plan = plan_at_time_rolling_cohort_capture_budget(windows)
        self.assertEqual(plan["cohort_primary_event_count"], 30)
        self.assertEqual(plan["planned_quote_receipt_count"], 30)
        self.assertEqual(plan["window_count"], 3)
        self.assertEqual(plan["quote_endpoint"], "POST /v1/get_line_at_time")
        self.assertEqual(plan["quote_credits_per_call"], 5)
        self.assertEqual(plan["total_source_credits"], 918)
        self.assertEqual(plan["total_schedule_discovery_credits"], 6)
        self.assertEqual(plan["total_quote_credits"], 150)
        self.assertEqual(plan["total_credits"], 1074)
        self.assertEqual(
            [row["total_credits"] for row in plan["utc_calendar_month_usage_estimate"]],
            [358, 358, 358],
        )
        self.assertEqual(plan["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertEqual(plan["utc_calendar_month_estimate_status"], "ALL_BUCKETS_AT_OR_BELOW_500")
        self.assertEqual(plan["credit_period_basis"], "UTC_CALENDAR_MONTH_ESTIMATE_ONLY_NOT_ACCOUNT_ANNIVERSARY_PERIODS")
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
        self.assertEqual(
            plan["free_allowance_feasibility"],
            "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
        )
        self.assertTrue(
            all(not row["provider_credit_period_verified"] for row in plan["utc_calendar_month_usage_estimate"])
        )
        self.assertFalse(plan["cross_window_source_cache_assumed"])
        self.assertTrue(plan["source_recapture_required_per_window"])
        self.assertFalse(plan["provider_calls_performed"])
        self.assertFalse(plan["provider_calls_authorized"])
        self.assertFalse(plan["source_before_quote_runtime_verified"])
        self.assertFalse(plan["source_freshness_verified"])
        self.assertFalse(plan["source_archive_sha256_verified"])
        self.assertFalse(plan["schedule_server_time_witness_verified"])
        self.assertFalse(plan["target_outcomes_read"])
        self.assertFalse(plan["model_inference_performed"])
        self.assertFalse(plan["market_anchor_available"])
        self.assertFalse(plan["quote_receipt_eligible_for_evaluation"])
        self.assertFalse(plan["prospective_evaluation_gate_open"])
        self.assertEqual(plan["active_lambda"], 0.0)
        self.assertEqual(plan["shadow_lambda"], 1.0)

    def test_24_hour_source_freshness_boundary_is_inclusive(self):
        start = datetime(2026, 12, 1, 8, tzinfo=UTC)
        exact = window(1, start, source_age_seconds=MAX_SOURCE_AGE_SECONDS)
        plan = plan_at_time_rolling_cohort_capture_budget([exact], required_target_events=10)
        self.assertEqual(
            plan["windows"][0]["source_age_seconds_at_quote_as_of"],
            MAX_SOURCE_AGE_SECONDS,
        )
        self.assertTrue(plan["source_freshness_planned"])
        self.assertFalse(plan["source_freshness_verified"])

    def test_source_one_second_older_than_24_hours_fails_closed(self):
        stale = window(
            1,
            datetime(2026, 12, 1, 8, tzinfo=UTC),
            source_age_seconds=MAX_SOURCE_AGE_SECONDS + 1,
        )
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "24-hour freshness"):
            plan_at_time_rolling_cohort_capture_budget([stale])

    def test_source_schedule_and_quote_witness_order_is_mandatory(self):
        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["schedule_witness_created_at_utc"] = bad["quote_as_of_utc"]
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "schedule server witness"):
            plan_at_time_rolling_cohort_capture_budget([bad])

        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["schedule_discovery_started_at_utc"] = bad["source_witness_created_at_utc"]
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "source witness"):
            plan_at_time_rolling_cohort_capture_budget([bad])

    def test_quote_request_must_follow_asof_and_finish_before_every_kickoff(self):
        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["quote_request_started_at_utc"] = (
            datetime.fromisoformat(bad["quote_as_of_utc"].replace("Z", "+00:00"))
            - timedelta(seconds=1)
        ).isoformat()
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "at/after"):
            plan_at_time_rolling_cohort_capture_budget([bad])

        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        kickoff = datetime.fromisoformat(bad["target_fixtures"][0]["kickoff_utc"].replace("Z", "+00:00"))
        bad["quote_request_completed_at_utc"] = iso(kickoff)
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "precede every kickoff"):
            plan_at_time_rolling_cohort_capture_budget([bad])

    def test_at_time_archive_window_is_not_mislimited_to_get_odds_96_hours(self):
        planned = window(
            1,
            datetime(2026, 12, 1, 8, tzinfo=UTC),
            kickoff_days=8,
        )
        plan = plan_at_time_rolling_cohort_capture_budget([planned], required_target_events=10)
        self.assertFalse(plan["provider_96h_limit_applied"])
        self.assertEqual(plan["windows"][0]["quote_endpoint"], "POST /v1/get_line_at_time")

    def test_source_and_quote_credits_are_grouped_by_utc_calendar_month_estimate_only(self):
        source_start = datetime(2026, 12, 31, 22, 0, tzinfo=UTC)
        latest = source_start + timedelta(minutes=30)
        source_end = latest + timedelta(minutes=1)
        source_witness = source_end + timedelta(minutes=1)
        schedule_start = datetime(2027, 1, 1, 0, 1, tzinfo=UTC)
        schedule_end = schedule_start + timedelta(minutes=1)
        schedule_witness = schedule_end + timedelta(minutes=1)
        quote_as_of = schedule_witness + timedelta(minutes=1)
        quote_start = quote_as_of + timedelta(minutes=1)
        quote_end = quote_start + timedelta(minutes=1)
        kickoff = quote_as_of + timedelta(days=8)
        targets = [{"game_id": f"target-x-{i}", "kickoff_utc": iso(kickoff)} for i in range(30)]
        row = {
            "window_id": "month-boundary",
            "target_outcomes_read": False,
            "model_inference_performed": False,
            "market_anchor_available": False,
            "source_capture_started_at_utc": iso(source_start),
            "latest_source_capture_at_utc": iso(latest),
            "source_capture_completed_at_utc": iso(source_end),
            "source_witness_created_at_utc": iso(source_witness),
            "schedule_discovery_started_at_utc": iso(schedule_start),
            "schedule_discovery_completed_at_utc": iso(schedule_end),
            "schedule_witness_created_at_utc": iso(schedule_witness),
            "quote_as_of_utc": iso(quote_as_of),
            "quote_request_started_at_utc": iso(quote_start),
            "quote_request_completed_at_utc": iso(quote_end),
            "target_fixtures": targets,
            "source_plan": source_plan(targets, quote_as_of, detail_count=60),
            "schedule_discovery_pages": 1,
        }
        plan = plan_at_time_rolling_cohort_capture_budget([row])
        self.assertEqual(
            [(x["utc_calendar_month_estimate"], x["total_credits"]) for x in plan["utc_calendar_month_usage_estimate"]],
            [("2026-12", 306), ("2027-01", 152)],
        )
        self.assertEqual(plan["total_credits"], 458)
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

    def test_two_windows_in_one_utc_month_estimate_report_overage_without_claiming_provider_period(self):
        first = window(
            1,
            datetime(2026, 12, 1, 8, tzinfo=UTC),
            target_count=15,
            detail_count=80,
        )
        second = window(
            2,
            datetime(2026, 12, 1, 12, tzinfo=UTC),
            target_count=15,
            detail_count=80,
        )
        plan = plan_at_time_rolling_cohort_capture_budget([first, second])
        self.assertEqual(plan["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertEqual(plan["utc_calendar_month_estimate_status"], "EXCEEDS_500")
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
        self.assertEqual(plan["utc_calendar_month_usage_estimate"][0]["total_credits"], 966)
        self.assertEqual(plan["utc_calendar_month_usage_estimate"][0]["overage_credits_under_500_utc_month_estimate"], 466)
        self.assertTrue(plan["provider_quota_preflight_required"])
        self.assertFalse(plan["provider_calls_authorized"])

    def test_each_window_must_recapture_after_previous_quote_window(self):
        first = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        second = window(2, datetime(2026, 12, 1, 9, tzinfo=UTC))
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "recapture source"):
            plan_at_time_rolling_cohort_capture_budget([first, second])

    def test_target_ids_must_be_unique_and_cohort_must_have_exactly_30(self):
        first = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC), target_count=15)
        second = window(2, datetime(2026, 12, 1, 12, tzinfo=UTC), target_count=15)
        second["target_fixtures"][0]["game_id"] = first["target_fixtures"][0]["game_id"]
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "unique across"):
            plan_at_time_rolling_cohort_capture_budget([first, second])

        short = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC), target_count=29)
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "exactly 30"):
            plan_at_time_rolling_cohort_capture_budget([short])

    def test_source_plan_must_bind_exact_target_fixture_ids_kickoffs_and_asof(self):
        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["source_plan"]["fixture_plans"][0]["kickoff_utc"] = "2026-12-30T00:00:00Z"
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "IDs/kickoffs"):
            plan_at_time_rolling_cohort_capture_budget([bad])

        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["source_plan"]["fixture_plans"][0]["feature_as_of_utc"] = "2026-12-01T00:00:00Z"
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "feature as-of"):
            plan_at_time_rolling_cohort_capture_budget([bad])

    def test_historical_detail_ids_cannot_include_primary_target_fixtures(self):
        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["source_plan"]["unique_required_game_ids"][0] = bad["target_fixtures"][0]["game_id"]
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "target fixture IDs"):
            plan_at_time_rolling_cohort_capture_budget([bad])

    def test_source_plan_must_remain_pinned_to_original_v2(self):
        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["source_plan"]["feature_builder_git_blob_sha"] = "0" * 40
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "not pinned"):
            plan_at_time_rolling_cohort_capture_budget([bad])

        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["source_plan"]["feature_window"]["target_venue_mean_window"] = 10
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "feature window differs"):
            plan_at_time_rolling_cohort_capture_budget([bad])

    def test_source_catalog_and_single_month_detail_batch_are_required(self):
        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["source_plan"]["history_catalog_complete"] = False
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "history_catalog_complete"):
            plan_at_time_rolling_cohort_capture_budget([bad])

        bad = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        bad["source_plan"]["monthly_batches"].append(dict(bad["source_plan"]["monthly_batches"][0]))
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "one complete source batch"):
            plan_at_time_rolling_cohort_capture_budget([bad])

    def test_explicit_false_safety_attestations_are_required_at_window_and_source_plan_levels(self):
        safety_fields = ("target_outcomes_read", "model_inference_performed", "market_anchor_available")

        for field in safety_fields:
            missing_window_flag = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
            del missing_window_flag[field]
            with self.subTest(scope="window", field=field, value="missing"):
                with self.assertRaisesRegex(AtTimeRollingCohortPlanError, f"{field}=false is required"):
                    plan_at_time_rolling_cohort_capture_budget([missing_window_flag])

            non_boolean_window_flag = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
            non_boolean_window_flag[field] = 0
            with self.subTest(scope="window", field=field, value=0):
                with self.assertRaisesRegex(AtTimeRollingCohortPlanError, f"{field}=false is required"):
                    plan_at_time_rolling_cohort_capture_budget([non_boolean_window_flag])

            missing_source_flag = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
            del missing_source_flag["source_plan"][field]
            with self.subTest(scope="source_plan", field=field, value="missing"):
                with self.assertRaisesRegex(AtTimeRollingCohortPlanError, f"{field}=false is required"):
                    plan_at_time_rolling_cohort_capture_budget([missing_source_flag])

            non_boolean_source_flag = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
            non_boolean_source_flag["source_plan"][field] = 0
            with self.subTest(scope="source_plan", field=field, value=0):
                with self.assertRaisesRegex(AtTimeRollingCohortPlanError, f"{field}=false is required"):
                    plan_at_time_rolling_cohort_capture_budget([non_boolean_source_flag])

    def test_no_paid_credit_allowance_or_outcome_reads_are_permitted(self):
        planned = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "cannot exceed"):
            plan_at_time_rolling_cohort_capture_budget([planned], monthly_credit_allowance=501)

        planned = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        planned["target_outcomes_read"] = True
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "target_outcomes_read"):
            plan_at_time_rolling_cohort_capture_budget([planned])

        planned = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        planned["source_plan"]["provider_calls_performed"] = True
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "provider_calls_performed"):
            plan_at_time_rolling_cohort_capture_budget([planned])


    def test_accepts_exact_source_plan_from_original_feature_window_planner(self):
        planned_window = window(1, datetime(2027, 1, 1, 8, tzinfo=UTC))
        quote_as_of = datetime.fromisoformat(
            planned_window["quote_as_of_utc"].replace("Z", "+00:00")
        )
        teams = [f"team-{index:02d}" for index in range(20)]
        edges = [(index, (index + 1) % 20) for index in range(20)]
        edges.extend((index, index + 10) for index in range(10))
        history = []
        for index, (home_index, away_index) in enumerate(edges):
            match_day = date(2025, 1, 1) + timedelta(days=index)
            kickoff = datetime.combine(match_day, datetime.min.time(), tzinfo=UTC) + timedelta(hours=12)
            history.append({
                "game_id": f"history-real-plan-{index:02d}",
                "season": "2025",
                "kickoff_utc": iso(kickoff),
                "match_date": match_day.isoformat(),
                "status": "final",
                "stage": "league",
                "home_team_id": teams[home_index],
                "away_team_id": teams[away_index],
                "home_team_key": teams[home_index],
                "away_team_key": teams[away_index],
            })

        targets = []
        for index in range(10):
            kickoff = quote_as_of + timedelta(days=8, minutes=index)
            targets.append({
                "game_id": f"target-1-{index}",
                "season": "2026",
                "kickoff_utc": iso(kickoff),
                "match_date": kickoff.date().isoformat(),
                "status": "scheduled",
                "stage": "league",
                "home_team_id": teams[index],
                "away_team_id": teams[index + 10],
                "home_team_key": teams[index],
                "away_team_key": teams[index + 10],
                "feature_as_of_utc": iso(quote_as_of),
            })

        actual_source_plan = plan_feature_window_calls(
            history,
            targets,
            as_of_utc=quote_as_of,
            catalog_match_counts_by_season={"2025": 30, "2026": 0},
            catalog_query_scope={"league": "seriea", "stage": "league", "status": "final"},
        )
        planned_window["target_fixtures"] = [
            {"game_id": row["game_id"], "kickoff_utc": row["kickoff_utc"]}
            for row in targets
        ]
        planned_window["source_plan"] = actual_source_plan

        result = plan_at_time_rolling_cohort_capture_budget(
            [planned_window],
            required_target_events=10,
        )
        self.assertEqual(actual_source_plan["feature_window"], FROZEN_FEATURE_WINDOW)
        self.assertEqual(actual_source_plan["get_game_match_count"], 30)
        self.assertEqual(result["total_source_credits"], actual_source_plan["total_credits"])
        self.assertEqual(result["total_source_credits"], 152)
        self.assertEqual(result["total_credits"], 204)
        self.assertFalse(actual_source_plan["target_outcomes_read"])
        self.assertFalse(actual_source_plan["model_inference_performed"])
        self.assertFalse(actual_source_plan["market_anchor_available"])

    def test_rejects_underreported_detail_ids_when_fixture_plans_require_them(self):
        planned = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        source = planned["source_plan"]
        source["unique_required_game_ids"].pop()
        new_count = len(source["unique_required_game_ids"])
        new_calls = ceil(new_count / GET_GAME_MAX_IDS_PER_REQUEST)
        source["get_game_match_count"] = new_count
        source["get_game_calls"] = new_calls
        source["get_game_credits"] = new_count * GET_GAME_CREDITS
        source["total_credits"] = source["get_game_credits"] + source["list_games_metadata_credits"]
        batch = source["monthly_batches"][0]
        batch["credits"] = source["total_credits"]
        batch["match_count"] = new_count
        batch["get_game_calls"] = new_calls
        batch["game_ids"] = list(source["unique_required_game_ids"])
        with self.assertRaisesRegex(
            AtTimeRollingCohortPlanError,
            "top-level required IDs do not equal the per-fixture feature-ID union",
        ):
            plan_at_time_rolling_cohort_capture_budget([planned], required_target_events=10)

    def test_rejects_missing_per_side_feature_window_identity(self):
        planned = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        del planned["source_plan"]["fixture_plans"][0]["home"]
        with self.assertRaisesRegex(AtTimeRollingCohortPlanError, "home side feature plan is missing"):
            plan_at_time_rolling_cohort_capture_budget([planned], required_target_events=10)


    def test_full_30_match_history_cohort_uses_four_utc_month_estimates_not_verified_free_periods(self):
        teams = [f"T{index:02d}" for index in range(20)]
        history = []
        for round_index in range(30):
            rotated = teams[round_index % 20:] + teams[:round_index % 20]
            if round_index < 14:
                season = "2025"
                match_day = date(2025, 8, 1) + timedelta(days=round_index * 7)
            else:
                season = "2026"
                match_day = date(2026, 7, 1) + timedelta(days=(round_index - 14) * 7)
            for pair_index in range(10):
                home = rotated[pair_index]
                away = rotated[pair_index + 10]
                kickoff = datetime.combine(match_day, datetime.min.time(), tzinfo=UTC) + timedelta(hours=12)
                history.append({
                    "game_id": f"full-history-r{round_index:02d}-m{pair_index:02d}",
                    "season": season,
                    "kickoff_utc": iso(kickoff),
                    "match_date": match_day.isoformat(),
                    "status": "final",
                    "stage": "league",
                    "home_team_id": home,
                    "away_team_id": away,
                    "home_team_key": home,
                    "away_team_key": away,
                })

        observed_by_season = {}
        for row in history:
            observed_by_season[row["season"]] = observed_by_season.get(row["season"], 0) + 1
        for season, expected_count in {"2025": 380, "2026": 160}.items():
            missing = expected_count - observed_by_season.get(season, 0)
            base_day = date(2025, 8, 1) if season == "2025" else date(2026, 7, 1)
            for index in range(missing):
                match_day = base_day + timedelta(days=index // 10)
                kickoff = datetime.combine(match_day, datetime.min.time(), tzinfo=UTC) + timedelta(hours=12)
                history.append({
                    "game_id": f"catalog-{season}-{index:03d}",
                    "season": season,
                    "kickoff_utc": iso(kickoff),
                    "match_date": match_day.isoformat(),
                    "status": "final",
                    "stage": "league",
                    "home_team_id": f"CAT-{season}-HOME-{index:03d}",
                    "away_team_id": f"CAT-{season}-AWAY-{index:03d}",
                    "home_team_key": f"CAT-{season}-HOME-{index:03d}",
                    "away_team_key": f"CAT-{season}-AWAY-{index:03d}",
                })

        source_starts = [
            datetime(2026, 12, 1, 8, tzinfo=UTC),
            datetime(2027, 1, 1, 8, tzinfo=UTC),
            datetime(2027, 2, 1, 8, tzinfo=UTC),
            datetime(2027, 3, 1, 8, tzinfo=UTC),
        ]
        target_counts = [8, 8, 8, 6]
        windows = []
        for window_index, (source_start, target_count) in enumerate(
            zip(source_starts, target_counts),
            start=1,
        ):
            planned = window(
                window_index,
                source_start,
                target_count=target_count,
            )
            quote_as_of = datetime.fromisoformat(
                planned["quote_as_of_utc"].replace("Z", "+00:00")
            )
            targets = []
            for index in range(target_count):
                kickoff = quote_as_of + timedelta(days=8, minutes=index)
                home = teams[index]
                away = teams[index + 10]
                targets.append({
                    "game_id": f"full-cohort-{window_index}-{index}",
                    "season": "2026",
                    "kickoff_utc": iso(kickoff),
                    "match_date": kickoff.date().isoformat(),
                    "status": "scheduled",
                    "stage": "league",
                    "home_team_id": home,
                    "away_team_id": away,
                    "home_team_key": home,
                    "away_team_key": away,
                    "feature_as_of_utc": iso(quote_as_of),
                })
            actual_source_plan = plan_feature_window_calls(
                history,
                targets,
                as_of_utc=quote_as_of,
                catalog_match_counts_by_season={"2025": 380, "2026": 160},
                catalog_query_scope={"league": "seriea", "stage": "league", "status": "final"},
            )
            planned["target_fixtures"] = [
                {"game_id": row["game_id"], "kickoff_utc": row["kickoff_utc"]}
                for row in targets
            ]
            planned["source_plan"] = actual_source_plan
            windows.append(planned)

        result = plan_at_time_rolling_cohort_capture_budget(windows)
        self.assertEqual(result["cohort_primary_event_count"], 30)
        self.assertEqual(result["window_count"], 4)
        self.assertEqual(
            [row["target_event_count"] for row in result["windows"]],
            [8, 8, 8, 6],
        )
        self.assertEqual(
            [row["source_credits"] for row in result["windows"]],
            [456, 456, 456, 356],
        )
        self.assertEqual(result["total_source_credits"], 1724)
        self.assertEqual(result["total_schedule_discovery_credits"], 8)
        self.assertEqual(result["total_quote_credits"], 150)
        self.assertEqual(result["total_credits"], 1882)
        self.assertEqual(result["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertEqual(result["utc_calendar_month_estimate_status"], "ALL_BUCKETS_AT_OR_BELOW_500")
        self.assertEqual(result["credit_period_basis"], "UTC_CALENDAR_MONTH_ESTIMATE_ONLY_NOT_ACCOUNT_ANNIVERSARY_PERIODS")
        self.assertFalse(result["provider_credit_cycle_boundaries_verified"])
        self.assertTrue(result["provider_credit_cycle_rule_verified"])
        self.assertEqual(result["provider_credit_cycle_rule"], "MONTHLY_SIGNUP_ANNIVERSARY_TOP_UP_WITHIN_APPROX_3_DAYS")
        self.assertEqual(result["provider_credit_reset_delay_days_approx"], 3)
        self.assertEqual(result["provider_credit_top_up_rule"], "TOTAL_BALANCE_TOPPED_UP_TO_500_ONLY_IF_BELOW_500")
        self.assertTrue(result["provider_free_credit_requires_verified_email"])
        self.assertTrue(result["provider_free_credit_requires_no_active_or_past_due_paid_subscription"])
        self.assertTrue(result["provider_top_up_counts_plan_and_wallet_balance"])
        self.assertFalse(result["provider_free_credit_eligibility_verified"])
        self.assertFalse(result["account_signup_anniversary_verified"])
        self.assertEqual(
            [row["total_credits"] for row in result["utc_calendar_month_usage_estimate"]],
            [498, 498, 498, 388],
        )
        self.assertTrue(all(row["within_500_utc_calendar_month_estimate"] for row in result["utc_calendar_month_usage_estimate"]))
        self.assertTrue(all(not row["provider_credit_period_verified"] for row in result["utc_calendar_month_usage_estimate"]))
        self.assertFalse(result["provider_calls_performed"])
        self.assertFalse(result["provider_calls_authorized"])
        self.assertFalse(result["source_before_quote_runtime_verified"])
        self.assertFalse(result["source_archive_sha256_verified"])
        self.assertFalse(result["target_outcomes_read"])
        self.assertFalse(result["model_inference_performed"])
        self.assertFalse(result["market_anchor_available"])
        self.assertFalse(result["prospective_evaluation_gate_open"])



    def test_utc_calendar_month_buckets_never_prove_provider_credit_period_or_balance(self):
        planned = window(1, datetime(2026, 12, 1, 8, tzinfo=UTC))
        result = plan_at_time_rolling_cohort_capture_budget([planned], required_target_events=10)
        self.assertEqual(result["status"], "CREDIT_CYCLE_UNVERIFIED")
        self.assertEqual(result["credit_period_basis"], "UTC_CALENDAR_MONTH_ESTIMATE_ONLY_NOT_ACCOUNT_ANNIVERSARY_PERIODS")
        self.assertFalse(result["provider_credit_cycle_boundaries_verified"])
        self.assertTrue(result["provider_credit_cycle_rule_verified"])
        self.assertEqual(result["provider_credit_cycle_rule"], "MONTHLY_SIGNUP_ANNIVERSARY_TOP_UP_WITHIN_APPROX_3_DAYS")
        self.assertEqual(result["provider_credit_reset_delay_days_approx"], 3)
        self.assertEqual(result["provider_credit_top_up_rule"], "TOTAL_BALANCE_TOPPED_UP_TO_500_ONLY_IF_BELOW_500")
        self.assertTrue(result["provider_free_credit_requires_verified_email"])
        self.assertTrue(result["provider_free_credit_requires_no_active_or_past_due_paid_subscription"])
        self.assertTrue(result["provider_top_up_counts_plan_and_wallet_balance"])
        self.assertFalse(result["provider_free_credit_eligibility_verified"])
        self.assertFalse(result["account_signup_anniversary_verified"])
        self.assertFalse(result["actual_remaining_credit_balance_verified"])
        self.assertFalse(result["prior_account_usage_included"])
        self.assertEqual(
            result["free_allowance_feasibility"],
            "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
        )
        self.assertTrue(
            all(row["provider_credit_period_verified"] is False
                for row in result["utc_calendar_month_usage_estimate"])
        )

if __name__ == "__main__":
    unittest.main()
