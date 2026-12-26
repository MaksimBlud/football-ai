"""Research-only parser for StrikerAPI get_odds pre-match receipts.

No network calls, persistence, model inference, probability calculation, or market
anchor creation. Raw bookmaker prices are returned only in the private projection.
The public witness projection contains hashes and chronology metadata only.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
import re
from typing import Any, Mapping


class QuoteRejected(ValueError):
    """The quote response cannot safely support a pre-match receipt."""


_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ORIGINAL_PRIORITY = ("bet365", "pinnacle", "avg")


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


def _positive_id(value: Any, label: str) -> str:
    if isinstance(value, bool):
        raise QuoteRejected(f"{label} must be a positive ID")
    if isinstance(value, int) and value > 0:
        return str(value)
    if isinstance(value, str) and value.strip():
        return value.strip()
    raise QuoteRejected(f"{label} must be a positive ID")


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


def american_to_decimal(value: Any) -> float:
    """Convert one American price to decimal odds; no probability is calculated."""
    american = _number(value, "American odds")
    if american == 0:
        raise QuoteRejected("American odds cannot be zero")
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

    return {
        "source_time": source_time,
        "schedule_time": schedule_time,
        "quote_time": quote_time,
        "earliest": earliest,
        "latest": latest,
        "source_comment_id": _positive_id(
            attestation.get("source_witness_comment_id"), "source witness comment ID"
        ),
        "schedule_comment_id": _positive_id(
            attestation.get("schedule_witness_comment_id"), "schedule witness comment ID"
        ),
        "quote_comment_id": _positive_id(
            attestation.get("quote_witness_comment_id"), "quote witness comment ID"
        ),
        "source_payload_sha": _sha256(
            attestation.get("source_witness_payload_sha256"), "source witness payload SHA-256"
        ),
        "schedule_payload_sha": _sha256(
            attestation.get("schedule_witness_payload_sha256"), "schedule witness payload SHA-256"
        ),
        "quote_payload_sha": _sha256(
            attestation.get("quote_witness_payload_sha256"), "quote witness payload SHA-256"
        ),
        "quote_manifest_sha": _sha256(
            attestation.get("quote_bundle_manifest_sha256"), "quote bundle manifest SHA-256"
        ),
        "source_archive_sha": _sha256(
            attestation.get("quote_bundle_source_archive_sha256"), "quote source archive SHA-256"
        ),
    }


def parse_strikerapi_get_odds_pregame_quote(
    response: Mapping[str, Any],
    *,
    expected_game_id: str,
    expected_home_team_id: str,
    expected_away_team_id: str,
    expected_kickoff_utc: str,
    source_bundle_attestation: Mapping[str, Any],
) -> StrikerApiPregameQuote:
    """Select a strict pre-kickoff Bet365/Pinnacle quote from a verified bundle.

    source_bundle_attestation must be the authenticated result produced by the
    existing V2 source/schedule/quote witness verifier. This parser does not fetch
    comments, hash raw bytes, call StrikerAPI, or write data.
    """
    if not isinstance(response, Mapping):
        raise QuoteRejected("response must be a mapping")
    data = response.get("data")
    if not isinstance(data, Mapping):
        raise QuoteRejected("REST response must contain a data object")
    games = data.get("games")
    if not isinstance(games, list) or len(games) != 1:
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
