"""Research-only parser for StrikerAPI get_odds pre-match receipts.

No network calls, persistence, model inference, probability calculation, or market
anchor creation. Raw bookmaker prices are returned only in the private projection.
The public witness projection contains hashes and chronology metadata only.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from datetime import date, datetime, timezone
from math import isfinite
import re
from typing import Any, Mapping


class QuoteRejected(ValueError):
    """The quote response cannot safely support a pre-match receipt."""


_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ORIGINAL_PRIORITY = ("bet365", "pinnacle", "avg")
_ALLOWED_GET_ODDS_SOURCES = frozenset({"archive", "final"})
_GET_ODDS_ENDPOINT_URL = "https://mcp.strikerapi.com/v1/get_odds"
_GET_ODDS_ENDPOINT_PATH = "/v1/get_odds"
_GET_ODDS_MANIFEST_SCHEMA = "MARKET_ANCHOR_V2_STRIKERAPI_GET_ODDS_PRIVATE_BUNDLE_V1"
_GET_ODDS_MANIFEST_FIELDS = frozenset({
    "schema_version", "provider", "endpoint", "request_method", "request_path",
    "game_id", "target_kickoff_utc", "request_started_at_utc",
    "response_received_at_utc", "request_body_sha256", "response_body_sha256",
    "source_archive_sha256", "files", "privacy", "manifest_payload_sha256",
})
_GET_ODDS_MANIFEST_FILES = {
    "request": "request.json",
    "response": "response.bin",
    "source_archive": "source_archive.zip",
    "manifest": "manifest.json",
}
_GET_ODDS_PRIVACY = {
    "visibility": "owner-only-local-directory",
    "raw_response_retained": True,
    "raw_response_uploaded": False,
    "source_archive_uploaded": False,
    "api_key_persisted": False,
    "raw_odds_public": False,
    "target_outcomes_read": False,
    "product_publishable": False,
}
_QUOTE_WITNESS_FIELDS = frozenset({
    "schema_version", "kind", "repository", "issue_number",
    "bundle_manifest_sha256", "source_archive_sha256",
    "source_witness_comment_id", "source_witness_payload_sha256",
    "schedule_witness_comment_id", "schedule_witness_payload_sha256",
    "target_fixture",
})


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise QuoteRejected(f"{label} must be a non-empty string")
    return value.strip()


def _utc(value: Any, label: str) -> datetime:
    raw = _text(value, label)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise QuoteRejected(f"{label} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise QuoteRejected(f"{label} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _sha256(value: Any, label: str) -> str:
    raw = _text(value, label)
    if not _SHA256.fullmatch(raw):
        raise QuoteRejected(f"{label} must be a lowercase SHA-256 hex digest")
    return raw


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
        raise QuoteRejected("private bundle values must be finite canonical JSON") from exc


def _strict_json(raw: bytes, label: str) -> Mapping[str, Any]:
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        raise QuoteRejected(f"{label} must be non-empty bytes")

    def unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise QuoteRejected(f"{label} contains a duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(value: str) -> None:
        raise QuoteRejected(f"{label} contains a non-finite JSON constant: {value}")

    try:
        parsed = json.loads(
            bytes(raw).decode("utf-8"),
            object_pairs_hook=unique_pairs,
            parse_constant=reject_constant,
        )
    except QuoteRejected:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        raise QuoteRejected(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(parsed, Mapping):
        raise QuoteRejected(f"{label} must contain a JSON object")
    return parsed


def _bytes_sha256(raw: bytes, label: str) -> str:
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        raise QuoteRejected(f"{label} must be non-empty bytes")
    return hashlib.sha256(bytes(raw)).hexdigest()


def _positive_id(value: Any, label: str) -> str:
    if isinstance(value, bool):
        raise QuoteRejected(f"{label} must be a positive numeric ID")
    if isinstance(value, int) and value > 0:
        return str(value)
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]*", value.strip()):
        return value.strip()
    raise QuoteRejected(f"{label} must be a positive numeric ID")


def _canonical_provider(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    token = re.sub(r"[^a-z0-9]", "", value.casefold())
    if token == "bet365":
        return "bet365"
    if token == "pinnacle":
        return "pinnacle"
    if token in {"avg", "average", "marketaverage"}:
        return "avg"
    return None


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise QuoteRejected(f"{label} must be a JSON number")
    number = float(value)
    if not isfinite(number):
        raise QuoteRejected(f"{label} must be finite")
    return number


def _nonnegative_integer(value: Any, label: str) -> int:
    number = _number(value, label)
    if number < 0 or not number.is_integer():
        raise QuoteRejected(f"{label} must be a non-negative integer")
    return int(number)


def american_to_decimal(value: Any) -> float:
    """Convert one American price to decimal odds; no probability is calculated."""
    american = _number(value, "American odds")
    if american == 0:
        raise QuoteRejected("American odds cannot be zero")
    if abs(american) < 100:
        raise QuoteRejected("American odds magnitude must be at least 100")
    if american > 0:
        return 1.0 + american / 100.0
    return 1.0 + 100.0 / abs(american)


@dataclass(frozen=True)
class StrikerApiPregameQuote:
    game_id: str
    selected_provider: str
    provider_source: str
    source_priority_rank: int
    captured_at_utc: str
    scheduled_start_utc: str
    minutes_before_scheduled_start: float
    american_odds_private: dict[str, float]
    decimal_odds_private: dict[str, float]
    source_witness_comment_id: str
    source_witness_created_at_utc: str
    source_witness_payload_sha256: str
    schedule_witness_comment_id: str
    schedule_witness_created_at_utc: str
    schedule_witness_payload_sha256: str
    quote_witness_comment_id: str
    quote_witness_created_at_utc: str
    quote_witness_payload_sha256: str
    quote_bundle_manifest_sha256: str
    quote_bundle_source_archive_sha256: str

    @property
    def market_anchor_available(self) -> bool:
        return False

    @property
    def source_compatibility_status(self) -> str:
        return "UNVERIFIED"

    def public_witness(self) -> dict[str, Any]:
        """Safe-to-publish metadata only; never includes odds or probabilities."""
        return {
            "game_id": self.game_id,
            "selected_provider": self.selected_provider,
            "provider_source": self.provider_source,
            "source_priority_rank": self.source_priority_rank,
            "captured_at_utc": self.captured_at_utc,
            "scheduled_start_utc": self.scheduled_start_utc,
            "minutes_before_scheduled_start": self.minutes_before_scheduled_start,
            "source_witness_comment_id": self.source_witness_comment_id,
            "source_witness_created_at_utc": self.source_witness_created_at_utc,
            "source_witness_payload_sha256": self.source_witness_payload_sha256,
            "schedule_witness_comment_id": self.schedule_witness_comment_id,
            "schedule_witness_created_at_utc": self.schedule_witness_created_at_utc,
            "schedule_witness_payload_sha256": self.schedule_witness_payload_sha256,
            "quote_witness_comment_id": self.quote_witness_comment_id,
            "quote_witness_created_at_utc": self.quote_witness_created_at_utc,
            "quote_witness_payload_sha256": self.quote_witness_payload_sha256,
            "quote_bundle_manifest_sha256": self.quote_bundle_manifest_sha256,
            "quote_bundle_source_archive_sha256": self.quote_bundle_source_archive_sha256,
            "source_before_quote_order_validated": True,
            "quote_capture_precedes_scheduled_kickoff": True,
            "market_anchor_available": False,
            "source_compatibility_status": "UNVERIFIED",
            "raw_prices_published": False,
            "probabilities_published": False,
            "target_outcomes_read": False,
            "shadow_inference_executed": False,
            "no_bet": True,
        }


def _verified_attestation(attestation: Mapping[str, Any], kickoff: datetime) -> dict[str, Any]:
    required_true = (
        "source_before_quote_verified",
        "source_witness_authenticated",
        "schedule_witness_authenticated",
        "schedule_witness_precedes_all_quote_captures",
        "quote_witness_authenticated",
        "quote_bundle_server_time_attested",
    )
    for key in required_true:
        if attestation.get(key) is not True:
            raise QuoteRejected(f"attestation {key} must be true")
    if attestation.get("quote_receipt_eligible_for_evaluation") is not False:
        raise QuoteRejected("quote receipt must remain evaluation-ineligible")
    if attestation.get("target_outcomes_read") is not False:
        raise QuoteRejected("target outcomes must remain unread")

    proof = attestation.get("source_schedule_quote_order")
    if not isinstance(proof, Mapping):
        raise QuoteRejected("source/schedule/quote server-time proof is required")
    if proof.get("source_before_schedule_server_time_attested") is not True:
        raise QuoteRejected("source-before-schedule server-time proof is missing")
    if proof.get("schedule_before_quote_server_time_attested") is not True:
        raise QuoteRejected("schedule-before-quote server-time proof is missing")
    if proof.get("quote_receipt_eligible_for_evaluation") is not False:
        raise QuoteRejected("server-time proof must keep evaluation eligibility closed")
    for key in (
        "source_witness_comment_id",
        "schedule_witness_comment_id",
        "quote_witness_comment_id",
    ):
        if _positive_id(attestation.get(key), key) != _positive_id(proof.get(key), f"proof {key}"):
            raise QuoteRejected(f"attestation and server-time proof disagree on {key}")

    source_time = _utc(attestation.get("source_witness_created_at_utc"), "source witness time")
    schedule_time = _utc(attestation.get("schedule_witness_created_at_utc"), "schedule witness time")
    quote_time = _utc(attestation.get("quote_witness_created_at_utc"), "quote witness time")
    if not source_time < schedule_time < quote_time < kickoff:
        raise QuoteRejected("server witness order must be source < schedule < quote < kickoff")

    proof_source = _utc(proof.get("source_witness_created_at_utc"), "proof source witness time")
    proof_schedule = _utc(proof.get("schedule_witness_created_at_utc"), "proof schedule witness time")
    proof_quote = _utc(proof.get("quote_witness_created_at_utc"), "proof quote witness time")
    proof_kickoff = _utc(proof.get("target_kickoff_utc"), "proof target kickoff")
    if (proof_source, proof_schedule, proof_quote, proof_kickoff) != (
        source_time, schedule_time, quote_time, kickoff
    ):
        raise QuoteRejected("attestation and server-time proof disagree")

    earliest = _utc(attestation.get("earliest_quote_captured_at_utc"), "earliest quote capture")
    latest = _utc(attestation.get("latest_quote_captured_at_utc"), "latest quote capture")
    proof_earliest = _utc(proof.get("earliest_quote_captured_at_utc"), "proof earliest quote capture")
    proof_latest = _utc(proof.get("latest_quote_captured_at_utc"), "proof latest quote capture")
    if (earliest, latest) != (proof_earliest, proof_latest):
        raise QuoteRejected("attestation and proof quote-capture bounds disagree")
    if not schedule_time < earliest <= latest <= quote_time < kickoff:
        raise QuoteRejected("attested quote-capture range is outside the strict pre-kickoff window")

    source_comment_id = _positive_id(
        attestation.get("source_witness_comment_id"), "source witness comment ID"
    )
    schedule_comment_id = _positive_id(
        attestation.get("schedule_witness_comment_id"), "schedule witness comment ID"
    )
    quote_comment_id = _positive_id(
        attestation.get("quote_witness_comment_id"), "quote witness comment ID"
    )
    source_payload_sha = _sha256(
        attestation.get("source_witness_payload_sha256"), "source witness payload SHA-256"
    )
    schedule_payload_sha = _sha256(
        attestation.get("schedule_witness_payload_sha256"), "schedule witness payload SHA-256"
    )
    quote_payload_sha = _sha256(
        attestation.get("quote_witness_payload_sha256"), "quote witness payload SHA-256"
    )
    quote_manifest_sha = _sha256(
        attestation.get("quote_bundle_manifest_sha256"), "quote bundle manifest SHA-256"
    )
    source_archive_sha = _sha256(
        attestation.get("quote_bundle_source_archive_sha256"), "quote source archive SHA-256"
    )
    quote_payload = attestation.get("quote_witness_payload")
    if not isinstance(quote_payload, Mapping) or set(quote_payload) != _QUOTE_WITNESS_FIELDS:
        raise QuoteRejected("full verified quote-witness payload is required")
    if (
        quote_payload.get("schema_version") != "MARKET_ANCHOR_V2_GITHUB_TIME_WITNESS_V1"
        or quote_payload.get("kind") != "QUOTE_BUNDLE"
        or quote_payload.get("repository") != "MaksimBlud/football-ai"
        or type(quote_payload.get("issue_number")) is not int
        or quote_payload.get("issue_number") <= 0
    ):
        raise QuoteRejected("quote-witness payload schema or repository binding is invalid")
    if (
        quote_payload.get("bundle_manifest_sha256") != quote_manifest_sha
        or quote_payload.get("source_archive_sha256") != source_archive_sha
        or _positive_id(quote_payload.get("source_witness_comment_id"), "quote payload source witness ID")
        != source_comment_id
        or _positive_id(quote_payload.get("schedule_witness_comment_id"), "quote payload schedule witness ID")
        != schedule_comment_id
        or _sha256(quote_payload.get("source_witness_payload_sha256"), "quote payload source witness SHA")
        != source_payload_sha
        or _sha256(quote_payload.get("schedule_witness_payload_sha256"), "quote payload schedule witness SHA")
        != schedule_payload_sha
    ):
        raise QuoteRejected("quote-witness payload does not bind the exact manifest/source/prior witnesses")
    if hashlib.sha256(_canonical_json(dict(quote_payload))).hexdigest() != quote_payload_sha:
        raise QuoteRejected("quote-witness payload SHA-256 mismatch")
    target_fixture = quote_payload.get("target_fixture")
    if (
        not isinstance(target_fixture, Mapping)
        or set(target_fixture) != {"game_id", "home_team_id", "away_team_id", "kickoff_utc"}
        or _utc(target_fixture.get("kickoff_utc"), "quote witness target kickoff") != kickoff
    ):
        raise QuoteRejected("quote-witness payload target fixture is invalid")

    return {
        "source_time": source_time,
        "schedule_time": schedule_time,
        "quote_time": quote_time,
        "earliest": earliest,
        "latest": latest,
        "source_comment_id": source_comment_id,
        "schedule_comment_id": schedule_comment_id,
        "quote_comment_id": quote_comment_id,
        "source_payload_sha": source_payload_sha,
        "schedule_payload_sha": schedule_payload_sha,
        "quote_payload_sha": quote_payload_sha,
        "quote_manifest_sha": quote_manifest_sha,
        "source_archive_sha": source_archive_sha,
        "quote_witness_payload": dict(quote_payload),
    }


def _parse_strikerapi_get_odds_response_mapping(
    response: Mapping[str, Any],
    *,
    expected_game_id: str,
    expected_home_team_id: str,
    expected_away_team_id: str,
    expected_kickoff_utc: str,
    source_bundle_attestation: Mapping[str, Any],
    allow_batch: bool = False,
    response_received_at_utc: str | None = None,
) -> StrikerApiPregameQuote:
    """Select a strict pre-kickoff Bet365/Pinnacle quote from a verified response mapping.

    This internal parser is called only after the endpoint-specific raw bundle
    verifier has bound request/response/source bytes to the quote witness.
    """
    if not isinstance(response, Mapping):
        raise QuoteRejected("response must be a mapping")
    data = response.get("data")
    if not isinstance(data, Mapping):
        raise QuoteRejected("REST response must contain a data object")
    games = data.get("games")
    if not isinstance(games, list) or not games:
        raise QuoteRejected("games must be a non-empty list")
    expected_id = _text(expected_game_id, "expected_game_id")
    if allow_batch:
        if data.get("next_offset") is not None:
            raise QuoteRejected("date-batch response is incomplete; next_offset must be null")
        if "game_count" not in data:
            raise QuoteRejected("date-batch response lacks required game_count completeness metadata")
        game_count = data.get("game_count")
        if type(game_count) is not int or game_count != len(games):
            raise QuoteRejected("date-batch game_count must equal the returned game page length")
        if len(games) > 40:
            raise QuoteRejected("date-batch response exceeds the documented 40-game page limit")
        matching: list[Mapping[str, Any]] = []
        seen_ids: set[str] = set()
        total_book_rows = 0
        for index, candidate_game in enumerate(games):
            if not isinstance(candidate_game, Mapping):
                raise QuoteRejected(f"game row {index} must be a mapping")
            candidate_id = _text(candidate_game.get("game_id"), f"game row {index} game_id")
            if candidate_id in seen_ids:
                raise QuoteRejected("date-batch response contains duplicate game IDs")
            seen_ids.add(candidate_id)
            if candidate_game.get("status") != "scheduled":
                raise QuoteRejected("date-batch response contains a non-scheduled fixture")
            candidate_books = candidate_game.get("books")
            if not isinstance(candidate_books, list):
                raise QuoteRejected(
                    f"game row {index} books must be a list for complete date-batch validation"
                )
            total_book_rows += len(candidate_books)
            if candidate_id == expected_id:
                matching.append(candidate_game)
        if "count" not in data or "book_rows" not in data:
            raise QuoteRejected("date-batch response lacks required count/book_rows completeness metadata")
        reported_count = _nonnegative_integer(data.get("count"), "date-batch count")
        reported_book_rows = _nonnegative_integer(data.get("book_rows"), "date-batch book_rows")
        if reported_count != reported_book_rows:
            raise QuoteRejected("date-batch count and book_rows must agree")
        if reported_count != total_book_rows:
            raise QuoteRejected("date-batch book-row count does not match the returned games[].books arrays")
        if len(matching) != 1:
            raise QuoteRejected("date-batch response must contain the witnessed game exactly once")
        game = matching[0]
    else:
        if len(games) != 1:
            raise QuoteRejected("exactly one game is required")
        game = games[0]
        if not isinstance(game, Mapping):
            raise QuoteRejected("game row must be a mapping")
        if game.get("status") != "scheduled":
            raise QuoteRejected("only scheduled, not-started fixtures are accepted")
    game_id = _text(game.get("game_id"), "game_id")
    if game_id != _text(expected_game_id, "expected_game_id"):
        raise QuoteRejected("game_id does not match the witnessed fixture")

    home = game.get("home")
    away = game.get("away")
    if not isinstance(home, Mapping) or not isinstance(away, Mapping):
        raise QuoteRejected("home and away team objects are required")
    if str(home.get("team_id")) != _text(expected_home_team_id, "expected_home_team_id"):
        raise QuoteRejected("home team identity mismatch")
    if str(away.get("team_id")) != _text(expected_away_team_id, "expected_away_team_id"):
        raise QuoteRejected("away team identity mismatch")

    kickoff = _utc(game.get("starts_at"), "starts_at")
    expected_kickoff = _utc(expected_kickoff_utc, "expected_kickoff_utc")
    if kickoff != expected_kickoff:
        raise QuoteRejected("response kickoff does not match the witnessed schedule")

    attestation = _verified_attestation(source_bundle_attestation, kickoff)
    response_received = (
        _utc(response_received_at_utc, "response received time")
        if response_received_at_utc is not None
        else None
    )
    if response_received is not None and not (
        attestation["schedule_time"] <= response_received <= attestation["quote_time"] < kickoff
    ):
        raise QuoteRejected("response receipt must follow the schedule witness and precede the quote witness/kickoff")

    books = game.get("books")
    if not isinstance(books, list):
        raise QuoteRejected("books must be a list")

    seen: set[str] = set()
    candidates: dict[str, dict[str, Any]] = {}
    rejected: dict[str, str] = {}

    for index, book in enumerate(books):
        if not isinstance(book, Mapping):
            raise QuoteRejected(f"book row {index} must be a mapping")
        provider = _canonical_provider(book.get("provider"))
        if provider not in {"bet365", "pinnacle"}:
            # In particular, never turn an arbitrary book average into original Avg.
            continue
        if provider in seen:
            raise QuoteRejected(f"duplicate {provider} rows are ambiguous")
        seen.add(provider)

        try:
            captured = _utc(book.get("captured_at"), f"{provider} captured_at")
            if response_received is not None and captured > response_received:
                raise QuoteRejected(f"{provider} capture is later than the client response receipt")
            if not attestation["schedule_time"] < captured <= attestation["quote_time"] < kickoff:
                raise QuoteRejected(
                    f"{provider} capture must follow schedule witness and precede quote witness/kickoff"
                )
            if not attestation["earliest"] <= captured <= attestation["latest"]:
                raise QuoteRejected(f"{provider} capture is outside the attested quote bundle range")
            minutes = _number(
                book.get("minutes_before_scheduled_start"),
                f"{provider} minutes_before_scheduled_start",
            )
            if minutes <= 0:
                raise QuoteRejected(f"{provider} capture is not strictly pre-kickoff")
            computed_minutes = (kickoff - captured).total_seconds() / 60.0
            if abs(computed_minutes - minutes) > 0.25:
                raise QuoteRejected(f"{provider} scheduled-start minutes do not match captured_at")
            provider_source = _text(book.get("source"), f"{provider} source")
            if provider_source not in _ALLOWED_GET_ODDS_SOURCES:
                raise QuoteRejected(
                    f"{provider} source is not in the reviewed get_odds source allowlist"
                )
            american = {
                "home": _number(book.get("home_ml_close"), f"{provider} home_ml_close"),
                "draw": _number(book.get("draw_ml_close"), f"{provider} draw_ml_close"),
                "away": _number(book.get("away_ml_close"), f"{provider} away_ml_close"),
            }
            decimal = {side: american_to_decimal(value) for side, value in american.items()}
        except QuoteRejected as exc:
            rejected[provider] = str(exc)
            continue

        candidates[provider] = {
            "provider_source": provider_source,
            "captured_at": captured,
            "minutes": minutes,
            "american": american,
            "decimal": decimal,
        }

    for rank, provider in enumerate(_ORIGINAL_PRIORITY[:2], start=1):
        candidate = candidates.get(provider)
        if candidate is None:
            continue
        captured = candidate["captured_at"]
        return StrikerApiPregameQuote(
            game_id=game_id,
            selected_provider=provider,
            provider_source=candidate["provider_source"],
            source_priority_rank=rank,
            captured_at_utc=captured.isoformat().replace("+00:00", "Z"),
            scheduled_start_utc=kickoff.isoformat().replace("+00:00", "Z"),
            minutes_before_scheduled_start=candidate["minutes"],
            american_odds_private=candidate["american"],
            decimal_odds_private=candidate["decimal"],
            source_witness_comment_id=attestation["source_comment_id"],
            source_witness_created_at_utc=attestation["source_time"].isoformat().replace("+00:00", "Z"),
            source_witness_payload_sha256=attestation["source_payload_sha"],
            schedule_witness_comment_id=attestation["schedule_comment_id"],
            schedule_witness_created_at_utc=attestation["schedule_time"].isoformat().replace("+00:00", "Z"),
            schedule_witness_payload_sha256=attestation["schedule_payload_sha"],
            quote_witness_comment_id=attestation["quote_comment_id"],
            quote_witness_created_at_utc=attestation["quote_time"].isoformat().replace("+00:00", "Z"),
            quote_witness_payload_sha256=attestation["quote_payload_sha"],
            quote_bundle_manifest_sha256=attestation["quote_manifest_sha"],
            quote_bundle_source_archive_sha256=attestation["source_archive_sha"],
        )

    if rejected:
        detail = "; ".join(f"{provider}: {reason}" for provider, reason in sorted(rejected.items()))
        raise QuoteRejected("no valid original-priority bookmaker quote; " + detail)
    raise QuoteRejected("no documented Bet365 or Pinnacle quote; Avg equivalence is unsupported")

def parse_strikerapi_get_odds_pregame_quote(
    request_body: bytes,
    response_body: bytes,
    source_archive_bytes: bytes,
    quote_bundle_manifest_body: bytes,
    *,
    expected_game_id: str,
    expected_home_team_id: str,
    expected_away_team_id: str,
    expected_kickoff_utc: str,
    source_bundle_attestation: Mapping[str, Any],
) -> StrikerApiPregameQuote:
    """Verify exact private get_odds bytes and their quote witness before parsing.

    The caller must supply the raw request/response bytes, exact source archive
    bytes, canonical endpoint-specific manifest bytes, and the authenticated
    source/schedule/quote attestation returned by the existing witness verifier.
    This function performs no network, GitHub, Supabase, filesystem or provider
    operation. It never accepts a generic get_line_at_time attestation as proof
    for a get_odds response.
    """
    for raw, label in (
        (request_body, "get_odds request body"),
        (response_body, "get_odds response body"),
        (source_archive_bytes, "source archive"),
        (quote_bundle_manifest_body, "get_odds quote manifest"),
    ):
        if not isinstance(raw, (bytes, bytearray)) or not raw:
            raise QuoteRejected(f"{label} must be non-empty bytes")
    if len(request_body) > 16_384:
        raise QuoteRejected("get_odds request body exceeds the fixed size limit")
    if len(response_body) > 2_000_000:
        raise QuoteRejected("get_odds response body exceeds the fixed size limit")
    if len(source_archive_bytes) > 50_000_000:
        raise QuoteRejected("source archive exceeds the fixed size limit")
    if len(quote_bundle_manifest_body) > 65_536:
        raise QuoteRejected("get_odds quote manifest exceeds the fixed size limit")

    expected_id = _text(expected_game_id, "expected_game_id")
    expected_home = _text(expected_home_team_id, "expected_home_team_id")
    expected_away = _text(expected_away_team_id, "expected_away_team_id")
    expected_kickoff = _utc(expected_kickoff_utc, "expected_kickoff_utc")

    request = _strict_json(request_body, "get_odds request")
    if _canonical_json(dict(request)) != bytes(request_body):
        raise QuoteRejected("get_odds request JSON must be canonical")
    request_mode = "single"
    batch_start: date | None = None
    batch_end: date | None = None
    if set(request) == {"game_id", "league"} and request.get("game_id") == expected_id:
        if request.get("league") != "seriea":
            raise QuoteRejected("single-game requests are restricted to league=seriea")
        request_mode = "single"
    elif set(request) in ({"date", "league", "limit"}, {"date", "end_date", "league", "limit"}):
        if _text(request.get("league"), "batch league").casefold() != "seriea":
            raise QuoteRejected("date-batch requests are restricted to the original Serie A cohort")
        limit = request.get("limit")
        if type(limit) is not int or limit != 40:
            raise QuoteRejected("date-batch requests must use the first complete 40-game page")
        try:
            batch_start = date.fromisoformat(_text(request.get("date"), "batch date"))
            batch_end = date.fromisoformat(
                _text(request.get("end_date"), "batch end_date")
                if "end_date" in request else request["date"]
            )
        except (TypeError, ValueError) as exc:
            raise QuoteRejected("date-batch range must use YYYY-MM-DD") from exc
        if batch_end < batch_start or (batch_end - batch_start).days > 6:
            raise QuoteRejected("date-batch range must span one to seven UTC days")
        request_mode = "date_batch"
    else:
        raise QuoteRejected("get_odds request must bind one game_id or an exact Serie A date-batch request")

    manifest = _strict_json(quote_bundle_manifest_body, "get_odds quote manifest")
    if set(manifest) != _GET_ODDS_MANIFEST_FIELDS:
        raise QuoteRejected("get_odds quote manifest fields differ from the frozen contract")
    if _canonical_json(dict(manifest)) != bytes(quote_bundle_manifest_body):
        raise QuoteRejected("get_odds quote manifest must be canonical JSON")
    manifest_without_hash = dict(manifest)
    recorded_manifest_payload_sha = _sha256(
        manifest_without_hash.pop("manifest_payload_sha256", None),
        "get_odds manifest payload SHA-256",
    )
    if hashlib.sha256(_canonical_json(manifest_without_hash)).hexdigest() != recorded_manifest_payload_sha:
        raise QuoteRejected("get_odds manifest payload SHA-256 mismatch")

    if (
        manifest.get("schema_version") != _GET_ODDS_MANIFEST_SCHEMA
        or manifest.get("provider") != "StrikerAPI"
        or manifest.get("endpoint") != _GET_ODDS_ENDPOINT_URL
        or manifest.get("request_method") != "POST"
        or manifest.get("request_path") != _GET_ODDS_ENDPOINT_PATH
    ):
        raise QuoteRejected("private quote manifest is not for the exact StrikerAPI get_odds endpoint")
    if manifest.get("files") != _GET_ODDS_MANIFEST_FILES:
        raise QuoteRejected("get_odds private bundle file inventory is not exact")
    if manifest.get("privacy") != _GET_ODDS_PRIVACY:
        raise QuoteRejected("get_odds private bundle privacy contract is invalid")
    if manifest.get("game_id") != expected_id:
        raise QuoteRejected("get_odds manifest game_id differs from the witnessed fixture")
    if _utc(manifest.get("target_kickoff_utc"), "manifest target kickoff") != expected_kickoff:
        raise QuoteRejected("get_odds manifest kickoff differs from the witnessed schedule")

    request_started = _utc(manifest.get("request_started_at_utc"), "manifest request start")
    response_received = _utc(manifest.get("response_received_at_utc"), "manifest response receipt")
    if request_started > response_received:
        raise QuoteRejected("get_odds request/response client timestamps are reversed")
    if request_mode == "date_batch":
        assert batch_start is not None and batch_end is not None
        # A same-day request could contain already-finished fixtures and their outcomes.
        # Only future UTC dates are eligible for a batch capture.
        if batch_start <= request_started.date():
            raise QuoteRejected("date-batch must start after the request UTC date to avoid completed outcomes")
        if not batch_start <= expected_kickoff.date() <= batch_end:
            raise QuoteRejected("witnessed kickoff is outside the requested date-batch range")

    request_sha = _bytes_sha256(request_body, "get_odds request body")
    response_sha = _bytes_sha256(response_body, "get_odds response body")
    source_sha = _bytes_sha256(source_archive_bytes, "source archive")
    if _sha256(manifest.get("request_body_sha256"), "manifest request SHA") != request_sha:
        raise QuoteRejected("get_odds request body SHA-256 mismatch")
    if _sha256(manifest.get("response_body_sha256"), "manifest response SHA") != response_sha:
        raise QuoteRejected("get_odds response body SHA-256 mismatch")
    if _sha256(manifest.get("source_archive_sha256"), "manifest source archive SHA") != source_sha:
        raise QuoteRejected("get_odds source archive SHA-256 mismatch")

    manifest_sha = _bytes_sha256(quote_bundle_manifest_body, "get_odds quote manifest")
    if not isinstance(source_bundle_attestation, Mapping):
        raise QuoteRejected("authenticated source/schedule/quote attestation is required")
    if source_bundle_attestation.get("quote_bundle_manifest_sha256") != manifest_sha:
        raise QuoteRejected("quote witness does not bind the exact get_odds manifest bytes")
    if source_bundle_attestation.get("quote_bundle_source_archive_sha256") != source_sha:
        raise QuoteRejected("quote witness does not bind the exact source archive bytes")

    verified = _verified_attestation(source_bundle_attestation, expected_kickoff)
    if not (
        verified["schedule_time"] <= request_started
        <= response_received <= verified["quote_time"] < expected_kickoff
    ):
        raise QuoteRejected("source/schedule/quote witnesses must enclose the exact request and response times")
    quote_target = verified["quote_witness_payload"].get("target_fixture", {})
    if (
        str(quote_target.get("game_id")) != expected_id
        or str(quote_target.get("home_team_id")) != expected_home
        or str(quote_target.get("away_team_id")) != expected_away
    ):
        raise QuoteRejected("quote witness target fixture differs from the expected game/team identity")

    response = _strict_json(response_body, "get_odds response")
    return _parse_strikerapi_get_odds_response_mapping(
        response,
        expected_game_id=expected_id,
        expected_home_team_id=expected_home,
        expected_away_team_id=expected_away,
        expected_kickoff_utc=expected_kickoff_utc,
        source_bundle_attestation=source_bundle_attestation,
        allow_batch=request_mode == "date_batch",
        response_received_at_utc=manifest.get("response_received_at_utc"),
    )

