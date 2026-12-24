from __future__ import annotations

import hashlib
import json
import unittest

from serie_a_v2_strikerapi_quote_receipt import (
    API_PATH,
    StrikerApiQuoteReceiptError,
    validate_strikerapi_target_quote_receipt,
)

SOURCE_CAPTURE = "2026-12-23T09:00:00Z"
PROVIDER_UPDATED = "2026-12-23T08:55:00Z"
REQUEST_STARTED = "2026-12-23T09:02:00Z"
RESPONSE_RECEIVED = "2026-12-23T09:03:00Z"
KICKOFF = "2026-12-23T12:00:00Z"
TARGET = {
    "game_id": "target-001",
    "home_team_id": "HOME",
    "away_team_id": "AWAY",
    "kickoff_utc": KICKOFF,
}
SOURCE = {
    "raw_response_sha256": "a" * 64,
    "captured_at_utc": SOURCE_CAPTURE,
    "provider_updated_at_utc": PROVIDER_UPDATED,
    "target_kickoff_utc": KICKOFF,
    "request_league": "seriea",
    "target_game_id": "target-001",
    "target_home_team_id": "HOME",
    "target_away_team_id": "AWAY",
    # This legacy timestamp is intentionally not used as quote evidence.
    "quote_time_utc": "2026-12-23T11:30:00Z",
    "source_before_quote": True,
}


def canonical(value: object, *, allow_nan: bool = False) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=allow_nan,
    ).encode("utf-8")


def request_body() -> bytes:
    return canonical({"game_id": "target-001", "league": "seriea"})


def response_payload() -> dict:
    return {
        "data": {
            "game": {
                "game_id": "target-001",
                "starts_at": KICKOFF,
                "status": "scheduled",
                "home": {"team_id": "HOME", "score": None},
                "away": {"team_id": "AWAY", "score": None},
                "result": None,
            },
            "movement": {
                "Book A": [
                    {
                        "captured_at": "2026-12-23T08:59:00Z",
                        "home_ml": 100,
                        "draw_ml": 250,
                        "away_ml": 300,
                    },
                    {
                        "captured_at": "2026-12-23T09:01:00Z",
                        "home_ml": 105,
                        "draw_ml": 245,
                        "away_ml": 295,
                    },
                    {
                        "captured_at": "2026-12-23T09:02:00Z",
                        "home_ml": 110,
                        "draw_ml": 240,
                        "away_ml": 290,
                    },
                    {
                        "captured_at": "2026-12-23T09:02:30Z",
                        "home_ml": 108,
                        "draw_ml": None,
                        "away_ml": 292,
                    },
                ],
                "Book B": [
                    {
                        "captured_at": "2026-12-23T09:01:30Z",
                        "home_ml": -105,
                        "draw_ml": 235,
                        "away_ml": 280,
                    }
                ],
            },
        }
    }


def raw_response(payload: dict | None = None, *, allow_nan: bool = False) -> bytes:
    return canonical(response_payload() if payload is None else payload, allow_nan=allow_nan)


def validate(
    *,
    request: bytes | None = None,
    response: bytes | None = None,
    source: dict | None = None,
    target: dict | None = None,
    method: str = "POST",
    path: str = API_PATH,
    request_started: str = REQUEST_STARTED,
    response_received: str = RESPONSE_RECEIVED,
    expected_request_sha256: str | None = None,
    expected_response_sha256: str | None = None,
):
    req = request_body() if request is None else request
    res = raw_response() if response is None else response
    return validate_strikerapi_target_quote_receipt(
        req,
        res,
        expected_request_sha256=(
            hashlib.sha256(req).hexdigest()
            if expected_request_sha256 is None else expected_request_sha256
        ),
        expected_response_sha256=(
            hashlib.sha256(res).hexdigest()
            if expected_response_sha256 is None else expected_response_sha256
        ),
        source_receipt=SOURCE if source is None else source,
        target_fixture=TARGET if target is None else target,
        request_method=method,
        request_path=path,
        request_started_at_utc=request_started,
        response_received_at_utc=response_received,
    )


