from __future__ import annotations

import copy
import hashlib
import io
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
import tempfile
import threading
import unittest
from unittest.mock import patch

import serie_a_v2_strikerapi_private_capture as capture
from serie_a_v2_strikerapi_rate_limit import (
    DEFAULT_STRIKERAPI_RATE_LIMITER,
    StrikerApiRateLimiter,
)

# Existing fixture calls use a zero-delay test setting; dedicated tests below
# exercise the production 6.1-second policy with an injected clock.
DEFAULT_STRIKERAPI_RATE_LIMITER.minimum_interval_seconds = 0.0


UTC = timezone.utc
START = datetime(2026, 12, 2, 10, 0, tzinfo=UTC)
RECEIVED = datetime(2026, 12, 2, 10, 1, tzinfo=UTC)
QUOTE = datetime(2026, 12, 2, 11, 0, tzinfo=UTC)
KICKOFF = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
API_KEY = "test-key-must-never-be-persisted"


def valid_item(game_id: str = "740916") -> dict:
    return {
        "game": {
            "game_id": game_id,
            "season": 2026,
            "date": "2026-12-01",
            "status": "final",
            "stage": "Regular Season",
            "competition": "Italian Serie A",
            "starts_at": "2026-12-01T18:00:00.000Z",
            "updated_at": "2026-12-01T22:00:00.000Z",
            "result": "H",
            "home": {"team_id": "382", "name": "Home FC", "score": 2},
            "away": {"team_id": "359", "name": "Away FC", "score": 1},
        },
        "team_stats": [
            {
                "team_id": "382",
                "home": True,
                "goals": 2,
                "corners": 6,
                "yellow_cards": 1,
                "red_cards": 0,
            },
            {
                "team_id": "359",
                "home": False,
                "goals": 1,
                "corners": 3,
                "yellow_cards": 2,
                "red_cards": 0,
            },
        ],
        # Deliberately present in the raw provider response. It must not enter
        # the frozen-feature projection and must never be published.
        "odds": [{"bookmaker": "example", "home": 1.8, "draw": 3.5, "away": 4.2}],
    }


