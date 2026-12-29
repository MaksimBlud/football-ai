from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone

import serie_a_v2_strikerapi_at_time_quote_capture as quote_capture
from serie_a_v2_strikerapi_at_time_quote_capture import (
    QUOTE_API_URL,
    AtTimeQuoteError,
    capture_strikerapi_at_time_market_quote,
    validate_strikerapi_at_time_market_quote,
    verify_private_at_time_quote_bundle,
)
from serie_a_v2_strikerapi_rate_limit import DEFAULT_STRIKERAPI_RATE_LIMITER

DEFAULT_STRIKERAPI_RATE_LIMITER.minimum_interval_seconds = 0.0
from serie_a_v2_strikerapi_credit_plan import bind_at_time_quote_fixture_identity


UTC = timezone.utc
REQUESTED = "2026-12-02T20:00:00Z"
KICKOFF = "2026-12-03T20:00:00Z"
SOURCE_CAPTURED = "2026-12-02T09:00:00Z"
REQUEST_STARTED = "2026-12-02T20:00:05Z"
RESPONSE_RECEIVED = "2026-12-02T20:00:06Z"
SOURCE_ARCHIVE = b"verified source archive bytes"


def canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def base_request() -> dict:
    return {
        "at": REQUESTED,
        "game_id": "740916",
        "league": "seriea",
        "market": "moneyline",
    }


def base_response() -> dict:
    return {
        "data": {
            "game": {
                "game_id": "740916",
                "home": "MNC",
                "away": "ARS",
                "scheduled_start": KICKOFF,
            },
            "market": "moneyline",
            "label": "moneyline (home, draw, away)",
            "requested_time": REQUESTED,
            "books": [
                {
                    "bookmaker": "888sport",
                    "at_time": {
                        "captured_at": "2026-12-02T19:05:28.158Z",
                        "minutes_before_time": 54.5,
                        "line": None,
                        "prices": '{"home":"2.10","draw":"3.40","away":"3.60"}',
                    },
                    "closing": {
                        "captured_at": "2026-12-03T20:05:29.665Z",
                        "minutes_before_start": -5.5,
                        "line": None,
                        "prices": '{"home":"1.80","draw":"3.70","away":"4.80"}',
                    },
                    "line_change": None,
                    "implied_probability_change": {
                        "home": -0.034,
                        "away": 0.011,
                        "draw": 0.024,
                    },
                    "same_capture": False,
                },
                {
                    "bookmaker": "Bet365",
                    "at_time": {
                        "captured_at": "2026-12-02T10:00:49.422Z",
                        "minutes_before_time": 599.2,
                        "line": None,
                        "prices": '{"home":"2.12","draw":"3.35","away":"3.55"}',
                    },
                    "closing": {
                        "captured_at": "2026-12-03T19:05:29.665Z",
                        "minutes_before_start": 54.5,
                        "line": None,
                        "prices": '{"home":"1.82","draw":"3.65","away":"4.70"}',
                    },
                    "line_change": None,
                    "implied_probability_change": {
                        "home": -0.021,
                        "away": 0.009,
                        "draw": 0.012,
                    },
                    "same_capture": False,
                },
            ],
            "count": 10,
            "note": "The closing fields are later than the requested at-time.",
        }
    }


