from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from unittest.mock import patch

import serie_a_v2_strikerapi_target_quote_capture as target_capture
import serie_a_v2_strikerapi_at_time_quote_source_bundle as source_bundle


QUOTE_TIME = "2026-12-02T20:00:00Z"
KICKOFF = "2026-12-03T20:00:00Z"

SCHEDULED_FIXTURE = {
    "game_id": "740916",
    "season": "2026",
    "kickoff_utc": KICKOFF,
    "match_date": "2026-12-03",
    "status": "scheduled",
    "stage": "regular season",
    "home_team_id": "MNC-ID",
    "away_team_id": "ARS-ID",
    "home_team_name": "Manchester City",
    "away_team_name": "Arsenal",
    "home_team_abbrev": "MNC",
    "away_team_abbrev": "ARS",
}


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def receipt(*, captured="2026-12-02T09:00:00Z", game_id="740916",
            home_id="MNC-ID", away_id="ARS-ID", quote_time=QUOTE_TIME,
            provider_updated="2026-12-02T08:55:00Z"):
    return {
        "provider": "StrikerAPI",
        "request_league": "seriea",
        "game_id": "prior-match-001",
        "target_game_id": game_id,
        "target_home_team_id": home_id,
        "target_away_team_id": away_id,
        "raw_response_sha256": "a" * 64,
        "provider_updated_at_utc": provider_updated,
        "captured_at_utc": captured,
        "quote_time_utc": quote_time,
        "target_kickoff_utc": KICKOFF,
        "target_quote_is_pre_match": True,
        "source_before_quote": True,
        "provider_updated_before_capture": True,
    }


class VerifiedSourceBundleAtTimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.bundle = self.root / "source-bundle"
        self.bundle.mkdir(mode=0o700)

        self.files = {
            "manifest.json": b'{"schema_version":"synthetic-private-source-v1"}',
            "request.json": b'{"game_ids":["prior-match-001"]}',
            "response.bin": b'{"data":{"games":[{"game_id":"prior-match-001"}]}}',
        }
        self.matches = {
            "prior-match-001": {"source_receipt": receipt()},
            "prior-match-002": {
                "source_receipt": receipt(
                    captured="2026-12-02T10:00:00Z",
                )
            },
        }
        self.validated = canonical({"matches": self.matches})
        self.files["validated.json"] = self.validated
        for name, payload in self.files.items():
            path = self.bundle / name
            path.write_bytes(payload)
            path.chmod(0o600)
        self.bundle.chmod(0o700)
        self.digests = {
            "manifest_sha256": hashlib.sha256(self.files["manifest.json"]).hexdigest(),
            "request_body_sha256": hashlib.sha256(self.files["request.json"]).hexdigest(),
            "response_body_sha256": hashlib.sha256(self.files["response.bin"]).hexdigest(),
            "validated_projection_sha256": hashlib.sha256(self.validated).hexdigest(),
        }
        self.verify_patch = patch.object(
            target_capture,
            "verify_private_capture_bundle",
            return_value=self.digests,
        )
        self.verify_mock = self.verify_patch.start()
        self.addCleanup(self.verify_patch.stop)

    def tearDown(self):
        self.temp.cleanup()

    def call(self, **overrides):
        args = {
            "source_bundle_path": self.bundle,
            "source_game_id": "prior-match-001",
            "scheduled_fixture": dict(SCHEDULED_FIXTURE),
            "api_key": "test-key-never-persist",
            "private_dir": self.root / "private-quotes",
            "session": object(),
        }
        args.update(overrides)
        return source_bundle.capture_strikerapi_at_time_from_verified_source_bundle(**args)

    def test_verified_bundle_is_checked_twice_before_quote_and_latest_source_time_is_used(self):
        fake_result = {"mode": "SOURCE_BEFORE_QUOTE_AT_TIME_ONLY_NO_BET", "private_capture": {"bundle_path": "/private/quote"}}
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
            return_value=fake_result,
        ) as capture:
            result = self.call()

        self.assertEqual(self.verify_mock.call_count, 2)
        capture.assert_called_once()
        args, kwargs = capture.call_args
        self.assertEqual(args[0], "740916")
        self.assertEqual(kwargs["at_utc"].isoformat(), "2026-12-02T20:00:00+00:00")
        self.assertEqual(kwargs["target_kickoff_utc"].isoformat(), "2026-12-03T20:00:00+00:00")
        self.assertEqual(kwargs["source_archive_captured_at_utc"].isoformat(), "2026-12-02T10:00:00+00:00")
        self.assertEqual(kwargs["expected_home_abbrev"], "MNC")
        self.assertEqual(kwargs["expected_away_abbrev"], "ARS")
        binding = kwargs["fixture_identity_binding"]
        self.assertEqual(binding["fixture_identity_source"], "OUTCOME_BLIND_LIST_GAMES_PROJECTION")
        self.assertFalse(binding["quote_receipt_eligible_for_evaluation"])
        self.assertEqual(binding["fixture_identity_payload"]["home_team_id"], "MNC-ID")
        self.assertEqual(len(binding["fixture_identity_sha256"]), 64)
        archive_bytes = kwargs["source_archive_bytes"]
        self.assertEqual(kwargs["expected_source_archive_sha256"], hashlib.sha256(archive_bytes).hexdigest())
        with zipfile.ZipFile(io.BytesIO(archive_bytes), "r") as archive:
            self.assertEqual(set(archive.namelist()), set(self.files))
            for name, payload in self.files.items():
                self.assertEqual(archive.read(name), payload)
        self.assertEqual(result["source_bundle_attestation"]["target_game_id"], "740916")
        self.assertEqual(result["source_bundle_attestation"]["target_home_team_id"], "MNC-ID")
        self.assertEqual(result["source_bundle_attestation"]["target_away_team_id"], "ARS-ID")
        self.assertTrue(result["source_bundle_attestation"]["source_before_quote_verified"])
        self.assertEqual(result["source_bundle_attestation"]["source_age_seconds_at_quote"], 36000.0)
        self.assertEqual(result["source_bundle_attestation"]["max_source_age_seconds"], 86400)
        self.assertNotIn("api_key", result["source_bundle_attestation"])
        self.assertTrue(result["source_bundle_attestation"]["fixture_identity_bound_before_quote"])
        self.assertEqual(
            result["source_bundle_attestation"]["fixture_identity_sha256"],
            binding["fixture_identity_sha256"],
        )
        self.assertFalse(result["source_bundle_attestation"]["schedule_witness_authenticated"])
        self.assertFalse(
            result["source_bundle_attestation"]["fixture_identity_binding"]["quote_receipt_eligible_for_evaluation"]
        )

    def test_scheduled_fixture_projection_identity_mismatch_blocks_before_quote(self):
        for field, value in (
            ("game_id", "different-game"),
            ("home_team_id", "OTHER-HOME"),
            ("away_team_id", "OTHER-AWAY"),
            ("kickoff_utc", "2026-12-03T20:01:00Z"),
        ):
            with self.subTest(field=field):
                fixture = dict(SCHEDULED_FIXTURE)
                fixture[field] = value
                with patch.object(
                    source_bundle,
                    "capture_strikerapi_at_time_market_quote",
                ) as capture:
                    with self.assertRaisesRegex(
                        source_bundle.AtTimeSourceBundleError,
                        "identity binding failed before quote request",
                    ):
                        self.call(scheduled_fixture=fixture)
                capture.assert_not_called()

    def test_missing_scheduled_fixture_abbreviation_blocks_before_quote(self):
        fixture = dict(SCHEDULED_FIXTURE)
        fixture.pop("home_team_abbrev")
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(
                source_bundle.AtTimeSourceBundleError,
                "identity binding failed before quote request",
            ):
                self.call(scheduled_fixture=fixture)
        capture.assert_not_called()

    def test_caller_supplied_abbreviations_are_not_accepted_by_verified_bundle_wrapper(self):
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaises(TypeError):
                self.call(expected_home_abbrev="MNC", expected_away_abbrev="ARS")
        capture.assert_not_called()

    def test_mixed_target_identity_is_rejected_before_quote(self):
        altered = receipt(game_id="different-game")
        self.matches["prior-match-002"] = {"source_receipt": altered}
        self.validated = canonical({"matches": self.matches})
        (self.bundle / "validated.json").write_bytes(self.validated)
        self.digests["validated_projection_sha256"] = hashlib.sha256(self.validated).hexdigest()
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "different target game IDs"):
                self.call()
        capture.assert_not_called()

    def test_mixed_quote_time_is_rejected_before_quote(self):
        altered = receipt(quote_time="2026-12-02T19:00:00Z")
        self.matches["prior-match-002"] = {"source_receipt": altered}
        self.validated = canonical({"matches": self.matches})
        (self.bundle / "validated.json").write_bytes(self.validated)
        self.digests["validated_projection_sha256"] = hashlib.sha256(self.validated).hexdigest()
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "verified quote time"):
                self.call()
        capture.assert_not_called()

    def test_source_capture_at_or_after_quote_is_rejected_before_quote(self):
        altered = receipt(captured="2026-12-02T20:00:00Z")
        self.matches["prior-match-002"] = {"source_receipt": altered}
        self.validated = canonical({"matches": self.matches})
        (self.bundle / "validated.json").write_bytes(self.validated)
        self.digests["validated_projection_sha256"] = hashlib.sha256(self.validated).hexdigest()
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "timestamps are not strictly ordered"):
                self.call()
        capture.assert_not_called()

    def test_stale_verified_source_bundle_blocks_quote_before_network(self):
        self.matches = {
            "prior-match-001": {
                "source_receipt": receipt(
                    captured="2026-12-01T19:59:59Z",
                    provider_updated="2026-12-01T19:55:00Z",
                )
            },
            "prior-match-002": {
                "source_receipt": receipt(
                    captured="2026-12-01T19:59:58Z",
                    provider_updated="2026-12-01T19:54:00Z",
                )
            },
        }
        self.validated = canonical({"matches": self.matches})
        (self.bundle / "validated.json").write_bytes(self.validated)
        self.digests["validated_projection_sha256"] = hashlib.sha256(self.validated).hexdigest()
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(
                source_bundle.AtTimeSourceBundleError,
                "24-hour freshness limit",
            ):
                self.call()
        capture.assert_not_called()

    def test_source_verification_failure_blocks_quote(self):
        self.verify_mock.side_effect = RuntimeError("invalid source SHA")
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "verification failed"):
                self.call()
        capture.assert_not_called()

    def test_source_bundle_change_between_verification_and_archive_blocks_quote(self):
        changed = {**self.digests, "manifest_sha256": "f" * 64}
        self.verify_mock.side_effect = [self.digests, changed]
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "digests changed"):
                self.call()
        capture.assert_not_called()

    def test_missing_source_match_blocks_quote(self):
        with patch.object(
            source_bundle,
            "capture_strikerapi_at_time_market_quote",
        ) as capture:
            with self.assertRaisesRegex(Exception, "absent from the verified source bundle"):
                self.call(source_game_id="not-present")
        capture.assert_not_called()


