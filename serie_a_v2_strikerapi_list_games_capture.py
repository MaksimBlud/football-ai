"""Manual-only, outcome-blind private StrikerAPI list_games capture for original V2.

The client verifies the frozen get_game source bundle and its owner-authored
server-time witness before making one explicitly requested list_games call.
It shares the process-local free-tier limiter with get_game/get_line_at_time.
Raw schedule bytes remain in an owner-only local bundle. No workflow invokes
this module; it performs no Supabase writes, quote request, inference or upload.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

import serie_a_v2_strikerapi_schedule_witness as schedule_witness
import serie_a_v2_strikerapi_target_quote_capture as source_capture
from serie_a_v2_strikerapi_rate_limit import (
    DEFAULT_STRIKERAPI_RATE_LIMITER,
    StrikerApiRateLimiter,
)

API_URL = "https://mcp.strikerapi.com/v1/list_games"
API_PATH = "/v1/list_games"
SCHEMA_VERSION = "MARKET_ANCHOR_V2_STRIKERAPI_PRIVATE_LIST_GAMES_CAPTURE_V1"
REQUEST_TIMEOUT = (5, 20)
READ_CHUNK_BYTES = 64 * 1024
MAX_REQUEST_BYTES = schedule_witness.MAX_REQUEST_BYTES
MAX_RESPONSE_BYTES = schedule_witness.MAX_RESPONSE_BYTES
MAX_MANIFEST_BYTES = 64 * 1024
MAX_SOURCE_AGE_SECONDS = 24 * 60 * 60
LIST_GAMES_CREDITS = 2
MANIFEST_FILES = frozenset({"request.json", "response.json", "manifest.json"})
MANIFEST_FIELDS = frozenset({
    "schema_version",
    "kind",
    "endpoint_url",
    "endpoint_path",
    "request_contract",
    "request_sha256",
    "response_sha256",
    "source_bundle_manifest_sha256",
    "source_game_id",
    "source_witness_comment_id",
    "source_witness_payload_sha256",
    "source_witness_created_at_utc",
    "source_captured_at_utc",
    "quote_time_utc",
    "target_kickoff_utc",
    "request_started_at_utc",
    "response_received_at_utc",
    "source_target_fixture",
    "scheduled_target_fixture",
    "request_cost_credits",
    "clock_attestation",
    "target_outcomes_read",
    "target_market_data_read",
    "aggregate_completed_match_summary_checked",
    "evaluation_eligible",
    "no_bet",
})


class ListGamesCaptureError(ValueError):
    """Raised when an outcome-blind scheduled fixture page cannot be captured safely."""


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _utc(value: Any, label: str) -> datetime:
    try:
        return source_capture._utc(value, label)
    except Exception as exc:
        raise ListGamesCaptureError(f"{label} must be a timezone-aware ISO-8601 value") from exc


def _clock_now(clock: Callable[[], datetime]) -> datetime:
    try:
        value = clock()
    except Exception as exc:
        raise ListGamesCaptureError("capture clock failed") from exc
    if not isinstance(value, datetime):
        raise ListGamesCaptureError("capture clock must return a datetime")
    return _utc(value, "capture clock")


def _header(headers: Mapping[str, Any], name: str) -> str:
    for key, value in headers.items():
        if str(key).casefold() == name.casefold():
            return str(value).strip()
    return ""


def _request_body(
    *,
    limit: int,
    offset: int,
    team_id: str,
    kickoff_utc: Any,
) -> bytes:
    if type(limit) is not int or not 1 <= limit <= schedule_witness.MAX_LIST_GAMES_LIMIT:
        raise ListGamesCaptureError("limit must be an integer from 1 through 200")
    if type(offset) is not int or offset < 0:
        raise ListGamesCaptureError("offset must be a non-negative integer")
    if not isinstance(team_id, str) or not team_id.strip() or "\r" in team_id or "\n" in team_id:
        raise ListGamesCaptureError("target home team ID must be a non-empty single-line string")
    kickoff = _utc(kickoff_utc, "target kickoff")
    request = {
        "league": "seriea",
        "season": schedule_witness.TARGET_SEASON,
        "stage": "league",
        "status": "scheduled",
        "team": team_id.strip(),
        "date": kickoff.date().isoformat(),
        "limit": limit,
        "offset": offset,
    }
    body = schedule_witness._canonical(request)
    if len(body) > MAX_REQUEST_BYTES:
        raise ListGamesCaptureError("canonical list_games request exceeds the fixed size limit")
    return body


def _verify_prepared_request(response: Any, request_body: bytes, api_key: str) -> None:
    prepared = getattr(response, "request", None)
    if prepared is None:
        raise ListGamesCaptureError("response lacks the actual prepared HTTP request")
    if (
        getattr(prepared, "method", None) != "POST"
        or getattr(prepared, "url", None) != API_URL
        or getattr(prepared, "body", None) != request_body
    ):
        raise ListGamesCaptureError("prepared HTTP method, URL or body differs from the attested list_games request")
    headers = getattr(prepared, "headers", None)
    if not isinstance(headers, Mapping):
        raise ListGamesCaptureError("prepared HTTP request headers are unavailable")
    if _header(headers, "x-api-key") != api_key:
        raise ListGamesCaptureError("prepared HTTP request lacks the explicit API key header")
    if _header(headers, "content-type").split(";", 1)[0].casefold() != "application/json":
        raise ListGamesCaptureError("prepared HTTP request Content-Type must be application/json")
    if _header(headers, "accept-encoding").casefold() != "identity":
        raise ListGamesCaptureError("prepared HTTP request must explicitly request identity encoding")


def _read_exact_json_body(response: Any) -> bytes:
    if getattr(response, "status_code", None) != 200:
        raise ListGamesCaptureError("StrikerAPI list_games response must be HTTP 200")
    if getattr(response, "history", None):
        raise ListGamesCaptureError("StrikerAPI redirects are forbidden")
    if getattr(response, "url", None) != API_URL:
        raise ListGamesCaptureError("response URL differs from the fixed list_games endpoint")
    headers = getattr(response, "headers", None)
    if not isinstance(headers, Mapping):
        raise ListGamesCaptureError("response headers are malformed")
    content_type = _header(headers, "content-type").split(";", 1)[0].strip().casefold()
    if content_type != "application/json":
        raise ListGamesCaptureError("StrikerAPI list_games response Content-Type must be application/json")
    encoding = _header(headers, "content-encoding").casefold()
    if encoding not in ("", "identity"):
        raise ListGamesCaptureError("compressed responses are rejected for unambiguous response SHA")
    length_text = _header(headers, "content-length")
    expected_length: int | None = None
    if length_text:
        if not length_text.isdigit():
            raise ListGamesCaptureError("response Content-Length is invalid")
        expected_length = int(length_text)
        if expected_length <= 0 or expected_length > MAX_RESPONSE_BYTES:
            raise ListGamesCaptureError("response Content-Length is empty or oversized")
    reader = getattr(getattr(response, "raw", None), "read", None)
    if not callable(reader):
        raise ListGamesCaptureError("response does not expose a raw body reader")
    chunks: list[bytes] = []
    total = 0
    while True:
        try:
            chunk = reader(READ_CHUNK_BYTES, decode_content=False)
        except TypeError:
            chunk = reader(READ_CHUNK_BYTES)
        if not chunk:
            break
        if not isinstance(chunk, (bytes, bytearray)):
            raise ListGamesCaptureError("response body reader returned non-bytes")
        chunk = bytes(chunk)
        total += len(chunk)
        if total > MAX_RESPONSE_BYTES:
            raise ListGamesCaptureError("response body exceeds the fixed 2 MB size limit")
        chunks.append(chunk)
    body = b"".join(chunks)
    if not body:
        raise ListGamesCaptureError("StrikerAPI list_games response body is empty")
    if expected_length is not None and len(body) != expected_length:
        raise ListGamesCaptureError("response Content-Length does not match received body bytes")
    return body


def _same_source_fixture(left: Mapping[str, Any], right: Mapping[str, Any]) -> bool:
    fields = ("game_id", "home_team_id", "away_team_id", "kickoff_utc")
    return all(str(left.get(key, "")).strip() == str(right.get(key, "")).strip() for key in fields)


def _source_context(
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    source_witness_comment_id: int,
    github_token: str,
    github_session: Any,
    repository: str,
    issue_number: int,
    expected_author: str,
    private_dir: str | Path,
) -> dict[str, Any]:
    try:
        source_bundle, destination = source_capture._reject_quote_directory_inside_source(
            private_dir, source_bundle_path,
        )
        receipt, digests = source_capture._load_verified_source_receipt(
            source_bundle, source_game_id,
        )
        fixture = source_capture._target_fixture_from_source(receipt)
    except Exception as exc:
        raise ListGamesCaptureError(f"private source bundle verification failed before list_games: {exc}") from exc

    source_captured = _utc(receipt.get("captured_at_utc"), "source captured_at_utc")
    quote_time = _utc(receipt.get("quote_time_utc"), "source quote_time_utc")
    kickoff = _utc(receipt.get("target_kickoff_utc"), "source target_kickoff_utc")
    if not source_captured < quote_time < kickoff:
        raise ListGamesCaptureError("source capture, requested quote and kickoff times are not strictly ordered")
    if (quote_time - source_captured).total_seconds() > MAX_SOURCE_AGE_SECONDS:
        raise ListGamesCaptureError("verified source bundle would be older than 24 hours at quote time")
    if type(source_witness_comment_id) is not int or source_witness_comment_id <= 0:
        raise ListGamesCaptureError("source witness comment ID must be a positive integer")
    if not isinstance(github_token, str) or not github_token.strip() or "\r" in github_token or "\n" in github_token:
        raise ListGamesCaptureError("an explicit GitHub token is required to re-read the source witness")
    if not callable(getattr(github_session, "get", None)):
        raise ListGamesCaptureError("an explicit GitHub HTTP session with get() is required")
    if not isinstance(repository, str) or not repository.strip():
        raise ListGamesCaptureError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ListGamesCaptureError("issue_number must be a positive integer")
    if not isinstance(expected_author, str) or not expected_author.strip():
        raise ListGamesCaptureError("expected_author must be non-empty")

    try:
        source_comment = schedule_witness.fetch_github_comment(
            github_session,
            token=github_token,
            repository=repository,
            comment_id=source_witness_comment_id,
        )
        witness = schedule_witness.verify_source_bundle_witness_comment(
            source_comment,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            manifest_sha256=digests["manifest_sha256"],
            target_fixture=fixture,
        )
    except Exception as exc:
        raise ListGamesCaptureError(f"owner-authored source witness failed before list_games: {exc}") from exc
    if witness.get("comment_id") != source_witness_comment_id:
        raise ListGamesCaptureError("verified source witness comment ID changed")
    witness_time = _utc(witness.get("created_at_utc"), "source witness GitHub server time")
    if not source_captured <= witness_time < quote_time:
        raise ListGamesCaptureError("source witness server time is not after source capture and before quote time")

    return {
        "source_bundle": source_bundle,
        "private_root": destination,
        "source_receipt": receipt,
        "source_digests": dict(digests),
        "source_fixture": fixture,
        "source_captured_at": source_captured,
        "quote_time": quote_time,
        "kickoff": kickoff,
        "source_witness": dict(witness),
    }


def _write_bundle_file(path: Path, payload: bytes) -> None:
    try:
        source_capture._write_once(path, payload)
    except Exception as exc:
        raise ListGamesCaptureError(f"cannot safely persist private schedule bundle member {path.name}") from exc


def verify_private_list_games_schedule_bundle(bundle_path: str | Path) -> dict[str, Any]:
    """Re-hash and re-project an owner-only outcome-blind schedule bundle."""
    try:
        bundle = source_capture._assert_outside_workspace(Path(bundle_path))
    except Exception as exc:
        raise ListGamesCaptureError("private schedule bundle must remain outside the repository/workspace") from exc
    if bundle.is_symlink() or not bundle.is_dir():
        raise ListGamesCaptureError("private schedule bundle must be a real directory")
    try:
        directory_mode = stat.S_IMODE(bundle.stat().st_mode)
    except OSError as exc:
        raise ListGamesCaptureError("cannot inspect private schedule bundle permissions") from exc
    if directory_mode & 0o077:
        raise ListGamesCaptureError("private schedule bundle directory is accessible to group or other users")
    try:
        names = {item.name for item in bundle.iterdir()}
    except OSError as exc:
        raise ListGamesCaptureError("cannot inspect private schedule bundle inventory") from exc
    if names != MANIFEST_FILES:
        raise ListGamesCaptureError("private schedule bundle inventory is incomplete or unexpected")

    try:
        request_body = source_capture._read_regular_file(bundle / "request.json", max_bytes=MAX_REQUEST_BYTES)
        response_body = source_capture._read_regular_file(bundle / "response.json", max_bytes=MAX_RESPONSE_BYTES)
        manifest_bytes = source_capture._read_regular_file(bundle / "manifest.json", max_bytes=MAX_MANIFEST_BYTES)
    except Exception as exc:
        raise ListGamesCaptureError("private schedule bundle contains a missing or unsafe file") from exc
    for name in MANIFEST_FILES:
        try:
            mode = stat.S_IMODE((bundle / name).stat().st_mode)
        except OSError as exc:
            raise ListGamesCaptureError("cannot inspect private schedule bundle file permissions") from exc
        if mode & 0o077 or mode & 0o222:
            raise ListGamesCaptureError("private schedule bundle files must be owner-readable and immutable")
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ListGamesCaptureError("private schedule manifest is not valid UTF-8 JSON") from exc
    if not isinstance(manifest, dict) or set(manifest) != MANIFEST_FIELDS:
        raise ListGamesCaptureError("private schedule manifest schema is invalid")
    if source_capture._canonical_json(manifest) != manifest_bytes:
        raise ListGamesCaptureError("private schedule manifest is not canonical JSON")
    if (
        manifest.get("schema_version") != SCHEMA_VERSION
        or manifest.get("kind") != "OUTCOME_BLIND_SCHEDULE_CAPTURE"
        or manifest.get("endpoint_url") != API_URL
        or manifest.get("endpoint_path") != API_PATH
        or manifest.get("request_cost_credits") != LIST_GAMES_CREDITS
        or manifest.get("clock_attestation") != "LOCAL_SYSTEM_UTC_UNVERIFIED"
        or manifest.get("target_outcomes_read") is not False
        or manifest.get("target_market_data_read") is not False
        or manifest.get("aggregate_completed_match_summary_checked") is not True
        or manifest.get("evaluation_eligible") is not False
        or manifest.get("no_bet") is not True
    ):
        raise ListGamesCaptureError("private schedule manifest violates the frozen research-only contract")
    if _sha256(request_body) != manifest.get("request_sha256"):
        raise ListGamesCaptureError("private schedule request SHA-256 mismatch")
    if _sha256(response_body) != manifest.get("response_sha256"):
        raise ListGamesCaptureError("private schedule response SHA-256 mismatch")
    source_fixture = manifest.get("source_target_fixture")
    scheduled_fixture = manifest.get("scheduled_target_fixture")
    if (
        not isinstance(source_fixture, dict)
        or set(source_fixture) != {"game_id", "home_team_id", "away_team_id", "kickoff_utc"}
        or not isinstance(scheduled_fixture, dict)
    ):
        raise ListGamesCaptureError("private schedule target fixture binding is malformed")
    request_contract = manifest.get("request_contract")
    if not isinstance(request_contract, dict) or set(request_contract) != {
        "league", "season", "stage", "status", "team", "date", "limit", "offset",
    }:
        raise ListGamesCaptureError("private schedule request contract is malformed")
    expected_request = _request_body(
        limit=request_contract.get("limit"),
        offset=request_contract.get("offset"),
        team_id=source_fixture.get("home_team_id"),
        kickoff_utc=source_fixture.get("kickoff_utc"),
    )
    if expected_request != request_body or schedule_witness._canonical(request_contract) != request_body:
        raise ListGamesCaptureError("private schedule request bytes differ from the source-bound team/date request")
    target_game_id = source_fixture.get("game_id")
    if not isinstance(target_game_id, str) or not target_game_id.strip():
        raise ListGamesCaptureError("private schedule source target game ID is invalid")
    try:
        fixture = schedule_witness.project_scheduled_fixture_from_response_bytes(
            request_body,
            response_body,
            target_game_id=target_game_id,
            response_received_at_utc=manifest.get("response_received_at_utc"),
        )
    except Exception as exc:
        raise ListGamesCaptureError("private schedule response failed the outcome-blind fixture projection") from exc
    if not _same_source_fixture(source_fixture, fixture) or scheduled_fixture != fixture:
        raise ListGamesCaptureError("private schedule fixture differs from the verified source target")

    source_captured = _utc(manifest.get("source_captured_at_utc"), "manifest source capture time")
    witness_time = _utc(manifest.get("source_witness_created_at_utc"), "manifest source witness time")
    request_started = _utc(manifest.get("request_started_at_utc"), "manifest request start time")
    response_received = _utc(manifest.get("response_received_at_utc"), "manifest response receipt time")
    quote_time = _utc(manifest.get("quote_time_utc"), "manifest quote time")
    kickoff = _utc(manifest.get("target_kickoff_utc"), "manifest target kickoff")
    if not source_captured <= witness_time < request_started <= response_received < quote_time < kickoff:
        raise ListGamesCaptureError("private schedule source/witness/request/response/quote/kickoff times are not ordered")
    if (quote_time - source_captured).total_seconds() > MAX_SOURCE_AGE_SECONDS:
        raise ListGamesCaptureError("private schedule source exceeds the fixed 24-hour freshness limit")
    source_manifest_sha = manifest.get("source_bundle_manifest_sha256")
    witness_sha = manifest.get("source_witness_payload_sha256")
    for value, label in ((source_manifest_sha, "source manifest SHA-256"), (witness_sha, "source witness SHA-256")):
        if not isinstance(value, str) or len(value) != 64 or any(ch not in "0123456789abcdef" for ch in value):
            raise ListGamesCaptureError(f"{label} is invalid")
    witness_id = manifest.get("source_witness_comment_id")
    if type(witness_id) is not int or witness_id <= 0:
        raise ListGamesCaptureError("private schedule source witness comment ID is invalid")

    return {
        "bundle_path": str(bundle),
        "manifest_sha256": _sha256(manifest_bytes),
        "request_sha256": _sha256(request_body),
        "response_sha256": _sha256(response_body),
        "source_bundle_manifest_sha256": source_manifest_sha,
        "source_witness_comment_id": witness_id,
        "source_witness_payload_sha256": witness_sha,
        "source_witness_created_at_utc": witness_time.isoformat(),
        "schedule_fixture": fixture,
        "request_body": request_body,
        "response_body": response_body,
        "target_outcomes_read": False,
        "target_market_data_read": False,
        "evaluation_eligible": False,
        "no_bet": True,
    }


def capture_strikerapi_list_games_schedule(
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    source_witness_comment_id: int,
    github_token: str,
    github_session: Any,
    repository: str,
    issue_number: int,
    expected_author: str,
    api_key: str,
    private_dir: str | Path,
    session: Any,
    limit: int = 200,
    offset: int = 0,
    rate_limiter: StrikerApiRateLimiter = DEFAULT_STRIKERAPI_RATE_LIMITER,
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
) -> dict[str, Any]:
    """Make one explicit, rate-limited, outcome-blind list_games request.

    This manual-only function does not publish a GitHub comment. After verifying
    the private bundle, a caller may separately pass its exact request/response
    bytes to schedule_witness.create_schedule_witness. No retries or pagination
    occur: one explicit page costs two credits, and a missing target fails closed.
    """
    if not isinstance(api_key, str) or not api_key.strip() or "\r" in api_key or "\n" in api_key:
        raise ListGamesCaptureError("an explicit non-empty StrikerAPI API key is required")
    if not callable(getattr(session, "post", None)):
        raise ListGamesCaptureError("an explicit StrikerAPI HTTP session with post() is required")
    if not callable(getattr(rate_limiter, "wait", None)):
        raise ListGamesCaptureError("an explicit StrikerAPI request rate limiter is required")
    context = _source_context(
        source_bundle_path,
        source_game_id,
        source_witness_comment_id=source_witness_comment_id,
        github_token=github_token,
        github_session=github_session,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        private_dir=private_dir,
    )
    source_fixture = context["source_fixture"]
    request_body = _request_body(
        limit=limit,
        offset=offset,
        team_id=source_fixture["home_team_id"],
        kickoff_utc=source_fixture["kickoff_utc"],
    )
    source_witness = context["source_witness"]
    source_witness_time = _utc(source_witness["created_at_utc"], "source witness server time")
    quote_time = context["quote_time"]
    kickoff = context["kickoff"]
    try:
        private_root = source_capture._safe_private_directory(context["private_root"])
    except Exception as exc:
        raise ListGamesCaptureError("private schedule directory failed its owner-only preflight") from exc

    try:
        rate_limiter.wait()
    except Exception as exc:
        raise ListGamesCaptureError("StrikerAPI request pacing failed before list_games") from exc
    request_started = _clock_now(clock)
    if not source_witness_time < request_started < quote_time or request_started >= kickoff:
        raise ListGamesCaptureError("list_games request must start after source witness and before quote/kickoff")
    if request_started < context["source_captured_at"]:
        raise ListGamesCaptureError("list_games request clock precedes the verified source capture")

    response = None
    try:
        response = session.post(
            API_URL,
            data=request_body,
            headers={
                "x-api-key": api_key,
                "content-type": "application/json",
                "accept": "application/json",
                "accept-encoding": "identity",
            },
            timeout=REQUEST_TIMEOUT,
            allow_redirects=False,
            stream=True,
        )
        _verify_prepared_request(response, request_body, api_key)
        response_body = _read_exact_json_body(response)
        response_received = _clock_now(clock)
        if not request_started <= response_received < quote_time or response_received >= kickoff:
            raise ListGamesCaptureError("list_games response must be received before requested quote and kickoff")
        try:
            scheduled_fixture = schedule_witness.project_scheduled_fixture_from_response_bytes(
                request_body,
                response_body,
                target_game_id=source_fixture["game_id"],
                response_received_at_utc=response_received,
            )
        except Exception as exc:
            raise ListGamesCaptureError("list_games response failed the outcome-blind scheduled-fixture gate") from exc
        if not _same_source_fixture(source_fixture, scheduled_fixture):
            raise ListGamesCaptureError("list_games fixture identity differs from the verified source bundle")

        # Re-read both source authorities after the provider response and before
        # persisting it. A changed source bundle or edited witness invalidates capture.
        try:
            _, digests_after = source_capture._load_verified_source_receipt(
                context["source_bundle"], source_game_id,
            )
            comment_after = schedule_witness.fetch_github_comment(
                github_session,
                token=github_token,
                repository=repository,
                comment_id=source_witness_comment_id,
            )
            witness_after = schedule_witness.verify_source_bundle_witness_comment(
                comment_after,
                repository=repository,
                issue_number=issue_number,
                expected_author=expected_author,
                manifest_sha256=context["source_digests"]["manifest_sha256"],
                target_fixture=source_fixture,
            )
        except Exception as exc:
            raise ListGamesCaptureError("source bundle or source witness failed re-verification after list_games") from exc
        if dict(digests_after) != context["source_digests"] or witness_after != source_witness:
            raise ListGamesCaptureError("source bundle or server witness changed during list_games capture")

        stamp = request_started.strftime("%Y%m%dT%H%M%S%fZ")
        request_sha = _sha256(request_body)
        bundle_name = f"strikerapi-list-games-{stamp}-{request_sha[:12]}"
        bundle = private_root / bundle_name
        staging = private_root / f".staging-{bundle_name}"
        try:
            staging.mkdir(mode=0o700)
        except FileExistsError as exc:
            raise ListGamesCaptureError("a private schedule bundle already exists for this request") from exc
        except OSError as exc:
            raise ListGamesCaptureError("cannot reserve a private schedule bundle") from exc
        if stat.S_IMODE(staging.stat().st_mode) & 0o077:
            raise ListGamesCaptureError("staging schedule bundle is not owner-only")
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "kind": "OUTCOME_BLIND_SCHEDULE_CAPTURE",
            "endpoint_url": API_URL,
            "endpoint_path": API_PATH,
            "request_contract": json.loads(request_body.decode("utf-8")),
            "request_sha256": request_sha,
            "response_sha256": _sha256(response_body),
            "source_bundle_manifest_sha256": context["source_digests"]["manifest_sha256"],
            "source_game_id": str(source_game_id),
            "source_witness_comment_id": source_witness_comment_id,
            "source_witness_payload_sha256": source_witness["payload_sha256"],
            "source_witness_created_at_utc": source_witness_time.isoformat(),
            "source_captured_at_utc": context["source_captured_at"].isoformat(),
            "quote_time_utc": quote_time.isoformat(),
            "target_kickoff_utc": kickoff.isoformat(),
            "request_started_at_utc": request_started.isoformat(),
            "response_received_at_utc": response_received.isoformat(),
            "source_target_fixture": source_fixture,
            "scheduled_target_fixture": scheduled_fixture,
            "request_cost_credits": LIST_GAMES_CREDITS,
            "clock_attestation": "LOCAL_SYSTEM_UTC_UNVERIFIED",
            "target_outcomes_read": False,
            "target_market_data_read": False,
            "aggregate_completed_match_summary_checked": True,
            "evaluation_eligible": False,
            "no_bet": True,
        }
        manifest_bytes = source_capture._canonical_json(manifest)
        try:
            _write_bundle_file(staging / "request.json", request_body)
            _write_bundle_file(staging / "response.json", response_body)
            _write_bundle_file(staging / "manifest.json", manifest_bytes)
            verify_private_list_games_schedule_bundle(staging)
            os.rename(staging, bundle)
        except Exception:
            try:
                shutil.rmtree(staging)
            except OSError:
                pass
            raise
        return verify_private_list_games_schedule_bundle(bundle)
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass
