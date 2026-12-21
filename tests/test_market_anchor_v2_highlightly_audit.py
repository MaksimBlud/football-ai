from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research/source_audits/MARKET_ANCHOR_1X2_V2_HIGHLIGHTLY_AUDIT_20261221.md"
MANIFEST = ROOT / "research/source_rights/highlightly_v2_candidate_20261221.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
PROTOCOL = ROOT / "experiments/market_anchor_1x2_v2_protocol.json"
WORKFLOW = ROOT / ".github/workflows/market-anchor-v2-highlightly-source-audit.yml"

EXPECTED_CANDIDATE_SHA256 = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
CORNER_FEATURES = {
    "diff_corners_for_5",
    "diff_corners_for_10",
    "diff_corners_against_5",
    "diff_corners_against_10",
    "diff_corners_for_venue5",
    "diff_corners_against_venue5",
}


class HighlightlyV2AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = AUDIT.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        cls.protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_free_plan_and_serie_a_are_advertised_but_not_live_verified(self) -> None:
        source = self.manifest["source"]
        self.assertEqual(self.manifest["decision"], "HOLD_TERMS_SCOPE_AND_FIELD_PROVENANCE_UNVERIFIED")
        self.assertEqual(source["free_plan_price_usd_per_month"], 0)
        self.assertEqual(source["free_requests_per_day"], 100)
        self.assertFalse(source["free_requires_credit_card"])
        self.assertTrue(source["serie_a_listed"])
        self.assertTrue(source["match_statistics_advertised_on_basic"])
        self.assertFalse(source["api_requests_made"])
        self.assertFalse(source["free_quota_used"])

    def test_statistics_schema_and_coverage_do_not_prove_exact_19_feature_parity(self) -> None:
        source = self.manifest["source"]
        coverage = self.manifest["v2_feature_coverage"]
        self.assertTrue(source["advertised_corner_statistics"])
        self.assertTrue(source["statistics_response_uses_generic_display_name_value_pairs"])
        self.assertFalse(source["stable_canonical_statistic_field_names_published"])
        self.assertTrue(source["detailed_coverage_varies_by_league_and_match"])
        self.assertFalse(source["serie_a_2026_27_per_fixture_field_completeness_matrix_published"])
        self.assertFalse(coverage["all_19_feature_fields_documented_with_exact_mapping"])
        self.assertFalse(coverage["original_19_feature_contract_satisfied"])
        self.assertFalse(coverage["zero_imputation_or_feature_substitution_allowed"])

    def test_free_quota_is_not_mistaken_for_a_backfill_or_completeness_guarantee(self) -> None:
        source = self.manifest["source"]
        self.assertTrue(source["match_statistics_endpoint_is_one_match_per_request"])
        self.assertEqual(source["theoretical_minimum_stats_calls_for_150_matches"], 150)
        self.assertEqual(source["theoretical_minimum_quota_days_for_150_matches"], 2)
        self.assertTrue(source["quota_estimate_excludes_match_list_pagination_retries_and_refreshes"])
        self.assertFalse(source["historical_match_statistics_depth_for_required_rolling_windows_published"])

    def test_terms_restrict_gambling_support_and_do_not_explicitly_grant_ml_training(self) -> None:
        rights = self.manifest["rights"]
        self.assertTrue(rights["terms_allow_storage_and_use_in_own_apps_websites_products"])
        self.assertTrue(rights["raw_or_transformed_data_service_redistribution_without_written_permission_prohibited"])
        self.assertTrue(rights["systematic_extraction_for_competing_database_or_service_prohibited"])
        self.assertTrue(rights["terms_prohibit_use_to_support_gambling_or_betting_operations"])
        self.assertFalse(rights["scope_for_research_only_probability_model_without_betting_execution_explicitly_resolved"])
        self.assertFalse(rights["explicit_ai_model_training_permission_in_terms"])
        self.assertFalse(rights["upstream_competition_and_field_rights_verified"])
        self.assertTrue(rights["written_clarification_required"])
        self.assertFalse(self.manifest["integration_allowed"])
        self.assertFalse(self.manifest["automated_capture_authorized"])
        self.assertFalse(self.manifest["frozen_inference_authorized"])
        self.assertFalse(self.manifest["model_training_authorized"])

    def test_point_in_time_provenance_requires_local_archive_and_sha(self) -> None:
        provenance = self.manifest["provenance"]
        self.assertEqual(provenance["match_statistics_refresh_interval_minutes"], 5)
        self.assertFalse(provenance["immutable_match_stat_first_seen_receipt_documented"])
        self.assertFalse(provenance["per_field_first_seen_timestamp_documented"])
        self.assertFalse(provenance["match_stat_correction_history_documented"])
        self.assertTrue(provenance["local_capture_timestamp_and_sha256_could_prove_project_receipt"])
        self.assertTrue(provenance["source_before_quote_possible_with_local_archiving_if_rights_cleared"])
        self.assertFalse(provenance["source_before_quote_proven_for_this_project"])

    def test_original_frozen_candidate_and_protocol_are_unchanged(self) -> None:
        self.assertEqual(self.candidate["artifact_sha256"], EXPECTED_CANDIDATE_SHA256)
        self.assertEqual(len(self.candidate["features"]), 19)
        self.assertEqual(set(self.candidate["features"]) & CORNER_FEATURES, CORNER_FEATURES)
        self.assertEqual(len(self.candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in self.candidate["weights"]))
        self.assertEqual(self.candidate["active_lambda"], 0)
        self.assertEqual(self.candidate["shadow_residual_lambda"], 1)
        self.assertFalse(self.candidate["stability_gate_passed"])
        self.assertFalse(self.candidate["automatic_promotion"])
        gate = self.protocol["first_outcome_read_gate"]
        self.assertEqual(gate["completed_primary_events"], 30)
        self.assertFalse(gate["outcome_read_before_gate"])
        self.assertFalse(self.protocol["decision_policy"]["automatic_promotion"])
        self.assertFalse(self.protocol["decision_policy"]["betting_enabled"])
        self.assertEqual(self.protocol["decision_policy"]["result"], "NO_BET")

    def test_audit_workflow_is_offline_only_and_does_not_change_frozen_artifacts(self) -> None:
        self.assertIn("documentation-only negative source audit", self.audit)
        self.assertIn("https://highlightly.net/football-api/", self.audit)
        self.assertIn("https://highlightly.net/terms/", self.audit)
        self.assertIn('branches:\n      - "research/v2-highlightly-source-audit-20261221-run11"', self.workflow)
        for forbidden in ("SUPABASE_URL", "SUPABASE_KEY", "HIGHLIGHTLY_API_KEY", "requests.get", "curl "):
            self.assertNotIn(forbidden, self.workflow)
        self.assertNotIn("schedule:", self.workflow)
        self.assertNotIn("workflow_dispatch:", self.workflow)
        safety = self.manifest["authorization_and_safety"]
        self.assertEqual(safety["supabase_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertEqual(safety["paid_provider_calls"], 0)
        self.assertEqual(safety["free_provider_calls"], 0)
        self.assertFalse(safety["protected_2026_27_target_outcomes_read"])
        self.assertFalse(safety["model_inference_performed"])
        self.assertFalse(safety["model_training_or_refit_performed"])
        self.assertFalse(safety["candidate_or_protocol_changed"])
        self.assertFalse(safety["production_pkl_changed"])


if __name__ == "__main__":
    unittest.main()
