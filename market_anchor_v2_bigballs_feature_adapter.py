"""Pure, fail-closed mapping from Big Balls match responses to original V2 source rows.

This module performs no HTTP, storage, Supabase access, feature calculation,
model inference, or outcome evaluation. It only normalizes already supplied
response bytes into the unchanged Football-Data-shaped columns consumed by
the original V2 feature builder.

The public Big Balls Match schema documents kickoff_utc but does not document
the date-only field used by the frozen V2 history builder. Therefore the caller
must supply source_match_date explicitly after a separate date-semantics review.
This function never guesses a UTC or local date from kickoff_utc.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import json
from typing import Any


class BigBallsFeatureAdapterError(ValueError):
    """Raised when a source response cannot be mapped without guessing."""


CANONICAL_SOURCE_COLUMNS = (
    "Date",
    "HomeTeam",
    "AwayTeam",
    "FTHG",
    "FTAG",
    "FTR",
    "HC",
    "AC",
    "HY",
    "AY",
    "HR",
    "AR",
)


def _json_object(body: bytes, field: str) -> dict[str, Any]:
    if not isinstance(body, bytes) or not body:
        raise BigBallsFeatureAdapterError(f"{field} response must be non-empty raw bytes")
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BigBallsFeatureAdapterError(f"{field} response is not valid UTF-8 JSON") from exc
    if not isinstance(payload, dict):
        raise BigBallsFeatureAdapterError(f"{field} response must be a JSON object")
    return payload


def _utc(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise BigBallsFeatureAdapterError(f"{field} must be an offset-aware UTC timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise BigBallsFeatureAdapterError(
            f"{field} must be an offset-aware UTC timestamp"
        ) from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise BigBallsFeatureAdapterError(f"{field} must be an offset-aware UTC timestamp")
    return parsed.astimezone(timezone.utc)


def _identifier(value: Any, field: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise BigBallsFeatureAdapterError(f"{field} must be a non-empty identifier")
    result = str(value).strip()
    if not result:
        raise BigBallsFeatureAdapterError(f"{field} must be a non-empty identifier")
    return result


def _name(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise BigBallsFeatureAdapterError(f"{field} must be a non-empty team name")
    return value.strip()


def _nonnegative_int(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise BigBallsFeatureAdapterError(
            f"{field} must be a present nonnegative integer; missing values are not zero"
        )
    return value


def normalize_bigballs_match_for_original_v2(
    match_body: bytes,
    statistics_body: bytes,
    *,
    source_match_date: str | None,
    match_received_at_utc: str,
    statistics_received_at_utc: str,
) -> dict[str, Any]:
    """Return one canonical historical row; never infer its date from kickoff_utc."""
    if not isinstance(source_match_date, str) or not source_match_date.strip():
        raise BigBallsFeatureAdapterError(
            "explicit source_match_date is required; do not infer it from kickoff_utc"
        )
    try:
        parsed_date = date.fromisoformat(source_match_date)
    except ValueError as exc:
        raise BigBallsFeatureAdapterError(
            "source_match_date must be an explicit ISO YYYY-MM-DD date"
        ) from exc
    if parsed_date.isoformat() != source_match_date:
        raise BigBallsFeatureAdapterError(
            "source_match_date must be an explicit ISO YYYY-MM-DD date"
        )

    match_payload = _json_object(match_body, "match")
    statistics_payload = _json_object(statistics_body, "statistics")
    match = match_payload.get("data")
    if not isinstance(match, dict):
        raise BigBallsFeatureAdapterError("match response data object is required")

    league = _name(match.get("league"), "match.league")
    normalized_league = "".join(character for character in league.casefold() if character.isalnum())
    if "seriea" not in normalized_league:
        raise BigBallsFeatureAdapterError("source match must belong to Serie A")
    status = _name(match.get("status"), "match.status").casefold()
    if status != "finished":
        raise BigBallsFeatureAdapterError("source match must be finished")
    source_match_id = _identifier(match.get("id"), "match.id")

    source_kickoff = _utc(match.get("kickoff_utc"), "match.kickoff_utc")
    match_received = _utc(match_received_at_utc, "match_received_at_utc")
    statistics_received = _utc(statistics_received_at_utc, "statistics_received_at_utc")
    if not source_kickoff < match_received:
        raise BigBallsFeatureAdapterError("match receipt must follow source kickoff")
    if not match_received < statistics_received:
        raise BigBallsFeatureAdapterError(
            "statistics receipt must strictly follow match receipt"
        )

    score = match.get("score")
    if not isinstance(score, dict):
        raise BigBallsFeatureAdapterError("finished source match must carry a score object")
    home_goals = _nonnegative_int(score.get("home"), "score.home")
    away_goals = _nonnegative_int(score.get("away"), "score.away")

    home = match.get("home")
    away = match.get("away")
    if not isinstance(home, dict) or not isinstance(away, dict):
        raise BigBallsFeatureAdapterError("match home/away identity objects are required")
    home_id = _identifier(home.get("id"), "match.home.id")
    away_id = _identifier(away.get("id"), "match.away.id")
    home_name = _name(home.get("name"), "match.home.name")
    away_name = _name(away.get("name"), "match.away.name")
    if home_id == away_id or home_name.casefold() == away_name.casefold():
        raise BigBallsFeatureAdapterError("home and away identities must differ")
    if source_match_id == home_id or source_match_id == away_id:
        raise BigBallsFeatureAdapterError("match ID must differ from team IDs")

    stats_meta = statistics_payload.get("meta")
    stats_data = statistics_payload.get("data")
    if not isinstance(stats_meta, dict) or stats_meta.get("available") is not True:
        raise BigBallsFeatureAdapterError("provider must explicitly report available statistics")
    if not isinstance(stats_data, dict):
        raise BigBallsFeatureAdapterError("statistics response data object is required")
    response_match_id = stats_data.get("match_id")
    if response_match_id is not None and _identifier(
        response_match_id, "statistics.match_id"
    ) != source_match_id:
        raise BigBallsFeatureAdapterError("statistics response match ID does not match source match")

    stats_home = stats_data.get("home")
    stats_away = stats_data.get("away")
    if not isinstance(stats_home, dict) or not isinstance(stats_away, dict):
        raise BigBallsFeatureAdapterError("both home and away team-stat objects are required")
    if _identifier(stats_home.get("team_id"), "statistics.home.team_id") != home_id:
        raise BigBallsFeatureAdapterError("home statistics team ID does not match source fixture")
    if _identifier(stats_away.get("team_id"), "statistics.away.team_id") != away_id:
        raise BigBallsFeatureAdapterError("away statistics team ID does not match source fixture")

    values: dict[str, dict[str, int]] = {}
    for side_name, side in (("home", stats_home), ("away", stats_away)):
        stats_as_of = _utc(side.get("stats_as_of"), f"statistics.{side_name}.stats_as_of")
        if not source_kickoff < stats_as_of:
            raise BigBallsFeatureAdapterError(
                f"statistics.{side_name}.stats_as_of must follow source kickoff"
            )
        if stats_as_of > statistics_received:
            raise BigBallsFeatureAdapterError(
                f"statistics.{side_name}.stats_as_of must not be later than local receipt"
            )
        values[side_name] = {
            "corners": _nonnegative_int(
                side.get("corner_kicks"), f"statistics.{side_name}.corner_kicks"
            ),
            "yellow": _nonnegative_int(
                side.get("yellow_cards"), f"statistics.{side_name}.yellow_cards"
            ),
            "red": _nonnegative_int(
                side.get("red_cards"), f"statistics.{side_name}.red_cards"
            ),
        }

    result = "H" if home_goals > away_goals else "A" if home_goals < away_goals else "D"
    return {
        "Date": parsed_date.strftime("%d/%m/%Y"),
        "HomeTeam": home_name,
        "AwayTeam": away_name,
        "FTHG": home_goals,
        "FTAG": away_goals,
        "FTR": result,
        "HC": values["home"]["corners"],
        "AC": values["away"]["corners"],
        "HY": values["home"]["yellow"],
        "AY": values["away"]["yellow"],
        "HR": values["home"]["red"],
        "AR": values["away"]["red"],
    }
