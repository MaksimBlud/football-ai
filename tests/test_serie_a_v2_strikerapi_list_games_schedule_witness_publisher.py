"""Offline regressions for the manual-only schedule witness publisher."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import serie_a_v2_strikerapi_list_games_schedule_witness_publisher as publisher

UTC = timezone.utc
QUOTE = datetime(2026, 12, 28, 8, 30, tzinfo=UTC)
KICKOFF = datetime(2026, 12, 28, 9, 0, tzinfo=UTC)
REQUEST = b'{"date":"2026-12-28","league":"seriea","limit":200,"offset":0,"season":2026,"stage":"league","status":"scheduled","team":"home-1"}'
RESPONSE = b'{"data":{"games":[]}}'
SOURCE_FIXTURE = {
    "game_id": "game-1",
    "home_team_id": "home-1",
    "away_team_id": "away-1",
    "kickoff_utc": KICKOFF.isoformat(),
}
SCHEDULE_FIXTURE = {
    **SOURCE_FIXTURE,
    "home_team_name": "Home",
    "away_team_name": "Away",
    "home_team_abbrev": "HOM",
    "away_team_abbrev": "AWY",
}
SOURCE_DIGEST = "a" * 64
SOURCE_WITNESS_DIGEST = "b" * 64


class FakeIdentityResponse:
    status_code = 200
    history = []
    url = "https://api.github.com/user"
    headers = {"content-type": "application/json"}

    def __init__(self, login):
        self.login = login

    def json(self):
        return {"login": self.login}


class FakeSession:
    def __init__(self, login="MaksimBlud"):
        self.login = login

    def get(self, *args, **kwargs):
        if args and args[0] == "https://api.github.com/user":
            return FakeIdentityResponse(self.login)
        raise AssertionError("source witness lookup must be injected in this unit test")

    def post(self, *args, **kwargs):
        raise AssertionError("GitHub publication must be injected in this unit test")


class ScheduleWitnessPublisherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.schedule_bundle = self.root / "schedule"
        self.source_bundle = self.root / "source"
        self.schedule_bundle.mkdir()
        self.source_bundle.mkdir()
        self.manifest = {
            "source_game_id": "game-1",
            "source_witness_comment_id": 77,
            "source_bundle_manifest_sha256": SOURCE_DIGEST,
            "source_witness_payload_sha256": SOURCE_WITNESS_DIGEST,
            "source_captured_at_utc": "2026-12-28T07:40:00Z",
            "source_witness_created_at_utc": "2026-12-28T07:45:00Z",
            "request_started_at_utc": "2026-12-28T07:59:00Z",
            "response_received_at_utc": "2026-12-28T08:00:00Z",
            "quote_time_utc": QUOTE.isoformat(),
            "target_kickoff_utc": KICKOFF.isoformat(),
            "source_target_fixture": SOURCE_FIXTURE,
        }
        self.manifest_bytes = json.dumps(
            self.manifest, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        self.manifest_sha = hashlib.sha256(self.manifest_bytes).hexdigest()
        self.verified = {
            "manifest_sha256": self.manifest_sha,
            "request_sha256": hashlib.sha256(REQUEST).hexdigest(),
            "response_sha256": hashlib.sha256(RESPONSE).hexdigest(),
            "source_bundle_manifest_sha256": SOURCE_DIGEST,
            "source_witness_comment_id": 77,
            "source_witness_payload_sha256": SOURCE_WITNESS_DIGEST,
            "schedule_fixture": SCHEDULE_FIXTURE,
            "request_body": REQUEST,
            "response_body": RESPONSE,
        }
        self.source_witness = {
            "comment_id": 77,
            "created_at_utc": "2026-12-28T07:45:00Z",
            "payload_sha256": SOURCE_WITNESS_DIGEST,
            "payload": {"kind": "SOURCE_BUNDLE"},
        }
        self.context = {
            "source_digests": {"manifest_sha256": SOURCE_DIGEST},
            "source_witness": self.source_witness,
            "source_fixture": SOURCE_FIXTURE,
        }
        self.payload = {
            "schema_version": "MARKET_ANCHOR_V2_STRIKERAPI_SCHEDULE_WITNESS_V1",
            "kind": "SCHEDULE_RESPONSE",
            "repository": publisher.REPOSITORY,
            "issue_number": 900,
            "request_sha256": hashlib.sha256(REQUEST).hexdigest(),
            "response_sha256": hashlib.sha256(RESPONSE).hexdigest(),
            "source_witness_comment_id": 77,
        }
        self.payload_sha = hashlib.sha256(
            json.dumps(self.payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()

    def tearDown(self):
        self.temp.cleanup()

    def call(self, *, publish=False, context=None, created_at="2026-12-28T08:10:00Z",
             clock=datetime(2026, 12, 28, 8, 5, tzinfo=UTC), verified=None,
             session=None):
        created = {
            "comment_id": 99,
            "created_at_utc": created_at,
            "payload": self.payload,
            "payload_sha256": self.payload_sha,
        }
        with (
            patch.object(publisher.list_capture, "verify_private_list_games_schedule_bundle",
                         return_value=self.verified if verified is None else verified),
            patch.object(publisher.source_capture, "_read_regular_file",
                         return_value=self.manifest_bytes),
            patch.object(publisher.list_capture, "_source_context",
                         return_value=self.context if context is None else context),
            patch.object(publisher.schedule_witness, "build_schedule_witness_payload",
                         return_value=self.payload),
            patch.object(publisher.schedule_witness, "create_schedule_witness",
                         return_value=created) as create,
        ):
            report = publisher.publish_schedule_witness_from_private_capture(
                self.schedule_bundle,
                self.source_bundle,
                "game-1",
                source_witness_comment_id=77,
                github_token="test-token",
                repository=publisher.REPOSITORY,
                issue_number=900,
                expected_author="MaksimBlud",
                github_session=session or FakeSession(),
                publish=publish,
                clock=lambda: clock,
            )
        return report, create

    def test_dry_run_validates_hashes_and_never_posts_a_comment(self):
        report, create = self.call()
        self.assertEqual(report["status"], "READY_TO_PUBLISH")
        self.assertFalse(report["published"])
        self.assertFalse(report["quote_capture_allowed"])
        self.assertEqual(report["request_sha256"], hashlib.sha256(REQUEST).hexdigest())
        self.assertEqual(report["response_sha256"], hashlib.sha256(RESPONSE).hexdigest())
        create.assert_not_called()

    def test_explicit_publish_rechecks_and_returns_server_time_witness(self):
        report, create = self.call(publish=True)
        self.assertEqual(report["status"], "PUBLISHED_AND_VERIFIED_FOR_QUOTE")
        self.assertTrue(report["published"])
        self.assertTrue(report["server_schedule_witness_before_quote"])
        self.assertTrue(report["quote_capture_allowed"])
        self.assertEqual(report["schedule_witness_comment_id"], 99)
        create.assert_called_once()

    def test_server_witness_after_quote_is_published_but_cannot_authorize_quote(self):
        report, create = self.call(
            publish=True,
            created_at="2026-12-28T08:31:00Z",
        )
        self.assertEqual(report["status"], "PUBLISHED_BUT_TOO_LATE_FOR_QUOTE")
        self.assertTrue(report["published"])
        self.assertFalse(report["server_schedule_witness_before_quote"])
        self.assertFalse(report["quote_capture_allowed"])
        create.assert_called_once()

    def test_local_clock_after_quote_blocks_before_github_write(self):
        with (
            patch.object(publisher.list_capture, "verify_private_list_games_schedule_bundle",
                         return_value=self.verified),
            patch.object(publisher.source_capture, "_read_regular_file",
                         return_value=self.manifest_bytes),
            patch.object(publisher.list_capture, "_source_context",
                         return_value=self.context),
            patch.object(publisher.schedule_witness, "build_schedule_witness_payload",
                         return_value=self.payload),
            patch.object(publisher.schedule_witness, "create_schedule_witness") as create,
        ):
            with self.assertRaisesRegex(
                publisher.ScheduleWitnessPublisherError,
                "local clock says the requested quote time has passed",
            ):
                publisher.publish_schedule_witness_from_private_capture(
                    self.schedule_bundle,
                    self.source_bundle,
                    "game-1",
                    source_witness_comment_id=77,
                    github_token="test-token",
                    repository=publisher.REPOSITORY,
                    issue_number=900,
                    expected_author="MaksimBlud",
                    github_session=FakeSession(),
                    publish=True,
                    clock=lambda: datetime(2026, 12, 28, 8, 31, tzinfo=UTC),
                )
            create.assert_not_called()

    def test_source_manifest_sha_mismatch_blocks_publication(self):
        bad_context = {
            **self.context,
            "source_digests": {"manifest_sha256": "c" * 64},
        }
        with self.assertRaisesRegex(
            publisher.ScheduleWitnessPublisherError,
            "re-verified source bundle/witness does not match",
        ):
            self.call(publish=True, context=bad_context)

    def test_wrong_source_witness_id_blocks_before_source_bundle_lookup(self):
        with (
            patch.object(publisher.list_capture, "verify_private_list_games_schedule_bundle",
                         return_value=self.verified),
            patch.object(publisher.source_capture, "_read_regular_file",
                         return_value=self.manifest_bytes),
            patch.object(publisher.list_capture, "_source_context") as source_context,
        ):
            with self.assertRaisesRegex(
                publisher.ScheduleWitnessPublisherError,
                "source game, source witness ID or source SHA differs",
            ):
                publisher.publish_schedule_witness_from_private_capture(
                    self.schedule_bundle,
                    self.source_bundle,
                    "game-1",
                    source_witness_comment_id=78,
                    github_token="test-token",
                    repository=publisher.REPOSITORY,
                    issue_number=900,
                    expected_author="MaksimBlud",
                    github_session=FakeSession(),
                    publish=True,
                )
            source_context.assert_not_called()

    def test_invalid_private_schedule_bundle_blocks_before_source_lookup(self):
        with patch.object(
            publisher.list_capture,
            "verify_private_list_games_schedule_bundle",
            side_effect=ValueError("tampered"),
        ), patch.object(publisher.list_capture, "_source_context") as source_context:
            with self.assertRaisesRegex(
                publisher.ScheduleWitnessPublisherError,
                "failed exact SHA",
            ):
                publisher.publish_schedule_witness_from_private_capture(
                    self.schedule_bundle,
                    self.source_bundle,
                    "game-1",
                    source_witness_comment_id=77,
                    github_token="test-token",
                    repository=publisher.REPOSITORY,
                    issue_number=900,
                    expected_author="MaksimBlud",
                    github_session=FakeSession(),
                )
            source_context.assert_not_called()

    def test_report_contains_no_raw_bytes_or_credentials(self):
        report, _ = self.call()
        encoded = json.dumps(report)
        self.assertNotIn(REQUEST.decode("utf-8"), encoded)
        self.assertNotIn(RESPONSE.decode("utf-8"), encoded)
        self.assertNotIn("test-token", encoded)
        self.assertNotIn("api_key", report)
        self.assertNotIn("request_body", report)
        self.assertNotIn("response_body", report)

    def test_non_owner_token_is_rejected_before_comment_write(self):
        with (
            patch.object(publisher.list_capture, "verify_private_list_games_schedule_bundle",
                         return_value=self.verified),
            patch.object(publisher.source_capture, "_read_regular_file",
                         return_value=self.manifest_bytes),
            patch.object(publisher.list_capture, "_source_context",
                         return_value=self.context),
            patch.object(publisher.schedule_witness, "build_schedule_witness_payload",
                         return_value=self.payload),
            patch.object(publisher.schedule_witness, "create_schedule_witness") as create,
        ):
            with self.assertRaisesRegex(
                publisher.ScheduleWitnessPublisherError,
                "not authenticated as the repository owner",
            ):
                publisher.publish_schedule_witness_from_private_capture(
                    self.schedule_bundle,
                    self.source_bundle,
                    "game-1",
                    source_witness_comment_id=77,
                    github_token="test-token",
                    repository=publisher.REPOSITORY,
                    issue_number=900,
                    expected_author="MaksimBlud",
                    github_session=FakeSession(login="actions[bot]"),
                    publish=True,
                    clock=lambda: datetime(2026, 12, 28, 8, 5, tzinfo=UTC),
                )
            create.assert_not_called()

    def test_non_owner_publisher_is_rejected(self):
        with self.assertRaisesRegex(
            publisher.ScheduleWitnessPublisherError,
            "expected_author must be the repository owner",
        ):
            publisher.publish_schedule_witness_from_private_capture(
                self.schedule_bundle,
                self.source_bundle,
                "game-1",
                source_witness_comment_id=77,
                github_token="test-token",
                repository=publisher.REPOSITORY,
                issue_number=900,
                expected_author="someone-else",
                github_session=FakeSession(),
            )


if __name__ == "__main__":
    unittest.main()