def fixture_identity_binding() -> dict:
    source_fixture = {
        "game_id": "740916",
        "home_team_id": "MNC-ID",
        "away_team_id": "ARS-ID",
        "kickoff_utc": KICKOFF,
    }
    scheduled_fixture = {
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
    return bind_at_time_quote_fixture_identity(source_fixture, scheduled_fixture)


def validate(
    request: dict | None = None,
    response: dict | None = None,
    **overrides,
) -> dict:
    request_body = canonical(request if request is not None else base_request())
    response_body = canonical(response if response is not None else base_response())
    args = {
        "expected_request_sha256": hashlib.sha256(request_body).hexdigest(),
        "expected_response_sha256": hashlib.sha256(response_body).hexdigest(),
        "source_archive_bytes": SOURCE_ARCHIVE,
        "expected_source_archive_sha256": hashlib.sha256(SOURCE_ARCHIVE).hexdigest(),
        "source_archive_captured_at_utc": SOURCE_CAPTURED,
        "request_started_at_utc": REQUEST_STARTED,
        "response_received_at_utc": RESPONSE_RECEIVED,
        "target_kickoff_utc": KICKOFF,
        "expected_game_id": "740916",
        "expected_home_abbrev": "MNC",
        "expected_away_abbrev": "ARS",
        "expected_market": "moneyline",
    }
    args.update(overrides)
    return validate_strikerapi_at_time_market_quote(request_body, response_body, **args)


class AtTimeQuoteValidatorTests(unittest.TestCase):
    def test_valid_projection_uses_only_at_time(self):
        result = validate()
        self.assertEqual(result["mode"], "SOURCE_BEFORE_QUOTE_AT_TIME_ONLY_NO_BET")
        self.assertEqual(len(result["books"]), 2)
        self.assertTrue(result["source_receipt"]["source_before_every_book_capture"])
        self.assertTrue(result["no_bet"])
        self.assertFalse(result["target_outcomes_read"])
        self.assertFalse(result["eligible_for_frozen_prospective_cohort"])

    def test_openapi_object_prices_and_optional_timing_fields_are_preserved_opaquely(self):
        response = base_response()
        first = response["data"]["books"][0]["at_time"]
        first["prices"] = {"home": 2.10, "draw": 3.40, "away": 3.60}
        first["is_pregame"] = True
        first["minutes_before_start"] = 1494.5

        result = validate(response=response)
        book = result["books"][0]

        self.assertEqual(book["prices_payload_type"], "object")
        self.assertEqual(book["prices_raw"], {"home": 2.10, "draw": 3.40, "away": 3.60})
        self.assertTrue(book["provider_is_pregame"])
        self.assertEqual(book["provider_minutes_before_start"], 1494.5)
        self.assertGreater(book["minutes_before_scheduled_start"], 0)
        self.assertFalse(result["eligible_for_frozen_prospective_cohort"])

    def test_openapi_object_prices_reject_non_numeric_values(self):
        response = base_response()
        response["data"]["books"][0]["at_time"]["prices"] = {
            "home": "2.10", "draw": 3.40, "away": 3.60,
        }
        with self.assertRaisesRegex(AtTimeQuoteError, "finite number"):
            validate(response=response)

    def test_openapi_object_prices_reject_boolean_values(self):
        # bool is a subclass of int in Python, but it is not a valid odds value.
        response = base_response()
        response["data"]["books"][0]["at_time"]["prices"] = {
            "home": True, "draw": 3.40, "away": 3.60,
        }
        with self.assertRaisesRegex(AtTimeQuoteError, "finite number"):
            validate(response=response)

    def test_false_provider_pregame_flag_is_rejected(self):
        response = base_response()
        response["data"]["books"][0]["at_time"]["is_pregame"] = False
        with self.assertRaisesRegex(AtTimeQuoteError, "not pre-game by provider status"):
            validate(response=response)

    def test_nonpositive_provider_minutes_before_start_is_rejected(self):
        response = base_response()
        response["data"]["books"][0]["at_time"]["minutes_before_start"] = 0
        with self.assertRaisesRegex(AtTimeQuoteError, "provider-adjusted start"):
            validate(response=response)

    def test_provider_pregame_true_does_not_override_post_schedule_capture(self):
        response = base_response()
        at_time = response["data"]["books"][0]["at_time"]
        at_time["captured_at"] = "2026-12-03T20:01:00Z"
        at_time["minutes_before_time"] = -1441.0
        at_time["is_pregame"] = True
        at_time["minutes_before_start"] = 1.0
        with self.assertRaisesRegex(AtTimeQuoteError, "not pre-kickoff"):
            validate(response=response)

    def test_closing_and_future_derived_fields_are_not_projected(self):
        result = validate()
        encoded = json.dumps(result, sort_keys=True)
        for forbidden in ("closing", "line_change", "implied_probability_change", "same_capture"):
            self.assertNotIn(f'\"{forbidden}\":', encoded)
        self.assertTrue(result["closing_data_discarded"])
        self.assertTrue(result["closing_derived_fields_discarded"])

    def test_fixture_identity_binding_is_revalidated_in_quote_projection(self):
        binding = fixture_identity_binding()
        result = validate(fixture_identity_binding=binding)
        self.assertEqual(result["fixture_identity_binding"], binding)
        self.assertEqual(
            result["fixture_identity_binding"]["fixture_identity_source"],
            "OUTCOME_BLIND_LIST_GAMES_PROJECTION",
        )
        self.assertFalse(result["fixture_identity_binding"]["quote_receipt_eligible_for_evaluation"])

    def test_fixture_identity_payload_sha_mismatch_is_rejected(self):
        binding = fixture_identity_binding()
        binding["fixture_identity_payload"]["home_team_id"] = "TAMPERED"
        with self.assertRaisesRegex(AtTimeQuoteError, "fixture identity payload SHA-256 mismatch"):
            validate(fixture_identity_binding=binding)

    def test_fixture_identity_abbreviation_mismatch_is_rejected(self):
        binding = fixture_identity_binding()
        binding["expected_home_abbrev"] = "CHE"
        with self.assertRaisesRegex(AtTimeQuoteError, "home abbreviation differs"):
            validate(fixture_identity_binding=binding)

    def test_source_capture_must_precede_every_book_capture(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "does not postdate"):
            validate(source_archive_captured_at_utc="2026-12-02T15:00:00Z")

    def test_source_archive_at_exact_24h_boundary_is_accepted(self):
        result = validate(source_archive_captured_at_utc="2026-12-01T20:00:00Z")
        self.assertEqual(
            result["source_receipt"]["source_archive_captured_at_utc"],
            "2026-12-01T20:00:00+00:00",
        )

    def test_source_archive_older_than_24h_is_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "24-hour freshness limit"):
            validate(source_archive_captured_at_utc="2026-12-01T19:59:59Z")

    def test_at_time_capture_after_requested_time_is_rejected(self):
        response = base_response()
        response["data"]["books"][0]["at_time"]["captured_at"] = "2026-12-02T20:01:00Z"
        response["data"]["books"][0]["at_time"]["minutes_before_time"] = -1.0
        with self.assertRaisesRegex(AtTimeQuoteError, "after the requested time"):
            validate(response=response)

    def test_at_time_capture_after_kickoff_is_rejected(self):
        response = base_response()
        response["data"]["books"][0]["at_time"]["captured_at"] = "2026-12-03T20:01:00Z"
        response["data"]["books"][0]["at_time"]["minutes_before_time"] = -1441.0
        with self.assertRaises(AtTimeQuoteError):
            validate(response=response)

    def test_at_time_capture_exactly_at_scheduled_kickoff_is_rejected(self):
        response = base_response()
        at_time = response["data"]["books"][0]["at_time"]
        at_time["captured_at"] = KICKOFF
        at_time["minutes_before_time"] = -1440.0
        at_time["is_pregame"] = True
        with self.assertRaisesRegex(AtTimeQuoteError, "not pre-kickoff"):
            validate(response=response)

    def test_missing_at_time_capture_is_rejected(self):
        response = base_response()
        del response["data"]["books"][0]["at_time"]["captured_at"]
        with self.assertRaises(AtTimeQuoteError):
            validate(response=response)

    def test_wrong_game_id_is_rejected(self):
        response = base_response()
        response["data"]["game"]["game_id"] = "999999"
        with self.assertRaisesRegex(AtTimeQuoteError, "game_id"):
            validate(response=response)

    def test_wrong_home_team_is_rejected(self):
        response = base_response()
        response["data"]["game"]["home"] = "CHE"
        with self.assertRaisesRegex(AtTimeQuoteError, "home team"):
            validate(response=response)

    def test_wrong_away_team_is_rejected(self):
        response = base_response()
        response["data"]["game"]["away"] = "CHE"
        with self.assertRaisesRegex(AtTimeQuoteError, "away team"):
            validate(response=response)

    def test_identical_expected_home_and_away_are_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "must differ"):
            validate(expected_away_abbrev="MNC")

    def test_wrong_market_is_rejected(self):
        response = base_response()
        response["data"]["market"] = "spread"
        with self.assertRaisesRegex(AtTimeQuoteError, "market"):
            validate(response=response)

    def test_wrong_market_label_is_rejected(self):
        response = base_response()
        response["data"]["label"] = "spread"
        with self.assertRaisesRegex(AtTimeQuoteError, "label"):
            validate(response=response)

    def test_wrong_requested_time_is_rejected(self):
        response = base_response()
        response["data"]["requested_time"] = "2026-12-02T19:59:00Z"
        with self.assertRaisesRegex(AtTimeQuoteError, "requested_time"):
            validate(response=response)

    def test_wrong_scheduled_start_is_rejected(self):
        response = base_response()
        response["data"]["game"]["scheduled_start"] = "2026-12-03T19:00:00Z"
        with self.assertRaisesRegex(AtTimeQuoteError, "scheduled_start"):
            validate(response=response)

    def test_duplicate_bookmaker_is_rejected(self):
        response = base_response()
        response["data"]["books"][1]["bookmaker"] = "888SPORT"
        with self.assertRaisesRegex(AtTimeQuoteError, "duplicate"):
            validate(response=response)

    def test_missing_prices_are_rejected(self):
        response = base_response()
        del response["data"]["books"][0]["at_time"]["prices"]
        with self.assertRaises(AtTimeQuoteError):
            validate(response=response)

    def test_minutes_before_time_must_match_capture_timestamp(self):
        response = base_response()
        response["data"]["books"][0]["at_time"]["minutes_before_time"] = 60.0
        with self.assertRaisesRegex(AtTimeQuoteError, "inconsistent"):
            validate(response=response)

    def test_moneyline_line_must_be_null(self):
        response = base_response()
        response["data"]["books"][0]["at_time"]["line"] = 1.5
        with self.assertRaisesRegex(AtTimeQuoteError, "line must be null"):
            validate(response=response)

    def test_outcome_bearing_game_field_is_rejected(self):
        response = base_response()
        response["data"]["game"]["home_score"] = 2
        with self.assertRaisesRegex(AtTimeQuoteError, "unexpected fields"):
            validate(response=response)

    def test_outcome_bearing_top_level_field_is_rejected(self):
        response = base_response()
        response["data"]["final_result"] = "H"
        with self.assertRaisesRegex(AtTimeQuoteError, "outcome-bearing"):
            validate(response=response)

    def test_request_sha_mismatch_is_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "request body SHA"):
            validate(expected_request_sha256="0" * 64)

    def test_response_sha_mismatch_is_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "response body SHA"):
            validate(expected_response_sha256="0" * 64)

    def test_source_archive_sha_mismatch_is_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "source archive SHA"):
            validate(expected_source_archive_sha256="0" * 64)

    def test_noncanonical_request_bytes_are_rejected(self):
        request_body = json.dumps(base_request(), indent=2).encode("utf-8")
        response_body = canonical(base_response())
        with self.assertRaisesRegex(AtTimeQuoteError, "canonical JSON"):
            validate_strikerapi_at_time_market_quote(
                request_body,
                response_body,
                expected_request_sha256=hashlib.sha256(request_body).hexdigest(),
                expected_response_sha256=hashlib.sha256(response_body).hexdigest(),
                source_archive_bytes=SOURCE_ARCHIVE,
                expected_source_archive_sha256=hashlib.sha256(SOURCE_ARCHIVE).hexdigest(),
                source_archive_captured_at_utc=SOURCE_CAPTURED,
                request_started_at_utc=REQUEST_STARTED,
                response_received_at_utc=RESPONSE_RECEIVED,
                target_kickoff_utc=KICKOFF,
                expected_game_id="740916",
                expected_home_abbrev="MNC",
                expected_away_abbrev="ARS",
            )

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "timezone"):
            validate(source_archive_captured_at_utc="2026-12-02T19:00:00")

    def test_response_received_after_kickoff_is_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "before target kickoff"):
            validate(response_received_at_utc="2026-12-03T20:00:01Z")

    def test_request_started_before_requested_time_is_rejected(self):
        with self.assertRaisesRegex(AtTimeQuoteError, "cannot start before"):
            validate(request_started_at_utc="2026-12-02T19:59:59Z")

    def test_empty_books_are_rejected(self):
        response = base_response()
        response["data"]["books"] = []
        with self.assertRaisesRegex(AtTimeQuoteError, "at least one"):
            validate(response=response)

    def test_non_serie_a_request_is_rejected(self):
        request = base_request()
        request["league"] = "epl"
        with self.assertRaisesRegex(AtTimeQuoteError, "Serie A"):
            validate(request=request)


