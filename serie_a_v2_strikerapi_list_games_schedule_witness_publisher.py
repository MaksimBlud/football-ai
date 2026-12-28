"""Manual-only publisher for a SHA-bound, server-timestamped V2 schedule witness.

Consumes an already captured private list_games bundle. It makes GitHub API
reads and, only with the explicit publish=True/--publish gate, one hash-only
issue-comment write. It never calls StrikerAPI, Supabase, odds, or model code.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import requests

import serie_a_v2_strikerapi_list_games_capture as list_capture
import serie_a_v2_strikerapi_schedule_witness as schedule_witness
import serie_a_v2_strikerapi_target_quote_capture as source_capture

REPOSITORY = "MaksimBlud/football-ai"
SCHEMA_VERSION = "MARKET_ANCHOR_V2_SCHEDULE_WITNESS_PUBLISHER_V1"


class ScheduleWitnessPublisherError(ValueError):
    """Raised when a private schedule bundle cannot be safely witnessed."""


def _utc(value: Any, label: str) -> datetime:
    try:
        return schedule_witness._utc(value, label)
    except Exception as exc:
        raise ScheduleWitnessPublisherError(
            f"{label} must be a timezone-aware ISO-8601 value"
        ) from exc


def _read_manifest(bundle: Path, expected_sha256: str) -> dict[str, Any]:
    try:
        raw = source_capture._read_regular_file(
            bundle / "manifest.json",
            max_bytes=list_capture.MAX_MANIFEST_BYTES,
        )
    except Exception as exc:
        raise ScheduleWitnessPublisherError(
            "private schedule manifest could not be safely re-read"
        ) from exc
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ScheduleWitnessPublisherError(
            "private schedule manifest changed after bundle verification"
        )
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ScheduleWitnessPublisherError(
            "private schedule manifest is not valid UTF-8 JSON"
        ) from exc
    if not isinstance(value, dict):
        raise ScheduleWitnessPublisherError(
            "private schedule manifest must be a JSON object"
        )
    return value


def _verify_publisher_identity(
    github_session: Any,
    github_token: str,
    expected_author: str,
) -> None:
    """Fail before any comment write unless the token authenticates as the repo owner."""
    url = f"{schedule_witness.API_BASE}/user"
    headers = {
        "Authorization": f"Bearer {github_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    response = None
    try:
        response = github_session.get(
            url,
            headers=headers,
            timeout=(5, 20),
            allow_redirects=False,
        )
        if (
            getattr(response, "status_code", None) != 200
            or getattr(response, "history", None)
            or getattr(response, "url", url) != url
        ):
            raise ScheduleWitnessPublisherError(
                "GitHub token identity endpoint did not return HTTP 200 without redirects"
            )
        response_headers = getattr(response, "headers", {})
        if not hasattr(response_headers, "items"):
            raise ScheduleWitnessPublisherError(
                "GitHub token identity response headers are malformed"
            )
        content_type = ""
        for key, value in response_headers.items():
            if str(key).casefold() == "content-type":
                content_type = str(value).split(";", 1)[0].strip().casefold()
                break
        if content_type != "application/json":
            raise ScheduleWitnessPublisherError(
                "GitHub token identity response must be JSON"
            )
        try:
            payload = response.json()
        except Exception as exc:
            raise ScheduleWitnessPublisherError(
                "GitHub token identity response is invalid JSON"
            ) from exc
        if not isinstance(payload, dict) or not isinstance(payload.get("login"), str):
            raise ScheduleWitnessPublisherError(
                "GitHub token identity response lacks a login"
            )
        if payload["login"].casefold() != expected_author.casefold():
            raise ScheduleWitnessPublisherError(
                "GitHub token is not authenticated as the repository owner; no comment was posted"
            )
    except ScheduleWitnessPublisherError:
        raise
    except Exception as exc:
        raise ScheduleWitnessPublisherError(
            "GitHub token identity could not be verified; no comment was posted"
        ) from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass


def publish_schedule_witness_from_private_capture(
    schedule_bundle_path: str | Path,
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    source_witness_comment_id: int,
    github_token: str,
    repository: str,
    issue_number: int,
    expected_author: str,
    github_session: Any,
    publish: bool = False,
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
) -> dict[str, Any]:
    """Validate a private schedule capture and optionally publish its hash witness.

    Dry-run is the default. Publishing creates exactly one GitHub issue comment
    containing only request/response SHA-256 digests, source-witness linkage,
    and the outcome-blind fixture identity. Raw schedule bytes remain private.
    """
    if repository != REPOSITORY:
        raise ScheduleWitnessPublisherError("repository is outside the frozen V2 scope")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleWitnessPublisherError("issue_number must be a positive integer")
    if type(source_witness_comment_id) is not int or source_witness_comment_id <= 0:
        raise ScheduleWitnessPublisherError(
            "source_witness_comment_id must be a positive integer"
        )
    if isinstance(source_game_id, bool) or not isinstance(source_game_id, (str, int)):
        raise ScheduleWitnessPublisherError("source_game_id must be a string or integer")
    if not str(source_game_id).strip():
        raise ScheduleWitnessPublisherError("source_game_id must be non-empty")
    if not isinstance(expected_author, str) or expected_author.casefold() != repository.split("/", 1)[0].casefold():
        raise ScheduleWitnessPublisherError("expected_author must be the repository owner")
    if not isinstance(github_token, str) or not github_token.strip() or "\r" in github_token or "\n" in github_token:
        raise ScheduleWitnessPublisherError("an explicit GitHub token is required")
    if not callable(getattr(github_session, "get", None)):
        raise ScheduleWitnessPublisherError("an explicit GitHub session with get() is required")
    if type(publish) is not bool:
        raise ScheduleWitnessPublisherError("publish must be an explicit boolean")

    bundle = Path(schedule_bundle_path).expanduser()
    try:
        verified = list_capture.verify_private_list_games_schedule_bundle(bundle)
    except Exception as exc:
        raise ScheduleWitnessPublisherError(
            "private list_games bundle failed exact SHA and outcome-blind re-verification"
        ) from exc
    manifest = _read_manifest(bundle, str(verified.get("manifest_sha256", "")))

    if (
        str(manifest.get("source_game_id", "")).strip() != str(source_game_id).strip()
        or manifest.get("source_witness_comment_id") != source_witness_comment_id
        or manifest.get("source_bundle_manifest_sha256")
        != verified.get("source_bundle_manifest_sha256")
        or manifest.get("source_witness_payload_sha256")
        != verified.get("source_witness_payload_sha256")
        or verified.get("source_witness_comment_id") != source_witness_comment_id
    ):
        raise ScheduleWitnessPublisherError(
            "schedule bundle source game, source witness ID or source SHA differs from the explicit inputs"
        )

    try:
        context = list_capture._source_context(
            source_bundle_path,
            source_game_id,
            source_witness_comment_id=source_witness_comment_id,
            github_token=github_token,
            github_session=github_session,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            private_dir=bundle.parent,
        )
    except Exception as exc:
        raise ScheduleWitnessPublisherError(
            "source bundle or owner-authored source witness failed re-verification"
        ) from exc

    source_digests = context.get("source_digests")
    source_witness = context.get("source_witness")
    source_fixture = context.get("source_fixture")
    if (
        not isinstance(source_digests, dict)
        or source_digests.get("manifest_sha256")
        != manifest.get("source_bundle_manifest_sha256")
        or not isinstance(source_witness, dict)
        or source_witness.get("comment_id") != source_witness_comment_id
        or source_witness.get("payload_sha256")
        != manifest.get("source_witness_payload_sha256")
        or not isinstance(source_fixture, dict)
        or not list_capture._same_source_fixture(
            source_fixture, manifest.get("source_target_fixture", {})
        )
    ):
        raise ScheduleWitnessPublisherError(
            "re-verified source bundle/witness does not match the private schedule capture"
        )

    request_body = verified.get("request_body")
    response_body = verified.get("response_body")
    if not isinstance(request_body, bytes) or not isinstance(response_body, bytes):
        raise ScheduleWitnessPublisherError(
            "verified private schedule capture did not return exact raw bytes"
        )

    response_received = _utc(
        manifest.get("response_received_at_utc"),
        "schedule response receipt time",
    )
    quote_time = _utc(manifest.get("quote_time_utc"), "requested quote time")
    kickoff = _utc(manifest.get("target_kickoff_utc"), "target kickoff")
    source_witness_time = _utc(
        source_witness.get("created_at_utc"),
        "source witness server time",
    )
    if not source_witness_time < response_received < quote_time < kickoff:
        raise ScheduleWitnessPublisherError(
            "source witness, schedule response, quote and kickoff are not strictly ordered"
        )

    try:
        payload = schedule_witness.build_schedule_witness_payload(
            request_body,
            response_body,
            target_game_id=source_game_id,
            response_received_at_utc=response_received,
            source_witness=source_witness,
            repository=repository,
            issue_number=issue_number,
        )
        payload_sha256 = hashlib.sha256(
            schedule_witness._canonical(payload)
        ).hexdigest()
    except Exception as exc:
        raise ScheduleWitnessPublisherError(
            "schedule witness payload could not be built from exact private bytes"
        ) from exc

    try:
        local_now = _utc(clock(), "local pre-publication clock")
    except Exception as exc:
        raise ScheduleWitnessPublisherError("publication clock is invalid") from exc
    local_clock_before_quote = local_now < quote_time

    base_report = {
        "schema_version": SCHEMA_VERSION,
        "status": (
            "READY_TO_PUBLISH"
            if local_clock_before_quote
            else "QUOTE_WINDOW_ALREADY_PASSED_LOCALLY"
        ),
        "published": False,
        "publisher_identity_verified": False,
        "schedule_witness_comment_id": None,
        "schedule_witness_created_at_utc": None,
        "schedule_witness_payload_sha256": payload_sha256,
        "request_sha256": verified["request_sha256"],
        "response_sha256": verified["response_sha256"],
        "source_bundle_manifest_sha256": source_digests["manifest_sha256"],
        "source_witness_comment_id": source_witness_comment_id,
        "quote_time_utc": quote_time.isoformat(),
        "target_kickoff_utc": kickoff.isoformat(),
        "target_fixture": verified["schedule_fixture"],
        "local_clock_before_quote": local_clock_before_quote,
        "local_clock_server_attested": False,
        "server_schedule_witness_before_quote": False,
        "quote_capture_allowed": False,
        "evaluation_eligible": False,
        "target_outcomes_read": False,
        "target_market_data_read": False,
        "provider_requests": 0,
        "supabase_writes": 0,
        "no_bet": True,
    }
    if not publish:
        return base_report
    if not local_clock_before_quote:
        raise ScheduleWitnessPublisherError(
            "local clock says the requested quote time has passed; no GitHub comment was posted"
        )
    if not callable(getattr(github_session, "post", None)):
        raise ScheduleWitnessPublisherError(
            "an explicit GitHub session with post() is required for publication"
        )

    _verify_publisher_identity(github_session, github_token, expected_author)
    try:
        published = schedule_witness.create_schedule_witness(
            github_session,
            token=github_token,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            source_witness_comment_id=source_witness_comment_id,
            source_manifest_sha256=source_digests["manifest_sha256"],
            source_target_fixture=source_fixture,
            request_body=request_body,
            response_body=response_body,
            target_game_id=source_game_id,
            response_received_at_utc=response_received,
        )
    except Exception as exc:
        raise ScheduleWitnessPublisherError(
            "GitHub schedule witness was not successfully published and re-read"
        ) from exc

    if (
        not isinstance(published, dict)
        or published.get("payload") != payload
        or published.get("payload_sha256") != payload_sha256
    ):
        raise ScheduleWitnessPublisherError(
            "published GitHub witness differs from the exact preflight payload"
        )
    server_created = _utc(
        published.get("created_at_utc"),
        "GitHub schedule witness server time",
    )
    if not server_created < kickoff:
        raise ScheduleWitnessPublisherError(
            "GitHub schedule witness server time is not before kickoff"
        )
    before_quote = server_created < quote_time
    return {
        **base_report,
        "status": (
            "PUBLISHED_AND_VERIFIED_FOR_QUOTE"
            if before_quote
            else "PUBLISHED_BUT_TOO_LATE_FOR_QUOTE"
        ),
        "published": True,
        "publisher_identity_verified": True,
        "schedule_witness_comment_id": published["comment_id"],
        "schedule_witness_created_at_utc": server_created.isoformat(),
        "server_schedule_witness_before_quote": before_quote,
        "quote_capture_allowed": before_quote,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schedule-bundle", type=Path, required=True)
    parser.add_argument("--source-bundle", type=Path, required=True)
    parser.add_argument("--source-game-id", required=True)
    parser.add_argument("--source-witness-comment-id", type=int, required=True)
    parser.add_argument("--issue-number", type=int, required=True)
    parser.add_argument("--repository", default=REPOSITORY)
    parser.add_argument("--expected-author", default="MaksimBlud")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required to re-read the source witness")
    session = requests.Session()
    try:
        report = publish_schedule_witness_from_private_capture(
            args.schedule_bundle,
            args.source_bundle,
            args.source_game_id,
            source_witness_comment_id=args.source_witness_comment_id,
            github_token=token,
            repository=args.repository,
            issue_number=args.issue_number,
            expected_author=args.expected_author,
            github_session=session,
            publish=args.publish,
        )
    finally:
        session.close()
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
