from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research/source_audits/MARKET_ANCHOR_1X2_V2_OPENPLAY_HISTORICAL_AUDIT_20261231.md"
MANIFEST = ROOT / "research/source_rights/openplay_historical_v2_candidate_20261231.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
PROTOCOL = ROOT / "experiments/market_anchor_1x2_v2_protocol.json"
WORKFLOW = ROOT / ".github/workflows/market-anchor-v2-openplay-historical-source-audit.yml"

EXPECTED_CANDIDATE_SHA256 = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
EXPECTED_FEATURES = [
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


class OpenPlayV2HistoricalAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = AUDIT.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        cls.protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_publisher_license_is_recorded_but_upstream_rights_remain_hold(self) -> None:
        source = self.manifest["source"]
        rights = self.manifest["rights"]
        self.assertEqual(self.manifest["decision"], "HOLD_UPSTREAM_RIGHTS_CHAIN_AND_2026_27_COVERAGE_UNVERIFIED")
        self.assertEqual(source["publisher_declared_data_license"], "CC-BY-4.0")
        self.assertTrue(rights["publisher_declares_cc_by_4_0"])
        self.assertTrue(rights["upstream_source_identified"])
        self.assertTrue(rights["maintainer_claims_cc_by_commercial_reuse"])
        self.assertFalse(rights["rights_holder_permission_confirmed"])
        self.assertFalse(rights["rights_chain_independently_verified"])
        self.assertFalse(rights["upstream_source_and_rights_verified"])
        self.assertFalse(rights["license_scope_to_upstream_source_verified"])
        self.assertTrue(rights["written_clarification_required_before_integration"])
        self.assertFalse(self.manifest["integration_allowed"])
        self.assertFalse(self.manifest["automated_capture_authorized"])

    def test_snapshot_is_historical_and_does_not_cover_2026_27(self) -> None:
        source = self.manifest["source"]
        self.assertTrue(source["historical_snapshot_only"])
        self.assertFalse(source["live_feed"])
        self.assertEqual(source["latest_season_documented"], "2025/26")
        self.assertFalse(source["season_2026_27_included"])
        self.assertEqual(source["serie_a_matches_played_documented"], 4561)
        self.assertEqual(source["serie_a_matches_with_event_data_documented"], 4549)
        self.assertEqual(source["serie_a_event_coverage_pct_documented"], 99.74)

    def test_documented_statistics_are_not_mistaken_for_exact_v2_parity(self) -> None:
        features = self.manifest["feature_coverage"]
        fields = set(features["team_match_stats_fields_documented"])
        self.assertTrue(features["team_match_stats_table_documented"])
        self.assertTrue(features["league_report_layer_documented"])
        self.assertTrue({"goals_for", "goals_against", "corners_taken"} <= fields)
        self.assertTrue({"yellow_cards", "second_yellows", "red_cards"} <= fields)
        self.assertTrue(features["points_derivable_from_goals_as_candidate_mapping"])
        self.assertEqual(features["yellow_cards_candidate_mapping"], "yellow_cards")
        self.assertEqual(features["red_cards_candidate_mapping"], "red_cards + second_yellows")
        self.assertFalse(features["yellow_red_exact_mapping_verified"])
        self.assertFalse(features["card_semantics_parity_verified"])
        self.assertFalse(features["all_19_feature_fields_exactly_mapped"])
        self.assertFalse(features["original_19_feature_contract_satisfied"])
        self.assertFalse(features["zero_imputation_or_feature_substitution_allowed"])

    def test_release_hashes_are_advertised_but_not_locally_verified(self) -> None:
        source = self.manifest["source"]
        provenance = self.manifest["data_provenance"]
        self.assertTrue(source["release_sha256_manifest_published"])
        self.assertFalse(source["local_release_asset_downloaded"])
        self.assertFalse(source["local_release_asset_sha256_verified"])
        self.assertTrue(provenance["release_level_sha256_available"])
        self.assertFalse(provenance["project_source_before_quote_proven"])

    def test_repository_identity_and_first_seen_provenance_are_unresolved(self) -> None:
        source = self.manifest["source"]
        provenance = self.manifest["data_provenance"]
        self.assertTrue(source["repository_identity_mismatch_requires_maintainer_confirmation"])
        self.assertFalse(source["canonical_release_repository_verified"])
        self.assertTrue(provenance["matches_table_has_source_url_field"])
        self.assertTrue(provenance["matches_table_has_scraped_at_field"])
        self.assertFalse(provenance["per_field_first_seen_timestamp_documented"])
        self.assertFalse(provenance["immutable_per_match_source_receipt_documented"])
        self.assertFalse(provenance["correction_history_documented"])


    def test_license_identifies_whoscored_opta_but_does_not_prove_rights_holder_permission(self) -> None:
        source = self.manifest["source"]
        rights = self.manifest["rights"]
        self.assertEqual(source["upstream_source_name"], "WhoScored.com public match pages")
        self.assertEqual(source["upstream_feed_name"], "Opta feed (Stats Perform)")
        self.assertTrue(source["publisher_disclaims_affiliation_or_endorsement"])
        self.assertEqual(source["license_file_url"], "https://github.com/lmmaster/openplay/blob/main/LICENSE")
        self.assertEqual(source["license_file_git_blob_sha"], "142fa4ff0698664de7f81c37d8587f7e34d5f8a5")
        self.assertEqual(source["license_file_declared_data_license"], "CC-BY-4.0")
        self.assertTrue(source["publisher_claims_commercial_reuse_with_attribution"])
        self.assertTrue(rights["upstream_source_identified"])
        self.assertFalse(rights["rights_holder_permission_confirmed"])
        self.assertFalse(rights["rights_chain_independently_verified"])
        self.assertFalse(rights["license_scope_to_upstream_source_verified"])

    def test_official_football_data_second_yellow_note_does_not_complete_openplay_parity(self) -> None:
        provenance = self.manifest["data_provenance"]
        features = self.manifest["feature_coverage"]
        self.assertEqual(provenance["football_data_notes_url"], "https://football-data.co.uk/notes.txt")
        self.assertTrue(provenance["football_data_european_initial_yellow_included_in_hy"])
        self.assertFalse(provenance["openplay_card_mapping_to_hy_hr_verified"])
        self.assertFalse(features["yellow_red_exact_mapping_verified"])
        self.assertFalse(features["card_semantics_parity_verified"])

    def test_original_candidate_and_30_event_gate_are_unchanged(self) -> None:
        self.assertEqual(self.candidate["artifact_sha256"], EXPECTED_CANDIDATE_SHA256)
        self.assertEqual(self.candidate["features"], EXPECTED_FEATURES)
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

    def test_no_download_provider_call_outcome_read_or_model_execution(self) -> None:
        safety = self.manifest["authorization_and_safety"]
        self.assertEqual(safety["supabase_candidate_reads"], 0)
        self.assertEqual(safety["project_pre_match_timestamp_queries"], 5)
        self.assertEqual(safety["project_schema_metadata_queries"], 1)
        self.assertTrue(safety["project_pre_match_timestamp_only"])
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertEqual(safety["paid_provider_calls"], 0)
        self.assertEqual(safety["free_provider_calls"], 0)
        self.assertEqual(safety["dataset_downloads"], 0)
        self.assertFalse(safety["protected_2026_27_target_outcomes_read"])
        self.assertFalse(safety["model_inference_performed"])
        self.assertFalse(safety["model_training_or_refit_performed"])
        self.assertFalse(safety["candidate_or_protocol_changed"])
        self.assertFalse(safety["production_pkl_changed"])


    def test_release_coverage_denominators_are_not_assumed_equivalent(self) -> None:
        source = self.manifest["source"]
        self.assertEqual(source["all_competitions_matches_played_documented"], 26575)
        self.assertEqual(source["all_competitions_matches_with_events_documented"], 26536)
        self.assertEqual(source["all_competitions_matches_parquet_rows_documented"], 26547)
        self.assertEqual(source["all_competitions_team_match_stats_rows_documented"], 53094)
        self.assertEqual(source["all_competitions_played_minus_matches_parquet_rows"], 28)
        self.assertEqual(source["all_competitions_matches_parquet_minus_event_coverage_rows"], 11)
        self.assertEqual(source["all_competitions_played_minus_event_coverage_rows"], 39)
        self.assertTrue(source["coverage_denominator_reconciliation_required"])
        self.assertTrue(source["known_gaps_csv_contains_home_score_and_away_score_fields"])
        self.assertFalse(source["known_gaps_csv_downloaded"])


    def test_default_reader_repository_is_unresolvable_without_override(self) -> None:
        source = self.manifest["source"]
        self.assertEqual(source["reader_default_repository_http_status"], 404)
        self.assertEqual(source["inspected_readme_repository_http_status"], 200)
        self.assertEqual(source["inspected_readme_repository_license_spdx"], "NOASSERTION")
        self.assertFalse(source["reader_default_download_would_resolve"])
        self.assertTrue(source["reader_override_required"])
        self.assertEqual(source["reader_override_candidate"], "lmmaster/openplay")


    def test_documented_release_tag_is_not_currently_discoverable(self) -> None:
        source = self.manifest["source"]
        self.assertEqual(source["reader_expected_release_tag"], "data-v0.1.0")
        self.assertEqual(source["inspected_readme_release_lookup_http_status"], 404)
        self.assertEqual(source["inspected_readme_release_list_count"], 0)
        self.assertFalse(source["reader_override_release_available"])
        self.assertFalse(source["documented_release_assets_discoverable"])

    def test_audit_workflow_is_offline_only_and_has_no_schedule(self) -> None:
        self.assertIn("Documentation and offline contract tests", self.audit)
        self.assertIn("https://github.com/lmmaster/openplay", self.audit)
        self.assertIn("WhoScored.com", self.audit)
        self.assertIn("Opta feed (Stats Perform)", self.audit)
        self.assertIn("https://github.com/lmmaster/openplay/blob/main/DATA_DICTIONARY.md", self.audit)
        self.assertIn("research/v2-openplay-historical-source-audit-20261231-run11", self.workflow)
        for forbidden in (
            "SUPABASE_URL",
            "SUPABASE_KEY",
            "STRIKERAPI",
            "requests.get",
            "curl ",
            "wget ",
            "schedule:",
            "workflow_dispatch:",
        ):
            self.assertNotIn(forbidden, self.workflow)


if __name__ == "__main__":
    unittest.main()