class StrikerApiTargetQuoteReceiptTests(unittest.TestCase):
    def test_uses_actual_snapshot_times_and_excludes_quotes_before_source(self):
        receipt = validate()
        self.assertTrue(receipt["source_before_all_admitted_quotes"])
        self.assertTrue(receipt["all_admitted_quotes_strictly_pre_kickoff"])
        self.assertEqual(receipt["source_captured_at_utc"], "2026-12-23T09:00:00+00:00")
        self.assertEqual(receipt["pre_source_snapshot_count"], 1)
        self.assertEqual(receipt["incomplete_1x2_snapshot_count"], 1)
        self.assertEqual(receipt["quote_snapshot_count"], 3)
        self.assertEqual(receipt["bookmaker_count"], 2)
        self.assertEqual(
            receipt["earliest_quote_captured_at_utc"],
            "2026-12-23T09:01:00+00:00",
        )
        self.assertEqual(
            receipt["latest_quote_captured_at_utc"],
            "2026-12-23T09:02:00+00:00",
        )
        self.assertEqual(receipt["market"], "1X2")
        self.assertFalse(any(key in receipt for key in ("result", "outcome", "home_score", "away_score")))
        self.assertIs(receipt["target_outcome_fields_used"], False)
        self.assertEqual(receipt["network_exchange_timestamp_attestation"], "CALLER_SUPPLIED_UNVERIFIED")
        self.assertIs(receipt["source_bundle_verification_required"], True)
        self.assertIs(receipt["quote_receipt_eligible_for_evaluation"], False)
        self.assertEqual(len(receipt["quote_receipt_sha256"]), 64)

    def test_documented_scheduled_null_result_and_score_placeholders_are_safe(self):
        payload = response_payload()
        self.assertIsNone(payload["data"]["game"]["result"])
        self.assertIsNone(payload["data"]["game"]["home"]["score"])
        self.assertIsNone(payload["data"]["game"]["away"]["score"])
        receipt = validate(response=raw_response(payload))
        self.assertIs(receipt["target_outcome_fields_used"], False)
        self.assertFalse(any(key in receipt for key in ("result", "outcome", "home_score", "away_score")))

    def test_rejects_target_outcome_fields_anywhere_in_response(self):
        mutations = (
            ("game.result", lambda payload: payload["data"]["game"].update({"result": "H"})),
            ("game.home.score", lambda payload: payload["data"]["game"]["home"].update({"score": 4})),
            ("game.away.score", lambda payload: payload["data"]["game"]["away"].update({"score": 0})),
            ("game.home_score", lambda payload: payload["data"]["game"].update({"home_score": 4})),
            ("data.outcome", lambda payload: payload["data"].update({"outcome": {"result": "H"}})),
            ("movement.home_goals", lambda payload: payload["data"]["movement"]["Book A"][0].update({"home_goals": 2})),
            ("game.final_score", lambda payload: payload["data"]["game"].update({"final_score": "4-0"})),
            ("game.score", lambda payload: payload["data"]["game"].update({"score": 0})),
        )
        for field, mutate in mutations:
            with self.subTest(field=field):
                payload = response_payload()
                mutate(payload)
                with self.assertRaisesRegex(
                    StrikerApiQuoteReceiptError,
                    "forbidden target outcome value",
                ):
                    validate(response=raw_response(payload))

    def test_legacy_caller_supplied_quote_time_is_not_used_as_evidence(self):
        # The supplied quote_time is 11:30, but the actual captured snapshot at
        # 09:01 is accepted because it is after source capture at 09:00.
        receipt = validate()
        self.assertEqual(
            receipt["earliest_quote_captured_at_utc"],
            "2026-12-23T09:01:00+00:00",
        )

    def test_rejects_request_sha_mismatch(self):
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "request body SHA-256 mismatch"):
            validate(expected_request_sha256="0" * 64)

    def test_rejects_response_sha_mismatch(self):
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "response body SHA-256 mismatch"):
            validate(expected_response_sha256="0" * 64)

    def test_rejects_wrong_method_or_path(self):
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "POST /v1/get_line_movement"):
            validate(method="GET")
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "POST /v1/get_line_movement"):
            validate(path="/v1/get_odds")

    def test_rejects_extra_request_fields_and_wrong_target(self):
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "exactly game_id and league"):
            validate(request=canonical({"game_id": "target-001", "league": "seriea", "provider": "book"}))
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "request game_id"):
            validate(request=canonical({"game_id": "other", "league": "seriea"}))

    def test_rejects_wrong_league(self):
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "explicitly set to seriea"):
            validate(request=canonical({"game_id": "target-001", "league": "soccer"}))

    def test_rejects_invalid_source_receipt(self):
        bad = dict(SOURCE)
        bad["raw_response_sha256"] = "bad"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "source_receipt.raw_response_sha256"):
            validate(source=bad)
        bad = dict(SOURCE)
        bad["provider_updated_at_utc"] = "2026-12-23T09:01:00Z"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "provider update"):
            validate(source=bad)

    def test_rejects_source_receipt_for_different_kickoff(self):
        bad = dict(SOURCE)
        bad["target_kickoff_utc"] = "2026-12-23T13:00:00Z"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "different target kickoff"):
            validate(source=bad)

    def test_rejects_source_receipt_bound_to_different_target_identity(self):
        bad = dict(SOURCE)
        bad["target_game_id"] = "other-game"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "different target game"):
            validate(source=bad)
        bad = dict(SOURCE)
        bad["target_home_team_id"] = "OTHER_HOME"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "different target home team"):
            validate(source=bad)
        bad = dict(SOURCE)
        bad["target_away_team_id"] = "OTHER_AWAY"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "different target away team"):
            validate(source=bad)

    def test_rejects_request_started_before_source_capture(self):
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "request must start strictly after source"):
            validate(request_started="2026-12-23T08:59:59Z")

    def test_rejects_response_received_at_or_after_kickoff_before_parsing(self):
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "response must be received strictly before"):
            validate(response=b"not-json", response_received=KICKOFF)

    def test_rejects_non_scheduled_target_without_using_result_fields(self):
        payload = response_payload()
        payload["data"]["game"]["status"] = "final"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "must still be scheduled"):
            validate(response=raw_response(payload))

    def test_rejects_wrong_target_identity(self):
        payload = response_payload()
        payload["data"]["game"]["home"]["team_id"] = "OTHER"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "home team"):
            validate(response=raw_response(payload))
        payload = response_payload()
        payload["data"]["game"]["starts_at"] = "2026-12-23T12:01:00Z"
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "kickoff"):
            validate(response=raw_response(payload))

    def test_rejects_snapshot_at_or_after_kickoff(self):
        payload = response_payload()
        payload["data"]["movement"]["Book A"].append({
            "captured_at": KICKOFF,
            "home_ml": 100,
            "draw_ml": 250,
            "away_ml": 300,
        })
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "not strictly before kickoff"):
            validate(response=raw_response(payload))

    def test_rejects_snapshot_later_than_response_receipt(self):
        payload = response_payload()
        payload["data"]["movement"]["Book A"].append({
            "captured_at": "2026-12-23T09:04:00Z",
            "home_ml": 100,
            "draw_ml": 250,
            "away_ml": 300,
        })
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "later than the response receipt"):
            validate(response=raw_response(payload))

    def test_rejects_only_pre_source_snapshots(self):
        payload = response_payload()
        payload["data"]["movement"] = {
            "Book A": [{
                "captured_at": "2026-12-23T08:59:00Z",
                "home_ml": 100,
                "draw_ml": 250,
                "away_ml": 300,
            }]
        }
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "no complete 1X2 quote snapshot"):
            validate(response=raw_response(payload))

    def test_rejects_missing_capture_timestamp(self):
        payload = response_payload()
        payload["data"]["movement"]["Book A"][1].pop("captured_at")
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "captured_at"):
            validate(response=raw_response(payload))

    def test_rejects_incomplete_1x2_only_response(self):
        payload = response_payload()
        payload["data"]["movement"] = {
            "Book A": [{
                "captured_at": "2026-12-23T09:01:00Z",
                "home_ml": 100,
                "draw_ml": None,
                "away_ml": 300,
            }]
        }
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "no complete 1X2 quote snapshot"):
            validate(response=raw_response(payload))

    def test_rejects_zero_or_sub_100_american_moneyline_prices(self):
        for invalid in (0, 99.5, -99.5):
            payload = response_payload()
            payload["data"]["movement"]["Book A"][1]["home_ml"] = invalid
            with self.assertRaisesRegex(
                StrikerApiQuoteReceiptError,
                "absolute value at least 100",
            ):
                validate(response=raw_response(payload))

    def test_rejects_non_standard_json_constants(self):
        raw = raw_response().replace(b'"home_ml":105', b'"home_ml":NaN', 1)
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "non-standard JSON constant: NaN"):
            validate(response=raw)

    def test_rejects_overflowing_float_in_ignored_quote_field(self):
        raw = raw_response().replace(
            b'"home_ml":105',
            b'"home_ml":105,"home_handicap":1e10000',
            1,
        )
        with self.assertRaisesRegex(
            StrikerApiQuoteReceiptError,
            "non-finite numeric value",
        ):
            validate(response=raw)

    def test_rejects_overflowing_float_in_request_body(self):
        raw = request_body().replace(
            b'"league":"seriea"',
            b'"league":"seriea","unused":1e10000',
            1,
        )
        with self.assertRaisesRegex(
            StrikerApiQuoteReceiptError,
            "non-finite numeric value",
        ):
            validate(request=raw)

    def test_accepts_finite_ignored_quote_float(self):
        raw = raw_response().replace(
            b'"home_ml":105',
            b'"home_ml":105,"home_handicap":-0.5',
            1,
        )
        receipt = validate(response=raw)
        self.assertTrue(receipt["source_before_all_admitted_quotes"])

    def test_rejects_duplicate_json_object_keys(self):
        raw = raw_response().replace(
            b'"status":"scheduled"',
            b'"status":"scheduled","status":"scheduled"',
            1,
        )
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "duplicate JSON key: status"):
            validate(response=raw)

    def test_rejects_duplicate_bookmaker_capture_timestamps(self):
        payload = response_payload()
        duplicate = dict(payload["data"]["movement"]["Book A"][1])
        duplicate["home_ml"] = 115
        payload["data"]["movement"]["Book A"].append(duplicate)
        with self.assertRaisesRegex(
            StrikerApiQuoteReceiptError,
            "duplicate bookmaker/captured_at snapshots",
        ):
            validate(response=raw_response(payload))


    def test_optional_provider_minutes_metadata_is_preserved_and_counted(self):
        payload = response_payload()
        payload["data"]["movement"]["Book A"][1]["minutes_before_scheduled_start"] = 179.0
        payload["data"]["movement"]["Book A"][1]["is_pregame"] = True
        receipt = validate(response=raw_response(payload))
        self.assertEqual(receipt["provider_minutes_before_scheduled_start_checked_count"], 1)
        self.assertEqual(receipt["provider_minutes_before_scheduled_start_missing_count"], 4)
        self.assertEqual(receipt["provider_is_pregame_checked_count"], 1)
        self.assertEqual(receipt["provider_is_pregame_missing_count"], 4)
        admitted = next(
            row for row in receipt["snapshots"]
            if row["captured_at_utc"] == "2026-12-23T09:01:00+00:00"
        )
        self.assertEqual(admitted["minutes_before_scheduled_start"], 179.0)
        self.assertIs(admitted["is_pregame"], True)
        self.assertIn("minutes_before_scheduled_start_must_be_positive_when_present", receipt["strict_pregame_time_basis"])

    def test_missing_optional_provider_minutes_field_uses_strict_timestamp_cut(self):
        receipt = validate()
        self.assertEqual(receipt["provider_minutes_before_scheduled_start_checked_count"], 0)
        self.assertEqual(receipt["provider_minutes_before_scheduled_start_missing_count"], 5)
        self.assertTrue(receipt["all_admitted_quotes_strictly_pre_kickoff"])

    def test_rejects_non_positive_or_unknown_provider_minutes_when_field_is_present(self):
        for invalid in (0, -0.1, None, "179", True):
            with self.subTest(invalid=invalid):
                payload = response_payload()
                payload["data"]["movement"]["Book A"][1]["minutes_before_scheduled_start"] = invalid
                with self.assertRaisesRegex(
                    StrikerApiQuoteReceiptError,
                    "minutes_before_scheduled_start must be finite and strictly positive",
                ):
                    validate(response=raw_response(payload))

    def test_is_pregame_is_not_accepted_as_a_substitute_for_strict_scheduled_cut(self):
        payload = response_payload()
        payload["data"]["movement"]["Book A"][1]["is_pregame"] = True
        payload["data"]["movement"]["Book A"][1]["captured_at"] = KICKOFF
        with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "not strictly before kickoff"):
            validate(response=raw_response(payload))

    def test_false_or_non_boolean_is_pregame_flag_is_rejected(self):
        for invalid in (False, None, "true", 1):
            with self.subTest(invalid=invalid):
                payload = response_payload()
                payload["data"]["movement"]["Book A"][1]["is_pregame"] = invalid
                with self.assertRaisesRegex(StrikerApiQuoteReceiptError, "is_pregame"):
                    validate(response=raw_response(payload))


if __name__ == "__main__":
    unittest.main()
