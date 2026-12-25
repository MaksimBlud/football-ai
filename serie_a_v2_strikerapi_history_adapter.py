"""Map already-validated StrikerAPI match snapshots to original V2 history rows.

This is a pure adapter: no HTTP, API key, filesystem, database, model, or
forecast operations. It consumes the sanitized projection emitted by the
offline StrikerAPI prequote validator. It does not independently re-hash raw
transport bytes; the upstream validator/private capture receipt owns that
proof.
"""
from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timezone
from typing import Any

import pandas as pd

from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG


V2_HISTORICAL_TEAM_ALIASES = {"Atalanta BC": "Atalanta"}
EXPECTED_SERIE_A_STAGE = "Regular Season"
EXPECTED_SERIE_A_COMPETITION = "Italian Serie A"
EXPECTED_FINAL_STATUS = "final"


class StrikerApiHistoryAdapterError(ValueError):
    """Raised when a validated source projection cannot become safe V2 history."""


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise StrikerApiHistoryAdapterError(f"{label} must be an object")
    return value


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise StrikerApiHistoryAdapterError(f"{label} must be a non-empty string or integer id")
    result = str(value).strip()
    if not result:
        raise StrikerApiHistoryAdapterError(f"{label} must be a non-empty string or integer id")
    return result


