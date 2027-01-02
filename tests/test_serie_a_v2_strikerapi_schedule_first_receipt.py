from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

import serie_a_v2_strikerapi_schedule_first_receipt as receipt
from serie_a_v2_strikerapi_schedule_first_witness_chain import (
    SCHEDULE_SCHEMA,
    verify_schedule_first_witness_comment,
)

REPOSITORY = "MaksimBlud/football-ai"
ISSUE = 1288
RECEIVED = "2027-01-02T04:00:00Z"
KICKOFF = "2027-01-03T18:00:00Z"
TEAM_ID = "10"
TARGET_DATE = "2027-01-03"


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def fixture(*, game_id="740916", home_id="10", away_id="20", kickoff=KICKOFF):
    return {
        "game_id": game_id,
        "season": 2026,
        "stage": "Regular Season",
        "date": TARGET_DATE,
        "starts_at": kickoff,
        "status": "scheduled",
        "status_detail": "Sun, Jan 3 at 1:00 PM EST",
        "home": {
            "team_id": home_id,
            "abbrev": "MIL",
            "name": "Milan",
            "score": None,
        },
        "away": {
            "team_id": away_id,
            "abbrev": "ROM",
            "name": "Roma",
            "score": None,
        },
        "result": None,
        "neutral_site": None,
        "venue": "San Siro",
        "city": "Milan",
        "attendance": None,
        "updated_at": "2027-01-02T03:00:00Z",
        "shot_coverage": None,
    }


def response_data(*, games=None, summary_games=0, metric=0, next_offset=None):
    rows = [fixture()] if games is None else games
    return {
        "games": rows,
        "count": len(rows),
        "next_offset": next_offset,
        "summary": {
            "scope": "every final match the filters match, not only this page",
            "games": summary_games,
            "goals_per_game": metric,
            "over_1_5": 0,
            "over_2_5": 0,
            "over_3_5": 0,
            "both_teams_scored": 0,
            "home_win": 0,
            "draw": 0,
            "away_win": 0,
        },
    }


def response_bytes(data=None):
    return canonical({"data": response_data() if data is None else data})


