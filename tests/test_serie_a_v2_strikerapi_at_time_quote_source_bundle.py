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
