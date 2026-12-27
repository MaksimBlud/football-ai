from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import serie_a_v2_strikerapi_at_time_quote_source_bundle as source_bundle
import serie_a_v2_strikerapi_schedule_witness as witness


REPOSITORY = "MaksimBlud/football-ai"
ISSUE = 777
AUTHOR = "MaksimBlud"
QUOTE_TIME = "2026-12-02T20:00:00Z"
KICKOFF = "2026-12-03T20:00:00Z"
RESPONSE_RECEIVED = "2026-12-02T18:00:00Z"
SOURCE_CREATED = "2026-12-02T17:00:00Z"
SCHEDULE_CREATED = "2026-12-02T18:05:00Z"
MANIFEST_SHA = "b" * 64

SOURCE_FIXTURE = {
    "game_id": "740916",
    "home_team_id": "MNC-ID",
    "away_team_id": "ARS-ID",
    "kickoff_utc": "2026-12-03T20:00:00+00:00",
}

REQUEST = {
    "league": "seriea",
    "season": 2026,
    "stage": "league",
    "status": "scheduled",
    "limit": 200,
    "offset": 0,
}


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def request_body():
    return canonical(REQUEST)


def response_data():
    return {
        "games": [{
            "game_id": "740916",
            "season": 2026,
            "stage": "Regular Season",
            "date": "2026-12-03",
            "starts_at": KICKOFF,
            "status": "scheduled",
            "status_detail": "Thu, Dec 3rd at 3:00 PM UTC",
            "home": {
                "team_id": "MNC-ID",
                "abbrev": "MNC",
                "name": "Manchester City",
                "score": None,
            },
            "away": {
                "team_id": "ARS-ID",
                "abbrev": "ARS",
                "name": "Arsenal",
                "score": None,
            },
            "result": None,
            "neutral_site": None,
            "venue": "Etihad Stadium",
            "city": "Manchester",
            "attendance": None,
            "updated_at": "2026-12-02T16:00:00Z",
            "shot_coverage": None,
        }],
        "count": 1,
        "next_offset": None,
        "summary": {
            "scope": "every final match the filters match, not only this page",
            "games": 0,
            "goals_per_game": 0,
            "over_1_5": 0,
            "over_2_5": 0,
            "over_3_5": 0,
            "both_teams_scored": 0,
            "home_win": 0,
            "draw": 0,
            "away_win": 0,
        },
    }


def response_body(data=None):
    return canonical({"data": data if data is not None else response_data()})


def source_comment():
    payload = {
        "schema_version": witness.SOURCE_WITNESS_SCHEMA,
        "kind": "SOURCE_BUNDLE",
        "repository": REPOSITORY,
        "issue_number": ISSUE,
        "bundle_manifest_sha256": MANIFEST_SHA,
        "target_fixture": SOURCE_FIXTURE,
    }
    return {
        "id": 10,
        "user": {"login": AUTHOR},
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "created_at": SOURCE_CREATED,
        "updated_at": SOURCE_CREATED,
        "body": witness.SOURCE_WITNESS_MARKER + "\n" + canonical(payload).decode("utf-8"),
    }


def verified_source():
    return witness.verify_source_bundle_witness_comment(
        source_comment(),
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        manifest_sha256=MANIFEST_SHA,
        target_fixture=SOURCE_FIXTURE,
    )


def schedule_payload(source=None):
    return witness.build_schedule_witness_payload(
        request_body(),
        response_body(),
        target_game_id="740916",
        response_received_at_utc=RESPONSE_RECEIVED,
        source_witness=source or verified_source(),
        repository=REPOSITORY,
        issue_number=ISSUE,
    )


def schedule_comment(*, created_at=SCHEDULE_CREATED, payload=None):
    payload = payload or schedule_payload()
    return {
        "id": 11,
        "user": {"login": AUTHOR},
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "created_at": created_at,
        "updated_at": created_at,
        "body": witness.SCHEDULE_WITNESS_MARKER + "\n" + canonical(payload).decode("utf-8"),
    }


