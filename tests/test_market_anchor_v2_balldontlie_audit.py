from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research/source_audits/MARKET_ANCHOR_1X2_V2_BALLDONTLIE_AUDIT_20261221.md"
MANIFEST = ROOT / "research/source_rights/balldontlie_v2_candidate_20261221.json"
CANDIDATE = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
PROTOCOL = ROOT / "experiments/market_anchor_1x2_v2_protocol.json"
WORKFLOW = ROOT / ".github/workflows/market-anchor-v2-balldontlie-source-audit.yml"

EXPECTED_CANDIDATE_SHA256 = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"


class BallDontLieV2AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.audit = AUDIT.read_text(encoding="utf-8")
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        cls.protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_free_plan_does_not_expose_match_level_inputs(self) -> None:
        source = self.manifest["source"]
        self.assertEqual(
            self.manifest["decision"],
            "HOLD_FREE_TIER_HAS_NO_MATCH_OR_TEAM_MATCH_STATS",
        )
        self.assertEqual(
            set(source["free_endpoints"]),
            {"teams", "rosters", "players", "standings"},
        )
        required_missing = {
            "matches",
            "match_events",
            "match_lineups",
            "player_match_stats",
            "team_match_stats",
        }
        self.assertTrue(required_missing.issubset(set(source["free_endpoints_excluded"])))
        self.assertFalse(
            self.manifest["v2_feature_coverage"]["original_19_feature_contract_satisfied"]
        )
        self.assertFalse(
            self.manifest["v2_feature_coverage"]["rolling_match_history_available_on_free_tier"]
        )

    def test_no_paid_plan_or_payment_method_backed_trial_was_used(self) -> None:
        source = self.manifest["source"]
        self.assertEqual(source["goat_monthly_price_usd_per_league"], 39.99)
        self.assertEqual(source["goat_trial_days"], 7)
        self.assertTrue(source["goat_trial_requires_payment_method"])
        self.assertFalse(source["paid_plan_used"])
        self.assertFalse(source["trial_started"])
        self.assertFalse(source["account_created"])
        self.assertFalse(source["api_key_created"])
        self.assertFalse(source["api_requests_made"])

    def test_vendor_ai_clause_does_not_clear_upstream_rights_or_free_entitlements(self) -> None:
        rights = self.manifest["rights"]
        self.assertTrue(rights["vendor_terms_section_6_permits_ai_use_of_lawfully_obtained_data"])
        self.assertTrue(rights["vendor_terms_permissions_apply_only_to_plan_accessible_data"])
        self.assertTrue(rights["vendor_says_data_is_aggregated_from_third_party_sources"])
        self.assertFalse(rights["vendor_can_grant_league_or_team_rights"])
        self.assertFalse(rights["upstream_provider_rights_verified"])
        self.assertFalse(rights["league_match_stat_rights_cleared"])
        self.assertFalse(self.manifest["integration_allowed"])
        self.assertFalse(self.manifest["automated_capture_authorized"])
        self.assertFalse(self.manifest["frozen_inference_authorized"])

    def test_point_in_time_match_stat_provenance_is_not_established(self) -> None:
        provenance = self.manifest["provenance"]
        self.assertFalse(provenance["immutable_match_stat_first_seen_receipt_documented"])
        self.assertFalse(provenance["per_field_first_seen_timestamp_documented"])
        self.assertFalse(provenance["match_stat_correction_history_documented"])
        self.assertFalse(provenance["source_before_quote_proof_available_from_docs_alone"])

    def test_original_frozen_candidate_is_unchanged(self) -> None:
        self.assertEqual(self.candidate["artifact_sha256"], EXPECTED_CANDIDATE_SHA256)
        self.assertEqual(len(self.candidate["features"]), 19)
        self.assertEqual(len(self.candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in self.candidate["weights"]))
        self.assertEqual(self.candidate["active_lambda"], 0)
        self.assertEqual(self.candidate["shadow_residual_lambda"], 1)
        self.assertFalse(self.candidate["stability_gate_passed"])
        self.assertFalse(self.candidate["automatic_promotion"])

    def test_original_outcome_read_gate_remains_30_and_closed(self) -> None:
        gate = self.protocol["first_outcome_read_gate"]
        self.assertEqual(gate["completed_primary_events"], 30)
        self.assertFalse(gate["outcome_read_before_gate"])
        self.assertFalse(self.protocol["decision_policy"]["automatic_promotion"])
        self.assertFalse(self.protocol["decision_policy"]["betting_enabled"])
        self.assertEqual(self.protocol["decision_policy"]["result"], "NO_BET")

    def test_audit_and_workflow_are_documentation_only_and_no_network_access(self) -> None:
        self.assertIn("documentation-only negative source audit", self.audit)
        self.assertIn("https://seriea.balldontlie.io/", self.audit)
        self.assertIn("https://www.balldontlie.io/terms", self.audit)
        for forbidden in ("SUPABASE_URL", "SUPABASE_KEY", "API_KEY", "requests.get", "curl "):
            self.assertNotIn(forbidden, self.workflow)
        safety = self.manifest["authorization_and_safety"]
        self.assertEqual(safety["supabase_reads"], 0)
        self.assertEqual(safety["supabase_writes"], 0)
        self.assertEqual(safety["supabase_ddl"], 0)
        self.assertEqual(safety["paid_provider_calls"], 0)
        self.assertFalse(safety["protected_2026_27_outcomes_read"])
        self.assertFalse(safety["model_inference_performed"])
        self.assertFalse(safety["model_training_or_refit_performed"])
        self.assertFalse(safety["candidate_or_protocol_changed"])
        self.assertFalse(safety["production_pkl_changed"])


if __name__ == "__main__":
    unittest.main()
