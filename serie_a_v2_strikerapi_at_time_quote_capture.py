"""Strict source-before-quote validation and private capture for StrikerAPI at-time 1X2 lines.

The REST response contains both at_time and later closing/derived fields. Only at_time
is projected for research; closing, line_change and implied_probability_change are
deliberately discarded. No network request occurs unless the caller explicitly supplies
a session and API key.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from serie_a_v2_strikerapi_private_capture import (
    MAX_MANIFEST_BYTES,
    MAX_REQUEST_BYTES,
    MAX_RESPONSE_BYTES,
    MAX_VALIDATED_PROJECTION_BYTES,
    READ_CHUNK_BYTES,
    REQUEST_TIMEOUT,
    _canonical_json,
    _clock_now,
    _safe_private_directory,
    _sha256,
    _write_once,
)
from serie_a_v2_strikerapi_rate_limit import (
    DEFAULT_STRIKERAPI_RATE_LIMITER,
    StrikerApiRateLimiter,
)
from serie_a_v2_strikerapi_rights_gate import (
    StrikerApiRightsGateError,
    require_strikerapi_quote_capture_authorized,
)

QUOTE_API_URL = "https://mcp.strikerapi.com/v1/get_line_at_time"
QUOTE_API_PATH = "/v1/get_line_at_time"
QUOTE_SCHEMA_VERSION = "SERIE_A_V2_STRIKERAPI_AT_TIME_QUOTE_V1"
CAPTURE_SCHEMA_VERSION = "SERIE_A_V2_STRIKERAPI_AT_TIME_PRIVATE_CAPTURE_V1"
MAX_SOURCE_ARCHIVE_BYTES = 12_000_000
MAX_SOURCE_AGE_SECONDS = 24 * 60 * 60

EXPECTED_MANIFEST_FILES = {
    "request": "request.json",
    "response": "response.bin",
    "source_archive": "source_archive.zip",
    "validated_projection": "validated.json",
}
EXPECTED_BUNDLE_FILES = {
    **EXPECTED_MANIFEST_FILES,
    "manifest": "manifest.json",
}


class AtTimeQuoteError(ValueError):
    """Raised when an at-time market snapshot cannot be safely attested."""


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AtTimeQuoteError(f"{label} must be a non-empty string")
    return value.strip()


def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise AtTimeQuoteError(f"{label} must be an ISO-8601 timestamp") from exc
    else:
        raise AtTimeQuoteError(f"{label} must be an aware datetime or ISO-8601 string")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise AtTimeQuoteError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _sha(value: Any, label: str) -> str:
    digest = _text(value, label).lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise AtTimeQuoteError(f"{label} must be a 64-character hexadecimal SHA-256")
    return digest


def _finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise AtTimeQuoteError(f"{label} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise AtTimeQuoteError(f"{label} must be a finite number")
    return number

def _validate_prices_payload(value: Any, label: str) -> tuple[str | dict[str, Any], str]:
    """Preserve either currently published prices shape without interpreting odds.

    The rendered endpoint page says string while the OpenAPI 3.1 response schema
    says object<string, number|null>. The exact REST response bytes are retained
    separately; this projection accepts either documented container and never
    converts prices to decimal odds, probabilities, or a market anchor.
    """
    if isinstance(value, str):
        return _text(value, label), "string"
    if isinstance(value, dict):
        if not value:
            raise AtTimeQuoteError(f"{label} object must not be empty")
        preserved: dict[str, Any] = {}
        for key, price in value.items():
            if not isinstance(key, str) or not key.strip():
                raise AtTimeQuoteError(f"{label} object keys must be non-empty strings")
            if price is not None:
                _finite_number(price, f"{label}.{key}")
            preserved[key] = price
        return preserved, "object"
    raise AtTimeQuoteError(f"{label} must match a documented string or object payload")


def _validate_fixture_identity_binding(
    binding: Mapping[str, Any] | None,
    *,
    game_id: str,
    expected_home_abbrev: str,
    expected_away_abbrev: str,
    kickoff: datetime,
) -> dict[str, Any] | None:
    """Revalidate the outcome-blind fixture identity payload stored with a quote."""
    if binding is None:
        return None
    if not isinstance(binding, Mapping):
        raise AtTimeQuoteError("fixture identity binding must be an object")
    required_binding_fields = {
        "game_id",
        "expected_home_abbrev",
        "expected_away_abbrev",
        "fixture_identity_sha256",
        "fixture_identity_payload",
        "fixture_identity_source",
        "quote_receipt_eligible_for_evaluation",
    }
    if set(binding) != required_binding_fields:
        raise AtTimeQuoteError("fixture identity binding fields differ from the frozen contract")
    payload = binding.get("fixture_identity_payload")
    payload_fields = {
        "game_id", "home_team_id", "away_team_id", "kickoff_utc",
        "season", "match_date", "stage", "home_team_name", "away_team_name",
        "home_team_abbrev", "away_team_abbrev",
    }
    if not isinstance(payload, Mapping) or set(payload) != payload_fields:
        raise AtTimeQuoteError("fixture identity payload fields differ from the outcome-blind projection")
    payload = dict(payload)
    try:
        payload_digest = hashlib.sha256(_canonical_json(payload)).hexdigest()
    except (TypeError, ValueError) as exc:
        raise AtTimeQuoteError("fixture identity payload is not canonical JSON") from exc
    if payload_digest != _sha(binding.get("fixture_identity_sha256"), "fixture_identity_sha256"):
        raise AtTimeQuoteError("fixture identity payload SHA-256 mismatch")
    if binding.get("fixture_identity_source") != "OUTCOME_BLIND_LIST_GAMES_PROJECTION":
        raise AtTimeQuoteError("fixture identity source is not the outcome-blind list_games projection")
    if binding.get("quote_receipt_eligible_for_evaluation") is not False:
        raise AtTimeQuoteError("fixture identity binding must remain evaluation-ineligible")
    if str(binding.get("game_id", "")).strip() != game_id or str(payload.get("game_id", "")).strip() != game_id:
        raise AtTimeQuoteError("fixture identity game ID differs from the quote target")
    if _text(binding.get("expected_home_abbrev"), "fixture expected home abbreviation").casefold() != expected_home_abbrev.casefold():
        raise AtTimeQuoteError("fixture identity home abbreviation differs from the quote target")
    if _text(binding.get("expected_away_abbrev"), "fixture expected away abbreviation").casefold() != expected_away_abbrev.casefold():
        raise AtTimeQuoteError("fixture identity away abbreviation differs from the quote target")
    if _text(payload.get("home_team_abbrev"), "fixture payload home abbreviation").casefold() != expected_home_abbrev.casefold():
        raise AtTimeQuoteError("fixture payload home abbreviation differs from the quote target")
    if _text(payload.get("away_team_abbrev"), "fixture payload away abbreviation").casefold() != expected_away_abbrev.casefold():
        raise AtTimeQuoteError("fixture payload away abbreviation differs from the quote target")
    if _utc(payload.get("kickoff_utc"), "fixture payload kickoff") != kickoff:
        raise AtTimeQuoteError("fixture identity kickoff differs from the quote target")
    if _text(payload.get("home_team_id"), "fixture payload home team ID") == _text(payload.get("away_team_id"), "fixture payload away team ID"):
        raise AtTimeQuoteError("fixture identity home and away team IDs must differ")
    return dict(binding)


def validate_strikerapi_at_time_market_quote(
    request_body: bytes,
    raw_response: bytes,
    *,
    expected_request_sha256: str,
    expected_response_sha256: str,
    source_archive_bytes: bytes,
    expected_source_archive_sha256: str,
    source_archive_captured_at_utc: datetime | str,
    request_started_at_utc: datetime | str,
    response_received_at_utc: datetime | str,
    target_kickoff_utc: datetime | str,
    expected_game_id: str | int,
    expected_home_abbrev: str,
    expected_away_abbrev: str,
    fixture_identity_binding: Mapping[str, Any] | None = None,
    expected_market: str = "moneyline",
) -> dict[str, Any]:
    """Validate exact REST bytes and return only the strictly prequote at_time projection.

    The caller must first authenticate the source archive's parent run/manifest. This
    function independently re-hashes the supplied source bytes and enforces that the
    source capture predates every included bookmaker capture.
    """
    if not isinstance(request_body, (bytes, bytearray)) or not request_body:
        raise AtTimeQuoteError("request_body must be non-empty bytes")
    if not isinstance(raw_response, (bytes, bytearray)) or not raw_response:
        raise AtTimeQuoteError("raw_response must be non-empty bytes")
    if not isinstance(source_archive_bytes, (bytes, bytearray)) or not source_archive_bytes:
        raise AtTimeQuoteError("source_archive_bytes must be non-empty bytes")
    request_bytes = bytes(request_body)
    response_bytes = bytes(raw_response)
    source_bytes = bytes(source_archive_bytes)
    if len(request_bytes) > MAX_REQUEST_BYTES:
        raise AtTimeQuoteError("request body exceeds the fixed size limit")
    if len(response_bytes) > MAX_RESPONSE_BYTES:
        raise AtTimeQuoteError("response body exceeds the fixed size limit")
    if len(source_bytes) > MAX_SOURCE_ARCHIVE_BYTES:
        raise AtTimeQuoteError("source archive exceeds the fixed size limit")

    expected_request = _sha(expected_request_sha256, "expected_request_sha256")
    expected_response = _sha(expected_response_sha256, "expected_response_sha256")
    expected_source = _sha(expected_source_archive_sha256, "expected_source_archive_sha256")
    actual_request = hashlib.sha256(request_bytes).hexdigest()
    actual_response = hashlib.sha256(response_bytes).hexdigest()
    actual_source = hashlib.sha256(source_bytes).hexdigest()
    if actual_request != expected_request:
        raise AtTimeQuoteError("request body SHA-256 mismatch")
    if actual_response != expected_response:
        raise AtTimeQuoteError("response body SHA-256 mismatch")
    if actual_source != expected_source:
        raise AtTimeQuoteError("source archive SHA-256 mismatch")

    try:
        request = json.loads(request_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AtTimeQuoteError("request body is not valid UTF-8 JSON") from exc
    if not isinstance(request, dict):
        raise AtTimeQuoteError("request body must be a JSON object")
    required_request_keys = {"game_id", "market", "at", "league"}
    allowed_request_keys = required_request_keys | {"bookmaker"}
    if not required_request_keys.issubset(request) or set(request) - allowed_request_keys:
        raise AtTimeQuoteError("request body fields differ from the frozen get_line_at_time contract")
    if _canonical_json(request) != request_bytes:
        raise AtTimeQuoteError("request body must use canonical JSON bytes")

    raw_game_id = request.get("game_id")
    if isinstance(raw_game_id, bool) or not isinstance(raw_game_id, (str, int)):
        raise AtTimeQuoteError("request game_id must be a string or integer")
    game_id = str(raw_game_id).strip()
    if not game_id or game_id != str(expected_game_id).strip():
        raise AtTimeQuoteError("request game_id differs from the expected fixture")
    expected_home = _text(expected_home_abbrev, "expected_home_abbrev").casefold()
    expected_away = _text(expected_away_abbrev, "expected_away_abbrev").casefold()
    if expected_home == expected_away:
        raise AtTimeQuoteError("expected home and away fixture abbreviations must differ")
    market = _text(request.get("market"), "request market").casefold()
    expected_market_value = _text(expected_market, "expected_market").casefold()
    if market != expected_market_value or market != "moneyline":
        raise AtTimeQuoteError("only the original 1X2 moneyline market is accepted")
    league = _text(request.get("league"), "request league").casefold()
    if league != "seriea":
        raise AtTimeQuoteError("request league must be Serie A")
    requested_time = _utc(request.get("at"), "request at")
    requested_bookmaker = request.get("bookmaker")
    if requested_bookmaker is not None:
        requested_bookmaker = _text(requested_bookmaker, "request bookmaker").casefold()

    source_captured = _utc(source_archive_captured_at_utc, "source_archive_captured_at_utc")
    request_started = _utc(request_started_at_utc, "request_started_at_utc")
    response_received = _utc(response_received_at_utc, "response_received_at_utc")
    kickoff = _utc(target_kickoff_utc, "target_kickoff_utc")
    identity_binding = _validate_fixture_identity_binding(
        fixture_identity_binding,
        game_id=game_id,
        expected_home_abbrev=expected_home,
        expected_away_abbrev=expected_away,
        kickoff=kickoff,
    )
    if requested_time >= kickoff:
        raise AtTimeQuoteError("requested quote time must be strictly before target kickoff")
    if source_captured >= requested_time:
        raise AtTimeQuoteError("source archive must be captured before the requested quote time")
    if (requested_time - source_captured).total_seconds() > MAX_SOURCE_AGE_SECONDS:
        raise AtTimeQuoteError("source archive exceeds the fixed 24-hour freshness limit at requested quote time")
    if request_started < requested_time:
        raise AtTimeQuoteError("request cannot start before its requested at-time")
    if response_received < request_started:
        raise AtTimeQuoteError("response cannot be received before request start")
    if response_received >= kickoff:
        raise AtTimeQuoteError("quote response must be received before target kickoff")
    if source_captured >= kickoff:
        raise AtTimeQuoteError("source archive must be captured before target kickoff")

    try:
        envelope = json.loads(response_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AtTimeQuoteError("response body is not valid UTF-8 JSON") from exc
    if not isinstance(envelope, dict) or set(envelope) != {"data"}:
        raise AtTimeQuoteError("REST response must contain only the data envelope")
    data = envelope.get("data")
    if not isinstance(data, dict):
        raise AtTimeQuoteError("response data must be a JSON object")
    allowed_data_keys = {"game", "market", "label", "requested_time", "books", "count", "note"}
    if set(data) - allowed_data_keys:
        raise AtTimeQuoteError("response contains unexpected or outcome-bearing data fields")

    game = data.get("game")
    if not isinstance(game, dict):
        raise AtTimeQuoteError("response game metadata is missing")
    allowed_game_keys = {"game_id", "home", "away", "scheduled_start"}
    if set(game) - allowed_game_keys:
        raise AtTimeQuoteError("response game metadata contains unexpected fields")
    if str(game.get("game_id", "")).strip() != game_id:
        raise AtTimeQuoteError("response game_id differs from the request")
    response_home = _text(game.get("home"), "response home")
    response_away = _text(game.get("away"), "response away")
    if response_home.casefold() != expected_home:
        raise AtTimeQuoteError("response home team differs from the preregistered fixture")
    if response_away.casefold() != expected_away:
        raise AtTimeQuoteError("response away team differs from the preregistered fixture")
    response_kickoff = _utc(game.get("scheduled_start"), "response scheduled_start")
    if response_kickoff != kickoff:
        raise AtTimeQuoteError("response scheduled_start differs from the preregistered kickoff")
    if _text(data.get("market"), "response market").casefold() != market:
        raise AtTimeQuoteError("response market differs from the request")
    if _text(data.get("label"), "response label") != "moneyline (home, draw, away)":
        raise AtTimeQuoteError("response label differs from the frozen 1X2 market contract")
    if _utc(data.get("requested_time"), "response requested_time") != requested_time:
        raise AtTimeQuoteError("response requested_time differs from the request")
    if not isinstance(data.get("books"), list) or not data["books"]:
        raise AtTimeQuoteError("response must contain at least one bookmaker capture")

    books_out: list[dict[str, Any]] = []
    seen_books: set[str] = set()
    for index, book in enumerate(data["books"]):
        label = f"books[{index}]"
        if not isinstance(book, dict):
            raise AtTimeQuoteError(f"{label} must be a JSON object")
        allowed_book_keys = {
            "bookmaker", "at_time", "closing", "line_change",
            "implied_probability_change", "same_capture",
        }
        if set(book) - allowed_book_keys:
            raise AtTimeQuoteError(f"{label} contains unexpected fields")
        bookmaker = _text(book.get("bookmaker"), f"{label}.bookmaker")
        bookmaker_key = bookmaker.casefold()
        if bookmaker_key in seen_books:
            raise AtTimeQuoteError("response contains duplicate bookmaker entries")
        seen_books.add(bookmaker_key)
        if requested_bookmaker is not None and bookmaker_key != requested_bookmaker:
            raise AtTimeQuoteError("response bookmaker differs from the requested bookmaker")
        at_time = book.get("at_time")
        if not isinstance(at_time, dict):
            raise AtTimeQuoteError(f"{label}.at_time is missing")
        allowed_at_time_keys = {
            "captured_at", "minutes_before_time", "is_pregame",
            "minutes_before_start", "line", "prices",
        }
        if set(at_time) - allowed_at_time_keys:
            raise AtTimeQuoteError(f"{label}.at_time contains unexpected fields")
        captured_at = _utc(at_time.get("captured_at"), f"{label}.at_time.captured_at")
        if captured_at >= kickoff:
            raise AtTimeQuoteError(f"{label}.at_time capture is not pre-kickoff")
        if captured_at > requested_time:
            raise AtTimeQuoteError(f"{label}.at_time capture is after the requested time")
        # Strict eligibility is derived from captured_at < the independently
        # witnessed scheduled_start. Provider is_pregame alone is looser and
        # may remain true after the scheduled kickoff.
        provider_is_pregame = at_time.get("is_pregame")
        if provider_is_pregame is not None and type(provider_is_pregame) is not bool:
            raise AtTimeQuoteError(f"{label}.at_time.is_pregame must be boolean or null")
        if provider_is_pregame is False:
            raise AtTimeQuoteError(f"{label}.at_time is not pre-game by provider status")
        provider_minutes_before_start = at_time.get("minutes_before_start")
        if provider_minutes_before_start is not None:
            provider_minutes_before_start = _finite_number(
                provider_minutes_before_start,
                f"{label}.at_time.minutes_before_start",
            )
            if provider_minutes_before_start <= 0:
                raise AtTimeQuoteError(
                    f"{label}.at_time is not before the provider-adjusted start"
                )
        minutes_before_scheduled_start = (
            kickoff - captured_at
        ).total_seconds() / 60.0
        if minutes_before_scheduled_start <= 0:
            raise AtTimeQuoteError(f"{label}.at_time is not strictly before scheduled kickoff")
        if source_captured >= captured_at:
            raise AtTimeQuoteError(
                f"{label}.at_time capture does not postdate the verified source archive"
            )
        minutes_before = _finite_number(
            at_time.get("minutes_before_time"), f"{label}.at_time.minutes_before_time"
        )
        actual_minutes = (requested_time - captured_at).total_seconds() / 60.0
        if minutes_before < 0 or round(minutes_before, 1) != round(actual_minutes, 1):
            raise AtTimeQuoteError(f"{label}.at_time minutes_before_time is inconsistent")
        line = at_time.get("line")
        if line is not None:
            raise AtTimeQuoteError("moneyline at_time line must be null")
        prices, prices_payload_type = _validate_prices_payload(
            at_time.get("prices"), f"{label}.at_time.prices"
        )
        books_out.append(
            {
                "bookmaker": bookmaker,
                "captured_at_utc": captured_at.isoformat(),
                "minutes_before_requested_time": round(minutes_before, 1),
                "minutes_before_scheduled_start": round(minutes_before_scheduled_start, 1),
                "provider_is_pregame": provider_is_pregame,
                "provider_minutes_before_start": (
                    None if provider_minutes_before_start is None
                    else round(provider_minutes_before_start, 1)
                ),
                "prices_payload_type": prices_payload_type,
                "prices_raw": prices,
            }
        )

    if not books_out:
        raise AtTimeQuoteError("no strict source-before-quote bookmaker captures remain")
    return {
        "schema_version": QUOTE_SCHEMA_VERSION,
        "mode": "SOURCE_BEFORE_QUOTE_AT_TIME_ONLY_NO_BET",
        "provider": "StrikerAPI",
        "game_id": game_id,
        "market": market,
        "fixture_identity": {
            "home_abbrev": response_home,
            "away_abbrev": response_away,
        },
        "fixture_identity_binding": identity_binding,
        "requested_time_utc": requested_time.isoformat(),
        "target_kickoff_utc": kickoff.isoformat(),
        "source_receipt": {
            "source_archive_sha256": actual_source,
            "source_archive_captured_at_utc": source_captured.isoformat(),
            "source_before_every_book_capture": True,
            "raw_request_sha256": actual_request,
            "raw_response_sha256": actual_response,
            "request_started_at_utc": request_started.isoformat(),
            "response_received_at_utc": response_received.isoformat(),
            "source_parent_attestation_required": True,
        },
        "books": books_out,
        "closing_data_discarded": True,
        "closing_derived_fields_discarded": True,
        "target_outcomes_read": False,
        "evaluation_gate_open": False,
        "eligible_for_frozen_prospective_cohort": False,
        "product_publishable": False,
        "no_bet": True,
    }


def _header(headers: Mapping[str, Any], name: str) -> str:
    for key, value in headers.items():
        if str(key).casefold() == name.casefold():
            return str(value).strip()
    return ""


def _verify_prepared_request(response: Any, request_body: bytes, api_key: str) -> None:
    prepared = getattr(response, "request", None)
    if prepared is None:
        raise AtTimeQuoteError("response lacks the actual prepared HTTP request")
    method = str(getattr(prepared, "method", "")).upper()
    url = str(getattr(prepared, "url", ""))
    body = getattr(prepared, "body", None)
    if isinstance(body, str):
        body = body.encode("utf-8")
    if method != "POST" or url != QUOTE_API_URL or body != request_body:
        raise AtTimeQuoteError("prepared HTTP method, URL or body differs from the attested request")
    headers = getattr(prepared, "headers", None)
    if not isinstance(headers, Mapping):
        raise AtTimeQuoteError("prepared HTTP request headers are unavailable")
    if _header(headers, "x-api-key") != api_key:
        raise AtTimeQuoteError("prepared HTTP request lacks the explicit API key header")
    if _header(headers, "content-type").split(";")[0].casefold() != "application/json":
        raise AtTimeQuoteError("prepared HTTP request Content-Type is not application/json")
    if _header(headers, "accept-encoding").casefold() != "identity":
        raise AtTimeQuoteError("prepared HTTP request must explicitly request identity encoding")


def _read_exact_json_body(response: Any, *, max_bytes: int) -> bytes:
    if getattr(response, "status_code", None) != 200:
        raise AtTimeQuoteError("StrikerAPI response must be HTTP 200 without redirects")
    if getattr(response, "history", None):
        raise AtTimeQuoteError("StrikerAPI redirects are rejected")
    response_url = getattr(response, "url", QUOTE_API_URL)
    if response_url and response_url != QUOTE_API_URL:
        raise AtTimeQuoteError("response URL differs from the fixed get_line_at_time endpoint")
    headers = getattr(response, "headers", {})
    if not isinstance(headers, Mapping):
        raise AtTimeQuoteError("response headers are malformed")
    if _header(headers, "content-type").split(";")[0].casefold() != "application/json":
        raise AtTimeQuoteError("StrikerAPI response Content-Type must be application/json")
    encoding = _header(headers, "content-encoding").casefold()
    if encoding not in ("", "identity"):
        raise AtTimeQuoteError("compressed responses are rejected so the saved body SHA is unambiguous")
    length_text = _header(headers, "content-length")
    if not length_text.isdigit():
        raise AtTimeQuoteError("response Content-Length is missing or invalid")
    expected_length = int(length_text)
    if expected_length <= 0 or expected_length > max_bytes:
        raise AtTimeQuoteError("response Content-Length is empty or exceeds the size limit")
    raw = getattr(response, "raw", None)
    reader = getattr(raw, "read", None)
    if not callable(reader):
        raise AtTimeQuoteError("response does not expose a raw body reader")
    chunks: list[bytes] = []
    total = 0
    while total < expected_length:
        chunk = reader(min(READ_CHUNK_BYTES, expected_length - total))
        if not isinstance(chunk, (bytes, bytearray)):
            raise AtTimeQuoteError("response body reader returned non-bytes")
        if not chunk:
            break
        chunks.append(bytes(chunk))
        total += len(chunk)
        if total > expected_length or total > max_bytes:
            raise AtTimeQuoteError("response body exceeds the declared size")
    extra = reader(1)
    if not isinstance(extra, (bytes, bytearray)):
        raise AtTimeQuoteError("response body reader returned non-bytes")
    if extra:
        raise AtTimeQuoteError("response body exceeds the declared Content-Length")
    body = b"".join(chunks)
    if len(body) != expected_length:
        raise AtTimeQuoteError("response Content-Length does not match received body bytes")
    if not body:
        raise AtTimeQuoteError("StrikerAPI response body is empty")
    return body


def _read_private_file(bundle: Path, filename: str, max_bytes: int) -> bytes:
    if filename not in set(EXPECTED_BUNDLE_FILES.values()):
        raise AtTimeQuoteError("unexpected private quote bundle member")
    path = bundle / filename
    if path.is_symlink():
        raise AtTimeQuoteError("private quote bundle members must not be symlinks")
    try:
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode) & 0o077:
            raise AtTimeQuoteError("private quote bundle members must be owner-only regular files")
        if before.st_size <= 0 or before.st_size > max_bytes:
            raise AtTimeQuoteError("private quote bundle member is empty or exceeds its size limit")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as stream:
            opened = os.fstat(stream.fileno())
            if not stat.S_ISREG(opened.st_mode):
                raise AtTimeQuoteError("private quote bundle member changed during safe open")
            if opened.st_dev != before.st_dev or opened.st_ino != before.st_ino:
                raise AtTimeQuoteError("private quote bundle member changed during safe open")
            if stat.S_IMODE(opened.st_mode) & 0o077:
                raise AtTimeQuoteError("private quote bundle member is accessible to group or other users")
            if opened.st_size <= 0 or opened.st_size > max_bytes:
                raise AtTimeQuoteError("private quote bundle member exceeds its fixed size limit")
            payload = stream.read(max_bytes + 1)
            after = os.fstat(stream.fileno())
            if len(payload) != opened.st_size or len(payload) > max_bytes:
                raise AtTimeQuoteError("private quote bundle member changed or exceeded its size limit")
            if (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns) != (
                opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns
            ):
                raise AtTimeQuoteError("private quote bundle member changed while being read")
            return payload
    except AtTimeQuoteError:
        raise
    except OSError as exc:
        raise AtTimeQuoteError("private quote bundle member is missing or unreadable") from exc


def verify_private_at_time_quote_bundle(bundle_path: str | Path) -> dict[str, str]:
    """Re-hash and re-run validation against a private owner-only quote bundle."""
    bundle = Path(bundle_path).expanduser()
    if bundle.is_symlink() or not bundle.is_dir():
        raise AtTimeQuoteError("private quote bundle must be a real directory")
    bundle = bundle.resolve()
    repo_root = Path(__file__).resolve().parent
    if bundle == repo_root or repo_root in bundle.parents:
        raise AtTimeQuoteError("private quote bundle must remain outside the repository")
    workspace = os.environ.get("GITHUB_WORKSPACE")
    if workspace:
        workspace_path = Path(workspace).resolve()
        if bundle == workspace_path or workspace_path in bundle.parents:
            raise AtTimeQuoteError("private quote bundle must remain outside GITHUB_WORKSPACE")
    try:
        if stat.S_IMODE(bundle.stat().st_mode) & 0o077:
            raise AtTimeQuoteError("private quote bundle directory is accessible to group or other users")
        names = {entry.name for entry in bundle.iterdir()}
    except OSError as exc:
        raise AtTimeQuoteError("private quote bundle is incomplete or unreadable") from exc
    if names != set(EXPECTED_BUNDLE_FILES.values()):
        raise AtTimeQuoteError("private quote bundle file inventory is incomplete or unexpected")

    manifest_bytes = _read_private_file(bundle, "manifest.json", MAX_MANIFEST_BYTES)
    request_body = _read_private_file(bundle, "request.json", MAX_REQUEST_BYTES)
    response_body = _read_private_file(bundle, "response.bin", MAX_RESPONSE_BYTES)
    source_archive = _read_private_file(bundle, "source_archive.zip", MAX_SOURCE_ARCHIVE_BYTES)
    validated_bytes = _read_private_file(
        bundle, "validated.json", MAX_VALIDATED_PROJECTION_BYTES
    )
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AtTimeQuoteError("private quote manifest is invalid") from exc
    if not isinstance(manifest, dict) or manifest.get("schema_version") != CAPTURE_SCHEMA_VERSION:
        raise AtTimeQuoteError("unsupported private quote manifest")
    if manifest.get("files") != EXPECTED_MANIFEST_FILES:
        raise AtTimeQuoteError("private quote manifest file inventory is not exact")
    if (
        manifest.get("provider") != "StrikerAPI"
        or manifest.get("endpoint") != QUOTE_API_URL
        or manifest.get("request_method") != "POST"
        or manifest.get("request_path") != QUOTE_API_PATH
        or manifest.get("market") != "moneyline"
    ):
        raise AtTimeQuoteError("private quote manifest endpoint or market contract is invalid")
    expected_privacy = {
        "visibility": "owner-only-local-directory",
        "raw_response_retained": True,
        "raw_response_uploaded": False,
        "source_archive_uploaded": False,
        "api_key_persisted": False,
        "closing_data_in_raw_response_private_only": True,
        "closing_data_in_validated_projection": False,
        "target_outcomes_read": False,
        "product_publishable": False,
    }
    if manifest.get("privacy") != expected_privacy:
        raise AtTimeQuoteError("private quote manifest privacy contract is invalid")
    if _sha256(request_body) != manifest.get("request_body_sha256"):
        raise AtTimeQuoteError("private quote request SHA-256 mismatch")
    if _sha256(response_body) != manifest.get("response_body_sha256"):
        raise AtTimeQuoteError("private quote response SHA-256 mismatch")
    if _sha256(source_archive) != manifest.get("source_archive_sha256"):
        raise AtTimeQuoteError("private source archive SHA-256 mismatch")
    if _sha256(validated_bytes) != manifest.get("validated_projection_sha256"):
        raise AtTimeQuoteError("private validated projection SHA-256 mismatch")
    manifest_without_hash = dict(manifest)
    recorded_manifest_sha = manifest_without_hash.pop("manifest_payload_sha256", None)
    if _canonical_json(manifest) != manifest_bytes:
        raise AtTimeQuoteError("private quote manifest is not canonical JSON")
    if _sha256(_canonical_json(manifest_without_hash)) != recorded_manifest_sha:
        raise AtTimeQuoteError("private quote manifest payload SHA-256 mismatch")

    validated = validate_strikerapi_at_time_market_quote(
        request_body,
        response_body,
        expected_request_sha256=manifest.get("request_body_sha256"),
        expected_response_sha256=manifest.get("response_body_sha256"),
        source_archive_bytes=source_archive,
        expected_source_archive_sha256=manifest.get("source_archive_sha256"),
        source_archive_captured_at_utc=manifest.get("source_archive_captured_at_utc"),
        request_started_at_utc=manifest.get("request_started_at_utc"),
        response_received_at_utc=manifest.get("response_received_at_utc"),
        target_kickoff_utc=manifest.get("target_kickoff_utc"),
        expected_game_id=manifest.get("game_id"),
        expected_home_abbrev=manifest.get("expected_home_abbrev"),
        expected_away_abbrev=manifest.get("expected_away_abbrev"),
        fixture_identity_binding=manifest.get("fixture_identity_binding"),
        expected_market=manifest.get("market"),
    )
    if _canonical_json(validated) != validated_bytes:
        raise AtTimeQuoteError("stored validated projection differs from fresh offline validation")
    return {
        "manifest_sha256": _sha256(manifest_bytes),
        "request_body_sha256": _sha256(request_body),
        "response_body_sha256": _sha256(response_body),
        "source_archive_sha256": _sha256(source_archive),
        "validated_projection_sha256": _sha256(validated_bytes),
    }


def capture_strikerapi_at_time_market_quote(
    game_id: str | int,
    *,
    at_utc: datetime | str,
    target_kickoff_utc: datetime | str,
    expected_home_abbrev: str,
    expected_away_abbrev: str,
    fixture_identity_binding: Mapping[str, Any] | None = None,
    source_archive_bytes: bytes,
    expected_source_archive_sha256: str,
    source_archive_captured_at_utc: datetime | str,
    api_key: str,
    private_dir: str | Path,
    session: Any,
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    rate_limiter: StrikerApiRateLimiter = DEFAULT_STRIKERAPI_RATE_LIMITER,
) -> dict[str, Any]:
    """Make one explicit free-plan REST request and persist an owner-only private bundle.

    This function is never called by GitHub Actions. The caller must authenticate the
    source archive's parent provenance before supplying its exact bytes and capture time.
    """
    try:
        require_strikerapi_quote_capture_authorized(f"POST {QUOTE_API_PATH}")
    except StrikerApiRightsGateError as exc:
        raise AtTimeQuoteError(f"StrikerAPI quote rights gate denied request: {exc}") from exc
    if not isinstance(api_key, str) or not api_key.strip() or "\r" in api_key or "\n" in api_key:
        raise AtTimeQuoteError("an explicit non-empty StrikerAPI API key is required")
    if not callable(getattr(session, "post", None)):
        raise AtTimeQuoteError("an explicit HTTP session with post() is required")
    if not callable(getattr(rate_limiter, "wait", None)):
        raise AtTimeQuoteError("an explicit StrikerAPI request rate limiter is required")
    raw_game_id = str(game_id).strip()
    if not raw_game_id:
        raise AtTimeQuoteError("game_id must be non-empty")
    requested_time = _utc(at_utc, "at_utc")
    kickoff = _utc(target_kickoff_utc, "target_kickoff_utc")
    expected_home = _text(expected_home_abbrev, "expected_home_abbrev")
    expected_away = _text(expected_away_abbrev, "expected_away_abbrev")
    if expected_home.casefold() == expected_away.casefold():
        raise AtTimeQuoteError("expected home and away fixture abbreviations must differ")
    source_captured = _utc(source_archive_captured_at_utc, "source_archive_captured_at_utc")
    if requested_time >= kickoff or source_captured >= requested_time:
        raise AtTimeQuoteError("source and requested quote times must strictly precede kickoff")
    if (requested_time - source_captured).total_seconds() > MAX_SOURCE_AGE_SECONDS:
        raise AtTimeQuoteError("source archive exceeds the fixed 24-hour freshness limit before quote request")
    if not isinstance(source_archive_bytes, (bytes, bytearray)) or not source_archive_bytes:
        raise AtTimeQuoteError("source_archive_bytes must be non-empty bytes")
    if len(source_archive_bytes) > MAX_SOURCE_ARCHIVE_BYTES:
        raise AtTimeQuoteError("source archive exceeds the fixed size limit")

    source_bytes = bytes(source_archive_bytes)
    source_sha = _sha256(source_bytes)
    if source_sha != _sha(expected_source_archive_sha256, "expected_source_archive_sha256"):
        raise AtTimeQuoteError("source archive SHA-256 mismatch before quote request")

    request = {
        "at": requested_time.isoformat().replace("+00:00", "Z"),
        "game_id": raw_game_id,
        "league": "seriea",
        "market": "moneyline",
    }
    request_body = _canonical_json(request)
    if len(request_body) > MAX_REQUEST_BYTES:
        raise AtTimeQuoteError("request body exceeds the fixed size limit")
    request_sha = _sha256(request_body)
    bundle_reserved_at = _clock_now(clock)
    if bundle_reserved_at < requested_time or bundle_reserved_at >= kickoff:
        raise AtTimeQuoteError("live request must start at/after requested time and before kickoff")
    private_root = _safe_private_directory(private_dir)
    stamp = bundle_reserved_at.strftime("%Y%m%dT%H%M%S%fZ")
    bundle = private_root / f"strikerapi-at-time-{stamp}-{request_sha[:12]}"
    try:
        bundle.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise AtTimeQuoteError("a private quote bundle already exists for this request timestamp") from exc
    except OSError as exc:
        raise AtTimeQuoteError("cannot reserve a private quote bundle") from exc

    response = None
    try:
        try:
            rate_limiter.wait()
        except Exception as exc:
            raise AtTimeQuoteError("StrikerAPI request pacing failed before quote capture") from exc
        request_started = _clock_now(clock)
        if request_started < requested_time or request_started >= kickoff:
            raise AtTimeQuoteError("live request must start at/after requested time and before kickoff")
        response = session.post(
            QUOTE_API_URL,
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
        response_body = _read_exact_json_body(response, max_bytes=MAX_RESPONSE_BYTES)
        response_received = _clock_now(clock)
        validated = validate_strikerapi_at_time_market_quote(
            request_body,
            response_body,
            expected_request_sha256=request_sha,
            expected_response_sha256=_sha256(response_body),
            source_archive_bytes=source_bytes,
            expected_source_archive_sha256=source_sha,
            source_archive_captured_at_utc=source_captured,
            request_started_at_utc=request_started,
            response_received_at_utc=response_received,
            target_kickoff_utc=kickoff,
            expected_game_id=raw_game_id,
            expected_home_abbrev=expected_home,
            expected_away_abbrev=expected_away,
            fixture_identity_binding=fixture_identity_binding,
            expected_market="moneyline",
        )
        validated_bytes = _canonical_json(validated)
        manifest = {
            "schema_version": CAPTURE_SCHEMA_VERSION,
            "provider": "StrikerAPI",
            "endpoint": QUOTE_API_URL,
            "request_method": "POST",
            "request_path": QUOTE_API_PATH,
            "request_started_at_utc": request_started.isoformat(),
            "response_received_at_utc": response_received.isoformat(),
            "game_id": raw_game_id,
            "market": "moneyline",
            "expected_home_abbrev": expected_home,
            "expected_away_abbrev": expected_away,
            "fixture_identity_binding": dict(fixture_identity_binding) if fixture_identity_binding is not None else None,
            "target_kickoff_utc": kickoff.isoformat(),
            "source_archive_captured_at_utc": source_captured.isoformat(),
            "request_body_sha256": request_sha,
            "response_body_sha256": _sha256(response_body),
            "source_archive_sha256": source_sha,
            "validated_projection_sha256": _sha256(validated_bytes),
            "files": EXPECTED_MANIFEST_FILES,
            "privacy": {
                "visibility": "owner-only-local-directory",
                "raw_response_retained": True,
                "raw_response_uploaded": False,
                "source_archive_uploaded": False,
                "api_key_persisted": False,
                "closing_data_in_raw_response_private_only": True,
                "closing_data_in_validated_projection": False,
                "target_outcomes_read": False,
                "product_publishable": False,
            },
        }
        manifest_without_hash = _canonical_json(manifest)
        manifest["manifest_payload_sha256"] = _sha256(manifest_without_hash)
        manifest_bytes = _canonical_json(manifest)
        _write_once(bundle / "request.json", request_body)
        _write_once(bundle / "response.bin", response_body)
        _write_once(bundle / "source_archive.zip", source_bytes)
        _write_once(bundle / "validated.json", validated_bytes)
        _write_once(bundle / "manifest.json", manifest_bytes)
        digests = verify_private_at_time_quote_bundle(bundle)
        try:
            os.chmod(bundle, 0o500)
        except OSError as exc:
            raise AtTimeQuoteError("cannot make completed quote bundle read-only") from exc
        return {
            **validated,
            "private_capture": {
                "bundle_path": str(bundle),
                "storage": "owner-only-local-write-once",
                **digests,
            },
        }
    except Exception:
        try:
            os.chmod(bundle, 0o700)
            shutil.rmtree(bundle)
        except OSError:
            pass
        raise
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass
