from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "research" / "source_rights" / "lega_serie_a_sdp_v2_candidate_20261220.json"
REPORT = ROOT / "research" / "LEGA_SERIE_A_SDP_V2_SOURCE_AUDIT_20261220.md"


class LegaSerieASdpV2SourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")

    def test_candidate_is_hold_and_not_authorized(self):
        self.assertEqual(
            self.audit["decision"],
            "HOLD_OFFICIAL_DATA_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED",
        )
        rights = self.audit["rights"]
        self.assertFalse(rights["public_api_permission_for_automated_capture_verified"])
        self.assertFalse(rights["private_raw_retention_permission_verified"])
        self.assertFalse(rights["internal_model_inference_permission_verified"])
        self.assertFalse(rights["ai_training_permission_verified"])
        self.assertFalse(rights["commercial_use_permission_verified"])
        self.assertEqual(rights["authorization_status"], "NOT_ESTABLISHED")
        self.assertFalse(rights["written_provider_permission_obtained"])
        self.assertFalse(rights["upstream_opta_rights_chain_verified"])
        self.assertFalse(rights["legal_conclusion_claimed"])

    def test_mit_repository_license_is_not_an_upstream_data_license(self):
        repo = self.audit["repository_documentation"]
        self.assertEqual(repo["repository_license"], "MIT")
        self.assertIn("not Lega Serie A or Opta data", repo["repository_license_scope"])
        self.assertEqual(repo["api_documentation_type"], "third-party reverse-engineered note")
        self.assertFalse(self.audit["source"]["official_api_data_terms_found"])
        self.assertFalse(self.audit["source"]["official_api_data_license_found"])

    def test_documented_endpoints_do_not_prove_team_match_stat_parity(self):
        repo = self.audit["repository_documentation"]
        coverage = self.audit["feature_coverage"]
        self.assertIn("season matches", repo["documented_endpoints"])
        self.assertIn("season player statistics", repo["documented_endpoints"])
        self.assertFalse(repo["documented_match_level_team_corners"])
        self.assertFalse(repo["documented_match_level_team_cards"])
        self.assertFalse(repo["documented_per_match_team_stat_schema"])
        self.assertFalse(coverage["exact_original_19_feature_parity_verified"])
        self.assertFalse(coverage["six_corner_derived_features_documented"])
        self.assertFalse(coverage["match_level_card_inputs_documented"])
        self.assertTrue(coverage["season_player_aggregates_are_not_a_substitute_for_team_rolling_match_features"])

    def test_source_before_quote_is_not_proven(self):
        provenance = self.audit["provenance"]
        self.assertFalse(provenance["per_match_first_observed_timestamp_documented"])
        self.assertFalse(provenance["per_field_first_observed_timestamp_documented"])
        self.assertFalse(provenance["correction_or_revision_history_documented"])
        self.assertFalse(provenance["immutable_source_revision_or_receipt_documented"])
        self.assertFalse(provenance["provider_sha_or_signed_receipt_documented"])
        self.assertFalse(provenance["source_before_quote_provable"])

    def test_official_rights_reservation_is_recorded_without_overstating_legal_scope(self):
        rights = self.audit["rights"]
        self.assertTrue(rights["official_data_rights_documents_reviewed"])
        self.assertEqual(rights["official_data_clause"], "2.2(ii)")
        self.assertEqual(
            rights["sports_betting_data_rights_reserved_category"],
            "Data, Tracking Data and editorial products",
        )
        self.assertFalse(rights["legal_conclusion_claimed"])
        self.assertIn("separate written agreement", rights["official_data_clause_summary"])

    def test_frozen_original_v2_contract_is_pinned(self):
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
        self.assertFalse(contract["prospective_target_outcome_gate_open"])
        self.assertEqual(contract["prospective_target_outcome_gate_completed"], 0)

    def test_no_external_or_protected_data_was_accessed(self):
        execution = self.audit["execution"]
        self.assertFalse(execution["account_created"])
        self.assertFalse(execution["api_key_requested_or_created"])
        self.assertEqual(execution["api_requests_made"], 0)
        self.assertFalse(execution["source_data_downloaded"])
        self.assertFalse(execution["supabase_access"])
        self.assertEqual(execution["supabase_writes"], 0)
        self.assertEqual(execution["supabase_ddl"], 0)
        self.assertFalse(execution["protected_2026_27_target_outcomes_read"])
        self.assertFalse(execution["feature_calculation"])
        self.assertFalse(execution["inference"])
        self.assertFalse(execution["training_or_refit"])
        self.assertFalse(execution["production_pkl_changed"])
        self.assertFalse(execution["main_updated"])
        self.assertFalse(execution["merged"])

    def test_report_contains_official_and_third_party_sources(self):
        for url in (
            "https://img.legaseriea.it/vimages/64ca8e48/INTERNATIONAL%20MEDIA%20RIGHTS_GENERAL%20TERMS%20AND%20CONDITIONS%20OF%20THE%20LICENSE%20AGREEMENT.pdf",
            "https://img.legaseriea.it/vimages/64cd3abd/SPORTS%20BETTING%20AND%20DATA%20RIGHTS_GENERAL%20TERMS%20AND%20CONDITIONS%20OF%20THE%20LICENSE%20AGREEMENT.pdf",
            "https://github.com/DanielTomaro13/football-invincibles",
            "https://github.com/DanielTomaro13/football-invincibles/blob/main/SERIE_A_API.md",
            "https://github.com/DanielTomaro13/football-invincibles/blob/main/LICENSE",
        ):
            self.assertIn(url, self.report)
        self.assertIn("Unauthenticated HTTP access is a technical property", self.report)
        self.assertIn("No API request or data download was made", self.report)
        self.assertIn("HOLD", self.report)


    def test_current_2025_26_2026_27_official_package_is_not_public_api_permission(self):
        rights = self.audit["rights"]
        self.assertTrue(rights["current_2025_26_2026_27_license_document_reviewed"])
        self.assertTrue(rights["current_season_reserved_data_commercialization_clause"])
        self.assertTrue(rights["current_season_scouting_data_package_listed"])
        self.assertFalse(rights["current_season_package_public_api_permission_verified"])
        self.assertIn("licensed B2B database", rights["current_season_scouting_data_package_scope"])
        self.assertIn(
            "https://img.legaseriea.it/vimages/68873873/Contratto%20di%20Licenza%20Pacchetto%20non%20esclusivo%20stagioni%202025-26%20e%202026-27.pdf",
            self.audit["official_sources"],
        )
        self.assertIn("Current 2025/26–2026/27 official package evidence", self.report)


if __name__ == "__main__":
    unittest.main()