def _canonical_team_name(value: Any, label: str) -> str:
    name = _text(value, label)
    known = SERIE_A_RUNTIME_CONFIG.aliases.get(name, name)
    canonical = V2_HISTORICAL_TEAM_ALIASES.get(known, known)
    if not canonical:
        raise StrikerApiHistoryAdapterError(f"{label} must resolve to a non-empty canonical team name")
    return canonical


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
            raise StrikerApiHistoryAdapterError(
                f"{label} must be an ISO-8601 timestamp"
            ) from exc
    else:
        raise StrikerApiHistoryAdapterError(f"{label} must be an ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise StrikerApiHistoryAdapterError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _date(value: Any, label: str) -> date:
    if not isinstance(value, str):
        raise StrikerApiHistoryAdapterError(f"{label} must be a canonical YYYY-MM-DD date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise StrikerApiHistoryAdapterError(
            f"{label} must be a canonical YYYY-MM-DD date"
        ) from exc
    if parsed.isoformat() != value:
        raise StrikerApiHistoryAdapterError(f"{label} must be a canonical YYYY-MM-DD date")
    return parsed


def _count(value: Any, label: str) -> int:
    if isinstance(value, bool):
        raise StrikerApiHistoryAdapterError(f"{label} must be a non-negative integer")
    if isinstance(value, int):
        result = value
    elif isinstance(value, float) and value.is_integer():
        result = int(value)
    else:
        raise StrikerApiHistoryAdapterError(f"{label} must be a non-negative integer")
    if result < 0:
        raise StrikerApiHistoryAdapterError(f"{label} must be a non-negative integer")
    return result


def _row_from_validated_snapshot(
    snapshot: Mapping[str, Any],
    *,
    team_names_by_id: Mapping[str, str] | None,
    expected_quote: datetime,
    expected_kickoff: datetime,
) -> dict[str, Any]:
    receipt = _mapping(snapshot.get("source_receipt"), "source_receipt")
    match = _mapping(snapshot.get("match"), "match")
    stats = _mapping(snapshot.get("team_stats"), "team_stats")

    if receipt.get("provider") != "StrikerAPI":
        raise StrikerApiHistoryAdapterError("source receipt provider must be StrikerAPI")
    if receipt.get("request_league") != "seriea":
        raise StrikerApiHistoryAdapterError("source receipt must attest request_league=seriea")
    if receipt.get("source_before_quote") is not True:
        raise StrikerApiHistoryAdapterError("upstream source-before-quote attestation is missing")
    if receipt.get("target_quote_is_pre_match") is not True:
        raise StrikerApiHistoryAdapterError("upstream target pre-match attestation is missing")
    if receipt.get("provider_updated_before_capture") is not True:
        raise StrikerApiHistoryAdapterError("upstream provider-update chronology attestation is missing")

    game_id = _text(match.get("game_id"), "match.game_id")
    if _text(receipt.get("game_id"), "source_receipt.game_id") != game_id:
        raise StrikerApiHistoryAdapterError("receipt and match game IDs differ")
    raw_sha = _text(receipt.get("raw_response_sha256"), "source_receipt.raw_response_sha256")
    if _SHA256.fullmatch(raw_sha) is None:
        raise StrikerApiHistoryAdapterError("raw response receipt must contain a SHA-256 digest")

    captured = _utc(receipt.get("captured_at_utc"), "source_receipt.captured_at_utc")
    provider_updated = _utc(
        receipt.get("provider_updated_at_utc"),
        "source_receipt.provider_updated_at_utc",
    )
    quote = _utc(receipt.get("quote_time_utc"), "source_receipt.quote_time_utc")
    kickoff = _utc(receipt.get("target_kickoff_utc"), "source_receipt.target_kickoff_utc")
    if quote != expected_quote or kickoff != expected_kickoff:
        raise StrikerApiHistoryAdapterError("source receipt belongs to a different target quote")
    if not provider_updated <= captured < quote < kickoff:
        raise StrikerApiHistoryAdapterError(
            "required chronology is provider_updated <= source_capture < quote < target_kickoff"
        )

    match_date = _date(match.get("date"), "match.date")
    starts_at = _utc(match.get("starts_at_utc"), "match.starts_at_utc")
    status = _text(match.get("status"), "match.status")
    if status.casefold() != EXPECTED_FINAL_STATUS:
        raise StrikerApiHistoryAdapterError(
            "match.status must be final for original V2 history"
        )
    stage = _text(match.get("stage"), "match.stage")
    if stage.casefold() != EXPECTED_SERIE_A_STAGE.casefold():
        raise StrikerApiHistoryAdapterError(
            "match.stage must be Regular Season for original Serie A V2 history"
        )
    competition = _text(match.get("competition"), "match.competition")
    if competition.casefold() != EXPECTED_SERIE_A_COMPETITION.casefold():
        raise StrikerApiHistoryAdapterError(
            "match.competition must be Italian Serie A for original V2 history"
        )
    if match_date >= quote.date():
        raise StrikerApiHistoryAdapterError(
            "date-only V2 history must be strictly earlier than the UTC quote date"
        )
    if starts_at >= quote or starts_at >= kickoff:
        raise StrikerApiHistoryAdapterError("historical match is not prior to the target quote or kickoff")

    home_id = _text(match.get("home_team_id"), "match.home_team_id")
    away_id = _text(match.get("away_team_id"), "match.away_team_id")
    if home_id == away_id:
        raise StrikerApiHistoryAdapterError("home and away team IDs must differ")

    home_name = _canonical_team_name(match.get("home_team_name"), "match.home_team_name")
    away_name = _canonical_team_name(match.get("away_team_name"), "match.away_team_name")
    if home_name.casefold() == away_name.casefold():
        raise StrikerApiHistoryAdapterError("home and away provider team names must be different")
    names = {home_id: home_name, away_id: away_name}
    if team_names_by_id is not None:
        for team_id, provider_name in names.items():
            mapped = team_names_by_id.get(team_id)
            if mapped is None:
                raise StrikerApiHistoryAdapterError(f"team_names_by_id is missing team ID {team_id}")
            canonical_mapped = _canonical_team_name(mapped, f"team_names_by_id[{team_id}]")
            if canonical_mapped != provider_name:
                raise StrikerApiHistoryAdapterError(
                    f"provider team name for ID {team_id} does not match the identity-only mapping"
                )

    home_stats = _mapping(stats.get("home"), "team_stats.home")
    away_stats = _mapping(stats.get("away"), "team_stats.away")
    if _text(home_stats.get("team_id"), "team_stats.home.team_id") != home_id:
        raise StrikerApiHistoryAdapterError("home stats team ID does not match match identity")
    if _text(away_stats.get("team_id"), "team_stats.away.team_id") != away_id:
        raise StrikerApiHistoryAdapterError("away stats team ID does not match match identity")

    home_goals = _count(home_stats.get("goals"), "team_stats.home.goals")
    away_goals = _count(away_stats.get("goals"), "team_stats.away.goals")
    home_corners = _count(home_stats.get("corners"), "team_stats.home.corners")
    away_corners = _count(away_stats.get("corners"), "team_stats.away.corners")
    result = "H" if home_goals > away_goals else "A" if home_goals < away_goals else "D"

    # Provider card totals are intentionally never read: second-yellow semantics
    # are not proven equivalent to the original Football-Data HY/AY/HR/AR fields.
    return {
        "Date": match_date.isoformat(),
        "HomeTeam": names[home_id],
        "AwayTeam": names[away_id],
        "FTHG": home_goals,
        "FTAG": away_goals,
        "FTR": result,
        "HC": home_corners,
        "AC": away_corners,
        "HY": None,
        "AY": None,
        "HR": None,
        "AR": None,
        "_v2_game_id": game_id,
        "_v2_home_team_id": home_id,
        "_v2_away_team_id": away_id,
        "_v2_home_team_name": home_name,
        "_v2_away_team_name": away_name,
        "_v2_starts_at_utc": starts_at.isoformat(),
        "_v2_raw_response_sha256": raw_sha,
        "_v2_provider_updated_at_utc": provider_updated.isoformat(),
        "_v2_source_captured_at_utc": captured.isoformat(),
        "_v2_quote_time_utc": quote.isoformat(),
        "_v2_target_kickoff_utc": kickoff.isoformat(),
        "_v2_unverified_card_fields_ignored": True,
    }


def build_strikerapi_history_frame(
    validated_matches: Sequence[Mapping[str, Any]] | Mapping[str, Any],
    *,
    team_names_by_id: Mapping[str, str] | None = None,
    quote_time_utc: datetime | str,
    target_kickoff_utc: datetime | str,
) -> pd.DataFrame:
    """Build prior-match rows for the original V2 builder from validated projections.

    Accepts either a sequence of validator outputs or the validator's grouped
    {"matches": {game_id: output}} result. The function only maps completed
    historical source records; it never accepts or reads a target result.
    """
    if team_names_by_id is not None and not isinstance(team_names_by_id, Mapping):
        raise StrikerApiHistoryAdapterError("team_names_by_id must be a mapping when supplied")
    expected_quote = _utc(quote_time_utc, "quote_time_utc")
    expected_kickoff = _utc(target_kickoff_utc, "target_kickoff_utc")
    if not expected_quote < expected_kickoff:
        raise StrikerApiHistoryAdapterError("target quote must be strictly before target kickoff")

    if isinstance(validated_matches, Mapping):
        selected = validated_matches.get("matches")
        if not isinstance(selected, Mapping):
            raise StrikerApiHistoryAdapterError("grouped input must contain a matches mapping")
        snapshots = list(selected.values())
    elif isinstance(validated_matches, Sequence) and not isinstance(
        validated_matches, (str, bytes, bytearray)
    ):
        snapshots = list(validated_matches)
    else:
        raise StrikerApiHistoryAdapterError("validated_matches must be a sequence or grouped batch")
    if not snapshots:
        raise StrikerApiHistoryAdapterError("at least one validated historical match is required")

    rows: list[dict[str, Any]] = []
    seen_game_ids: set[str] = set()
    seen_team_days: set[tuple[str, str]] = set()
    for snapshot in snapshots:
        row = _row_from_validated_snapshot(
            _mapping(snapshot, "validated match"),
            team_names_by_id=team_names_by_id,
            expected_quote=expected_quote,
            expected_kickoff=expected_kickoff,
        )
        game_id = row["_v2_game_id"]
        if game_id in seen_game_ids:
            raise StrikerApiHistoryAdapterError("duplicate historical game ID")
        seen_game_ids.add(game_id)
        for team_id in (row["_v2_home_team_id"], row["_v2_away_team_id"]):
            key = (team_id, row["Date"])
            if key in seen_team_days:
                raise StrikerApiHistoryAdapterError(
                    "multiple same-day matches for one team are ambiguous under the date-only V2 contract"
                )
            seen_team_days.add(key)
        rows.append(row)

    rows.sort(key=lambda row: (row["_v2_starts_at_utc"], row["_v2_game_id"]))
    frame = pd.DataFrame(rows)
    if frame.empty:
        raise StrikerApiHistoryAdapterError("no prior historical rows were produced")
    return frame