def quote_witness(source=None, schedule=None, *, created_at="2026-12-02T19:10:00Z"):
    source = source or verified_source()
    schedule = schedule or witness.verify_schedule_witness_comment(
        schedule_comment(),
        request_body(),
        response_body(),
        target_game_id="740916",
        response_received_at_utc=RESPONSE_RECEIVED,
        source_witness=source,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
    )
    payload = witness.build_quote_witness_payload(
        source_witness=source,
        schedule_witness=schedule,
        quote_manifest_sha256="c" * 64,
        quote_source_archive_sha256="d" * 64,
        target_fixture=SOURCE_FIXTURE,
        repository=REPOSITORY,
        issue_number=ISSUE,
    )
    return {
        "comment_id": 12,
        "created_at_utc": created_at,
        "payload": payload,
        "payload_sha256": hashlib.sha256(canonical(payload)).hexdigest(),
    }


class FakeResponse:
    def __init__(self, *, status_code, url, data, headers=None):
        self.status_code = status_code
        self.url = url
        self.history = []
        self.headers = headers or {"Content-Type": "application/json"}
        self._data = data
        self.closed = False

    def json(self):
        return self._data

    def close(self):
        self.closed = True


class FakeGitHubSession:
    def __init__(self, comments, *, new_comment_time=SCHEDULE_CREATED, user_login=AUTHOR):
        self.comments = {row["id"]: dict(row) for row in comments}
        self.new_comment_time = new_comment_time
        self.user_login = user_login
        self.posts = []

    def get(self, url, **kwargs):
        if url == f"{witness.API_BASE}/user":
            return FakeResponse(
                status_code=200,
                url=url,
                data={"login": self.user_login},
            )
        comment_id = int(url.rsplit("/", 1)[1])
        return FakeResponse(
            status_code=200,
            url=url,
            data=self.comments[comment_id],
        )

    def post(self, url, *, json, **kwargs):
        self.posts.append((url, json))
        comment_id = max(self.comments) + 1
        body = json["body"]
        comment = {
            "id": comment_id,
            "user": {"login": AUTHOR},
            "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
            "created_at": self.new_comment_time,
            "updated_at": self.new_comment_time,
            "body": body,
        }
        self.comments[comment_id] = comment
        return FakeResponse(status_code=201, url=url, data=comment)


