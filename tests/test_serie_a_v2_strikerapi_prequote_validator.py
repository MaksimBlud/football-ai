from __future__ import annotations

import copy
import hashlib
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

from serie_a_v2_strikerapi_prequote_validator import (
    PrequoteSnapshotError,
    validate_strikerapi_prequote_snapshot,
    validate_strikerapi_prequote_batch,
    validate_strikerapi_prequote_batch_exchange,
)


UTC = timezone.utc


def valid_payload():
    return {
        "data": {
            "game": {
                "game_id": "740916",
                "season": 2026,
                "stage": "Regular Season",
                "date": "2026-12-01",
                "starts_at": "2026-12-01T18:00:00.000Z",
                "status": "final",
                "status_detail": "FT",
                "home": {"team_id": "382", "name": "Home FC", "score": 2},
                "away": {"team_id": "359", "name": "Away FC", "score": 1},
                "result": "H",
                "attendance": 12345,
                "updated_at": "2026-12-01T22:00:00.000Z",
                "league": "soccer",
                "competition": "Italian Serie A",
            },
            "team_stats": [
                {
                    "team_id": "382",
                    "home": True,
                    "goals": 2,
                    "corners": 6,
                    "yellow_cards": 1,
                    "red_cards": 0,
                    "xg": 1.72,
                },
                {
                    "team_id": "359",
                    "home": False,
                    "goals": 1,
                    "corners": 4,
                    "yellow_cards": 2,
                    "red_cards": 0,
                    "xg": 1.29,
                },
            ],
            "players": [{"player_id": "private-player-data"}],
            "key_events": [{"type": "goal", "minute": 16}],
            "odds": [{"provider": "book", "home_ml_close": 999}],
        }
    }


