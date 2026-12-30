from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import serie_a_v2_strikerapi_list_games_capture as capture


def utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def scheduled_response(*, completed_games: int = 0) -> bytes:
    data = {
        "games": [
            {
                "game_id": "target-game",
                "season": 2026,
                "stage": "Regular Season",
                "date": "2026-12-29",
                "starts_at": "2026-12-29T18:00:00.000Z",
                "status": "scheduled",
                "status_detail": "Tue, Dec 29 at 1:00 PM EST",
                "home": {"team_id": "10", "abbrev": "MIL", "name": "Milan", "score": None},
                "away": {"team_id": "20", "abbrev": "ROM", "name": "Roma", "score": None},
                "result": None,
                "neutral_site": None,
                "venue": "San Siro",
                "city": "Milan",
                "attendance": None,
                "updated_at": "2026-12-28T06:00:00.000Z",
                "shot_coverage": None,
            }
        ],
        "count": 1,
        "next_offset": None,
        "summary": {
            "scope": "every final match the filters match, not only this page",
            "games": completed_games,
            "goals_per_game": 0,
            "over_1_5": 0,
            "over_2_5": 0,
            "over_3_5": 0,
            "both_teams_scored": 0,
            "home_win": 0,
            "draw": 0,
            "away_win": 0,
        },
    }
    return json.dumps({"data": data}, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


class RawBody:
    def __init__(self, body: bytes):
        self.body = body
        self.offset = 0

    def read(self, size: int, decode_content: bool = False) -> bytes:
        chunk = self.body[self.offset:self.offset + size]
        self.offset += len(chunk)
        return chunk


class PreparedRequest:
    def __init__(self, body: bytes, *, url: str | None = None):
        self.method = "POST"
        self.url = url or capture.API_URL
        self.body = body
        self.headers = {
            "x-api-key": "test-api-key",
            "content-type": "application/json",
            "accept-encoding": "identity",
        }


class FakeResponse:
    def __init__(self, body: bytes, request_body: bytes, *, status_code: int = 200, url: str | None = None):
        self.status_code = status_code
        self.history = []
        self.url = url or capture.API_URL
        self.headers = {
            "content-type": "application/json; charset=utf-8",
            "content-encoding": "identity",
            "content-length": str(len(body)),
        }
        self.raw = RawBody(body)
        self.request = PreparedRequest(request_body)
        self.closed = False

    def close(self) -> None:
        self.closed = True


class FakeSession:
    def __init__(self, body: bytes, events: list[str] | None = None):
        self.body = body
        self.posts = []
        self.events = events

    def post(self, url: str, **kwargs):
        self.posts.append((url, kwargs))
        if self.events is not None:
            self.events.append("post")
        return FakeResponse(self.body, kwargs["data"])


class FakeGitHubSession:
    def get(self, *args, **kwargs):
        raise AssertionError("source witness lookup should be mocked in this offline test")


class FakeLimiter:
    def __init__(self, events: list[str], *, error: Exception | None = None):
        self.events = events
        self.error = error

    def wait(self):
        self.events.append("wait")
        if self.error:
            raise self.error
        return 0.0


class FakeClock:
    def __init__(self, values: list[str]):
        self.values = [utc(value) for value in values]

    def __call__(self) -> datetime:
        if not self.values:
            raise AssertionError("capture clock was called more times than expected")
        return self.values.pop(0)


class ListGamesCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source_bundle = self.root / "source-bundle"
        self.source_bundle.mkdir()
        self.private_dir = self.root / "private"
        self.receipt = {
            "captured_at_utc": "2026-12-28T06:00:00Z",
            "quote_time_utc": "2026-12-28T08:00:00Z",
            "target_kickoff_utc": "2026-12-29T18:00:00Z",
            "request_league": "seriea",
            "target_game_id": "target-game",
            "target_home_team_id": "10",
            "target_away_team_id": "20",
        }
        self.source_fixture = {
            "game_id": "target-game",
            "home_team_id": "10",
            "away_team_id": "20",
            "kickoff_utc": "2026-12-29T18:00:00+00:00",
        }
        self.digests = {
            "manifest_sha256": "a" * 64,
            "validated_projection_sha256": "b" * 64,
        }
        self.witness = {
            "comment_id": 77,
            "created_at_utc": "2026-12-28T06:01:00Z",
            "payload_sha256": "c" * 64,
        }
        self.patches = [
            patch(
                "serie_a_v2_strikerapi_list_games_capture.source_capture._load_verified_source_receipt",
                return_value=(self.receipt, self.digests),
            ),
            patch(
                "serie_a_v2_strikerapi_list_games_capture.source_capture._target_fixture_from_source",
                return_value=self.source_fixture,
            ),
            patch(
                "serie_a_v2_strikerapi_list_games_capture.schedule_witness.fetch_github_comment",
                return_value={"id": 77, "body": "mocked"},
            ),
            patch(
                "serie_a_v2_strikerapi_list_games_capture.schedule_witness.verify_source_bundle_witness_comment",
                return_value=self.witness,
            ),
        ]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def capture(self, *, body: bytes | None = None, clock: FakeClock | None = None, limiter=None):
        events: list[str] = []
        session = FakeSession(body or scheduled_response(), events=events)
        if limiter is None:
            limiter = FakeLimiter(events)
        else:
            limiter.events = events
        result = capture.capture_strikerapi_list_games_schedule(
            self.source_bundle,
            "historical-source-game-1",
            source_witness_comment_id=77,
            github_token="test-github-token",
            github_session=FakeGitHubSession(),
            repository="MaksimBlud/football-ai",
            issue_number=1288,
            expected_author="MaksimBlud",
            api_key="test-api-key",
            private_dir=self.private_dir,
            session=session,
            limit=200,
            offset=0,
            rate_limiter=limiter,
            clock=clock or FakeClock([
                "2026-12-28T07:02:00Z",
                "2026-12-28T07:02:05Z",
            ]),
        )
        return result, session, events

    def test_rate_limited_capture_persists_exact_private_bytes_and_no_outcomes(self):
        result, session, events = self.capture()
        self.assertEqual(events, ["wait", "post"])
        self.assertEqual(len(session.posts), 1)
        url, kwargs = session.posts[0]
        self.assertEqual(url, capture.API_URL)
        self.assertEqual(kwargs["allow_redirects"], False)
        self.assertEqual(kwargs["stream"], True)
        self.assertEqual(kwargs["data"], result["request_body"])
        request = json.loads(result["request_body"].decode("utf-8"))
        self.assertEqual(request["team"], "10")
        self.assertEqual(request["date"], "2026-12-29")
        self.assertFalse(result["target_outcomes_read"])
        self.assertFalse(result["target_market_data_read"])
        self.assertFalse(result["evaluation_eligible"])
        self.assertTrue(result["no_bet"])
        self.assertEqual(result["schedule_fixture"]["game_id"], "target-game")
        self.assertEqual(result["manifest_sha256"], capture._sha256(
            (Path(result["bundle_path"]) / "manifest.json").read_bytes()
        ))
        self.assertEqual(result["response_sha256"], capture._sha256(result["response_body"]))
        self.assertEqual(
            {p.name for p in Path(result["bundle_path"]).iterdir()},
            {"request.json", "response.json", "manifest.json"},
        )

    def test_nonzero_completed_match_summary_fails_closed_before_persistence(self):
        with self.assertRaises(capture.ListGamesCaptureError):
            self.capture(body=scheduled_response(completed_games=1))
        self.assertTrue(self.private_dir.exists())
        self.assertEqual(list(self.private_dir.iterdir()), [])

    def test_rate_limiter_failure_blocks_provider_request(self):
        events: list[str] = []
        session = FakeSession(scheduled_response())
        limiter = FakeLimiter(events, error=RuntimeError("pacing unavailable"))
        with self.assertRaises(capture.ListGamesCaptureError):
            capture.capture_strikerapi_list_games_schedule(
                self.source_bundle,
                "historical-source-game-1",
                source_witness_comment_id=77,
                github_token="test-github-token",
                github_session=FakeGitHubSession(),
                repository="MaksimBlud/football-ai",
                issue_number=1288,
                expected_author="MaksimBlud",
                api_key="test-api-key",
                private_dir=self.private_dir,
                session=session,
                rate_limiter=limiter,
                clock=FakeClock(["2026-12-28T07:02:00Z"]),
            )
        self.assertEqual(events, ["wait"])
        self.assertEqual(session.posts, [])

    def test_source_witness_failure_blocks_provider_request(self):
        session = FakeSession(scheduled_response())
        with patch(
            "serie_a_v2_strikerapi_list_games_capture.schedule_witness.verify_source_bundle_witness_comment",
            side_effect=ValueError("edited witness"),
        ):
            with self.assertRaises(capture.ListGamesCaptureError):
                capture.capture_strikerapi_list_games_schedule(
                    self.source_bundle,
                    "historical-source-game-1",
                    source_witness_comment_id=77,
                    github_token="test-github-token",
                    github_session=FakeGitHubSession(),
                    repository="MaksimBlud/football-ai",
                    issue_number=1288,
                    expected_author="MaksimBlud",
                    api_key="test-api-key",
                    private_dir=self.private_dir,
                    session=session,
                    rate_limiter=FakeLimiter([]),
                    clock=FakeClock(["2026-12-28T07:02:00Z"]),
                )
        self.assertEqual(session.posts, [])

    def test_response_at_or_after_quote_time_is_not_persisted(self):
        session = FakeSession(scheduled_response())
        with self.assertRaises(capture.ListGamesCaptureError):
            capture.capture_strikerapi_list_games_schedule(
                self.source_bundle,
                "historical-source-game-1",
                source_witness_comment_id=77,
                github_token="test-github-token",
                github_session=FakeGitHubSession(),
                repository="MaksimBlud/football-ai",
                issue_number=1288,
                expected_author="MaksimBlud",
                api_key="test-api-key",
                private_dir=self.private_dir,
                session=session,
                rate_limiter=FakeLimiter([]),
                clock=FakeClock([
                    "2026-12-28T07:02:00Z",
                    "2026-12-28T08:00:00Z",
                ]),
            )
        self.assertEqual(len(session.posts), 1)
        self.assertTrue(self.private_dir.exists())
        self.assertEqual(list(self.private_dir.iterdir()), [])

    def test_invalid_page_contract_is_rejected_without_network(self):
        scope = {"team_id": "10", "kickoff_utc": "2026-12-29T18:00:00Z"}
        with self.assertRaises(capture.ListGamesCaptureError):
            capture._request_body(limit=True, offset=0, **scope)
        with self.assertRaises(capture.ListGamesCaptureError):
            capture._request_body(limit=201, offset=0, **scope)
        with self.assertRaises(capture.ListGamesCaptureError):
            capture._request_body(limit=200, offset=-1, **scope)
        with self.assertRaises(capture.ListGamesCaptureError):
            capture._request_body(limit=200, offset=0, team_id="", kickoff_utc=scope["kickoff_utc"])
        with self.assertRaises(capture.ListGamesCaptureError):
            capture._request_body(limit=200, offset=0, team_id="10", kickoff_utc="not-a-time")


if __name__ == "__main__":
    unittest.main()
