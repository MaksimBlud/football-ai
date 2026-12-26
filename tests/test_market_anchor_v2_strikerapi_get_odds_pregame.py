import unittest

from research.market_anchor_v2_strikerapi_get_odds_pregame import (
    QuoteRejected,
    american_to_decimal,
    parse_strikerapi_get_odds_pregame_quote,
)


class GuardedDict(dict):
    """Raise if code touches target outcome/score fields."""

    _blocked = {"result", "score", "outcome", "home_score", "away_score"}

    def get(self, key, default=None):
        if key in self._blocked:
            raise AssertionError(f"protected outcome field read: {key}")
        return super().get(key, default)

    def __getitem__(self, key):
        if key in self._blocked:
            raise AssertionError(f"protected outcome field read: {key}")
        return super().__getitem__(key)


class StrikerApiGetOddsPregameTests(unittest.TestCase):
    def setUp(self):
        proof = {
            "source_before_schedule_server_time_attested": True,
            "schedule_before_quote_server_time_attested": True,
            "source_witness_comment_id": 10,
            "schedule_witness_comment_id": 11,
            "quote_witness_comment_id": 12,
            "source_witness_created_at_utc": "2026-12-26T10:00:00Z",
            "schedule_witness_created_at_utc": "2026-12-26T10:05:00Z",
            "quote_witness_created_at_utc": "2026-12-26T10:10:00Z",
            "earliest_quote_captured_at_utc": "2026-12-26T10:06:00Z",
            "latest_quote_captured_at_utc": "2026-12-26T10:06:00Z",
            "target_kickoff_utc": "2026-12-26T12:00:00Z",
            "quote_receipt_eligible_for_evaluation": False,
        }
        self.attestation = {
            "source_before_quote_verified": True,
            "source_witness_authenticated": True,
            "source_witness_comment_id": 10,
            "source_witness_created_at_utc": "2026-12-26T10:00:00Z",
            "source_witness_payload_sha256": "a" * 64,
            "schedule_witness_authenticated": True,
            "schedule_witness_comment_id": 11,
            "schedule_witness_created_at_utc": "2026-12-26T10:05:00Z",
            "schedule_witness_payload_sha256": "c" * 64,
            "schedule_witness_precedes_all_quote_captures": True,
            "quote_witness_authenticated": True,
            "quote_witness_comment_id": 12,
            "quote_witness_created_at_utc": "2026-12-26T10:10:00Z",
            "quote_witness_payload_sha256": "d" * 64,
            "quote_bundle_manifest_sha256": "e" * 64,
            "quote_bundle_source_archive_sha256": "b" * 64,
            "quote_bundle_server_time_attested": True,
            "quote_receipt_eligible_for_evaluation": False,
            "target_outcomes_read": False,
            "earliest_quote_captured_at_utc": "2026-12-26T10:06:00Z",
            "latest_quote_captured_at_utc": "2026-12-26T10:06:00Z",
            "source_schedule_quote_order": proof,
        }

    def book(self, provider="bet365", **overrides):
        row = {
            "provider": provider,
            "source": "archive",
            "captured_at": "2026-12-26T10:06:00Z",
            "minutes_before_scheduled_start": 114.0,
            "home_ml_close": -110,
            "draw_ml_close": 250,
            "away_ml_close": 300,
            "home_ml_open": -105,
            "draw_ml_open": 245,
            "away_ml_open": 290,
            "close_prob": "must-not-be-used",
        }
        row.update(overrides)
        return row

    def response(self, books=None, status="scheduled", game_overrides=None):
        game = {
            "game_id": "g1",
            "status": status,
            "starts_at": "2026-12-26T12:00:00Z",
            "home": {"team_id": "h1"},
            "away": {"team_id": "a1"},
            "books": books if books is not None else [self.book()],
        }
        if game_overrides:
            game.update(game_overrides)
        return {"data": {"games": [game]}}

    def parse(self, response=None, **overrides):
        kwargs = {
            "expected_game_id": "g1",
            "expected_home_team_id": "h1",
            "expected_away_team_id": "a1",
            "expected_kickoff_utc": "2026-12-26T12:00:00Z",
            "source_bundle_attestation": self.attestation,
        }
        kwargs.update(overrides)
        return parse_strikerapi_get_odds_pregame_quote(
            response if response is not None else self.response(), **kwargs
        )

    def test_bet365_has_original_first_priority(self):
        result = self.parse(self.response([
            self.book("Pinnacle", home_ml_close=-105),
            self.book("Bet 365", home_ml_close=-110),
        ]))
        self.assertEqual(result.selected_provider, "bet365")
        self.assertEqual(result.source_priority_rank, 1)
        self.assertEqual(result.american_odds_private["home"], -110)

    def test_pinnacle_is_second_priority_when_bet365_absent(self):
        result = self.parse(self.response([self.book("Pinnacle")]))
        self.assertEqual(result.selected_provider, "pinnacle")
        self.assertEqual(result.source_priority_rank, 2)

    def test_avg_and_unknown_books_are_never_fallbacks(self):
        with self.assertRaisesRegex(QuoteRejected, "Avg equivalence is unsupported"):
            self.parse(self.response([
                self.book("Avg"),
                self.book("market average"),
                self.book("UnknownBook"),
            ]))

    def test_invalid_bet365_can_fall_back_to_valid_pinnacle(self):
        result = self.parse(self.response([
            self.book("bet365", captured_at=None),
            self.book("Pinnacle"),
        ]))
        self.assertEqual(result.selected_provider, "pinnacle")

    def test_public_witness_never_contains_raw_prices_or_probabilities(self):
        result = self.parse()
        public = result.public_witness()
        self.assertFalse(public["market_anchor_available"])
        self.assertEqual(public["source_compatibility_status"], "UNVERIFIED")
        self.assertFalse(public["raw_prices_published"])
        self.assertFalse(public["probabilities_published"])
        self.assertNotIn("american_odds_private", public)
        self.assertNotIn("decimal_odds_private", public)
        self.assertNotIn("close_prob", public)
        self.assertFalse(hasattr(result, "probabilities"))

    def test_decimal_conversion_is_correct_without_probability(self):
        self.assertAlmostEqual(american_to_decimal(-110), 1.9090909091)
        self.assertAlmostEqual(american_to_decimal(150), 2.5)
        self.assertAlmostEqual(american_to_decimal(-100), 2.0)
        self.assertAlmostEqual(american_to_decimal(100), 2.0)

    def test_rejects_zero_boolean_and_nonfinite_prices(self):
        for value in (0, True, False, float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(QuoteRejected):
                    self.parse(self.response([self.book(home_ml_close=value)]))

    def test_rejects_incomplete_closing_triple_and_does_not_use_opening_prices(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(draw_ml_close=None)]))

    def test_rejects_missing_capture_timestamp(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(captured_at=None)]))

    def test_rejects_capture_at_exact_kickoff(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(
                captured_at="2026-12-26T12:00:00Z",
                minutes_before_scheduled_start=0.0,
            )]))

    def test_rejects_capture_after_kickoff(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(
                captured_at="2026-12-26T12:01:00Z",
                minutes_before_scheduled_start=-1.0,
            )]))

    def test_rejects_capture_before_schedule_witness(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(
                captured_at="2026-12-26T10:04:00Z",
                minutes_before_scheduled_start=116.0,
            )]))

    def test_rejects_capture_after_quote_witness(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(
                captured_at="2026-12-26T10:11:00Z",
                minutes_before_scheduled_start=109.0,
            )]))

    def test_rejects_minutes_mismatch(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(minutes_before_scheduled_start=90.0)]))

    def test_rejects_nonpositive_minutes(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response([self.book(minutes_before_scheduled_start=0.0)]))

    def test_rejects_duplicate_bookmaker_aliases(self):
        with self.assertRaisesRegex(QuoteRejected, "duplicate bet365"):
            self.parse(self.response([
                self.book("bet365"),
                self.book("Bet 365"),
            ]))

    def test_rejects_wrong_game_or_team_identity(self):
        with self.assertRaises(QuoteRejected):
            self.parse(self.response(game_overrides={"game_id": "other"}))
        with self.assertRaises(QuoteRejected):
            self.parse(self.response(game_overrides={"home": {"team_id": "other"}}))

    def test_rejects_expected_kickoff_mismatch(self):
        with self.assertRaises(QuoteRejected):
            self.parse(expected_kickoff_utc="2026-12-26T12:01:00Z")

    def test_rejects_proof_kickoff_mismatch(self):
        bad = dict(self.attestation)
        bad_proof = dict(self.attestation["source_schedule_quote_order"])
        bad_proof["target_kickoff_utc"] = "2026-12-26T12:01:00Z"
        bad["source_schedule_quote_order"] = bad_proof
        with self.assertRaises(QuoteRejected):
            self.parse(source_bundle_attestation=bad)

    def test_rejects_invalid_witness_order(self):
        bad_source = dict(self.attestation, source_witness_created_at_utc="2026-12-26T10:06:00Z")
        with self.assertRaises(QuoteRejected):
            self.parse(source_bundle_attestation=bad_source)
        bad_quote = dict(self.attestation, quote_witness_created_at_utc="2026-12-26T12:00:00Z")
        with self.assertRaises(QuoteRejected):
            self.parse(source_bundle_attestation=bad_quote)

    def test_rejects_unauthenticated_witnesses_and_bad_hashes(self):
        with self.assertRaises(QuoteRejected):
            self.parse(source_bundle_attestation=dict(self.attestation, source_witness_authenticated=False))
        with self.assertRaises(QuoteRejected):
            self.parse(source_bundle_attestation=dict(self.attestation, quote_bundle_manifest_sha256="bad"))

    def test_rejects_evaluation_gate_or_outcome_read(self):
        with self.assertRaises(QuoteRejected):
            self.parse(source_bundle_attestation=dict(self.attestation, quote_receipt_eligible_for_evaluation=True))
        with self.assertRaises(QuoteRejected):
            self.parse(source_bundle_attestation=dict(self.attestation, target_outcomes_read=True))

    def test_rejects_non_scheduled_before_reading_any_outcome_fields(self):
        game = GuardedDict({
            "game_id": "g1",
            "status": "final",
            "starts_at": "2026-12-26T12:00:00Z",
            "home": {"team_id": "h1", "score": 2},
            "away": {"team_id": "a1", "score": 0},
            "result": "H",
            "outcome": {"result": "H"},
            "books": [],
        })
        with self.assertRaisesRegex(QuoteRejected, "only scheduled"):
            self.parse({"data": {"games": [game]}})

    def test_scheduled_response_does_not_read_outcome_fields(self):
        game = GuardedDict({
            "game_id": "g1",
            "status": "scheduled",
            "starts_at": "2026-12-26T12:00:00Z",
            "home": GuardedDict({"team_id": "h1", "score": None}),
            "away": GuardedDict({"team_id": "a1", "score": None}),
            "result": None,
            "outcome": None,
            "books": [self.book()],
        })
        result = self.parse({"data": {"games": [game]}})
        self.assertEqual(result.selected_provider, "bet365")

    def test_requires_exactly_one_game(self):
        response = self.response()
        response["data"]["games"].append(response["data"]["games"][0])
        with self.assertRaises(QuoteRejected):
            self.parse(response)

    def test_requires_rest_wrapped_data_object(self):
        with self.assertRaises(QuoteRejected):
            self.parse({"games": [self.response()["data"]["games"][0]]})


if __name__ == "__main__":
    unittest.main()
