from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research/source_rights/open_matchday_v2_candidate_20261219.json"
REPORT_PATH = ROOT / "research/OPEN_MATCHDAY_V2_SOURCE_AUDIT_20261219.md"
CANDIDATE_PATH = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"


class OpenMatchdayV2SourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.report = REPORT_PATH.read_text(encoding="utf-8")
        cls.candidate = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))

    def test_candidate_is_held_for_rights_and_provenance(self) -> None:
        self.assertEqual(
            self.audit["decision"],
            "HOLD_NONCOMMERCIAL_COMPILATION_UPSTREAM_RIGHTS_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED",
        )
        self.assertFalse(self.audit["integration_allowed"])
        self.assertFalse(self.audit["automated_capture_authorized"])
        self.assertFalse(self.audit["frozen_inference_authorized"])
        self.assertFalse(self.audit["ai_training_authorized"])

    def test_noncommercial_compilation_terms_do_not_clear_upstream_rights(self) -> None:
        rights = self.audit["rights"]
        self.assertTrue(rights["compilation_permits_personal_research_with_attribution"])
        self.assertTrue(rights["compilation_prohibits_sale_sublicensing_paid_access_or_commercial_data_feed"])
        self.assertTrue(rights["upstream_rights_override_compilation_terms"])
        self.assertFalse(rights["written_permission_for_automated_capture"])
        self.assertFalse(rights["written_permission_for_model_inference"])
        self.assertFalse(rights["written_permission_for_ai_training"])

    def test_source_before_quote_and_frozen_feature_coverage_are_not_proven(self) -> None:
        provenance = self.audit["provenance"]
        coverage = self.audit["coverage"]
        self.assertTrue(provenance["build_pipeline_private"])
        self.assertFalse(provenance["per_match_first_seen_timestamp"])
        self.assertFalse(provenance["per_field_first_seen_timestamp"])
        self.assertFalse(provenance["immutable_source_receipt"])
        self.assertFalse(provenance["source_before_quote_provable"])
        self.assertFalse(provenance["kickoff_time_reliable_for_strict_gate"])
        self.assertFalse(coverage["exact_frozen_19_feature_coverage_verified"])
        self.assertFalse(coverage["per_fixture_completeness_verified"])

    def test_audit_does_not_claim_provider_data_or_model_use(self) -> None:
        safety = self.audit["safety"]
        self.assertEqual(safety["provider_api_requests"], 0)
        self.assertFalse(safety["provider_rows_used_for_model_or_metrics"])
        self.assertEqual(safety["supabase_source_candidate_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["production_artifact_changes"], 0)
        self.assertTrue(safety["external_result_bearing_csv_accessed_accidentally"])
        self.assertFalse(safety["external_result_rows_or_values_used"])
        self.assertTrue(safety["exclude_external_file_from_all_v2_feature_and_evaluation_work"])

    def test_original_frozen_candidate_contract_is_still_the_only_candidate(self) -> None:
        self.assertEqual(
            self.audit["safety"]["frozen_candidate_sha256"],
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
        )
        self.assertEqual(
            self.candidate["artifact_sha256"],
            self.audit["safety"]["frozen_candidate_sha256"],
        )
        self.assertEqual(self.candidate["experiment_id"], "MARKET_ANCHOR_1X2_V2")
        self.assertEqual(len(self.candidate["features"]), 19)
        self.assertEqual(len(self.candidate["weights"]), 20)
        self.assertEqual(self.candidate["active_lambda"], 0.0)
        self.assertEqual(self.candidate["shadow_residual_lambda"], 1.0)
        self.assertFalse(self.candidate["stability_gate_passed"])

    def test_report_and_manifest_agree_on_hold(self) -> None:
        self.assertIn(self.audit["decision"], self.report)
        self.assertIn("HOLD — do not integrate", self.report)
        self.assertIn("source_before_quote", self.report)


if __name__ == "__main__":
    unittest.main()