class ScheduleFirstReceiptTests(unittest.TestCase):
    def setUp(self):
        self.request = receipt.build_schedule_first_request_body(
            team_id=TEAM_ID, target_date=TARGET_DATE,
        )
        self.response = response_bytes()
        self.prepared = receipt.prepare_schedule_first_receipt(
            self.request,
            self.response,
            response_received_at_utc=RECEIVED,
            repository=REPOSITORY,
            issue_number=ISSUE,
        )

    def test_schedule_receipt_is_source_independent_and_matches_frozen_chain_schema(self):
        payload = self.prepared["payload"]
        self.assertEqual(payload["schema_version"], SCHEDULE_SCHEMA)
        self.assertEqual(payload["kind"], "SCHEDULE_RESPONSE")
        self.assertEqual(payload["target_fixture"]["game_id"], "740916")
        self.assertEqual(payload["target_fixture"]["home_team_id"], "10")
        self.assertEqual(payload["target_fixture"]["away_team_id"], "20")
        self.assertEqual(payload["target_fixture"]["kickoff_utc"], "2027-01-03T18:00:00+00:00")
        self.assertEqual(set(payload), receipt.PAYLOAD_FIELDS)
        self.assertFalse(payload["target_outcomes_read"])
        self.assertFalse(payload["evaluation_eligible"])
        self.assertTrue(payload["no_bet"])
        self.assertNotIn("source_archive_sha256", payload)
        self.assertNotIn("quote", payload)
        self.assertNotIn("odds", payload)
        self.assertEqual(self.prepared["provider_requests_performed"], 0)
        self.assertEqual(self.prepared["supabase_writes"], 0)
        self.assertFalse(self.prepared["model_inference_performed"])

    def test_rendered_comment_is_accepted_by_existing_owner_witness_verifier(self):
        body = self.prepared["comment_body"]
        comment = {
            "id": 9001,
            "user": {"login": "MaksimBlud"},
            "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
            "created_at": "2027-01-02T04:05:00Z",
            "updated_at": "2027-01-02T04:05:00Z",
            "body": body,
        }
        witness = verify_schedule_first_witness_comment(
            comment,
            repository=REPOSITORY,
            issue_number=ISSUE,
            expected_author="MaksimBlud",
            witness_kind="schedule",
        )
        self.assertEqual(witness["comment_id"], 9001)
        self.assertEqual(witness["payload"], self.prepared["payload"])
        expected_sha = hashlib.sha256(canonical(self.prepared["payload"])).hexdigest()
        self.assertEqual(witness["payload_sha256"], expected_sha)

    def test_exact_bytes_are_reverified_and_tampering_is_rejected(self):
        verified = receipt.verify_schedule_first_receipt(
            self.request, self.response, self.prepared["payload"],
            response_received_at_utc=RECEIVED,
            repository=REPOSITORY,
            issue_number=ISSUE,
        )
        self.assertTrue(verified["verified"])
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "exact request/response bytes"):
            receipt.verify_schedule_first_receipt(
                self.request, self.response + b" ",
                self.prepared["payload"],
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_request_is_exact_canonical_team_date_scoped_contract(self):
        request = json.loads(self.request)
        self.assertEqual(request, {
            "date": TARGET_DATE,
            "league": "seriea",
            "limit": 200,
            "offset": 0,
            "season": 2026,
            "stage": "league",
            "status": "scheduled",
            "team": TEAM_ID,
        })
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "team/date-scoped"):
            receipt.build_schedule_first_witness_payload(
                canonical({key: value for key, value in request.items() if key != "team"}),
                self.response,
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_wrong_team_filter_is_rejected(self):
        request = receipt.build_schedule_first_request_body(
            team_id="99", target_date=TARGET_DATE,
        )
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "does not match"):
            receipt.build_schedule_first_witness_payload(
                request, self.response,
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_wrong_date_filter_is_rejected(self):
        request = receipt.build_schedule_first_request_body(
            team_id=TEAM_ID, target_date="2027-01-02",
        )
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "date differs"):
            receipt.build_schedule_first_witness_payload(
                request, self.response,
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_ambiguous_team_date_page_is_rejected(self):
        second = fixture(game_id="740917", away_id="30")
        second["away"]["name"] = "Inter"
        second["away"]["abbrev"] = "INT"
        rows = [fixture(), second]
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "exactly one fixture"):
            receipt.build_schedule_first_witness_payload(
                self.request, response_bytes(response_data(games=rows)),
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_incomplete_pagination_is_rejected(self):
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "complete first page"):
            receipt.build_schedule_first_witness_payload(
                self.request, response_bytes(response_data(next_offset=200)),
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_nonzero_completed_match_summary_is_rejected(self):
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "outcome-blind"):
            receipt.build_schedule_first_witness_payload(
                self.request, response_bytes(response_data(summary_games=1)),
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_nonzero_summary_metric_is_rejected(self):
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "outcome-blind"):
            receipt.build_schedule_first_witness_payload(
                self.request, response_bytes(response_data(metric=0.25)),
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_non_null_target_score_is_rejected(self):
        row = fixture()
        row["home"]["score"] = 1
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "outcome-blind"):
            receipt.build_schedule_first_witness_payload(
                self.request, response_bytes(response_data(games=[row])),
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_market_tainted_row_is_rejected(self):
        row = fixture()
        row["books"] = []
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "outcome-blind"):
            receipt.build_schedule_first_witness_payload(
                self.request, response_bytes(response_data(games=[row])),
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_response_at_or_after_kickoff_is_rejected(self):
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "outcome-blind"):
            receipt.build_schedule_first_witness_payload(
                self.request, self.response,
                response_received_at_utc="2027-01-03T18:00:00Z",
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_duplicate_json_keys_are_rejected(self):
        duplicate = b'{"date":"2027-01-03","date":"2027-01-03","league":"seriea","limit":200,"offset":0,"season":2026,"stage":"league","status":"scheduled","team":"10"}'
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "duplicate JSON key"):
            receipt.build_schedule_first_witness_payload(
                duplicate, self.response,
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_noncanonical_request_bytes_are_rejected(self):
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "canonical JSON"):
            receipt.build_schedule_first_witness_payload(
                self.request + b" ",
                self.response,
                response_received_at_utc=RECEIVED,
                repository=REPOSITORY,
                issue_number=ISSUE,
            )

    def test_payload_renderer_rejects_extra_or_open_gate_fields(self):
        bad = dict(self.prepared["payload"])
        bad["target_outcome"] = "not-allowed"
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "fields differ"):
            receipt.render_schedule_first_witness_body(bad)
        bad = dict(self.prepared["payload"])
        bad["evaluation_eligible"] = True
        with self.assertRaisesRegex(receipt.ScheduleReceiptError, "remain outcome-blind"):
            receipt.render_schedule_first_witness_body(bad)

    def test_workflow_pkl_guard_detects_exact_suffix(self):
        workflow_path = (
            Path(__file__).resolve().parents[1]
            / ".github"
            / "workflows"
            / "serie-a-v2-schedule-first-witness-semantic-validation.yml"
        )
        workflow = workflow_path.read_text(encoding="utf-8")
        self.assertIn("grep -Eq '[.]pkl
    unittest.main()
", workflow)
        self.assertIn("synthetic/production_model.pkl", workflow)
        self.assertIn("synthetic/production_model.pkl.backup", workflow)
        pattern = re.compile(r"[.]pkl$")
        self.assertIsNotNone(pattern.search("synthetic/production_model.pkl"))
        self.assertIsNone(pattern.search("synthetic/production_model.pkl.backup"))

if __name__ == "__main__":
    unittest.main()
