"""Offline-only rights, coverage, and frozen-contract assertions for Open-Matchday."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research/source_rights/open_matchday_20261125.json"
CANDIDATE_PATH = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"

EXPECTED_FEATURES = (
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
)
EXPECTED_CANDIDATE_SHA = (
    "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
)


class OpenMatchdaySourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.candidate = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))

    def test_source_decision_is_fail_closed_hold(self):
        self.assertEqual(
            self.manifest["decision"],
            "HOLD_NONCOMMERCIAL_AND_UPSTREAM_RIGHTS_AND_FIELD_PROVENANCE_UNRESOLVED",
        )
        self.assertIs(self.manifest["rights"]["upstream_rights_cleared_for_private_ml_research"], False)
        self.assertIs(self.manifest["rights"]["upstream_rights_cleared_for_product_or_commercial_use"], False)

    def test_latest_upstream_repository_and_build_are_exactly_pinned(self):
        provider = self.manifest["provider"]
        self.assertEqual(provider["repository"], "oladeeayo/open-matchday")
        self.assertEqual(
            provider["reviewed_commit"],
            "50636d7ac71b48885728c395d62ecc861f0c5164",
        )
        self.assertEqual(provider["reviewed_commit_created_at_utc"], "2027-01-01T06:18:38Z")
        self.assertEqual(provider["build_generated_utc"], "2027-01-01T06:10:33Z")
        self.assertEqual(
            provider["build_summary_blob_sha1"],
            "ef1008d983c9c186e84c5c99be53a15703e198b2",
        )
        self.assertEqual(provider["readme_blob_sha1"], "a8767cabcfe8fb6c5e23ab2431cf3ec35dd61ab7")
        self.assertEqual(provider["data_dictionary_blob_sha1"], "640dc58c2de961afbdb9b3960a71216ecb230223")
        self.assertEqual(provider["disclaimer_blob_sha1"], "198a9cc33cfe25534213a38346d7f10e07e6a1a9")
        self.assertEqual(provider["league_index_blob_sha1"], "fb1ddee2044309015237e1a393c12f29bf65589c")

    def test_current_serie_a_catalogue_metadata_is_not_misrepresented_as_match_coverage(self):
        coverage = self.manifest["observed_serie_a_catalogue_metadata"]
        self.assertEqual(coverage["results_rows"], 160)
        self.assertEqual(coverage["fixtures_rows"], 220)
        self.assertEqual(coverage["latest_result_match_date"], "2026-12-20")
        self.assertEqual(coverage["errors_reported_by_build_summary"], [])
        self.assertEqual(coverage["warnings_reported_by_build_summary"], [])
        self.assertEqual(coverage["build_summary_corners_counter"], 0)
        self.assertIs(coverage["build_summary_corners_counter_semantics_verified"], False)
        self.assertIsNone(coverage["rows_with_corner_totals_reported_by_build_summary"])
        self.assertEqual(coverage["build_summary_flashscore_stats_counter"], 8)
        self.assertIs(coverage["build_summary_flashscore_stats_counter_semantics_verified"], False)
        self.assertEqual(coverage["readme_enrichment_sources"], ["ESPN", "FotMob", "Flashscore"])
        self.assertEqual(coverage["source_column_values"], ["openligadb", "fixturedl", "espn", "fd.co.uk", "soccerway"])
        self.assertIs(coverage["flashscore_in_source_column_values"], False)
        self.assertIs(coverage["fotmob_in_source_column_values"], False)
        self.assertIs(coverage["flashscore_in_disclaimer_provider_terms_table"], False)
        self.assertIs(coverage["fotmob_in_disclaimer_provider_terms_table"], False)
        self.assertIs(self.manifest["coverage"]["readme_enrichment_source_provenance_mismatch"], True)
        self.assertIs(self.manifest["coverage"]["exact_serie_a_per_match_field_coverage_verified"], False)
        self.assertIs(coverage["stable_match_id_in_results_schema"], False)

    def test_documented_coverage_is_not_misrepresented_as_exact_feature_coverage(self):
        coverage = self.manifest["coverage"]
        claims = coverage["readme_stat_claims"]
        self.assertIn("corners", claims["core_match_stats_claim"])
        self.assertEqual(claims["readme_enrichment_sources"], ["ESPN", "FotMob", "Flashscore"])
        self.assertEqual(claims["readme_competition_count_claim"], 147)
        self.assertEqual(claims["data_dictionary_results_schema_scope"], 75)
        self.assertIs(claims["counts_assumed_equivalent"], False)
        self.assertIs(claims["exact_serie_a_per_fixture_completeness_verified"], False)
        self.assertIs(coverage["row_level_source_column"], True)
        self.assertIs(coverage["source_column_is_field_level_provenance"], False)
        self.assertIs(coverage["fotmob_corner_source_documented_in_readme"], True)
        self.assertIs(coverage["fotmob_present_in_source_column_values"], False)
        self.assertIs(coverage["fotmob_present_in_disclaimer_provider_terms_table"], False)
        self.assertIs(coverage["flashscore_present_in_source_column_values"], False)
        self.assertIs(coverage["flashscore_present_in_disclaimer_provider_terms_table"], False)
        self.assertIs(coverage["readme_enrichment_source_provenance_mismatch"], True)
        self.assertIs(coverage["exact_serie_a_per_match_field_coverage_verified"], False)
        self.assertIs(coverage["frozen_v2_19_feature_parity_verified"], False)

    def test_noncommercial_compilation_and_upstream_rights_are_not_conflated(self):
        rights = self.manifest["rights"]
        self.assertEqual(rights["dataset_terms"], "Informational, research, educational, and non-commercial use only")
        self.assertIs(rights["commercial_use_permitted"], False)
        self.assertIs(rights["upstream_rights_cleared_for_private_ml_research"], False)
        self.assertIs(rights["upstream_rights_cleared_for_product_or_commercial_use"], False)
        self.assertIs(rights["fotmob_in_disclaimer_terms_table"], False)
        self.assertIs(rights["written_permission_for_private_raw_storage"], False)
        self.assertIs(rights["written_permission_for_model_training_or_evaluation"], False)
        self.assertIn("absent", rights["provider_terms_notes"]["FotMob"])
        self.assertIn("absent", rights["provider_terms_notes"]["Flashscore"])

    def test_no_upstream_first_seen_or_correction_clock_is_claimed(self):
        chronology = self.manifest["chronology"]
        self.assertIs(chronology["per_field_upstream_first_observed_timestamp"], False)
        self.assertIs(chronology["per_field_upstream_correction_timestamp"], False)
        self.assertIs(chronology["upstream_first_seen_before_quote_proof"], False)
        self.assertIs(chronology["local_project_source_before_quote_proof_possible_if_archived_before_quote"], True)
        self.assertIs(chronology["project_immutable_archive_implemented"], False)
        self.assertIs(chronology["source_before_quote_proven"], False)

    def test_exact_original_candidate_and_feature_order_are_unchanged(self):
        self.assertEqual(self.candidate["artifact_sha256"], EXPECTED_CANDIDATE_SHA)
        self.assertEqual(tuple(self.candidate["features"]), EXPECTED_FEATURES)
        self.assertEqual(len(self.candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in self.candidate["weights"]))
        self.assertEqual(self.candidate["active_lambda"], 0.0)
        self.assertEqual(self.candidate["shadow_residual_lambda"], 1.0)
        self.assertIs(self.candidate["stability_gate_passed"], False)
        self.assertEqual(self.manifest["model_contract"]["candidate_sha256"], EXPECTED_CANDIDATE_SHA)
        self.assertEqual(self.manifest["model_contract"]["feature_count"], 19)
        self.assertEqual(self.manifest["model_contract"]["weights_shape"], [20, 2])
        self.assertEqual(self.manifest["model_contract"]["active_lambda"], 0.0)
        self.assertEqual(self.manifest["model_contract"]["shadow_lambda"], 1.0)
        self.assertEqual(self.manifest["model_contract"]["historical_stability_gate"], "FAILED")
        self.assertEqual(self.manifest["model_contract"]["prospective_outcome_gate"], "CLOSED_0_OF_30")

    def test_no_source_capture_or_model_operation_is_authorized(self):
        safety = self.manifest["safety"]
        self.assertIs(safety["raw_dataset_downloaded"], False)
        self.assertIs(safety["raw_dataset_archived"], False)
        self.assertEqual(safety["raw_match_csv_downloads"], 0)
        self.assertEqual(safety["provider_api_calls"], 0)
        self.assertIs(safety["provider_metadata_only_reviewed"], True)
        self.assertIs(safety["supabase_access_for_this_source_audit"], False)
        self.assertEqual(safety["odds_values_read"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertEqual(safety["saved_quote_reads"], 0)
        self.assertEqual(safety["feature_builds"], 0)
        self.assertEqual(safety["inference_runs"], 0)
        self.assertIs(safety["protected_2026_27_outcomes_read"], True)
        self.assertIs(safety["protected_2026_27_outcome_values_used"], False)
        self.assertIs(safety["source_documentation_example_row_exposed"], True)
        self.assertIs(safety["source_documentation_example_row_values_used"], False)
        self.assertIs(safety["source_data_rows_opened"], False)
        self.assertIs(safety["training_or_refit"], False)
        self.assertEqual(safety["production_pkl_changes"], 0)
        self.assertEqual(safety["schedule_changes"], 0)
        self.assertEqual(safety["paid_provider_calls"], 0)
        self.assertIs(safety["automatic_promotion"], False)
        self.assertIs(safety["betting"], False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
