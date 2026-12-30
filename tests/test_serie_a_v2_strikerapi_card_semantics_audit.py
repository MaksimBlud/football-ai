from __future__ import annotations

import hashlib
import json
import unittest

from serie_a_v2_strikerapi_card_semantics_audit import (
    CardSemanticsAuditError,
    _extract_event_counts,
    _extract_game_record,
    audit_strikerapi_card_semantics,
    audit_get_changes_since_correction_metadata,
)

UTC_TIMES = {
    "game_capture": "2026-12-29T10:05:00Z",
    "status_capture": "2026-12-29T10:06:00Z",
    "events_capture": "2026-12-29T10:07:00Z",
    "quote": "2026-12-29T11:00:00Z",
    "kickoff": "2026-12-29T12:00:00Z",
}


def raw(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def bundle(events=None, *, game_changes=None, status_changes=None, events_changes=None):
    game = {
        "game_id": "hist-1",
        "season": 2026,
        "stage": "Regular Season",
        "date": "2026-12-28",
        "starts_at": "2026-12-28T18:00:00Z",
        "status": "final",
        "updated_at": "2026-12-29T10:04:00Z",
        "competition": "Italian Serie A",
        "home": {"team_id": "A", "name": "Atalanta", "score": 99},
        "away": {"team_id": "B", "name": "Roma", "score": 98},
        "result": "H",
    }
    if game_changes:
        game.update(game_changes)
    game_response = {
        "data": {
            "game": game,
            "team_stats": [
                {"team_id": "A", "home": True, "yellow_cards": 2, "red_cards": 1},
                {"team_id": "B", "home": False, "yellow_cards": 1, "red_cards": 0},
            ],
            "odds": [{"provider": "not-read", "home_ml_close": 1.01}],
            "players": [{"name": "not-read"}],
            "key_events": [{"type": "not-read"}],
        }
    }
    if events is None:
        events = [
            {"seq": 1, "type": "yellow-card", "team_id": "A", "text": "not-read"},
            {"seq": 2, "type": "yellow-card", "team_id": "A", "text": "not-read"},
            {"seq": 3, "type": "yellow-card", "team_id": "B", "text": "not-read"},
            {"seq": 4, "type": "red-card", "team_id": "A", "text": "not-read"},
        ]
    events_data = {"events": events, "count": len(events), "next_offset": None}
    if events_changes:
        events_data.update(events_changes)
    status_data = {
        "as_of": "2026-12-29T10:05:30Z",
        "datasets": [{
            "dataset": "events",
            "last_updated": "2026-12-29T10:00:00Z",
            "status": "fresh",
            "cadence": "daily at about 10:00 UTC",
        }],
    }
    if status_changes:
        status_data.update(status_changes)

    requests = {
        "game": raw({"game_id": "hist-1", "league": "seriea"}),
        "events": raw({
            "game_id": "hist-1", "kind": "cards", "league": "seriea",
            "limit": 300, "offset": 0,
        }),
        "status": raw({"dataset": "events", "league": "seriea"}),
    }
    responses = {
        "game": raw(game_response),
        "events": raw({"data": events_data}),
        "status": raw({"data": status_data}),
    }
    return {
        "requests": requests,
        "responses": responses,
        "args": {
            "get_game_request_bytes": requests["game"],
            "get_game_request_sha256": sha(requests["game"]),
            "get_game_response_bytes": responses["game"],
            "get_game_response_sha256": sha(responses["game"]),
            "get_game_captured_at_utc": UTC_TIMES["game_capture"],
            "get_events_request_bytes": requests["events"],
            "get_events_request_sha256": sha(requests["events"]),
            "get_events_response_bytes": responses["events"],
            "get_events_response_sha256": sha(responses["events"]),
            "get_events_captured_at_utc": UTC_TIMES["events_capture"],
            "get_data_status_request_bytes": requests["status"],
            "get_data_status_request_sha256": sha(requests["status"]),
            "get_data_status_response_bytes": responses["status"],
            "get_data_status_response_sha256": sha(responses["status"]),
            "get_data_status_captured_at_utc": UTC_TIMES["status_capture"],
            "quote_time_utc": UTC_TIMES["quote"],
            "target_kickoff_utc": UTC_TIMES["kickoff"],
            "target_game_id": "target-1",
            "expected_game_id": "hist-1",
            "expected_season": 2026,
            "expected_match_date": "2026-12-28",
            "expected_home_team_id": "A",
            "expected_away_team_id": "B",
        },
    }


def correction_feed_bundle(events=None, *, truncated=False):
    if events is None:
        events = [{
            "id": "correction:hist-1:team-stats:1",
            "type": "correction",
            "at": "2026-12-30T10:00:00Z",
            "entity": {
                "league": "seriea",
                "team": "ATA",
                "player": None,
                "game_id": "hist-1",
            },
            "summary": "opaque correction summary; deliberately not interpreted",
            "detail": {
                "field": "red_cards",
                "old_value": 0,
                "new_value": 1,
                "home_score": 99,
                "away_score": 98,
            },
        }]
    request = raw({
        "scope": "league",
        "league": "seriea",
        "types": ["correction"],
        "since_hours": 24,
        "limit": 200,
    })
    response = raw({
        "scope": "league",
        "as_of": "2026-12-30T12:00:00Z",
        "since": "2026-12-29T12:00:00Z",
        "next_cursor": "synthetic-next-cursor",
        "etag": "synthetic-etag",
        "not_modified": False,
        "empty": not events,
        "events": events,
        "count": len(events),
        "truncated": truncated,
    })
    return request, response


class NoReadMapping(dict):
    def __init__(self, *args, forbidden=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.forbidden = set(forbidden)

    def get(self, key, default=None):
        if key in self.forbidden:
            raise AssertionError(f"forbidden field read: {key}")
        return super().get(key, default)


class CardSemanticsAuditTests(unittest.TestCase):
    def test_valid_bundle_is_diagnostic_only_and_never_eligible_for_v2_cards(self):
        item = bundle()
        report = audit_strikerapi_card_semantics(**item["args"])
        self.assertEqual(report["source_game_id"], "hist-1")
        self.assertEqual(report["yellow_card_event_counts_candidate"], {"home": 2, "away": 1})
        self.assertEqual(report["yellow_count_match_diagnostic"], {"home_matches": True, "away_matches": True})
        self.assertFalse(report["red_count_comparable"])
        self.assertIsNone(report["red_count_match_diagnostic"])
        self.assertEqual(report["second_yellow_semantics"], "UNVERIFIED")
        self.assertEqual(report["source_parity_status"], "UNVERIFIED")
        self.assertTrue(report["get_game_source_before_quote_verified"])
        self.assertTrue(report["event_dataset_freshness_before_quote_verified"])
        self.assertFalse(report["source_before_quote_verified"])
        self.assertFalse(report["v2_card_fields_written"])
        self.assertFalse(report["eligible_for_v2_card_features"])
        self.assertFalse(report["eligible_for_frozen_19_feature_cohort"])
        self.assertFalse(report["target_outcomes_interpreted"])
        self.assertFalse(report["target_market_data_read"])
        self.assertFalse(report["model_inference"])
        self.assertEqual(report["api_calls_made"], 0)
        self.assertEqual(report["credits_spent"], 0)
        self.assertEqual(report["supabase_writes"], 0)
        self.assertTrue(report["no_bet"])
        self.assertNotIn("score", report)
        self.assertNotIn("result", report)
        self.assertNotIn("odds", report)

    def test_second_yellow_event_type_is_never_guessed(self):
        item = bundle(events=[
            {"seq": 1, "type": "yellow-card", "team_id": "A"},
            {"seq": 2, "type": "second-yellow-card", "team_id": "A"},
        ])
        report = audit_strikerapi_card_semantics(**item["args"])
        self.assertFalse(report["yellow_count_comparable"])
        self.assertIsNone(report["yellow_count_match_diagnostic"])
        self.assertIn("second-yellow-card", report["unknown_card_event_types"])
        self.assertFalse(report["eligible_for_v2_card_features"])

    def test_red_card_event_type_is_not_assumed_from_an_undocumented_enum(self):
        item = bundle(events=[{"seq": 1, "type": "red-card", "team_id": "A"}])
        report = audit_strikerapi_card_semantics(**item["args"])
        self.assertIn("red-card", report["unknown_card_event_types"])
        self.assertFalse(report["red_count_comparable"])
        self.assertIsNone(report["red_count_match_diagnostic"])

    def test_yellow_card_type_normalizes_spaces_and_underscores(self):
        for event_type in ("yellow_card", "Yellow Card", "yellow-card"):
            with self.subTest(event_type=event_type):
                counts = _extract_event_counts(
                    {"events": [{"seq": 1, "type": event_type, "team_id": "A"}],
                     "count": 1, "next_offset": None},
                    home_id="A", away_id="B",
                )
                self.assertEqual(counts["yellow_card_event_counts"], {"home": 1, "away": 0})

    def test_empty_complete_card_page_is_only_a_diagnostic(self):
        item = bundle(events=[])
        report = audit_strikerapi_card_semantics(**item["args"])
        self.assertEqual(report["yellow_count_match_diagnostic"], {"home_matches": False, "away_matches": False})
        self.assertFalse(report["eligible_for_v2_card_features"])

    def test_game_scores_results_odds_players_and_key_events_are_never_accessed(self):
        game = NoReadMapping({
            "game_id": "hist-1", "season": 2026, "stage": "Regular Season",
            "date": "2026-12-28", "starts_at": "2026-12-28T18:00:00Z",
            "status": "final", "updated_at": "2026-12-29T10:04:00Z",
            "competition": "Italian Serie A",
            "home": NoReadMapping({"team_id": "A"}, forbidden={"score"}),
            "away": NoReadMapping({"team_id": "B"}, forbidden={"score"}),
            "result": "H",
        }, forbidden={"result", "score", "odds", "players", "key_events", "attendance"})
        payload = NoReadMapping({
            "game": game,
            "team_stats": [
                {"team_id": "A", "home": True, "yellow_cards": 2, "red_cards": 1},
                {"team_id": "B", "home": False, "yellow_cards": 1, "red_cards": 0},
            ],
        }, forbidden={"odds", "players", "key_events"})
        record = _extract_game_record(
            payload, expected_game_id="hist-1", expected_season="2026",
            expected_match_date="2026-12-28",
            expected_home_team_id="A", expected_away_team_id="B",
        )
        self.assertEqual(record["provider_yellow_cards"]["home"], 2)

    def test_event_text_shot_and_outcome_fields_are_never_accessed(self):
        event = NoReadMapping(
            {"seq": 1, "type": "yellow-card", "team_id": "A",
             "text": "not-read", "is_goal": False, "shot": {"outcome": "not-read"}},
            forbidden={"text", "is_goal", "shot", "outcome", "player", "player_id"},
        )
        result = _extract_event_counts(
            {"events": [event], "count": 1, "next_offset": None},
            home_id="A", away_id="B",
        )
        self.assertEqual(result["yellow_card_event_counts"], {"home": 1, "away": 0})

    def test_bad_request_sha_fails_closed(self):
        item = bundle()
        item["args"]["get_events_request_sha256"] = "0" * 64
        with self.assertRaisesRegex(CardSemanticsAuditError, "SHA-256 mismatch"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_bad_response_sha_fails_closed(self):
        item = bundle()
        item["args"]["get_game_response_sha256"] = "0" * 64
        with self.assertRaisesRegex(CardSemanticsAuditError, "SHA-256 mismatch"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_exact_request_contract_is_required(self):
        item = bundle()
        wrong = raw({"game_id": "hist-1", "kind": "all", "league": "seriea", "limit": 300, "offset": 0})
        item["args"]["get_events_request_bytes"] = wrong
        item["args"]["get_events_request_sha256"] = sha(wrong)
        with self.assertRaisesRegex(CardSemanticsAuditError, "exact audit contract"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_event_dataset_status_must_be_fresh(self):
        item = bundle(status_changes={"datasets": [{
            "dataset": "events", "last_updated": "2026-12-29T10:00:00Z",
            "status": "stale", "cadence": "daily",
        }]})
        with self.assertRaisesRegex(CardSemanticsAuditError, "marked fresh"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_event_dataset_update_must_precede_status_as_of(self):
        item = bundle(status_changes={"datasets": [{
            "dataset": "events", "last_updated": "2026-12-29T10:08:00Z",
            "status": "fresh", "cadence": "daily",
        }]})
        with self.assertRaisesRegex(CardSemanticsAuditError, "later than get_data_status as_of"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_game_provider_update_must_precede_local_capture(self):
        item = bundle(game_changes={"updated_at": "2026-12-29T10:06:00Z"})
        with self.assertRaisesRegex(CardSemanticsAuditError, "later than the local"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_same_day_source_match_is_rejected_by_date_only_contract(self):
        item = bundle(game_changes={"date": "2026-12-29"})
        item["args"]["expected_match_date"] = "2026-12-29"
        with self.assertRaisesRegex(CardSemanticsAuditError, "same-day or future"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_non_final_source_match_is_rejected(self):
        item = bundle(game_changes={"status": "scheduled"})
        with self.assertRaisesRegex(CardSemanticsAuditError, "completed historical"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_target_game_cannot_be_reused_as_historical_source(self):
        item = bundle()
        item["args"]["target_game_id"] = "hist-1"
        with self.assertRaisesRegex(CardSemanticsAuditError, "cannot be the target"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_quote_must_precede_target_kickoff(self):
        item = bundle()
        item["args"]["quote_time_utc"] = UTC_TIMES["kickoff"]
        with self.assertRaisesRegex(CardSemanticsAuditError, "strictly before"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_all_source_captures_must_precede_quote(self):
        item = bundle()
        item["args"]["get_events_captured_at_utc"] = "2026-12-29T11:00:00Z"
        with self.assertRaisesRegex(CardSemanticsAuditError, "source captures must precede"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_incomplete_event_pagination_is_rejected(self):
        item = bundle(events_changes={"next_offset": 300})
        with self.assertRaisesRegex(CardSemanticsAuditError, "complete single page"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_event_count_must_match_returned_page(self):
        item = bundle(events_changes={"count": 99})
        with self.assertRaisesRegex(CardSemanticsAuditError, "count must equal"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_duplicate_event_sequence_is_rejected(self):
        item = bundle(events=[
            {"seq": 1, "type": "yellow-card", "team_id": "A"},
            {"seq": 1, "type": "yellow-card", "team_id": "A"},
        ])
        with self.assertRaisesRegex(CardSemanticsAuditError, "duplicate event sequence"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_unexpected_team_or_non_card_event_is_rejected(self):
        item = bundle(events=[{"seq": 1, "type": "yellow-card", "team_id": "X"}])
        with self.assertRaisesRegex(CardSemanticsAuditError, "unexpected team"):
            audit_strikerapi_card_semantics(**item["args"])
        item = bundle(events=[{"seq": 1, "type": "goal", "team_id": "A"}])
        with self.assertRaisesRegex(CardSemanticsAuditError, "non-card event"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_boolean_provider_card_counts_are_rejected(self):
        item = bundle()
        root = json.loads(item["args"]["get_game_response_bytes"])
        root["data"]["team_stats"][0]["yellow_cards"] = True
        response = raw(root)
        item["args"]["get_game_response_bytes"] = response
        item["args"]["get_game_response_sha256"] = sha(response)
        with self.assertRaisesRegex(CardSemanticsAuditError, "non-negative integer"):
            audit_strikerapi_card_semantics(**item["args"])

    def test_duplicate_json_keys_are_rejected(self):
        item = bundle()
        duplicate = b'{"data":{"events":[],"count":0,"count":0,"next_offset":null}}'
        item["args"]["get_events_response_bytes"] = duplicate
        item["args"]["get_events_response_sha256"] = sha(duplicate)
        with self.assertRaisesRegex(CardSemanticsAuditError, "duplicate JSON key"):
            audit_strikerapi_card_semantics(**item["args"])



    def test_undocumented_get_game_red_cards_field_is_not_required_or_read(self):
        item = bundle()
        root = json.loads(item["args"]["get_game_response_bytes"])
        for row in root["data"]["team_stats"]:
            row.pop("red_cards", None)
        response = raw(root)
        item["args"]["get_game_response_bytes"] = response
        item["args"]["get_game_response_sha256"] = sha(response)

        report = audit_strikerapi_card_semantics(**item["args"])

        self.assertEqual(report["provider_team_yellow_card_totals"], {"home": 2, "away": 1})
        self.assertFalse(report["red_count_comparable"])
        self.assertIsNone(report["red_count_match_diagnostic"])
        self.assertEqual(report["source_parity_status"], "UNVERIFIED")
        self.assertFalse(report["eligible_for_v2_card_features"])
        self.assertFalse(report["eligible_for_frozen_19_feature_cohort"])

    def test_season_aggregate_get_team_stats_payload_cannot_replace_match_level_get_game(self):
        item = bundle()
        aggregate = raw({
            "data": {
                "season": 2026,
                "teams": [
                    {"team_id": "A", "games": 10, "yellow_cards": 1.6, "red_cards_total": 0.1},
                    {"team_id": "B", "games": 10, "yellow_cards": 1.2, "red_cards_total": 0.0},
                ],
                "count": 2,
                "method": "Per-match averages over every final match in the season (league and cup stages alike).",
            }
        })
        item["args"]["get_game_response_bytes"] = aggregate
        item["args"]["get_game_response_sha256"] = sha(aggregate)
        with self.assertRaisesRegex(CardSemanticsAuditError, "get_game.game must be an object"):
            audit_strikerapi_card_semantics(**item["args"])


    def test_get_changes_since_correction_signal_never_enables_card_features(self):
        request, response = correction_feed_bundle()
        report = audit_get_changes_since_correction_metadata(
            request, sha(request), response, sha(response)
        )
        self.assertEqual(report["correction_event_count"], 1)
        self.assertEqual(report["team_scoped_correction_event_count"], 1)
        self.assertEqual(report["unique_game_count"], 1)
        self.assertFalse(report["correction_detail_interpreted"])
        self.assertFalse(report["correction_detail_schema_documented"])
        self.assertFalse(report["per_field_first_seen_verified"])
        self.assertFalse(report["source_before_quote_verified"])
        self.assertEqual(report["source_parity_status"], "UNVERIFIED")
        self.assertFalse(report["eligible_for_v2_card_features"])
        self.assertFalse(report["eligible_for_frozen_19_feature_cohort"])
        self.assertFalse(report["target_outcomes_read"])
        self.assertEqual(report["credits_spent"], 0)

    def test_get_changes_since_correction_feed_rejects_truncated_page(self):
        request, response = correction_feed_bundle(truncated=True)
        with self.assertRaisesRegex(CardSemanticsAuditError, "not truncated"):
            audit_get_changes_since_correction_metadata(
                request, sha(request), response, sha(response)
            )

    def test_get_changes_since_correction_feed_rejects_non_correction_event(self):
        request, response = correction_feed_bundle()
        payload = json.loads(response)
        payload["events"][0]["type"] = "final"
        response = raw(payload)
        with self.assertRaisesRegex(CardSemanticsAuditError, "non-correction"):
            audit_get_changes_since_correction_metadata(
                request, sha(request), response, sha(response)
            )

    def test_get_changes_since_correction_feed_rejects_duplicate_event_ids(self):
        request, response = correction_feed_bundle()
        payload = json.loads(response)
        payload["events"].append(dict(payload["events"][0]))
        payload["count"] = 2
        response = raw(payload)
        with self.assertRaisesRegex(CardSemanticsAuditError, "duplicate correction event id"):
            audit_get_changes_since_correction_metadata(
                request, sha(request), response, sha(response)
            )

    def test_get_changes_since_correction_feed_rejects_wrong_league(self):
        request, response = correction_feed_bundle()
        payload = json.loads(response)
        payload["events"][0]["entity"]["league"] = "epl"
        response = raw(payload)
        with self.assertRaisesRegex(CardSemanticsAuditError, "not Serie A"):
            audit_get_changes_since_correction_metadata(
                request, sha(request), response, sha(response)
            )

    def test_get_changes_since_correction_feed_rejects_response_sha_mismatch(self):
        request, response = correction_feed_bundle()
        with self.assertRaisesRegex(CardSemanticsAuditError, "SHA-256 mismatch"):
            audit_get_changes_since_correction_metadata(
                request, sha(request), response, "0" * 64
            )

if __name__ == "__main__":
    unittest.main()
