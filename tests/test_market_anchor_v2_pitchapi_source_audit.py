from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research" / "source_audits" / "MARKET_ANCHOR_1X2_V2_PITCHAPI_AUDIT_20261220.md"
CANDIDATE = ROOT / "research" / "models" / "market_anchor_v2_serie_a_frozen_candidate.json"


class PitchApiSourceAuditTests(unittest.TestCase):
    def test_candidate_is_explicitly_held_for_rights_and_feature_parity(self) -> None:
        text = AUDIT.read_text(encoding="utf-8")
        self.assertIn("HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED", text)
        self.assertIn("authorization=null", text)
        self.assertIn("exact mapping", text)
        self.assertIn("upstream competition-data permissions", text)
        self.assertIn("No API call or source archive was created", text)

    def test_free_plan_window_is_not_misrepresented_as_full_archive(self) -> None:
        text = AUDIT.read_text(encoding="utf-8")
        self.assertIn("2025/26 and 2026/27", text)
        self.assertIn("The older seasons are not free", text)
        self.assertIn("not a replacement for the frozen training artifact", text)

    def test_source_before_quote_requires_private_receipt_and_sha(self) -> None:
        text = AUDIT.read_text(encoding="utf-8")
        self.assertIn("source_received_at_utc", text)
        self.assertIn("response SHA-256", text)
        self.assertIn("quote-response SHA-256", text)
        self.assertIn("never a public GitHub artifact", text)
        self.assertIn("source_received_at_utc < quote_created_at_utc < kickoff_utc", text)

    def test_original_frozen_candidate_invariants_are_unchanged(self) -> None:
        candidate = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        self.assertEqual(candidate["experiment_id"], "MARKET_ANCHOR_1X2_V2")
        self.assertEqual(
            candidate["artifact_sha256"],
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
        )
        self.assertEqual(len(candidate["features"]), 19)
        self.assertEqual(len(candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in candidate["weights"]))
        self.assertEqual(candidate["active_lambda"], 0.0)
        self.assertEqual(candidate["shadow_residual_lambda"], 1.0)
        self.assertFalse(candidate["stability_gate_passed"])
        self.assertFalse(candidate["automatic_promotion"])
        self.assertTrue(candidate["research_only"])

    def test_terms_and_product_page_scope_are_not_misrepresented(self) -> None:
        text = AUDIT.read_text(encoding="utf-8")
        self.assertIn("no field-of-use restriction", text)
        self.assertIn("not a licensed feed for broadcast or betting integration", text)
        self.assertIn("upstream competition-data permissions", text)

    def test_no_paid_odds_or_scheduled_collection_is_authorized(self) -> None:
        text = AUDIT.read_text(encoding="utf-8")
        self.assertIn("No paid request, The Odds API request, cron", text)
        self.assertIn("Do not create a key, call the API, capture data", text)
        self.assertIn("no betting, wagering or odds integration is authorized", text)


if __name__ == "__main__":
    unittest.main()
