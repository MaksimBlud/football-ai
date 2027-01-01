from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import serie_a_v2_strikerapi_at_time_quote_capture as at_time
import serie_a_v2_strikerapi_private_capture as private_capture
import serie_a_v2_strikerapi_rights_gate as gate
import serie_a_v2_strikerapi_target_quote_capture as target_quote


class CountingSession:
    def __init__(self):
        self.posts = 0

    def post(self, *args, **kwargs):
        self.posts += 1
        raise AssertionError("HTTP POST must not be reached while the rights manifest is HOLD")


class StrikerApiRightsGateFeatureBranchTests(unittest.TestCase):
    def test_exact_tracked_manifest_sha_and_hold_decision_deny_source_and_quote(self):
        manifest_path = Path(gate.__file__).resolve().parent / gate.RIGHTS_MANIFEST_RELATIVE_PATH
        payload = manifest_path.read_bytes()
        self.assertEqual(gate.git_blob_sha1(payload), gate.EXPECTED_RIGHTS_MANIFEST_GIT_BLOB_SHA1)

        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "decision is not allowed"):
            gate.require_strikerapi_source_capture_authorized("POST /v1/get_game")
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "decision is not ALLOW"):
            gate.require_strikerapi_quote_capture_authorized("POST /v1/get_line_at_time")

    def test_all_three_direct_capture_entrypoints_deny_before_http_post(self):
        session = CountingSession()
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(private_capture.PrivateCaptureError, "rights gate denied"):
                private_capture.capture_strikerapi_prequote_batch(
                    [],
                    expected_games={},
                    api_key="test-key",
                    private_dir=temp,
                    session=session,
                )
            with self.assertRaisesRegex(target_quote.TargetQuoteCaptureError, "rights gate denied"):
                target_quote.capture_strikerapi_target_quote(
                    "missing-source-bundle",
                    "target-game",
                    api_key="test-key",
                    private_dir=temp,
                    session=session,
                )
            with self.assertRaisesRegex(at_time.AtTimeQuoteError, "rights gate denied"):
                at_time.capture_strikerapi_at_time_market_quote(
                    "target-game",
                    at_utc="2026-12-29T10:00:00Z",
                    target_kickoff_utc="2026-12-29T18:00:00Z",
                    expected_home_abbrev="HOM",
                    expected_away_abbrev="AWY",
                    source_archive_bytes=b"source",
                    expected_source_archive_sha256="0" * 64,
                    source_archive_captured_at_utc="2026-12-29T09:00:00Z",
                    api_key="test-key",
                    private_dir=temp,
                    session=session,
                )
        self.assertEqual(session.posts, 0)

    def test_legacy_get_line_movement_endpoint_is_not_selected_for_quote_evidence(self):
        document = __import__("json").loads(
            (Path(gate.__file__).resolve().parent / gate.RIGHTS_MANIFEST_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        document["decision"] = "ALLOW"
        document["source_capture_allowed"] = True
        document["frozen_inference_allowed"] = True
        document["project_model_training_allowed"] = True
        document["license"]["project_specific_upstream_rights_clearance"] = True
        for key in (
            "strict_point_in_time_odds_require_nonnull_captured_at",
            "strict_point_in_time_odds_require_minutes_before_scheduled_start_gt_zero",
            "get_line_at_time_prices_contract_consistent",
            "get_line_at_time_live_response_verified",
        ):
            document["source_time"][key] = True
        for key in (
            "per_fixture_team_stats_completeness_confirmed",
            "per_field_null_rate_for_2026_27_confirmed",
            "second_yellow_card_accounting_confirmed",
            "red_card_count_semantics_confirmed",
        ):
            document["coverage"][key] = True
        payload = __import__("json").dumps(document, sort_keys=True).encode("utf-8")
        with self.assertRaisesRegex(
            gate.StrikerApiRightsGateError,
            "only the explicitly reviewed get_line_at_time endpoint",
        ):
            gate.validate_strikerapi_rights_manifest_bytes(
                payload,
                endpoint_path="POST /v1/get_line_movement",
                purpose="quote",
                expected_git_blob_sha1=gate.git_blob_sha1(payload),
            )

    def test_each_direct_provider_post_is_preceded_by_its_rights_gate(self):
        root = Path(__file__).resolve().parents[1]
        expected = {
            "serie_a_v2_strikerapi_private_capture.py": "require_strikerapi_source_capture_authorized",
            "serie_a_v2_strikerapi_target_quote_capture.py": "require_strikerapi_quote_capture_authorized",
            "serie_a_v2_strikerapi_at_time_quote_capture.py": "require_strikerapi_quote_capture_authorized",
        }
        for filename, guard in expected.items():
            source = (root / filename).read_text(encoding="utf-8")
            self.assertIn(f"{guard}(", source)
            self.assertIn("session.post(", source)
            self.assertLess(source.index(f"{guard}("), source.index("session.post("))


if __name__ == "__main__":
    unittest.main()
