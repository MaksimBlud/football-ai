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
        self.assertTrue(result["source_receipt"]["provider_updated_before_capture"])
        self.assertEqual(result["match"]["game_id"], "740916")
        self.assertEqual(result["team_stats"]["home"]["points"], 3)
        self.assertEqual(result["team_stats"]["away"]["points"], 0)
        self.assertEqual(result["team_stats"]["home"]["corners"], 6)
        self.assertNotIn("odds", result)
        self.assertNotIn("players", result)
        self.assertNotIn("key_events", result)
        self.assertNotIn("result", result["match"])
        self.assertNotIn("attendance", result["match"])
        self.assertNotIn("score", result["match"])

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

    def test_null_required_stats_are_rejected_not_imputed_or_zero_filled(self):
        for team_index in (0, 1):
            for field in ("goals", "corners", "yellow_cards", "red_cards"):
                with self.subTest(team_index=team_index, field=field):
                    payload = valid_payload()
                    payload["data"]["team_stats"][team_index][field] = None
                    with self.assertRaisesRegex(PrequoteSnapshotError, f"team_stats.{field} is null"):
                        self.call_validator(payload)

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


if __name__ == "__main__":
    unittest.main()
