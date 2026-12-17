import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    (ROOT / "research/source_rights/football_soccer_api_free_tier_20261217.json").read_text(
        encoding="utf-8"
    )
)
CANDIDATE = json.loads(
    (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text(
        encoding="utf-8"
    )
)
AUDIT = (ROOT / "research/FOOTBALL_SOCCER_API_FREE_TIER_AUDIT_20261217.md").read_text(
    encoding="utf-8"
)


class FootballSoccerApiV2SourceAuditTests(unittest.TestCase):
    def test_candidate_remains_held_for_free_plan_statistics_gap(self):
        self.assertEqual(
            MANIFEST["decision"],
            "HOLD_FREE_PLAN_EXCLUDES_REQUIRED_STATISTICS_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED",
        )
        self.assertFalse(MANIFEST["integration_allowed"])
        self.assertFalse(MANIFEST["automated_capture_authorized"])
        self.assertFalse(MANIFEST["frozen_inference_authorized"])

    def test_free_plan_limits_are_conservative(self):
        free = MANIFEST["source"]["free_plan"]
        self.assertEqual(free["price_usd"], 0)
        self.assertEqual(free["calls_per_day"], 50)
        self.assertEqual(free["calls_per_minute"], 60)
        self.assertEqual(free["window"], "yesterday_only_utc")
        self.assertFalse(free["statistics_available"])
        self.assertFalse(free["prices_available"])
        self.assertFalse(free["older_seasons_available"])

    def test_endpoint_documentation_conflict_fails_closed(self):
        conflict = MANIFEST["source"]["documentation_conflict"]
        self.assertTrue(conflict["match_detail_page_claims_free_key"])
        self.assertTrue(conflict["match_detail_page_lists_team_figures"])
        self.assertTrue(conflict["pricing_page_excludes_statistics_from_free"])
        self.assertTrue(conflict["unresolved"])

    def test_no_point_in_time_receipt_is_claimed(self):
        provenance = MANIFEST["source"]["point_in_time_provenance"]
        self.assertTrue(provenance["global_meta_data_as_of_documented"])
        self.assertFalse(provenance["per_match_first_observed_at_documented"])
        self.assertFalse(provenance["per_field_first_observed_at_documented"])
        self.assertFalse(provenance["correction_or_revision_history_documented"])
        self.assertFalse(provenance["source_before_quote_provable"])

    def test_original_frozen_candidate_is_exact_and_unchanged(self):
        frozen = MANIFEST["original_v2_frozen_contract"]
        self.assertEqual(CANDIDATE["artifact_sha256"], frozen["candidate_artifact_sha256"])
        self.assertEqual(len(CANDIDATE["features"]), 19)
        self.assertEqual(len(CANDIDATE["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in CANDIDATE["weights"]))
        self.assertEqual(CANDIDATE["active_lambda"], 0)
        self.assertEqual(CANDIDATE["shadow_residual_lambda"], 1)
        self.assertFalse(CANDIDATE["stability_gate_passed"])
        self.assertFalse(CANDIDATE["automatic_promotion"])
        self.assertFalse(frozen["changed"])

    def test_rights_are_not_overstated(self):
        rights = MANIFEST["rights"]
        self.assertTrue(rights["provider_terms_allow_own_apps_and_commercial_use"])
        self.assertTrue(rights["acceptable_use_allows_models_research_and_storage"])
        self.assertFalse(rights["bulk_archive_redistribution_or_competing_feed_allowed"])
        self.assertFalse(rights["upstream_field_level_rights_and_lineage_mapped"])

    def test_no_live_or_production_action_was_performed(self):
        safety = MANIFEST["safety"]
        self.assertFalse(safety["account_created"])
        self.assertFalse(safety["api_key_created"])
        self.assertEqual(safety["api_requests_made"], 0)
        self.assertFalse(safety["source_data_downloaded"])
        self.assertFalse(safety["supabase_access"])
        self.assertFalse(safety["supabase_writes_or_ddl"])
        self.assertFalse(safety["protected_2026_27_target_outcomes_read"])
        self.assertFalse(safety["inference_or_training_performed"])
        self.assertFalse(safety["production_pkl_changed"])
        self.assertFalse(safety["schedule_changed"])

    def test_audit_note_records_the_controlling_conflict(self):
        self.assertIn("Decision: **HOLD", AUDIT)
        self.assertIn("statistics, prices and older seasons", AUDIT)
        self.assertIn("source-before-quote", AUDIT)
        self.assertIn("30-prospective-forecast target-outcome gate", AUDIT)


if __name__ == "__main__":
    unittest.main()
