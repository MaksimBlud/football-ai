"""Offline rights/coverage contract for OpenScores; no provider calls."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(
    (ROOT / "research/source_rights/openscores_20261209.json").read_text(
        encoding="utf-8"
    )
)
CANDIDATE = json.loads(
    (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json").read_text(
        encoding="utf-8"
    )
)


class OpenScoresV2SourceAuditTests(unittest.TestCase):
    def test_candidate_is_the_original_frozen_v2_only(self) -> None:
        candidate = MANIFEST["candidate"]
        self.assertEqual(candidate["experiment_id"], "MARKET_ANCHOR_1X2_V2")
        self.assertEqual(
            candidate["artifact_sha256"],
            "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6",
        )
        self.assertEqual(candidate["feature_count"], 19)
        self.assertEqual(candidate["active_lambda"], 0)
        self.assertEqual(candidate["shadow_residual_lambda"], 1)
        self.assertEqual(CANDIDATE["artifact_sha256"], candidate["artifact_sha256"])
        self.assertEqual(len(CANDIDATE["features"]), 19)

    def test_commercial_api_terms_do_not_clear_upstream_rights(self) -> None:
        terms = MANIFEST["terms"]
        self.assertTrue(terms["commercial_use_allowed"])
        self.assertTrue(terms["cache_or_transform_responses_allowed"])
        self.assertFalse(terms["raw_data_redistribution_allowed"])
        self.assertFalse(terms["model_training_explicitly_addressed"])
        self.assertFalse(terms["model_inference_explicitly_addressed"])
        self.assertFalse(terms["indefinite_private_raw_retention_explicitly_addressed"])
        provenance = MANIFEST["provenance"]
        self.assertFalse(provenance["field_level_upstream_provider_attribution_documented"])

    def test_free_service_requires_key_and_has_bounded_rate_limits(self) -> None:
        service = MANIFEST["service"]
        self.assertTrue(service["free_for_commercial_and_noncommercial_use"])
        self.assertTrue(service["signup_required"])
        self.assertTrue(service["api_key_required"])
        self.assertEqual(service["default_calls_per_minute"], 60)
        self.assertEqual(service["default_calls_per_hour"], 2000)
        self.assertTrue(service["rate_limits_may_change"])
        self.assertTrue(service["api_read_only"])

    def test_schema_surface_is_not_claimed_as_exact_19_feature_parity(self) -> None:
        service = MANIFEST["service"]
        self.assertIn("get_fixture", service["documented_tools"])
        self.assertEqual(
            service["get_fixture_documented_surface"],
            ["score", "lineups", "event_timeline", "statistics"],
        )
        surface = MANIFEST["feature_surface"]
        self.assertFalse(surface["exact_feature_name_and_semantics_parity_verified"])
        self.assertFalse(surface["goals_points_corners_yellow_red_feature_completeness_verified"])
        self.assertFalse(surface["serie_a_2026_27_per_fixture_coverage_verified"])
        self.assertFalse(surface["historical_last5_last10_venue5_reconstruction_verified"])
        self.assertFalse(surface["substitutions_or_alternate_imputation_permitted"])

    def test_named_upstream_sources_have_not_been_cleared_for_this_project(self) -> None:
        rights = MANIFEST["upstream_rights_review"]
        self.assertEqual(rights["sources_named_by_openscores_changelog"], ["Sofascore", "Flashscore"])
        self.assertTrue(rights["sofascore_personal_use_only"])
        self.assertFalse(rights["sofascore_commercial_use_without_consent"])
        self.assertFalse(rights["sofascore_substantial_database_extraction_or_reuse_without_express_consent"])
        self.assertFalse(rights["sofascore_automated_scraping_aggregation_or_reproduction_without_express_consent"])
        self.assertTrue(rights["flashscore_personal_use_only"])
        self.assertFalse(rights["flashscore_substantial_database_extraction_or_reuse_without_explicit_consent"])
        self.assertFalse(rights["flashscore_automated_requests_scraping_or_recreation_without_express_consent"])
        self.assertFalse(rights["openscores_written_upstream_licence_or_sublicensing_rights_disclosed"])
        self.assertEqual(rights["assessment"], "UPSTREAM_CONSENT_OR_LICENSE_CHAIN_NOT_ESTABLISHED")

    def test_upstream_provenance_and_source_first_are_not_overclaimed(self) -> None:
        provenance = MANIFEST["provenance"]
        self.assertEqual(
            provenance["publicly_named_ingest_sources_in_changelog"],
            ["Sofascore", "Flashscore"],
        )
        self.assertTrue(provenance["changelog_describes_multi_source_ingest"])
        self.assertFalse(provenance["field_level_upstream_provider_attribution_documented"])
        self.assertFalse(provenance["per_field_first_observed_timestamp_documented"])
        self.assertFalse(provenance["per_field_correction_history_documented"])
        self.assertTrue(provenance["local_receipt_utc_and_raw_sha256_can_prove_project_possession_before_quote"])
        self.assertEqual(
            provenance["required_future_ordering"],
            "source_receipt_utc < quote_snapshot_utc < kickoff_utc",
        )

    def test_no_live_capture_or_inference_is_authorized_by_this_audit(self) -> None:
        auth = MANIFEST["authorization"]
        for key in (
            "automated_capture_authorized_for_this_project",
            "long_term_private_raw_retention_authorized",
            "frozen_v2_inference_authorized",
            "training_authorized",
            "integration_allowed",
            "supabase_access_or_writes",
            "target_outcomes_read",
        ):
            self.assertFalse(auth[key], key)
        self.assertEqual(auth["api_requests"], 0)
        self.assertEqual(auth["source_downloads"], 0)
        self.assertFalse(auth["raw_responses_archived"])
        self.assertFalse(MANIFEST["service"]["real_time_minute_by_minute_live_feed"])
        self.assertFalse(MANIFEST["service"]["current_2026_27_freshness_independently_verified"])


if __name__ == "__main__":
    unittest.main()
