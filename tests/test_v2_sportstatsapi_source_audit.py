"""Offline rights/coverage contract for SportStatsAPI; no provider calls."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    (ROOT / "research/source_rights/sportstatsapi_20261209.json").read_text(
        encoding="utf-8"
    )
)
CANDIDATE = json.loads(
    (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text(
        encoding="utf-8"
    )
)
WORKFLOW = (
    ROOT / ".github/workflows/v2-sportstatsapi-source-audit.yml"
).read_text(encoding="utf-8")


class SportStatsAPIV2SourceAuditTests(unittest.TestCase):
    def test_candidate_is_the_original_frozen_v2_only(self) -> None:
        candidate = MANIFEST["candidate"]
        self.assertEqual(candidate["experiment_id"], "MARKET_ANCHOR_1X2_V2")
        self.assertEqual(
            candidate["artifact_sha256"],
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
        )
        self.assertEqual(candidate["feature_count"], 19)
        self.assertEqual(candidate["active_lambda"], 0)
        self.assertEqual(candidate["shadow_residual_lambda"], 1)
        self.assertEqual(CANDIDATE["artifact_sha256"], candidate["artifact_sha256"])
        self.assertEqual(len(CANDIDATE["features"]), 19)
        self.assertEqual(len(CANDIDATE["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in CANDIDATE["weights"]))

    def test_free_plan_cannot_supply_the_original_match_statistics(self) -> None:
        free = MANIFEST["free_plan"]
        self.assertFalse(free["match_statistics_endpoint_access"])
        self.assertEqual(
            free["match_statistics_endpoint_status"],
            "PAID_ONLY_HTTP_403_PLAN_REQUIRED",
        )
        self.assertFalse(free["corners_and_cards_statistics_available"])
        self.assertFalse(free["lineups_and_player_statistics_available"])
        self.assertEqual(free["requests_per_day_until_2026_12_31"], 100)
        self.assertEqual(free["requests_per_day_from_2027_01_01"], 30)
        self.assertEqual(free["requests_per_minute"], 5)
        self.assertEqual(
            free["from_2027_01_01_match_window"],
            "3_DAYS_BACK_TO_3_DAYS_AHEAD",
        )
        self.assertFalse(free["from_2027_01_01_live_scores"])

    def test_serie_a_box_scores_are_not_free(self) -> None:
        coverage = MANIFEST["serie_a_coverage"]
        self.assertEqual(coverage["competition_code"], "l4b")
        self.assertEqual(coverage["match_history_from"], "2016-08-20")
        self.assertEqual(coverage["box_scores_available_since"], "2026-04")
        self.assertTrue(coverage["box_scores_paid_plan_only"])
        self.assertFalse(coverage["box_scores_available_to_free_plan"])
        self.assertFalse(coverage["full_historical_19_feature_coverage_verified"])

    def test_free_plan_is_noncommercial_and_paid_access_is_excluded(self) -> None:
        terms = MANIFEST["terms"]
        self.assertTrue(terms["commercial_use_requires_paid_plan_or_pay_per_call"])
        self.assertTrue(terms["free_plan_noncommercial_only"])
        self.assertTrue(terms["free_plan_visible_attribution_required"])
        self.assertTrue(
            terms["own_products_may_include_predictions_models_and_ai_assisted_analysis"]
        )
        self.assertTrue(MANIFEST["authorization"]["paid_access_attempted"] is False)

    def test_storage_permission_does_not_clear_upstream_rights(self) -> None:
        terms = MANIFEST["terms"]
        self.assertTrue(
            terms["cache_and_historical_factual_record_storage_allowed_subject_to_law_and_third_party_rights"]
        )
        self.assertTrue(terms["no_fixed_deletion_deadline_for_factual_records"])
        self.assertTrue(terms["raw_api_feed_redistribution_prohibited"])
        self.assertFalse(terms["upstream_commercial_supplier_identities_disclosed"])
        self.assertFalse(terms["supplier_agreements_or_sublicence_certificates_in_standard_plan"])
        self.assertFalse(terms["provider_rights_for_every_underlying_field_established"])

    def test_source_before_quote_is_not_overclaimed(self) -> None:
        provenance = MANIFEST["provenance"]
        self.assertTrue(provenance["terms_acknowledge_late_post_publication_corrections"])
        self.assertFalse(provenance["per_field_first_observed_timestamp_documented"])
        self.assertFalse(provenance["per_field_correction_history_documented"])
        self.assertFalse(provenance["field_level_upstream_provider_attribution_documented"])
        self.assertTrue(
            provenance["local_receipt_utc_and_raw_sha256_can_prove_project_possession_before_quote"]
        )
        self.assertFalse(
            provenance["provider_first_observed_or_correction_time_provable_from_reviewed_docs"]
        )
        self.assertEqual(
            provenance["required_future_ordering"],
            "source_receipt_utc < quote_snapshot_utc < kickoff_utc",
        )

    def test_no_source_access_or_inference_was_authorized_or_performed(self) -> None:
        auth = MANIFEST["authorization"]
        for key in (
            "automated_capture_authorized_for_this_project",
            "long_term_private_raw_retention_authorized_for_underlying_third_party_fields",
            "frozen_v2_inference_authorized",
            "training_authorized",
            "integration_allowed",
            "supabase_access_or_writes",
            "target_outcomes_read",
        ):
            self.assertFalse(auth[key], key)
        self.assertEqual(auth["api_requests"], 0)
        self.assertEqual(auth["source_downloads"], 0)
        self.assertEqual(auth["feature_calculations"], 0)
        self.assertEqual(auth["inference_runs"], 0)
        self.assertFalse(auth["raw_responses_archived"])

    def test_audit_workflow_is_offline_and_has_no_schedule_or_secrets(self) -> None:
        self.assertIn("pull_request:", WORKFLOW)
        self.assertIn("push:", WORKFLOW)
        self.assertNotIn("schedule:", WORKFLOW)
        self.assertNotIn("workflow_dispatch:", WORKFLOW)
        self.assertNotIn("SUPABASE_", WORKFLOW)
        for secret_marker in (
            "SUPABASE_URL",
            "SUPABASE_KEY",
            "SPORTSTATSAPI_API_KEY",
            "ODDS_API_KEY",
        ):
            self.assertNotIn(secret_marker, WORKFLOW)
        self.assertNotIn("curl ", WORKFLOW)
        self.assertNotIn("requests.get", WORKFLOW)
        self.assertIn("persist-credentials: false", WORKFLOW)


if __name__ == "__main__":
    unittest.main()
