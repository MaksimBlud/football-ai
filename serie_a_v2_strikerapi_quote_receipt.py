"""Fail-closed offline receipt validator for actual StrikerAPI 1X2 snapshots.

This module consumes a source receipt that has already been verified against
its private source-capture bundle. It validates the exact REST request/response
bytes for get_line_movement and uses each bookmaker snapshot's own captured_at
timestamp. It never uses the caller-supplied legacy quote_time as evidence.

No HTTP, API key, filesystem, database, model, or inference. Any non-null target-outcome value is rejected before the market projection is built; explicit JSON null placeholders on a scheduled fixture are not outcomes.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

API_PATH = "/v1/get_line_movement"
SCHEMA_VERSION = "SERIE_A_V2_STRIKERAPI_TARGET_QUOTE_RECEIPT_V1"
MAX_REQUEST_BYTES = 8_192
MAX_RESPONSE_BYTES = 4_000_000
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REQUEST_FIELDS = frozenset({"game_id", "league"})
_TARGET_FIELDS = frozenset({"game_id", "home_team_id", "away_team_id", "kickoff_utc"})
_SOURCE_FIELDS = frozenset({
    "raw_response_sha256",
    "captured_at_utc",
    "provider_updated_at_utc",
    "target_kickoff_utc",
    "request_league",
    "target_game_id",
    "target_home_team_id",
    "target_away_team_id",
})
_FORBIDDEN_TARGET_OUTCOME_KEYS = frozenset({
    "result", "outcome", "home_goals", "away_goals",
    "home_score", "away_score", "score", "final_score",
})


class StrikerApiQuoteReceiptError(ValueError):
    """Raised when an actual pre-kickoff quote cannot be proven."""


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise StrikerApiQuoteReceiptError(f"{label} must be an object")
    return value


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate keys instead of silently accepting parser-dependent JSON."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise StrikerApiQuoteReceiptError(f"response contains duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_target_outcome_fields(value: Any) -> None:
    """Reject every non-null target-outcome value anywhere in a quote response.

    Scheduled fixtures may expose the documented result/score keys with JSON
    null values. Null carries no outcome and is accepted; any non-null value,
    including zero, an empty string, or a nested object, fails closed. Values
    are never copied into a receipt, log, or feature projection.
    """
    stack: list[tuple[str, Any]] = [("response", value)]
    while stack:
        path, current = stack.pop()
        if isinstance(current, Mapping):
            for key, child in current.items():
                if isinstance(key, str):
                    normalized = key.strip().casefold()
                    if normalized in _FORBIDDEN_TARGET_OUTCOME_KEYS:
                        if child is not None:
                            raise StrikerApiQuoteReceiptError(
                                f"quote response contains forbidden target outcome value: {path}.{key}"
                            )
                        continue
                    stack.append((f"{path}.{key}", child))
        elif isinstance(current, list):
            for index, child in enumerate(current):
                stack.append((f"{path}[{index}]", child))


def _reject_json_constant(value: str) -> None:
    raise StrikerApiQuoteReceiptError(f"response contains non-standard JSON constant: {value}")


def _finite_json_float(value: str) -> float:
    parsed = float(value)
    if not math.isfinite(parsed):
        raise StrikerApiQuoteReceiptError("JSON contains a non-finite numeric value")
    return parsed


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise StrikerApiQuoteReceiptError(f"{label} must be a non-empty string or integer id")
    result = str(value).strip()
    if not result:
        raise StrikerApiQuoteReceiptError(f"{label} must be a non-empty string or integer id")
    return result


def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        raw = value.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise StrikerApiQuoteReceiptError(
                f"{label} must be an ISO-8601 timestamp"
            ) from exc
    else:
        raise StrikerApiQuoteReceiptError(f"{label} must be an ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise StrikerApiQuoteReceiptError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise StrikerApiQuoteReceiptError("receipt data must be finite JSON values") from exc


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _expected_hash(value: Any, label: str) -> str:
    digest = _text(value, label).lower()
    if _SHA256.fullmatch(digest) is None:
        raise StrikerApiQuoteReceiptError(f"{label} must be a 64-character hexadecimal SHA-256")
    return digest


def _american_price(value: Any, label: str) -> int | float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise StrikerApiQuoteReceiptError(f"{label} must be a finite non-zero American price")
    number = float(value)
    if not math.isfinite(number) or abs(number) < 100:
        raise StrikerApiQuoteReceiptError(f"{label} must be a finite American moneyline price with absolute value at least 100")
    return value



def _optional_pregame_timing(row: Mapping[str, Any], label: str) -> tuple[dict[str, Any], bool, bool]:
    """Cross-check provider timing metadata when present; never trust is_pregame alone."""
    projection: dict[str, Any] = {}
    has_minutes = "minutes_before_scheduled_start" in row
    has_is_pregame = "is_pregame" in row
    if has_minutes:
        minutes = row.get("minutes_before_scheduled_start")
        if (
            isinstance(minutes, bool)
            or not isinstance(minutes, (int, float))
            or not math.isfinite(float(minutes))
            or float(minutes) <= 0
        ):
            raise StrikerApiQuoteReceiptError(
                f"{label}.minutes_before_scheduled_start must be finite and strictly positive"
            )
        projection["minutes_before_scheduled_start"] = minutes
    if has_is_pregame:
        flag = row.get("is_pregame")
        if not isinstance(flag, bool):
            raise StrikerApiQuoteReceiptError(f"{label}.is_pregame must be a boolean")
        if flag is not True:
            raise StrikerApiQuoteReceiptError(f"{label}.is_pregame must be true when supplied")
        projection["is_pregame"] = True
    return projection, has_minutes, has_is_pregame


def validate_strikerapi_target_quote_receipt(
    raw_request_body: bytes,
    raw_response_body: bytes,
    *,
    expected_request_sha256: str,
    expected_response_sha256: str,
    source_receipt: Mapping[str, Any],
    target_fixture: Mapping[str, Any],
    request_method: str,
    request_path: str,
    request_started_at_utc: datetime | str,
    response_received_at_utc: datetime | str,
) -> dict[str, Any]:
    """Validate a real get_line_movement response against a verified source receipt.

    The source receipt must come from verify_private_capture_bundle() and be the
    per-match source_receipt object, not a caller-created timestamp-only record.
    Request/response timestamps are caller-supplied and are not authenticated by
    this offline module; a private HTTP client must bind them to the real exchange
    before any receipt can be evaluation-eligible. The actual quote time is taken
    only from movement[*][*].captured_at.

    Snapshots at/before source capture are excluded. Every admitted snapshot must
    be strictly after source capture, no later than response receipt, and strictly
    before scheduled kickoff. The response itself must be received before kickoff;
    otherwise the function rejects before JSON parsing, so it cannot inspect a
    completed target fixture's outcome.
    """
    if not isinstance(raw_request_body, (bytes, bytearray)) or not raw_request_body:
        raise StrikerApiQuoteReceiptError("raw_request_body must be non-empty bytes")
    if len(raw_request_body) > MAX_REQUEST_BYTES:
        raise StrikerApiQuoteReceiptError("request body exceeds the fixed size limit")
    if not isinstance(raw_response_body, (bytes, bytearray)) or not raw_response_body:
        raise StrikerApiQuoteReceiptError("raw_response_body must be non-empty bytes")
    if len(raw_response_body) > MAX_RESPONSE_BYTES:
        raise StrikerApiQuoteReceiptError("response body exceeds the fixed size limit")

    request_bytes = bytes(raw_request_body)
    response_bytes = bytes(raw_response_body)
    expected_request = _expected_hash(expected_request_sha256, "expected_request_sha256")
    expected_response = _expected_hash(expected_response_sha256, "expected_response_sha256")
    request_sha = _sha256(request_bytes)
    response_sha = _sha256(response_bytes)
    if request_sha != expected_request:
        raise StrikerApiQuoteReceiptError("request body SHA-256 mismatch")
    if response_sha != expected_response:
        raise StrikerApiQuoteReceiptError("response body SHA-256 mismatch")

    if request_method != "POST" or request_path != API_PATH:
        raise StrikerApiQuoteReceiptError("request must be POST /v1/get_line_movement")

    source = _mapping(source_receipt, "source_receipt")
    missing_source = _SOURCE_FIELDS - set(source)
    if missing_source:
        raise StrikerApiQuoteReceiptError(
            "verified per-match source receipt is missing required fields"
        )
    source_sha = _expected_hash(source.get("raw_response_sha256"), "source_receipt.raw_response_sha256")
    source_capture = _utc(source.get("captured_at_utc"), "source_receipt.captured_at_utc")
    provider_updated = _utc(
        source.get("provider_updated_at_utc"),
        "source_receipt.provider_updated_at_utc",
    )
    source_kickoff = _utc(source.get("target_kickoff_utc"), "source_receipt.target_kickoff_utc")
    if _text(source.get("request_league"), "source_receipt.request_league").casefold() != "seriea":
        raise StrikerApiQuoteReceiptError("source receipt must attest request_league=seriea")
    if provider_updated > source_capture:
        raise StrikerApiQuoteReceiptError("provider update is later than the verified source capture")

    target = _mapping(target_fixture, "target_fixture")
    if set(target) != _TARGET_FIELDS:
        raise StrikerApiQuoteReceiptError("target_fixture must contain exactly the four identity fields")
    target_game_id = _text(target.get("game_id"), "target_fixture.game_id")
    target_home_id = _text(target.get("home_team_id"), "target_fixture.home_team_id")
    target_away_id = _text(target.get("away_team_id"), "target_fixture.away_team_id")
    if target_home_id == target_away_id:
        raise StrikerApiQuoteReceiptError("target home and away team IDs must differ")
    if _text(source.get("target_game_id"), "source_receipt.target_game_id") != target_game_id:
        raise StrikerApiQuoteReceiptError("source receipt belongs to a different target game")
    if _text(source.get("target_home_team_id"), "source_receipt.target_home_team_id") != target_home_id:
        raise StrikerApiQuoteReceiptError("source receipt belongs to a different target home team")
    if _text(source.get("target_away_team_id"), "source_receipt.target_away_team_id") != target_away_id:
        raise StrikerApiQuoteReceiptError("source receipt belongs to a different target away team")
    kickoff = _utc(target.get("kickoff_utc"), "target_fixture.kickoff_utc")
    if source_kickoff != kickoff:
        raise StrikerApiQuoteReceiptError("source receipt belongs to a different target kickoff")
    if not source_capture < kickoff:
        raise StrikerApiQuoteReceiptError("source capture must precede target kickoff")

    request_started = _utc(request_started_at_utc, "request_started_at_utc")
    response_received = _utc(response_received_at_utc, "response_received_at_utc")
    if not source_capture < request_started:
        raise StrikerApiQuoteReceiptError("quote request must start strictly after source capture")
    if response_received < request_started:
        raise StrikerApiQuoteReceiptError("response cannot be received before request start")
    if response_received >= kickoff:
        raise StrikerApiQuoteReceiptError(
            "quote response must be received strictly before target kickoff"
        )

    try:
        request_payload = json.loads(
            request_bytes.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=_reject_json_constant,
            parse_float=_finite_json_float,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StrikerApiQuoteReceiptError("request body must be valid UTF-8 JSON") from exc
    request_payload = _mapping(request_payload, "request body")
    if set(request_payload) != _REQUEST_FIELDS:
        raise StrikerApiQuoteReceiptError("request body must contain exactly game_id and league")
    if _text(request_payload.get("game_id"), "request.game_id") != target_game_id:
        raise StrikerApiQuoteReceiptError("request game_id does not match target fixture")
    if _text(request_payload.get("league"), "request.league").casefold() != "seriea":
        raise StrikerApiQuoteReceiptError("quote request league must be explicitly set to seriea")
    if request_bytes != _canonical_json(dict(request_payload)):
        raise StrikerApiQuoteReceiptError("request body is not canonical JSON")

    # This guard uses caller-supplied receipt metadata and is deliberately before
    # JSON parsing. A private HTTP client must bind these times to the actual
    # exchange; this offline validator never marks its output evaluation-eligible.
    # A late response is discarded without opening target outcome fields.
    try:
        root = json.loads(
            response_bytes.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=_reject_json_constant,
            parse_float=_finite_json_float,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StrikerApiQuoteReceiptError("quote response must be valid UTF-8 JSON") from exc
    root = _mapping(root, "response")
    _reject_target_outcome_fields(root)
    payload = _mapping(root.get("data"), "response.data")
    game = _mapping(payload.get("game"), "response.data.game")
    if _text(game.get("game_id"), "game.game_id") != target_game_id:
        raise StrikerApiQuoteReceiptError("quote response game_id does not match target fixture")
    if _text(game.get("status"), "game.status").casefold() != "scheduled":
        raise StrikerApiQuoteReceiptError("target fixture must still be scheduled")
    if _utc(game.get("starts_at"), "game.starts_at") != kickoff:
        raise StrikerApiQuoteReceiptError("quote response kickoff does not match target fixture")
    home = _mapping(game.get("home"), "game.home")
    away = _mapping(game.get("away"), "game.away")
    if _text(home.get("team_id"), "game.home.team_id") != target_home_id:
        raise StrikerApiQuoteReceiptError("quote response home team does not match target fixture")
    if _text(away.get("team_id"), "game.away.team_id") != target_away_id:
        raise StrikerApiQuoteReceiptError("quote response away team does not match target fixture")

    movement = _mapping(payload.get("movement"), "response.data.movement")
    if not movement:
        raise StrikerApiQuoteReceiptError("quote response contains no bookmaker movement")

    admitted: list[dict[str, Any]] = []
    seen_snapshot_keys: set[tuple[str, str]] = set()
    before_source_count = 0
    incomplete_count = 0
    provider_minutes_checked_count = 0
    provider_minutes_missing_count = 0
    provider_is_pregame_checked_count = 0
    provider_is_pregame_missing_count = 0
    for bookmaker_value, raw_rows in movement.items():
        bookmaker = _text(bookmaker_value, "movement bookmaker")
        if not isinstance(raw_rows, list):
            raise StrikerApiQuoteReceiptError("each bookmaker movement value must be a list")
        for index, raw_row in enumerate(raw_rows):
            row = _mapping(raw_row, f"movement.{bookmaker}[{index}]")
            row_label = f"movement.{bookmaker}[{index}]"
            captured = _utc(row.get("captured_at"), f"{row_label}.captured_at")
            pregame_projection, has_minutes, has_is_pregame = _optional_pregame_timing(row, row_label)
            provider_minutes_checked_count += int(has_minutes)
            provider_minutes_missing_count += int(not has_minutes)
            provider_is_pregame_checked_count += int(has_is_pregame)
            provider_is_pregame_missing_count += int(not has_is_pregame)
            snapshot_key = (bookmaker, captured.isoformat())
            if snapshot_key in seen_snapshot_keys:
                raise StrikerApiQuoteReceiptError(
                    "quote response contains duplicate bookmaker/captured_at snapshots"
                )
            seen_snapshot_keys.add(snapshot_key)
            if captured >= kickoff:
                raise StrikerApiQuoteReceiptError("a quote snapshot is not strictly before kickoff")
            if captured > response_received:
                raise StrikerApiQuoteReceiptError("quote snapshot is later than the response receipt")
            if captured <= source_capture:
                before_source_count += 1
                continue

            prices = (row.get("home_ml"), row.get("draw_ml"), row.get("away_ml"))
            if any(value is None for value in prices):
                incomplete_count += 1
                continue
            admitted_snapshot = {
                "bookmaker": bookmaker,
                "captured_at_utc": captured.isoformat(),
                "home_ml": _american_price(prices[0], f"{bookmaker}.home_ml"),
                "draw_ml": _american_price(prices[1], f"{bookmaker}.draw_ml"),
                "away_ml": _american_price(prices[2], f"{bookmaker}.away_ml"),
            }
            admitted_snapshot.update(pregame_projection)
            admitted.append(admitted_snapshot)

    if not admitted:
        raise StrikerApiQuoteReceiptError(
            "no complete 1X2 quote snapshot was captured after the verified source"
        )
    admitted.sort(key=lambda item: (item["captured_at_utc"], item["bookmaker"]))
    quote_times = [_utc(item["captured_at_utc"], "admitted quote captured_at") for item in admitted]
    earliest = min(quote_times)
    latest = max(quote_times)
    if not source_capture < earliest <= latest < kickoff:
        raise StrikerApiQuoteReceiptError("actual quote snapshots do not satisfy source/quote/kickoff order")

    source_receipt_sha = _sha256(_canonical_json(dict(source)))
    receipt: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "request_method": request_method,
        "request_path": request_path,
        "request_body_sha256": request_sha,
        "response_body_sha256": response_sha,
        "source_response_sha256": source_sha,
        "source_receipt_sha256": source_receipt_sha,
        "source_captured_at_utc": source_capture.isoformat(),
        "provider_updated_at_utc": provider_updated.isoformat(),
        "quote_request_started_at_utc": request_started.isoformat(),
        "quote_response_received_at_utc": response_received.isoformat(),
        "target_game_id": target_game_id,
        "target_home_team_id": target_home_id,
        "target_away_team_id": target_away_id,
        "target_kickoff_utc": kickoff.isoformat(),
        "earliest_quote_captured_at_utc": earliest.isoformat(),
        "latest_quote_captured_at_utc": latest.isoformat(),
        "quote_snapshot_count": len(admitted),
        "bookmaker_count": len({item["bookmaker"] for item in admitted}),
        "pre_source_snapshot_count": before_source_count,
        "incomplete_1x2_snapshot_count": incomplete_count,
        "provider_minutes_before_scheduled_start_checked_count": provider_minutes_checked_count,
        "provider_minutes_before_scheduled_start_missing_count": provider_minutes_missing_count,
        "provider_is_pregame_checked_count": provider_is_pregame_checked_count,
        "provider_is_pregame_missing_count": provider_is_pregame_missing_count,
        "strict_pregame_time_basis": "captured_at_before_target_kickoff; minutes_before_scheduled_start_must_be_positive_when_present; is_pregame_is_supplementary_only",
        "source_before_all_admitted_quotes": True,
        "all_admitted_quotes_strictly_pre_kickoff": True,
        "target_outcome_fields_used": False,
        "network_exchange_timestamp_attestation": "CALLER_SUPPLIED_UNVERIFIED",
        "source_bundle_verification_required": True,
        "quote_receipt_eligible_for_evaluation": False,
        "market": "1X2",
        "snapshots": admitted,
    }
    receipt["quote_receipt_sha256"] = _sha256(_canonical_json(receipt))
    return receipt
