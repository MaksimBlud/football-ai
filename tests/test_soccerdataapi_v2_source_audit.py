from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "research" / "source_rights" / "soccerdataapi_v2_candidate_20261218.json"
REPORT = ROOT / "research" / "SOCCERDATAAPI_V2_SOURCE_AUDIT_20261218.md"


class SoccerdataApiV2SourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")

    def test_candidate_is_hold_and_not_authorized_for_capture(self) -> None:
        self.assertEqual(
            self.audit["decision"],
            "HOLD_WRITTEN_PERMISSION_SCHEMA_AND_PROVENANCE_REQUIRED",
        )
        rights = self.audit["rights"]
        self.assertFalse(rights["terms_identify_automated_retrieval_without_written_permission_as_allowed"])
        self.assertTrue(rights["terms_prohibit_bots_or_scripts"])
        self.assertTrue(rights["terms_prohibit_systematic_retrieval_without_written_permission"])
        self.assertFalse(rights["express_written_permission_obtained"])
        self.assertIsNone(rights["private_raw_retention_authorization"])
        self.assertIsNone(rights["internal_model_inference_authorization"])
        self.assertIsNone(rights["ai_training_authorization"])
        self.assertFalse(rights["upstream_field_level_rights_verified"])

    def test_free_plan_marketing_claims_do_not_prove_serie_a_statistics(self) -> None:
        plan = self.audit["public_plan_claims"]
        self.assertEqual(plan["free_price_usd_per_month"], 0)
        self.assertEqual(plan["requests_per_day"], 75)
        self.assertEqual(plan["homepage_headline_starting_price_usd_per_month"], 14)
        self.assertTrue(plan["detailed_free_plan_claimed"])
        self.assertTrue(plan["detailed_free_plan_no_credit_card_required"])
        self.assertTrue(plan["homepage_pricing_claims_discrepancy"])
        self.assertTrue(plan["all_leagues_claimed"])
        self.assertEqual(plan["historical_data_up_to_years_claimed"], 7)
        self.assertFalse(plan["serie_a_statistics_entitlement_verified"])
        self.assertFalse(plan["exact_19_feature_coverage_verified"])
        self.assertFalse(plan["historical_match_statistics_coverage_verified"])

    def test_documentation_does_not_prove_point_in_time_provenance(self) -> None:
        provenance = self.audit["documentation_and_provenance"]
        self.assertEqual(provenance["api_docs_last_updated"], "2023-10-10")
        self.assertFalse(provenance["documented_match_statistics_schema_for_required_fields"])
        self.assertFalse(provenance["per_match_first_observed_timestamp_documented"])
        self.assertFalse(provenance["per_field_first_observed_timestamp_documented"])
        self.assertFalse(provenance["correction_or_revision_history_documented"])
        self.assertFalse(provenance["immutable_source_revision_or_receipt_documented"])
        self.assertFalse(provenance["source_before_quote_provable"])

    def test_successor_statpal_is_not_a_permanent_free_or_authorized_source(self) -> None:
        successor = self.audit["successor_statpal"]
        self.assertEqual(successor["terms_effective_date"], "2025-01-22")
        plan = successor["plan_marketing"]
        self.assertFalse(plan["permanent_free_plan_claimed"])
        self.assertEqual(plan["free_trial_days"], 14)
        self.assertTrue(plan["card_charged_after_trial_unless_cancelled"])
        self.assertEqual(plan["listed_starter_price_usd_per_month"], 29)
        self.assertEqual(plan["listed_all_sports_price_usd_per_month"], 129)
        self.assertFalse(plan["exact_serie_a_statistics_entitlement_verified"])
        rights = successor["rights"]
        self.assertTrue(rights["systematic_retrieval_without_written_permission_prohibited"])
        self.assertTrue(rights["unauthorized_automated_systems_scrapers_offline_readers_prohibited"])
        self.assertTrue(rights["revenue_generating_commercial_or_personal_benefit_use_prohibited"])
        self.assertFalse(rights["express_written_permission_obtained"])

    def test_service_transition_is_recorded_as_a_continuity_risk(self) -> None:
        transition = self.audit["service_transition"]
        self.assertTrue(transition["migration_to_statpal_announced"])
        self.assertEqual(
            transition["existing_customers_legacy_access_until_utc"],
            "2027-01-01",
        )
        self.assertFalse(transition["durable_new_customer_access_verified"])

    def test_original_v2_contract_is_pinned_and_unchanged(self) -> None:
        contract = self.audit["v2_contract"]
        self.assertEqual(
            contract["candidate_artifact_sha256"],
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
        )
        self.assertEqual(contract["feature_count"], 19)
        self.assertEqual(contract["weights_shape"], [20, 2])
        self.assertEqual(contract["training_rows"], 3799)
        self.assertEqual(contract["active_lambda"], 0)
        self.assertEqual(contract["shadow_residual_lambda"], 1)
        self.assertFalse(contract["stability_gate_passed"])
        self.assertEqual(contract["prospective_target_outcome_gate_minimum_completed_forecasts"], 30)

    def test_audit_performed_no_provider_or_protected_data_access(self) -> None:
        execution = self.audit["execution"]
        self.assertFalse(execution["account_created"])
        self.assertFalse(execution["api_key_requested_or_created"])
        self.assertEqual(execution["api_requests_made"], 0)
        self.assertFalse(execution["source_data_downloaded"])
        self.assertFalse(execution["protected_2026_27_target_outcomes_read"])
        self.assertFalse(execution["feature_calculation"])
        self.assertFalse(execution["inference"])
        self.assertFalse(execution["training_or_refit"])
        self.assertEqual(execution["supabase_writes"], 0)
        self.assertEqual(execution["supabase_ddl"], 0)
        self.assertFalse(execution["production_pkl_changed"])
        self.assertFalse(execution["schedule_changed"])

    def test_report_contains_official_sources_and_explicit_hold_boundary(self) -> None:
        for url in (
            "https://www.soccerdataapi.com/",
            "https://www.soccerdataapi.com/docs/",
            "https://www.soccerdataapi.com/coverage/",
            "https://www.soccerdataapi.com/terms-of-service/",
            "https://statpal.io/",
            "https://statpal.io/tos/",
            "https://statpal.io/quick-start-tutorial/",
        ):
            self.assertIn(url, self.report)
        self.assertIn("HOLD", self.report)
        self.assertIn("homepage hero simultaneously says plans start at $14/month", self.report)
        self.assertIn("source-before-quote is not established", self.report)
        self.assertIn("No account/key, API request, source-data download", self.report)
        self.assertIn("StatPal is not an admissible free replacement", self.report)


if __name__ == "__main__":
    unittest.main()
