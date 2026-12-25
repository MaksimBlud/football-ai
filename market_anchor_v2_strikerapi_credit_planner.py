"""Offline credit planner for the frozen MARKET_ANCHOR_1X2_V2 source audit.

No provider, GitHub, Supabase, odds, result, or model calls are made here.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from math import ceil
import hashlib
from pathlib import Path
from typing import Any, Iterable, Mapping

FROZEN_CANDIDATE_SHA256 = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA = "401b3a0893371bfa4a488ec92a4a54af2678c8f7"
FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA = "06393c494e454149e679b2a0826c194de94ed3f5"
FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA = "305472ca129459bda69a55a1c1c9501b3aea7b51"
FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA = "2bf99d6f80552021affff3a16c74019e3e78f633"
FEATURE_COUNT = 19
OVERALL_LAST_N = 10
VENUE_LAST_N = 5
LIST_GAMES_DEFAULT_PAGE_SIZE = 50
LIST_GAMES_MAX_PAGE_SIZE = 200
# The planner assumes the future caller explicitly requests the documented maximum.
LIST_GAMES_PAGE_SIZE = LIST_GAMES_MAX_PAGE_SIZE
LIST_GAMES_CREDITS = 2
GET_GAME_CREDITS = 5
GET_GAME_REVISIONS_CREDITS = 2
GET_DATA_STATUS_CREDITS = 1
FREE_MONTHLY_CREDITS = 500

_HISTORY_KEYS = {"match_id", "match_date", "home_team", "away_team", "league", "status"}
_TARGET_KEYS = {
    "event_id", "home_team", "away_team", "league", "target_match_date",
    "quote_snapshot_utc", "kickoff_utc",
}


def verify_frozen_v2_source_blobs(root: Path | None = None) -> dict[str, str]:
    """Verify the original feature builder, as-of manifest and alias config blobs."""
    base = root or Path(__file__).resolve().parent
    sources = (
        ("historical_football_signal_lab.py", FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA),
        ("serie_a_v2_asof_feature_manifest.py", FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA),
        ("serie_a_runtime_config.py", FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA),
        ("league_runtime_config.py", FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA),
    )
    verified = {}
    for filename, expected in sources:
        payload = (base / filename).read_bytes()
        actual = hashlib.sha1(f"blob {len(payload)}\0".encode("ascii") + payload).hexdigest()
        if actual != expected:
            raise ValueError(f"frozen V2 source drift for {filename}: {actual} != {expected}")
        verified[filename] = actual
    return verified


def _name(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    return value.strip()


def _id(value: Any, label: str) -> str:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label} must be a non-empty identifier")
    result = str(value).strip()
    if not result:
        raise ValueError(f"{label} must be a non-empty identifier")
    return result


def _date(value: Any, label: str) -> date:
    if isinstance(value, datetime):
        raise ValueError(f"{label} must be a date, not a datetime")
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        raise ValueError(f"{label} must be an ISO date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{label} must be an ISO date") from exc


def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"{label} must be an offset-aware ISO timestamp") from exc
    else:
        raise ValueError(f"{label} must be an offset-aware ISO timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{label} must include a UTC offset")
    return parsed.astimezone(timezone.utc)


def plan_strikerapi_credit_budget(
    target_fixtures: Iterable[Mapping[str, Any]],
    history_rows: Iterable[Mapping[str, Any]],
    *,
    planned_source_received_at_utc: Any,
    list_games_match_count: int,
    free_monthly_credits: int = FREE_MONTHLY_CREDITS,
    revision_audit_match_count: int = 0,
) -> dict[str, Any]:
    """Estimate gross credit cost from outcome-free fixture identities and clocks.

    The planner validates supplied timestamp ordering. It cannot attest source
    rights, response bytes, SHA-256 contents, or GitHub artifact metadata.
    """
    if type(list_games_match_count) is not int or list_games_match_count < 0:
        raise ValueError("list_games_match_count must be a non-negative integer")
    if type(free_monthly_credits) is not int or free_monthly_credits < 0:
        raise ValueError("free_monthly_credits must be a non-negative integer")
    if type(revision_audit_match_count) is not int or revision_audit_match_count < 0:
        raise ValueError("revision_audit_match_count must be a non-negative integer")

    planned_source_time = _utc(
        planned_source_received_at_utc, "planned_source_received_at_utc"
    )

    targets: list[dict[str, Any]] = []
    seen_events: set[str] = set()
    for raw in target_fixtures:
        if not isinstance(raw, Mapping) or set(raw) != _TARGET_KEYS:
            raise ValueError(
                "target fixture must contain only outcome-free identity and clock fields"
            )
        event_id = _id(raw["event_id"], "event_id")
        if event_id in seen_events:
            raise ValueError("duplicate target event_id")
        seen_events.add(event_id)

        home = _name(raw["home_team"], "home_team")
        away = _name(raw["away_team"], "away_team")
        if home.casefold() == away.casefold():
            raise ValueError("target home and away teams must differ")
        if _name(raw["league"], "league").casefold() != "seriea":
            raise ValueError("only Serie A targets are allowed")

        # Use the provider's local match date to preserve the original builder's
        # date semantics; do not infer it from a UTC kickoff date.
        target_date = _date(raw["target_match_date"], "target_match_date")
        quote_time = _utc(raw["quote_snapshot_utc"], "quote_snapshot_utc")
        kickoff = _utc(raw["kickoff_utc"], "kickoff_utc")
        if not planned_source_time < quote_time < kickoff:
            raise ValueError(
                "required chronology is planned source receipt < quote snapshot < kickoff"
            )
        targets.append({
            "event_id": event_id,
            "home_team": home,
            "away_team": away,
            "target_date": target_date,
            "quote_snapshot_utc": quote_time,
            "kickoff_utc": kickoff,
        })

    if not targets:
        raise ValueError("at least one target fixture is required")

    history_by_id: dict[str, dict[str, Any]] = {}
    excluded_unfinished = 0
    excluded_same_day_or_future_to_source = 0
    for raw in history_rows:
        if not isinstance(raw, Mapping) or set(raw) != _HISTORY_KEYS:
            raise ValueError(
                "history row must contain only outcome-free match identity fields"
            )
        match_id = _id(raw["match_id"], "match_id")
        row = {
            "match_id": match_id,
            "match_date": _date(raw["match_date"], "match_date"),
            "home_team": _name(raw["home_team"], "history home_team"),
            "away_team": _name(raw["away_team"], "history away_team"),
            "league": _name(raw["league"], "history league").casefold(),
            "status": _name(raw["status"], "history status").casefold(),
        }
        if row["home_team"].casefold() == row["away_team"].casefold():
            raise ValueError("history home and away teams must differ")
        if row["league"] != "seriea":
            raise ValueError("only Serie A history rows are allowed")
        if row["status"] != "finished":
            excluded_unfinished += 1
            continue
        # Current-form source capture is date-bounded to previous days. Without
        # an exact final-whistle timestamp, same-day rows fail closed.
        if row["match_date"] >= planned_source_time.date():
            excluded_same_day_or_future_to_source += 1
            continue
        old = history_by_id.get(match_id)
        if old is not None and old != row:
            raise ValueError("one match_id has conflicting fixture metadata")
        history_by_id[match_id] = row

    required_all: set[str] = set()
    per_target: list[dict[str, Any]] = []
    for target in targets:
        target_date = target["target_date"]
        required_for_target: set[str] = set()
        coverage: dict[str, int] = {}

        for role, team, venue in (
            ("home", target["home_team"], "home"),
            ("away", target["away_team"], "away"),
        ):
            team_rows = [
                row for row in history_by_id.values()
                if row["match_date"] < target_date
                and team.casefold() in (
                    row["home_team"].casefold(), row["away_team"].casefold()
                )
            ]
            team_dates = [row["match_date"] for row in team_rows]
            if len(team_dates) != len(set(team_dates)):
                raise ValueError(
                    f"duplicate same-day Serie A history for target {target['event_id']} team {team}"
                )

            team_rows.sort(key=lambda row: (row["match_date"], row["match_id"]))
            overall = team_rows[-OVERALL_LAST_N:]
            venue_rows = [
                row for row in team_rows
                if (
                    venue == "home"
                    and row["home_team"].casefold() == team.casefold()
                ) or (
                    venue == "away"
                    and row["away_team"].casefold() == team.casefold()
                )
            ]
            venue_last = venue_rows[-VENUE_LAST_N:]
            ids = {row["match_id"] for row in overall} | {
                row["match_id"] for row in venue_last
            }
            required_for_target.update(ids)
            coverage[f"{role}_overall_available"] = len(overall)
            coverage[f"{role}_venue_available"] = len(venue_last)
            coverage[f"{role}_required_unique_matches"] = len(ids)

        required_all.update(required_for_target)
        per_target.append({
            "event_id": target["event_id"],
            **coverage,
            "required_unique_match_count": len(required_for_target),
        })

    list_pages = ceil(list_games_match_count / LIST_GAMES_PAGE_SIZE)
    list_credits = list_pages * LIST_GAMES_CREDITS
    get_game_credits = len(required_all) * GET_GAME_CREDITS
    data_status_credits = GET_DATA_STATUS_CREDITS
    revision_audit_credits = revision_audit_match_count * GET_GAME_REVISIONS_CREDITS
    total = data_status_credits + list_credits + get_game_credits + revision_audit_credits

    return {
        "schema_version": "MARKET_ANCHOR_1X2_V2_STRIKERAPI_CREDIT_PLAN_V1",
        "mode": "OFFLINE_GROSS_CREDIT_ESTIMATE_ONLY",
        "candidate_sha256": FROZEN_CANDIDATE_SHA256,
        "frozen_source_git_blob_shas": {
            "historical_football_signal_lab.py": FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
            "serie_a_v2_asof_feature_manifest.py": FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
            "serie_a_runtime_config.py": FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
            "league_runtime_config.py": FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
        },
        "feature_count": FEATURE_COUNT,
        "history_windows": {
            "overall_last_n": OVERALL_LAST_N,
            "target_venue_last_n": VENUE_LAST_N,
        },
        "target_count": len(targets),
        "required_unique_match_ids": sorted(required_all),
        "excluded_unfinished_history_rows": excluded_unfinished,
        "excluded_same_day_or_future_to_source_rows": excluded_same_day_or_future_to_source,
        "costs": {
            "list_games_match_count": list_games_match_count,
            "list_games_page_size": LIST_GAMES_PAGE_SIZE,
            "list_games_default_page_size": LIST_GAMES_DEFAULT_PAGE_SIZE,
            "list_games_max_page_size": LIST_GAMES_MAX_PAGE_SIZE,
            "list_games_requested_limit": LIST_GAMES_PAGE_SIZE,
            "list_games_pages": list_pages,
            "planned_get_data_status_calls": 1,
            "get_data_status_credits": data_status_credits,
            "list_games_credits": list_credits,
            "get_game_calls": len(required_all),
            "get_game_credits_per_call": GET_GAME_CREDITS,
            "get_game_credits": get_game_credits,
            "get_game_revisions_calls": revision_audit_match_count,
            "get_game_revisions_credits_per_call": GET_GAME_REVISIONS_CREDITS,
            "get_game_revisions_credits_gross": revision_audit_credits,
            "get_game_revisions_scope": "score_status_plus_stat_changes_schema_team_player_team_retrieval_unverified_since_2026-12",
            "get_game_revisions_empty_response_refunded": True,
            "get_events_calls": 0,
            "get_team_stats_calls": 0,
            "get_odds_calls": 0,
            "total_credits": total,
            "free_monthly_budget": free_monthly_credits,
            "remaining_credits": free_monthly_credits - total,
            "within_published_free_budget_before_retries": total <= free_monthly_credits,
            "maximum_get_game_calls_at_budget": max(
                0, (free_monthly_credits - data_status_credits - list_credits - revision_audit_credits) // GET_GAME_CREDITS
            ),
        },
        "planned_timestamp_ordering_validated": True,
        "source_before_quote_proof_status": "PLAN_ONLY_NOT_ATTESTED",
        "archive_sha256_required_for_capture": True,
        "archive_bytes_sha256_verified": False,
        "github_artifact_metadata_verified": False,
        "provider_rights_verified": False,
        "provider_odds_consumed": False,
        "provider_odds_used_as_market": False,
        "target_outcomes_read": False,
        "feature_values_read": False,
        "feature_calculation_performed": False,
        "model_inference_performed": False,
        "paid_provider_calls": 0,
        "supabase_reads": 0,
        "supabase_writes": 0,
        "automatic_promotion": False,
        "eligible_for_frozen_prospective_cohort": False,
        "no_bet": True,
        "per_target": per_target,
    }