class StrikerApiPrequoteValidatorTests(unittest.TestCase):
    def setUp(self):
        self.payload = valid_payload()
        self.captured = datetime(2026, 12, 2, 10, 0, tzinfo=UTC)
        self.quote = datetime(2026, 12, 2, 11, 0, tzinfo=UTC)
        self.args = {
            "captured_at_utc": self.captured,
            "quote_time_utc": self.quote,
            "target_kickoff_utc": datetime(2026, 12, 2, 12, 0, tzinfo=UTC),
            "expected_game_id": "740916",
            "expected_season": 2026,
            "expected_match_date": "2026-12-01",
            "expected_stage": "Regular Season",
            "expected_competition": "Italian Serie A",
            "request_league": "seriea",
            "expected_home_team_id": "382",
            "expected_away_team_id": "359",
            "expected_target_game_id": "target-001",
            "expected_target_home_team_id": "TARGET_HOME",
            "expected_target_away_team_id": "TARGET_AWAY",
        }

    def call_validator(self, payload=None, **overrides):
        selected = copy.deepcopy(self.payload if payload is None else payload)
        raw = json.dumps(selected, sort_keys=True, separators=(",", ":")).encode("utf-8")
        args = {**self.args, **overrides}
        return validate_strikerapi_prequote_snapshot(
            raw,
            expected_sha256=hashlib.sha256(raw).hexdigest(),
            **args,
        )

    def test_valid_prequote_snapshot_returns_stats_only_projection(self):
        result = self.call_validator()
        self.assertTrue(result["source_receipt"]["source_before_quote"])
        self.assertTrue(result["source_receipt"]["target_quote_is_pre_match"])
        self.assertEqual(result["source_receipt"]["target_kickoff_utc"], "2026-12-02T12:00:00+00:00")
        self.assertEqual(result["source_receipt"]["request_league"], "seriea")
        self.assertEqual(result["source_receipt"]["target_game_id"], "target-001")
        self.assertEqual(result["source_receipt"]["target_home_team_id"], "TARGET_HOME")
        self.assertEqual(result["source_receipt"]["target_away_team_id"], "TARGET_AWAY")
        self.assertFalse(result["source_receipt"]["card_fields_used"])
        self.assertTrue(result["source_receipt"]["provider_updated_before_capture"])
        self.assertEqual(result["match"]["game_id"], "740916")
        self.assertEqual(result["match"]["home_team_name"], "Home FC")
        self.assertEqual(result["match"]["away_team_name"], "Away FC")
        self.assertEqual(result["team_stats"]["home"]["points"], 3)
        self.assertEqual(result["team_stats"]["away"]["points"], 0)
        self.assertEqual(result["team_stats"]["home"]["corners"], 6)
        self.assertNotIn("odds", result)
        self.assertNotIn("players", result)
        self.assertNotIn("key_events", result)
        self.assertNotIn("result", result["match"])
        self.assertNotIn("attendance", result["match"])
        self.assertNotIn("score", result["match"])

    def test_single_match_stays_ineligible_even_when_card_counts_are_present(self):
        # Presence of numeric yellow/red counts is structural completeness only.
        # It does not prove the provider's second-yellow convention matches HY/AY/HR/AR.
        result = self.call_validator()
        compatibility = result["source_receipt"]["v2_feature_compatibility"]
        self.assertFalse(compatibility["eligible_for_frozen_19_feature_builder"])
        self.assertEqual(compatibility["status"], "BLOCKED_UNVERIFIED_CARD_SEMANTICS")
        self.assertEqual(
            compatibility["blocked_feature_names"],
            ["diff_yellow_5", "diff_yellow_10", "diff_red_5", "diff_red_10"],
        )
        diagnostics = result["provider_card_diagnostics"]
        self.assertEqual(diagnostics["status"], "COMPLETE_NOT_MAPPED")
        self.assertFalse(diagnostics["semantics_equivalent_to_football_data"])
        self.assertFalse(diagnostics["feature_input_used"])
        self.assertEqual(
            diagnostics["team_stats"],
            {
                "home": {"yellow_cards": 1, "red_cards": 0},
                "away": {"yellow_cards": 2, "red_cards": 0},
            },
        )
        # The model-facing projection remains missing so the original frozen
        # imputer, not the diagnostic values, supplies the four card inputs.
        for role in ("home", "away"):
            self.assertIsNone(result["team_stats"][role]["yellow_cards"])
            self.assertIsNone(result["team_stats"][role]["red_cards"])

    def test_card_event_types_are_preserved_only_as_opaque_diagnostics(self):
        payload = valid_payload()
        payload["data"]["key_events"] = [
            {
                "type": "yellow-card",
                "team_id": "382",
                "minute": 36,
                "added_minute": None,
                "player": "not projected",
                "outcome": None,
                "text": "not projected",
            },
            {
                "type": "second-yellow-card",
                "team_id": "359",
                "minute": 71,
                "added_minute": 4,
                "player": "not projected",
                "outcome": None,
                "text": "not projected",
            },
            {
                "type": "red-card",
                "team_id": "382",
                "minute": 82,
                "added_minute": None,
                "player": "not projected",
                "outcome": None,
                "text": "not projected",
            },
            {"type": "goal", "team_id": "382", "minute": 16, "outcome": "goal"},
        ]
        result = self.call_validator(payload)
        diagnostics = result["provider_card_event_diagnostics"]
        self.assertEqual(diagnostics["status"], "OPAQUE_CARD_EVENT_TYPES_CAPTURED")
        self.assertFalse(diagnostics["semantics_equivalent_to_football_data"])
        self.assertFalse(diagnostics["feature_input_used"])
        self.assertEqual(
            diagnostics["type_counts_by_team"],
            {
                "home": {"yellow-card": 1, "red-card": 1},
                "away": {"second-yellow-card": 1},
            },
        )
        self.assertEqual(
            diagnostics["events_by_team"]["away"],
            [{"type": "second-yellow-card", "minute": 71, "added_minute": 4}],
        )
        self.assertNotIn("player", str(diagnostics))
        self.assertNotIn("outcome", str(diagnostics))
        self.assertNotIn("text", str(diagnostics))
        self.assertFalse(result["source_receipt"]["card_fields_used"])
        for role in ("home", "away"):
            self.assertIsNone(result["team_stats"][role]["yellow_cards"])
            self.assertIsNone(result["team_stats"][role]["red_cards"])

    def test_missing_key_events_is_not_mistaken_for_zero_cards(self):
        payload = valid_payload()
        del payload["data"]["key_events"]
        result = self.call_validator(payload)
        diagnostics = result["provider_card_event_diagnostics"]
        self.assertEqual(diagnostics["status"], "KEY_EVENTS_NOT_PROVIDED")
        self.assertFalse(diagnostics["semantics_equivalent_to_football_data"])
        self.assertFalse(diagnostics["feature_input_used"])

    def test_card_event_with_unknown_team_fails_closed(self):
        payload = valid_payload()
        payload["data"]["key_events"] = [
            {"type": "red-card", "team_id": "unknown", "minute": 82}
        ]
        with self.assertRaisesRegex(PrequoteSnapshotError, "card team_id is not one"):
            self.call_validator(payload)

    def test_direct_unwrapped_response_is_supported(self):
        payload = valid_payload()["data"]
        result = self.call_validator(payload)
        self.assertEqual(result["match"]["competition"], "Italian Serie A")

    def test_team_stats_order_is_not_assumed(self):
        payload = valid_payload()
        payload["data"]["team_stats"].reverse()
        result = self.call_validator(payload)
        self.assertEqual(result["team_stats"]["home"]["team_id"], "382")
        self.assertEqual(result["team_stats"]["away"]["team_id"], "359")

    def test_game_result_must_match_team_stats_goals(self):
        payload = valid_payload()
        payload["data"]["game"]["result"] = "A"
        with self.assertRaisesRegex(PrequoteSnapshotError, "game.result does not match"):
            self.call_validator(payload)

    def test_game_scores_must_match_team_stats_goals(self):
        payload = valid_payload()
        payload["data"]["game"]["home"]["score"] = 3
        with self.assertRaisesRegex(PrequoteSnapshotError, "score does not match team_stats goals"):
            self.call_validator(payload)

    def test_draw_derives_one_point_for_each_team(self):
        payload = valid_payload()
        payload["data"]["team_stats"][1]["goals"] = 2
        payload["data"]["game"]["home"]["score"] = 2
        payload["data"]["game"]["away"]["score"] = 2
        payload["data"]["game"]["result"] = "D"
        result = self.call_validator(payload)
        self.assertEqual(result["team_stats"]["home"]["points"], 1)
        self.assertEqual(result["team_stats"]["away"]["points"], 1)

    def test_null_core_stats_are_rejected_not_imputed_or_zero_filled(self):
        for team_index in (0, 1):
            for field in ("goals", "corners"):
                with self.subTest(team_index=team_index, field=field):
                    payload = valid_payload()
                    payload["data"]["team_stats"][team_index][field] = None
                    with self.assertRaisesRegex(PrequoteSnapshotError, f"team_stats.{field} is null"):
                        self.call_validator(payload)

    def test_missing_or_null_card_counts_remain_unobserved_and_block_v2_compatibility(self):
        for team_index in (0, 1):
            for field in ("yellow_cards", "red_cards"):
                for missing in (False, True):
                    with self.subTest(team_index=team_index, field=field, missing=missing):
                        payload = valid_payload()
                        if missing:
                            del payload["data"]["team_stats"][team_index][field]
                        else:
                            payload["data"]["team_stats"][team_index][field] = None
                        result = self.call_validator(payload)
                        role = "home" if team_index == 0 else "away"
                        self.assertIsNone(result["team_stats"][role][field])
                        self.assertIsNone(result["provider_card_diagnostics"]["team_stats"][role][field])
                        receipt = result["source_receipt"]
                        self.assertFalse(receipt["card_fields_used"])
                        self.assertIn(field, receipt["unverified_card_fields_ignored"])
                        self.assertFalse(receipt["v2_feature_compatibility"]["eligible_for_frozen_19_feature_builder"])
                        self.assertEqual(
                            receipt["v2_feature_compatibility"]["status"],
                            "BLOCKED_UNVERIFIED_CARD_SEMANTICS",
                        )

    def test_missing_goals_are_rejected(self):
        payload = valid_payload()
        del payload["data"]["team_stats"][0]["goals"]
        with self.assertRaisesRegex(PrequoteSnapshotError, "team_stats.goals is missing"):
            self.call_validator(payload)

    def test_raw_sha_mismatch_is_rejected(self):
        payload = valid_payload()
        raw = json.dumps(payload).encode("utf-8")
        with self.assertRaisesRegex(PrequoteSnapshotError, "SHA-256"):
            validate_strikerapi_prequote_snapshot(
                raw,
                expected_sha256="0" * 64,
                **self.args,
            )

    def test_malformed_sha_is_rejected(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "64-character"):
            validate_strikerapi_prequote_snapshot(
                b"{}",
                expected_sha256="not-a-sha",
                **self.args,
            )

    def test_get_game_request_must_explicitly_use_seriea(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "request league must be explicitly set to seriea"):
            self.call_validator(request_league="soccer")

    def test_target_quote_must_be_strictly_before_target_kickoff(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "strictly before target kickoff"):
            self.call_validator(target_kickoff_utc=self.quote)

    def test_target_quote_after_kickoff_is_rejected(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "strictly before target kickoff"):
            self.call_validator(target_kickoff_utc=self.captured)

    def test_target_kickoff_requires_explicit_utc_offset(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "explicit UTC offset"):
            self.call_validator(target_kickoff_utc="2026-12-02T12:00:00")

    def test_capture_must_be_strictly_before_quote(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "strictly earlier"):
            self.call_validator(captured_at_utc=self.quote)

    def test_provider_updated_at_must_not_exceed_capture_time(self):
        payload = valid_payload()
        payload["data"]["game"]["updated_at"] = "2026-12-02T10:00:01Z"
        with self.assertRaisesRegex(PrequoteSnapshotError, "later than the local source capture"):
            self.call_validator(payload)

    def test_provider_updated_at_equal_to_capture_is_allowed(self):
        payload = valid_payload()
        payload["data"]["game"]["updated_at"] = "2026-12-02T10:00:00Z"
        result = self.call_validator(payload)
        self.assertTrue(result["source_receipt"]["provider_updated_before_capture"])

    def test_same_utc_date_match_is_rejected(self):
        payload = valid_payload()
        payload["data"]["game"]["date"] = "2026-12-02"
        payload["data"]["game"]["starts_at"] = "2026-12-02T08:00:00Z"
        self.args["expected_match_date"] = "2026-12-02"
        with self.assertRaisesRegex(PrequoteSnapshotError, "same-day or future"):
            self.call_validator(payload)

    def test_date_must_match_identity_only_metadata(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "does not match"):
            self.call_validator(expected_match_date="2026-11-30")

    def test_kickoff_must_precede_quote(self):
        payload = valid_payload()
        payload["data"]["game"]["starts_at"] = "2026-12-02T12:00:00Z"
        with self.assertRaisesRegex(PrequoteSnapshotError, "kickoff must be earlier"):
            self.call_validator(payload)

    def test_only_final_matches_are_eligible(self):
        payload = valid_payload()
        payload["data"]["game"]["status"] = "scheduled"
        with self.assertRaisesRegex(PrequoteSnapshotError, "only final"):
            self.call_validator(payload)

    def test_stage_must_match_expected_league_stage(self):
        payload = valid_payload()
        payload["data"]["game"]["stage"] = "Cup"
        with self.assertRaisesRegex(PrequoteSnapshotError, "stage does not match"):
            self.call_validator(payload)

    def test_competition_must_match_expected_competition(self):
        payload = valid_payload()
        payload["data"]["game"]["competition"] = "English Premier League"
        with self.assertRaisesRegex(PrequoteSnapshotError, "competition does not match"):
            self.call_validator(payload)

    def test_season_must_match_identity_only_metadata(self):
        payload = valid_payload()
        payload["data"]["game"]["season"] = 2025
        with self.assertRaisesRegex(PrequoteSnapshotError, "season does not match"):
            self.call_validator(payload)

    def test_game_id_must_match_identity_only_metadata(self):
        payload = valid_payload()
        payload["data"]["game"]["game_id"] = "other-id"
        with self.assertRaisesRegex(PrequoteSnapshotError, "game_id does not match"):
            self.call_validator(payload)

    def test_home_and_away_team_ids_must_match_metadata(self):
        payload = valid_payload()
        payload["data"]["game"]["away"]["team_id"] = "other-team"
        with self.assertRaisesRegex(PrequoteSnapshotError, "home/away team ids"):
            self.call_validator(payload)

    def test_team_stats_must_contain_exactly_two_rows(self):
        payload = valid_payload()
        payload["data"]["team_stats"] = payload["data"]["team_stats"][:1]
        with self.assertRaisesRegex(PrequoteSnapshotError, "exactly two"):
            self.call_validator(payload)

    def test_duplicate_team_stats_rows_are_rejected(self):
        payload = valid_payload()
        payload["data"]["team_stats"][1]["team_id"] = "382"
        with self.assertRaisesRegex(PrequoteSnapshotError, "duplicate team_id"):
            self.call_validator(payload)

    def test_unexpected_team_stats_team_is_rejected(self):
        payload = valid_payload()
        payload["data"]["team_stats"][1]["team_id"] = "other"
        with self.assertRaisesRegex(PrequoteSnapshotError, "unexpected team_id"):
            self.call_validator(payload)

    def test_home_away_flag_must_match_team_identity(self):
        payload = valid_payload()
        payload["data"]["team_stats"][0]["home"] = False
        with self.assertRaisesRegex(PrequoteSnapshotError, "home flag"):
            self.call_validator(payload)

    def test_required_stat_key_must_exist(self):
        payload = valid_payload()
        del payload["data"]["team_stats"][0]["corners"]
        with self.assertRaisesRegex(PrequoteSnapshotError, "corners is missing"):
            self.call_validator(payload)

    def test_negative_stat_is_rejected(self):
        payload = valid_payload()
        payload["data"]["team_stats"][0]["yellow_cards"] = -1
        with self.assertRaisesRegex(PrequoteSnapshotError, "non-negative"):
            self.call_validator(payload)

    def test_fractional_stat_is_rejected(self):
        payload = valid_payload()
        payload["data"]["team_stats"][0]["corners"] = 2.5
        with self.assertRaisesRegex(PrequoteSnapshotError, "non-negative integer"):
            self.call_validator(payload)

    def test_naive_provider_timestamp_is_rejected(self):
        payload = valid_payload()
        payload["data"]["game"]["updated_at"] = "2026-12-01T22:00:00"
        with self.assertRaisesRegex(PrequoteSnapshotError, "explicit UTC offset"):
            self.call_validator(payload)

    def test_missing_provider_updated_at_is_rejected(self):
        payload = valid_payload()
        del payload["data"]["game"]["updated_at"]
        with self.assertRaisesRegex(PrequoteSnapshotError, "ISO-8601 timestamp"):
            self.call_validator(payload)

    def test_invalid_json_is_rejected(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "valid UTF-8 JSON"):
            validate_strikerapi_prequote_snapshot(
                b"not-json",
                expected_sha256=hashlib.sha256(b"not-json").hexdigest(),
                **self.args,
            )

    def test_string_payload_is_not_accepted_as_raw_bytes(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "non-empty bytes"):
            validate_strikerapi_prequote_snapshot(
                "{}",
                expected_sha256=hashlib.sha256(b"{}").hexdigest(),
                **self.args,
            )


    def test_public_repo_validation_workflow_never_uploads_raw_provider_data(self):
        workflow_path = (
            Path(__file__).resolve().parents[1]
            / ".github"
            / "workflows"
            / "serie-a-v2-strikerapi-prequote-validation.yml"
        )
        workflow = workflow_path.read_text(encoding="utf-8")
        self.assertNotIn("upload-artifact", workflow)
        self.assertNotIn("download-artifact", workflow)
        self.assertNotIn("mcp.strikerapi.com/v1/", workflow)
        self.assertNotIn("STRIKERAPI_API_KEY", workflow)


    def test_home_and_away_team_names_are_required_and_distinct(self):
        payload = valid_payload()
        del payload["data"]["game"]["home"]["name"]
        with self.assertRaisesRegex(PrequoteSnapshotError, "game.home.name"):
            self.call_validator(payload)

        payload = valid_payload()
        payload["data"]["game"]["away"]["name"] = "Home FC"
        with self.assertRaisesRegex(PrequoteSnapshotError, "home and away team names"):
            self.call_validator(payload)


    def test_target_home_and_away_team_ids_must_differ(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "target home and away team ids must be different"):
            self.call_validator(
                expected_target_home_team_id="SAME",
                expected_target_away_team_id="SAME",
            )


