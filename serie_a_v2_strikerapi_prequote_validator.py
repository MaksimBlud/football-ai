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


_REQUIRED_TEAM_STATS = ("goals", "corners")
_UNVERIFIED_CARD_STATS = ("yellow_cards", "red_cards")
_EXCLUDED_PROVIDER_FIELDS = (
    "odds",
    "players",
    "key_events",
    "game.result",
    "game.home.score",
    "game.away.score",
    "game.attendance",
    "team_stats.yellow_cards",
    "team_stats.red_cards",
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


def _opaque_card_event_diagnostics(
    key_events: Any,
    *,
    home_team_id: str,
    away_team_id: str,
) -> dict[str, Any]:
    """Preserve card-like event type strings for audit only; never map them to V2."""
    if key_events is None:
        return {
            "status": "KEY_EVENTS_NOT_PROVIDED",
            "semantics_equivalent_to_football_data": False,
            "feature_input_used": False,
            "type_counts_by_team": {"home": {}, "away": {}},
            "events_by_team": {"home": [], "away": []},
        }
    if not isinstance(key_events, list):
        raise PrequoteSnapshotError("key_events must be a list when provided")

    team_ids = {"home": home_team_id, "away": away_team_id}
    counts: dict[str, dict[str, int]] = {"home": {}, "away": {}}
    events: dict[str, list[dict[str, Any]]] = {"home": [], "away": []}
    for index, raw_event in enumerate(key_events):
        event = _mapping(raw_event, f"key_events[{index}]")
        event_type_value = event.get("type")
        if not isinstance(event_type_value, str) or not event_type_value.strip():
            raise PrequoteSnapshotError(f"key_events[{index}].type must be a non-empty string")
        event_type = event_type_value.strip().casefold()
        if "card" not in event_type:
            continue
        event_team_id = _text(event.get("team_id"), f"key_events[{index}].team_id")
        if event_team_id == team_ids["home"]:
            role = "home"
        elif event_team_id == team_ids["away"]:
            role = "away"
        else:
            raise PrequoteSnapshotError(
                f"key_events[{index}] card team_id is not one of the expected match teams"
            )
        minute = _count_or_none(event.get("minute"), f"key_events[{index}].minute")
        added_minute = _count_or_none(
            event.get("added_minute"),
            f"key_events[{index}].added_minute",
        )
        counts[role][event_type] = counts[role].get(event_type, 0) + 1
        events[role].append({
            "type": event_type,
            "minute": minute,
            "added_minute": added_minute,
        })

    has_card_types = any(counts[role] for role in ("home", "away"))
    return {
        "status": (
            "OPAQUE_CARD_EVENT_TYPES_CAPTURED"
            if has_card_types
            else "NO_CARD_TYPE_EVENTS_IN_KEY_EVENTS"
        ),
        "semantics_equivalent_to_football_data": False,
        "feature_input_used": False,
        "type_counts_by_team": counts,
        "events_by_team": events,
    }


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
    expected_target_game_id: str | int,
    expected_target_home_team_id: str | int,
    expected_target_away_team_id: str | int,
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
    home_team_name = _text(home.get("name"), "game.home.name")
    away_team_name = _text(away.get("name"), "game.away.name")
    if home_team_name.casefold() == away_team_name.casefold():
        raise PrequoteSnapshotError("home and away team names must be different")
    expected_home = _text(expected_home_team_id, "expected_home_team_id")
    expected_away = _text(expected_away_team_id, "expected_away_team_id")
    if home_team_id != expected_home or away_team_id != expected_away:
        raise PrequoteSnapshotError("home/away team ids do not match the identity-only list_games row")
    if home_team_id == away_team_id:
        raise PrequoteSnapshotError("home and away team ids must be different")
    target_game_id = _text(expected_target_game_id, "expected_target_game_id")
    target_home_team_id = _text(expected_target_home_team_id, "expected_target_home_team_id")
    target_away_team_id = _text(expected_target_away_team_id, "expected_target_away_team_id")
    if target_home_team_id == target_away_team_id:
        raise PrequoteSnapshotError("target home and away team ids must be different")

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
    provider_card_diagnostics: dict[str, dict[str, int | None]] = {}
    for role, team_id in (("home", home_team_id), ("away", away_team_id)):
        row = rows_by_id[team_id]
        values: dict[str, int | None] = {}
        for field in _REQUIRED_TEAM_STATS:
            if field not in row:
                raise PrequoteSnapshotError(f"team_stats.{field} is missing for {role}")
            values[field] = _count_or_none(row[field], f"team_stats.{field} for {role}")
            if values[field] is None:
                raise PrequoteSnapshotError(f"team_stats.{field} is null/unverified for {role}")
        # Preserve provider card totals only in a diagnostic-only projection.
        # They remain excluded from model-facing team_stats until second-yellow
        # semantics are proven equivalent to the original Serie A HY/AY/HR/AR
        # source convention. The frozen V2 imputer still receives None.
        card_diagnostics: dict[str, int | None] = {}
        for field in _UNVERIFIED_CARD_STATS:
            card_diagnostics[field] = _count_or_none(
                row.get(field),
                f"team_stats.{field} for {role}",
            )
            values[field] = None
        provider_card_diagnostics[role] = card_diagnostics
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
    card_diagnostics_complete = all(
        provider_card_diagnostics[role][field] is not None
        for role in ("home", "away")
        for field in _UNVERIFIED_CARD_STATS
    )

    provider_card_event_diagnostics = _opaque_card_event_diagnostics(
        payload.get("key_events"),
        home_team_id=home_team_id,
        away_team_id=away_team_id,
    )

    return {
        "provider_card_event_diagnostics": provider_card_event_diagnostics,
        "provider_card_diagnostics": {
            "status": (
                "COMPLETE_NOT_MAPPED"
                if card_diagnostics_complete
                else "PARTIAL_OR_MISSING_NOT_MAPPED"
            ),
            "semantics_equivalent_to_football_data": False,
            "feature_input_used": False,
            "team_stats": provider_card_diagnostics,
        },
        "source_receipt": {
            "provider": "StrikerAPI",
            "request_league": request_league_value,
            "game_id": game_id,
            "target_game_id": target_game_id,
            "target_home_team_id": target_home_team_id,
            "target_away_team_id": target_away_team_id,
            "raw_response_sha256": actual_hash,
            "provider_updated_at_utc": provider_updated_at.isoformat(),
            "captured_at_utc": captured_at.isoformat(),
            "quote_time_utc": quote_time.isoformat(),
            "target_kickoff_utc": target_kickoff.isoformat(),
            "target_quote_is_pre_match": True,
            "source_before_quote": True,
            "provider_updated_before_capture": True,
            "excluded_provider_fields": list(_EXCLUDED_PROVIDER_FIELDS),
            "unverified_card_fields_ignored": list(_UNVERIFIED_CARD_STATS),
            "card_fields_used": False,
            "v2_feature_compatibility": {
                "eligible_for_frozen_19_feature_builder": False,
                "status": "BLOCKED_UNVERIFIED_CARD_SEMANTICS",
                "blocked_feature_names": [
                    "diff_yellow_5",
                    "diff_yellow_10",
                    "diff_red_5",
                    "diff_red_10",
                ],
                "reason": (
                    "The provider contract does not define second-yellow counting semantics; "
                    "cross-source HY/AY/HR/AR parity has not been demonstrated."
                ),
            },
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
            "home_team_name": home_team_name,
            "away_team_name": away_team_name,
        },
        "team_stats": normalized_stats,
    }
_BATCH_EXPECTED_FIELDS = frozenset({
    "expected_season",
    "expected_match_date",
    "expected_stage",
    "expected_competition",
    "expected_home_team_id",
    "expected_away_team_id",
    "expected_target_game_id",
    "expected_target_home_team_id",
    "expected_target_away_team_id",
    "quote_time_utc",
    "target_kickoff_utc",
})


def validate_strikerapi_prequote_batch(
    raw_response: bytes,
    *,
    expected_sha256: str,
    captured_at_utc: datetime | str,
    request_game_ids: list[str | int] | tuple[str | int, ...],
    request_league: str,
    expected_games: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    """Validate a grouped get_game response without losing batch-level provenance.

    The exact transport bytes are hashed once. Each data.games[] object is
    then canonicalized solely to bind its sanitized per-match projection to the
    already-verified parent batch hash. The item digest is explicitly not
    represented as a raw transport-response digest.
    """
    if not isinstance(raw_response, (bytes, bytearray)) or not raw_response:
        raise PrequoteSnapshotError("raw_response must be non-empty bytes")
    raw_bytes = bytes(raw_response)

    expected_hash = _text(expected_sha256, "expected_sha256").lower()
    if re.fullmatch(r"[0-9a-f]{64}", expected_hash) is None:
        raise PrequoteSnapshotError("expected_sha256 must be a 64-character hexadecimal SHA-256")
    actual_hash = hashlib.sha256(raw_bytes).hexdigest()
    if actual_hash != expected_hash:
        raise PrequoteSnapshotError("raw batch response SHA-256 does not match the recorded digest")

    if isinstance(request_game_ids, (str, bytes)) or not isinstance(request_game_ids, (list, tuple)):
        raise PrequoteSnapshotError("request_game_ids must be a list or tuple of 1 to 10 ids")
    if not 1 <= len(request_game_ids) <= 10:
        raise PrequoteSnapshotError("get_game batch must request between 1 and 10 game ids")

    requested_ids = [_text(value, "request_game_ids item") for value in request_game_ids]
    if len(set(requested_ids)) != len(requested_ids):
        raise PrequoteSnapshotError("request_game_ids contains duplicate ids")

    league = _text(request_league, "request_league").casefold()
    if league != "seriea":
        raise PrequoteSnapshotError("get_game batch request league must be explicitly set to seriea")

    expected_input = _mapping(expected_games, "expected_games")
    expected_by_id: dict[str, Mapping[str, Any]] = {}
    for raw_id, raw_metadata in expected_input.items():
        game_id = _text(raw_id, "expected_games key")
        if game_id in expected_by_id:
            raise PrequoteSnapshotError("expected_games contains duplicate normalized ids")
        metadata = _mapping(raw_metadata, f"expected_games[{game_id}]")
        if set(metadata) != _BATCH_EXPECTED_FIELDS:
            raise PrequoteSnapshotError(
                f"expected_games[{game_id}] must contain exactly the required identity and quote fields"
            )
        expected_by_id[game_id] = metadata
    if set(expected_by_id) != set(requested_ids):
        raise PrequoteSnapshotError("expected_games ids must exactly match request_game_ids")

    captured_at = _aware_utc(captured_at_utc, "captured_at_utc")
    try:
        root = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PrequoteSnapshotError("raw batch response must be valid UTF-8 JSON") from exc
    root = _mapping(root, "response")
    payload = _mapping(root.get("data", root), "response.data")

    raw_games = payload.get("games")
    if not isinstance(raw_games, list) or not raw_games:
        raise PrequoteSnapshotError("batch response data.games must be a non-empty array")

    if "not_found" in payload:
        not_found = payload["not_found"]
        if not isinstance(not_found, list):
            raise PrequoteSnapshotError("batch response data.not_found must be an array")
        if not_found:
            raise PrequoteSnapshotError("batch response contains not_found game ids")

    if "game_count" in payload:
        reported_count = _count_or_none(payload["game_count"], "response.data.game_count")
        if reported_count is None or reported_count != len(raw_games):
            raise PrequoteSnapshotError("response game_count does not match data.games length")
    else:
        reported_count = None

    requested_set = set(requested_ids)
    returned_by_id: dict[str, Mapping[str, Any]] = {}
    returned_order: list[str] = []
    for index, raw_item in enumerate(raw_games):
        item = _mapping(raw_item, f"response.data.games[{index}]")
        item_game = _mapping(item.get("game"), f"response.data.games[{index}].game")
        game_id = _text(item_game.get("game_id"), f"response.data.games[{index}].game.game_id")
        if game_id not in requested_set:
            raise PrequoteSnapshotError("batch response contains an unexpected game id")
        if game_id in returned_by_id:
            raise PrequoteSnapshotError("batch response contains a duplicate game id")
        returned_by_id[game_id] = item
        returned_order.append(game_id)

    if set(returned_by_id) != requested_set:
        raise PrequoteSnapshotError("batch response is missing one or more requested game ids")

    matches: dict[str, dict[str, Any]] = {}
    for game_id in requested_ids:
        metadata = expected_by_id[game_id]
        item = returned_by_id[game_id]
        try:
            item_bytes = json.dumps(
                item,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            ).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise PrequoteSnapshotError("batch game item is not canonicalizable JSON") from exc
        item_hash = hashlib.sha256(item_bytes).hexdigest()

        validated = validate_strikerapi_prequote_snapshot(
            item_bytes,
            expected_sha256=item_hash,
            captured_at_utc=captured_at,
            quote_time_utc=metadata["quote_time_utc"],
            target_kickoff_utc=metadata["target_kickoff_utc"],
            expected_game_id=game_id,
            expected_season=metadata["expected_season"],
            expected_match_date=metadata["expected_match_date"],
            expected_stage=metadata["expected_stage"],
            expected_competition=metadata["expected_competition"],
            request_league=league,
            expected_home_team_id=metadata["expected_home_team_id"],
            expected_away_team_id=metadata["expected_away_team_id"],
            expected_target_game_id=metadata["expected_target_game_id"],
            expected_target_home_team_id=metadata["expected_target_home_team_id"],
            expected_target_away_team_id=metadata["expected_target_away_team_id"],
        )
        receipt = validated["source_receipt"]
        receipt["raw_response_sha256"] = actual_hash
        receipt["source_batch_sha256"] = actual_hash
        receipt["source_item_canonical_sha256"] = item_hash
        receipt["source_item_sha256_scope"] = "canonical-json-of-response.data.games-item"
        receipt["batch_request_game_ids"] = list(requested_ids)
        matches[game_id] = validated

    return {
        "batch_receipt": {
            "provider": "StrikerAPI",
            "endpoint": "get_game",
            "request_league": league,
            "request_game_ids": list(requested_ids),
            "returned_game_ids": list(returned_order),
            "response_game_count": len(returned_by_id),
            "reported_game_count": reported_count,
            "not_found_count": 0,
            "raw_response_sha256": actual_hash,
            "raw_response_sha256_scope": "complete-get_game-batch-transport-bytes",
            "captured_at_utc": captured_at.isoformat(),
            "source_before_all_quotes": all(
                item["source_receipt"]["source_before_quote"] for item in matches.values()
            ),
            "all_target_quotes_pre_kickoff": all(
                item["source_receipt"]["target_quote_is_pre_match"] for item in matches.values()
            ),
            "all_provider_updates_pre_capture": all(
                item["source_receipt"]["provider_updated_before_capture"] for item in matches.values()
            ),
            "all_matches_v2_feature_eligible": all(
                item["source_receipt"]["v2_feature_compatibility"]["eligible_for_frozen_19_feature_builder"] is True
                for item in matches.values()
            ),
        },
        "matches": matches,
    }
def validate_strikerapi_prequote_batch_exchange(
    raw_request_body: bytes,
    raw_response: bytes,
    *,
    expected_request_sha256: str,
    expected_response_sha256: str,
    request_method: str,
    request_path: str,
    request_started_at_utc: datetime | str,
    response_received_at_utc: datetime | str,
    expected_games: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    """Validate the exact documented POST request envelope and its grouped response.

    This is still an offline validator: method/path/timestamps are supplied by
    the caller and must later be bound to the actual HTTP client exchange and
    immutable private artifact metadata.
    """
    if not isinstance(raw_request_body, (bytes, bytearray)) or not raw_request_body:
        raise PrequoteSnapshotError("raw_request_body must be non-empty bytes")
    request_bytes = bytes(raw_request_body)
    expected_request_hash = _text(expected_request_sha256, "expected_request_sha256").lower()
    if re.fullmatch(r"[0-9a-f]{64}", expected_request_hash) is None:
        raise PrequoteSnapshotError("expected_request_sha256 must be a 64-character hexadecimal SHA-256")
    actual_request_hash = hashlib.sha256(request_bytes).hexdigest()
    if actual_request_hash != expected_request_hash:
        raise PrequoteSnapshotError("raw request body SHA-256 does not match the recorded digest")

    method = _text(request_method, "request_method").upper()
    if method != "POST":
        raise PrequoteSnapshotError("get_game request method must be POST")
    path = _text(request_path, "request_path")
    if path != "/v1/get_game":
        raise PrequoteSnapshotError("get_game request path must be exactly /v1/get_game")

    try:
        request_payload = json.loads(request_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PrequoteSnapshotError("raw request body must be valid UTF-8 JSON") from exc
    request_payload = _mapping(request_payload, "request_body")
    if set(request_payload) != {"game_ids", "league"}:
        raise PrequoteSnapshotError("get_game batch request body must contain exactly game_ids and league")
    raw_ids = request_payload["game_ids"]
    if not isinstance(raw_ids, list) or not 1 <= len(raw_ids) <= 10:
        raise PrequoteSnapshotError("request body game_ids must be an array of 1 to 10 ids")
    if any(not isinstance(value, str) or not value.strip() for value in raw_ids):
        raise PrequoteSnapshotError("request body game_ids must contain non-empty strings")
    if len(set(raw_ids)) != len(raw_ids):
        raise PrequoteSnapshotError("request body game_ids contains duplicate ids")
    raw_league = request_payload["league"]
    if raw_league != "seriea":
        raise PrequoteSnapshotError("request body must explicitly set league to seriea")

    request_started = _aware_utc(request_started_at_utc, "request_started_at_utc")
    response_received = _aware_utc(response_received_at_utc, "response_received_at_utc")
    if request_started > response_received:
        raise PrequoteSnapshotError("request_started_at_utc must not be after response_received_at_utc")

    result = validate_strikerapi_prequote_batch(
        raw_response,
        expected_sha256=expected_response_sha256,
        captured_at_utc=response_received,
        request_game_ids=raw_ids,
        request_league=raw_league,
        expected_games=expected_games,
    )
    batch_receipt = result["batch_receipt"]
    batch_receipt.update({
        "request_method": method,
        "request_path": path,
        "request_body_sha256": actual_request_hash,
        "request_body_sha256_scope": "exact-post-json-request-body-bytes",
        "request_started_at_utc": request_started.isoformat(),
        "response_received_at_utc": response_received.isoformat(),
        "capture_time_source": "response_received_at_utc",
    })
    for match in result["matches"].values():
        receipt = match["source_receipt"]
        receipt["request_method"] = method
        receipt["request_path"] = path
        receipt["request_body_sha256"] = actual_request_hash
        receipt["request_started_at_utc"] = request_started.isoformat()
        receipt["response_received_at_utc"] = response_received.isoformat()
    return result
