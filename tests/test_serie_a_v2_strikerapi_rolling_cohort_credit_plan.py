from __future__ import annotations

import unittest

from serie_a_v2_strikerapi_rolling_cohort_credit_plan import (
    CohortPlanError,
    FROZEN_SOURCE_BLOBS,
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


def quote_plan(target_ids, quote_time):
    requests = [{"request_mode": "single_game", "target_game_ids": [x], "credits": 5} for x in target_ids]
    return {
        "endpoint": "POST /v1/get_odds", "request_utc_date": quote_time[:10],
        "target_quote_count": len(target_ids), "quote_credits": len(target_ids) * 5,
        "quote_requests": requests, "provider_calls_performed": False,
        "target_outcomes_read": False, "model_inference_performed": False,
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
        "quote_capture_started_at_utc": quote, "target_fixtures": fixtures,
        "source_plan": source_value, "quote_plan": quote_plan(target_ids, quote),
        "schedule_discovery_pages": pages, "schedule_discovery_completed_at_utc": start,
    }


class RollingCohortCreditPlanTests(unittest.TestCase):
    def test_30_event_cohort_is_aggregated_by_calendar_month_without_cross_window_cache(self):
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
        self.assertEqual([x["month_utc"] for x in plan["monthly_usage"]], ["2026-12", "2027-01", "2027-02"])
        self.assertEqual([x["total_credits"] for x in plan["monthly_usage"]], [254, 302, 202])
        self.assertEqual(plan["status"], "WITHIN_FREE_ALLOWANCE")
        self.assertFalse(plan["cross_window_source_cache_assumed"])
        self.assertFalse(plan["target_outcomes_read"])
        self.assertFalse(plan["model_inference_performed"])
        self.assertFalse(plan["market_anchor_available"])
        self.assertEqual(plan["active_lambda"], 0)
        self.assertEqual(plan["shadow_lambda"], 1)
        self.assertFalse(plan["server_time_witness_verified"])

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
        self.assertEqual(plan["monthly_usage"][0]["source_credits"], 400)

    def test_month_overage_is_reported_instead_of_hidden(self):
        windows = [
            window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 10), "2026-12-02T18:00:00Z",
                   source_plan(80), pages=2),
            window(2, "2026-12", "2026-12-03T08:00:00Z", "2026-12-03T09:00:00Z",
                   "2026-12-03T10:00:00Z", ids("b", 20), "2026-12-04T18:00:00Z",
                   source_plan(40)),
        ]
        plan = plan_rolling_cohort_credit_budget(windows)
        self.assertEqual(plan["status"], "EXCEEDS_FREE_ALLOWANCE")
        self.assertEqual(plan["monthly_usage"][0]["total_credits"], 754)
        self.assertEqual(plan["monthly_usage"][0]["overage_credits"], 254)

    def test_source_before_quote_and_quote_before_kickoff_are_mandatory(self):
        bad = [window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T11:00:00Z",
                      "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")]
        with self.assertRaisesRegex(CohortPlanError, "source must complete before quote"):
            plan_rolling_cohort_credit_budget(bad)
        bad = [window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                      "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-01T09:59:59Z")]
        with self.assertRaisesRegex(CohortPlanError, "quote must precede"):
            plan_rolling_cohort_credit_budget(bad)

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

    def test_date_batch_needs_schedule_discovery_and_quote_horizon_is_four_days(self):
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-02T18:00:00Z")
        w["quote_plan"]["quote_requests"] = [{
            "request_mode": "date_batch", "target_game_ids": ids("a", 30),
            "day_count": 1, "provider_match_count": 30, "credits": 10,
        }]
        w["quote_plan"]["quote_credits"] = 10
        with self.assertRaisesRegex(CohortPlanError, "require schedule discovery"):
            plan_rolling_cohort_credit_budget([w])
        w = window(1, "2026-12", "2026-12-01T08:00:00Z", "2026-12-01T09:00:00Z",
                   "2026-12-01T10:00:00Z", ids("a", 30), "2026-12-06T10:00:01Z")
        with self.assertRaisesRegex(CohortPlanError, "four-day quote horizon"):
            plan_rolling_cohort_credit_budget([w])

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
        with self.assertRaisesRegex(CohortPlanError, "quote totals differ"):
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


if __name__ == "__main__":
    unittest.main()
