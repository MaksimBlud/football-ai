from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch

import serie_a_v2_strikerapi_target_quote_capture as capture

SOURCE_CAPTURE = "2026-12-23T09:00:00Z"
PROVIDER_UPDATED = "2026-12-23T08:55:00Z"
PREFLIGHT = "2026-12-23T09:59:00Z"
REQUEST_STARTED = "2026-12-23T10:00:00Z"
RESPONSE_RECEIVED = "2026-12-23T10:01:00Z"
KICKOFF = "2026-12-23T12:00:00Z"
API_KEY = "test-key-not-to-persist"
SOURCE = {
    "raw_response_sha256": "a" * 64,
    "captured_at_utc": SOURCE_CAPTURE,
    "provider_updated_at_utc": PROVIDER_UPDATED,
    "target_kickoff_utc": KICKOFF,
    "request_league": "seriea",
    "target_game_id": "target-001",
    "target_home_team_id": "HOME",
    "target_away_team_id": "AWAY",
    "source_before_quote": True,
    "target_quote_is_pre_match": True,
    "provider_updated_before_capture": True,
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def quote_payload(*, game_id="target-001", home_id="HOME", away_id="AWAY",
                  kickoff=KICKOFF, captured_at="2026-12-23T09:30:00Z"):
    return {
        "data": {
            "game": {
                "game_id": game_id,
                "status": "scheduled",
                "starts_at": kickoff,
                "home": {"team_id": home_id, "name": "Cagliari", "score": None},
                "away": {"team_id": away_id, "name": "Genoa", "score": None},
                "result": None,
            },
            "movement": {
                "bookmaker-a": [{
                    "captured_at": captured_at,
                    "home_ml": -110,
                    "draw_ml": 220,
                    "away_ml": 280,
                }]
            },
        }
    }


class FakeRaw:
    def __init__(self, body):
        self.body = body
        self.offset = 0

    def read(self, amount, decode_content=False):
        chunk = self.body[self.offset:self.offset + amount]
        self.offset += len(chunk)
        return chunk


class FakePrepared:
    def __init__(self, body, headers):
        self.method = "POST"
        self.url = capture.API_URL
        self.body = body
        self.headers = headers


class FakeResponse:
    def __init__(self, request_body, response_body, headers, *,
                 status=200, response_headers=None, history=(), url=capture.API_URL):
        self.request = FakePrepared(request_body, headers)
        self.status_code = status
        self.url = url
        self.history = history
        self.headers = response_headers or {
            "Content-Type": "application/json",
            "Content-Length": str(len(response_body)),
            "Content-Encoding": "identity",
        }
        self.raw = FakeRaw(response_body)
        self.closed = False

    def close(self):
        self.closed = True


class FakeSession:
    def __init__(self, response_body, *, response_kwargs=None, on_post=None):
        self.response_body = response_body
        self.response_kwargs = response_kwargs or {}
        self.on_post = on_post
        self.calls = []
        self.response = None

    def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        if self.on_post:
            self.on_post()
        self.response = FakeResponse(
            kwargs["data"], self.response_body, kwargs["headers"],
            **self.response_kwargs,
        )
        return self.response


class TargetQuoteCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source_bundle = self.root / "source-bundle"
        self.source_bundle.mkdir(mode=0o700)
        self.validated_source = canonical({
            "matches": {"source-previous-001": {"source_receipt": SOURCE}}
        })
        (self.source_bundle / "validated.json").write_bytes(self.validated_source)
        self.digests = {
            "manifest_sha256": "b" * 64,
            "request_body_sha256": "c" * 64,
            "response_body_sha256": "d" * 64,
            "validated_projection_sha256": hashlib.sha256(self.validated_source).hexdigest(),
        }
        self.verify_patch = patch.object(
            capture, "verify_private_capture_bundle", return_value=self.digests,
        )
        self.verify_mock = self.verify_patch.start()
        self.addCleanup(self.verify_patch.stop)

    def tearDown(self):
        self.temp.cleanup()

    def clock(self, values=(PREFLIGHT, REQUEST_STARTED, RESPONSE_RECEIVED)):
        iterator = iter(values)
        return lambda: datetime.fromisoformat(next(iterator).replace("Z", "+00:00"))

    def monotonic(self, values=(100, 250)):
        iterator = iter(values)
        return lambda: next(iterator)

    def session(self, payload=None, **kwargs):
        return FakeSession(canonical(payload or quote_payload()), **kwargs)

    def capture(self, *, session=None, clock=None, monotonic=None):
        selected = session or self.session()
        result = capture.capture_strikerapi_target_quote(
            self.source_bundle,
            "source-previous-001",
            api_key=API_KEY,
            private_dir=self.root / "private-quotes",
            session=selected,
            clock=clock or self.clock(),
            monotonic_ns=monotonic or self.monotonic(),
        )
        return result, selected

    def test_valid_capture_verifies_source_before_http_and_keeps_evaluation_closed(self):
        observed = []
        session = self.session(on_post=lambda: observed.append(self.verify_mock.call_count))
        result, _ = self.capture(session=session)
        self.assertGreaterEqual(observed[0], 1)
        self.assertEqual(len(session.calls), 1)
        self.assertEqual(result["quote_snapshot_count"], 1)
        self.assertEqual(result["network_exchange_timestamp_attestation"], "LOCAL_HTTP_CLIENT_CLOCK_UNVERIFIED")
        self.assertFalse(result["quote_receipt_eligible_for_evaluation"])
        self.assertEqual(result["local_monotonic_elapsed_ns"], 150)
        self.assertTrue(session.response.closed)
        bundle = Path(result["private_capture"]["bundle_path"])
        self.assertEqual(
            {p.name for p in bundle.iterdir()},
            {"request.json", "response.bin", "validated.json", "manifest.json"},
        )
        for path in bundle.iterdir():
            self.assertNotIn(API_KEY.encode(), path.read_bytes())

    def test_scheduled_null_result_and_score_placeholders_are_captured_without_projection(self):
        session = self.session(quote_payload())
        result, _ = self.capture(session=session)
        self.assertEqual(result["quote_snapshot_count"], 1)
        self.assertIs(result["target_outcome_fields_used"], False)
        self.assertFalse(any(key in result for key in ("result", "outcome", "home_score", "away_score")))

    def test_outcome_bearing_response_is_rejected_without_persisting_private_bundle(self):
        payload = quote_payload()
        payload["data"]["game"]["result"] = "H"
        session = self.session(payload)
        with self.assertRaisesRegex(
            capture.TargetQuoteCaptureError,
            "forbidden target outcome value",
        ):
            self.capture(session=session)
        private_root = self.root / "private-quotes"
        self.assertTrue(private_root.is_dir())
        self.assertEqual(list(private_root.iterdir()), [])
        self.assertTrue(session.response.closed)

    def test_source_bundle_verification_failure_blocks_before_network(self):
        self.verify_mock.side_effect = RuntimeError("bad source SHA")
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "source bundle verification failed"):
            self.capture(session=session)
        self.assertEqual(session.calls, [])

    def test_source_projection_sha_mismatch_blocks_before_network(self):
        self.verify_mock.return_value = {
            **self.digests, "validated_projection_sha256": "e" * 64,
        }
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "changed after bundle verification"):
            self.capture(session=session)
        self.assertEqual(session.calls, [])

    def test_missing_source_match_blocks_before_network(self):
        raw = canonical({"matches": {}})
        (self.source_bundle / "validated.json").write_bytes(raw)
        self.verify_mock.return_value = {
            **self.digests,
            "validated_projection_sha256": hashlib.sha256(raw).hexdigest(),
        }
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "absent from the verified source bundle"):
            self.capture(session=session)
        self.assertEqual(session.calls, [])

    def test_source_capture_must_precede_request(self):
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "strictly ordered"):
            self.capture(session=session, clock=self.clock((
                PREFLIGHT, "2026-12-23T08:59:30Z", RESPONSE_RECEIVED,
            )))
        self.assertEqual(session.calls, [])

    def test_request_must_start_before_kickoff(self):
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "strictly ordered"):
            self.capture(session=session, clock=self.clock((
                "2026-12-23T11:59:00Z", KICKOFF, RESPONSE_RECEIVED,
            )))
        self.assertEqual(session.calls, [])

    def test_response_must_be_received_before_kickoff(self):
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "response must be received strictly before"):
            self.capture(session=session, clock=self.clock((PREFLIGHT, REQUEST_STARTED, KICKOFF)))
        self.assertEqual(len(session.calls), 1)

    def test_quote_response_game_identity_must_match_source_receipt(self):
        session = self.session(quote_payload(game_id="different-game"))
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "quote response game_id"):
            self.capture(session=session)

    def test_quote_response_team_identity_must_match_source_receipt(self):
        session = self.session(quote_payload(home_id="OTHER-HOME"))
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "home team does not match"):
            self.capture(session=session)

    def test_quote_snapshot_must_be_after_source_capture(self):
        session = self.session(quote_payload(captured_at="2026-12-23T08:59:00Z"))
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "no complete 1X2 quote snapshot"):
            self.capture(session=session)

    def test_quote_snapshot_must_be_before_kickoff(self):
        session = self.session(quote_payload(captured_at=KICKOFF))
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "not strictly before kickoff"):
            self.capture(session=session)

    def test_quote_snapshot_must_not_be_after_response_receipt(self):
        session = self.session(quote_payload(captured_at="2026-12-23T10:02:00Z"))
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "later than the response receipt"):
            self.capture(session=session)

    def test_wrong_prepared_request_is_rejected(self):
        body = canonical(quote_payload())
        class BadSession(FakeSession):
            def post(inner, url, **kwargs):
                inner.calls.append((url, kwargs))
                inner.response = FakeResponse(
                    kwargs["data"], body, {**kwargs["headers"], "x-api-key": "wrong"},
                )
                return inner.response
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "explicit API key"):
            self.capture(session=BadSession(body))

    def test_redirect_is_rejected(self):
        session = self.session(response_kwargs={"history": (object(),)})
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "redirect history"):
            self.capture(session=session)

    def test_missing_response_url_is_rejected(self):
        session = self.session(response_kwargs={"url": None})
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "response URL"):
            self.capture(session=session)
        self.assertTrue(session.response.closed)
        self.assertEqual(list((self.root / "private-quotes").iterdir()), [])

    def test_missing_redirect_history_is_rejected(self):
        session = self.session(response_kwargs={"history": None})
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "redirect history"):
            self.capture(session=session)
        self.assertTrue(session.response.closed)
        self.assertEqual(list((self.root / "private-quotes").iterdir()), [])

    def test_non_sequence_redirect_history_is_rejected(self):
        session = self.session(response_kwargs={"history": {}})
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "redirect history"):
            self.capture(session=session)
        self.assertTrue(session.response.closed)
        self.assertEqual(list((self.root / "private-quotes").iterdir()), [])

    def test_non_json_response_is_rejected(self):
        session = self.session(response_kwargs={"response_headers": {
            "Content-Type": "text/plain", "Content-Length": "2",
        }})
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "Content-Type"):
            self.capture(session=session)

    def test_private_quote_directory_inside_source_bundle_is_rejected_before_network(self):
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "must not be inside"):
            capture.capture_strikerapi_target_quote(
                self.source_bundle, "source-previous-001", api_key=API_KEY,
                private_dir=self.source_bundle / "nested-quotes",
                session=session, clock=self.clock(), monotonic_ns=self.monotonic(),
            )
        self.assertEqual(session.calls, [])

    def test_private_quote_directory_equal_to_source_bundle_is_rejected_before_network(self):
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "must not be inside"):
            capture.capture_strikerapi_target_quote(
                self.source_bundle, "source-previous-001", api_key=API_KEY,
                private_dir=self.source_bundle,
                session=session, clock=self.clock(), monotonic_ns=self.monotonic(),
            )
        self.assertEqual(session.calls, [])

    def test_private_directory_inside_repository_is_rejected_before_network(self):
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "outside the repository"):
            capture.capture_strikerapi_target_quote(
                self.source_bundle, "source-previous-001", api_key=API_KEY,
                private_dir=Path(capture.__file__).resolve().parent / "must-not-create",
                session=session, clock=self.clock(), monotonic_ns=self.monotonic(),
            )
        self.assertEqual(session.calls, [])

    def test_missing_api_key_or_session_blocks_before_network(self):
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "API key"):
            capture.capture_strikerapi_target_quote(
                self.source_bundle, "source-previous-001", api_key="",
                private_dir=self.root / "private-a", session=session,
            )
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "HTTP session"):
            capture.capture_strikerapi_target_quote(
                self.source_bundle, "source-previous-001", api_key=API_KEY,
                private_dir=self.root / "private-b", session=None,
            )
        self.assertEqual(session.calls, [])

    def test_bundle_reverification_detects_response_tampering(self):
        result, _ = self.capture()
        bundle = Path(result["private_capture"]["bundle_path"])
        os.chmod(bundle, 0o700)
        response_path = bundle / "response.bin"
        os.chmod(response_path, 0o600)
        response_path.write_bytes(b'{"tampered":true}')
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "bundle SHA-256 mismatch"):
            capture.verify_private_target_quote_bundle(bundle)

    def test_source_receipt_with_same_home_and_away_team_is_rejected_before_network(self):
        changed = dict(SOURCE)
        changed["target_away_team_id"] = "HOME"
        raw = canonical({"matches": {"source-previous-001": {"source_receipt": changed}}})
        (self.source_bundle / "validated.json").write_bytes(raw)
        self.verify_mock.return_value = {
            **self.digests, "validated_projection_sha256": hashlib.sha256(raw).hexdigest(),
        }
        session = self.session()
        with self.assertRaisesRegex(capture.TargetQuoteCaptureError, "must differ"):
            self.capture(session=session)
        self.assertEqual(session.calls, [])


if __name__ == "__main__":
    unittest.main()
