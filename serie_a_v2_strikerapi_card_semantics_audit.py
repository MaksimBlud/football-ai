"""Offline diagnostic-only card-source audit for original Serie A V2.

The audit verifies local request/response SHA receipts and chronology, then
compares candidate event counts with StrikerAPI team totals. It never reads
scores/results/odds, never emits HY/AY/HR/AR, and never enables the frozen
19-feature card inputs. No network, API key, filesystem, database or model use.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timezone
from typing import Any

SERIE_A_LEAGUE = "seriea"
SERIE_A_STAGE = "Regular Season"
SERIE_A_COMPETITION = "Italian Serie A"
MAX_CARD_EVENTS = 300
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class CardSemanticsAuditError(ValueError):
    """Raised when a local card-audit bundle cannot be verified safely."""


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise CardSemanticsAuditError(f"{label} must be an object")
    return value


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise CardSemanticsAuditError(f"{label} must be a non-empty string or integer")
    result = str(value).strip()
    if not result:
        raise CardSemanticsAuditError(f"{label} must be a non-empty string or integer")
    return result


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
            raise CardSemanticsAuditError(f"{label} must be ISO-8601") from exc
    else:
        raise CardSemanticsAuditError(f"{label} must be ISO-8601")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise CardSemanticsAuditError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _date(value: Any, label: str) -> date:
    if not isinstance(value, str):
        raise CardSemanticsAuditError(f"{label} must be canonical YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise CardSemanticsAuditError(f"{label} must be canonical YYYY-MM-DD") from exc
    if parsed.isoformat() != value:
        raise CardSemanticsAuditError(f"{label} must be canonical YYYY-MM-DD")
    return parsed


def _count(value: Any, label: str) -> int:
    if isinstance(value, bool):
        raise CardSemanticsAuditError(f"{label} must be a non-negative integer")
    if isinstance(value, int):
        result = value
    elif isinstance(value, float) and value.is_integer():
        result = int(value)
    else:
        raise CardSemanticsAuditError(f"{label} must be a non-negative integer")
    if result < 0:
        raise CardSemanticsAuditError(f"{label} must be a non-negative integer")
    return result


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CardSemanticsAuditError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise CardSemanticsAuditError(f"non-standard JSON constant is forbidden: {value}")


def _json(raw: bytes, label: str) -> Mapping[str, Any]:
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        raise CardSemanticsAuditError(f"{label} must be non-empty bytes")
    try:
        parsed = json.loads(
            bytes(raw).decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_json_constant,
        )
    except CardSemanticsAuditError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CardSemanticsAuditError(f"{label} must be valid UTF-8 JSON") from exc
    return _mapping(parsed, label)


def _payload(root: Mapping[str, Any], label: str) -> Mapping[str, Any]:
    if "data" not in root:
        return root
    if set(root) != {"data"}:
        raise CardSemanticsAuditError(f"{label} envelope must contain only data")
    return _mapping(root.get("data"), f"{label}.data")


def _verified_sha(raw: bytes, expected: str, label: str) -> str:
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        raise CardSemanticsAuditError(f"{label} bytes must be non-empty")
    digest = _text(expected, f"{label} expected SHA-256").lower()
    if _SHA256.fullmatch(digest) is None:
        raise CardSemanticsAuditError(f"{label} expected SHA-256 must be 64 hex characters")
    actual = hashlib.sha256(bytes(raw)).hexdigest()
    if actual != digest:
        raise CardSemanticsAuditError(f"{label} SHA-256 mismatch")
    return actual


def _verify_request(raw: bytes, expected_sha: str, expected: Mapping[str, Any], label: str) -> str:
    digest = _verified_sha(raw, expected_sha, f"{label} request")
    request = _json(raw, f"{label} request")
    if dict(request) != dict(expected):
        raise CardSemanticsAuditError(f"{label} request does not match the exact audit contract")
    return digest


def _extract_game_record(
    payload: Mapping[str, Any],
    *,
    expected_game_id: str,
    expected_season: str,
    expected_match_date: str,
    expected_home_team_id: str,
    expected_away_team_id: str,
) -> dict[str, Any]:
    # Deliberately read only fixture identity/time/status and two card totals.
    # Do not access scores/results, odds, players, key_events or attendance.
    game = _mapping(payload.get("game"), "get_game.game")
    game_id = _text(game.get("game_id"), "game.game_id")
    if game_id != expected_game_id:
        raise CardSemanticsAuditError("get_game game_id differs from the identity-only source row")
    season = _text(game.get("season"), "game.season")
    if season != expected_season:
        raise CardSemanticsAuditError("get_game season differs from the identity-only source row")
    match_date_text = _text(game.get("date"), "game.date")
    match_date = _date(match_date_text, "game.date")
    if match_date_text != expected_match_date:
        raise CardSemanticsAuditError("get_game date differs from the identity-only source row")
    status = _text(game.get("status"), "game.status").casefold()
    if status != "final":
        raise CardSemanticsAuditError("only completed historical source matches are eligible")
    stage = _text(game.get("stage"), "game.stage")
    if stage.casefold() != SERIE_A_STAGE.casefold():
        raise CardSemanticsAuditError("get_game stage is not Serie A Regular Season")
    competition = _text(game.get("competition"), "game.competition")
    if competition.casefold() != SERIE_A_COMPETITION.casefold():
        raise CardSemanticsAuditError("get_game competition is not Italian Serie A")
    starts_at = _utc(game.get("starts_at"), "game.starts_at")
    provider_updated = _utc(game.get("updated_at"), "game.updated_at")

    home = _mapping(game.get("home"), "game.home")
    away = _mapping(game.get("away"), "game.away")
    home_id = _text(home.get("team_id"), "game.home.team_id")
    away_id = _text(away.get("team_id"), "game.away.team_id")
    if home_id != expected_home_team_id or away_id != expected_away_team_id:
        raise CardSemanticsAuditError("get_game home/away IDs differ from the identity-only source row")
    if home_id == away_id:
        raise CardSemanticsAuditError("historical source match has identical home and away team IDs")

    rows = payload.get("team_stats")
    if not isinstance(rows, Sequence) or isinstance(rows, (str, bytes, bytearray)) or len(rows) != 2:
        raise CardSemanticsAuditError("get_game team_stats must contain exactly two rows")
    by_id: dict[str, int] = {}
    for index, raw_row in enumerate(rows):
        row = _mapping(raw_row, f"team_stats[{index}]")
        team_id = _text(row.get("team_id"), f"team_stats[{index}].team_id")
        if team_id in by_id:
            raise CardSemanticsAuditError("get_game team_stats contains a duplicate team ID")
        if team_id not in {home_id, away_id}:
            raise CardSemanticsAuditError("get_game team_stats contains an unexpected team ID")
        is_home = row.get("home")
        if type(is_home) is not bool or is_home != (team_id == home_id):
            raise CardSemanticsAuditError("get_game team_stats home flag does not match team identity")
        # The public response-field list documents yellow_cards, not red_cards.
        # Never depend on the example-only red_cards field for this audit.
        by_id[team_id] = _count(
            row.get("yellow_cards"), f"team_stats[{index}].yellow_cards"
        )
    if set(by_id) != {home_id, away_id}:
        raise CardSemanticsAuditError("get_game team_stats does not contain both expected teams")

    return {
        "game_id": game_id,
        "season": season,
        "match_date": match_date,
        "starts_at": starts_at,
        "provider_updated_at": provider_updated,
        "home_team_id": home_id,
        "away_team_id": away_id,
        "provider_yellow_cards": {"home": by_id[home_id], "away": by_id[away_id]},
    }


def _extract_event_counts(payload: Mapping[str, Any], *, home_id: str, away_id: str) -> dict[str, Any]:
    events = payload.get("events")
    if not isinstance(events, Sequence) or isinstance(events, (str, bytes, bytearray)):
        raise CardSemanticsAuditError("get_events events must be an array")
    if len(events) > MAX_CARD_EVENTS:
        raise CardSemanticsAuditError("get_events page exceeds the explicit 300-event audit limit")
    count = payload.get("count")
    if type(count) is not int or count != len(events):
        raise CardSemanticsAuditError("get_events count must equal the complete page length")
    if "next_offset" not in payload or payload.get("next_offset") is not None:
        raise CardSemanticsAuditError("get_events response must prove a complete single page")

    yellow = {home_id: 0, away_id: 0}
    unknown: set[str] = set()
    unknown_yellow = False
    unknown_red = False
    seen_seq: set[int] = set()
    for index, raw_event in enumerate(events):
        event = _mapping(raw_event, f"events[{index}]")
        seq = _count(event.get("seq"), f"events[{index}].seq")
        if seq in seen_seq:
            raise CardSemanticsAuditError("get_events contains duplicate event sequence numbers")
        seen_seq.add(seq)
        event_type = _text(event.get("type"), f"events[{index}].type").casefold()
        normalized = re.sub(r"[-_\s]+", "-", event_type).strip("-")
        team_id = _text(event.get("team_id"), f"events[{index}].team_id")
        if team_id not in {home_id, away_id}:
            raise CardSemanticsAuditError("get_events card event belongs to an unexpected team")
        if normalized == "yellow-card":
            yellow[team_id] += 1
        elif any(token in normalized for token in ("card", "yellow", "red")):
            unknown.add(event_type)
            if "yellow" in normalized:
                unknown_yellow = True
            if "red" in normalized or "second" in normalized:
                unknown_red = True
        else:
            raise CardSemanticsAuditError("kind=cards response contains an unrecognized non-card event")
    return {
        "yellow_card_event_counts": {"home": yellow[home_id], "away": yellow[away_id]},
        "unknown_card_event_types": sorted(unknown),
        "unknown_yellow_event_type_present": unknown_yellow,
        "unknown_red_event_type_present": unknown_red,
    }


def _extract_event_dataset_status(payload: Mapping[str, Any]) -> dict[str, Any]:
    as_of = _utc(payload.get("as_of"), "get_data_status.as_of")
    datasets = payload.get("datasets")
    if not isinstance(datasets, Sequence) or isinstance(datasets, (str, bytes, bytearray)):
        raise CardSemanticsAuditError("get_data_status datasets must be an array")
    event_rows = [
        _mapping(row, f"datasets[{index}]")
        for index, row in enumerate(datasets)
        if isinstance(row, Mapping) and row.get("dataset") == "events"
    ]
    if len(event_rows) != 1:
        raise CardSemanticsAuditError("get_data_status must return exactly one events dataset row")
    row = event_rows[0]
    status = _text(row.get("status"), "events dataset status").casefold()
    if status != "fresh":
        raise CardSemanticsAuditError("events dataset must be marked fresh at capture time")
    last_updated = _utc(row.get("last_updated"), "events dataset last_updated")
    cadence = _text(row.get("cadence"), "events dataset cadence")
    return {"as_of": as_of, "last_updated": last_updated, "status": status, "cadence": cadence}


def audit_strikerapi_card_semantics(
    *,
    get_game_request_bytes: bytes,
    get_game_request_sha256: str,
    get_game_response_bytes: bytes,
    get_game_response_sha256: str,
    get_game_captured_at_utc: datetime | str,
    get_events_request_bytes: bytes,
    get_events_request_sha256: str,
    get_events_response_bytes: bytes,
    get_events_response_sha256: str,
    get_events_captured_at_utc: datetime | str,
    get_data_status_request_bytes: bytes,
    get_data_status_request_sha256: str,
    get_data_status_response_bytes: bytes,
    get_data_status_response_sha256: str,
    get_data_status_captured_at_utc: datetime | str,
    quote_time_utc: datetime | str,
    target_kickoff_utc: datetime | str,
    target_game_id: str | int,
    expected_game_id: str | int,
    expected_season: str | int,
    expected_match_date: str,
    expected_home_team_id: str | int,
    expected_away_team_id: str | int,
) -> dict[str, Any]:
    """Audit local historical card snapshots without changing frozen V2 inputs.

    get_data_status proves only dataset-level freshness. It does not expose a
    per-match event update timestamp, so full event source-before-quote proof
    remains false even when the global events dataset was fresh before capture.
    """
    game_id = _text(expected_game_id, "expected_game_id")
    season = _text(expected_season, "expected_season")
    source_date = _date(expected_match_date, "expected_match_date").isoformat()
    home_id = _text(expected_home_team_id, "expected_home_team_id")
    away_id = _text(expected_away_team_id, "expected_away_team_id")
    target_id = _text(target_game_id, "target_game_id")
    if home_id == away_id:
        raise CardSemanticsAuditError("expected historical home and away IDs must differ")
    if target_id == game_id:
        raise CardSemanticsAuditError("historical source game cannot be the target fixture")

    request_shas = {
        "get_game_request": _verify_request(
            get_game_request_bytes, get_game_request_sha256,
            {"game_id": game_id, "league": SERIE_A_LEAGUE}, "get_game",
        ),
        "get_events_request": _verify_request(
            get_events_request_bytes, get_events_request_sha256,
            {"game_id": game_id, "kind": "cards", "league": SERIE_A_LEAGUE,
             "limit": MAX_CARD_EVENTS, "offset": 0}, "get_events",
        ),
        "get_data_status_request": _verify_request(
            get_data_status_request_bytes, get_data_status_request_sha256,
            {"dataset": "events", "league": SERIE_A_LEAGUE}, "get_data_status",
        ),
    }
    response_shas = {
        "get_game_response": _verified_sha(
            get_game_response_bytes, get_game_response_sha256, "get_game response",
        ),
        "get_events_response": _verified_sha(
            get_events_response_bytes, get_events_response_sha256, "get_events response",
        ),
        "get_data_status_response": _verified_sha(
            get_data_status_response_bytes, get_data_status_response_sha256,
            "get_data_status response",
        ),
    }

    game_capture = _utc(get_game_captured_at_utc, "get_game_captured_at_utc")
    events_capture = _utc(get_events_captured_at_utc, "get_events_captured_at_utc")
    status_capture = _utc(get_data_status_captured_at_utc, "get_data_status_captured_at_utc")
    quote = _utc(quote_time_utc, "quote_time_utc")
    kickoff = _utc(target_kickoff_utc, "target_kickoff_utc")
    if not quote < kickoff:
        raise CardSemanticsAuditError("target quote must be strictly before target kickoff")
    if not (game_capture < quote and status_capture <= events_capture < quote):
        raise CardSemanticsAuditError("all historical source captures must precede the target quote")
    if not (game_capture < kickoff and events_capture < kickoff and status_capture < kickoff):
        raise CardSemanticsAuditError("all historical source captures must precede target kickoff")

    game_payload = _payload(_json(get_game_response_bytes, "get_game response"), "get_game")
    game = _extract_game_record(
        game_payload,
        expected_game_id=game_id,
        expected_season=season,
        expected_match_date=source_date,
        expected_home_team_id=home_id,
        expected_away_team_id=away_id,
    )
    if game["match_date"] >= quote.date():
        raise CardSemanticsAuditError("same-day or future historical match is excluded by the date-only V2 contract")
    if game["starts_at"] >= quote:
        raise CardSemanticsAuditError("historical match kickoff must precede the target quote")
    if game["provider_updated_at"] > game_capture:
        raise CardSemanticsAuditError("provider game.updated_at is later than the local get_game capture")

    status_payload = _payload(
        _json(get_data_status_response_bytes, "get_data_status response"),
        "get_data_status",
    )
    dataset_status = _extract_event_dataset_status(status_payload)
    if dataset_status["as_of"] > status_capture:
        raise CardSemanticsAuditError("get_data_status server as_of is later than its local capture")
    if dataset_status["last_updated"] > dataset_status["as_of"]:
        raise CardSemanticsAuditError("events dataset last_updated is later than get_data_status as_of")
    if dataset_status["last_updated"] > events_capture:
        raise CardSemanticsAuditError("events dataset was updated after the local get_events capture")

    events_payload = _payload(_json(get_events_response_bytes, "get_events response"), "get_events")
    event_audit = _extract_event_counts(events_payload, home_id=home_id, away_id=away_id)
    provider_yellow_cards = game["provider_yellow_cards"]
    yellow_comparable = not event_audit["unknown_yellow_event_type_present"]
    yellow_comparison = None
    if yellow_comparable:
        yellow_comparison = {
            "home_matches": (
                provider_yellow_cards["home"]
                == event_audit["yellow_card_event_counts"]["home"]
            ),
            "away_matches": (
                provider_yellow_cards["away"]
                == event_audit["yellow_card_event_counts"]["away"]
            ),
        }

    return {
        "schema_version": "MARKET_ANCHOR_V2_STRIKERAPI_CARD_SEMANTICS_AUDIT_V1",
        "source_game_id": game_id,
        "target_game_id": target_id,
        "source_season": season,
        "source_match_date": source_date,
        "quote_time_utc": quote.isoformat(),
        "target_kickoff_utc": kickoff.isoformat(),
        "provider_updated_at_utc": game["provider_updated_at"].isoformat(),
        "get_game_captured_at_utc": game_capture.isoformat(),
        "events_dataset_last_updated_utc": dataset_status["last_updated"].isoformat(),
        "get_data_status_as_of_utc": dataset_status["as_of"].isoformat(),
        "get_data_status_captured_at_utc": status_capture.isoformat(),
        "get_events_captured_at_utc": events_capture.isoformat(),
        "events_dataset_status": dataset_status["status"],
        "events_dataset_cadence": dataset_status["cadence"],
        "request_sha256": request_shas,
        "response_sha256": response_shas,
        "provider_team_yellow_card_totals": provider_yellow_cards,
        "yellow_card_event_counts_candidate": event_audit["yellow_card_event_counts"],
        "yellow_count_comparable": yellow_comparable,
        "yellow_count_match_diagnostic": yellow_comparison,
        "unknown_card_event_types": event_audit["unknown_card_event_types"],
        "red_count_comparable": False,
        "red_count_match_diagnostic": None,
        "second_yellow_semantics": "UNVERIFIED",
        "event_type_taxonomy": "PUBLIC_DOCS_EXPOSE_TYPE_AS_STRING_WITHOUT_ENUM",
        "football_data_serie_a_card_semantics": "YELLOW_PLUS_RED_FOR_SECOND_YELLOW_DISMISSAL",
        "get_game_source_before_quote_verified": True,
        "event_dataset_freshness_before_quote_verified": True,
        "source_before_quote_verified": False,
        "source_before_quote_blocker": "get_data_status is dataset-level; per-match get_events update time is not exposed",
        "target_quote_is_pre_match": True,
        "source_parity_status": "UNVERIFIED",
        "v2_card_fields_written": False,
        "eligible_for_v2_card_features": False,
        "eligible_for_frozen_19_feature_cohort": False,
        "target_outcomes_interpreted": False,
        "target_market_data_read": False,
        "model_inference": False,
        "api_calls_made": 0,
        "credits_spent": 0,
        "supabase_writes": 0,
        "production_artifact_changes": 0,
        "no_bet": True,
    }


def audit_get_changes_since_correction_metadata(
    request_bytes: bytes,
    request_sha256: str,
    response_bytes: bytes,
    response_sha256: str,
) -> dict[str, Any]:
    """Summarize correction-only feed metadata without treating it as card evidence.

    The current public get_changes_since schema leaves events[].detail opaque.
    This helper deliberately never inspects summary/detail values: a correction
    may concern a score, status, or a counted team/player statistic. The feed
    is therefore a correction signal only, not a per-field first-seen source
    archive or proof of the original HY/AY/HR/AR semantics.
    """
    request_digest = _verified_sha(
        request_bytes, request_sha256, "get_changes_since request"
    )
    request = _json(request_bytes, "get_changes_since request")
    expected_request = {
        "scope": "league",
        "league": SERIE_A_LEAGUE,
        "types": ["correction"],
        "since_hours": 24,
        "limit": 200,
    }
    if dict(request) != expected_request:
        raise CardSemanticsAuditError(
            "get_changes_since request does not match the exact correction-only Serie A audit contract"
        )

    response_digest = _verified_sha(
        response_bytes, response_sha256, "get_changes_since response"
    )
    payload = _payload(
        _json(response_bytes, "get_changes_since response"),
        "get_changes_since",
    )
    if _text(payload.get("scope"), "get_changes_since.scope") != "league":
        raise CardSemanticsAuditError("get_changes_since response is not league-scoped")
    since = _utc(payload.get("since"), "get_changes_since.since")
    as_of = _utc(payload.get("as_of"), "get_changes_since.as_of")
    if as_of < since:
        raise CardSemanticsAuditError("get_changes_since as_of precedes since")
    events = payload.get("events")
    if not isinstance(events, list):
        raise CardSemanticsAuditError("get_changes_since events must be an array")
    count = _count(payload.get("count"), "get_changes_since.count")
    if count != len(events):
        raise CardSemanticsAuditError("get_changes_since count must equal returned events")
    if payload.get("truncated") is not False:
        raise CardSemanticsAuditError(
            "get_changes_since correction page must be complete and not truncated"
        )

    event_ids: set[str] = set()
    game_ids: set[str] = set()
    team_scoped_corrections = 0
    for index, item in enumerate(events):
        event = _mapping(item, f"get_changes_since.events[{index}]")
        if _text(event.get("type"), "correction event type") != "correction":
            raise CardSemanticsAuditError(
                "get_changes_since correction-only response contains a non-correction event"
            )
        event_id = _text(event.get("id"), "correction event id")
        if event_id in event_ids:
            raise CardSemanticsAuditError("get_changes_since contains a duplicate correction event id")
        event_ids.add(event_id)
        _utc(event.get("at"), "correction event at")
        entity = _mapping(event.get("entity"), "correction event entity")
        if _text(entity.get("league"), "correction event league") != SERIE_A_LEAGUE:
            raise CardSemanticsAuditError("get_changes_since correction event is not Serie A")
        game_ids.add(_text(entity.get("game_id"), "correction event game_id"))
        team = entity.get("team")
        if team is not None:
            _text(team, "correction event team")
            team_scoped_corrections += 1
        # Do not access event["summary"] or event["detail"]. The OpenAPI
        # describes detail as an arbitrary object and does not define the
        # corrected team-stat field/value schema.

    return {
        "schema_version": "MARKET_ANCHOR_V2_STRIKERAPI_CORRECTION_SIGNAL_AUDIT_V1",
        "request_sha256": request_digest,
        "response_sha256": response_digest,
        "scope": "league",
        "league": SERIE_A_LEAGUE,
        "since_utc": since.isoformat(),
        "as_of_utc": as_of.isoformat(),
        "correction_event_count": len(events),
        "team_scoped_correction_event_count": team_scoped_corrections,
        "unique_game_count": len(game_ids),
        "correction_detail_interpreted": False,
        "correction_detail_schema_documented": False,
        "per_field_first_seen_verified": False,
        "source_before_quote_verified": False,
        "source_parity_status": "UNVERIFIED",
        "eligible_for_v2_card_features": False,
        "eligible_for_frozen_19_feature_cohort": False,
        "target_outcomes_read": False,
        "model_inference": False,
        "api_calls_made": 0,
        "credits_spent": 0,
        "no_bet": True,
    }
