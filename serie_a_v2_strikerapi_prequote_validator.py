"""Fail-closed, offline validator for a StrikerAPI match snapshot captured before a quote.

This module performs no network, API-key, database, filesystem, or model operations.
The caller is responsible for keeping the exact raw response in a private immutable
artifact and supplying its SHA-256 plus the capture and quote timestamps.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime, timezone
from typing import Any, Mapping


class PrequoteSnapshotError(ValueError):
    """Raised when a source response cannot be proven safe for pre-quote use."""


_REQUIRED_TEAM_STATS = ("goals", "corners", "yellow_cards", "red_cards")
_EXCLUDED_PROVIDER_FIELDS = (
    "odds",
    "players",
    "key_events",
    "game.result",
    "game.home.score",
    "game.away.score",
    "game.attendance",
)


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise PrequoteSnapshotError(f"{label} must be an object")
    return value


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise PrequoteSnapshotError(f"{label} must be a non-empty string or integer id")
    result = str(value).strip()
    if not result:
        raise PrequoteSnapshotError(f"{label} must be a non-empty string or integer id")
    return result


def _aware_utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        raw = value.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise PrequoteSnapshotError(f"{label} must be an ISO-8601 timestamp") from exc
    else:
        raise PrequoteSnapshotError(f"{label} must be an ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PrequoteSnapshotError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _count_or_none(value: Any, label: str) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise PrequoteSnapshotError(f"{label} must be a non-negative integer or null")
    if isinstance(value, int):
        result = value
    elif isinstance(value, float) and value.is_integer():
        result = int(value)
    else:
        raise PrequoteSnapshotError(f"{label} must be a non-negative integer or null")
    if result < 0:
        raise PrequoteSnapshotError(f"{label} must be a non-negative integer or null")
    return result


def _points(home_goals: int | None, away_goals: int | None) -> tuple[int | None, int | None]:
    if home_goals is None or away_goals is None:
        return None, None
    if home_goals > away_goals:
        return 3, 0
    if home_goals < away_goals:
        return 0, 3
    return 1, 1


def validate_strikerapi_prequote_snapshot(
    raw_response: bytes,
    *,
    expected_sha256: str,
    captured_at_utc: datetime | str,
    quote_time_utc: datetime | str,
    target_kickoff_utc: datetime | str,
    expected_game_id: str | int,
    expected_season: str | int,
    expected_match_date: str,
    expected_stage: str,
    expected_competition: str,
    request_league: str,
    expected_home_team_id: str | int,
    expected_away_team_id: str | int,
) -> dict[str, Any]:
    """Validate one prior completed match and return a stats-only projection.

    The raw response SHA is calculated before JSON parsing. Provider timestamps
    and the local capture timestamp must precede the target market quote, and
    the target market quote must be strictly before the target fixture kickoff.
    provider date-only cutoff is strict: a match on the quote's UTC date is
    rejected even if its kickoff was earlier that day.
    ``expected_competition`` must be bound by the caller to the fixed
    ``league=seriea`` query scope: documented ``list_games`` rows do not expose
    a competition field.
    """
    if not isinstance(raw_response, (bytes, bytearray)) or not raw_response:
        raise PrequoteSnapshotError("raw_response must be non-empty bytes")
    raw_bytes = bytes(raw_response)

    expected_hash = _text(expected_sha256, "expected_sha256").lower()
    if re.fullmatch(r"[0-9a-f]{64}", expected_hash) is None:
        raise PrequoteSnapshotError("expected_sha256 must be a 64-character hexadecimal SHA-256")
    actual_hash = hashlib.sha256(raw_bytes).hexdigest()
    if actual_hash != expected_hash:
        raise PrequoteSnapshotError("raw response SHA-256 does not match the recorded digest")

    captured_at = _aware_utc(captured_at_utc, "captured_at_utc")
    quote_time = _aware_utc(quote_time_utc, "quote_time_utc")
    target_kickoff = _aware_utc(target_kickoff_utc, "target_kickoff_utc")
    if captured_at >= quote_time:
        raise PrequoteSnapshotError("source capture must be strictly earlier than the quote snapshot")
    if quote_time >= target_kickoff:
        raise PrequoteSnapshotError("target market quote must be strictly before target kickoff")

    try:
        root = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PrequoteSnapshotError("raw response must be valid UTF-8 JSON") from exc
    root = _mapping(root, "response")
    payload = root.get("data", root)
    payload = _mapping(payload, "response.data")

    game = _mapping(payload.get("game"), "game")
    game_id = _text(game.get("game_id"), "game.game_id")
    if game_id != _text(expected_game_id, "expected_game_id"):
        raise PrequoteSnapshotError("game_id does not match the identity-only list_games row")

    season = _text(game.get("season"), "game.season")
    if season != _text(expected_season, "expected_season"):
        raise PrequoteSnapshotError("season does not match the identity-only list_games row")

    match_date_text = _text(game.get("date"), "game.date")
    try:
        match_date = date.fromisoformat(match_date_text)
        expected_date = date.fromisoformat(_text(expected_match_date, "expected_match_date"))
    except ValueError as exc:
        raise PrequoteSnapshotError("game.date and expected_match_date must be YYYY-MM-DD") from exc
    if match_date != expected_date:
        raise PrequoteSnapshotError("game.date does not match the identity-only list_games row")
    if match_date >= quote_time.date():
        raise PrequoteSnapshotError("same-day or future match is not eligible for V2 prior-day features")

    status = _text(game.get("status"), "game.status").casefold()
    if status != "final":
        raise PrequoteSnapshotError("only final historical matches are eligible")

    stage = _text(game.get("stage"), "game.stage")
    if stage.casefold() != _text(expected_stage, "expected_stage").casefold():
        raise PrequoteSnapshotError("stage does not match the expected league stage")

    # list_games does not expose competition; expected_competition must come
    # from the caller's fixed league=seriea query scope, not a list_games row.
    request_league_value = _text(request_league, "request_league").casefold()
    if request_league_value != "seriea":
        raise PrequoteSnapshotError("get_game request league must be explicitly set to seriea")
    competition = _text(game.get("competition"), "game.competition")
    if competition.casefold() != _text(expected_competition, "expected_competition").casefold():
        raise PrequoteSnapshotError("competition does not match the expected Serie A competition")

    starts_at = _aware_utc(game.get("starts_at"), "game.starts_at")
    if starts_at >= quote_time:
        raise PrequoteSnapshotError("historical match kickoff must be earlier than the quote snapshot")

    provider_updated_at = _aware_utc(game.get("updated_at"), "game.updated_at")
    if provider_updated_at > captured_at:
        raise PrequoteSnapshotError("provider game.updated_at is later than the local source capture")

    home = _mapping(game.get("home"), "game.home")
    away = _mapping(game.get("away"), "game.away")
    home_score = _count_or_none(home.get("score"), "game.home.score")
    away_score = _count_or_none(away.get("score"), "game.away.score")
    if home_score is None or away_score is None:
        raise PrequoteSnapshotError("game home/away score is missing or null")
    game_result = _text(game.get("result"), "game.result").upper()
    if game_result not in {"H", "D", "A"}:
        raise PrequoteSnapshotError("game.result must be H, D or A for a final match")
    home_team_id = _text(home.get("team_id"), "game.home.team_id")
    away_team_id = _text(away.get("team_id"), "game.away.team_id")
    expected_home = _text(expected_home_team_id, "expected_home_team_id")
    expected_away = _text(expected_away_team_id, "expected_away_team_id")
    if home_team_id != expected_home or away_team_id != expected_away:
        raise PrequoteSnapshotError("home/away team ids do not match the identity-only list_games row")
    if home_team_id == away_team_id:
        raise PrequoteSnapshotError("home and away team ids must be different")

    team_stats = payload.get("team_stats")
    if not isinstance(team_stats, list) or len(team_stats) != 2:
        raise PrequoteSnapshotError("team_stats must contain exactly two team rows")

    rows_by_id: dict[str, Mapping[str, Any]] = {}
    for index, raw_row in enumerate(team_stats):
        row = _mapping(raw_row, f"team_stats[{index}]")
        team_id = _text(row.get("team_id"), f"team_stats[{index}].team_id")
        if team_id in rows_by_id:
            raise PrequoteSnapshotError("team_stats contains a duplicate team_id")
        if team_id not in {home_team_id, away_team_id}:
            raise PrequoteSnapshotError("team_stats contains an unexpected team_id")
        is_home = row.get("home")
        if not isinstance(is_home, bool):
            raise PrequoteSnapshotError("team_stats.home must be boolean")
        if is_home != (team_id == home_team_id):
            raise PrequoteSnapshotError("team_stats.home flag does not match the game home/away identity")
        rows_by_id[team_id] = row

    if set(rows_by_id) != {home_team_id, away_team_id}:
        raise PrequoteSnapshotError("team_stats must contain both expected teams")

    normalized_stats: dict[str, dict[str, Any]] = {}
    for role, team_id in (("home", home_team_id), ("away", away_team_id)):
        row = rows_by_id[team_id]
        values: dict[str, int | None] = {}
        for field in _REQUIRED_TEAM_STATS:
            if field not in row:
                raise PrequoteSnapshotError(f"team_stats.{field} is missing for {role}")
            values[field] = _count_or_none(row[field], f"team_stats.{field} for {role}")
            if values[field] is None:
                raise PrequoteSnapshotError(f"team_stats.{field} is null/unverified for {role}")
        normalized_stats[role] = {"team_id": team_id, **values}

    home_goals = normalized_stats["home"]["goals"]
    away_goals = normalized_stats["away"]["goals"]
    if home_score != home_goals or away_score != away_goals:
        raise PrequoteSnapshotError("game home/away score does not match team_stats goals")
    expected_result = "H" if home_goals > away_goals else "A" if home_goals < away_goals else "D"
    if game_result != expected_result:
        raise PrequoteSnapshotError("game.result does not match team_stats goals")

    home_points, away_points = _points(
        normalized_stats["home"]["goals"],
        normalized_stats["away"]["goals"],
    )
    normalized_stats["home"]["points"] = home_points
    normalized_stats["away"]["points"] = away_points

    return {
        "source_receipt": {
            "provider": "StrikerAPI",
            "request_league": request_league_value,
            "game_id": game_id,
            "raw_response_sha256": actual_hash,
            "provider_updated_at_utc": provider_updated_at.isoformat(),
            "captured_at_utc": captured_at.isoformat(),
            "quote_time_utc": quote_time.isoformat(),
            "target_kickoff_utc": target_kickoff.isoformat(),
            "target_quote_is_pre_match": True,
            "source_before_quote": True,
            "provider_updated_before_capture": True,
            "excluded_provider_fields": list(_EXCLUDED_PROVIDER_FIELDS),
        },
        "match": {
            "game_id": game_id,
            "season": season,
            "date": match_date.isoformat(),
            "starts_at_utc": starts_at.isoformat(),
            "stage": stage,
            "competition": competition,
            "home_team_id": home_team_id,
            "away_team_id": away_team_id,
        },
        "team_stats": normalized_stats,
    }
