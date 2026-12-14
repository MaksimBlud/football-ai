import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    (ROOT / "research/source_rights/pitchapi_free_tier_20261210.json").read_text(encoding="utf-8")
)
NOTE = (ROOT / "research/PITCHAPI_FREE_SERIE_A_SOURCE_AUDIT_20261210.md").read_text(encoding="utf-8")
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


class PitchApiV2SourceAuditTests(unittest.TestCase):
    def test_decision_is_hold(self):
        self.assertEqual(
            MANIFEST["decision"],
            "HOLD_UPSTREAM_RIGHTS_AND_PER_MATCH_STAT_CONTRACT_AND_PROVENANCE_UNVERIFIED",
        )

    def test_frozen_candidate_and_lambda_contract_are_unchanged(self):
        self.assertEqual(
            MANIFEST["candidate_sha256"],
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
         )
        frozen = MANIFEST["frozen_contract"]
        self.assertEqual(frozen["feature_count"], 19)
        self.assertEqual(frozen["weights_shape"], [20, 2])
        self.assertEqual(frozen["active_lambda"], 0)
        self.assertEqual(frozen["shadow_lambda"], 1)
        self.assertFalse(frozen["changed"])
        self.assertFalse(frozen["automatic_promotion"])

    def test_feature_mapping_preserves_exact_original_order(self):
        mapping = MANIFEST["v2_feature_mapping"]
        self.assertEqual(mapping["ordered_features"], EXPECTED_FEATURES)
        classified = (
            mapping["potential_input_basis_if_final_status_and_score_semantics_are_verified"]
            + mapping["potential_but_unverified"]
            + mapping["unverified_match_stat_keys"]
        )
        self.assertCountEqual(classified, EXPECTED_FEATURES)
        self.assertEqual(len(classified), 19)
        self.assertFalse(mapping["all_19_feature_coverage_confirmed"])
        self.assertFalse(mapping["match_status_final_semantics_verified"])

    def test_free_plan_window_and_limits_are_documented(self):
        plan = MANIFEST["free_plan"]
        self.assertEqual(plan["price"], 0)
        self.assertFalse(plan["requires_card"])
        self.assertFalse(plan["expires"])
        self.assertEqual(plan["requests_per_day"], 15000)
        self.assertEqual(plan["requests_per_minute"], 600)
        self.assertEqual(plan["free_seasons_europe"], ["2025/2026", "2026/2027"])
        self.assertFalse(plan["older_seasons"])
        self.assertFalse(plan["bulk_exports"])

    def test_rights_do_not_claim_upstream_ownership_or_chain(self):
        terms = next(x for x in MANIFEST["official_evidence"] if x["page"] == "terms")
        about = next(x for x in MANIFEST["official_evidence"] if x["page"] == "about and data origin")
        self.assertTrue(any("no ownership over third-party" in c for c in terms["claims"]))
        self.assertTrue(any("does not identify upstream" in c for c in terms["claims"]))
        self.assertTrue(any("does not name the upstream" in c for c in about["claims"]))

    def test_corners_and_card_conventions_remain_unverified(self):
        mapping = MANIFEST["v2_feature_mapping"]
        self.assertEqual(len(mapping["unverified_match_stat_keys"]), 6)
        self.assertEqual(len(mapping["potential_but_unverified"]), 4)
        self.assertFalse(mapping["second_yellow_semantics_verified"])
        openapi = next(x for x in MANIFEST["official_evidence"] if x["page"] == "OpenAPI 3.1")
        self.assertTrue(any("does not enumerate" in c for c in openapi["claims"]))

    def test_project_receipt_sha_can_prove_custody_but_not_provider_first_seen(self):
        provenance = MANIFEST["provenance"]
        self.assertTrue(provenance["local_received_at_utc_and_raw_sha256_can_prove_project_custody_before_a_later_quote"])
        self.assertFalse(provenance["provider_per_record_first_observed_timestamp_documented"])
        self.assertFalse(provenance["provider_per_record_revision_timestamp_documented"])
        self.assertFalse(provenance["upstream_event_feed_supplier_named"])
        self.assertFalse(provenance["immutable_private_storage_and_source_before_quote_runtime_proof"])

    def test_audit_performed_no_live_or_mutating_operations(self):
        safety = MANIFEST["safety"]
        for key in (
            "account_or_key_created", "api_requests_made", "data_downloaded",
            "paid_plan_or_upgrade_used", "supabase_reads", "supabase_writes",
            "supabase_ddl", "protected_2026_27_target_outcomes_read",
            "model_inference_or_training", "production_pkl_changed",
            "candidate_or_weights_changed", "schedule_or_cron_changed",
            "main_changed", "merge_performed",
        ):
            self.assertFalse(safety[key], key)
        self.assertEqual(safety["the_odds_api_calls"], 0)


    def test_december_14_terms_refresh_keeps_upstream_rights_on_hold(self):
        self.assertEqual(MANIFEST["reviewed_on_utc"], "2026-12-14")
        delta = MANIFEST["review_delta_2026_12_14"]
        self.assertEqual(delta["terms_last_updated"], "2026-12-11")
        self.assertTrue(delta["provider_terms_allow_commercial_use_of_returned_data"])
        self.assertTrue(delta["provider_terms_allow_redistribution_of_returned_data"])
        self.assertTrue(delta["provider_disclaims_ownership_of_third_party_competition_data"])
        self.assertFalse(delta["upstream_supplier_and_sublicensing_rights_confirmed"])
        self.assertEqual(
            delta["decision_unchanged"],
            "HOLD_UPSTREAM_RIGHTS_AND_PER_MATCH_STAT_CONTRACT_AND_PROVENANCE_UNVERIFIED",
        )

    def test_free_plan_does_not_cover_six_prior_seasons_for_stability(self):
        plan = MANIFEST["free_plan"]
        self.assertEqual(plan["free_current_and_previous_seasons"], 2)
        self.assertEqual(plan["stability_gate_required_prior_seasons"], 6)
        self.assertFalse(plan["can_supply_six_prior_seasons_for_stability"])

    def test_current_match_stats_schema_does_not_guarantee_corners_or_final_status(self):
        mapping = MANIFEST["v2_feature_mapping"]
        self.assertFalse(mapping["match_stats_keys_enumerated"])
        self.assertFalse(mapping["match_stats_values_typed_numeric"])
        self.assertFalse(mapping["corner_stat_key_guaranteed"])
        self.assertFalse(mapping["per_fixture_stat_completeness_verified"])
        self.assertFalse(mapping["match_status_final_semantics_verified"])
        self.assertFalse(mapping["all_19_feature_coverage_confirmed"])

    def test_note_explains_hold_and_next_proofs(self):
        self.assertIn("HOLD", NOTE)
        self.assertIn("upstream", NOTE.lower())
        self.assertIn("source-before-quote", NOTE)
        self.assertIn("not necessarily a match that it has finished", NOTE)
        self.assertIn("19", NOTE)
        self.assertIn("30-primary-completed-event", NOTE)
        self.assertIn("HUMAN-MERGE", NOTE)
        self.assertIn("11 December 2026", NOTE)
        self.assertIn("2026-12-14", NOTE)
        self.assertIn("six prior seasons", NOTE)


if __name__ == "__main__":
    unittest.main()
