"""Offline regression for the 11footy source-candidate audit; no source data is fetched."""
import json
from pathlib import Path
import unittest

MANIFEST = Path("research/source_rights/11footy_dataset.json")
NOTE = Path("research/11FOOTY_DATASET_SOURCE_AUDIT_20261213.md")
EXPECTED_FEATURES = {
    "diff_points_5", "diff_points_10", "diff_points_venue5",
    "diff_goals_for_5", "diff_goals_for_10",
    "diff_goals_against_5", "diff_goals_against_10",
    "diff_corners_for_5", "diff_corners_for_10",
    "diff_corners_against_5", "diff_corners_against_10",
    "diff_yellow_5", "diff_yellow_10",
    "diff_red_5", "diff_red_10",
    "diff_goals_for_venue5", "diff_goals_against_venue5",
    "diff_corners_for_venue5", "diff_corners_against_venue5",
}


class TestElevenFootySourceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_exact_frozen_v2_feature_surface_is_mapped_without_contract_change(self):
        mapping = self.audit["feature_coverage"]
        self.assertEqual(set(mapping), EXPECTED_FEATURES)
        self.assertEqual(len(mapping), 19)
        self.assertTrue(all(isinstance(value, str) and value for value in mapping.values()))

    def test_noncommercial_license_and_attribution_are_explicit(self):
        license_info = self.audit["license"]
        self.assertEqual(license_info["spdx"], "CC-BY-NC-4.0")
        self.assertFalse(license_info["commercial_use_permitted"])
        self.assertEqual(license_info["attribution_required"], "11footy")

    def test_stale_release_and_unresolved_provenance_keep_source_on_hold(self):
        self.assertEqual(self.audit["latest_release"]["tag"], "11footy-2026-11-10")
        self.assertEqual(self.audit["release_age_calendar_days"], 32)
        self.assertEqual(self.audit["access_decision"]["status"], "HOLD_NONCOMMERCIAL_AND_PROVENANCE_REVIEW")
        self.assertFalse(self.audit["access_decision"]["approved_for_live_capture"])
        self.assertFalse(self.audit["access_decision"]["approved_for_current_form_inference"])
        self.assertFalse(self.audit["provenance"]["upstream_provider_names_disclosed"])
        self.assertFalse(self.audit["integrity"]["signature_verified"])

    def test_audit_did_not_open_data_assets_or_protected_outcomes(self):
        access = self.audit["data_access"]
        self.assertFalse(access["dataset_assets_downloaded"])
        self.assertFalse(access["protected_2026_27_match_outcomes_read"])
        self.assertEqual(access["supabase_writes"], 0)
        self.assertEqual(access["supabase_ddl"], 0)
        self.assertEqual(access["paid_provider_requests"], 0)

    def test_research_note_exists_and_does_not_claim_source_admission(self):
        note = NOTE.read_text(encoding="utf-8")
        self.assertIn("**HOLD for the original MARKET_ANCHOR_1X2_V2 current-form pipeline.**", note)
        self.assertIn("no dataset asset was downloaded", note)
        self.assertIn("no source-before-quote attestation is claimed", note)


if __name__ == "__main__":
    unittest.main()