class StrikerApiPrequoteBatchValidatorTests(unittest.TestCase):
    def setUp(self):
        self.ids = ["740916", "740917"]
        self.captured = datetime(2026, 12, 2, 10, 0, tzinfo=UTC)
        self.quote = datetime(2026, 12, 2, 11, 0, tzinfo=UTC)
        self.kickoff = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
        self.expected = {
            game_id: {
                "expected_season": 2026,
                "expected_match_date": "2026-12-01",
                "expected_stage": "Regular Season",
                "expected_competition": "Italian Serie A",
                "expected_home_team_id": "382",
                "expected_away_team_id": "359",
                "expected_target_game_id": "target-001",
                "expected_target_home_team_id": "TARGET_HOME",
                "expected_target_away_team_id": "TARGET_AWAY",
                "quote_time_utc": self.quote,
                "target_kickoff_utc": self.kickoff,
            }
            for game_id in self.ids
        }
        self.payload = {
            "data": {
                "games": [self.valid_item(game_id) for game_id in self.ids],
                "game_count": len(self.ids),
                "not_found": [],
            }
        }

    @staticmethod
    def valid_item(game_id):
        item = copy.deepcopy(valid_payload()["data"])
        item["game"]["game_id"] = game_id
        item["game"]["date"] = "2026-12-01"
        item["game"]["starts_at"] = "2026-12-01T18:00:00.000Z"
        item["game"]["updated_at"] = "2026-12-01T22:00:00.000Z"
        item["game"]["competition"] = "Italian Serie A"
        return item

    @staticmethod
    def encode(payload):
        return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    def encode_request(self, game_ids=None, league="seriea", extra=None):
        body = {"game_ids": list(self.ids if game_ids is None else game_ids), "league": league}
        if extra:
            body.update(extra)
        return self.encode(body)

    def call_exchange(self, payload=None, request_body=None, **overrides):
        selected = copy.deepcopy(self.payload if payload is None else payload)
        raw_response = self.encode(selected)
        raw_request = self.encode_request() if request_body is None else request_body
        args = {
            "expected_request_sha256": hashlib.sha256(raw_request).hexdigest(),
            "expected_response_sha256": hashlib.sha256(raw_response).hexdigest(),
            "request_method": "POST",
            "request_path": "/v1/get_game",
            "request_started_at_utc": datetime(2026, 12, 2, 9, 59, tzinfo=UTC),
            "response_received_at_utc": self.captured,
            "expected_games": self.expected,
            **overrides,
        }
        return validate_strikerapi_prequote_batch_exchange(raw_request, raw_response, **args)

    def call_validator(self, payload=None, **overrides):
        selected = copy.deepcopy(self.payload if payload is None else payload)
        raw = self.encode(selected)
        args = {
            "captured_at_utc": self.captured,
            "request_game_ids": self.ids,
            "request_league": "seriea",
            "expected_games": self.expected,
            **overrides,
        }
        return validate_strikerapi_prequote_batch(
            raw,
            expected_sha256=hashlib.sha256(raw).hexdigest(),
            **args,
        )

    def test_valid_batch_binds_each_projection_to_exact_parent_transport_sha(self):
        raw = self.encode(self.payload)
        result = self.call_validator()
        batch_sha = hashlib.sha256(raw).hexdigest()
        self.assertEqual(result["batch_receipt"]["raw_response_sha256"], batch_sha)
        self.assertTrue(result["batch_receipt"]["source_before_all_quotes"])
        self.assertTrue(result["batch_receipt"]["all_target_quotes_pre_kickoff"])
        self.assertFalse(result["batch_receipt"]["all_matches_v2_feature_eligible"])
        for match in result["matches"].values():
            compatibility = match["source_receipt"]["v2_feature_compatibility"]
            self.assertFalse(compatibility["eligible_for_frozen_19_feature_builder"])
            self.assertEqual(compatibility["status"], "BLOCKED_UNVERIFIED_CARD_SEMANTICS")
            self.assertEqual(
                compatibility["blocked_feature_names"],
                ["diff_yellow_5", "diff_yellow_10", "diff_red_5", "diff_red_10"],
            )
        self.assertEqual(result["batch_receipt"]["request_game_ids"], self.ids)
        self.assertEqual(list(result["matches"]), self.ids)
        for game_id in self.ids:
            match = result["matches"][game_id]
            receipt = match["source_receipt"]
            self.assertEqual(receipt["raw_response_sha256"], batch_sha)
            self.assertEqual(receipt["source_batch_sha256"], batch_sha)
            self.assertEqual(
                receipt["source_item_sha256_scope"],
                "canonical-json-of-response.data.games-item",
            )
            self.assertNotEqual(receipt["source_item_canonical_sha256"], batch_sha)
            self.assertNotIn("odds", match)
            self.assertNotIn("players", match)
            self.assertNotIn("key_events", match)

    def test_single_id_batch_is_supported(self):
        payload = {"data": {"games": [self.valid_item(self.ids[0])], "not_found": []}}
        result = self.call_validator(
            payload,
            request_game_ids=[self.ids[0]],
            expected_games={self.ids[0]: self.expected[self.ids[0]]},
        )
        self.assertEqual(list(result["matches"]), [self.ids[0]])

    def test_direct_unwrapped_batch_response_is_supported(self):
        payload = copy.deepcopy(self.payload["data"])
        result = self.call_validator(payload)
        self.assertEqual(set(result["matches"]), set(self.ids))

    def test_response_order_does_not_change_requested_identity_order(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["games"].reverse()
        result = self.call_validator(payload)
        self.assertEqual(list(result["matches"]), self.ids)
        self.assertEqual(result["batch_receipt"]["returned_game_ids"], list(reversed(self.ids)))

    def test_missing_not_found_field_is_allowed_when_id_sets_match_exactly(self):
        payload = copy.deepcopy(self.payload)
        del payload["data"]["not_found"]
        result = self.call_validator(payload)
        self.assertEqual(len(result["matches"]), 2)

    def test_nonempty_not_found_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["not_found"] = [{"game_id": "missing"}]
        with self.assertRaisesRegex(PrequoteSnapshotError, "not_found"):
            self.call_validator(payload)

    def test_non_array_not_found_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["not_found"] = {"game_id": "missing"}
        with self.assertRaisesRegex(PrequoteSnapshotError, "must be an array"):
            self.call_validator(payload)

    def test_missing_requested_game_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["games"] = payload["data"]["games"][:1]
        payload["data"]["game_count"] = 1
        with self.assertRaisesRegex(PrequoteSnapshotError, "missing one or more"):
            self.call_validator(payload)

    def test_unexpected_game_id_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["games"][1]["game"]["game_id"] = "unexpected"
        with self.assertRaisesRegex(PrequoteSnapshotError, "unexpected game id"):
            self.call_validator(payload)

    def test_duplicate_returned_game_id_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["games"][1]["game"]["game_id"] = self.ids[0]
        with self.assertRaisesRegex(PrequoteSnapshotError, "duplicate game id"):
            self.call_validator(payload)

    def test_duplicate_requested_game_id_is_rejected(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "request_game_ids contains duplicate"):
            self.call_validator(
                request_game_ids=[self.ids[0], self.ids[0]],
                expected_games={self.ids[0]: self.expected[self.ids[0]]},
            )

    def test_batch_size_above_documented_limit_is_rejected(self):
        ids = [f"game-{index}" for index in range(11)]
        expected = {game_id: {} for game_id in ids}
        with self.assertRaisesRegex(PrequoteSnapshotError, "between 1 and 10"):
            self.call_validator(request_game_ids=ids, expected_games=expected)

    def test_expected_metadata_ids_must_match_request_ids(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "exactly match request_game_ids"):
            self.call_validator(expected_games={self.ids[0]: self.expected[self.ids[0]]})

    def test_expected_metadata_rejects_unknown_or_missing_fields(self):
        expected = copy.deepcopy(self.expected)
        expected[self.ids[0]]["home_team_name"] = "Home FC"
        with self.assertRaisesRegex(PrequoteSnapshotError, "exactly the required"):
            self.call_validator(expected_games=expected)

    def test_wrong_request_league_is_rejected(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "explicitly set to seriea"):
            self.call_validator(request_league="soccer")

    def test_game_count_must_match_returned_array_length(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["game_count"] = 1
        with self.assertRaisesRegex(PrequoteSnapshotError, "game_count"):
            self.call_validator(payload)

    def test_boolean_game_count_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["data"]["game_count"] = True
        with self.assertRaisesRegex(PrequoteSnapshotError, "non-negative integer"):
            self.call_validator(payload)

    def test_each_match_keeps_unverified_card_counts_missing_without_losing_other_stats(self):
        payload = copy.deepcopy(self.payload)
        del payload["data"]["games"][1]["team_stats"][1]["red_cards"]
        payload["data"]["games"][0]["team_stats"][0]["yellow_cards"] = None
        result = self.call_validator(payload)
        for match in result["matches"].values():
            self.assertFalse(match["source_receipt"]["card_fields_used"])
            self.assertFalse(match["source_receipt"]["v2_feature_compatibility"]["eligible_for_frozen_19_feature_builder"])
        self.assertIsNone(result["matches"][self.ids[1]]["team_stats"]["away"]["red_cards"])
        self.assertIsNone(result["matches"][self.ids[0]]["team_stats"]["home"]["yellow_cards"])

    def test_each_match_uses_its_own_quote_and_kickoff_times(self):
        expected = copy.deepcopy(self.expected)
        expected[self.ids[1]]["target_kickoff_utc"] = self.quote
        with self.assertRaisesRegex(PrequoteSnapshotError, "strictly before target kickoff"):
            self.call_validator(expected_games=expected)

    def test_batch_transport_sha_mismatch_fails_before_parsing(self):
        raw = self.encode(self.payload)
        with self.assertRaisesRegex(PrequoteSnapshotError, "batch response SHA-256"):
            validate_strikerapi_prequote_batch(
                raw,
                expected_sha256="0" * 64,
                captured_at_utc=self.captured,
                request_game_ids=self.ids,
                request_league="seriea",
                expected_games=self.expected,
            )

    def test_empty_or_missing_games_array_is_rejected(self):
        payload = {"data": {"games": [], "not_found": []}}
        with self.assertRaisesRegex(PrequoteSnapshotError, "non-empty array"):
            self.call_validator(payload)
        with self.assertRaisesRegex(PrequoteSnapshotError, "non-empty array"):
            self.call_validator({"data": {"not_found": []}})

    def test_all_batch_receipts_are_bound_to_same_capture_time(self):
        result = self.call_validator()
        self.assertEqual(
            result["batch_receipt"]["captured_at_utc"],
            self.captured.isoformat(),
        )
        for match in result["matches"].values():
            self.assertEqual(
                match["source_receipt"]["captured_at_utc"],
                self.captured.isoformat(),
            )
    def test_exact_request_and_response_envelope_is_bound_to_each_receipt(self):
        raw_request = self.encode_request()
        result = self.call_exchange()
        request_sha = hashlib.sha256(raw_request).hexdigest()
        receipt = result["batch_receipt"]
        self.assertEqual(receipt["request_method"], "POST")
        self.assertEqual(receipt["request_path"], "/v1/get_game")
        self.assertEqual(receipt["request_body_sha256"], request_sha)
        self.assertEqual(receipt["capture_time_source"], "response_received_at_utc")
        self.assertEqual(receipt["captured_at_utc"], self.captured.isoformat())
        for match in result["matches"].values():
            self.assertEqual(match["source_receipt"]["request_body_sha256"], request_sha)
            self.assertEqual(
                match["source_receipt"]["response_received_at_utc"],
                self.captured.isoformat(),
            )

    def test_request_body_sha_mismatch_is_rejected(self):
        raw_request = self.encode_request()
        raw_response = self.encode(self.payload)
        with self.assertRaisesRegex(PrequoteSnapshotError, "request body SHA-256"):
            validate_strikerapi_prequote_batch_exchange(
                raw_request,
                raw_response,
                expected_request_sha256="0" * 64,
                expected_response_sha256=hashlib.sha256(raw_response).hexdigest(),
                request_method="POST",
                request_path="/v1/get_game",
                request_started_at_utc=datetime(2026, 12, 2, 9, 59, tzinfo=UTC),
                response_received_at_utc=self.captured,
                expected_games=self.expected,
            )

    def test_non_post_method_is_rejected(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "method must be POST"):
            self.call_exchange(request_method="GET")

    def test_wrong_endpoint_path_is_rejected(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "path must be exactly"):
            self.call_exchange(request_path="/v1/get_schedule")

    def test_request_body_must_explicitly_set_seriea(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "league to seriea"):
            self.call_exchange(request_body=self.encode_request(league="soccer"))

    def test_request_body_must_use_game_ids_not_single_game_id(self):
        body = self.encode({"game_id": self.ids[0], "league": "seriea"})
        with self.assertRaisesRegex(PrequoteSnapshotError, "exactly game_ids and league"):
            self.call_exchange(request_body=body)

    def test_request_body_rejects_unknown_fields_and_secrets(self):
        body = self.encode_request(extra={"api_key": "must-not-be-present"})
        with self.assertRaisesRegex(PrequoteSnapshotError, "exactly game_ids and league"):
            self.call_exchange(request_body=body)

    def test_request_body_rejects_non_string_ids(self):
        body = self.encode({"game_ids": [740916, 740917], "league": "seriea"})
        with self.assertRaisesRegex(PrequoteSnapshotError, "non-empty strings"):
            self.call_exchange(request_body=body)

    def test_request_started_time_cannot_follow_response_received_time(self):
        with self.assertRaisesRegex(PrequoteSnapshotError, "must not be after"):
            self.call_exchange(
                request_started_at_utc=datetime(2026, 12, 2, 10, 1, tzinfo=UTC),
                response_received_at_utc=self.captured,
            )

    def test_request_body_rejects_duplicate_ids_and_more_than_ten(self):
        duplicate = self.encode_request(game_ids=[self.ids[0], self.ids[0]])
        with self.assertRaisesRegex(PrequoteSnapshotError, "duplicate ids"):
            self.call_exchange(request_body=duplicate)
        too_many = self.encode_request(game_ids=[f"g-{i}" for i in range(11)])
        with self.assertRaisesRegex(PrequoteSnapshotError, "1 to 10"):
            self.call_exchange(request_body=too_many)





class StrikerApiHistoryAdapterIntegrationTests(unittest.TestCase):
    def test_exact_prequote_validator_projection_flows_into_original_history_adapter(self):
        from serie_a_v2_strikerapi_history_adapter import build_strikerapi_history_frame

        raw = json.dumps(
            valid_payload(), sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        quote_time = datetime(2026, 12, 2, 11, 0, tzinfo=UTC)
        target_kickoff = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
        validated = validate_strikerapi_prequote_snapshot(
            raw,
            expected_sha256=hashlib.sha256(raw).hexdigest(),
            captured_at_utc=datetime(2026, 12, 2, 10, 0, tzinfo=UTC),
            quote_time_utc=quote_time,
            target_kickoff_utc=target_kickoff,
            expected_game_id="740916",
            expected_season=2026,
            expected_match_date="2026-12-01",
            expected_stage="Regular Season",
            expected_competition="Italian Serie A",
            request_league="seriea",
            expected_home_team_id="382",
            expected_away_team_id="359",
            expected_target_game_id="target-001",
            expected_target_home_team_id="TARGET_HOME",
            expected_target_away_team_id="TARGET_AWAY",
        )
        frame = build_strikerapi_history_frame(
            [validated],
            team_names_by_id={"382": "Home FC", "359": "Away FC"},
            quote_time_utc=quote_time,
            target_kickoff_utc=target_kickoff,
        )
        row = frame.iloc[0]
        self.assertEqual(row["_v2_raw_response_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual((row["HomeTeam"], row["AwayTeam"]), ("Home FC", "Away FC"))
        self.assertEqual((row["FTHG"], row["FTAG"], row["FTR"]), (2, 1, "H"))
        self.assertEqual((row["HC"], row["AC"]), (6, 4))
        self.assertTrue(all(row[field] is None for field in ("HY", "AY", "HR", "AR")))


if __name__ == "__main__":
    unittest.main()
