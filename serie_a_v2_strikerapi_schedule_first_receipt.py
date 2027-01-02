"""Manual-only, source-independent schedule-first receipt builder for original V2.

This offline module turns exact, already-captured StrikerAPI list_games request
and response bytes into the schedule witness payload consumed by
serie_a_v2_strikerapi_schedule_first_witness_chain.py. It does not call a
provider, GitHub, Supabase, or a model; it does not read odds or target outcomes.
The caller must keep raw request/response bytes in owner-only private storage.
The returned GitHub comment body contains only hashes, fixture identity, and
closed research-only flags. Its GitHub server timestamp is authenticated later
by the existing schedule-first witness-chain verifier.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import date, datetime, timezone
from typing import Any, Mapping

from serie_a_v2_strikerapi_credit_plan import project_scheduled_fixture_response
from serie_a_v2_strikerapi_schedule_first_witness_chain import (
    SCHEDULE_SCHEMA,
    WITNESS_COMMENT_MARKERS,
)

MAX_REQUEST_BYTES = 16_384
MAX_RESPONSE_BYTES = 2_000_000
REQUEST_FIELDS = frozenset({
    "date", "league", "limit", "offset", "season", "stage", "status", "team",
})
PAYLOAD_FIELDS = frozenset({
    "schema_version", "kind", "repository", "issue_number",
    "request_sha256", "response_sha256", "target_fixture",
    "target_outcomes_read", "no_bet", "evaluation_eligible",
})
TARGET_FIELDS = frozenset({"game_id", "home_team_id", "away_team_id", "kickoff_utc"})
REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
SEASON_START = date(2026, 7, 1)
SEASON_END = date(2027, 7, 1)


class ScheduleReceiptError(ValueError):
    """Raised when an exact schedule-first receipt is unsafe or ambiguous."""


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ScheduleReceiptError("receipt payload is not finite canonical JSON") from exc


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScheduleReceiptError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ScheduleReceiptError(f"non-standard JSON constant is forbidden: {value}")


def _parse_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise ScheduleReceiptError("non-finite JSON number is forbidden")
    return number


def _strict_object(raw: bytes, label: str, *, max_bytes: int) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw or len(raw) > max_bytes:
        raise ScheduleReceiptError(f"{label} bytes are empty or exceed the fixed size limit")
    try:
        value = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_constant,
            parse_float=_parse_float,
        )
    except ScheduleReceiptError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ScheduleReceiptError(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ScheduleReceiptError(f"{label} must be a JSON object")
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
            raise ScheduleReceiptError(f"{label} must be ISO-8601") from exc
    else:
        raise ScheduleReceiptError(f"{label} must be ISO-8601")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ScheduleReceiptError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _identifier(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ScheduleReceiptError(f"{label} must be a non-empty string or integer")
    result = str(value).strip()
    if not result or "\r" in result or "\n" in result:
        raise ScheduleReceiptError(f"{label} must be non-empty and single-line")
    return result


def _repository_issue(repository: str, issue_number: int) -> None:
    if not isinstance(repository, str) or REPOSITORY_RE.fullmatch(repository) is None:
        raise ScheduleReceiptError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleReceiptError("issue_number must be a positive integer")


def _request_contract(request_body: bytes) -> dict[str, Any]:
    request = _strict_object(request_body, "schedule request", max_bytes=MAX_REQUEST_BYTES)
    if _canonical(request) != request_body:
        raise ScheduleReceiptError("schedule request must use exact canonical JSON bytes")
    if set(request) != REQUEST_FIELDS:
        raise ScheduleReceiptError("request must use the exact team/date-scoped Serie A schedule contract")
    if (
        str(request.get("league", "")).casefold() != "seriea"
        or type(request.get("season")) is not int
        or request.get("season") != 2026
        or str(request.get("stage", "")).casefold() != "league"
        or str(request.get("status", "")).casefold() != "scheduled"
    ):
        raise ScheduleReceiptError("request is not the 2026/27 Serie A scheduled-fixture contract")
    _identifier(request.get("team"), "request team")
    target_date = request.get("date")
    if not isinstance(target_date, str):
        raise ScheduleReceiptError("request date must be an exact UTC YYYY-MM-DD string")
    try:
        parsed_date = date.fromisoformat(target_date)
    except ValueError as exc:
        raise ScheduleReceiptError("request date must be an exact UTC YYYY-MM-DD string") from exc
    if parsed_date.isoformat() != target_date or not SEASON_START <= parsed_date < SEASON_END:
        raise ScheduleReceiptError("request date is outside the frozen 2026/27 Serie A season scope")
    limit = request.get("limit")
    offset = request.get("offset")
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ScheduleReceiptError("request limit must be an integer from 1 through 200")
    if type(offset) is not int or offset != 0:
        raise ScheduleReceiptError("schedule-first discovery requires the first page with offset zero")
    return request


def build_schedule_first_request_body(
    *,
    team_id: str | int,
    target_date: str,
    limit: int = 200,
) -> bytes:
    """Build the exact manual-only request; this function performs no network I/O."""
    normalized_team = _identifier(team_id, "target team ID")
    if not isinstance(target_date, str):
        raise ScheduleReceiptError("target_date must be an exact YYYY-MM-DD string")
    try:
        parsed_date = date.fromisoformat(target_date)
    except ValueError as exc:
        raise ScheduleReceiptError("target_date must be an exact YYYY-MM-DD string") from exc
    if parsed_date.isoformat() != target_date or not SEASON_START <= parsed_date < SEASON_END:
        raise ScheduleReceiptError("target_date is outside the frozen 2026/27 Serie A season scope")
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ScheduleReceiptError("limit must be an integer from 1 through 200")
    return _canonical({
        "date": target_date,
        "league": "seriea",
        "limit": limit,
        "offset": 0,
        "season": 2026,
        "stage": "league",
        "status": "scheduled",
        "team": normalized_team,
    })


def _target_fixture(row: Mapping[str, Any]) -> dict[str, str]:
    if not isinstance(row, Mapping):
        raise ScheduleReceiptError("scheduled fixture projection must be an object")
    target = {
        "game_id": _identifier(row.get("game_id"), "scheduled game ID"),
        "home_team_id": _identifier(row.get("home_team_id"), "scheduled home team ID"),
        "away_team_id": _identifier(row.get("away_team_id"), "scheduled away team ID"),
        "kickoff_utc": _utc(row.get("kickoff_utc"), "scheduled kickoff").isoformat(),
    }
    if target["home_team_id"] == target["away_team_id"]:
        raise ScheduleReceiptError("scheduled home and away team IDs must differ")
    return target


def build_schedule_first_witness_payload(
    request_body: bytes,
    response_body: bytes,
    *,
    response_received_at_utc: datetime | str,
    repository: str,
    issue_number: int,
) -> dict[str, Any]:
    """Build the source-independent schedule witness payload from exact raw bytes.

    The response is accepted only when the existing frozen outcome-blind
    projection proves a single future Serie A league fixture for the exact
    requested team and UTC date, with a zero completed-match summary. No
    source bundle, quote, odds, result, inference, or provider call is needed.
    """
    _repository_issue(repository, issue_number)
    request = _request_contract(request_body)
    received = _utc(response_received_at_utc, "response_received_at_utc")

    envelope = _strict_object(response_body, "schedule response", max_bytes=MAX_RESPONSE_BYTES)
    if set(envelope) != {"data"} or not isinstance(envelope.get("data"), dict):
        raise ScheduleReceiptError("REST response must contain only the documented data envelope")
    data = envelope["data"]
    if "next_offset" not in data or data.get("next_offset") is not None:
        raise ScheduleReceiptError("schedule response must be the complete first page with next_offset=null")

    try:
        projected = project_scheduled_fixture_response(data, as_of_utc=received)
    except Exception as exc:
        raise ScheduleReceiptError("schedule response failed the frozen outcome-blind fixture projection") from exc
    if len(projected) != 1:
        raise ScheduleReceiptError("team/date-scoped schedule must resolve exactly one fixture")
    row = projected[0]
    if row.get("match_date") != request["date"]:
        raise ScheduleReceiptError("scheduled fixture date differs from the exact request date")
    team_id = request["team"]
    if team_id not in {
        str(row.get("home_team_id", "")).strip(),
        str(row.get("away_team_id", "")).strip(),
    }:
        raise ScheduleReceiptError("scheduled fixture does not match the exact request team filter")
    target = _target_fixture(row)
    if _utc(target["kickoff_utc"], "scheduled kickoff").date().isoformat() != request["date"]:
        raise ScheduleReceiptError("scheduled kickoff UTC date differs from the exact request date")
    if not received < _utc(target["kickoff_utc"], "scheduled kickoff"):
        raise ScheduleReceiptError("schedule response was not observed before the target kickoff")

    return {
        "schema_version": SCHEDULE_SCHEMA,
        "kind": "SCHEDULE_RESPONSE",
        "repository": repository,
        "issue_number": issue_number,
        "request_sha256": hashlib.sha256(request_body).hexdigest(),
        "response_sha256": hashlib.sha256(response_body).hexdigest(),
        "target_fixture": target,
        "target_outcomes_read": False,
        "no_bet": True,
        "evaluation_eligible": False,
    }


def render_schedule_first_witness_body(payload: Mapping[str, Any]) -> str:
    """Render the minimal owner-posted schedule witness; raw data stays private."""
    if not isinstance(payload, Mapping) or set(payload) != PAYLOAD_FIELDS:
        raise ScheduleReceiptError("schedule witness payload fields differ from the frozen chain schema")
    repository = payload.get("repository")
    issue_number = payload.get("issue_number")
    _repository_issue(repository, issue_number)
    if (
        payload.get("schema_version") != SCHEDULE_SCHEMA
        or payload.get("kind") != "SCHEDULE_RESPONSE"
        or payload.get("target_outcomes_read") is not False
        or payload.get("no_bet") is not True
        or payload.get("evaluation_eligible") is not False
    ):
        raise ScheduleReceiptError("schedule witness must remain outcome-blind, NO_BET and evaluation-ineligible")
    for key in ("request_sha256", "response_sha256"):
        value = payload.get(key)
        if not isinstance(value, str) or SHA_RE.fullmatch(value) is None:
            raise ScheduleReceiptError(f"{key} must be a lowercase SHA-256 digest")
    target = payload.get("target_fixture")
    if not isinstance(target, Mapping) or set(target) != TARGET_FIELDS:
        raise ScheduleReceiptError("schedule witness target fixture schema is invalid")
    _target_fixture(target)
    return WITNESS_COMMENT_MARKERS["schedule"] + "\n" + _canonical(dict(payload)).decode("utf-8")


def prepare_schedule_first_receipt(
    request_body: bytes,
    response_body: bytes,
    *,
    response_received_at_utc: datetime | str,
    repository: str,
    issue_number: int,
) -> dict[str, Any]:
    """Return a local, explicitly unverified-time receipt and its owner-posted body."""
    payload = build_schedule_first_witness_payload(
        request_body,
        response_body,
        response_received_at_utc=response_received_at_utc,
        repository=repository,
        issue_number=issue_number,
    )
    return {
        "payload": payload,
        "comment_body": render_schedule_first_witness_body(payload),
        "request_sha256": payload["request_sha256"],
        "response_sha256": payload["response_sha256"],
        "target_fixture": dict(payload["target_fixture"]),
        "client_observed_at_utc_unverified": _utc(
            response_received_at_utc, "response_received_at_utc"
        ).isoformat(),
        "target_outcomes_read": False,
        "target_market_data_read": False,
        "evaluation_eligible": False,
        "no_bet": True,
        "provider_requests_performed": 0,
        "supabase_writes": 0,
        "model_inference_performed": False,
    }


def verify_schedule_first_receipt(
    request_body: bytes,
    response_body: bytes,
    payload: Mapping[str, Any],
    *,
    response_received_at_utc: datetime | str,
    repository: str,
    issue_number: int,
) -> dict[str, Any]:
    """Rebuild and compare the payload against the exact private bytes."""
    expected = build_schedule_first_witness_payload(
        request_body,
        response_body,
        response_received_at_utc=response_received_at_utc,
        repository=repository,
        issue_number=issue_number,
    )
    if not isinstance(payload, Mapping) or dict(payload) != expected:
        raise ScheduleReceiptError("schedule witness payload does not bind the exact request/response bytes")
    return {
        "verified": True,
        "request_sha256": expected["request_sha256"],
        "response_sha256": expected["response_sha256"],
        "target_fixture": dict(expected["target_fixture"]),
        "target_outcomes_read": False,
        "evaluation_eligible": False,
        "no_bet": True,
    }
