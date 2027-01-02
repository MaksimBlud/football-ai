from __future__ import annotations

import unittest
from datetime import date

from serie_a_v2_strikerapi_rolling_cohort_credit_plan import (
    CohortPlanError,
    GET_LINE_AT_TIME_CREDITS,
    FROZEN_SOURCE_BLOBS,
    MAX_SOURCE_AGE_SECONDS,
    plan_rolling_cohort_credit_budget,
)


def ids(prefix, n):
    return [f"{prefix}-{i:02d}" for i in range(n)]


def source_plan(details=40, metadata=0, *, batches=None, fixtures=None, quote_time=None):
    if batches is None:
        game_ids = [f"source-{i:03d}" for i in range(details)]
        batches = [{
            "month_index": 1, "credits": details * 5 + metadata,
            "detail_matches": details, "metadata_credits": metadata,
            "game_ids": game_ids,
        }]
    all_ids = [x for batch in batches for x in batch["game_ids"]]
    return {
        "metadata_discovery_included": True, "history_catalog_complete": True,
        "provider_calls_performed": False, "odds_fields_projected": False,
        "model_contract_changed": False, **FROZEN_SOURCE_BLOBS,
        "feature_window": {
            "frozen_team_history_max_matches": 30,
            "overall_mean_windows": [5, 10],
            "target_venue_mean_window": 5,
        },
        "get_game_match_count": len(all_ids),
        "get_game_credits": len(all_ids) * 5,
        "list_games_metadata_credits": sum(x["metadata_credits"] for x in batches),
        "total_credits": sum(x["credits"] for x in batches),
        "unique_required_game_ids": all_ids, "monthly_batches": batches,
        "fixture_count": len(fixtures or []),
        "fixture_plans": [
            {"fixture_id": x["game_id"], "kickoff_utc": x["kickoff_utc"],
             "feature_as_of_utc": quote_time}
            for x in (fixtures or [])
        ],
    }


def quote_plan(target_fixtures, quote_time):
    requests = []
    target_dates = [x["kickoff_utc"][:10] for x in target_fixtures]
    for fixture in target_fixtures:
        game_id = fixture["game_id"]
        requests.append({
            "request_mode": "single_game",
            "date": fixture["kickoff_utc"][:10],
            "target_game_ids": [game_id],
            "provider_match_count": None,
            "day_count": 0,
            "credits": 5,
            "request_body": {"game_id": game_id, "league": "seriea"},
        })
    same_day_count = sum(day == quote_time[:10] for day in target_dates)
    return {
        "endpoint": "POST /v1/get_odds",
        "request_started_at_utc": quote_time,
        "request_utc_date": quote_time[:10],
        "target_quote_count": len(target_fixtures),
        "target_quote_days": len(set(target_dates)),
        "same_day_target_count": same_day_count,
        "future_target_count": len(target_fixtures) - same_day_count,
        "single_game_calls": len(requests),
        "date_batch_calls": 0,
        "date_batch_days": 0,
        "quote_http_calls": len(requests),
        "quote_credits": len(target_fixtures) * 5,
        "scheduled_match_counts_supplied": False,
        "schedule_counts_attested": False,
        "target_fixture_schedule_independently_verified": False,
        "quote_requests": requests,
        "provider_calls_performed": False,
        "target_outcomes_read": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
    }


def window(i, month, start, complete, quote, target_ids, kickoff, source=None, pages=0):
    fixtures = [{"game_id": x, "kickoff_utc": kickoff} for x in target_ids]
    source_value = source or source_plan(fixtures=fixtures, quote_time=quote)
    if source is not None:
        source_value = dict(source)
        source_value["fixture_count"] = len(fixtures)
        source_value["fixture_plans"] = [
            {"fixture_id": x["game_id"], "kickoff_utc": x["kickoff_utc"],
             "feature_as_of_utc": quote}
            for x in fixtures
        ]
    return {
        "window_id": f"w{i}", "source_start_month_utc": month,
        "source_capture_started_at_utc": start, "source_capture_completed_at_utc": complete,
        "latest_source_capture_at_utc": complete,
        "quote_capture_started_at_utc": quote, "target_fixtures": fixtures,
        "source_plan": source_value, "quote_plan": quote_plan(fixtures, quote),
        "schedule_discovery_pages": pages, "schedule_discovery_completed_at_utc": start,
    }


