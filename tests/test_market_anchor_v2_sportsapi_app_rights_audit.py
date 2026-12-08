"""Offline rights/coverage contract for SportsAPI.app; no provider calls."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    (ROOT / "research/source_rights/sportsapi_app_20261208.json").read_text(
        encoding="utf-8"
    )
)
CANDIDATE = json.loads(
    (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text(
        encoding="utf-8"
    )
)


class SportsApiAppRightsAuditTests(unittest.TestCase):
    def test_audit_is_for_the_distinct_sportsapi_app_provider(self) -> None:
        self.assertEqual(MANIFEST["provider"], "SportsAPI")
        self.assertEqual(MANIFEST["domain"], "sportsapi.app")
        self.assertEqual(MANIFEST["decision"], "HOLD_FREE_PLAN_NONCOMMERCIAL_AND_RETENTION_SCOPE")

    def test_free_plan_is_not_authorized_for_commercial_product_use(self) -> None:
        terms = MANIFEST["terms"]
        self.assertTrue(terms["free_plan_noncommercial"])
        self.assertTrue(terms["commercial_or_production_use_requires_paid_plan"])
        self.assertEqual(terms["free_plan_storage_rights"], "AMBIGUOUS")
        self.assertEqual(terms["post_subscription_retention_rights"], "NOT_GRANTED")
        self.assertFalse(terms["upstream_provider_and_field_level_rights_disclosed"])

    def test_free_history_cannot_backfill_the_existing_season(self) -> None:
        free = MANIFEST["free_plan"]
        self.assertEqual(free["requests_per_day"], 500)
        self.assertEqual(free["requests_per_minute"], 10)
        self.assertEqual(free["historical_window_days"], 7)
        self.assertEqual(free["trial_duration_days"], 3)
        self.assertTrue(free["trial_only"])
        self.assertEqual(free["post_trial_http_status"], 402)
        self.assertEqual(free["post_trial_error_code"], "free_trial_ended")
        self.assertFalse(free["ongoing_free_access_after_trial"])
        self.assertFalse(
            MANIFEST["feature_surface"]["free_plan_can_backfill_existing_2026_27_5_and_10_match_windows"]
        )

    def test_schema_overlap_does_not_claim_exact_feature_parity(self) -> None:
        surface = MANIFEST["feature_surface"]
        self.assertIn("cornerKicks", surface["match_statistics_keys_documented"])
        self.assertIn("yellowCards", surface["match_statistics_keys_documented"])
        self.assertIn("redCards", surface["match_statistics_keys_documented"])
        self.assertEqual(surface["second_yellow_event_detail"], "secondYellow")
        self.assertFalse(surface["exact_19_feature_parity_verified"])
        self.assertFalse(surface["serie_a_2026_27_per_fixture_completeness_verified"])
        self.assertFalse(surface["feature_substitution_or_imputation_permitted"])

    def test_original_frozen_candidate_is_unchanged(self) -> None:
        expected_features = [
            "diff_points_5",
            "diff_points_10",
            "diff_points_venue5",
            "diff_goals_for_5",
            "diff_goals_for_10",
            "diff_goals_against_5",
            "diff_goals_against_10",
            "diff_corners_for_5",
            "diff_corners_for_10",
            "diff_corners_against_5",
            "diff_corners_against_10",
            "diff_yellow_5",
            "diff_yellow_10",
            "diff_red_5",
            "diff_red_10",
            "diff_goals_for_venue5",
            "diff_goals_against_venue5",
            "diff_corners_for_venue5",
            "diff_corners_against_venue5",
        ]
        self.assertEqual(CANDIDATE["artifact_sha256"], MANIFEST["candidate"]["artifact_sha256"])
        self.assertEqual(CANDIDATE["artifact_sha256"], "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6")
        self.assertEqual(CANDIDATE["features"], expected_features)
        self.assertEqual(len(CANDIDATE["features"]), 19)
        self.assertEqual(CANDIDATE["active_lambda"], 0)
        self.assertEqual(CANDIDATE["shadow_residual_lambda"], 1)
        self.assertFalse(CANDIDATE["stability_gate_passed"])
        self.assertFalse(CANDIDATE["automatic_promotion"])

    def test_source_before_quote_requires_receipt_and_sha_but_is_not_implemented(self) -> None:
        provenance = MANIFEST["provenance"]
        self.assertTrue(provenance["local_receipt_utc_and_raw_sha256_can_prove_project_possession_before_quote"])
        self.assertFalse(provenance["provider_first_observed_per_field_timestamp_documented"])
        self.assertFalse(provenance["provider_per_field_correction_history_documented"])
        self.assertFalse(provenance["source_before_quote_gate_implemented"])
        self.assertEqual(
            provenance["required_future_ordering"],
            "source_receipt_utc < quote_snapshot_utc < kickoff_utc",
        )
        self.assertFalse(provenance["private_raw_archive_available_and_authorized"])

    def test_no_live_or_production_action_is_authorized(self) -> None:
        auth = MANIFEST["authorization"]
        for key in (
            "automated_capture_authorized",
            "private_raw_retention_authorized",
            "frozen_inference_authorized",
            "training_authorized",
            "integration_allowed",
            "target_outcomes_read",
            "supabase_access_for_this_provider",
        ):
            self.assertFalse(auth[key], key)
        self.assertEqual(auth["api_requests"], 0)
        self.assertEqual(auth["source_downloads"], 0)
        self.assertEqual(auth["paid_requests"], 0)
        self.assertFalse(MANIFEST["free_plan"]["betting_odds_endpoint_available"])


if __name__ == "__main__":
    unittest.main()
