"""Offline contract checks for the Football Soccer API source audit.

These tests do not call the provider, read Supabase, or access target outcomes.
"""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research/source_rights/footballsoccerapi_free_tier_20261209.json"
NOTE_PATH = ROOT / "research/FOOTBALLSOCCERAPI_FREE_TIER_AUDIT_20261209.md"
CANDIDATE_PATH = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
EXPECTED_CANDIDATE_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"


class FootballSoccerApiSourceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.candidate = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))
        cls.note = NOTE_PATH.read_text(encoding="utf-8")

    def test_audit_is_bound_to_unchanged_original_v2_candidate(self):
        self.assertEqual(self.manifest["candidate_sha256"], EXPECTED_CANDIDATE_SHA)
        self.assertEqual(self.candidate["artifact_sha256"], EXPECTED_CANDIDATE_SHA)
        self.assertEqual(self.manifest["frozen_contract"]["feature_count"], 19)
        self.assertEqual(self.manifest["frozen_contract"]["weights_shape"], [20, 2])
        self.assertEqual(self.manifest["frozen_contract"]["active_lambda"], 0.0)
        self.assertEqual(self.manifest["frozen_contract"]["shadow_lambda"], 1.0)
        self.assertFalse(self.manifest["frozen_contract"]["changed"])

    def test_free_plan_does_not_claim_historical_or_statistical_access(self):
        free = self.manifest["free_plan"]
        self.assertEqual(free["price"], 0)
        self.assertEqual(free["calls_per_day"], 50)
        self.assertEqual(free["date_window"], "YESTERDAY_ONLY")
        self.assertFalse(free["older_seasons"])
        self.assertFalse(free["dedicated_match_statistics_endpoint"])
        self.assertTrue(self.manifest["statistics_access"]["pricing_documentation_conflict"])

    def test_v2_integration_is_fail_closed(self):
        compatibility = self.manifest["v2_compatibility"]
        self.assertFalse(compatibility["exact_19_feature_coverage_verified"])
        self.assertFalse(compatibility["current_season_backfill_available_on_free_plan"])
        self.assertFalse(compatibility["eligible_for_v2_integration"])
        self.assertFalse(compatibility["eligible_for_prospective_cohort"])
        self.assertEqual(self.manifest["decision"], "HOLD")

    def test_provenance_limit_is_explicit(self):
        provenance = self.manifest["provenance"]
        self.assertTrue(provenance["response_data_as_of_available"])
        self.assertEqual(provenance["archive_rebuild_frequency"], "nightly")
        self.assertFalse(provenance["per_record_first_observed_timestamp_documented"])
        self.assertFalse(provenance["per_record_revision_timestamp_documented"])
        self.assertFalse(provenance["provider_first_publication_time_can_be_proven_from_current_docs"])

    def test_provider_terms_are_not_overstated(self):
        rights = self.manifest["rights"]
        self.assertTrue(rights["provider_terms_allow_models_and_research"])
        self.assertTrue(rights["provider_terms_allow_commercial_derived_products"])
        self.assertTrue(rights["provider_terms_allow_storage"])
        self.assertFalse(rights["bulk_archive_republication_allowed"])
        self.assertFalse(rights["upstream_field_level_rights_evidence"])

    def test_no_live_access_or_side_effect_is_claimed(self):
        safety = self.manifest["safety"]
        self.assertFalse(safety["account_created"])
        self.assertFalse(safety["api_key_created"])
        self.assertEqual(safety["api_requests"], 0)
        self.assertEqual(safety["data_downloads"], 0)
        self.assertEqual(safety["supabase_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["paid_provider_calls"], 0)
        self.assertFalse(safety["target_outcomes_read"])
        self.assertFalse(safety["target_outcomes_scored"])
        self.assertEqual(safety["production_pkl_changes"], 0)
        self.assertFalse(safety["main_changed"])
        self.assertFalse(safety["merge_performed"])

    def test_note_contains_official_evidence_and_hold_reason(self):
        self.assertIn("**HOLD", self.note)
        self.assertIn("https://footballsoccerapi.com/pricing", self.note)
        self.assertIn("https://footballsoccerapi.com/terms", self.note)
        self.assertIn("yesterday", self.note.lower())
        self.assertIn("source-before-quote", self.note.lower())


if __name__ == "__main__":
    unittest.main()