def line_at_time_quote_plan(target_fixtures, quote_time):
    requests = []
    target_dates = [fixture["kickoff_utc"][:10] for fixture in target_fixtures]
    for fixture in target_fixtures:
        game_id = fixture["game_id"]
        requests.append({
            "request_mode": "single_game",
            "date": fixture["kickoff_utc"][:10],
            "target_game_ids": [game_id],
            "provider_match_count": None,
            "day_count": 0,
            "credits": GET_LINE_AT_TIME_CREDITS,
            "request_body": {
                "game_id": game_id,
                "market": "moneyline",
                "at": quote_time,
                "league": "seriea",
            },
        })
    same_day_count = sum(day == quote_time[:10] for day in target_dates)
    return {
        "endpoint": "POST /v1/get_line_at_time",
        "request_started_at_utc": quote_time,
        "request_utc_date": quote_time[:10],
        "target_quote_count": len(target_fixtures),
        "target_quote_days": len(set(target_dates)),
        "same_day_target_count": same_day_count,
        "future_target_count": len(target_fixtures) - same_day_count,
        "single_game_calls": len(requests),
        "date_batch_calls": 0,
        "date_batch_days": 0,
        "quote_http_calls": len(requests),
        "quote_credits": len(target_fixtures) * GET_LINE_AT_TIME_CREDITS,
        "quote_requests": requests,
        "provider_calls_performed": False,
        "target_outcomes_read": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
        "actual_book_capture_times_verified": False,
        "source_before_actual_book_capture_verified": False,
        "quote_capture_attestation_required": True,
    }


def line_at_time_window(i, month, start, complete, quote, target_ids, kickoff, source=None, pages=0):
    result = window(i, month, start, complete, quote, target_ids, kickoff, source, pages)
    result["quote_plan"] = line_at_time_quote_plan(result["target_fixtures"], quote)
    return result