def raw_response() -> bytes:
    return json.dumps(
        {"data": {"games": [valid_item()], "game_count": 1, "not_found": []}},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


class FakeRaw:
    def __init__(self, body: bytes):
        self._stream = io.BytesIO(body)

    def read(self, size: int, decode_content: bool = False) -> bytes:
        return self._stream.read(size)


class FakeResponse:
    def __init__(
        self,
        body: bytes | None = None,
        *,
        status_code: int = 200,
        headers: dict | None = None,
        url: str = capture.API_URL,
        history: list | None = None,
    ):
        self.body = raw_response() if body is None else body
        self.status_code = status_code
        self.headers = headers or {
            "content-type": "application/json; charset=utf-8",
            "content-length": str(len(self.body)),
            "content-encoding": "identity",
        }
        self.url = url
        self.history = history or []
        self.raw = FakeRaw(self.body)
        self.request = None
        self.closed = False

    def close(self):
        self.closed = True


class FakeSession:
    def __init__(self, response: FakeResponse | None = None):
        self.response = response or FakeResponse()
        self.calls: list[dict] = []

    def post(self, url: str, **kwargs):
        self.calls.append({"url": url, **kwargs})
        self.response.request = SimpleNamespace(
            method="POST",
            url=url,
            body=kwargs.get("data"),
            headers=dict(kwargs.get("headers") or {}),
        )
        return self.response


class StrikerApiRateLimiterTests(unittest.TestCase):
    def test_wait_keeps_calls_below_ten_per_minute(self):
        now = [0.0]
        sleeps = []

        def sleep(seconds):
            sleeps.append(seconds)
            now[0] += seconds

        limiter = StrikerApiRateLimiter(monotonic=lambda: now[0], sleep=sleep)
        limiter.wait()
        now[0] += 1.0
        limiter.wait()

        self.assertAlmostEqual(limiter.minimum_interval_seconds, 6.1)
        self.assertEqual(len(sleeps), 1)
        self.assertAlmostEqual(sleeps[0], 5.1)
        self.assertGreaterEqual(now[0], 6.1)

    def test_non_monotonic_clock_fails_closed(self):
        values = iter((10.0, 9.0))
        limiter = StrikerApiRateLimiter(monotonic=lambda: next(values), sleep=lambda _: None)
        limiter.wait()
        with self.assertRaisesRegex(ValueError, "moved backwards"):
            limiter.wait()

    def test_sleep_that_does_not_advance_clock_fails_closed(self):
        now = [0.0]
        limiter = StrikerApiRateLimiter(monotonic=lambda: now[0], sleep=lambda _: None)
        limiter.wait()
        with self.assertRaisesRegex(ValueError, "sleep did not advance"):
            limiter.wait()

    def test_non_finite_monotonic_value_fails_closed(self):
        limiter = StrikerApiRateLimiter(monotonic=lambda: float("nan"), sleep=lambda _: None)
        with self.assertRaisesRegex(ValueError, "finite number"):
            limiter.wait()

    def test_constructor_rejects_non_positive_or_non_finite_interval(self):
        for interval in (0, -1, float("inf"), float("nan"), True):
            with self.subTest(interval=interval):
                with self.assertRaisesRegex(ValueError, "finite and positive"):
                    StrikerApiRateLimiter(minimum_interval_seconds=interval)

    def test_wait_serializes_concurrent_calls(self):
        now = [0.0]
        clock_lock = threading.Lock()
        results = []
        results_lock = threading.Lock()
        barrier = threading.Barrier(3)

        def monotonic():
            with clock_lock:
                return now[0]

        def sleep(seconds):
            with clock_lock:
                now[0] += seconds

        limiter = StrikerApiRateLimiter(monotonic=monotonic, sleep=sleep)

        def worker():
            barrier.wait()
            started_at = limiter.wait()
            with results_lock:
                results.append(started_at)

        threads = [threading.Thread(target=worker) for _ in range(2)]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join(timeout=2.0)

        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(len(results), 2)
        first, second = sorted(results)
        self.assertGreaterEqual(second - first, 6.1 - 1e-9)



class PrivateCaptureClientTests(unittest.TestCase):
    def setUp(self):
        self.rights_gate_patch = patch.object(
            capture,
            "require_strikerapi_source_capture_authorized",
            return_value={"test_only_authorized": True},
        )
        self.rights_gate_patch.start()
        self.addCleanup(self.rights_gate_patch.stop)
        self.expected = {
            "740916": {
                "expected_season": 2026,
                "expected_match_date": "2026-12-01",
                "expected_stage": "Regular Season",
                "expected_competition": "Italian Serie A",
                "expected_home_team_id": "382",
                "expected_away_team_id": "359",
                "expected_target_game_id": "target-001",
                "expected_target_home_team_id": "TARGET_HOME",
                "expected_target_away_team_id": "TARGET_AWAY",
                "quote_time_utc": QUOTE,
                "target_kickoff_utc": KICKOFF,
            }
        }

    def clock(self, start=START, request_started=None, received=RECEIVED):
        values = iter((start, start if request_started is None else request_started, received))
        return lambda: next(values)

    def capture(self, directory: Path, *, session=None, expected=None, clock=None, rate_limiter=None):
        return capture.capture_strikerapi_prequote_batch(
            ["740916"],
            expected_games=self.expected if expected is None else expected,
            api_key=API_KEY,
            private_dir=directory,
            session=FakeSession() if session is None else session,
            clock=self.clock() if clock is None else clock,
            rate_limiter=DEFAULT_STRIKERAPI_RATE_LIMITER if rate_limiter is None else rate_limiter,
        )

    def test_source_request_at_quote_time_fails_before_network_or_directory_creation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "private"
            session = FakeSession()
            with self.assertRaisesRegex(
                capture.PrivateCaptureError,
                "strictly earlier than the quote",
            ):
                self.capture(root, session=session, clock=self.clock(start=QUOTE, request_started=QUOTE))
            self.assertEqual(session.calls, [])
            self.assertFalse(root.exists())

    def test_rate_limiter_runs_before_source_http_request(self):
        order = []

        class RecordingLimiter:
            def wait(self):
                order.append("wait")

        class OrderedSession(FakeSession):
            def post(self, url, **kwargs):
                order.append("post")
                return super().post(url, **kwargs)

        with tempfile.TemporaryDirectory() as temp:
            self.capture(
                Path(temp) / "private",
                session=OrderedSession(),
                rate_limiter=RecordingLimiter(),
            )
        self.assertEqual(order, ["wait", "post"])

    def test_valid_capture_saves_exact_bytes_only_in_private_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "private"
            session = FakeSession()
            result = self.capture(root, session=session)
            bundle = Path(result["private_capture"]["bundle_path"])

            self.assertTrue(result["batch_receipt"]["source_before_all_quotes"])
            self.assertTrue(result["batch_receipt"]["all_target_quotes_pre_kickoff"])
            self.assertEqual(
                result["matches"]["740916"]["source_receipt"]["target_game_id"],
                "target-001",
            )
            self.assertFalse(result["batch_receipt"]["all_matches_v2_feature_eligible"])
            self.assertEqual(len(session.calls), 1)
            call = session.calls[0]
            self.assertEqual(call["url"], capture.API_URL)
            self.assertEqual(call["headers"]["x-api-key"], API_KEY)
            self.assertEqual(call["headers"]["content-type"], "application/json")
            self.assertEqual(call["headers"]["accept-encoding"], "identity")
            self.assertEqual(session.response.request.body, call["data"])
            self.assertEqual(session.response.request.method, "POST")
            self.assertEqual(session.response.request.url, capture.API_URL)
            self.assertEqual(call["allow_redirects"], False)
            self.assertEqual(call["stream"], True)
            self.assertEqual(call["timeout"], capture.REQUEST_TIMEOUT)
            self.assertTrue(session.response.closed)

            request_body = (bundle / "request.json").read_bytes()
            response_body = (bundle / "response.bin").read_bytes()
            projection = json.loads((bundle / "validated.json").read_text(encoding="utf-8"))
            manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))

            self.assertEqual(request_body, call["data"])
            self.assertEqual(response_body, raw_response())
            self.assertEqual(hashlib.sha256(request_body).hexdigest(), manifest["request_body_sha256"])
            self.assertEqual(hashlib.sha256(response_body).hexdigest(), manifest["response_body_sha256"])
            self.assertEqual(projection["matches"]["740916"]["team_stats"]["home"]["corners"], 6)
            self.assertNotIn("odds", projection["matches"]["740916"])
            self.assertNotIn("odds", projection["matches"]["740916"]["match"])
            self.assertNotIn(API_KEY, request_body.decode("utf-8"))
            self.assertNotIn(API_KEY, (bundle / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(manifest["privacy"]["raw_response_retained"])
            self.assertFalse(manifest["privacy"]["raw_response_uploaded"])
            self.assertFalse(manifest["privacy"]["api_key_persisted"])
            self.assertEqual(
                result["private_capture"]["response_body_sha256"],
                hashlib.sha256(raw_response()).hexdigest(),
            )
            self.assertEqual(
                capture.verify_private_capture_bundle(bundle),
                {
                    "manifest_sha256": result["private_capture"]["manifest_sha256"],
                    "request_body_sha256": result["private_capture"]["request_body_sha256"],
                    "response_body_sha256": result["private_capture"]["response_body_sha256"],
                    "validated_projection_sha256": result["private_capture"]["validated_projection_sha256"],
                },
            )
            self.assertEqual(os.stat(bundle).st_mode & 0o777, 0o500)

    def test_prepared_request_body_must_match_hashed_request_bytes(self):
        class MutatingSession(FakeSession):
            def post(self, url: str, **kwargs):
                response = super().post(url, **kwargs)
                response.request.body = b'{"game_ids":["different"],"league":"seriea"}'
                return response

        with tempfile.TemporaryDirectory() as temp:
            session = MutatingSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "prepared HTTP method, URL or body"):
                self.capture(Path(temp) / "private", session=session)
            self.assertEqual(len(session.calls), 1)
            self.assertEqual(list((Path(temp) / "private").iterdir()), [])

    def test_prepared_request_api_key_header_must_match_explicit_key(self):
        class MutatingSession(FakeSession):
            def post(self, url: str, **kwargs):
                response = super().post(url, **kwargs)
                response.request.headers["x-api-key"] = "different-key"
                return response

        with tempfile.TemporaryDirectory() as temp:
            session = MutatingSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "explicit API key header"):
                self.capture(Path(temp) / "private", session=session)
            self.assertEqual(list((Path(temp) / "private").iterdir()), [])

    def test_prepared_request_url_must_match_fixed_endpoint(self):
        class MutatingSession(FakeSession):
            def post(self, url: str, **kwargs):
                response = super().post(url, **kwargs)
                response.request.url = "https://attacker.example/v1/get_game"
                return response

        with tempfile.TemporaryDirectory() as temp:
            session = MutatingSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "prepared HTTP method, URL or body"):
                self.capture(Path(temp) / "private", session=session)
            self.assertEqual(list((Path(temp) / "private").iterdir()), [])

    def test_request_contains_only_game_ids_and_fixed_league(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession()
            self.capture(Path(temp) / "private", session=session)
            body = json.loads(session.calls[0]["data"].decode("utf-8"))
            self.assertEqual(body, {"game_ids": ["740916"], "league": "seriea"})
            self.assertEqual(set(body), {"game_ids", "league"})

    def test_api_key_is_never_written_to_any_bundle_file(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture(Path(temp) / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            for path in bundle.iterdir():
                self.assertNotIn(API_KEY.encode(), path.read_bytes())

    def test_missing_key_fails_before_network(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "explicit non-empty"):
                capture.capture_strikerapi_prequote_batch(
                    ["740916"],
                    expected_games=self.expected,
                    api_key=" ",
                    private_dir=Path(temp) / "private",
                    session=session,
                    clock=self.clock(),
                )
            self.assertEqual(session.calls, [])

    def test_missing_explicit_session_fails_before_network(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(capture.PrivateCaptureError, "explicit HTTP session"):
                capture.capture_strikerapi_prequote_batch(
                    ["740916"],
                    expected_games=self.expected,
                    api_key=API_KEY,
                    private_dir=Path(temp) / "private",
                    session=None,
                    clock=self.clock(),
                )

    def test_duplicate_game_ids_fail_before_network(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "duplicates"):
                capture.capture_strikerapi_prequote_batch(
                    ["740916", "740916"],
                    expected_games=self.expected,
                    api_key=API_KEY,
                    private_dir=Path(temp) / "private",
                    session=session,
                    clock=self.clock(),
                )
            self.assertEqual(session.calls, [])

    def test_expected_identity_set_must_match_before_network(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "exactly match"):
                self.capture(Path(temp) / "private", session=session, expected={})
            self.assertEqual(session.calls, [])

    def test_capture_path_inside_repository_is_rejected_before_network_or_directory_creation(self):
        path = Path(__file__).resolve().parents[1] / "tmp-v2-private-capture-test"
        session = FakeSession()
        try:
            with self.assertRaisesRegex(capture.PrivateCaptureError, "outside the repository"):
                self.capture(path, session=session)
            self.assertEqual(session.calls, [])
            self.assertFalse(path.exists())
        finally:
            if path.exists():
                path.rmdir()

    def test_group_world_accessible_private_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "private"
            root.mkdir(mode=0o755)
            os.chmod(root, 0o755)
            session = FakeSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "group or other"):
                self.capture(root, session=session)
            self.assertEqual(session.calls, [])

    def test_existing_request_timestamp_bundle_blocks_before_network(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "private"
            root.mkdir(mode=0o700)
            request_body = capture._canonical_json({"game_ids": ["740916"], "league": "seriea"})
            request_sha = hashlib.sha256(request_body).hexdigest()
            stamp = START.strftime("%Y%m%dT%H%M%S%fZ")
            (root / f"strikerapi-get-game-{stamp}-{request_sha[:12]}").mkdir(mode=0o700)
            session = FakeSession()
            with self.assertRaisesRegex(capture.PrivateCaptureError, "already exists"):
                self.capture(root, session=session)
            self.assertEqual(session.calls, [])

    def test_capture_equal_to_quote_is_rejected_and_bundle_removed(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession()
            with self.assertRaisesRegex(ValueError, "strictly earlier than the quote"):
                self.capture(
                    Path(temp) / "private",
                    session=session,
                    clock=self.clock(START, QUOTE),
                )
            self.assertEqual(session.calls, [])
            self.assertEqual(list((Path(temp) / "private").iterdir()), [])

    def test_provider_updated_after_capture_is_rejected_and_bundle_removed(self):
        payload = {"data": {"games": [valid_item()], "game_count": 1, "not_found": []}}
        payload["data"]["games"][0]["game"]["updated_at"] = "2026-12-02T10:02:00Z"
        body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession(FakeResponse(body))
            with self.assertRaisesRegex(ValueError, "later than the local source capture"):
                self.capture(Path(temp) / "private", session=session)
            self.assertEqual(list((Path(temp) / "private").iterdir()), [])

    def test_redirect_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession(FakeResponse(status_code=302))
            with self.assertRaisesRegex(capture.PrivateCaptureError, "HTTP 200"):
                self.capture(Path(temp) / "private", session=session)
            self.assertEqual(list((Path(temp) / "private").iterdir()), [])

    def test_response_url_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession(FakeResponse(url="https://attacker.example/v1/get_game"))
            with self.assertRaisesRegex(capture.PrivateCaptureError, "fixed StrikerAPI endpoint"):
                self.capture(Path(temp) / "private", session=session)

    def test_non_json_content_type_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            session = FakeSession(FakeResponse(headers={"content-type": "text/html"}))
            with self.assertRaisesRegex(capture.PrivateCaptureError, "Content-Type"):
                self.capture(Path(temp) / "private", session=session)

    def test_compressed_response_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            headers = {
                "content-type": "application/json",
                "content-length": str(len(raw_response())),
                "content-encoding": "gzip",
            }
            session = FakeSession(FakeResponse(headers=headers))
            with self.assertRaisesRegex(capture.PrivateCaptureError, "compressed responses"):
                self.capture(Path(temp) / "private", session=session)

    def test_content_length_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            headers = {
                "content-type": "application/json",
                "content-length": str(len(raw_response()) + 1),
                "content-encoding": "identity",
            }
            session = FakeSession(FakeResponse(headers=headers))
            with self.assertRaisesRegex(capture.PrivateCaptureError, "does not match"):
                self.capture(Path(temp) / "private", session=session)

    def test_oversized_content_length_is_rejected_before_body_read(self):
        with tempfile.TemporaryDirectory() as temp:
            headers = {
                "content-type": "application/json",
                "content-length": str(capture.MAX_RESPONSE_BYTES + 1),
                "content-encoding": "identity",
            }
            session = FakeSession(FakeResponse(headers=headers))
            with self.assertRaisesRegex(capture.PrivateCaptureError, "exceeds the size limit"):
                self.capture(Path(temp) / "private", session=session)

    def test_manifest_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture(Path(temp) / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            os.chmod(bundle, 0o700)
            manifest_path = bundle / "manifest.json"
            manifest_path.chmod(0o600)
            manifest_path.write_bytes(manifest_path.read_bytes() + b" ")
            with self.assertRaisesRegex(capture.PrivateCaptureError, "manifest SHA-256 mismatch"):
                capture.verify_private_capture_bundle(bundle)

    def test_response_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture(Path(temp) / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            os.chmod(bundle, 0o700)
            response_path = bundle / "response.bin"
            response_path.chmod(0o600)
            response_path.write_bytes(response_path.read_bytes() + b" ")
            with self.assertRaisesRegex(capture.PrivateCaptureError, "response body SHA-256 mismatch"):
                capture.verify_private_capture_bundle(bundle)

    def test_verify_rejects_oversized_manifest_before_json_parse(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture(Path(temp) / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            os.chmod(bundle, 0o700)
            manifest_path = bundle / "manifest.json"
            manifest_path.chmod(0o600)
            with manifest_path.open("ab") as handle:
                handle.truncate(capture.MAX_MANIFEST_BYTES + 1)
            with self.assertRaisesRegex(
                capture.PrivateCaptureError, "exceeds its fixed size limit"
            ):
                capture.verify_private_capture_bundle(bundle)

    def test_verify_rejects_oversized_response_before_hashing(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture(Path(temp) / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            os.chmod(bundle, 0o700)
            response_path = bundle / "response.bin"
            response_path.chmod(0o600)
            with response_path.open("r+b") as handle:
                handle.truncate(capture.MAX_RESPONSE_BYTES + 1)
            with self.assertRaisesRegex(
                capture.PrivateCaptureError, "exceeds its fixed size limit"
            ):
                capture.verify_private_capture_bundle(bundle)

    def test_verify_rejects_symlink_bundle_member_without_following_it(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = self.capture(root / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            os.chmod(bundle, 0o700)
            outside = root / "outside.bin"
            outside.write_bytes(b"must-not-be-read")
            response_path = bundle / "response.bin"
            response_path.unlink()
            response_path.symlink_to(outside)
            with self.assertRaisesRegex(
                capture.PrivateCaptureError, "regular non-symlink files"
            ):
                capture.verify_private_capture_bundle(bundle)

    def test_verify_rejects_unexpected_bundle_member(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture(Path(temp) / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            os.chmod(bundle, 0o700)
            (bundle / "unexpected.txt").write_text("extra", encoding="utf-8")
            with self.assertRaisesRegex(
                capture.PrivateCaptureError, "file inventory is incomplete or unexpected"
            ):
                capture.verify_private_capture_bundle(bundle)

    def test_verify_rejects_group_world_accessible_bundle_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture(Path(temp) / "private")
            bundle = Path(result["private_capture"]["bundle_path"])
            os.chmod(bundle, 0o755)
            with self.assertRaisesRegex(
                capture.PrivateCaptureError, "directory is accessible to group or other"
            ):
                capture.verify_private_capture_bundle(bundle)

    def test_capture_workflow_has_no_live_credentials_network_or_artifact_upload(self):
        workflow_path = (
            Path(__file__).resolve().parents[1]
            / ".github"
            / "workflows"
            / "serie-a-v2-strikerapi-private-capture-validation.yml"
        )
        workflow = workflow_path.read_text(encoding="utf-8").lower()
        for forbidden in (
            "upload-artifact",
            "download-artifact",
            "secrets.",
            "strikerapi_api_key",
            "mcp.strikerapi.com",
            "supabase_url",
            "supabase_key",
            "schedule:",
            "workflow_dispatch:",
        ):
            self.assertNotIn(forbidden, workflow)
        self.assertIn("python -m unittest", workflow)


if __name__ == "__main__":
    unittest.main()
