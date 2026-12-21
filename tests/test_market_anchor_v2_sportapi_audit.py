from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research/source_audits/MARKET_ANCHOR_1X2_V2_SPORTAPI_AUDIT_20261221.md"
MANIFEST = ROOT / "research/source_rights/sportapi_v2_candidate_20261221.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
PROTOCOL = ROOT / "experiments/market_anchor_1x2_v2_protocol.json"
WORKFLOW = ROOT / ".github/workflows/market-anchor-v2-sportapi-source-audit.yml"

EXPECTED_CANDIDATE_SHA256 = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
EXPECTED_CORNER_FEATURES = {
    "diff_corners_for_5",
    "diff_corners_for_10",
    "diff_corners_against_5",
    "diff_corners_against_10",
    "diff_corners_for_venue5",
    "diff_corners_against_venue5",
}


class SportAPIV2AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = AUDIT.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        cls.protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_free_plan_is_real_but_corner_features_are_missing(self) -> None:
        source = self.manifest["source"]
        coverage = self.manifest["v2_feature_coverage"]
        self.assertEqual(self.manifest["decision"], "HOLD_MISSING_CORNERS_AND_POINT_IN_TIME_RIGHTS_EVIDENCE")
        self.assertEqual(source["free_requests_per_day"], 1000)
        self.assertEqual(source["free_requests_per_month"], 7000)
        self.assertTrue(source["all_endpoints_advertised_on_free_plan"])
        self.assertTrue(source["serie_a_listed"])
        self.assertFalse(source["documented_corner_statistics"])
        self.assertFalse(source["odds_endpoint_available"])
        self.assertEqual(coverage["corner_features_required"], 6)
        self.assertEqual(coverage["corner_features_missing"], 6)
        self.assertFalse(coverage["original_19_feature_contract_satisfied"])
        self.assertFalse(coverage["zero_imputation_or_feature_substitution_allowed"])

    def test_exact_frozen_contract_contains_the_six_missing_corner_features(self) -> None:
        self.assertEqual(set(self.candidate["features"]) & EXPECTED_CORNER_FEATURES, EXPECTED_CORNER_FEATURES)
        self.assertEqual(len(self.candidate["features"]), 19)
        self.assertEqual(len(self.candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in self.candidate["weights"]))

    def test_vendor_terms_do_not_establish_upstream_or_ai_training_rights(self) -> None:
        rights = self.manifest["rights"]
        self.assertTrue(rights["terms_allow_use_in_own_websites_apps_analysis_and_products"])
        self.assertTrue(rights["raw_data_competing_feed_redistribution_prohibited"])
        self.assertFalse(rights["explicit_ai_model_training_permission_in_terms"])
        self.assertTrue(rights["vendor_says_data_collected_from_public_sources"])
        self.assertFalse(rights["vendor_affiliated_with_or_endorsed_by_leagues"])
        self.assertFalse(rights["upstream_provider_rights_verified"])
        self.assertFalse(rights["long_term_archive_and_model_training_rights_verified"])
        self.assertFalse(self.manifest["integration_allowed"])
        self.assertFalse(self.manifest["automated_capture_authorized"])
        self.assertFalse(self.manifest["frozen_inference_authorized"])

    def test_point_in_time_provenance_is_not_established(self) -> None:
        provenance = self.manifest["provenance"]
        self.assertEqual(provenance["live_score_refresh_interval_minutes"], 1)
        self.assertFalse(provenance["immutable_match_stat_first_seen_receipt_documented"])
        self.assertFalse(provenance["per_field_first_seen_timestamp_documented"])
        self.assertFalse(provenance["match_stat_correction_history_documented"])
        self.assertFalse(provenance["source_before_quote_proof_available_from_docs_alone"])

    def test_original_frozen_candidate_and_lambda_contract_are_unchanged(self) -> None:
        self.assertEqual(self.candidate["artifact_sha256"], EXPECTED_CANDIDATE_SHA256)
        self.assertEqual(self.candidate["active_lambda"], 0)
        self.assertEqual(self.candidate["shadow_residual_lambda"], 1)
        self.assertFalse(self.candidate["stability_gate_passed"])
        self.assertFalse(self.candidate["automatic_promotion"])

    def test_30_primary_event_outcome_read_gate_remains_closed(self) -> None:
        gate = self.protocol["first_outcome_read_gate"]
        self.assertEqual(gate["completed_primary_events"], 30)
        self.assertFalse(gate["outcome_read_before_gate"])
        self.assertFalse(self.protocol["decision_policy"]["automatic_promotion"])
        self.assertFalse(self.protocol["decision_policy"]["betting_enabled"])
        self.assertEqual(self.protocol["decision_policy"]["result"], "NO_BET")

    def test_audit_is_documentation_only_and_no_external_data_access_was_added(self) -> None:
        self.assertIn("documentation-only negative source audit", self.audit)
        self.assertIn("https://sportapi.ai/football-api", self.audit)
        self.assertIn("https://sportapi.ai/terms", self.audit)
        for forbidden in ("SUPABASE_URL", "SUPABASE_KEY", "X-Api-Key", "requests.get", "curl "):
            self.assertNotIn(forbidden, self.workflow)
        safety = self.manifest["authorization_and_safety"]
        self.assertEqual(safety["supabase_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertEqual(safety["paid_provider_calls"], 0)
        self.assertFalse(safety["protected_2026_27_outcomes_read"])
        self.assertFalse(safety["model_inference_performed"])
        self.assertFalse(safety["model_training_or_refit_performed"])
        self.assertFalse(safety["candidate_or_protocol_changed"])
        self.assertFalse(safety["production_pkl_changed"])


if __name__ == "__main__":
    unittest.main()
