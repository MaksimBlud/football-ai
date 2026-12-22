"""Offline contract tests for the API-Football V2 source audit."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research/source_rights/api_football_v2_candidate_20261222.json"
AUDIT_PATH = ROOT / "research/source_audits/MARKET_ANCHOR_1X2_V2_API_FOOTBALL_AUDIT_20261222.md"
WORKFLOW_PATH = ROOT / ".github/workflows/market-anchor-v2-api-football-source-audit.yml"
EXPECTED_FEATURES = [
    "diff_points_5", "diff_points_10", "diff_points_venue5",
    "diff_goals_for_5", "diff_goals_for_10",
    "diff_goals_against_5", "diff_goals_against_10",
    "diff_corners_for_5", "diff_corners_for_10",
    "diff_corners_against_5", "diff_corners_against_10",
    "diff_yellow_5", "diff_yellow_10", "diff_red_5", "diff_red_10",
    "diff_goals_for_venue5", "diff_goals_against_venue5",
    "diff_corners_for_venue5", "diff_corners_against_venue5",
]
EXPECTED_CANDIDATE_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"


class ApiFootballSourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.audit = AUDIT_PATH.read_text(encoding="utf-8")
        cls.workflow = WORKFLOW_PATH.read_text(encoding="utf-8")

    def test_original_frozen_candidate_contract_is_unchanged(self):
        candidate = self.manifest["frozen_candidate"]
        self.assertEqual(candidate["artifact_sha256"], EXPECTED_CANDIDATE_SHA)
        self.assertEqual(candidate["feature_count"], 19)
        self.assertEqual(candidate["weight_rows"], 20)
        self.assertEqual(candidate["weight_columns"], 2)
        self.assertEqual(candidate["active_lambda"], 0)
        self.assertEqual(candidate["shadow_residual_lambda"], 1)
        self.assertFalse(candidate["stability_gate_passed"])
        self.assertEqual(candidate["prospective_target_outcome_gate_completed"], 0)
        self.assertEqual(candidate["prospective_target_outcome_gate_minimum_completed_forecasts"], 30)

    def test_exact_original_feature_order_is_preserved(self):
        self.assertEqual(self.manifest["v2_feature_coverage"]["exact_original_feature_order"], EXPECTED_FEATURES)
        self.assertFalse(self.manifest["v2_feature_coverage"]["original_19_feature_contract_satisfied"])

    def test_free_plan_does_not_document_current_v2_seasons(self):
        source = self.manifest["source"]
        self.assertEqual(source["free_requests_per_day"], 100)
        self.assertEqual(source["official_free_season_window_last_documented"], [2022, 2023, 2024])
        self.assertEqual(source["official_free_season_window_source_date"], "2026-10-26")
        self.assertFalse(source["current_2026_27_free_season_access_documented"])
        self.assertFalse(source["previous_2025_26_free_season_access_documented"])
        self.assertFalse(self.manifest["integration_allowed"])

    def test_fixture_ids_batching_is_documented_but_free_entitlement_unverified(self):
        source = self.manifest["source"]
        self.assertTrue(source["fixture_ids_batching_documented"])
        self.assertEqual(source["fixture_ids_batching_max_per_request"], 20)
        self.assertFalse(source["free_plan_fixture_ids_batching_entitlement_verified"])
        self.assertEqual(source["estimated_detail_requests_for_160_matches_if_batching_supported"], 8)
        self.assertEqual(source["estimated_detail_requests_for_160_matches_if_batching_not_supported"], 160)
        self.assertEqual(source["daily_request_limit"], 100)
        self.assertEqual(source["api_requests_made"], False)

    def test_statistics_fields_are_post_match_and_not_complete_by_claim(self):
        source = self.manifest["source"]
        self.assertTrue(source["fixture_statistics_endpoint_available_on_free"])
        self.assertTrue(source["fixture_statistics_is_post_match"])
        self.assertIn("Corner Kicks", source["documented_statistics_fields"])
        self.assertIn("Yellow Cards", source["documented_statistics_fields"])
        self.assertIn("Red Cards", source["documented_statistics_fields"])
        self.assertFalse(source["coverage_true_guarantees_every_fixture_stat"])
        self.assertTrue(source["null_or_missing_fixture_statistics_possible"])
        self.assertFalse(self.manifest["v2_feature_coverage"]["second_yellow_and_red_counting_semantics_verified"])

    def test_rights_and_point_in_time_provenance_remain_on_hold(self):
        rights = self.manifest["rights"]
        provenance = self.manifest["provenance"]
        self.assertTrue(rights["data_obtained_from_partners"])
        self.assertFalse(rights["explicit_model_training_permission_in_terms"])
        self.assertTrue(rights["third_party_competition_and_statistics_rights_may_apply"])
        self.assertFalse(provenance["provider_first_seen_receipt_documented"])
        self.assertFalse(provenance["immutable_stat_revision_history_documented"])
        self.assertFalse(provenance["source_before_quote_proven_for_this_project"])
        self.assertFalse(self.manifest["automated_capture_authorized"])

    def test_no_external_or_protected_data_was_accessed(self):
        safety = self.manifest["authorization_and_safety"]
        self.assertEqual(safety["supabase_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertEqual(safety["free_provider_calls"], 0)
        self.assertEqual(safety["paid_provider_calls"], 0)
        self.assertFalse(safety["protected_2026_27_target_outcomes_read"])
        self.assertFalse(safety["feature_calculation"])
        self.assertFalse(safety["model_inference_performed"])
        self.assertFalse(safety["model_training_or_refit_performed"])
        self.assertFalse(safety["production_pkl_changed"])
        self.assertFalse(safety["main_updated"])
        self.assertFalse(safety["merged"])

    def test_audit_documents_no_integration_and_no_odds_substitution(self):
        self.assertIn("HOLD_FREE_SEASON_WINDOW_AND_RIGHTS_PROVENANCE_UNVERIFIED", self.audit)
        self.assertIn("Never substitute provider odds for the original market anchor.", self.audit)
        self.assertIn("source_received_at_utc < quote_created_at_utc < kickoff_utc", self.audit)

    def test_audit_workflow_is_offline_and_has_no_schedule(self):
        self.assertIn("permissions:", self.workflow)
        self.assertIn("contents: read", self.workflow)
        self.assertIn("actions/checkout@8e8c483db84b4bee98b60c0593521ed34d9990e8", self.workflow)
        self.assertIn("actions/setup-python@83679a892e2d95755f2dac6acb0bfd1e9ac5d548", self.workflow)
        self.assertNotIn("schedule:", self.workflow)
        self.assertNotIn("The Odds API", self.workflow)
        self.assertNotIn("API_FOOTBALL_KEY", self.workflow)


if __name__ == "__main__":
    unittest.main()