class RollingCohortCreditPlanTests(unittest.TestCase):
    def test_30_event_calendar_month_buckets_are_scenario_only_without_cross_window_cache(self):
        windows = [
            window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-02T08:00:00Z",
                   "2026-12-02T09:00:00Z", ids("a", 10), "2026-12-03T18:00:00Z",
                   source_plan(40), pages=2),
            window(2, "2027-01", "2027-01-05T08:00:00Z", "2027-01-05T09:00:00Z",
                   "2027-01-05T10:00:00Z", ids("b", 10), "2027-01-06T18:00:00Z",
                   source_plan(50), pages=1),
            window(3, "2027-02", "2027-02-01T08:00:00Z", "2027-02-02T08:00:00Z",
                   "2027-02-02T09:00:00Z", ids("c", 10), "2027-02-03T18:00:00Z",
                   source_plan(30), pages=1),
        ]
        plan = plan_rolling_cohort_credit_budget(windows)
        self.assertEqual(plan["cohort_primary_event_count"], 30)
        self.assertEqual([x["month_utc"] for x in plan["calendar_month_scenario"]], ["2026-12", "2027-01", "2027-02"])
        self.assertEqual([x["total_credits"] for x in plan["calendar_month_scenario"]], [254, 302, 202])
        self.assertEqual(plan["status"], "SCENARIO_ONLY_ACCOUNT_PERIOD_UNVERIFIED")
        self.assertEqual(plan["credit_period_basis"], "UTC_CALENDAR_MONTH_SCENARIO_ONLY")
        self.assertEqual(plan["provider_free_top_up_basis"], "CONDITIONAL_SIGNUP_ANNIVERSARY_TOP_UP_TO_500")
        self.assertEqual(plan["provider_credit_feasibility"], "UNVERIFIED")
        self.assertFalse(plan["provider_credit_periods_verified"])
        self.assertFalse(plan["account_signup_anniversary_verified"])
        self.assertTrue(plan["calendar_month_scenario_within_500_credit_ceiling"])
        self.assertFalse(plan["cross_window_source_cache_assumed"])
        self.assertFalse(plan["target_outcomes_read"])
        self.assertFalse(plan["model_inference_performed"])
        self.assertFalse(plan["market_anchor_available"])
        self.assertEqual(plan["active_lambda"], 0)
        self.assertEqual(plan["shadow_lambda"], 1)
        self.assertFalse(plan["server_time_witness_verified"])
        self.assertFalse(plan["prior_account_usage_included"])
        self.assertFalse(plan["actual_remaining_credit_balance_verified"])
        self.assertTrue(plan["provider_quota_preflight_required"])
        self.assertFalse(plan["provider_calls_authorized"])
        self.assertTrue(plan["calendar_month_scenario"][0]["remaining_credits_is_nominal_only"])

    def test_repeated_history_is_conservatively_charged_again_in_each_window(self):
        source = source_plan(40)
        windows = [
            window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 15), "2026-12-02T18:00:00Z", source),
            window(2, "2026-12", "2026-12-03T08:00:00Z", "2026-12-03T09:00:00Z",
                   "2026-12-03T10:00:00Z", ids("b", 15), "2026-12-04T18:00:00Z", source),
        ]
        plan = plan_rolling_cohort_credit_budget(windows)
        self.assertEqual(plan["total_source_credits"], 400)
        self.assertEqual(plan["calendar_month_scenario"][0]["source_credits"], 400)

    def test_monthly_allowance_cannot_be_raised_above_free_plan(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        with self.assertRaisesRegex(CohortPlanError, "only a scenario ceiling and cannot exceed 500 credits"):
            plan_rolling_cohort_credit_budget([w], monthly_credit_allowance=501)

    def test_calendar_month_scenario_overage_is_reported_without_claiming_provider_period(self):
        windows = [
            window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 10), "2026-12-02T18:00:00Z",
                   source_plan(80), pages=2),
            window(2, "2026-12", "2026-12-03T08:00:00Z", "2026-12-03T09:00:00Z",
                   "2026-12-03T10:00:00Z", ids("b", 20), "2026-12-04T18:00:00Z",
                   source_plan(40)),
        ]
        plan = plan_rolling_cohort_credit_budget(windows)
        self.assertEqual(plan["status"], "SCENARIO_ONLY_ACCOUNT_PERIOD_UNVERIFIED")
        self.assertEqual(plan["calendar_month_scenario"][0]["total_credits"], 754)
        self.assertEqual(plan["calendar_month_scenario"][0]["overage_vs_500_credit_scenario_ceiling"], 254)
        self.assertFalse(plan["calendar_month_scenario_within_500_credit_ceiling"])
        self.assertEqual(plan["provider_credit_feasibility"], "UNVERIFIED")

    def test_source_before_quote_and_quote_before_kickoff_are_mandatory(self):
        bad = [window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T11:00:00Z",
                      "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")]
        with self.assertRaisesRegex(CohortPlanError, "source must complete before quote"):
            plan_rolling_cohort_credit_budget(bad)
        bad = [window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                      "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-01T09:59:59Z")]
        with self.assertRaisesRegex(CohortPlanError, "quote must precede"):
            plan_rolling_cohort_credit_budget(bad)

    def test_source_archive_must_be_fresh_at_quote_time(self):
        exact_boundary = [window(
            1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T10:00:00Z",
            "2026-12-02T10:00:00Z", ids("a", 30), "2026-12-03T18:00:00Z",
        )]
        plan = plan_rolling_cohort_credit_budget(exact_boundary)
        self.assertEqual(MAX_SOURCE_AGE_SECONDS, 24 * 60 * 60)
        self.assertEqual(plan["source_freshness_limit_seconds"], MAX_SOURCE_AGE_SECONDS)
        self.assertEqual(plan["windows"][0]["source_age_seconds_at_quote"], MAX_SOURCE_AGE_SECONDS)
        self.assertTrue(plan["source_freshness_planned"])
        self.assertFalse(plan["source_freshness_verified"])

        stale = [window(
            1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-02T09:00:00Z",
            "2026-12-02T10:00:00Z", ids("a", 30), "2026-12-03T18:00:00Z",
        )]
        stale[0]["latest_source_capture_at_utc"] = "2026-12-01T09:59:59Z"
        with self.assertRaisesRegex(CohortPlanError, "24-hour freshness limit"):
            plan_rolling_cohort_credit_budget(stale)

        outside_window = [window(
            1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
            "2026-12-01T10:00:00Z", ids("b", 30), "2026-12-02T18:00:00Z",
        )]
        outside_window[0]["latest_source_capture_at_utc"] = "2026-12-01T07:59:59Z"
        with self.assertRaisesRegex(CohortPlanError, "latest source capture must fall within"):
            plan_rolling_cohort_credit_budget(outside_window)

    def test_target_outcome_read_or_model_inference_is_rejected(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["quote_plan"]["target_outcomes_read"] = True
        with self.assertRaisesRegex(CohortPlanError, "target_outcomes_read=false"):
            plan_rolling_cohort_credit_budget([w])

    def test_duplicate_target_ids_and_wrong_cohort_size_fail_closed(self):
        w1 = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                    "2026-12-01T10:00:00Z", [*ids("a", 14), "same"], "2026-12-02T18:00:00Z")
        w2 = window(2, "2026-12", "2026-12-03T08:00:00Z", "2026-12-03T09:00:00Z",
                    "2026-12-03T10:00:00Z", ["same", *ids("b", 14)], "2026-12-04T18:00:00Z")
        with self.assertRaisesRegex(CohortPlanError, "unique across the cohort"):
            plan_rolling_cohort_credit_budget([w1, w2])
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 29), "2026-12-02T18:00:00Z")
        with self.assertRaisesRegex(CohortPlanError, "expected exactly 30"):
            plan_rolling_cohort_credit_budget([w])

    def test_source_catalog_and_full_detail_ids_are_required(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["source_plan"]["history_catalog_complete"] = False
        with self.assertRaisesRegex(CohortPlanError, "complete list_games"):
            plan_rolling_cohort_credit_budget([w])
        w["source_plan"]["history_catalog_complete"] = True
        w["source_plan"]["unique_required_game_ids"].pop()
        with self.assertRaisesRegex(CohortPlanError, "detail IDs"):
            plan_rolling_cohort_credit_budget([w])

    def _set_date_batch_plan(self, w, start_day, end_day):
        target_ids = [x["game_id"] for x in w["target_fixtures"]]
        days = (date.fromisoformat(end_day) - date.fromisoformat(start_day)).days + 1
        request_body = {"date": start_day, "league": "seriea", "limit": 40}
        if end_day != start_day:
            request_body["end_date"] = end_day
        w["quote_plan"].update({
            "target_quote_count": len(target_ids),
            "target_quote_days": 1,
            "same_day_target_count": 0,
            "future_target_count": len(target_ids),
            "single_game_calls": 0,
            "date_batch_calls": 1,
            "date_batch_days": days,
            "quote_http_calls": 1,
            "quote_credits": 10 * days,
            "scheduled_match_counts_supplied": True,
            "schedule_counts_attested": False,
            "target_fixture_schedule_independently_verified": False,
            "quote_requests": [{
                "request_mode": "date_batch", "date": start_day, "end_date": end_day,
                "target_game_ids": target_ids, "day_count": days,
                "provider_match_count": len(target_ids), "credits": 10 * days,
                "request_body": request_body,
            }],
        })

    def test_date_batch_needs_schedule_discovery_and_quote_horizon_is_four_days(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        self._set_date_batch_plan(w, "2026-12-02", "2026-12-02")
        with self.assertRaisesRegex(CohortPlanError, "require schedule discovery"):
            plan_rolling_cohort_credit_budget([w])
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-06T10:00:01Z")
        with self.assertRaisesRegex(CohortPlanError, "four-day quote horizon"):
            plan_rolling_cohort_credit_budget([w])

    def test_single_game_quote_request_date_must_match_target_kickoff(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["quote_plan"]["quote_requests"][0]["date"] = "2026-12-01"
        with self.assertRaisesRegex(CohortPlanError, "single-game request date differs"):
            plan_rolling_cohort_credit_budget([w])

    def test_quote_plan_request_clock_must_match_window_quote_time(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["quote_plan"]["request_started_at_utc"] = "2026-12-01T09:59:59Z"
        with self.assertRaisesRegex(CohortPlanError, "request clock differs"):
            plan_rolling_cohort_credit_budget([w])

    def test_date_batch_must_cover_target_kickoff_dates_and_exact_request_body(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-03T18:00:00Z", pages=1)
        self._set_date_batch_plan(w, "2026-12-02", "2026-12-02")
        with self.assertRaisesRegex(CohortPlanError, "invalid date-batch date coverage"):
            plan_rolling_cohort_credit_budget([w])
        self._set_date_batch_plan(w, "2026-12-03", "2026-12-03")
        w["quote_plan"]["quote_requests"][0]["request_body"]["date"] = "2026-12-02"
        with self.assertRaisesRegex(CohortPlanError, "request body differs"):
            plan_rolling_cohort_credit_budget([w])
        self._set_date_batch_plan(w, "2026-12-03", "2026-12-03")
        plan = plan_rolling_cohort_credit_budget([w])
        self.assertEqual(plan["total_quote_credits"], 10)

    def test_source_month_allocation_and_quote_plan_totals_are_checked(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2027-02-02T09:00:00Z",
                   "2027-02-02T10:00:00Z", ids("a", 30), "2027-02-03T18:00:00Z",
                   source=source_plan(113, batches=[
                       {"month_index": 1, "credits": 100, "detail_matches": 20,
                        "metadata_credits": 0, "game_ids": [f"x{i}" for i in range(20)]},
                       {"month_index": 2, "credits": 13, "detail_matches": 1,
                        "metadata_credits": 8, "game_ids": ["last"]},
                   ]))
        with self.assertRaisesRegex(CohortPlanError, "source completion month differs"):
            plan_rolling_cohort_credit_budget([w])
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["quote_plan"]["quote_credits"] = 999
        with self.assertRaisesRegex(CohortPlanError, "quote plan summary totals differ"):
            plan_rolling_cohort_credit_budget([w])

    def test_source_feature_asof_must_match_quote_capture_time(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["source_plan"]["fixture_plans"][0]["feature_as_of_utc"] = "2026-12-01T09:00:00Z"
        with self.assertRaisesRegex(CohortPlanError, "feature as-of time differs"):
            plan_rolling_cohort_credit_budget([w])

    def test_source_plan_must_be_pinned_to_original_v2_blobs_and_feature_window(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["source_plan"]["feature_builder_git_blob_sha"] = "0" * 40
        with self.assertRaisesRegex(CohortPlanError, "not pinned to the original V2"):
            plan_rolling_cohort_credit_budget([w])





class LineAtTimeQuotePlannerTests(unittest.TestCase):
    def test_synthetic_30_event_cohort_budgets_only_get_line_at_time_quotes(self):
        windows = [
            line_at_time_window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-02T08:00:00Z",
                               "2026-12-02T09:00:00Z", ids("a", 10), "2026-12-03T18:00:00Z",
                               source_plan(40), pages=2),
            line_at_time_window(2, "2027-01", "2027-01-05T08:00:00Z", "2027-01-05T09:00:00Z",
                               "2027-01-05T10:00:00Z", ids("b", 10), "2027-01-06T18:00:00Z",
                               source_plan(50), pages=1),
            line_at_time_window(3, "2027-02", "2027-02-01T08:00:00Z", "2027-02-02T08:00:00Z",
                               "2027-02-02T09:00:00Z", ids("c", 10), "2027-02-03T18:00:00Z",
                               source_plan(30), pages=1),
        ]
        plan = plan_rolling_cohort_credit_budget(windows)
        self.assertEqual(plan["cohort_primary_event_count"], 30)
        self.assertEqual(plan["quote_endpoints"], ["POST /v1/get_line_at_time"])
        self.assertEqual(plan["total_quote_credits"], 150)
        self.assertEqual([row["quote_credits"] for row in plan["calendar_month_scenario"]], [50, 50, 50])
        self.assertEqual([row["total_credits"] for row in plan["calendar_month_scenario"]], [254, 302, 202])
        self.assertFalse(plan["provider_calls_authorized"])
        self.assertFalse(plan["provider_calls_performed"])
        self.assertFalse(plan["market_anchor_available"])
        self.assertFalse(plan["quote_capture_timestamp_verified"])
        self.assertFalse(plan["source_before_actual_book_capture_verified"])
        self.assertTrue(plan["actual_book_capture_attestation_required"])
        self.assertFalse(plan["target_outcomes_read"])
        self.assertFalse(plan["model_inference_performed"])
        self.assertEqual(plan["active_lambda"], 0)
        self.assertEqual(plan["shadow_lambda"], 1)

    def test_line_at_time_quote_plan_rejects_wrong_market_or_requested_time(self):
        value = line_at_time_window(
            1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-02T08:00:00Z",
            "2026-12-02T09:00:00Z", ["target-a"], "2026-12-03T18:00:00Z",
        )
        value["quote_plan"]["quote_requests"][0]["request_body"]["market"] = "spread"
        with self.assertRaisesRegex(CohortPlanError, "quote contract"):
            plan_rolling_cohort_credit_budget([value])

        value = line_at_time_window(
            1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-02T08:00:00Z",
            "2026-12-02T09:00:00Z", ["target-a"], "2026-12-03T18:00:00Z",
        )
        value["quote_plan"]["quote_requests"][0]["request_body"]["at"] = "2026-12-02T09:00:01Z"
        with self.assertRaisesRegex(CohortPlanError, "quote contract"):
            plan_rolling_cohort_credit_budget([value])

    def test_line_at_time_quote_plan_rejects_date_batch_requests(self):
        value = line_at_time_window(
            1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-02T08:00:00Z",
            "2026-12-02T09:00:00Z", ["target-a"], "2026-12-03T18:00:00Z",
        )
        value["quote_plan"]["quote_requests"][0]["request_mode"] = "date_batch"
        with self.assertRaisesRegex(CohortPlanError, "only single-game"):
            plan_rolling_cohort_credit_budget([value])

    def test_line_at_time_quote_plan_cannot_claim_actual_capture_attestation(self):
        value = line_at_time_window(
            1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-02T08:00:00Z",
            "2026-12-02T09:00:00Z", ["target-a"], "2026-12-03T18:00:00Z",
        )
        value["quote_plan"]["actual_book_capture_times_verified"] = True
        with self.assertRaisesRegex(CohortPlanError, "cannot claim actual book capture timestamps"):
            plan_rolling_cohort_credit_budget([value])

if __name__ == "__main__":
    unittest.main()
