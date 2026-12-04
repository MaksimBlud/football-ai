import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research" / "source_rights" / "football_charts_footballapi_20261203.json"


class TestFreeApiSourceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_both_candidates_remain_fail_closed(self):
        item = self.manifest
        self.assertEqual(item["decision"], "NO_FREE_SOURCE_APPROVED_FOR_ORIGINAL_SERIE_A_V2")
        self.assertFalse(item["integration_allowed"])
        self.assertFalse(item["automated_capture_authorized"])
        self.assertFalse(item["frozen_inference_authorized"])
        self.assertFalse(item["ai_ml_training_explicitly_granted"])
        self.assertEqual(len(item["providers"]), 2)
        for provider in item["providers"]:
            self.assertFalse(provider["integration_allowed"])
            self.assertFalse(provider["source_before_quote_proven"])

    def test_football_api_free_plan_does_not_cover_serie_a(self):
        provider = self.manifest["providers"][0]
        self.assertEqual(provider["provider"], "Football API")
        self.assertEqual(provider["complimentary_plan"]["price"], 0)
        self.assertEqual(provider["complimentary_plan"]["requests_per_day"], 50)
        self.assertEqual(provider["complimentary_plan"]["requests_per_minute"], 10)
        self.assertFalse(provider["complimentary_plan"]["serie_a_2026_2027"])
        self.assertFalse(provider["free_serie_a_statistics_available"])
        self.assertEqual(provider["decision"], "HOLD_NO_FREE_SERIE_A_ENTITLEMENT")
        self.assertTrue(provider["paid_membership"]["monthly_usd"] > 0)

    def test_football_charts_free_plan_is_not_a_full_v2_stats_source(self):
        provider = self.manifest["providers"][1]
        self.assertEqual(provider["provider"], "Football-Charts")
        self.assertEqual(provider["free_plan"]["requests_per_day"], 200)
        self.assertEqual(provider["free_plan"]["intended_use"], "personal projects")
        self.assertFalse(provider["free_plan"]["per_match_statistics_included"])
        self.assertFalse(provider["free_plan"]["public_app_site_bot_allowed"])
        self.assertFalse(provider["public_dataset"]["complete_original_19_feature_coverage_verified"])
        self.assertEqual(provider["decision"], "HOLD_FREE_TIER_NO_MATCH_STATISTICS_AND_PUBLIC_APP_RIGHTS")
        self.assertTrue(all(plan["monthly_eur"] > 0 for plan in provider["paid_plans_excluded"]))

    def test_original_frozen_v2_contract_is_only_recorded(self):
        item = self.manifest["frozen_model"]
        self.assertEqual(item["candidate_git_blob_sha1"], "ac1303f6b096664983fbf52443bd0a381b23ba21")
        self.assertEqual(item["candidate_sha256"], "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6")
        self.assertEqual(item["original_feature_builder_git_blob_sha1"], "401b3a0893371bfa4a488ec92a4a54af2678c8f7")
        self.assertEqual(item["feature_names"], [
            "diff_points_5", "diff_points_10", "diff_points_venue5",
            "diff_goals_for_5", "diff_goals_for_10",
            "diff_goals_against_5", "diff_goals_against_10",
            "diff_corners_for_5", "diff_corners_for_10",
            "diff_corners_against_5", "diff_corners_against_10",
            "diff_yellow_5", "diff_yellow_10", "diff_red_5", "diff_red_10",
            "diff_goals_for_venue5", "diff_goals_against_venue5",
            "diff_corners_for_venue5", "diff_corners_against_venue5",
        ])
        self.assertEqual(item["feature_count"], 19)
        self.assertEqual(item["weight_matrix_shape"], [20, 2])
        self.assertEqual(item["training_rows"], 3799)
        self.assertEqual(item["training_data_through_utc"], "2026-06-30T23:59:59+00:00")
        self.assertEqual(item["training_fingerprint_sha256"], "f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098")
        self.assertEqual(item["active_lambda"], 0)
        self.assertEqual(item["shadow_lambda"], 1)
        self.assertEqual(item["historical_stability_gate"], "FAILED")
        self.assertEqual(item["prospective_outcome_gate"], "CLOSED_0_OF_30")

    def test_no_data_or_protected_outcomes_were_accessed(self):
        safety = self.manifest["safety"]
        self.assertEqual(safety["provider_api_calls"], 0)
        self.assertEqual(safety["accounts_or_keys_created"], 0)
        self.assertEqual(safety["dataset_downloads"], 0)
        self.assertEqual(safety["supabase_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertEqual(safety["saved_quote_reads"], 0)
        self.assertFalse(safety["protected_2026_27_target_outcomes_read"])
        self.assertFalse(safety["feature_calculation"])
        self.assertFalse(safety["inference"])
        self.assertFalse(safety["training"])
        self.assertFalse(safety["production_pickle_changed"])
        self.assertFalse(safety["main_changed"])


if __name__ == "__main__":
    unittest.main()
