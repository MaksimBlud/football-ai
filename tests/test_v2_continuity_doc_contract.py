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

    def test_current_provider_contract_and_card_semantics_are_not_overstated(self):
        self.assertIn("get_game", DOC)
        self.assertIn("get_line_at_time", DOC)
        self.assertIn("get_events", DOC)
        self.assertIn("team_stats[].red_cards", DOC)
        self.assertIn("second-yellow counting rule", DOC)
        self.assertIn("no league rights", DOC.lower())
        self.assertIn("latest two seasons", DOC)

    def test_full_cohort_credit_plan_remains_synthetic_and_unauthorized(self):
        self.assertIn("1,882 credits", DOC)
        self.assertIn("758 credits", DOC)
        self.assertIn("not directly comparable", DOC)
        self.assertIn("498 / 498 / 498 / 388", DOC)
        self.assertIn("not a measured live fixture-ID union", DOC)
        self.assertIn("does not authorize provider calls", DOC)

    def test_main_identity_is_explicit(self):
        self.assertIn(
            "84c9f61e0750e73d052a600b201c04a912edb5ae",
            DOC,
        )

    def test_current_serie_a_coverage_and_at_time_contract_are_pinned(self):
        self.assertIn("160 finished 2026-27 matches", DOC)
        self.assertIn("2,080 rows", DOC)
        self.assertIn("get_line_at_time", DOC)
        self.assertIn("captured_at < scheduled_start", DOC)
        self.assertIn("get_season_file", DOC)
        self.assertIn("paid-plan only", DOC)
        self.assertIn("source_parity_status=UNVERIFIED", DOC)

    def test_december_31_scheduled_run_gap_and_prematch_audit_are_pinned(self):
        self.assertIn("2026-12-31 12:49 UTC", DOC)
        self.assertIn("no V2 scheduled run", DOC)
        self.assertIn("05:50", DOC)
        self.assertIn("06:13", DOC)
        self.assertIn("08:08", DOC)
        self.assertIn("08:18", DOC)
        self.assertIn("163 unique fixture identities", DOC)
        self.assertIn("620 strict pre-match", DOC)
        self.assertIn("14,775 match events", DOC)
        self.assertIn("15 non-card features", DOC)
        self.assertIn("0/30", DOC)

    def test_december_31_original_forward_quote_cutoff_checkpoint_is_pinned(self):
        self.assertIn("2026-12-31 13:02 UTC", DOC)
        self.assertIn("PR #1322", DOC)
        self.assertIn("c835de65e5bacd1d90edea8f0ad5abc88b6c606a", DOC)
        self.assertIn("snapshot_time_utc > source_artifact_created_at", DOC)
        self.assertIn("snapshot_time_utc < created_at < commence_time_utc", DOC)
        self.assertIn("150 tests successfully", DOC)
        self.assertIn("remains Draft", DOC)


    def test_december_31_daily_public_source_fetch_is_held(self):
        self.assertIn("2026-12-31 20:05 UTC", DOC)
        self.assertIn("PR #1324", DOC)
        self.assertIn("d0ee7199b2171412695fd800e0109c9f2827b301", DOC)
        self.assertIn("13 6 * * *", DOC)
        self.assertIn("twice per week", DOC)
        self.assertIn("55 tests", DOC)
        self.assertIn("source-fetch and artifact-upload steps as SKIPPED", DOC)
        self.assertIn("PR #1323", DOC)
        self.assertIn("ce01c02b04911574237119675bb4f0e4fc380d67", DOC)
        self.assertIn("152 tests", DOC)


    def test_january_1_free_source_screen_respects_provider_rights_and_feature_coverage(self):
        self.assertIn("2027-01-01 12:48 UTC", DOC)
        self.assertIn("PitchAPI", DOC)
        self.assertIn("2026-12-28", DOC)
        self.assertIn("betting models and betting-related analytics", DOC)
        self.assertIn("not an acceptable source for this project", DOC)
        self.assertIn("Highlightly", DOC)
        self.assertIn("2026-11-03", DOC)
        self.assertIn("written clarification", DOC)
        self.assertIn("Football Charts", DOC)
        self.assertIn("per-match statistics object is paid-plan only", DOC)
        self.assertIn("StrikerAPI", DOC)
        self.assertIn("four frozen card inputs missing", DOC)



if __name__ == "__main__":
    unittest.main()
