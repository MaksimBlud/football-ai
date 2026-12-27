import hashlib
import json
import unittest

from research.market_anchor_v2_strikerapi_get_odds_pregame import (
    QuoteRejected,
    american_to_decimal,
    _parse_strikerapi_get_odds_response_mapping,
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

    @staticmethod
    def canonical(value):
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode("utf-8")

    @staticmethod
    def sha(value):
        return hashlib.sha256(value).hexdigest()

    def build_bundle(
        self, response, attestation_override=None, manifest_overrides=None,
        response_body_override=None, request_body_override=None,
        target_kickoff_utc="2026-12-26T12:00:00Z",
    ):
        request_body = (
            request_body_override
            if request_body_override is not None
            else self.canonical({"game_id": "g1", "league": "seriea"})
        )
        response_body = response_body_override if response_body_override is not None else json.dumps(
            response, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=True
        ).encode("utf-8")
        source_archive_bytes = b"synthetic-original-v2-source-archive"
        manifest = {
            "schema_version": "MARKET_ANCHOR_V2_STRIKERAPI_GET_ODDS_PRIVATE_BUNDLE_V1",
            "provider": "StrikerAPI",
            "endpoint": "https://mcp.strikerapi.com/v1/get_odds",
            "request_method": "POST",
            "request_path": "/v1/get_odds",
            "game_id": "g1",
            "target_kickoff_utc": target_kickoff_utc,
            "request_started_at_utc": "2026-12-26T10:05:30Z",
            "response_received_at_utc": "2026-12-26T10:06:30Z",
            "request_body_sha256": self.sha(request_body),
            "response_body_sha256": self.sha(response_body),
            "source_archive_sha256": self.sha(source_archive_bytes),
            "files": {
                "request": "request.json",
                "response": "response.bin",
                "source_archive": "source_archive.zip",
                "manifest": "manifest.json",
            },
            "privacy": {
                "visibility": "owner-only-local-directory",
                "raw_response_retained": True,
                "raw_response_uploaded": False,
                "source_archive_uploaded": False,
                "api_key_persisted": False,
                "raw_odds_public": False,
                "target_outcomes_read": False,
                "product_publishable": False,
            },
        }
        if manifest_overrides:
            manifest.update(manifest_overrides)
        manifest["manifest_payload_sha256"] = self.sha(self.canonical(manifest))
        manifest_body = self.canonical(manifest)
        manifest_sha = self.sha(manifest_body)
        source_sha = self.sha(source_archive_bytes)

        attestation = dict(self.attestation)
        proof = dict(attestation["source_schedule_quote_order"])
        proof["target_kickoff_utc"] = target_kickoff_utc
        attestation["source_schedule_quote_order"] = proof
        if attestation_override:
            attestation.update(attestation_override)
        if "quote_bundle_manifest_sha256" not in attestation:
            attestation["quote_bundle_manifest_sha256"] = manifest_sha
        if "quote_bundle_source_archive_sha256" not in attestation:
            attestation["quote_bundle_source_archive_sha256"] = source_sha
        if "quote_witness_payload" not in attestation:
            attestation["quote_witness_payload"] = {
                "schema_version": "MARKET_ANCHOR_V2_GITHUB_TIME_WITNESS_V1",
                "kind": "QUOTE_BUNDLE",
                "repository": "MaksimBlud/football-ai",
                "issue_number": 1291,
                "bundle_manifest_sha256": manifest_sha,
                "source_archive_sha256": source_sha,
                "source_witness_comment_id": 10,
                "source_witness_payload_sha256": "a" * 64,
                "schedule_witness_comment_id": 11,
                "schedule_witness_payload_sha256": "c" * 64,
                "target_fixture": {
                    "game_id": "g1",
                    "home_team_id": "h1",
                    "away_team_id": "a1",
                    "kickoff_utc": target_kickoff_utc,
                },
            }
        if "quote_witness_payload_sha256" not in attestation:
            attestation["quote_witness_payload_sha256"] = self.sha(
                self.canonical(attestation["quote_witness_payload"])
            )
        return request_body, response_body, source_archive_bytes, manifest_body, attestation

    def parse(self, response=None, request_body_override=None, manifest_overrides=None, **overrides):
        kwargs = {
            "expected_game_id": "g1",
            "expected_home_team_id": "h1",
            "expected_away_team_id": "a1",
            "expected_kickoff_utc": "2026-12-26T12:00:00Z",
        }
        kwargs.update({key: value for key, value in overrides.items() if key != "source_bundle_attestation"})
        request_body, response_body, source_archive_bytes, manifest_body, attestation = self.build_bundle(
            response if response is not None else self.response(),
            attestation_override=overrides.get("source_bundle_attestation"),
            manifest_overrides=manifest_overrides,
            request_body_override=request_body_override,
            target_kickoff_utc=kwargs["expected_kickoff_utc"],
        )
        return parse_strikerapi_get_odds_pregame_quote(
            request_body,
            response_body,
            source_archive_bytes,
            manifest_body,
            source_bundle_attestation=attestation,
            **kwargs,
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

    def test_unknown_bet365_source_falls_back_to_documented_pinnacle_source(self):
        result = self.parse(self.response([
            self.book("bet365", source="unreviewed"),
            self.book("Pinnacle", source="archive"),
        ]))
        self.assertEqual(result.selected_provider, "pinnacle")
        self.assertEqual(result.provider_source, "archive")

    def test_rejects_unknown_source_when_no_documented_book_remains(self):
        with self.assertRaisesRegex(QuoteRejected, "not in the reviewed get_odds source allowlist"):
            self.parse(self.response([self.book("bet365", source="live")]))

    def test_accepts_documented_final_source_label(self):
        result = self.parse(self.response([self.book("bet365", source="final")]))
        self.assertEqual(result.provider_source, "final")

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

    def test_rejects_non_american_price_magnitudes(self):
        for value in (0.5, 1.91, -99.99, 99.99):
            with self.subTest(value=value):
                with self.assertRaisesRegex(QuoteRejected, "magnitude must be at least 100"):
                    american_to_decimal(value)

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
        _, _, _, _, attestation = self.build_bundle(self.response())
        with self.assertRaisesRegex(QuoteRejected, "only scheduled"):
            _parse_strikerapi_get_odds_response_mapping(
                {"data": {"games": [game]}},
                expected_game_id="g1",
                expected_home_team_id="h1",
                expected_away_team_id="a1",
                expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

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
        _, _, _, _, attestation = self.build_bundle(self.response())
        result = _parse_strikerapi_get_odds_response_mapping(
            {"data": {"games": [game]}},
            expected_game_id="g1",
            expected_home_team_id="h1",
            expected_away_team_id="a1",
            expected_kickoff_utc="2026-12-26T12:00:00Z",
            source_bundle_attestation=attestation,
        )
        self.assertEqual(result.selected_provider, "bet365")


    def test_rejects_response_bytes_not_bound_to_manifest_sha(self):
        request, response, source, manifest, attestation = self.build_bundle(self.response())
        with self.assertRaisesRegex(QuoteRejected, "response body SHA-256 mismatch"):
            parse_strikerapi_get_odds_pregame_quote(
                request, response + b" ", source, manifest,
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_rejects_source_archive_bytes_not_bound_to_manifest_sha(self):
        request, response, source, manifest, attestation = self.build_bundle(self.response())
        with self.assertRaisesRegex(QuoteRejected, "source archive SHA-256 mismatch"):
            parse_strikerapi_get_odds_pregame_quote(
                request, response, source + b"-tampered", manifest,
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_rejects_manifest_not_bound_to_quote_witness(self):
        request, response, source, manifest, attestation = self.build_bundle(
            self.response(),
            attestation_override={"quote_bundle_manifest_sha256": "f" * 64},
        )
        with self.assertRaisesRegex(QuoteRejected, "does not bind"):
            parse_strikerapi_get_odds_pregame_quote(
                request, response, source, manifest,
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_rejects_quote_witness_payload_digest_tampering(self):
        request, response, source, manifest, attestation = self.build_bundle(
            self.response(),
            attestation_override={"quote_witness_payload_sha256": "f" * 64},
        )
        with self.assertRaisesRegex(QuoteRejected, "quote-witness payload SHA-256 mismatch"):
            parse_strikerapi_get_odds_pregame_quote(
                request, response, source, manifest,
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_rejects_get_line_at_time_manifest_reuse(self):
        request, response, source, manifest, attestation = self.build_bundle(
            self.response(),
            manifest_overrides={"endpoint": "https://mcp.strikerapi.com/v1/get_line_at_time"},
        )
        manifest_sha = self.sha(manifest)
        attestation["quote_bundle_manifest_sha256"] = manifest_sha
        attestation["quote_witness_payload"]["bundle_manifest_sha256"] = manifest_sha
        attestation["quote_witness_payload_sha256"] = self.sha(
            self.canonical(attestation["quote_witness_payload"])
        )
        with self.assertRaisesRegex(QuoteRejected, "not for the exact StrikerAPI get_odds endpoint"):
            parse_strikerapi_get_odds_pregame_quote(
                request, response, source, manifest,
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_rejects_request_body_for_another_game(self):
        request, response, source, manifest, attestation = self.build_bundle(self.response())
        other_request = self.canonical({"game_id": "other", "league": "seriea"})
        with self.assertRaises(QuoteRejected):
            parse_strikerapi_get_odds_pregame_quote(
                other_request, response, source, manifest,
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_single_game_request_must_explicitly_scope_seriea(self):
        for request in (
            {"game_id": "g1"},
            {"game_id": "g1", "league": "epl"},
            {"game_id": "g1", "league": "Serie A"},
        ):
            with self.subTest(request=request):
                with self.assertRaises(QuoteRejected):
                    self.parse(request_body_override=self.canonical(request))

    def test_rejects_duplicate_json_keys_in_raw_response(self):
        duplicate_response = b'{"data":{"games":[],"games":[]}}'
        request, response, source, manifest, attestation = self.build_bundle(
            self.response(), response_body_override=duplicate_response
        )
        with self.assertRaisesRegex(QuoteRejected, "duplicate JSON key"):
            parse_strikerapi_get_odds_pregame_quote(
                request, response, source, manifest,
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_rejects_noncanonical_manifest_bytes(self):
        request, response, source, manifest, attestation = self.build_bundle(self.response())
        with self.assertRaisesRegex(QuoteRejected, "manifest must be canonical"):
            parse_strikerapi_get_odds_pregame_quote(
                request, response, source, manifest + b" ",
                expected_game_id="g1", expected_home_team_id="h1",
                expected_away_team_id="a1", expected_kickoff_utc="2026-12-26T12:00:00Z",
                source_bundle_attestation=attestation,
            )

    def test_requires_exactly_one_game(self):
        response = self.response()
        response["data"]["games"].append(response["data"]["games"][0])
        with self.assertRaises(QuoteRejected):
            self.parse(response)

    def test_requires_rest_wrapped_data_object(self):
        with self.assertRaises(QuoteRejected):
            self.parse({"games": [self.response()["data"]["games"][0]]})


    def test_batch_date_range_request_selects_the_witnessed_scheduled_fixture(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        other = {
            "game_id": "g2",
            "status": "scheduled",
            "starts_at": "2026-12-28T12:00:00Z",
            "books": [{"provider": "unreviewed"}],
        }
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        result = self.parse(
            {"data": {"games": [other, target], "game_count": 2, "count": 16, "book_rows": 16, "next_offset": None}},
            request_body_override=request,
            expected_kickoff_utc=kickoff,
        )
        self.assertEqual(result.game_id, "g1")
        self.assertEqual(result.scheduled_start_utc, kickoff)
        self.assertFalse(result.market_anchor_available)

    def test_batch_parser_never_reads_non_target_outcome_fields(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        non_target = GuardedDict({
            "game_id": "g2",
            "status": "scheduled",
            "result": "H",
            "score": 2,
            "outcome": {"result": "H"},
            "books": [{"provider": "unreviewed"}],
        })
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        _, _, _, _, attestation = self.build_bundle(
            target,
            request_body_override=request,
            target_kickoff_utc=kickoff,
        )
        result = _parse_strikerapi_get_odds_response_mapping(
            {"data": {"games": [non_target, target], "game_count": 2, "count": 16, "book_rows": 16, "next_offset": None}},
            expected_game_id="g1",
            expected_home_team_id="h1",
            expected_away_team_id="a1",
            expected_kickoff_utc=kickoff,
            source_bundle_attestation=attestation,
            allow_batch=True,
            response_received_at_utc="2026-12-26T10:06:30Z",
        )
        self.assertEqual(result.game_id, "g1")

    def test_batch_parser_never_reads_target_outcome_or_score_fields(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        target.update({
            "result": "H",
            "score": 3,
            "outcome": {"result": "H"},
            "home": {"team_id": "h1", "score": 2},
            "away": {"team_id": "a1", "score": 1},
        })
        guarded_target = GuardedDict(target)
        guarded_target["home"] = GuardedDict(target["home"])
        guarded_target["away"] = GuardedDict(target["away"])
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        _, _, _, _, attestation = self.build_bundle(
            {"data": {"games": [target], "game_count": 1, "next_offset": None}},
            request_body_override=request,
            target_kickoff_utc=kickoff,
        )
        result = _parse_strikerapi_get_odds_response_mapping(
            {"data": {"games": [guarded_target], "game_count": 1, "count": 16, "book_rows": 16, "next_offset": None}},
            expected_game_id="g1",
            expected_home_team_id="h1",
            expected_away_team_id="a1",
            expected_kickoff_utc=kickoff,
            source_bundle_attestation=attestation,
            allow_batch=True,
            response_received_at_utc="2026-12-26T10:06:30Z",
        )
        self.assertEqual(result.game_id, "g1")

    def test_batch_rejects_non_null_next_offset_even_when_target_is_present(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        with self.assertRaisesRegex(QuoteRejected, "next_offset must be null"):
            self.parse(
                {"data": {"games": [target], "game_count": 1, "count": 1, "book_rows": 1, "next_offset": 40}},
                request_body_override=request,
                expected_kickoff_utc=kickoff,
            )

    def test_batch_rejects_inconsistent_or_non_integer_game_count(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        for value in (2, True, 1.5, "1"):
            with self.subTest(game_count=value):
                with self.assertRaisesRegex(
                    QuoteRejected,
                    "game_count must equal|date-batch game_count must be a JSON number|date-batch game_count must be a non-negative integer",
                ):
                    self.parse(
                        {"data": {"games": [target], "game_count": value, "count": 1, "book_rows": 1, "next_offset": None}},
                        request_body_override=request,
                        expected_kickoff_utc=kickoff,
                    )

    def test_batch_accepts_integer_valued_numeric_game_count(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        result = self.parse(
            {"data": {
                "games": [target],
                "game_count": 1.0,
                "count": 16,
                "book_rows": 16,
                "next_offset": None,
            }},
            request_body_override=request,
            expected_kickoff_utc=kickoff,
        )
        self.assertEqual(result.game_id, "g1")

    def test_batch_rejects_missing_game_count_completeness_metadata(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        with self.assertRaisesRegex(QuoteRejected, "lacks required game_count"):
            self.parse(
                {"data": {"games": [target], "count": 1, "book_rows": 1, "next_offset": None}},
                request_body_override=request,
                expected_kickoff_utc=kickoff,
            )

    def test_batch_rejects_missing_count_or_book_rows_metadata(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        for missing in ("count", "book_rows"):
            data = {
                "games": [target],
                "game_count": 1,
                "count": 1,
                "book_rows": 1,
                "next_offset": None,
            }
            del data[missing]
            with self.subTest(missing=missing):
                with self.assertRaisesRegex(QuoteRejected, "lacks required count/book_rows"):
                    self.parse(
                        {"data": data},
                        request_body_override=request,
                        expected_kickoff_utc=kickoff,
                    )

    def test_batch_rejects_mismatched_count_and_book_rows(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        for count, book_rows in ((1, 2), (2, 1)):
            with self.subTest(count=count, book_rows=book_rows):
                with self.assertRaisesRegex(QuoteRejected, "count and book_rows must agree"):
                    self.parse(
                        {"data": {
                            "games": [target],
                            "game_count": 1,
                            "count": count,
                            "book_rows": book_rows,
                            "next_offset": None,
                        }},
                        request_body_override=request,
                        expected_kickoff_utc=kickoff,
                    )

    def test_batch_accepts_provider_row_total_larger_than_visible_example_books(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        result = self.parse(
            {"data": {
                "games": [target],
                "game_count": 1,
                "count": 16,
                "book_rows": 16,
                "next_offset": None,
            }},
            request_body_override=request,
            expected_kickoff_utc=kickoff,
        )
        self.assertEqual(result.game_id, "g1")

    def test_batch_rejects_count_smaller_than_visible_target_book_rows(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[
                self.book(
                    "Bet 365",
                    captured_at="2026-12-26T10:06:00Z",
                    minutes_before_scheduled_start=1554.0,
                ),
                self.book(
                    "Pinnacle",
                    captured_at="2026-12-26T10:06:00Z",
                    minutes_before_scheduled_start=1554.0,
                ),
            ],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        for count in (0, 1):
            with self.subTest(count=count):
                with self.assertRaisesRegex(
                    QuoteRejected,
                    "count cannot be smaller than visible target book rows",
                ):
                    self.parse(
                        {"data": {
                            "games": [target],
                            "game_count": 1,
                            "count": count,
                            "book_rows": count,
                            "next_offset": None,
                        }},
                        request_body_override=request,
                        expected_kickoff_utc=kickoff,
                    )

        # A total equal to the visible target rows is valid; larger aggregate
        # totals remain valid because the provider example abbreviates books[].
        result = self.parse(
            {"data": {
                "games": [target],
                "game_count": 1,
                "count": 2,
                "book_rows": 2,
                "next_offset": None,
            }},
            request_body_override=request,
            expected_kickoff_utc=kickoff,
        )
        self.assertEqual(result.selected_provider, "bet365")

    def test_batch_rejects_non_integer_or_negative_count_metadata(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        for field in ("count", "book_rows"):
            for value in (-1, True, 1.5, "1"):
                with self.subTest(field=field, value=value):
                    data = {
                        "games": [target],
                        "game_count": 1,
                        "count": 1,
                        "book_rows": 1,
                        "next_offset": None,
                    }
                    data[field] = value
                    with self.assertRaisesRegex(QuoteRejected, "must be a JSON number|must be a non-negative integer"):
                        self.parse(
                            {"data": data},
                            request_body_override=request,
                            expected_kickoff_utc=kickoff,
                        )

    def test_batch_rejects_duplicate_game_ids(self):
        kickoff = "2026-12-27T12:00:00Z"
        target = self.response(
            books=[self.book(
                captured_at="2026-12-26T10:06:00Z",
                minutes_before_scheduled_start=1554.0,
            )],
            game_overrides={"starts_at": kickoff},
        )["data"]["games"][0]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        with self.assertRaisesRegex(QuoteRejected, "duplicate game IDs"):
            self.parse(
                {"data": {"games": [target, target], "game_count": 2, "count": 2, "book_rows": 2, "next_offset": None}},
                request_body_override=request,
                expected_kickoff_utc=kickoff,
            )

    def test_batch_rejects_missing_witnessed_game(self):
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        with self.assertRaisesRegex(QuoteRejected, "witnessed game"):
            self.parse(
                {"data": {"games": [{"game_id": "g2", "status": "scheduled", "books": []}], "game_count": 1, "count": 0, "book_rows": 0, "next_offset": None}},
                request_body_override=request,
                expected_kickoff_utc="2026-12-27T12:00:00Z",
            )

    def test_batch_rejects_more_than_forty_games(self):
        games = [{"game_id": f"g{i}", "status": "scheduled"} for i in range(41)]
        request = self.canonical({
            "date": "2026-12-27",
            "end_date": "2027-01-02",
            "league": "seriea",
            "limit": 40,
        })
        with self.assertRaisesRegex(QuoteRejected, "40-game page limit"):
            self.parse(
                {"data": {"games": games, "game_count": len(games), "next_offset": None}},
                request_body_override=request,
                expected_kickoff_utc="2026-12-27T12:00:00Z",
            )

    def test_batch_rejects_non_seriea_and_non_first_page_requests(self):
        with self.assertRaisesRegex(QuoteRejected, "original Serie A cohort"):
            self.parse(
                request_body_override=self.canonical({
                    "date": "2026-12-27", "end_date": "2027-01-02",
                    "league": "soccer", "limit": 40,
                })
            )
        with self.assertRaisesRegex(QuoteRejected, "40-game page"):
            self.parse(
                request_body_override=self.canonical({
                    "date": "2026-12-27", "end_date": "2027-01-02",
                    "league": "seriea", "limit": 41,
                })
            )
        with self.assertRaises(QuoteRejected):
            self.parse(
                request_body_override=self.canonical({
                    "date": "2026-12-27", "end_date": "2027-01-02",
                    "league": "seriea", "limit": 40, "offset": 40,
                })
            )

    def test_batch_rejects_past_or_overlong_date_ranges(self):
        with self.assertRaisesRegex(QuoteRejected, "start after the request UTC date"):
            self.parse(
                request_body_override=self.canonical({
                    "date": "2026-12-25", "end_date": "2026-12-26",
                    "league": "seriea", "limit": 40,
                })
            )
        with self.assertRaisesRegex(QuoteRejected, "one to seven UTC days"):
            self.parse(
                request_body_override=self.canonical({
                    "date": "2026-12-27", "end_date": "2027-01-03",
                    "league": "seriea", "limit": 40,
                })
            )

    def test_batch_rejects_target_kickoff_outside_requested_range(self):
        with self.assertRaisesRegex(QuoteRejected, "outside the requested date-batch range"):
            self.parse(
                request_body_override=self.canonical({
                    "date": "2026-12-28", "end_date": "2027-01-03",
                    "league": "seriea", "limit": 40,
                })
            )

    def test_request_and_response_must_be_inside_schedule_quote_witness_window(self):
        with self.assertRaisesRegex(QuoteRejected, "enclose the exact request and response times"):
            self.parse(
                manifest_overrides={"request_started_at_utc": "2026-12-26T10:04:00Z"}
            )
        with self.assertRaisesRegex(QuoteRejected, "enclose the exact request and response times"):
            self.parse(
                manifest_overrides={"response_received_at_utc": "2026-12-26T10:11:00Z"}
            )


    def test_quote_witness_target_fixture_identity_must_match_expected_fixture(self):
        _, _, _, _, base_attestation = self.build_bundle(self.response())
        for field, wrong_value in (
            ("game_id", "another-game"),
            ("home_team_id", "another-home"),
            ("away_team_id", "another-away"),
        ):
            with self.subTest(field=field):
                attestation = dict(base_attestation)
                payload = dict(attestation["quote_witness_payload"])
                target_fixture = dict(payload["target_fixture"])
                target_fixture[field] = wrong_value
                payload["target_fixture"] = target_fixture
                attestation["quote_witness_payload"] = payload
                # Recompute the digest so the test reaches the fixture-binding
                # check rather than failing earlier on a stale witness hash.
                attestation["quote_witness_payload_sha256"] = self.sha(self.canonical(payload))
                with self.assertRaisesRegex(
                    QuoteRejected,
                    "quote witness target fixture differs from the expected game/team identity",
                ):
                    self.parse(source_bundle_attestation=attestation)


    def test_witness_comment_ids_must_be_positive_numeric_ids(self):
        _, _, _, _, base_attestation = self.build_bundle(self.response())
        for field in (
            "source_witness_comment_id",
            "schedule_witness_comment_id",
            "quote_witness_comment_id",
        ):
            for invalid in ("not-a-number", "-1", "0", True):
                with self.subTest(field=field, invalid=invalid):
                    attestation = dict(base_attestation)
                    proof = dict(attestation["source_schedule_quote_order"])
                    attestation[field] = invalid
                    proof[field] = invalid
                    attestation["source_schedule_quote_order"] = proof
                    with self.assertRaisesRegex(
                        QuoteRejected,
                        f"{field} must be a positive numeric ID",
                    ):
                        self.parse(source_bundle_attestation=attestation)

if __name__ == "__main__":
    unittest.main()