class FakeRaw:
    def __init__(self, body: bytes):
        self.stream = io.BytesIO(body)

    def read(self, size: int = -1) -> bytes:
        return self.stream.read(size)


class FakePreparedRequest:
    def __init__(self, body: bytes, api_key: str, url: str = QUOTE_API_URL):
        self.method = "POST"
        self.url = url
        self.body = body
        self.headers = {
            "x-api-key": api_key,
            "content-type": "application/json",
            "accept": "application/json",
            "accept-encoding": "identity",
        }


class FakeResponse:
    def __init__(self, body: bytes, request: FakePreparedRequest, *, content_length=None):
        self.status_code = 200
        self.history = []
        self.url = QUOTE_API_URL
        self.headers = {
            "Content-Type": "application/json",
            "Content-Encoding": "identity",
            "Content-Length": str(len(body) if content_length is None else content_length),
        }
        self.raw = FakeRaw(body)
        self.request = request
        self.closed = False

    def close(self):
        self.closed = True


class FakeSession:
    def __init__(self, response_body: bytes, *, bad_url: bool = False, bad_length=None):
        self.response_body = response_body
        self.bad_url = bad_url
        self.bad_length = bad_length
        self.calls = []
        self.response = None

    def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        prepared = FakePreparedRequest(
            kwargs["data"],
            kwargs["headers"]["x-api-key"],
            url="https://example.invalid/redirect" if self.bad_url else url,
        )
        self.response = FakeResponse(
            self.response_body, prepared, content_length=self.bad_length
        )
        return self.response


