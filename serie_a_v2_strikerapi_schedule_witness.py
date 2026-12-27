"""SHA-bound, server-timestamped witness for an outcome-blind Serie A list_games page.

The public GitHub comment contains only request/response SHA-256 values and the
target fixture identity. Raw schedule bytes, statistics, odds and credentials
remain private. This module never calls StrikerAPI or Supabase.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from typing import Any, Mapping

from serie_a_v2_strikerapi_credit_plan import project_scheduled_fixture_response

API_BASE = "https://api.github.com"
SOURCE_WITNESS_MARKER = "<!-- MARKET_ANCHOR_V2_GITHUB_TIME_WITNESS_V1 -->"
SOURCE_WITNESS_SCHEMA = "MARKET_ANCHOR_V2_GITHUB_TIME_WITNESS_V1"
SCHEDULE_WITNESS_MARKER = "<!-- MARKET_ANCHOR_V2_STRIKERAPI_SCHEDULE_WITNESS_V1 -->"
SCHEDULE_WITNESS_SCHEMA = "MARKET_ANCHOR_V2_STRIKERAPI_SCHEDULE_WITNESS_V1"
SCHEDULE_ENDPOINT_PATH = "/v1/list_games"
TARGET_SEASON = 2026
MAX_LIST_GAMES_LIMIT = 200
MAX_REQUEST_BYTES = 16_384
MAX_RESPONSE_BYTES = 2_000_000
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_SOURCE_TARGET_FIELDS = frozenset({"game_id", "home_team_id", "away_team_id", "kickoff_utc"})
_SCHEDULE_TARGET_FIELDS = frozenset({
    "game_id", "home_team_id", "away_team_id", "kickoff_utc",
    "home_team_name", "away_team_name", "home_team_abbrev", "away_team_abbrev",
})


class ScheduleWitnessError(ValueError):
    """Raised when an outcome-blind schedule response cannot be independently attested."""


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ScheduleWitnessError("witness payload must be finite canonical JSON") from exc


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScheduleWitnessError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _parse_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise ScheduleWitnessError("non-finite JSON number is forbidden")
    return number


def _reject_constant(value: str) -> None:
    raise ScheduleWitnessError(f"non-standard JSON constant is forbidden: {value}")


def _strict_object(raw: bytes, label: str, *, max_bytes: int) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw or len(raw) > max_bytes:
        raise ScheduleWitnessError(f"{label} bytes are empty or exceed the fixed size limit")
    try:
        value = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_constant,
            parse_float=_parse_float,
        )
    except ScheduleWitnessError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ScheduleWitnessError(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ScheduleWitnessError(f"{label} must be a JSON object")
    return value


def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        raw = value.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise ScheduleWitnessError(f"{label} must be an ISO-8601 timestamp") from exc
    else:
        raise ScheduleWitnessError(f"{label} must be an ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ScheduleWitnessError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ScheduleWitnessError(f"{label} must be a lowercase SHA-256")
    return value


def _identifier(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ScheduleWitnessError(f"{label} must be a non-empty string or integer")
    result = str(value).strip()
    if not result or "\r" in result or "\n" in result:
        raise ScheduleWitnessError(f"{label} must be non-empty")
    return result


def _repository_issue(repository: str, issue_number: int) -> None:
    if not isinstance(repository, str) or _REPOSITORY.fullmatch(repository) is None:
        raise ScheduleWitnessError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleWitnessError("issue number must be a positive integer")


def verify_owner_github_token(
    session: Any,
    *,
    token: str,
    repository: str,
    expected_author: str,
) -> dict[str, Any]:
    """Fail before provider-credit use unless the token authenticates as the repo owner.

    This read-only preflight verifies token identity, not fine-grained issue-comment
    write permission. The later create-and-reread witness remains authoritative.
    """
    _repository_issue(repository, 1)
    owner = repository.split("/", 1)[0]
    if not isinstance(expected_author, str) or expected_author.casefold() != owner.casefold():
        raise ScheduleWitnessError("expected author must be the repository owner")
    if not isinstance(token, str) or not token.strip() or "\r" in token or "\n" in token:
        raise ScheduleWitnessError("an explicit owner GitHub token is required before quote capture")
    if not callable(getattr(session, "get", None)):
        raise ScheduleWitnessError("an explicit GitHub HTTP session with get() is required")

    url = f"{API_BASE}/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    response = None
    try:
        response = session.get(url, headers=headers, timeout=(5, 20), allow_redirects=False)
        if (
            getattr(response, "status_code", None) != 200
            or getattr(response, "history", None)
            or getattr(response, "url", url) != url
        ):
            raise ScheduleWitnessError("GitHub owner-token identity preflight failed without redirects")
        headers_map = getattr(response, "headers", None)
        if not isinstance(headers_map, Mapping):
            raise ScheduleWitnessError("GitHub owner-token response headers are malformed")
        content_type = ""
        for key, value in headers_map.items():
            if str(key).casefold() == "content-type":
                content_type = str(value).split(";", 1)[0].strip().casefold()
                break
        if content_type != "application/json":
            raise ScheduleWitnessError("GitHub owner-token identity response must be JSON")
        identity = response.json()
        login = identity.get("login") if isinstance(identity, Mapping) else None
        if not isinstance(login, str) or login.casefold() != owner.casefold():
            raise ScheduleWitnessError(
                "GitHub token must authenticate as the repository owner before quote capture"
            )
        return {
            "login": login,
            "repository_owner": owner,
            "owner_token_verified": True,
        }
    except ScheduleWitnessError:
        raise
    except Exception as exc:
        raise ScheduleWitnessError("GitHub owner-token identity preflight failed") from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass


def _source_target(value: Any) -> dict[str, str]:
    if not isinstance(value, Mapping) or set(value) != _SOURCE_TARGET_FIELDS:
        raise ScheduleWitnessError("source witness target fixture has an invalid schema")
    return {
        "game_id": _identifier(value["game_id"], "source game_id"),
        "home_team_id": _identifier(value["home_team_id"], "source home team ID"),
        "away_team_id": _identifier(value["away_team_id"], "source away team ID"),
        "kickoff_utc": _utc(value["kickoff_utc"], "source kickoff").isoformat(),
    }


def _schedule_target(value: Any) -> dict[str, str]:
    if not isinstance(value, Mapping) or set(value) != _SCHEDULE_TARGET_FIELDS:
        raise ScheduleWitnessError("scheduled fixture projection has an invalid schema")
    result = {
        "game_id": _identifier(value["game_id"], "scheduled game_id"),
        "home_team_id": _identifier(value["home_team_id"], "scheduled home team ID"),
        "away_team_id": _identifier(value["away_team_id"], "scheduled away team ID"),
        "kickoff_utc": _utc(value["kickoff_utc"], "scheduled kickoff").isoformat(),
        "home_team_name": str(value["home_team_name"]).strip(),
        "away_team_name": str(value["away_team_name"]).strip(),
        "home_team_abbrev": str(value["home_team_abbrev"]).strip(),
        "away_team_abbrev": str(value["away_team_abbrev"]).strip(),
    }
    if any(not result[key] for key in ("home_team_name", "away_team_name", "home_team_abbrev", "away_team_abbrev")):
        raise ScheduleWitnessError("scheduled fixture names and abbreviations must be non-empty")
    if result["home_team_id"] == result["away_team_id"]:
        raise ScheduleWitnessError("scheduled home and away team IDs must differ")
    if result["home_team_abbrev"].casefold() == result["away_team_abbrev"].casefold():
        raise ScheduleWitnessError("scheduled home and away abbreviations must differ")
    return result


def _project_page(
    request_body: bytes,
    response_body: bytes,
    *,
    target_game_id: str | int,
    response_received_at_utc: datetime | str,
) -> tuple[dict[str, Any], dict[str, str]]:
    request = _strict_object(request_body, "list_games request", max_bytes=MAX_REQUEST_BYTES)
    if _canonical(request) != request_body:
        raise ScheduleWitnessError("list_games request must use exact canonical JSON bytes")
    if set(request) != {"league", "season", "stage", "status", "limit", "offset"}:
        raise ScheduleWitnessError("list_games request fields differ from the frozen Serie A scheduled-page contract")
    if (
        str(request.get("league", "")).casefold() != "seriea"
        or type(request.get("season")) is not int or request.get("season") != TARGET_SEASON
        or str(request.get("stage", "")).casefold() != "league"
        or str(request.get("status", "")).casefold() != "scheduled"
        or type(request.get("limit")) is not int
        or not 1 <= request["limit"] <= MAX_LIST_GAMES_LIMIT
        or type(request.get("offset")) is not int
        or request["offset"] < 0
    ):
        raise ScheduleWitnessError("list_games request is not the documented 2026/27 Serie A scheduled cohort")

    envelope = _strict_object(response_body, "list_games response", max_bytes=MAX_RESPONSE_BYTES)
    if set(envelope) != {"data"} or not isinstance(envelope.get("data"), dict):
        raise ScheduleWitnessError("REST list_games response must contain only the documented data envelope")
    response_time = _utc(response_received_at_utc, "list_games response receipt time")
    try:
        projected = project_scheduled_fixture_response(
            envelope["data"], as_of_utc=response_time,
        )
    except Exception as exc:
        raise ScheduleWitnessError("list_games response failed the outcome-blind fixture projection") from exc

    game_id = _identifier(target_game_id, "target game_id")
    matches = [row for row in projected if row.get("game_id") == game_id]
    if len(matches) != 1:
        raise ScheduleWitnessError("target game ID must occur exactly once in the scheduled page")
    row = matches[0]
    target = _schedule_target({
        "game_id": row["game_id"],
        "home_team_id": row["home_team_id"],
        "away_team_id": row["away_team_id"],
        "kickoff_utc": row["kickoff_utc"],
        "home_team_name": row["home_team_name"],
        "away_team_name": row["away_team_name"],
        "home_team_abbrev": row["home_team_abbrev"],
        "away_team_abbrev": row["away_team_abbrev"],
    })
    return row, target


def project_scheduled_fixture_from_response_bytes(
    request_body: bytes,
    response_body: bytes,
    *,
    target_game_id: str | int,
    response_received_at_utc: datetime | str,
) -> dict[str, Any]:
    """Return only the validated outcome-blind fixture row from exact REST bytes."""
    row, _ = _project_page(
        request_body, response_body,
        target_game_id=target_game_id,
        response_received_at_utc=response_received_at_utc,
    )
    return row


def verify_source_bundle_witness_comment(
    comment: Mapping[str, Any],
    *,
    repository: str,
    issue_number: int,
    expected_author: str,
    manifest_sha256: str,
    target_fixture: Mapping[str, Any],
) -> dict[str, Any]:
    """Verify the existing owner-authored SOURCE_BUNDLE witness format."""
    _repository_issue(repository, issue_number)
    owner = repository.split("/", 1)[0]
    if not isinstance(expected_author, str) or expected_author.casefold() != owner.casefold():
        raise ScheduleWitnessError("expected author must be the repository owner")
    if not isinstance(comment, Mapping) or not isinstance(comment.get("user"), Mapping):
        raise ScheduleWitnessError("source witness comment is malformed")
    if comment["user"].get("login") != expected_author:
        raise ScheduleWitnessError("source witness comment author is not the repository owner")
    comment_id = comment.get("id")
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleWitnessError("source witness comment ID is invalid")
    if comment.get("issue_url") != f"{API_BASE}/repos/{repository}/issues/{issue_number}":
        raise ScheduleWitnessError("source witness comment belongs to another issue")
    if comment.get("updated_at") != comment.get("created_at"):
        raise ScheduleWitnessError("source witness comment was edited")
    created = _utc(comment.get("created_at"), "source witness server time")
    body = comment.get("body")
    if not isinstance(body, str) or not body.startswith(SOURCE_WITNESS_MARKER + "\n"):
        raise ScheduleWitnessError("source witness marker is missing")
    actual = _strict_object(
        body[len(SOURCE_WITNESS_MARKER) + 1:].encode("utf-8"),
        "source witness comment",
        max_bytes=32_768,
    )
    expected_payload = {
        "schema_version": SOURCE_WITNESS_SCHEMA,
        "kind": "SOURCE_BUNDLE",
        "repository": repository,
        "issue_number": issue_number,
        "bundle_manifest_sha256": _sha(manifest_sha256, "source manifest SHA-256"),
        "target_fixture": _source_target(target_fixture),
    }
    if actual != expected_payload or _canonical(actual).decode("utf-8") != body[len(SOURCE_WITNESS_MARKER) + 1:]:
        raise ScheduleWitnessError("source witness comment does not match the exact verified private source bundle")
    return {
        "comment_id": comment_id,
        "created_at_utc": created.isoformat(),
        "payload": expected_payload,
        "payload_sha256": hashlib.sha256(_canonical(expected_payload)).hexdigest(),
    }


def build_schedule_witness_payload(
    request_body: bytes,
    response_body: bytes,
    *,
    target_game_id: str | int,
    response_received_at_utc: datetime | str,
    source_witness: Mapping[str, Any],
    repository: str,
    issue_number: int,
) -> dict[str, Any]:
    _repository_issue(repository, issue_number)
    if not isinstance(source_witness, Mapping) or not isinstance(source_witness.get("payload"), Mapping):
        raise ScheduleWitnessError("a verified source witness is required")
    source_payload = source_witness["payload"]
    if (
        source_payload.get("schema_version") != SOURCE_WITNESS_SCHEMA
        or source_payload.get("kind") != "SOURCE_BUNDLE"
        or source_payload.get("repository") != repository
        or source_payload.get("issue_number") != issue_number
        or set(source_payload) != {
            "schema_version", "kind", "repository", "issue_number",
            "bundle_manifest_sha256", "target_fixture",
        }
    ):
        raise ScheduleWitnessError("source witness schema, repository or issue is invalid")
    source_digest = hashlib.sha256(_canonical(dict(source_payload))).hexdigest()
    if source_digest != source_witness.get("payload_sha256"):
        raise ScheduleWitnessError("source witness payload SHA-256 mismatch")
    source_id = source_witness.get("comment_id")
    if type(source_id) is not int or source_id <= 0:
        raise ScheduleWitnessError("source witness comment ID is invalid")
    request = _strict_object(request_body, "list_games request", max_bytes=MAX_REQUEST_BYTES)
    _, target = _project_page(
        request_body, response_body,
        target_game_id=target_game_id,
        response_received_at_utc=response_received_at_utc,
    )
    client_observed_time = _utc(
        response_received_at_utc,
        "caller-supplied list_games observation time",
    )
    kickoff = _utc(target["kickoff_utc"], "scheduled kickoff")
    source_target = _source_target(source_payload.get("target_fixture"))
    schedule_source_target = {
        "game_id": target["game_id"],
        "home_team_id": target["home_team_id"],
        "away_team_id": target["away_team_id"],
        "kickoff_utc": target["kickoff_utc"],
    }
    if source_target != schedule_source_target:
        raise ScheduleWitnessError("source witness and scheduled list_games fixture identities differ")
    if client_observed_time >= kickoff:
        raise ScheduleWitnessError("caller-supplied list_games observation must precede kickoff")

    return {
        "schema_version": SCHEDULE_WITNESS_SCHEMA,
        "kind": "SCHEDULE_RESPONSE",
        "repository": repository,
        "issue_number": issue_number,
        "endpoint_path": SCHEDULE_ENDPOINT_PATH,
        "request_sha256": hashlib.sha256(request_body).hexdigest(),
        "response_sha256": hashlib.sha256(response_body).hexdigest(),
        "request_contract": request,
        "client_observed_at_utc": client_observed_time.isoformat(),
        "client_observation_is_server_attested": False,
        "source_witness_comment_id": source_id,
        "source_witness_payload_sha256": source_digest,
        "target_fixture": target,
    }


def render_schedule_witness_body(payload: Mapping[str, Any]) -> str:
    expected_fields = {
        "schema_version", "kind", "repository", "issue_number", "endpoint_path",
        "request_sha256", "response_sha256", "request_contract",
        "client_observed_at_utc", "client_observation_is_server_attested",
        "source_witness_comment_id",
        "source_witness_payload_sha256", "target_fixture",
    }
    if (
        not isinstance(payload, Mapping)
        or set(payload) != expected_fields
        or payload.get("schema_version") != SCHEDULE_WITNESS_SCHEMA
        or payload.get("kind") != "SCHEDULE_RESPONSE"
    ):
        raise ScheduleWitnessError("schedule witness payload schema or fields are invalid")
    return SCHEDULE_WITNESS_MARKER + "\n" + _canonical(dict(payload)).decode("utf-8")


def verify_schedule_witness_comment(
    comment: Mapping[str, Any],
    request_body: bytes,
    response_body: bytes,
    *,
    target_game_id: str | int,
    response_received_at_utc: datetime | str,
    source_witness: Mapping[str, Any],
    repository: str,
    issue_number: int,
    expected_author: str,
) -> dict[str, Any]:
    _repository_issue(repository, issue_number)
    owner = repository.split("/", 1)[0]
    if not isinstance(expected_author, str) or expected_author.casefold() != owner.casefold():
        raise ScheduleWitnessError("expected author must be the repository owner")
    if not isinstance(comment, Mapping) or not isinstance(comment.get("user"), Mapping):
        raise ScheduleWitnessError("schedule witness comment is malformed")
    if comment["user"].get("login") != expected_author:
        raise ScheduleWitnessError("schedule witness comment author is not the repository owner")
    comment_id = comment.get("id")
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleWitnessError("schedule witness comment ID is invalid")
    if comment.get("issue_url") != f"{API_BASE}/repos/{repository}/issues/{issue_number}":
        raise ScheduleWitnessError("schedule witness comment belongs to another issue")
    if comment.get("updated_at") != comment.get("created_at"):
        raise ScheduleWitnessError("schedule witness comment was edited")
    created = _utc(comment.get("created_at"), "schedule witness server time")
    expected = build_schedule_witness_payload(
        request_body, response_body,
        target_game_id=target_game_id,
        response_received_at_utc=response_received_at_utc,
        source_witness=source_witness,
        repository=repository,
        issue_number=issue_number,
    )
    body = comment.get("body")
    if not isinstance(body, str) or not body.startswith(SCHEDULE_WITNESS_MARKER + "\n"):
        raise ScheduleWitnessError("schedule witness marker is missing")
    raw_json = body[len(SCHEDULE_WITNESS_MARKER) + 1:]
    actual = _strict_object(raw_json.encode("utf-8"), "schedule witness comment", max_bytes=32_768)
    if actual != expected or _canonical(actual).decode("utf-8") != raw_json:
        raise ScheduleWitnessError("schedule witness comment does not match the exact request, response and source witness")
    source_time = _utc(source_witness.get("created_at_utc"), "source witness server time")
    client_observed_time = _utc(
        response_received_at_utc,
        "caller-supplied list_games observation time",
    )
    kickoff = _utc(expected["target_fixture"]["kickoff_utc"], "target kickoff")
    if client_observed_time > created:
        raise ScheduleWitnessError(
            "caller-supplied list_games observation cannot be later than the GitHub server witness"
        )
    # The caller clock is diagnostic only. Re-project at the GitHub server time,
    # which is the first independently trusted upper bound for these exact bytes.
    _, server_time_target = _project_page(
        request_body,
        response_body,
        target_game_id=target_game_id,
        response_received_at_utc=created,
    )
    if server_time_target != expected["target_fixture"]:
        raise ScheduleWitnessError("schedule fixture projection changed at GitHub server witness time")
    if not source_time < created < kickoff:
        raise ScheduleWitnessError(
            "server-time order must be source witness < schedule witness < kickoff"
        )
    return {
        "comment_id": comment_id,
        "created_at_utc": created.isoformat(),
        "payload": expected,
        "payload_sha256": hashlib.sha256(_canonical(expected)).hexdigest(),
    }


def fetch_github_comment(
    session: Any,
    *,
    token: str,
    repository: str,
    comment_id: int,
) -> Mapping[str, Any]:
    _repository_issue(repository, 1)
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleWitnessError("GitHub comment ID must be a positive integer")
    if not isinstance(token, str) or not token.strip() or "\r" in token or "\n" in token:
        raise ScheduleWitnessError("an explicit GitHub token is required")
    if not callable(getattr(session, "get", None)):
        raise ScheduleWitnessError("an explicit GitHub HTTP session with get() is required")
    url = f"{API_BASE}/repos/{repository}/issues/comments/{comment_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    response = None
    try:
        response = session.get(url, headers=headers, timeout=(5, 20), allow_redirects=False)
        if (
            getattr(response, "status_code", None) != 200
            or getattr(response, "history", None)
            or getattr(response, "url", url) != url
        ):
            raise ScheduleWitnessError("GitHub comment could not be fetched without redirects")
        headers_map = getattr(response, "headers", None)
        if not isinstance(headers_map, Mapping):
            raise ScheduleWitnessError("GitHub comment response headers are malformed")
        content_type = ""
        for key, value in headers_map.items():
            if str(key).casefold() == "content-type":
                content_type = str(value).split(";", 1)[0].strip().casefold()
                break
        if content_type != "application/json":
            raise ScheduleWitnessError("GitHub comment response must be JSON")
        comment = response.json()
        if not isinstance(comment, Mapping) or comment.get("id") != comment_id:
            raise ScheduleWitnessError("GitHub returned a different comment ID")
        return comment
    except ScheduleWitnessError:
        raise
    except Exception as exc:
        raise ScheduleWitnessError("GitHub comment fetch failed") from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass


def create_schedule_witness(
    session: Any,
    *,
    token: str,
    repository: str,
    issue_number: int,
    expected_author: str,
    source_witness_comment_id: int,
    source_manifest_sha256: str,
    source_target_fixture: Mapping[str, Any],
    request_body: bytes,
    response_body: bytes,
    target_game_id: str | int,
    response_received_at_utc: datetime | str,
) -> dict[str, Any]:
    """Re-read the source witness, post only schedule hashes/identity, then re-read it."""
    _repository_issue(repository, issue_number)
    source_comment = fetch_github_comment(
        session, token=token, repository=repository,
        comment_id=source_witness_comment_id,
    )
    source_witness = verify_source_bundle_witness_comment(
        source_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        manifest_sha256=source_manifest_sha256,
        target_fixture=source_target_fixture,
    )
    payload = build_schedule_witness_payload(
        request_body, response_body,
        target_game_id=target_game_id,
        response_received_at_utc=response_received_at_utc,
        source_witness=source_witness,
        repository=repository,
        issue_number=issue_number,
    )
    if not callable(getattr(session, "post", None)):
        raise ScheduleWitnessError("an explicit GitHub HTTP session with post() is required")
    create_url = f"{API_BASE}/repos/{repository}/issues/{issue_number}/comments"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    response = None
    try:
        response = session.post(
            create_url,
            json={"body": render_schedule_witness_body(payload)},
            headers=headers,
            timeout=(5, 20),
            allow_redirects=False,
        )
        if (
            getattr(response, "status_code", None) != 201
            or getattr(response, "history", None)
            or getattr(response, "url", create_url) != create_url
        ):
            raise ScheduleWitnessError("GitHub did not create the schedule witness cleanly")
        headers_map = getattr(response, "headers", None)
        content_type = ""
        if isinstance(headers_map, Mapping):
            for key, value in headers_map.items():
                if str(key).casefold() == "content-type":
                    content_type = str(value).split(";", 1)[0].strip().casefold()
                    break
        if content_type != "application/json":
            raise ScheduleWitnessError("GitHub schedule witness creation response is not JSON")
        created = response.json()
        comment_id = created.get("id") if isinstance(created, Mapping) else None
        if type(comment_id) is not int or comment_id <= 0:
            raise ScheduleWitnessError("GitHub returned an invalid schedule witness comment ID")
    except ScheduleWitnessError:
        raise
    except Exception as exc:
        raise ScheduleWitnessError("GitHub schedule witness publication failed") from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass

    saved_comment = fetch_github_comment(
        session, token=token, repository=repository, comment_id=comment_id,
    )
    return verify_schedule_witness_comment(
        saved_comment, request_body, response_body,
        target_game_id=target_game_id,
        response_received_at_utc=response_received_at_utc,
        source_witness=source_witness,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
    )


def verify_source_schedule_quote_order(
    source_witness: Mapping[str, Any],
    schedule_witness: Mapping[str, Any],
    quote_witness: Mapping[str, Any],
    quote_snapshots: list[Mapping[str, Any]],
    *,
    kickoff_utc: str,
) -> dict[str, Any]:
    """Prove source server time < schedule server time < every quote capture < quote witness < kickoff."""
    source_payload = source_witness.get("payload") if isinstance(source_witness, Mapping) else None
    schedule_payload = schedule_witness.get("payload") if isinstance(schedule_witness, Mapping) else None
    quote_payload = quote_witness.get("payload") if isinstance(quote_witness, Mapping) else None
    if not all(isinstance(value, Mapping) for value in (source_payload, schedule_payload, quote_payload)):
        raise ScheduleWitnessError("source, schedule and quote witnesses must be verified objects")
    if (
        source_payload.get("schema_version") != SOURCE_WITNESS_SCHEMA
        or source_payload.get("kind") != "SOURCE_BUNDLE"
        or schedule_payload.get("schema_version") != SCHEDULE_WITNESS_SCHEMA
        or schedule_payload.get("kind") != "SCHEDULE_RESPONSE"
        or schedule_payload.get("client_observation_is_server_attested") is not False
        or quote_payload.get("schema_version") != SOURCE_WITNESS_SCHEMA
        or quote_payload.get("kind") != "QUOTE_BUNDLE"
    ):
        raise ScheduleWitnessError("source, schedule or quote witness schema/kind is invalid")
    for witness, payload, label in (
        (source_witness, source_payload, "source"),
        (schedule_witness, schedule_payload, "schedule"),
        (quote_witness, quote_payload, "quote"),
    ):
        if hashlib.sha256(_canonical(dict(payload))).hexdigest() != witness.get("payload_sha256"):
            raise ScheduleWitnessError(f"{label} witness payload digest is invalid")
        if type(witness.get("comment_id")) is not int or witness["comment_id"] <= 0:
            raise ScheduleWitnessError(f"{label} witness comment ID is invalid")

    for payload in (source_payload, schedule_payload, quote_payload):
        if payload.get("repository") != source_payload.get("repository") or payload.get("issue_number") != source_payload.get("issue_number"):
            raise ScheduleWitnessError("witnesses belong to different GitHub repositories or issues")
    source_id = source_witness["comment_id"]
    source_digest = source_witness["payload_sha256"]
    if schedule_payload.get("source_witness_comment_id") != source_id or schedule_payload.get("source_witness_payload_sha256") != source_digest:
        raise ScheduleWitnessError("schedule witness does not reference the exact source witness")
    if quote_payload.get("source_witness_comment_id") != source_id or quote_payload.get("source_witness_payload_sha256") != source_digest:
        raise ScheduleWitnessError("quote witness does not reference the exact source witness")
    if quote_payload.get("schedule_witness_comment_id") != schedule_witness["comment_id"] or quote_payload.get("schedule_witness_payload_sha256") != schedule_witness["payload_sha256"]:
        raise ScheduleWitnessError("quote witness does not reference the exact schedule witness")
    expected_quote_fields = {
        "schema_version", "kind", "repository", "issue_number",
        "bundle_manifest_sha256", "source_archive_sha256",
        "source_witness_comment_id", "source_witness_payload_sha256",
        "schedule_witness_comment_id", "schedule_witness_payload_sha256",
        "target_fixture",
    }
    if set(quote_payload) != expected_quote_fields:
        raise ScheduleWitnessError("quote witness fields differ from the frozen quote-bundle witness contract")
    _sha(quote_payload.get("bundle_manifest_sha256"), "quote bundle manifest SHA-256")
    _sha(quote_payload.get("source_archive_sha256"), "quote source archive SHA-256")

    source_target = _source_target(source_payload.get("target_fixture"))
    schedule_target = _schedule_target(schedule_payload.get("target_fixture"))
    quote_target = _source_target(quote_payload.get("target_fixture"))
    schedule_source_target = {
        "game_id": schedule_target["game_id"],
        "home_team_id": schedule_target["home_team_id"],
        "away_team_id": schedule_target["away_team_id"],
        "kickoff_utc": schedule_target["kickoff_utc"],
    }
    if source_target != schedule_source_target or source_target != quote_target:
        raise ScheduleWitnessError("source, schedule and quote witnesses target different fixtures")

    source_time = _utc(source_witness.get("created_at_utc"), "source witness server time")
    schedule_time = _utc(schedule_witness.get("created_at_utc"), "schedule witness server time")
    client_observed_time = _utc(
        schedule_payload.get("client_observed_at_utc"),
        "caller-supplied list_games observation time",
    )
    if client_observed_time > schedule_time:
        raise ScheduleWitnessError("caller-supplied list_games observation is later than its server witness")
    quote_time = _utc(quote_witness.get("created_at_utc"), "quote witness server time")
    kickoff = _utc(kickoff_utc, "target kickoff")
    if not source_time < schedule_time < quote_time < kickoff:
        raise ScheduleWitnessError("server witness times are not strictly source < schedule < quote < kickoff")
    if not isinstance(quote_snapshots, list) or not quote_snapshots:
        raise ScheduleWitnessError("at least one quote snapshot is required")
    captured: list[datetime] = []
    for index, row in enumerate(quote_snapshots):
        if not isinstance(row, Mapping):
            raise ScheduleWitnessError(f"quote snapshot {index} is malformed")
        value = _utc(row.get("captured_at_utc"), f"quote snapshot {index} captured_at")
        if not schedule_time < value <= quote_time or value >= kickoff:
            raise ScheduleWitnessError("provider quote capture is outside the schedule-witnessed pre-kickoff window")
        captured.append(value)
    return {
        "source_before_schedule_server_time_attested": True,
        "schedule_before_quote_server_time_attested": True,
        "schedule_witness_comment_id": schedule_witness["comment_id"],
        "source_witness_comment_id": source_id,
        "quote_witness_comment_id": quote_witness["comment_id"],
        "source_witness_created_at_utc": source_time.isoformat(),
        "schedule_witness_created_at_utc": schedule_time.isoformat(),
        "earliest_quote_captured_at_utc": min(captured).isoformat(),
        "latest_quote_captured_at_utc": max(captured).isoformat(),
        "quote_witness_created_at_utc": quote_time.isoformat(),
        "target_kickoff_utc": kickoff.isoformat(),
        "quote_receipt_eligible_for_evaluation": False,
    }


def build_quote_witness_payload(
    *,
    source_witness: Mapping[str, Any],
    schedule_witness: Mapping[str, Any],
    quote_manifest_sha256: str,
    quote_source_archive_sha256: str,
    target_fixture: Mapping[str, Any],
    repository: str,
    issue_number: int,
) -> dict[str, Any]:
    """Bind the exact private at-time quote manifest to both earlier witnesses."""
    _repository_issue(repository, issue_number)
    source_payload = source_witness.get("payload") if isinstance(source_witness, Mapping) else None
    schedule_payload = schedule_witness.get("payload") if isinstance(schedule_witness, Mapping) else None
    if not isinstance(source_payload, Mapping) or not isinstance(schedule_payload, Mapping):
        raise ScheduleWitnessError("verified source and schedule witnesses are required")
    if (
        source_payload.get("schema_version") != SOURCE_WITNESS_SCHEMA
        or source_payload.get("kind") != "SOURCE_BUNDLE"
        or set(source_payload) != {
            "schema_version", "kind", "repository", "issue_number",
            "bundle_manifest_sha256", "target_fixture",
        }
    ):
        raise ScheduleWitnessError("source witness schema or fields are invalid")
    expected_schedule_fields = {
        "schema_version", "kind", "repository", "issue_number", "endpoint_path",
        "request_sha256", "response_sha256", "request_contract",
        "client_observed_at_utc", "client_observation_is_server_attested",
        "source_witness_comment_id", "source_witness_payload_sha256",
        "target_fixture",
    }
    if (
        schedule_payload.get("schema_version") != SCHEDULE_WITNESS_SCHEMA
        or schedule_payload.get("kind") != "SCHEDULE_RESPONSE"
        or set(schedule_payload) != expected_schedule_fields
        or schedule_payload.get("client_observation_is_server_attested") is not False
    ):
        raise ScheduleWitnessError("schedule witness schema or fields are invalid")
    source_digest = hashlib.sha256(_canonical(dict(source_payload))).hexdigest()
    schedule_digest = hashlib.sha256(_canonical(dict(schedule_payload))).hexdigest()
    source_id = source_witness.get("comment_id")
    schedule_id = schedule_witness.get("comment_id")
    if (
        source_digest != source_witness.get("payload_sha256")
        or schedule_digest != schedule_witness.get("payload_sha256")
        or type(source_id) is not int or source_id <= 0
        or type(schedule_id) is not int or schedule_id <= 0
    ):
        raise ScheduleWitnessError("source or schedule witness identity/digest is invalid")
    if (
        source_payload.get("repository") != repository
        or schedule_payload.get("repository") != repository
        or source_payload.get("issue_number") != issue_number
        or schedule_payload.get("issue_number") != issue_number
    ):
        raise ScheduleWitnessError("source and schedule witnesses belong to another repository or issue")
    if (
        schedule_payload.get("source_witness_comment_id") != source_id
        or schedule_payload.get("source_witness_payload_sha256") != source_digest
    ):
        raise ScheduleWitnessError("schedule witness does not reference the exact source witness")
    source_target = _source_target(source_payload.get("target_fixture"))
    schedule_target = _schedule_target(schedule_payload.get("target_fixture"))
    quote_target = _source_target(target_fixture)
    schedule_source_target = {
        "game_id": schedule_target["game_id"],
        "home_team_id": schedule_target["home_team_id"],
        "away_team_id": schedule_target["away_team_id"],
        "kickoff_utc": schedule_target["kickoff_utc"],
    }
    if source_target != schedule_source_target or source_target != quote_target:
        raise ScheduleWitnessError("source, schedule and quote bundle target fixtures differ")
    source_time = _utc(source_witness.get("created_at_utc"), "source witness server time")
    schedule_time = _utc(schedule_witness.get("created_at_utc"), "schedule witness server time")
    kickoff = _utc(quote_target["kickoff_utc"], "target kickoff")
    if not source_time < schedule_time < kickoff:
        raise ScheduleWitnessError("source and schedule server witnesses are not ordered before kickoff")
    return {
        "schema_version": SOURCE_WITNESS_SCHEMA,
        "kind": "QUOTE_BUNDLE",
        "repository": repository,
        "issue_number": issue_number,
        "bundle_manifest_sha256": _sha(quote_manifest_sha256, "quote bundle manifest SHA-256"),
        "source_archive_sha256": _sha(quote_source_archive_sha256, "quote source archive SHA-256"),
        "source_witness_comment_id": source_id,
        "source_witness_payload_sha256": source_digest,
        "schedule_witness_comment_id": schedule_id,
        "schedule_witness_payload_sha256": schedule_digest,
        "target_fixture": quote_target,
    }


def render_quote_witness_body(payload: Mapping[str, Any]) -> str:
    expected_fields = {
        "schema_version", "kind", "repository", "issue_number",
        "bundle_manifest_sha256", "source_archive_sha256",
        "source_witness_comment_id", "source_witness_payload_sha256",
        "schedule_witness_comment_id", "schedule_witness_payload_sha256",
        "target_fixture",
    }
    if (
        not isinstance(payload, Mapping)
        or set(payload) != expected_fields
        or payload.get("schema_version") != SOURCE_WITNESS_SCHEMA
        or payload.get("kind") != "QUOTE_BUNDLE"
    ):
        raise ScheduleWitnessError("quote witness payload schema or fields are invalid")
    return SOURCE_WITNESS_MARKER + "\n" + _canonical(dict(payload)).decode("utf-8")


def verify_quote_witness_comment(
    comment: Mapping[str, Any],
    *,
    source_witness: Mapping[str, Any],
    schedule_witness: Mapping[str, Any],
    quote_manifest_sha256: str,
    quote_source_archive_sha256: str,
    target_fixture: Mapping[str, Any],
    repository: str,
    issue_number: int,
    expected_author: str,
) -> dict[str, Any]:
    """Verify an unedited owner comment binding the exact private quote manifest."""
    _repository_issue(repository, issue_number)
    owner = repository.split("/", 1)[0]
    if not isinstance(expected_author, str) or expected_author.casefold() != owner.casefold():
        raise ScheduleWitnessError("expected author must be the repository owner")
    if not isinstance(comment, Mapping) or not isinstance(comment.get("user"), Mapping):
        raise ScheduleWitnessError("quote witness comment is malformed")
    if comment["user"].get("login") != expected_author:
        raise ScheduleWitnessError("quote witness comment author is not the repository owner")
    comment_id = comment.get("id")
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleWitnessError("quote witness comment ID is invalid")
    if comment.get("issue_url") != f"{API_BASE}/repos/{repository}/issues/{issue_number}":
        raise ScheduleWitnessError("quote witness comment belongs to another issue")
    if comment.get("updated_at") != comment.get("created_at"):
        raise ScheduleWitnessError("quote witness comment was edited")
    created = _utc(comment.get("created_at"), "quote witness server time")
    expected = build_quote_witness_payload(
        source_witness=source_witness,
        schedule_witness=schedule_witness,
        quote_manifest_sha256=quote_manifest_sha256,
        quote_source_archive_sha256=quote_source_archive_sha256,
        target_fixture=target_fixture,
        repository=repository,
        issue_number=issue_number,
    )
    body = comment.get("body")
    if not isinstance(body, str) or not body.startswith(SOURCE_WITNESS_MARKER + "\n"):
        raise ScheduleWitnessError("quote witness marker is missing")
    raw_json = body[len(SOURCE_WITNESS_MARKER) + 1:]
    actual = _strict_object(raw_json.encode("utf-8"), "quote witness comment", max_bytes=32_768)
    if actual != expected or _canonical(actual).decode("utf-8") != raw_json:
        raise ScheduleWitnessError("quote witness comment does not match the exact private bundle and prior witnesses")
    source_time = _utc(source_witness.get("created_at_utc"), "source witness server time")
    schedule_time = _utc(schedule_witness.get("created_at_utc"), "schedule witness server time")
    kickoff = _utc(expected["target_fixture"]["kickoff_utc"], "target kickoff")
    if not source_time < schedule_time < created < kickoff:
        raise ScheduleWitnessError("server-time order must be source < schedule < quote bundle < kickoff")
    return {
        "comment_id": comment_id,
        "created_at_utc": created.isoformat(),
        "payload": expected,
        "payload_sha256": hashlib.sha256(_canonical(expected)).hexdigest(),
    }


def create_quote_bundle_witness(
    session: Any,
    *,
    token: str,
    repository: str,
    issue_number: int,
    expected_author: str,
    source_witness_comment_id: int,
    source_manifest_sha256: str,
    source_target_fixture: Mapping[str, Any],
    schedule_witness_comment_id: int,
    schedule_request_body: bytes,
    schedule_response_body: bytes,
    schedule_response_received_at_utc: datetime | str,
    target_game_id: str | int,
    quote_manifest_sha256: str,
    quote_source_archive_sha256: str,
    quote_snapshots: list[Mapping[str, Any]],
    kickoff_utc: str,
) -> dict[str, Any]:
    """Publish/re-read a hash-only quote witness after the private quote bundle exists.

    The caller must first run verify_private_at_time_quote_bundle and pass the exact
    manifest/source-archive digests and captured_at projection returned by that
    verified bundle. This function never receives raw odds or source bytes.
    """
    _repository_issue(repository, issue_number)
    source_comment = fetch_github_comment(
        session, token=token, repository=repository,
        comment_id=source_witness_comment_id,
    )
    source_witness = verify_source_bundle_witness_comment(
        source_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        manifest_sha256=source_manifest_sha256,
        target_fixture=source_target_fixture,
    )
    schedule_comment = fetch_github_comment(
        session, token=token, repository=repository,
        comment_id=schedule_witness_comment_id,
    )
    schedule_verified = verify_schedule_witness_comment(
        schedule_comment,
        schedule_request_body,
        schedule_response_body,
        target_game_id=target_game_id,
        response_received_at_utc=schedule_response_received_at_utc,
        source_witness=source_witness,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
    )
    if not isinstance(quote_snapshots, list) or not quote_snapshots:
        raise ScheduleWitnessError("at least one verified quote snapshot is required")
    schedule_time = _utc(schedule_verified.get("created_at_utc"), "schedule witness server time")
    kickoff = _utc(kickoff_utc, "target kickoff")
    for index, row in enumerate(quote_snapshots):
        if not isinstance(row, Mapping):
            raise ScheduleWitnessError(f"quote snapshot {index} is malformed")
        captured = _utc(row.get("captured_at_utc"), f"quote snapshot {index} captured_at")
        if not schedule_time < captured < kickoff:
            raise ScheduleWitnessError("provider quote capture is outside the schedule-witnessed pre-kickoff window")
    target = _source_target(source_target_fixture)
    if _utc(target["kickoff_utc"], "source target kickoff") != kickoff:
        raise ScheduleWitnessError("quote witness kickoff differs from the verified source fixture")
    payload = build_quote_witness_payload(
        source_witness=source_witness,
        schedule_witness=schedule_verified,
        quote_manifest_sha256=quote_manifest_sha256,
        quote_source_archive_sha256=quote_source_archive_sha256,
        target_fixture=target,
        repository=repository,
        issue_number=issue_number,
    )
    if not callable(getattr(session, "post", None)):
        raise ScheduleWitnessError("an explicit GitHub HTTP session with post() is required")
    create_url = f"{API_BASE}/repos/{repository}/issues/{issue_number}/comments"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    response = None
    try:
        response = session.post(
            create_url,
            json={"body": render_quote_witness_body(payload)},
            headers=headers,
            timeout=(5, 20),
            allow_redirects=False,
        )
        if (
            getattr(response, "status_code", None) != 201
            or getattr(response, "history", None)
            or getattr(response, "url", create_url) != create_url
        ):
            raise ScheduleWitnessError("GitHub did not create the quote witness cleanly")
        headers_map = getattr(response, "headers", None)
        content_type = ""
        if isinstance(headers_map, Mapping):
            for key, value in headers_map.items():
                if str(key).casefold() == "content-type":
                    content_type = str(value).split(";", 1)[0].strip().casefold()
                    break
        if content_type != "application/json":
            raise ScheduleWitnessError("GitHub quote witness creation response is not JSON")
        created = response.json()
        comment_id = created.get("id") if isinstance(created, Mapping) else None
        if type(comment_id) is not int or comment_id <= 0:
            raise ScheduleWitnessError("GitHub returned an invalid quote witness comment ID")
    except ScheduleWitnessError:
        raise
    except Exception as exc:
        raise ScheduleWitnessError("GitHub quote witness publication failed") from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass

    # Re-read all three owner-authored comments after publication so the returned
    # proof is based on the exact comments as they exist after the quote witness.
    final_source_comment = fetch_github_comment(
        session, token=token, repository=repository,
        comment_id=source_witness_comment_id,
    )
    final_source_witness = verify_source_bundle_witness_comment(
        final_source_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        manifest_sha256=source_manifest_sha256,
        target_fixture=source_target_fixture,
    )
    final_schedule_comment = fetch_github_comment(
        session, token=token, repository=repository,
        comment_id=schedule_witness_comment_id,
    )
    final_schedule_witness = verify_schedule_witness_comment(
        final_schedule_comment,
        schedule_request_body,
        schedule_response_body,
        target_game_id=target_game_id,
        response_received_at_utc=schedule_response_received_at_utc,
        source_witness=final_source_witness,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
    )
    saved_comment = fetch_github_comment(
        session, token=token, repository=repository, comment_id=comment_id,
    )
    quote_verified = verify_quote_witness_comment(
        saved_comment,
        source_witness=final_source_witness,
        schedule_witness=final_schedule_witness,
        quote_manifest_sha256=quote_manifest_sha256,
        quote_source_archive_sha256=quote_source_archive_sha256,
        target_fixture=target,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
    )
    proof = verify_source_schedule_quote_order(
        final_source_witness,
        final_schedule_witness,
        quote_verified,
        quote_snapshots,
        kickoff_utc=kickoff.isoformat(),
    )
    return {**quote_verified, "proof": proof}
