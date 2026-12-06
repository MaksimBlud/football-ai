import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research" / "source_rights" / "11footy_dataset_20261201.json"


class Test11FootySourceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_candidate_remains_fail_closed(self):
        item = self.manifest
        self.assertEqual(item["decision"], "HOLD_UNATTRIBUTED_UPSTREAMS_NONCOMMERCIAL_LICENSE_AND_NO_SEASON_SLICE")
        self.assertFalse(item["integration_allowed"])
        self.assertFalse(item["automated_capture_authorized"])
        self.assertFalse(item["frozen_inference_authorized"])
        self.assertFalse(item["rights"]["upstream_rights_cleared"])
        self.assertFalse(item["rights"]["internal_ai_ml_research_scope_explicitly_granted"])

    def test_license_and_provenance_limitations_are_explicit(self):
        item = self.manifest
        self.assertEqual(item["rights"]["dataset_license"], "CC BY-NC 4.0")
        self.assertTrue(item["rights"]["attribution_required"])
        self.assertFalse(item["rights"]["commercial_use_permitted"])
        self.assertFalse(item["provenance"]["provider_names_documented"])
        self.assertFalse(item["provenance"]["per_match_first_observed_timestamp_documented"])
        self.assertFalse(item["provenance"]["per_field_correction_timestamp_documented"])
        self.assertFalse(item["provenance"]["source_before_quote_proven"])

    def test_no_protected_season_data_was_opened(self):
        item = self.manifest
        self.assertFalse(item["release"]["season_sliced_release"])
        self.assertFalse(item["release"]["current_2026_27_rows_inspected"])
        self.assertFalse(item["release"]["data_assets_downloaded"])
        self.assertFalse(item["safety"]["protected_2026_27_outcomes_read"])
        self.assertFalse(item["safety"]["feature_calculation"])
        self.assertFalse(item["safety"]["inference"])

    def test_original_frozen_v2_contract_is_only_recorded_not_changed(self):
        item = self.manifest["frozen_model"]
        self.assertEqual(item["candidate_sha256"], "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6")
        self.assertEqual(item["feature_count"], 19)
        self.assertEqual(item["weight_matrix_shape"], [20, 2])
        self.assertEqual(item["active_lambda"], 0)
        self.assertEqual(item["shadow_lambda"], 1)
        self.assertEqual(item["historical_stability_gate"], "FAILED")
        self.assertEqual(item["prospective_outcome_gate"], "CLOSED_0_OF_30")


if __name__ == "__main__":
    unittest.main()
