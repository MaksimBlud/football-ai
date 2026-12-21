from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research/source_audits/MARKET_ANCHOR_1X2_V2_SPORTS_DATA_VAULT_AUDIT_20261221.md"
MANIFEST = ROOT / "research/source_rights/sports_data_vault_v2_candidate_20261221.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
PROTOCOL = ROOT / "experiments/market_anchor_1x2_v2_protocol.json"


class SportsDataVaultV2AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = AUDIT.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        cls.protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))

    def test_candidate_remains_fail_closed_for_upstream_rights(self) -> None:
        self.assertEqual(
            self.manifest["decision"],
            "HOLD_FREE_SAMPLE_WINDOW_AND_UPSTREAM_RIGHTS_UNVERIFIED",
        )
        self.assertFalse(self.manifest["integration_allowed"])
        self.assertFalse(self.manifest["automated_capture_authorized"])
        self.assertFalse(self.manifest["frozen_inference_authorized"])
        self.assertFalse(self.manifest["ai_training_authorized"])
        self.assertFalse(self.manifest["rights"]["upstream_provider_rights_verified"])

    def test_free_sample_is_not_misrepresented_as_a_free_full_archive(self) -> None:
        source = self.manifest["source"]
        self.assertEqual(source["advertised_free_sample_window_days"], 7)
        self.assertEqual(source["full_archive_price_usd_one_off"], 99)
        self.assertEqual(source["monthly_plan_price_usd"], 10)
        self.assertTrue(self.manifest["coverage"]["full_current_season_archive_is_paid"])
        self.assertFalse(
            self.manifest["coverage"]["ten_match_and_venue_five_rolling_history_guaranteed_by_free_sample"]
        )

    def test_rights_and_provenance_limitations_are_explicit(self) -> None:
        rights = self.manifest["rights"]
        provenance = self.manifest["provenance"]
        self.assertTrue(rights["compiler_says_not_affiliated_with_or_licensed_by_upstream_sources"])
        self.assertFalse(rights["free_sample_specific_terms_separately_documented"])
        self.assertFalse(provenance["per_match_first_seen_timestamp_documented"])
        self.assertFalse(provenance["per_field_first_seen_timestamp_documented"])
        self.assertFalse(provenance["immutable_source_receipt_documented"])
        self.assertFalse(provenance["source_before_quote_provable_from_public_docs_alone"])
        self.assertTrue(provenance["local_raw_response_sha_receipt_possible_after_authorization"])

    def test_feature_parity_is_not_claimed_without_per_fixture_evidence(self) -> None:
        coverage = self.manifest["coverage"]
        self.assertTrue(coverage["match_statistics_families_advertised"])
        self.assertFalse(coverage["exact_original_v2_19_feature_mapping_verified"])
        self.assertFalse(coverage["serie_a_per_fixture_feature_completeness_verified"])

    def test_no_source_rows_or_model_data_were_accessed(self) -> None:
        safety = self.manifest["safety"]
        self.assertEqual(safety["provider_api_requests"], 0)
        self.assertEqual(safety["dataset_downloads"], 0)
        self.assertEqual(safety["supabase_source_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertFalse(safety["model_inference"])
        self.assertFalse(safety["model_refit"])
        self.assertFalse(safety["protected_2026_27_target_outcomes_read"])

    def test_original_frozen_candidate_and_protocol_are_unchanged(self) -> None:
        candidate = self.candidate
        self.assertEqual(candidate["experiment_id"], "MARKET_ANCHOR_1X2_V2")
        self.assertEqual(
            candidate["artifact_sha256"],
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
        )
        self.assertEqual(len(candidate["features"]), 19)
        self.assertEqual(len(candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in candidate["weights"]))
        self.assertEqual(candidate["active_lambda"], 0.0)
        self.assertEqual(candidate["shadow_residual_lambda"], 1.0)
        self.assertFalse(candidate["stability_gate_passed"])
        self.assertFalse(candidate["automatic_promotion"])
        self.assertFalse(self.protocol["decision_policy"]["automatic_promotion"])
        self.assertFalse(self.protocol["decision_policy"]["betting_enabled"])
        self.assertEqual(self.protocol["first_outcome_read_gate"]["completed_primary_events"], 30)


if __name__ == "__main__":
    unittest.main()