class ScheduleWitnessTests(unittest.TestCase):
    def setUp(self):
        self.source = verified_source()
        self.request = request_body()
        self.response = response_body()

    def verify_schedule(self, comment=None, **overrides):
        args = {
            "target_game_id": "740916",
            "response_received_at_utc": RESPONSE_RECEIVED,
            "source_witness": self.source,
            "repository": REPOSITORY,
            "issue_number": ISSUE,
            "expected_author": AUTHOR,
        }
        args.update(overrides)
        return witness.verify_schedule_witness_comment(
            comment or schedule_comment(),
            self.request,
            self.response,
            **args,
        )


    def test_owner_token_preflight_requires_repository_owner_identity(self):
        session = FakeGitHubSession([source_comment()])
        result = witness.verify_owner_github_token(
            session,
            token="test-owner-token",
            repository=REPOSITORY,
            expected_author=AUTHOR,
        )
        self.assertTrue(result["owner_token_verified"])
        self.assertEqual(result["login"], AUTHOR)

        session.user_login = "github-actions[bot]"
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "repository owner"):
            witness.verify_owner_github_token(
                session,
                token="test-actions-token",
                repository=REPOSITORY,
                expected_author=AUTHOR,
            )

    def test_owner_token_preflight_rejects_missing_token_before_http(self):
        session = FakeGitHubSession([source_comment()])
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "explicit owner GitHub token"):
            witness.verify_owner_github_token(
                session,
                token=" ",
                repository=REPOSITORY,
                expected_author=AUTHOR,
            )
        self.assertEqual(session.posts, [])

    def test_schedule_witness_binds_exact_raw_request_response_and_fixture(self):
        payload = schedule_payload(self.source)
        self.assertEqual(payload["request_sha256"], hashlib.sha256(self.request).hexdigest())
        self.assertEqual(payload["response_sha256"], hashlib.sha256(self.response).hexdigest())
        self.assertEqual(payload["source_witness_comment_id"], 10)
        self.assertEqual(payload["target_fixture"]["game_id"], "740916")
        self.assertEqual(payload["target_fixture"]["home_team_id"], "MNC-ID")
        self.assertEqual(payload["target_fixture"]["away_team_id"], "ARS-ID")
        self.assertEqual(payload["target_fixture"]["home_team_abbrev"], "MNC")
        self.assertEqual(payload["target_fixture"]["away_team_abbrev"], "ARS")

    def test_schedule_response_whitespace_change_changes_sha(self):
        changed = self.response + b"\n"
        payload = witness.build_schedule_witness_payload(
            self.request,
            changed,
            target_game_id="740916",
            response_received_at_utc=RESPONSE_RECEIVED,
            source_witness=self.source,
            repository=REPOSITORY,
            issue_number=ISSUE,
        )
        self.assertNotEqual(payload["response_sha256"], hashlib.sha256(self.response).hexdigest())

    def test_duplicate_json_keys_and_non_finite_numbers_are_rejected(self):
        duplicate_request = b'{"league":"seriea","league":"seriea","season":2026,"stage":"league","status":"scheduled","limit":200,"offset":0}'
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "duplicate JSON key"):
            witness.build_schedule_witness_payload(
                duplicate_request, self.response, target_game_id="740916",
                response_received_at_utc=RESPONSE_RECEIVED, source_witness=self.source,
                repository=REPOSITORY, issue_number=ISSUE,
            )
        nonfinite = self.response[:-1] + b',"unexpected":NaN}'
        with self.assertRaises(witness.ScheduleWitnessError):
            witness.build_schedule_witness_payload(
                self.request, nonfinite, target_game_id="740916",
                response_received_at_utc=RESPONSE_RECEIVED, source_witness=self.source,
                repository=REPOSITORY, issue_number=ISSUE,
            )

    def test_wrong_request_scope_is_rejected(self):
        wrong = canonical({**REQUEST, "status": "final"})
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "scheduled cohort"):
            witness.build_schedule_witness_payload(
                wrong, self.response, target_game_id="740916",
                response_received_at_utc=RESPONSE_RECEIVED, source_witness=self.source,
                repository=REPOSITORY, issue_number=ISSUE,
            )

    def test_outcome_tainted_or_market_tainted_page_is_rejected(self):
        data = response_data()
        data["games"][0]["home"]["score"] = 1
        with self.assertRaises(witness.ScheduleWitnessError):
            witness.build_schedule_witness_payload(
                self.request, response_body(data), target_game_id="740916",
                response_received_at_utc=RESPONSE_RECEIVED, source_witness=self.source,
                repository=REPOSITORY, issue_number=ISSUE,
            )
        data = response_data()
        data["games"][0]["odds"] = {"home": 1.8}
        with self.assertRaises(witness.ScheduleWitnessError):
            witness.build_schedule_witness_payload(
                self.request, response_body(data), target_game_id="740916",
                response_received_at_utc=RESPONSE_RECEIVED, source_witness=self.source,
                repository=REPOSITORY, issue_number=ISSUE,
            )

    def test_wrong_source_fixture_or_manifest_blocks_schedule_witness(self):
        wrong_source = dict(self.source)
        wrong_source["payload"] = dict(self.source["payload"])
        wrong_source["payload"]["target_fixture"] = {**SOURCE_FIXTURE, "game_id": "other"}
        wrong_source["payload_sha256"] = hashlib.sha256(canonical(wrong_source["payload"])).hexdigest()
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "identities differ"):
            witness.build_schedule_witness_payload(
                self.request, self.response, target_game_id="740916",
                response_received_at_utc=RESPONSE_RECEIVED, source_witness=wrong_source,
                repository=REPOSITORY, issue_number=ISSUE,
            )

    def test_schedule_comment_is_owner_authored_unedited_and_server_timestamped(self):
        verified = self.verify_schedule()
        self.assertEqual(verified["comment_id"], 11)
        self.assertEqual(verified["created_at_utc"], "2026-12-02T18:05:00+00:00")
        self.assertEqual(verified["payload_sha256"], hashlib.sha256(canonical(verified["payload"])).hexdigest())
        bad_author = schedule_comment()
        bad_author["user"] = {"login": "someone-else"}
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "author"):
            self.verify_schedule(bad_author)
        edited = schedule_comment()
        edited["updated_at"] = "2026-12-02T18:06:00Z"
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "edited"):
            self.verify_schedule(edited)
        wrong_issue = schedule_comment()
        wrong_issue["issue_url"] = "https://api.github.com/repos/other/repo/issues/777"
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "another issue"):
            self.verify_schedule(wrong_issue)

    def test_schedule_server_time_is_authoritative_not_caller_response_clock(self):
        before_client_observation = schedule_comment(created_at="2026-12-02T17:59:59Z")
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "cannot be later than the GitHub server witness"):
            self.verify_schedule(before_client_observation)

        # A caller-supplied observation clock can predate the source witness;
        # it is explicitly not treated as server-time evidence.
        caller_time_before_source = "2026-12-02T16:59:59Z"
        payload = witness.build_schedule_witness_payload(
            self.request, self.response, target_game_id="740916",
            response_received_at_utc=caller_time_before_source,
            source_witness=self.source, repository=REPOSITORY, issue_number=ISSUE,
        )
        self.assertEqual(payload["client_observed_at_utc"], "2026-12-02T16:59:59+00:00")
        self.assertIs(payload["client_observation_is_server_attested"], False)
        verified = self.verify_schedule(
            schedule_comment(payload=payload),
            response_received_at_utc=caller_time_before_source,
        )
        self.assertEqual(verified["created_at_utc"], "2026-12-02T18:05:00+00:00")

    def test_schedule_witness_after_kickoff_is_rejected_even_if_client_clock_is_early(self):
        after_kickoff = schedule_comment(created_at="2026-12-03T20:00:01Z")
        with self.assertRaises(witness.ScheduleWitnessError):
            self.verify_schedule(after_kickoff)

    def test_caller_observation_after_schedule_server_time_is_rejected(self):
        caller_time_after_comment = "2026-12-02T18:06:00Z"
        payload = witness.build_schedule_witness_payload(
            self.request, self.response, target_game_id="740916",
            response_received_at_utc=caller_time_after_comment,
            source_witness=self.source, repository=REPOSITORY, issue_number=ISSUE,
        )
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "cannot be later than the GitHub server witness"):
            self.verify_schedule(
                schedule_comment(payload=payload),
                response_received_at_utc=caller_time_after_comment,
            )

    def test_create_schedule_witness_posts_only_hashes_then_rereads_owner_comment(self):
        session = FakeGitHubSession([source_comment()])
        result = witness.create_schedule_witness(
            session,
            token="test-token",
            repository=REPOSITORY,
            issue_number=ISSUE,
            expected_author=AUTHOR,
            source_witness_comment_id=10,
            source_manifest_sha256=MANIFEST_SHA,
            source_target_fixture=SOURCE_FIXTURE,
            request_body=self.request,
            response_body=self.response,
            target_game_id="740916",
            response_received_at_utc=RESPONSE_RECEIVED,
        )
        self.assertEqual(result["comment_id"], 11)
        self.assertEqual(len(session.posts), 1)
        posted_body = session.posts[0][1]["body"]
        self.assertIn(hashlib.sha256(self.response).hexdigest(), posted_body)
        self.assertIn("Manchester City", posted_body)
        self.assertNotIn("prices", posted_body)
        self.assertNotIn(self.response.decode("utf-8"), posted_body)

    def test_source_schedule_quote_order_passes_only_when_quote_capture_follows_schedule(self):
        schedule = self.verify_schedule()
        quote = quote_witness(self.source, schedule=schedule)
        result = witness.verify_source_schedule_quote_order(
            self.source,
            schedule,
            quote,
            [{"captured_at_utc": "2026-12-02T19:05:00Z"}],
            kickoff_utc=KICKOFF,
        )
        self.assertTrue(result["source_before_schedule_server_time_attested"])
        self.assertTrue(result["schedule_before_quote_server_time_attested"])
        self.assertFalse(result["quote_receipt_eligible_for_evaluation"])
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "outside the schedule-witnessed"):
            witness.verify_source_schedule_quote_order(
                self.source,
                schedule,
                quote,
                [{"captured_at_utc": "2026-12-02T18:04:59Z"}],
                kickoff_utc=KICKOFF,
            )

    def _capture_wrapper_setup(self, *, schedule_created=SCHEDULE_CREATED, captured_at="2026-12-02T19:05:00Z"):
        source = self.source
        payload = schedule_payload(source)
        source_row = source_comment()
        schedule_row = schedule_comment(created_at=schedule_created, payload=payload)
        github = FakeGitHubSession([source_row, schedule_row])
        fixture = {
            "game_id": "740916",
            "home_team_id": "MNC-ID",
            "away_team_id": "ARS-ID",
            "kickoff_utc": KICKOFF,
        }
        receipt = {
            "game_id": "prior-match-001",
            "target_game_id": "740916",
            "target_home_team_id": "MNC-ID",
            "target_away_team_id": "ARS-ID",
            "quote_time_utc": QUOTE_TIME,
            "target_kickoff_utc": KICKOFF,
        }
        digests = {"manifest_sha256": MANIFEST_SHA}
        fake_result = {
            "books": [{"captured_at_utc": captured_at}],
            "private_capture": {"bundle_path": "/private/quote"},
            "source_bundle_attestation": {},
        }
        return github, fixture, receipt, digests, fake_result

    def test_schedule_witness_after_requested_quote_time_blocks_before_provider(self):
        github, fixture, receipt, digests, fake_result = self._capture_wrapper_setup(
            schedule_created="2026-12-02T20:01:00Z"
        )
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "source"
            destination = Path(temp) / "quotes"
            with (
                patch.object(source_bundle.source_capture, "_reject_quote_directory_inside_source", return_value=(bundle, destination)),
                patch.object(source_bundle.source_capture, "_load_verified_source_receipt", return_value=(receipt, digests)),
                patch.object(source_bundle.source_capture, "_target_fixture_from_source", return_value=fixture),
                patch.object(source_bundle, "capture_strikerapi_at_time_from_verified_source_bundle") as capture,
            ):
                with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "must precede the requested quote time"):
                    source_bundle.capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(
                        bundle, "prior-match-001",
                        schedule_request_body=self.request,
                        schedule_response_body=self.response,
                        schedule_response_received_at_utc=RESPONSE_RECEIVED,
                        source_witness_comment_id=10,
                        schedule_witness_comment_id=11,
                        github_token="test-token",
                        github_session=github,
                        repository=REPOSITORY,
                        issue_number=ISSUE,
                        expected_author=AUTHOR,
                        api_key="test-key",
                        private_dir=destination,
                        session=object(),
                    )
            capture.assert_not_called()

    def test_non_owner_github_token_blocks_before_provider_capture(self):
        github, fixture, receipt, digests, fake_result = self._capture_wrapper_setup()
        github.user_login = "github-actions[bot]"
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "source"
            destination = Path(temp) / "quotes"
            with (
                patch.object(source_bundle.source_capture, "_reject_quote_directory_inside_source", return_value=(bundle, destination)),
                patch.object(source_bundle.source_capture, "_load_verified_source_receipt", return_value=(receipt, digests)),
                patch.object(source_bundle.source_capture, "_target_fixture_from_source", return_value=fixture),
                patch.object(source_bundle, "capture_strikerapi_at_time_from_verified_source_bundle") as capture,
            ):
                with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "repository owner"):
                    source_bundle.capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(
                        bundle, "prior-match-001",
                        schedule_request_body=self.request,
                        schedule_response_body=self.response,
                        schedule_response_received_at_utc=RESPONSE_RECEIVED,
                        source_witness_comment_id=10,
                        schedule_witness_comment_id=11,
                        github_token="test-actions-token",
                        github_session=github,
                        repository=REPOSITORY,
                        issue_number=ISSUE,
                        expected_author=AUTHOR,
                        api_key="test-key",
                        private_dir=destination,
                        session=object(),
                    )
            capture.assert_not_called()

    def test_witnessed_capture_uses_projected_fixture_and_marks_receipt_ineligible(self):
        github, fixture, receipt, digests, fake_result = self._capture_wrapper_setup()
        source_archive_sha = "d" * 64
        fake_result["private_capture"]["bundle_path"] = "/private/quote"
        fake_result["source_bundle_attestation"] = {
            "source_bundle_archive_sha256": source_archive_sha,
        }
        books = fake_result["books"]
        manifest = {
            "game_id": "740916",
            "target_kickoff_utc": KICKOFF,
            "source_archive_sha256": source_archive_sha,
            "fixture_identity_binding": {
                "fixture_identity_payload": {
                    "game_id": "740916",
                    "home_team_id": "MNC-ID",
                    "away_team_id": "ARS-ID",
                    "kickoff_utc": KICKOFF,
                },
            },
        }
        validated = {
            "game_id": "740916",
            "target_kickoff_utc": KICKOFF,
            "books": books,
            "source_receipt": {
                "source_archive_sha256": source_archive_sha,
                "source_before_every_book_capture": True,
            },
            "target_outcomes_read": False,
            "evaluation_gate_open": False,
            "eligible_for_frozen_prospective_cohort": False,
            "no_bet": True,
        }
        manifest_bytes = json.dumps(
            manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode("utf-8")
        validated_bytes = json.dumps(
            validated, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode("utf-8")
        quote_digests = {
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "validated_projection_sha256": hashlib.sha256(validated_bytes).hexdigest(),
            "source_archive_sha256": source_archive_sha,
        }
        quote_witness_result = {
            "comment_id": 12,
            "created_at_utc": "2026-12-02T19:10:00+00:00",
            "payload_sha256": "e" * 64,
            "proof": {
                "source_before_schedule_server_time_attested": True,
                "schedule_before_quote_server_time_attested": True,
                "quote_receipt_eligible_for_evaluation": False,
            },
        }

        def read_quote_file(path, *, max_bytes):
            return {
                "manifest.json": manifest_bytes,
                "validated.json": validated_bytes,
            }[Path(path).name]

        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "source"
            destination = Path(temp) / "quotes"
            with (
                patch.object(source_bundle.source_capture, "_reject_quote_directory_inside_source", return_value=(bundle, destination)),
                patch.object(source_bundle.source_capture, "_load_verified_source_receipt", return_value=(receipt, digests)),
                patch.object(source_bundle.source_capture, "_target_fixture_from_source", return_value=fixture),
                patch.object(source_bundle, "capture_strikerapi_at_time_from_verified_source_bundle", return_value=fake_result) as capture,
                patch.object(source_bundle, "verify_private_at_time_quote_bundle", return_value=quote_digests) as verify_quote,
                patch.object(source_bundle.source_capture, "_read_regular_file", side_effect=read_quote_file),
                patch.object(source_bundle.schedule_witness, "create_quote_bundle_witness", return_value=quote_witness_result) as create_quote_witness,
            ):
                result = source_bundle.capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(
                    bundle, "prior-match-001",
                    schedule_request_body=self.request,
                    schedule_response_body=self.response,
                    schedule_response_received_at_utc=RESPONSE_RECEIVED,
                    source_witness_comment_id=10,
                    schedule_witness_comment_id=11,
                    github_token="test-token",
                    github_session=github,
                    repository=REPOSITORY,
                    issue_number=ISSUE,
                    expected_author=AUTHOR,
                    api_key="test-key",
                    private_dir=destination,
                    session=object(),
                )
            _, kwargs = capture.call_args
            self.assertEqual(kwargs["scheduled_fixture"]["home_team_abbrev"], "MNC")
            self.assertEqual(kwargs["scheduled_fixture"]["away_team_abbrev"], "ARS")
            verify_quote.assert_called_once_with(Path("/private/quote"))
            create_quote_witness.assert_called_once()
            quote_kwargs = create_quote_witness.call_args.kwargs
            self.assertEqual(quote_kwargs["quote_manifest_sha256"], quote_digests["manifest_sha256"])
            self.assertEqual(quote_kwargs["quote_source_archive_sha256"], source_archive_sha)
            self.assertEqual(quote_kwargs["quote_snapshots"], [{"captured_at_utc": books[0]["captured_at_utc"]}])
            self.assertTrue(result["source_bundle_attestation"]["schedule_witness_authenticated"])
            self.assertTrue(result["source_bundle_attestation"]["schedule_witness_precedes_all_quote_captures"])
            self.assertTrue(result["source_bundle_attestation"]["quote_witness_authenticated"])
            self.assertTrue(result["source_bundle_attestation"]["quote_bundle_server_time_attested"])
            self.assertEqual(result["source_bundle_attestation"]["quote_witness_comment_id"], 12)
            self.assertFalse(result["source_bundle_attestation"]["quote_receipt_eligible_for_evaluation"])


    def test_witnessed_capture_fails_closed_before_quote_witness_when_private_bundle_reverification_fails(self):
        github, fixture, receipt, digests, fake_result = self._capture_wrapper_setup()
        fake_result["private_capture"]["bundle_path"] = "/private/quote"
        fake_result["source_bundle_attestation"] = {
            "source_bundle_archive_sha256": "d" * 64,
        }
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "source"
            destination = Path(temp) / "quotes"
            with (
                patch.object(source_bundle.source_capture, "_reject_quote_directory_inside_source", return_value=(bundle, destination)),
                patch.object(source_bundle.source_capture, "_load_verified_source_receipt", return_value=(receipt, digests)),
                patch.object(source_bundle.source_capture, "_target_fixture_from_source", return_value=fixture),
                patch.object(source_bundle, "capture_strikerapi_at_time_from_verified_source_bundle", return_value=fake_result),
                patch.object(source_bundle, "verify_private_at_time_quote_bundle", side_effect=ValueError("bad quote bundle")),
                patch.object(source_bundle.schedule_witness, "create_quote_bundle_witness") as create_quote_witness,
            ):
                with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "failed exact re-verification after capture"):
                    source_bundle.capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(
                        bundle, "prior-match-001",
                        schedule_request_body=self.request,
                        schedule_response_body=self.response,
                        schedule_response_received_at_utc=RESPONSE_RECEIVED,
                        source_witness_comment_id=10,
                        schedule_witness_comment_id=11,
                        github_token="test-token",
                        github_session=github,
                        repository=REPOSITORY,
                        issue_number=ISSUE,
                        expected_author=AUTHOR,
                        api_key="test-key",
                        private_dir=destination,
                        session=object(),
                    )
            create_quote_witness.assert_not_called()

    def test_quote_capture_not_after_schedule_witness_is_rejected(self):
        github, fixture, receipt, digests, fake_result = self._capture_wrapper_setup(
            captured_at="2026-12-02T18:04:59Z"
        )
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "source"
            destination = Path(temp) / "quotes"
            with (
                patch.object(source_bundle.source_capture, "_reject_quote_directory_inside_source", return_value=(bundle, destination)),
                patch.object(source_bundle.source_capture, "_load_verified_source_receipt", return_value=(receipt, digests)),
                patch.object(source_bundle.source_capture, "_target_fixture_from_source", return_value=fixture),
                patch.object(source_bundle, "capture_strikerapi_at_time_from_verified_source_bundle", return_value=fake_result) as capture,
            ):
                with self.assertRaisesRegex(source_bundle.AtTimeSourceBundleError, "private quote bundle is retained"):
                    source_bundle.capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(
                        bundle, "prior-match-001",
                        schedule_request_body=self.request,
                        schedule_response_body=self.response,
                        schedule_response_received_at_utc=RESPONSE_RECEIVED,
                        source_witness_comment_id=10,
                        schedule_witness_comment_id=11,
                        github_token="test-token",
                        github_session=github,
                        repository=REPOSITORY,
                        issue_number=ISSUE,
                        expected_author=AUTHOR,
                        api_key="test-key",
                        private_dir=destination,
                        session=object(),
                    )
            capture.assert_called_once()


class QuoteBundleWitnessTests(unittest.TestCase):
    def setUp(self):
        self.source = verified_source()
        self.schedule = witness.verify_schedule_witness_comment(
            schedule_comment(),
            request_body(),
            response_body(),
            target_game_id="740916",
            response_received_at_utc=RESPONSE_RECEIVED,
            source_witness=self.source,
            repository=REPOSITORY,
            issue_number=ISSUE,
            expected_author=AUTHOR,
        )

    def create(self, *, server_time="2026-12-02T19:10:00Z", snapshots=None):
        session = FakeGitHubSession(
            [source_comment(), schedule_comment()],
            new_comment_time=server_time,
        )
        result = witness.create_quote_bundle_witness(
            session,
            token="test-token",
            repository=REPOSITORY,
            issue_number=ISSUE,
            expected_author=AUTHOR,
            source_witness_comment_id=10,
            source_manifest_sha256=MANIFEST_SHA,
            source_target_fixture=SOURCE_FIXTURE,
            schedule_witness_comment_id=11,
            schedule_request_body=request_body(),
            schedule_response_body=response_body(),
            schedule_response_received_at_utc=RESPONSE_RECEIVED,
            target_game_id="740916",
            quote_manifest_sha256="c" * 64,
            quote_source_archive_sha256="d" * 64,
            quote_snapshots=snapshots or [{"captured_at_utc": "2026-12-02T19:05:00Z"}],
            kickoff_utc=KICKOFF,
        )
        return session, result

    def test_quote_witness_posts_only_manifest_hashes_and_rechecks_full_time_order(self):
        session, result = self.create()
        self.assertEqual(result["comment_id"], 12)
        self.assertTrue(result["proof"]["source_before_schedule_server_time_attested"])
        self.assertTrue(result["proof"]["schedule_before_quote_server_time_attested"])
        self.assertFalse(result["proof"]["quote_receipt_eligible_for_evaluation"])
        body = session.posts[0][1]["body"]
        self.assertIn("c" * 64, body)
        self.assertIn("d" * 64, body)
        self.assertIn('"schedule_witness_comment_id":11', body)
        self.assertNotIn("test-token", body)
        self.assertNotIn("prices", body)
        self.assertNotIn("home_goals", body)
        self.assertNotIn(response_body().decode("utf-8"), body)

    def test_quote_witness_server_time_must_follow_every_provider_capture(self):
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "outside the schedule-witnessed"):
            self.create(server_time="2026-12-02T19:04:59Z")

    def test_quote_witness_server_time_must_precede_kickoff(self):
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "source < schedule < quote bundle < kickoff"):
            self.create(server_time="2026-12-03T20:00:01Z")

    def test_quote_witness_requires_at_least_one_strictly_post_schedule_capture(self):
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "outside the schedule-witnessed"):
            self.create(snapshots=[{"captured_at_utc": "2026-12-02T18:05:00Z"}])

    def test_quote_witness_comment_rejects_edits_and_wrong_author(self):
        _, result = self.create()
        valid = {
            "id": result["comment_id"],
            "user": {"login": AUTHOR},
            "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
            "created_at": result["created_at_utc"],
            "updated_at": result["created_at_utc"],
            "body": witness.render_quote_witness_body(result["payload"]),
        }
        edited = dict(valid)
        edited["updated_at"] = "2026-12-02T19:11:00Z"
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "edited"):
            witness.verify_quote_witness_comment(
                edited,
                source_witness=self.source,
                schedule_witness=self.schedule,
                quote_manifest_sha256="c" * 64,
                quote_source_archive_sha256="d" * 64,
                target_fixture=SOURCE_FIXTURE,
                repository=REPOSITORY,
                issue_number=ISSUE,
                expected_author=AUTHOR,
            )
        wrong_author = dict(valid)
        wrong_author["user"] = {"login": "not-the-owner"}
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "author"):
            witness.verify_quote_witness_comment(
                wrong_author,
                source_witness=self.source,
                schedule_witness=self.schedule,
                quote_manifest_sha256="c" * 64,
                quote_source_archive_sha256="d" * 64,
                target_fixture=SOURCE_FIXTURE,
                repository=REPOSITORY,
                issue_number=ISSUE,
                expected_author=AUTHOR,
            )


    def test_source_or_schedule_comment_edit_after_quote_post_invalidates_final_proof(self):
        class EditSourceOnQuotePost(FakeGitHubSession):
            def post(self, url, *, json, **kwargs):
                self.comments[10]["updated_at"] = "2026-12-02T19:11:00Z"
                return super().post(url, json=json, **kwargs)

        session = EditSourceOnQuotePost(
            [source_comment(), schedule_comment()],
            new_comment_time="2026-12-02T19:10:00Z",
        )
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "edited"):
            witness.create_quote_bundle_witness(
                session,
                token="test-token",
                repository=REPOSITORY,
                issue_number=ISSUE,
                expected_author=AUTHOR,
                source_witness_comment_id=10,
                source_manifest_sha256=MANIFEST_SHA,
                source_target_fixture=SOURCE_FIXTURE,
                schedule_witness_comment_id=11,
                schedule_request_body=request_body(),
                schedule_response_body=response_body(),
                schedule_response_received_at_utc=RESPONSE_RECEIVED,
                target_game_id="740916",
                quote_manifest_sha256="c" * 64,
                quote_source_archive_sha256="d" * 64,
                quote_snapshots=[{"captured_at_utc": "2026-12-02T19:05:00Z"}],
                kickoff_utc=KICKOFF,
            )

    def test_quote_order_requires_exact_schedule_witness_reference(self):
        quote = quote_witness(self.source, schedule=self.schedule)
        payload = dict(quote["payload"])
        payload["schedule_witness_comment_id"] = 999
        quote["payload"] = payload
        quote["payload_sha256"] = hashlib.sha256(canonical(payload)).hexdigest()
        with self.assertRaisesRegex(witness.ScheduleWitnessError, "exact schedule witness"):
            witness.verify_source_schedule_quote_order(
                self.source,
                self.schedule,
                quote,
                [{"captured_at_utc": "2026-12-02T19:05:00Z"}],
                kickoff_utc=KICKOFF,
            )



if __name__ == "__main__":
    unittest.main()