class PrivateAtTimeCaptureTests(unittest.TestCase):
    def setUp(self):
        self.rights_gate_patch = patch.object(
            quote_capture,
            "require_strikerapi_quote_capture_authorized",
            return_value={"test_only_authorized": True},
        )
        self.rights_gate_patch.start()
        self.addCleanup(self.rights_gate_patch.stop)
        self.temp = tempfile.TemporaryDirectory()
        self.private_dir = Path(self.temp.name) / "private"
        self.response_body = canonical(base_response())

    def tearDown(self):
        if self.private_dir.exists():
            for child in self.private_dir.iterdir():
                if child.is_dir() and not child.is_symlink():
                    for member in child.iterdir():
                        if not member.is_symlink():
                            os.chmod(member, 0o600)
                    os.chmod(child, 0o700)
                    shutil.rmtree(child)
            os.chmod(self.private_dir, 0o700)
        self.temp.cleanup()

    def clock(self, request_started=None):
        first = datetime(2026, 12, 2, 20, 0, 5, tzinfo=UTC)
        second = first if request_started is None else request_started
        received = datetime(2026, 12, 2, 20, 0, 6, tzinfo=UTC)
        values = iter([first, second, received])
        return lambda: next(values)

    def capture(self, session=None, source_captured=SOURCE_CAPTURED, rate_limiter=None, clock=None):
        session = session or FakeSession(self.response_body)
        return capture_strikerapi_at_time_market_quote(
            "740916",
            at_utc=REQUESTED,
            target_kickoff_utc=KICKOFF,
            expected_home_abbrev="MNC",
            expected_away_abbrev="ARS",
            fixture_identity_binding=fixture_identity_binding(),
            source_archive_bytes=SOURCE_ARCHIVE,
            expected_source_archive_sha256=hashlib.sha256(SOURCE_ARCHIVE).hexdigest(),
            source_archive_captured_at_utc=source_captured,
            api_key="test-key-never-persist",
            private_dir=self.private_dir,
            session=session,
            clock=self.clock() if clock is None else clock,
            rate_limiter=DEFAULT_STRIKERAPI_RATE_LIMITER if rate_limiter is None else rate_limiter,
        ), session

    def test_rate_limiter_runs_before_quote_http_request(self):
        order = []

        class RecordingLimiter:
            def wait(self):
                order.append("wait")

        session = FakeSession(self.response_body)
        original_post = session.post

        def ordered_post(url, **kwargs):
            order.append("post")
            return original_post(url, **kwargs)

        session.post = ordered_post
        self.capture(session=session, rate_limiter=RecordingLimiter())
        self.assertEqual(order, ["wait", "post"])

    def test_request_that_reaches_kickoff_after_bundle_setup_fails_before_network(self):
        session = FakeSession(self.response_body)
        with self.assertRaisesRegex(AtTimeQuoteError, "before kickoff"):
            self.capture(
                session=session,
                clock=self.clock(request_started=datetime.fromisoformat(KICKOFF.replace("Z", "+00:00"))),
            )
        self.assertEqual(session.calls, [])
        self.assertEqual(list(self.private_dir.iterdir()), [])

    def test_capture_writes_owner_only_bundle_and_revalidates(self):
        result, session = self.capture()
        bundle = Path(result["private_capture"]["bundle_path"])
        self.assertTrue(bundle.is_dir())
        self.assertEqual(stat.S_IMODE(bundle.stat().st_mode), 0o500)
        self.assertEqual(
            {p.name for p in bundle.iterdir()},
            {"request.json", "response.bin", "source_archive.zip", "validated.json", "manifest.json"},
        )
        self.assertEqual((bundle / "response.bin").read_bytes(), self.response_body)
        self.assertEqual((bundle / "source_archive.zip").read_bytes(), SOURCE_ARCHIVE)
        self.assertNotIn(b"test-key-never-persist", (bundle / "manifest.json").read_bytes())
        projection = json.loads((bundle / "validated.json").read_text("utf-8"))
        projection_json = json.dumps(projection, sort_keys=True)
        self.assertNotIn('\"closing\":', projection_json)
        self.assertNotIn('1.80', projection_json)
        self.assertTrue(projection["source_receipt"]["source_before_every_book_capture"])
        self.assertEqual(
            projection["fixture_identity"],
            {"home_abbrev": "MNC", "away_abbrev": "ARS"},
        )
        self.assertEqual(projection["fixture_identity_binding"], fixture_identity_binding())
        manifest = json.loads((bundle / "manifest.json").read_text("utf-8"))
        self.assertEqual(manifest["fixture_identity_binding"], fixture_identity_binding())
        self.assertTrue(session.response.closed)
        self.assertFalse(session.calls[0][1]["allow_redirects"])
        self.assertTrue(session.calls[0][1]["stream"])
        digests = verify_private_at_time_quote_bundle(bundle)
        self.assertEqual(digests["source_archive_sha256"], result["private_capture"]["source_archive_sha256"])
        self.assertEqual(digests["response_body_sha256"], result["private_capture"]["response_body_sha256"])

    def test_stale_source_archive_is_rejected_before_network(self):
        session = FakeSession(self.response_body)
        with self.assertRaisesRegex(AtTimeQuoteError, "24-hour freshness limit"):
            self.capture(session, source_captured="2026-12-01T19:59:59Z")
        self.assertEqual(session.calls, [])
        self.assertFalse(self.private_dir.exists())

    def test_wrong_prepared_url_is_rejected_and_bundle_removed(self):
        session = FakeSession(self.response_body, bad_url=True)
        with self.assertRaisesRegex(AtTimeQuoteError, "prepared HTTP"):
            self.capture(session)
        self.assertEqual(list(self.private_dir.iterdir()), [])

    def test_content_length_mismatch_is_rejected_and_bundle_removed(self):
        session = FakeSession(self.response_body, bad_length=len(self.response_body) - 1)
        with self.assertRaisesRegex(AtTimeQuoteError, "Content-Length"):
            self.capture(session)
        self.assertEqual(list(self.private_dir.iterdir()), [])

    def test_source_captured_after_first_book_quote_is_rejected(self):
        session = FakeSession(self.response_body)
        with self.assertRaisesRegex(AtTimeQuoteError, "strictly precede kickoff"):
            capture_strikerapi_at_time_market_quote(
                "740916",
                at_utc=REQUESTED,
                target_kickoff_utc=KICKOFF,
                expected_home_abbrev="MNC",
                expected_away_abbrev="ARS",
                source_archive_bytes=SOURCE_ARCHIVE,
                expected_source_archive_sha256=hashlib.sha256(SOURCE_ARCHIVE).hexdigest(),
                source_archive_captured_at_utc="2026-12-02T20:00:01Z",
                api_key="test-key",
                private_dir=self.private_dir,
                session=session,
                clock=self.clock(),
            )
        self.assertEqual(session.calls, [])

    def test_wrong_source_sha_is_rejected_before_network(self):
        session = FakeSession(self.response_body)
        with self.assertRaisesRegex(AtTimeQuoteError, "source archive SHA-256 mismatch before quote request"):
            capture_strikerapi_at_time_market_quote(
                "740916",
                at_utc=REQUESTED,
                target_kickoff_utc=KICKOFF,
                expected_home_abbrev="MNC",
                expected_away_abbrev="ARS",
                source_archive_bytes=SOURCE_ARCHIVE,
                expected_source_archive_sha256="0" * 64,
                source_archive_captured_at_utc=SOURCE_CAPTURED,
                api_key="test-key",
                private_dir=self.private_dir,
                session=session,
                clock=self.clock(),
            )
        self.assertEqual(session.calls, [])

    def test_missing_api_key_is_rejected_before_network(self):
        session = FakeSession(self.response_body)
        with self.assertRaisesRegex(AtTimeQuoteError, "API key"):
            capture_strikerapi_at_time_market_quote(
                "740916",
                at_utc=REQUESTED,
                target_kickoff_utc=KICKOFF,
                expected_home_abbrev="MNC",
                expected_away_abbrev="ARS",
                source_archive_bytes=SOURCE_ARCHIVE,
                expected_source_archive_sha256=hashlib.sha256(SOURCE_ARCHIVE).hexdigest(),
                source_archive_captured_at_utc=SOURCE_CAPTURED,
                api_key="",
                private_dir=self.private_dir,
                session=session,
                clock=self.clock(),
            )
        self.assertEqual(session.calls, [])


if __name__ == "__main__":
    unittest.main()
