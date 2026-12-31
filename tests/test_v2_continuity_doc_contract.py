"""Static integrity checks for the original V2 continuity snapshot.

This test reads documentation only. It never loads provider data, model artifacts,
Supabase records, protected outcomes, or external services.
"""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOC = (ROOT / "PROJECT_CONTINUITY.md").read_text(encoding="utf-8")


class OriginalV2ContinuityContractTests(unittest.TestCase):
    def test_frozen_candidate_identity_and_runtime_contract_are_pinned(self):
        self.assertIn(
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
            DOC,
        )
        self.assertIn("3,799", DOC)
        self.assertIn("19", DOC)
        self.assertIn("active_lambda=0", DOC)
        self.assertTrue(
            "shadow_lambda=1" in DOC or "shadow_residual_lambda=1" in DOC
        )

    def test_prospective_evaluation_remains_closed_and_unclaimed(self):
        self.assertIn("0/30", DOC)
        self.assertIn("Brier/LogLoss", DOC)
        self.assertIn("HUMAN-MERGE", DOC)

    def test_main_identity_is_explicit(self):
        self.assertIn(
            "84c9f61e0750e73d052a600b201c04a912edb5ae",
            DOC,
        )


if __name__ == "__main__":
    unittest.main()