if __name__ == "__main__":
    unittest.main()

class JoinedFrozenFeatureQuoteInputTests(unittest.TestCase):
    SOURCE_MANIFEST_SHA = "a" * 64
    SOURCE_ARCHIVE_SHA = "b" * 64
    QUOTE_MANIFEST_SHA = "c" * 64
    SCHEDULE_REQUEST_SHA = "d" * 64
    SCHEDULE_RESPONSE_SHA = "e" * 64
    QUOTE_WITNESS_SHA = "f" * 64
    FROZEN_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"

    def _fixtures(self, *, quote_witness_authenticated=True):
        attestation = {
            "source_bundle_manifest_sha256": self.SOURCE_MANIFEST_SHA,
            "source_bundle_archive_sha256": self.SOURCE_ARCHIVE_SHA,
            "source_before_quote_verified": True,
            "source_witness_authenticated": True,
            "source_witness_comment_id": 10,
            "source_witness_created_at_utc": "2026-12-02T17:00:00Z",
            "schedule_witness_authenticated": True,
            "schedule_witness_comment_id": 11,
            "schedule_witness_created_at_utc": "2026-12-02T18:05:00Z",
            "schedule_request_sha256": self.SCHEDULE_REQUEST_SHA,
            "schedule_response_sha256": self.SCHEDULE_RESPONSE_SHA,
            "schedule_witness_precedes_all_quote_captures": True,
            "quote_witness_authenticated": quote_witness_authenticated,
            "quote_witness_comment_id": 12,
            "quote_witness_created_at_utc": "2026-12-02T20:00:30Z",
            "quote_witness_payload_sha256": self.QUOTE_WITNESS_SHA,
            "quote_bundle_manifest_sha256": self.QUOTE_MANIFEST_SHA,
            "quote_bundle_source_archive_sha256": self.SOURCE_ARCHIVE_SHA,
            "quote_bundle_server_time_attested": True,
            "source_schedule_quote_order": {
                "source_before_schedule_server_time_attested": True,
                "schedule_before_quote_server_time_attested": True,
                "quote_receipt_eligible_for_evaluation": False,
            },
            "target_game_id": "740916",
            "target_kickoff_utc": KICKOFF,
            "earliest_quote_captured_at_utc": "2026-12-02T19:59:30Z",
            "latest_quote_captured_at_utc": "2026-12-02T19:59:30Z",
            "quote_receipt_eligible_for_evaluation": False,
            "target_outcomes_read": False,
        }
        capture = {
            "source_bundle_attestation": attestation,
            "private_capture": {"bundle_path": "/private/quote-bundle"},
            "books": [{
                "bookmaker": "Bet365",
                "captured_at_utc": "2026-12-02T19:59:30Z",
                "prices_raw": "PRIVATE_RAW_PRICE_MUST_NOT_LEAK",
            }],
        }
        feature_result = {
            "candidate_sha256": self.FROZEN_SHA,
            "feature_as_of_utc": "2026-12-02T20:00:00+00:00",
            "target_event_id": "740916",
            "target_kickoff_utc": "2026-12-03T20:00:00+00:00",
            "target_home_team": "Manchester City",
            "target_away_team": "Arsenal",
            "historical_match_rows": 10,
            "feature_count": 19,
            "feature_manifest": {
                "features": {f"f{index}": float(index) for index in range(19)},
            },
            "card_stats_policy": {"unverified_card_features": "original_frozen_median"},
            "source_bundle_manifest_sha256": self.SOURCE_MANIFEST_SHA,
            "source_bundle_verified": True,
            "source_before_quote_verified": True,
            "source_witness_authenticated": True,
            "source_witness_comment_id": 10,
            "source_witness_created_at_utc": "2026-12-02T17:00:00+00:00",
            "schedule_witness_authenticated": True,
            "schedule_witness_comment_id": 11,
            "schedule_witness_created_at_utc": "2026-12-02T18:05:00+00:00",
            "fixture_identity_authenticated": True,
            "schedule_request_sha256": self.SCHEDULE_REQUEST_SHA,
            "schedule_response_sha256": self.SCHEDULE_RESPONSE_SHA,
            "target_outcomes_read": False,
            "target_outcomes_scored": False,
            "evaluation_gate_open": False,
            "eligible_for_frozen_prospective_cohort": False,
            "eligible_for_product_publication": False,
            "no_bet": True,
        }
        quote_digests = {
            "manifest_sha256": self.QUOTE_MANIFEST_SHA,
            "source_archive_sha256": self.SOURCE_ARCHIVE_SHA,
            "request_body_sha256": "1" * 64,
            "response_body_sha256": "2" * 64,
            "validated_projection_sha256": "3" * 64,
        }
        return attestation, capture, feature_result, quote_digests

    def _call(self, attestation, capture, feature_result, quote_digests):
        capture = dict(capture)
        capture["source_bundle_attestation"] = attestation
        with (
            patch.object(
                source_bundle,
                "capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness",
                return_value=capture,
            ) as capture_call,
            patch.object(
                source_bundle,
                "verify_private_at_time_quote_bundle",
                return_value=quote_digests,
            ) as quote_verify,
            patch.object(
                source_bundle.source_capture,
                "_load_verified_source_receipt",
                return_value=(receipt(), {"manifest_sha256": self.SOURCE_MANIFEST_SHA}),
            ) as source_verify,
            patch(
                "serie_a_v2_strikerapi_attested_feature_manifest.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle",
                return_value=feature_result,
            ) as feature_builder,
        ):
            result = source_bundle.capture_strikerapi_at_time_and_build_attested_v2_input(
                "/private/source-bundle",
                "prior-match-001",
                schedule_request_body=b"exact-schedule-request",
                schedule_response_body=b"exact-schedule-response",
                schedule_response_received_at_utc="2026-12-02T18:00:00Z",
                source_witness_comment_id=10,
                schedule_witness_comment_id=11,
                github_token="synthetic-github-token",
                github_session=object(),
                repository="MaksimBlud/football-ai",
                issue_number=777,
                expected_author="MaksimBlud",
                api_key="synthetic-strikerapi-key",
                private_dir="/private",
                session=object(),
            )
            return result, capture_call, quote_verify, source_verify, feature_builder

    def test_witnessed_quote_and_same_source_frozen_19_features_join_without_inference(self):
        attestation, capture, feature_result, quote_digests = self._fixtures()
        result, capture_call, quote_verify, source_verify, feature_builder = self._call(
            attestation, capture, feature_result, quote_digests
        )

        self.assertEqual(result["schema_version"], "SERIE_A_V2_STRIKERAPI_WITNESSED_QUOTE_FEATURE_INPUT_V1")
        self.assertEqual(result["candidate_sha256"], self.FROZEN_SHA)
        self.assertEqual(result["feature_count"], 19)
        self.assertEqual(len(result["feature_manifest"]["features"]), 19)
        self.assertEqual(result["historical_match_rows"], 10)
        self.assertEqual(result["source_bundle_manifest_sha256"], self.SOURCE_MANIFEST_SHA)
        self.assertEqual(result["quote_bundle_manifest_sha256"], self.QUOTE_MANIFEST_SHA)
        self.assertEqual(result["bookmaker_captures"], [{
            "bookmaker": "Bet365",
            "captured_at_utc": "2026-12-02T19:59:30+00:00",
        }])
        self.assertTrue(result["source_before_quote_verified"])
        self.assertTrue(result["schedule_witness_authenticated"])
        self.assertTrue(result["quote_capture_verified"])
        self.assertTrue(result["feature_manifest_verified"])
        self.assertFalse(result["market_anchor_available"])
        self.assertFalse(result["shadow_inference_executed"])
        self.assertFalse(result["target_outcomes_read"])
        self.assertFalse(result["target_outcomes_scored"])
        self.assertFalse(result["evaluation_gate_open"])
        self.assertFalse(result["eligible_for_frozen_prospective_cohort"])
        self.assertTrue(result["no_bet"])
        self.assertEqual(result["the_odds_api_calls"], 0)
        self.assertEqual(result["supabase_writes"], 0)
        self.assertNotIn("PRIVATE_RAW_PRICE_MUST_NOT_LEAK", repr(result))
        self.assertNotIn("prices_raw", result)
        self.assertEqual(
            feature_builder.call_args.kwargs["feature_as_of_utc"],
            "2026-12-02T20:00:00+00:00",
        )
        self.assertEqual(capture_call.call_count, 1)
        self.assertEqual(quote_verify.call_count, 1)
        self.assertEqual(source_verify.call_count, 1)

    def test_openapi_object_prices_remain_private_and_never_enable_market_anchor(self):
        attestation, capture, feature_result, quote_digests = self._fixtures()
        capture["books"][0]["prices_raw"] = {
            "home": 2.10,
            "draw": 3.40,
            "away": 3.60,
        }

        result, *_ = self._call(attestation, capture, feature_result, quote_digests)

        self.assertFalse(result["market_anchor_available"])
        self.assertNotIn("prices_raw", result)
        self.assertNotIn("2.1", repr(result))

    def test_missing_quote_server_witness_fails_before_feature_build(self):
        attestation, capture, feature_result, quote_digests = self._fixtures(
            quote_witness_authenticated=False
        )
        with self.assertRaises(source_bundle.AtTimeSourceBundleError):
            self._call(attestation, capture, feature_result, quote_digests)
