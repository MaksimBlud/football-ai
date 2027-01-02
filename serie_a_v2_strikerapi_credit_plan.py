"""Offline minimum-call planner for the frozen MARKET_ANCHOR_1X2_V2 inputs.

This module projects fixture identity metadata and plans historical get_game plus research-only get_line_at_time receipts. Legacy get_odds/get_line_movement planners remain offline-only and are not runtime-authorized.
It performs no network, provider, odds, database, or model operation.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from math import ceil
from collections.abc import Mapping, Sequence
import hashlib
from pathlib import Path
from typing import Any

GET_GAME_CREDITS = 5
LIST_GAMES_CREDITS = 2
LIST_GAMES_DEFAULT_PAGE_SIZE = 50
LIST_GAMES_MAX_PAGE_SIZE = 200
GET_GAME_MAX_IDS_PER_REQUEST = 10
GET_LINE_MOVEMENT_CREDITS = 10
GET_LINE_AT_TIME_CREDITS = 5
AT_TIME_SOURCE_MAX_AGE_SECONDS = 24 * 60 * 60
GET_ODDS_SINGLE_GAME_CREDITS = 5
GET_ODDS_DAY_CREDITS = 10
GET_ODDS_API_MAX_DAYS_PER_RANGE = 7
GET_ODDS_REFRESH_HORIZON_DAYS = 4
GET_ODDS_MAX_DAYS_PER_RANGE = 4
GET_ODDS_MAX_MATCHES_PER_PAGE = 40
# 500 is a nominal balance top-up ceiling, not a fresh allowance per UTC month.
FREE_MONTHLY_CREDITS = 500


def _credit_period_metadata() -> dict[str, Any]:
    return {
        "credit_budget_semantics": "SYNTHETIC_500_CREDIT_CAPACITY_SCENARIO_ONLY",
        "provider_free_top_up_basis": "CONDITIONAL_SIGNUP_ANNIVERSARY_TOP_UP_TO_500",
        "provider_credit_periods_verified": False,
        "account_signup_anniversary_verified": False,
        "provider_credit_feasibility": "UNVERIFIED",
    }
FROZEN_HISTORY_WINDOW = 30
FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA = "401b3a0893371bfa4a488ec92a4a54af2678c8f7"
FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA = "06393c494e454149e679b2a0826c194de94ed3f5"
FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA = "305472ca129459bda69a55a1c1c9501b3aea7b51"
FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA = "2bf99d6f80552021affff3a16c74019e3e78f633"


def _git_blob_sha1(path: Path) -> str:
    payload = path.read_bytes()
    return hashlib.sha1(f"blob {len(payload)}\0".encode("ascii") + payload).hexdigest()


def verify_original_feature_window_source(
    feature_builder_path: Path | None = None,
    asof_manifest_path: Path | None = None,
    runtime_config_path: Path | None = None,
    league_config_path: Path | None = None,
) -> dict[str, str]:
    """Verify the frozen builder, as-of manifest and both canonical alias configs."""
    root = Path(__file__).resolve().parent
    sources = (
        ("historical_football_signal_lab_git_blob_sha", feature_builder_path or root / "historical_football_signal_lab.py", FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA, "original V2 feature-builder"),
        ("serie_a_v2_asof_feature_manifest_git_blob_sha", asof_manifest_path or root / "serie_a_v2_asof_feature_manifest.py", FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA, "original V2 as-of manifest"),
        ("serie_a_runtime_config_git_blob_sha", runtime_config_path or root / "serie_a_runtime_config.py", FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA, "Serie A runtime alias config"),
        ("league_runtime_config_git_blob_sha", league_config_path or root / "league_runtime_config.py", FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA, "shared league runtime config"),
    )
    verified = {}
    for key, path, expected, label in sources:
        actual = _git_blob_sha1(path)
        if actual != expected:
            raise ValueError(f"{label} source drift: {actual} != {expected}")
        verified[key] = actual
    return verified


def _required_text(value: Any, field: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError(f"{field} must be a non-empty string or integer id")
    result = str(value).strip()
    if not result:
        raise ValueError(f"{field} must be a non-empty string or integer id")
    return result


def _parse_utc(value: Any, field: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    else:
        raise ValueError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _parse_date(value: Any, field: str) -> date:
    if isinstance(value, datetime):
        raise ValueError(f"{field} must be a date-only value")
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value.strip():
        try:
            return date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError(f"{field} must be YYYY-MM-DD") from exc
    raise ValueError(f"{field} must be a date-only YYYY-MM-DD value")


def project_game_metadata(game: Mapping[str, Any]) -> dict[str, str]:
    """Keep only fixture identity/time/status fields from a list_games row.

    In particular, score, result, odds, attendance, and all other payload fields
    are not read or copied into the planner's data model.
    """
    if not isinstance(game, Mapping):
        raise ValueError("game metadata must be an object")
    home = game.get("home")
    away = game.get("away")
    if not isinstance(home, Mapping) or not isinstance(away, Mapping):
        raise ValueError("game metadata requires home and away team objects")
    status = _required_text(game.get("status"), "status").casefold()
    return {
        "game_id": _required_text(game.get("game_id"), "game_id"),
        "season": _required_text(game.get("season"), "season"),
        "kickoff_utc": _parse_utc(game.get("starts_at"), "starts_at").isoformat(),
        "match_date": _parse_date(game.get("date"), "date").isoformat(),
        "status": status,
        "stage": _required_text(game.get("stage"), "stage").casefold(),
        "home_team_id": _required_text(home.get("team_id"), "home.team_id"),
        "away_team_id": _required_text(away.get("team_id"), "away.team_id"),
        "home_team_name": _required_text(home.get("name"), "home.name"),
        "away_team_name": _required_text(away.get("name"), "away.name"),
    }


def _normalize_rows(
    rows: Sequence[Mapping[str, Any]],
    *,
    as_of: datetime,
    expected_status: str,
    label: str,
) -> list[dict[str, Any]]:
    if not isinstance(rows, Sequence) or isinstance(rows, (str, bytes)):
        raise ValueError(f"{label} must be a sequence")
    by_id: dict[str, dict[str, Any]] = {}
    by_fixture_identity: dict[tuple[date, str, str], str] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError(f"{label} row must be an object")
        status = _required_text(row.get("status"), f"{label}.status").casefold()
        if status != expected_status:
            continue
        game_id = _required_text(row.get("game_id"), f"{label}.game_id")
        season = _required_text(row.get("season"), f"{label}.season")
        kickoff = _parse_utc(row.get("kickoff_utc"), f"{label}.kickoff_utc")
        match_date = _parse_date(row.get("match_date"), f"{label}.match_date")
        stage = _required_text(row.get("stage"), f"{label}.stage").casefold()
        if stage not in {"regular season", "league", "league phase"}:
            raise ValueError(f"{label} contains a non-league stage: {stage}")
        home = _required_text(row.get("home_team_id"), f"{label}.home_team_id")
        away = _required_text(row.get("away_team_id"), f"{label}.away_team_id")
        home_key = _required_text(row.get("home_team_key"), f"{label}.home_team_key")
        away_key = _required_text(row.get("away_team_key"), f"{label}.away_team_key")
        if home == away or home_key == away_key:
            raise ValueError(f"{label} row has identical home and away team ids")
        if expected_status == "final" and kickoff >= as_of:
            raise ValueError("completed history game must be strictly before the planning clock")
        if expected_status == "scheduled" and kickoff <= as_of:
            raise ValueError("upcoming fixture must be strictly after the planning clock")
        feature_as_of = None
        if expected_status == "scheduled":
            feature_as_of = _parse_utc(
                row.get("feature_as_of_utc", as_of), f"{label}.feature_as_of_utc"
            )
            if feature_as_of < as_of:
                raise ValueError("planned quote snapshot cannot precede the planning clock")
            if feature_as_of >= kickoff:
                raise ValueError("planned quote snapshot must be strictly before kickoff")
        normalized = {
            "game_id": game_id,
            "season": season,
            "kickoff": kickoff,
            "match_date": match_date,
            "home_team_id": home,
            "away_team_id": away,
            "home_team_key": home_key,
            "away_team_key": away_key,
            "status": status,
            "stage": stage,
            "feature_as_of": feature_as_of,
        }
        fixture_identity = (match_date, home_key, away_key)
        previous_fixture_id = by_fixture_identity.get(fixture_identity)
        if previous_fixture_id is not None:
            raise ValueError(
                f"{label} contains duplicate canonical fixture identity: "
                f"{previous_fixture_id} and {game_id}"
            )
        by_fixture_identity[fixture_identity] = game_id
        previous = by_id.get(game_id)
        if previous is not None and previous != normalized:
            raise ValueError(f"conflicting duplicate {label} game id: {game_id}")
        by_id[game_id] = normalized
    return sorted(
        by_id.values(),
        key=lambda row: (row["match_date"], row["home_team_key"], row["away_team_key"]),
    )


def _game_request_batches(game_ids: list[str]) -> list[list[str]]:
    """Pack billable match IDs into documented get_game multi-match requests."""
    return [
        game_ids[offset : offset + GET_GAME_MAX_IDS_PER_REQUEST]
        for offset in range(0, len(game_ids), GET_GAME_MAX_IDS_PER_REQUEST)
    ]


def _monthly_batches(
    game_ids: list[str],
    *,
    metadata_credits: int,
    monthly_credit_allowance: int,
    get_game_credits: int,
) -> list[dict[str, Any]]:
    if metadata_credits > monthly_credit_allowance:
        raise ValueError("fixture metadata discovery alone exceeds the monthly credit allowance")
    if game_ids and monthly_credit_allowance < get_game_credits:
        raise ValueError("monthly credit allowance cannot cover one get_game detail match")
    first_month_capacity = (monthly_credit_allowance - metadata_credits) // get_game_credits
    later_month_capacity = monthly_credit_allowance // get_game_credits
    if not game_ids:
        if metadata_credits == 0:
            return []
        return [{
            "month_index": 1,
            "game_ids": [],
            "detail_matches": 0,
            "get_game_calls": 0,
            "get_game_request_batches": [],
            "metadata_credits": metadata_credits,
            "credits": metadata_credits,
        }]
    batches: list[dict[str, Any]] = []
    first = game_ids[:first_month_capacity]
    first_requests = _game_request_batches(first)
    batches.append({
        "month_index": 1,
        "game_ids": first,
        "detail_matches": len(first),
        "get_game_calls": len(first_requests),
        "get_game_request_batches": first_requests,
        "metadata_credits": metadata_credits,
        "credits": metadata_credits + len(first) * get_game_credits,
    })
    offset = len(first)
    month_index = 2
    while offset < len(game_ids):
        batch = game_ids[offset : offset + later_month_capacity]
        request_batches = _game_request_batches(batch)
        batches.append({
            "month_index": month_index,
            "game_ids": batch,
            "detail_matches": len(batch),
            "get_game_calls": len(request_batches),
            "get_game_request_batches": request_batches,
            "metadata_credits": 0,
            "credits": len(batch) * get_game_credits,
        })
        offset += len(batch)
        month_index += 1
    return batches


def plan_feature_window_calls(
    history_games: Sequence[Mapping[str, Any]],
    upcoming_fixtures: Sequence[Mapping[str, Any]],
    *,
    as_of_utc: datetime | str,
    catalog_match_counts_by_season: Mapping[str, int] | None = None,
    catalog_query_scope: Mapping[str, str] | None = None,
    list_games_page_size: int = LIST_GAMES_MAX_PAGE_SIZE,
    monthly_credit_allowance: int = FREE_MONTHLY_CREDITS,
    get_game_credits: int = GET_GAME_CREDITS,
    list_games_credits: int = LIST_GAMES_CREDITS,
) -> dict[str, Any]:
    """Plan the unique historical get_game calls required by original V2.

    The frozen builder stores a maximum of 30 prior matches per team. All 19
    original features (5/10-match means and venue-5 means) are computed inside
    that exact 30-match deque. The V2 as-of manifest also excludes every match
    on the quote snapshot's UTC calendar date because the original history is
    date-only. Therefore the planner selects the latest 30 completed league
    matches per side with the provider's date-only match_date <
    quote_snapshot_date_utc, using the same canonical home/away team-key
    ordering as the original manifest, then deduplicates game IDs across both
    sides and all upcoming fixtures. Callers must populate home_team_key and
    away_team_key with the existing V2 canonical team names; provider team IDs
    are retained only for detail calls.
    """
    as_of = _parse_utc(as_of_utc, "as_of_utc")
    for name, value in (
        ("list_games_page_size", list_games_page_size),
        ("monthly_credit_allowance", monthly_credit_allowance),
        ("get_game_credits", get_game_credits),
        ("list_games_credits", list_games_credits),
    ):
        if type(value) is not int or value <= 0:
            raise ValueError(f"{name} must be a positive integer")
    if monthly_credit_allowance > FREE_MONTHLY_CREDITS:
        raise ValueError("monthly_credit_allowance is only a scenario ceiling and cannot exceed 500 credits; paid-credit planning is forbidden")
    if list_games_page_size > LIST_GAMES_MAX_PAGE_SIZE:
        raise ValueError(f"list_games_page_size cannot exceed {LIST_GAMES_MAX_PAGE_SIZE}")
    normalized_catalog_counts: dict[str, int] | None = None
    if catalog_match_counts_by_season is not None:
        if not isinstance(catalog_match_counts_by_season, Mapping):
            raise ValueError("catalog_match_counts_by_season must be a season-to-count mapping")
        normalized_catalog_counts = {}
        for season, count in sorted(catalog_match_counts_by_season.items(), key=lambda item: str(item[0])):
            season_key = _required_text(season, "catalog season")
            if type(count) is not int or count < 0:
                raise ValueError("catalog match counts must be non-negative integers")
            if season_key in normalized_catalog_counts:
                raise ValueError("catalog season keys must be unique after normalization")
            normalized_catalog_counts[season_key] = count
        if not normalized_catalog_counts:
            raise ValueError("catalog_match_counts_by_season must not be empty")
    normalized_catalog_scope: dict[str, str] | None = None
    if normalized_catalog_counts is not None:
        if not isinstance(catalog_query_scope, Mapping):
            raise ValueError("catalog_query_scope must be provided with catalog counts")
        if set(catalog_query_scope) != {"league", "stage", "status"}:
            raise ValueError("catalog_query_scope must contain only league, stage and status")
        normalized_catalog_scope = {
            key: _required_text(catalog_query_scope.get(key), f"catalog_query_scope.{key}").casefold()
            for key in ("league", "stage", "status")
        }
        if normalized_catalog_scope != {"league": "seriea", "stage": "league", "status": "final"}:
            raise ValueError("catalog_query_scope must be exactly league=seriea, stage=league, status=final")
    elif catalog_query_scope is not None:
        raise ValueError("catalog_query_scope cannot be supplied without catalog_match_counts_by_season")
    if monthly_credit_allowance < get_game_credits:
        raise ValueError("monthly credit allowance cannot cover one get_game detail match")

    history = _normalize_rows(
        history_games, as_of=as_of, expected_status="final", label="history"
    )
    upcoming = _normalize_rows(
        upcoming_fixtures, as_of=as_of, expected_status="scheduled", label="upcoming"
    )
    required_free_plan_seasons: set[str] = set()
    for fixture in upcoming:
        try:
            target_season_year = int(fixture["season"])
        except (TypeError, ValueError) as exc:
            raise ValueError("Serie A free-plan season identifiers must be numeric start years") from exc
        required_free_plan_seasons.update({
            str(target_season_year - 1),
            str(target_season_year),
        })
    history_catalog_complete = False
    if normalized_catalog_counts is not None:
        if sum(normalized_catalog_counts.values()) < len(history):
            raise ValueError("season catalog counts cannot be smaller than the unique completed history")
        observed_by_season: dict[str, int] = {}
        for row in history:
            season = row["season"]
            if season not in normalized_catalog_counts:
                raise ValueError(f"history season {season} is missing from catalog counts")
            observed_by_season[season] = observed_by_season.get(season, 0) + 1
        # The planner uses the complete league-wide list_games catalog to choose
        # each team's exact latest-30 state window. A short page, omitted season,
        # or truncated pagination would silently change the selected 19 inputs.
        # The free plan exposes only the target season and the prior season; both
        # must be present even when one season has zero returned history rows.
        if required_free_plan_seasons:
            missing_seasons = sorted(required_free_plan_seasons - set(normalized_catalog_counts))
            extra_seasons = sorted(set(normalized_catalog_counts) - required_free_plan_seasons)
            if missing_seasons:
                raise ValueError(
                    "catalog counts missing required latest-two free-plan seasons: "
                    + ", ".join(missing_seasons)
                )
            if extra_seasons:
                raise ValueError(
                    "catalog counts include seasons outside latest-two free-plan window: "
                    + ", ".join(extra_seasons)
                )
        # Every required season must match the provider's summary.games count exactly.
        for season, catalog_count in normalized_catalog_counts.items():
            observed_count = observed_by_season.get(season, 0)
            if observed_count > catalog_count:
                raise ValueError(
                    f"history season count exceeds catalog count for season {season}: "
                    f"{observed_count} > {catalog_count}"
                )
            if observed_count < catalog_count:
                raise ValueError(
                    f"history season count does not match catalog count for season {season}: "
                    f"{observed_count} != {catalog_count}; metadata pagination may be incomplete"
                )
        history_catalog_complete = True
    history_by_id = {row["game_id"]: row for row in history}
    for fixture in upcoming:
        if fixture["game_id"] in history_by_id:
            raise ValueError("one game id cannot be both completed history and an upcoming fixture")

    required: dict[str, dict[str, Any]] = {}
    all_history_window_ids: set[str] = set()
    fixture_plans = []
    for fixture in upcoming:
        target_time = fixture["kickoff"]
        feature_as_of = fixture["feature_as_of"]
        cutoff_date = feature_as_of.date()
        target_history = [row for row in history if row["match_date"] < cutoff_date]
        side_plans = {}
        fixture_window_ids: set[str] = set()
        fixture_required_ids: set[str] = set()
        for role, team_id, team_key, target_home in (
            ("home", fixture["home_team_id"], fixture["home_team_key"], True),
            ("away", fixture["away_team_id"], fixture["away_team_key"], False),
        ):
            team_history = [
                row for row in target_history
                if team_key in (row["home_team_key"], row["away_team_key"])
            ]
            window = team_history[-FROZEN_HISTORY_WINDOW:]
            window_ids = [row["game_id"] for row in window]
            overall_rows = window[-10:]
            venue_rows = [
                row for row in window
                if (
                    row["home_team_key"] == team_key if target_home
                    else row["away_team_key"] == team_key
                )
            ]
            venue_last = venue_rows[-5:]
            feature_rows_by_id = {
                row["game_id"]: row for row in (*overall_rows, *venue_last)
            }
            feature_ids = sorted(feature_rows_by_id)
            fixture_window_ids.update(window_ids)
            fixture_required_ids.update(feature_ids)
            all_history_window_ids.update(window_ids)
            for row in feature_rows_by_id.values():
                required[row["game_id"]] = row
            side_plans[role] = {
                "team_id": team_id,
                "team_key": team_key,
                "history_matches_in_frozen_30_window": len(window),
                "history_shortfall_to_30": max(0, FROZEN_HISTORY_WINDOW - len(window)),
                "overall_matches_in_feature_window": len(overall_rows),
                "target_venue_matches_in_frozen_30_window": len(venue_rows),
                "target_venue_matches_in_feature_window": len(venue_last),
                "target_venue_shortfall_to_5": max(0, 5 - len(venue_rows)),
                "history_window_game_ids": window_ids,
                "overall_feature_game_ids": [row["game_id"] for row in overall_rows],
                "target_venue_feature_game_ids": [row["game_id"] for row in venue_last],
                "required_game_ids": feature_ids,
            }
        fixture_plans.append({
            "fixture_id": fixture["game_id"],
            "kickoff_utc": target_time.isoformat(),
            "feature_as_of_utc": feature_as_of.isoformat(),
            "feature_history_cutoff_date_utc": cutoff_date.isoformat(),
            "home_team_id": fixture["home_team_id"],
            "away_team_id": fixture["away_team_id"],
            "home_team_key": fixture["home_team_key"],
            "away_team_key": fixture["away_team_key"],
            "history_window_game_ids": sorted(fixture_window_ids),
            "history_game_ids": sorted(fixture_required_ids),
            "home": side_plans["home"],
            "away": side_plans["away"],
            "both_sides_have_full_30_match_window": (
                side_plans["home"]["history_shortfall_to_30"] == 0
                and side_plans["away"]["history_shortfall_to_30"] == 0
            ),
        })

    required_rows = sorted(required.values(), key=lambda row: (row["kickoff"], row["game_id"]))
    required_ids = [row["game_id"] for row in required_rows]
    metadata_discovery_included = normalized_catalog_counts is not None
    metadata_pages_by_season = {
        season: ceil(count / list_games_page_size) if count else 0
        for season, count in (normalized_catalog_counts or {}).items()
    }
    metadata_pages = sum(metadata_pages_by_season.values())
    metadata_cost = metadata_pages * list_games_credits
    detail_cost = len(required_ids) * get_game_credits
    batches = _monthly_batches(
        required_ids,
        metadata_credits=metadata_cost,
        monthly_credit_allowance=monthly_credit_allowance,
        get_game_credits=get_game_credits,
    )
    return {
        **_credit_period_metadata(),
        "schema_version": 2,
        "as_of_utc": as_of.isoformat(),
        "feature_builder_git_blob_sha": FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
        "asof_manifest_git_blob_sha": FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
        "serie_a_runtime_config_git_blob_sha": FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
        "league_runtime_config_git_blob_sha": FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
        "feature_window": {
            "frozen_team_history_max_matches": FROZEN_HISTORY_WINDOW,
            "overall_mean_windows": [5, 10],
            "target_venue_mean_window": 5,
            "selection_rule": "latest 30 completed league matches per team with UTC match date strictly before the quote snapshot UTC date",
            "detail_selection_rule": "union of the last 10 overall and last 5 target-venue matches, selected only from the frozen 30-match state window",
        },
        "fixture_count": len(fixture_plans),
        "fixture_plans": fixture_plans,
        "unique_history_window_game_ids": sorted(all_history_window_ids),
        "unique_history_window_match_count": len(all_history_window_ids),
        "full_window_detail_matches_if_requested": len(all_history_window_ids),
        "full_window_detail_credits_if_requested": len(all_history_window_ids) * get_game_credits,
        "unique_required_game_ids": required_ids,
        "get_game_match_count": len(required_ids),
        "get_game_calls": sum(batch["get_game_calls"] for batch in batches),
        "get_game_max_ids_per_request": GET_GAME_MAX_IDS_PER_REQUEST,
        "get_game_batching_status": "SUPPORTED_OPENAPI_BATCH",
        "get_game_credits": detail_cost,
        "catalog_match_counts_by_season": normalized_catalog_counts,
        "catalog_query_scope": normalized_catalog_scope,
        "required_free_plan_seasons": sorted(required_free_plan_seasons),
        "metadata_discovery_included": metadata_discovery_included,
        "history_catalog_complete": history_catalog_complete,
        "list_games_default_page_size": LIST_GAMES_DEFAULT_PAGE_SIZE,
        "list_games_max_page_size": LIST_GAMES_MAX_PAGE_SIZE,
        "list_games_requested_page_size": list_games_page_size,
        "list_games_pages_by_season": metadata_pages_by_season,
        "list_games_pages": metadata_pages,
        "list_games_metadata_credits": metadata_cost,
        "total_credits": metadata_cost + detail_cost,
        "monthly_credit_allowance": monthly_credit_allowance,
        "monthly_batches": batches,
        "credit_batch_basis": "SYNTHETIC_500_CREDIT_CAPACITY_BUCKETS_NOT_PROVIDER_TOP_UP_PERIODS",
        "months_needed_at_free_allowance": len(batches),
        "status": (
            "METADATA_COST_NOT_INCLUDED" if not metadata_discovery_included
            else "NO_CALLS_REQUIRED" if not batches
            else "SCENARIO_ONLY" if len(batches) == 1
            else "SCENARIO_ONLY"
        ),
        "get_events_calls": 0,
        "provider_calls_performed": False,
        "odds_fields_projected": False,
        "model_contract_changed": False,
    }


def plan_full_capture_budget(
    source_plan: Mapping[str, Any],
    target_quote_count: int,
    *,
    get_line_movement_credits: int = GET_LINE_MOVEMENT_CREDITS,
) -> dict[str, Any]:
    """Plan historical source details followed by one pre-kickoff quote call per target.

    Quote calls are deliberately allocated only after every source month is
    complete. StrikerAPI quote receipts are chronology evidence only; they
    never replace the project's saved/de-vigged market anchor.
    """
    if not isinstance(source_plan, Mapping):
        raise ValueError("source_plan must be a mapping")
    if type(target_quote_count) is not int or target_quote_count < 0:
        raise ValueError("target_quote_count must be a non-negative integer")
    if type(get_line_movement_credits) is not int or get_line_movement_credits <= 0:
        raise ValueError("get_line_movement_credits must be a positive integer")
    if source_plan.get("metadata_discovery_included") is not True:
        raise ValueError("combined budget requires complete list_games metadata discovery")
    if source_plan.get("history_catalog_complete") is not True:
        raise ValueError("combined budget requires a complete frozen history catalog")
    if source_plan.get("provider_calls_performed") is not False:
        raise ValueError("offline budget planner must not perform provider calls")

    allowance = source_plan.get("monthly_credit_allowance")
    source_total = source_plan.get("total_credits")
    if type(allowance) is not int or allowance <= 0:
        raise ValueError("source plan monthly_credit_allowance must be a positive integer")
    if allowance > FREE_MONTHLY_CREDITS:
        raise ValueError("source plan monthly_credit_allowance is only a scenario ceiling and cannot exceed 500 credits; paid-credit planning is forbidden")
    if type(source_total) is not int or source_total < 0:
        raise ValueError("source plan total_credits must be a non-negative integer")
    if target_quote_count and allowance < get_line_movement_credits:
        raise ValueError("monthly allowance cannot cover one get_line_movement quote call")

    source_batches = source_plan.get("monthly_batches")
    if not isinstance(source_batches, Sequence) or isinstance(source_batches, (str, bytes)):
        raise ValueError("source plan monthly_batches must be a sequence")
    monthly: list[dict[str, Any]] = []
    source_credit_sum = 0
    for expected_month, batch in enumerate(source_batches, start=1):
        if not isinstance(batch, Mapping):
            raise ValueError("source month batch must be an object")
        if batch.get("month_index") != expected_month:
            raise ValueError("source month indexes must be consecutive from one")
        credits = batch.get("credits")
        if type(credits) is not int or credits < 0 or credits > allowance:
            raise ValueError("source month credits must fit the monthly allowance")
        detail_matches = batch.get("match_count", batch.get("detail_matches", 0))
        metadata_credits = batch.get("metadata_credits", 0)
        get_game_calls = batch.get("get_game_calls", 0)
        if any(type(value) is not int or value < 0 for value in (detail_matches, metadata_credits, get_game_calls)):
            raise ValueError("source month counters must be non-negative integers")
        source_credit_sum += credits
        monthly.append({
            "month_index": expected_month,
            "source_credits": credits,
            "source_detail_matches": detail_matches,
            "source_get_game_calls": get_game_calls,
            "source_metadata_credits": metadata_credits,
            "quote_calls": 0,
            "quote_credits": 0,
        })
    if source_credit_sum != source_total:
        raise ValueError("source month credits do not sum to source plan total_credits")
    if not monthly and source_total:
        raise ValueError("non-zero source credits require explicit monthly batches")

    remaining_quotes = target_quote_count
    month_index = len(monthly) if monthly else 1
    while remaining_quotes:
        if month_index > len(monthly):
            monthly.append({
                "month_index": month_index,
                "source_credits": 0,
                "source_detail_matches": 0,
                "source_get_game_calls": 0,
                "source_metadata_credits": 0,
                "quote_calls": 0,
                "quote_credits": 0,
            })
        batch = monthly[month_index - 1]
        used = batch["source_credits"] + batch["quote_credits"]
        capacity = allowance - used
        calls_fit = capacity // get_line_movement_credits
        calls = min(remaining_quotes, calls_fit)
        if calls:
            batch["quote_calls"] += calls
            batch["quote_credits"] += calls * get_line_movement_credits
            remaining_quotes -= calls
        if remaining_quotes:
            month_index += 1

    combined_batches = []
    for batch in monthly:
        total = batch["source_credits"] + batch["quote_credits"]
        combined_batches.append({
            **batch,
            "total_credits": total,
            "remaining_credits": allowance - total,
            "remaining_credits_is_nominal_only": True,
        })

    quote_credits = target_quote_count * get_line_movement_credits
    total_months = len(combined_batches)
    return {
        **_credit_period_metadata(),
        "schema_version": 1,
        "source_total_credits": source_total,
        "target_quote_count": target_quote_count,
        "get_line_movement_calls": target_quote_count,
        "get_line_movement_credits_per_call": get_line_movement_credits,
        "get_line_movement_credits": quote_credits,
        "target_quote_endpoint_outcome_blind": False,
        "eligible_for_prospective_target_quote_capture": False,
        "target_outcomes_read": False,
        "total_credits": source_total + quote_credits,
        "monthly_credit_allowance": allowance,
        "prior_account_usage_included": False,
        "actual_remaining_credit_balance_verified": False,
        "provider_quota_preflight_required": True,
        "provider_calls_authorized": False,
        "monthly_batches": combined_batches,
        "credit_batch_basis": "SYNTHETIC_500_CREDIT_CAPACITY_BUCKETS_NOT_PROVIDER_TOP_UP_PERIODS",
        "months_needed": total_months,
        "quote_capture_starts_after_source_month": len(source_batches),
        "source_capture_completes_before_quote_capture": True,
        "credit_plan_is_execution": False,
        "target_fixture_ids_assumed_preknown_for_credit_math": True,
        "target_fixture_schedule_independently_verified": False,
        "target_fixture_discovery_credits_included": False,
        "source_before_quote_required": True,
        "strikerapi_quote_receipts_are_market_anchor": False,
        "market_anchor": "existing project-saved de-vigged market; active_lambda=0",
        "shadow_lambda": 1.0,
        "prospective_evaluation_gate_open": False,
        "provider_calls_performed": False,
        "status": (
            "NO_QUOTES_REQUIRED" if target_quote_count == 0
            else "SCENARIO_ONLY" if total_months <= 1
            else "SCENARIO_ONLY"
        ),
    }

def plan_get_odds_quote_requests(
    target_fixtures: Sequence[Mapping[str, Any]],
    *,
    request_started_at_utc: datetime | str,
    scheduled_match_counts_by_utc_date: Mapping[str, int] | None = None,
) -> dict[str, Any]:
    """Plan outcome-blind get_odds requests without calling the provider.

    A same-UTC-day fixture is always planned as a game_id request because the
    V2 parser deliberately rejects same-day date batches. The planner uses a
    conservative four-day lookahead because the provider says odds refresh
    hourly only for matches in the next four days. A future UTC day can use one
    date batch only when multiple target fixtures share that day and a
    caller-supplied complete schedule count proves the whole day fits the
    documented 40-game first page. Counts are planning inputs, not attestations.
    """
    if not isinstance(target_fixtures, Sequence) or isinstance(target_fixtures, (str, bytes)):
        raise ValueError("target_fixtures must be a sequence")
    request_time = _parse_utc(request_started_at_utc, "request_started_at_utc")
    request_date = request_time.date()

    schedule_counts: dict[date, int] = {}
    if scheduled_match_counts_by_utc_date is not None:
        if not isinstance(scheduled_match_counts_by_utc_date, Mapping):
            raise ValueError("scheduled_match_counts_by_utc_date must be a mapping")
        for raw_day, count in scheduled_match_counts_by_utc_date.items():
            day = _parse_date(raw_day, "scheduled_match_counts_by_utc_date key")
            if type(count) is not int or count < 0:
                raise ValueError("scheduled match counts must be non-negative integers")
            schedule_counts[day] = count

    by_day: dict[date, list[dict[str, str]]] = {}
    seen_ids: set[str] = set()
    for index, fixture in enumerate(target_fixtures):
        if not isinstance(fixture, Mapping):
            raise ValueError(f"target fixture {index} must be an object")
        game_id = _required_text(fixture.get("game_id"), f"target fixture {index} game_id")
        if game_id in seen_ids:
            raise ValueError("target fixtures contain duplicate game IDs")
        seen_ids.add(game_id)
        kickoff = _parse_utc(fixture.get("kickoff_utc"), f"target fixture {index} kickoff_utc")
        if kickoff <= request_time:
            raise ValueError("every target kickoff must be strictly after the request clock")
        if kickoff > request_time + timedelta(days=GET_ODDS_REFRESH_HORIZON_DAYS):
            raise ValueError("target kickoff is outside the conservative four-day odds refresh horizon")
        by_day.setdefault(kickoff.date(), []).append({
            "game_id": game_id,
            "kickoff_utc": kickoff.isoformat().replace("+00:00", "Z"),
        })

    single_requests: list[dict[str, Any]] = []
    date_batch_days: list[dict[str, Any]] = []
    for day in sorted(by_day):
        targets = sorted(by_day[day], key=lambda row: row["game_id"])
        provider_count = schedule_counts.get(day)
        if provider_count is not None and provider_count < len(targets):
            raise ValueError("scheduled match count is smaller than the target fixture count")
        can_batch = (
            day > request_date
            and len(targets) >= 2
            and provider_count is not None
            and 1 <= provider_count <= GET_ODDS_MAX_MATCHES_PER_PAGE
        )
        if can_batch:
            date_batch_days.append({
                "date": day,
                "target_game_ids": [row["game_id"] for row in targets],
                "provider_match_count": provider_count,
            })
        else:
            for target in targets:
                single_requests.append({
                    "request_mode": "single_game",
                    "date": day.isoformat(),
                    "target_game_ids": [target["game_id"]],
                    "provider_match_count": None,
                    "day_count": 0,
                    "credits": GET_ODDS_SINGLE_GAME_CREDITS,
                    "request_body": {
                        "game_id": target["game_id"],
                        "league": "seriea",
                    },
                })

    date_requests: list[dict[str, Any]] = []
    index = 0
    while index < len(date_batch_days):
        group = [date_batch_days[index]]
        provider_count = date_batch_days[index]["provider_match_count"]
        next_index = index + 1
        while next_index < len(date_batch_days):
            candidate = date_batch_days[next_index]
            previous = group[-1]
            consecutive = candidate["date"] == previous["date"] + timedelta(days=1)
            within_days = len(group) < GET_ODDS_MAX_DAYS_PER_RANGE
            within_page = provider_count + candidate["provider_match_count"] <= GET_ODDS_MAX_MATCHES_PER_PAGE
            if not (consecutive and within_days and within_page):
                break
            group.append(candidate)
            provider_count += candidate["provider_match_count"]
            next_index += 1
        start_day = group[0]["date"]
        end_day = group[-1]["date"]
        request_body: dict[str, Any] = {
            "date": start_day.isoformat(),
            "league": "seriea",
            "limit": GET_ODDS_MAX_MATCHES_PER_PAGE,
        }
        if end_day != start_day:
            request_body["end_date"] = end_day.isoformat()
        target_ids = [
            game_id
            for day_group in group
            for game_id in day_group["target_game_ids"]
        ]
        date_requests.append({
            "request_mode": "date_batch",
            "date": start_day.isoformat(),
            "end_date": end_day.isoformat(),
            "target_game_ids": target_ids,
            "provider_match_count": provider_count,
            "day_count": len(group),
            "credits": GET_ODDS_DAY_CREDITS * len(group),
            "request_body": request_body,
        })
        index = next_index

    requests = single_requests + date_requests
    requests.sort(key=lambda row: (
        row["date"],
        0 if row["request_mode"] == "date_batch" else 1,
        row["target_game_ids"][0],
    ))
    single_calls = sum(row["request_mode"] == "single_game" for row in requests)
    batch_calls = sum(row["request_mode"] == "date_batch" for row in requests)
    batch_days = sum(row["day_count"] for row in date_requests)
    quote_credits = sum(row["credits"] for row in requests)
    target_count = len(seen_ids)
    target_days = len(by_day)
    same_day_count = len(by_day.get(request_date, []))

    return {
        "schema_version": 1,
        "endpoint": "POST /v1/get_odds",
        "request_started_at_utc": request_time.isoformat().replace("+00:00", "Z"),
        "request_utc_date": request_date.isoformat(),
        "target_quote_count": target_count,
        "target_quote_days": target_days,
        "same_day_target_count": same_day_count,
        "future_target_count": target_count - same_day_count,
        "single_game_calls": single_calls,
        "date_batch_calls": batch_calls,
        "date_batch_days": batch_days,
        "quote_http_calls": len(requests),
        "quote_credits": quote_credits,
        "single_game_credits_per_match": GET_ODDS_SINGLE_GAME_CREDITS,
        "date_batch_credits_per_utc_day": GET_ODDS_DAY_CREDITS,
        "date_batch_max_days_per_range": GET_ODDS_MAX_DAYS_PER_RANGE,
        "api_max_days_per_range": GET_ODDS_API_MAX_DAYS_PER_RANGE,
        "odds_refresh_horizon_days": GET_ODDS_REFRESH_HORIZON_DAYS,
        "date_batch_max_matches_per_page": GET_ODDS_MAX_MATCHES_PER_PAGE,
        "scheduled_match_counts_supplied": scheduled_match_counts_by_utc_date is not None,
        "schedule_counts_attested": False,
        "schedule_count_evidence_required": (
            "exact list_games request/response bytes and server witness"
            if scheduled_match_counts_by_utc_date is not None
            else "not supplied; date-batch requests are disabled"
        ),
        "target_fixture_schedule_independently_verified": False,
        "quote_requests": requests,
        "provider_calls_performed": False,
        "target_outcomes_read": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
        "status": "NO_QUOTES_REQUIRED" if target_count == 0 else "PLANNED_OFFLINE",
    }


def plan_full_capture_budget_with_get_odds(
    source_plan: Mapping[str, Any],
    quote_plan: Mapping[str, Any],
    *,
    schedule_discovery_pages: int = 0,
) -> dict[str, Any]:
    """Allocate source, schedule-discovery and get_odds credits in chronology order."""
    if not isinstance(source_plan, Mapping):
        raise ValueError("source_plan must be a mapping")
    if not isinstance(quote_plan, Mapping) or quote_plan.get("endpoint") != "POST /v1/get_odds":
        raise ValueError("quote_plan must be an offline get_odds quote plan")
    if quote_plan.get("provider_calls_performed") is not False:
        raise ValueError("offline get_odds planner must not perform provider calls")
    if type(schedule_discovery_pages) is not int or schedule_discovery_pages < 0:
        raise ValueError("schedule_discovery_pages must be a non-negative integer")
    if source_plan.get("metadata_discovery_included") is not True:
        raise ValueError("combined budget requires complete list_games metadata discovery")
    if source_plan.get("history_catalog_complete") is not True:
        raise ValueError("combined budget requires a complete frozen history catalog")
    if source_plan.get("provider_calls_performed") is not False:
        raise ValueError("offline budget planner must not perform provider calls")

    allowance = source_plan.get("monthly_credit_allowance")
    source_total = source_plan.get("total_credits")
    if type(allowance) is not int or allowance <= 0:
        raise ValueError("source plan monthly_credit_allowance must be a positive integer")
    if allowance > FREE_MONTHLY_CREDITS:
        raise ValueError("source plan monthly_credit_allowance is only a scenario ceiling and cannot exceed 500 credits; paid-credit planning is forbidden")
    if type(source_total) is not int or source_total < 0:
        raise ValueError("source plan total_credits must be a non-negative integer")
    if schedule_discovery_pages and allowance < LIST_GAMES_CREDITS:
        raise ValueError("monthly allowance cannot cover one list_games schedule page")

    source_batches = source_plan.get("monthly_batches")
    if not isinstance(source_batches, Sequence) or isinstance(source_batches, (str, bytes)):
        raise ValueError("source plan monthly_batches must be a sequence")
    monthly: list[dict[str, Any]] = []
    source_credit_sum = 0
    for expected_month, batch in enumerate(source_batches, start=1):
        if not isinstance(batch, Mapping):
            raise ValueError("source month batch must be an object")
        if batch.get("month_index") != expected_month:
            raise ValueError("source month indexes must be consecutive from one")
        credits = batch.get("credits")
        if type(credits) is not int or credits < 0 or credits > allowance:
            raise ValueError("source month credits must fit the monthly allowance")
        detail_matches = batch.get("match_count", batch.get("detail_matches", 0))
        metadata_credits = batch.get("metadata_credits", 0)
        get_game_calls = batch.get("get_game_calls", 0)
        if any(type(value) is not int or value < 0 for value in (detail_matches, metadata_credits, get_game_calls)):
            raise ValueError("source month counters must be non-negative integers")
        source_credit_sum += credits
        monthly.append({
            "month_index": expected_month,
            "source_credits": credits,
            "source_detail_matches": detail_matches,
            "source_get_game_calls": get_game_calls,
            "source_metadata_credits": metadata_credits,
            "schedule_discovery_calls": 0,
            "schedule_discovery_credits": 0,
            "get_odds_calls": 0,
            "get_odds_single_game_calls": 0,
            "get_odds_date_batch_calls": 0,
            "get_odds_target_quotes": 0,
            "get_odds_quote_credits": 0,
            "quote_requests": [],
        })
    if source_credit_sum != source_total:
        raise ValueError("source month credits do not sum to source plan total_credits")
    if not monthly and source_total:
        raise ValueError("non-zero source credits require explicit monthly batches")

    quote_requests = quote_plan.get("quote_requests")
    if not isinstance(quote_requests, Sequence) or isinstance(quote_requests, (str, bytes)):
        raise ValueError("quote_plan quote_requests must be a sequence")
    target_quote_count = quote_plan.get("target_quote_count")
    quote_credits = quote_plan.get("quote_credits")
    if type(target_quote_count) is not int or target_quote_count < 0:
        raise ValueError("quote_plan target_quote_count must be a non-negative integer")
    if type(quote_credits) is not int or quote_credits < 0:
        raise ValueError("quote_plan quote_credits must be a non-negative integer")
    if sum(
        len(row.get("target_game_ids", []))
        for row in quote_requests if isinstance(row, Mapping)
    ) != target_quote_count:
        raise ValueError("quote request target IDs do not sum to target_quote_count")
    if sum(
        row.get("credits", -1)
        for row in quote_requests if isinstance(row, Mapping)
    ) != quote_credits:
        raise ValueError("quote request credits do not sum to quote_plan quote_credits")

    month_index = len(monthly) if monthly else 1

    def ensure_month(index: int) -> dict[str, Any]:
        while len(monthly) < index:
            next_month = len(monthly) + 1
            monthly.append({
                "month_index": next_month,
                "source_credits": 0,
                "source_detail_matches": 0,
                "source_get_game_calls": 0,
                "source_metadata_credits": 0,
                "schedule_discovery_calls": 0,
                "schedule_discovery_credits": 0,
                "get_odds_calls": 0,
                "get_odds_single_game_calls": 0,
                "get_odds_date_batch_calls": 0,
                "get_odds_target_quotes": 0,
                "get_odds_quote_credits": 0,
                "quote_requests": [],
            })
        return monthly[index - 1]

    def allocate(cost: int) -> dict[str, Any]:
        nonlocal month_index
        if type(cost) is not int or cost <= 0 or cost > allowance:
            raise ValueError("an atomic schedule/quote request must fit the monthly allowance")
        while True:
            batch = ensure_month(month_index)
            used = (
                batch["source_credits"]
                + batch["schedule_discovery_credits"]
                + batch["get_odds_quote_credits"]
            )
            if allowance - used >= cost:
                return batch
            month_index += 1

    schedule_discovery_credits = schedule_discovery_pages * LIST_GAMES_CREDITS
    for _ in range(schedule_discovery_pages):
        batch = allocate(LIST_GAMES_CREDITS)
        batch["schedule_discovery_calls"] += 1
        batch["schedule_discovery_credits"] += LIST_GAMES_CREDITS

    allocated_quote_credits = 0
    allocated_target_count = 0
    for request in quote_requests:
        if not isinstance(request, Mapping):
            raise ValueError("quote request must be an object")
        mode = request.get("request_mode")
        target_ids = request.get("target_game_ids")
        if not isinstance(target_ids, Sequence) or isinstance(target_ids, (str, bytes)) or not target_ids:
            raise ValueError("quote request target_game_ids must be a non-empty sequence")
        if mode == "single_game":
            if len(target_ids) != 1 or request.get("credits") != GET_ODDS_SINGLE_GAME_CREDITS:
                raise ValueError("single-game quote request must contain one target and cost five credits")
        elif mode == "date_batch":
            day_count = request.get("day_count")
            provider_count = request.get("provider_match_count")
            if (
                type(day_count) is not int or not 1 <= day_count <= GET_ODDS_MAX_DAYS_PER_RANGE
                or type(provider_count) is not int
                or not len(target_ids) <= provider_count <= GET_ODDS_MAX_MATCHES_PER_PAGE
                or request.get("credits") != GET_ODDS_DAY_CREDITS * day_count
            ):
                raise ValueError("date-batch quote request violates the frozen day/page/credit limits")
        else:
            raise ValueError("quote request mode must be single_game or date_batch")
        cost = request.get("credits")
        batch = allocate(cost)
        batch["get_odds_calls"] += 1
        batch["get_odds_quote_credits"] += cost
        batch["get_odds_target_quotes"] += len(target_ids)
        if mode == "single_game":
            batch["get_odds_single_game_calls"] += 1
        else:
            batch["get_odds_date_batch_calls"] += 1
        batch["quote_requests"].append({
            "request_mode": mode,
            "date": request.get("date"),
            "end_date": request.get("end_date"),
            "target_game_ids": list(target_ids),
            "credits": cost,
        })
        allocated_quote_credits += cost
        allocated_target_count += len(target_ids)

    if allocated_quote_credits != quote_credits or allocated_target_count != target_quote_count:
        raise ValueError("allocated get_odds requests do not match the quote plan totals")

    combined_batches = []
    for batch in monthly:
        total = (
            batch["source_credits"]
            + batch["schedule_discovery_credits"]
            + batch["get_odds_quote_credits"]
        )
        combined_batches.append({
            **batch,
            "total_credits": total,
            "remaining_credits": allowance - total,
            "remaining_credits_is_nominal_only": True,
        })

    total_months = len(combined_batches)
    return {
        **_credit_period_metadata(),
        "schema_version": 1,
        "endpoint": "POST /v1/get_odds",
        "source_total_credits": source_total,
        "schedule_discovery_pages": schedule_discovery_pages,
        "schedule_discovery_credits": schedule_discovery_credits,
        "target_quote_count": target_quote_count,
        "target_quote_days": quote_plan.get("target_quote_days"),
        "get_odds_calls": quote_plan.get("quote_http_calls"),
        "get_odds_single_game_calls": quote_plan.get("single_game_calls"),
        "get_odds_date_batch_calls": quote_plan.get("date_batch_calls"),
        "get_odds_quote_credits": quote_credits,
        "target_quote_endpoint_runtime_authorized": False,
        "eligible_for_prospective_target_quote_capture": False,
        "target_outcomes_read": False,
        "total_credits": source_total + schedule_discovery_credits + quote_credits,
        "monthly_credit_allowance": allowance,
        "prior_account_usage_included": False,
        "actual_remaining_credit_balance_verified": False,
        "provider_quota_preflight_required": True,
        "provider_calls_authorized": False,
        "monthly_batches": combined_batches,
        "credit_batch_basis": "SYNTHETIC_500_CREDIT_CAPACITY_BUCKETS_NOT_PROVIDER_TOP_UP_PERIODS",
        "months_needed": total_months,
        "source_capture_completes_before_schedule_and_quote_capture": True,
        "schedule_discovery_completes_before_quote_capture": True,
        "schedule_discovery_starts_after_source_month": len(source_batches),
        "quote_capture_starts_after_source_month": len(source_batches),
        "target_fixture_schedule_independently_verified": False,
        "schedule_counts_attested": False,
        "schedule_counts_supplied": quote_plan.get("scheduled_match_counts_supplied"),
        "schedule_counts_require_server_witness": True,
        "source_before_quote_required": True,
        "schedule_before_quote_required": True,
        "strikerapi_quote_receipts_are_market_anchor": False,
        "market_anchor": "existing project-saved de-vigged market; active_lambda=0",
        "active_lambda": 0.0,
        "shadow_lambda": 1.0,
        "market_anchor_available": False,
        "prospective_evaluation_gate_open": False,
        "target_outcomes_read": False,
        "provider_calls_performed": False,
        "credit_plan_is_execution": False,
        "status": (
            "NO_QUOTES_REQUIRED" if target_quote_count == 0 and schedule_discovery_pages == 0
            else "SCENARIO_ONLY" if total_months <= 1
            else "SCENARIO_ONLY"
        ),
    }


def plan_get_line_at_time_quote_requests(
    target_fixtures: Sequence[Mapping[str, Any]],
    *,
    request_started_at_utc: datetime | str,
) -> dict[str, Any]:
    """Plan one research-only get_line_at_time request per pre-kickoff target.

    The request's `at` value is not the provider's actual `at_time.captured_at`.
    A runtime validator must still prove that every provider capture is strictly
    after the SHA-bound source archive and strictly before scheduled kickoff.
    """
    if not isinstance(target_fixtures, Sequence) or isinstance(target_fixtures, (str, bytes)):
        raise ValueError("target_fixtures must be a sequence")
    request_time = _parse_utc(request_started_at_utc, "request_started_at_utc")
    request_time_text = request_time.isoformat().replace("+00:00", "Z")
    seen_ids: set[str] = set()
    requests: list[dict[str, Any]] = []

    for fixture in target_fixtures:
        if not isinstance(fixture, Mapping):
            raise ValueError("target fixture must be an object")
        game_id = _required_text(fixture.get("game_id"), "target game_id")
        if game_id in seen_ids:
            raise ValueError("duplicate target game IDs are not allowed")
        seen_ids.add(game_id)

        kickoff = _parse_utc(fixture.get("kickoff_utc"), "target kickoff_utc")
        source_captured = _parse_utc(
            fixture.get("source_archive_captured_at_utc"),
            "source_archive_captured_at_utc",
        )
        source_parent_completed = _parse_utc(
            fixture.get("source_parent_completed_at_utc"),
            "source_parent_completed_at_utc",
        )
        source_sha = _required_text(
            fixture.get("source_archive_sha256"),
            "source_archive_sha256",
        ).lower()
        if len(source_sha) != 64 or any(char not in "0123456789abcdef" for char in source_sha):
            raise ValueError("source_archive_sha256 must be a 64-character hexadecimal SHA-256")
        if source_captured > source_parent_completed:
            raise ValueError("source archive capture cannot follow its parent workflow completion")
        if source_parent_completed >= request_time:
            raise ValueError("source parent workflow must complete before the quote request")
        if request_time >= kickoff:
            raise ValueError("quote request time must be strictly before scheduled kickoff")
        source_age = (request_time - source_captured).total_seconds()
        if source_age < 0 or source_age > AT_TIME_SOURCE_MAX_AGE_SECONDS:
            raise ValueError("source archive must be no more than 24 hours old at quote request time")

        request_body = {
            "at": request_time_text,
            "game_id": game_id,
            "league": "seriea",
            "market": "moneyline",
        }
        requests.append({
            "endpoint": "POST /v1/get_line_at_time",
            "request_mode": "single_game",
            "request_body": request_body,
            "target_game_ids": [game_id],
            "credits": GET_LINE_AT_TIME_CREDITS,
            "scheduled_start_utc": kickoff.isoformat().replace("+00:00", "Z"),
            "source_receipt": {
                "source_archive_sha256": source_sha,
                "source_archive_captured_at_utc": source_captured.isoformat().replace("+00:00", "Z"),
                "source_parent_completed_at_utc": source_parent_completed.isoformat().replace("+00:00", "Z"),
            },
            "requested_at_utc": request_time_text,
            "actual_at_time_captured_at_verified": False,
        })

    quote_credits = len(requests) * GET_LINE_AT_TIME_CREDITS
    return {
        **_credit_period_metadata(),
        "schema_version": 1,
        "endpoint": "POST /v1/get_line_at_time",
        "request_started_at_utc": request_time_text,
        "target_quote_count": len(requests),
        "quote_http_calls": len(requests),
        "single_game_calls": len(requests),
        "date_batch_calls": 0,
        "quote_credits": quote_credits,
        "credits_per_call": GET_LINE_AT_TIME_CREDITS,
        "request_mode": "single_game_only",
        "requests": requests,
        "source_before_quote_required": True,
        "source_archive_sha256_bound": True,
        "source_parent_completed_before_request": True,
        "actual_at_time_captured_at_verified": False,
        "at_time_captured_at_verification_required": True,
        "request_time_is_not_provider_capture_time": True,
        "target_fixture_schedule_independently_verified": False,
        "schedule_witness_required": True,
        "target_quote_endpoint_runtime_authorized": False,
        "response_schema_status": "DOCS_OPENAPI_MISMATCH",
        "closing_fields_used": False,
        "target_outcomes_read": False,
        "provider_calls_authorized": False,
        "provider_calls_performed": False,
        "credit_plan_is_execution": False,
        "strikerapi_quote_receipts_are_market_anchor": False,
        "market_anchor_available": False,
        "active_lambda": 0.0,
        "shadow_lambda": 1.0,
        "status": "NO_QUOTES_REQUIRED" if not requests else "SCENARIO_ONLY",
    }


def plan_full_capture_budget_with_get_line_at_time(
    source_plan: Mapping[str, Any],
    quote_plan: Mapping[str, Any],
) -> dict[str, Any]:
    """Allocate approved-candidate at-time quote calls only after source batches.

    This is still an offline scenario. The project rights gate is HOLD, and
    provider calls remain unauthorized until the exact response schema and
    per-bookmaker captured_at are verified.
    """
    if not isinstance(quote_plan, Mapping):
        raise ValueError("quote_plan must be a mapping")
    if quote_plan.get("endpoint") != "POST /v1/get_line_at_time":
        raise ValueError("quote_plan must target POST /v1/get_line_at_time")
    if quote_plan.get("provider_calls_performed") is not False:
        raise ValueError("offline at-time quote planner must not perform provider calls")
    if quote_plan.get("provider_calls_authorized") is not False:
        raise ValueError("at-time quote plan must remain runtime-unauthorized")
    if quote_plan.get("source_before_quote_required") is not True:
        raise ValueError("at-time quote plan must require source-before-quote")
    if quote_plan.get("source_archive_sha256_bound") is not True:
        raise ValueError("at-time quote plan must bind the source archive SHA-256")

    target_count = quote_plan.get("target_quote_count")
    quote_credits = quote_plan.get("quote_credits")
    requests = quote_plan.get("requests")
    if type(target_count) is not int or target_count < 0:
        raise ValueError("at-time quote target count must be a non-negative integer")
    if type(quote_credits) is not int or quote_credits != target_count * GET_LINE_AT_TIME_CREDITS:
        raise ValueError("at-time quote credits must equal five credits per target")
    if not isinstance(requests, Sequence) or isinstance(requests, (str, bytes)):
        raise ValueError("at-time quote requests must be a sequence")
    if len(requests) != target_count:
        raise ValueError("at-time quote request count does not match target count")

    seen_ids: set[str] = set()
    for request in requests:
        if not isinstance(request, Mapping):
            raise ValueError("at-time quote request must be an object")
        if request.get("endpoint") != "POST /v1/get_line_at_time":
            raise ValueError("every quote request must use get_line_at_time")
        if request.get("request_mode") != "single_game" or request.get("credits") != GET_LINE_AT_TIME_CREDITS:
            raise ValueError("get_line_at_time requests must be single-game five-credit calls")
        target_ids = request.get("target_game_ids")
        if not isinstance(target_ids, Sequence) or isinstance(target_ids, (str, bytes)) or len(target_ids) != 1:
            raise ValueError("get_line_at_time request must contain exactly one target game ID")
        game_id = _required_text(target_ids[0], "target game_id")
        if game_id in seen_ids:
            raise ValueError("duplicate target game IDs are not allowed")
        seen_ids.add(game_id)
        body = request.get("request_body")
        if not isinstance(body, Mapping) or set(body) != {"at", "game_id", "league", "market"}:
            raise ValueError("get_line_at_time request body fields differ from the frozen contract")
        if _required_text(body.get("game_id"), "request game_id") != game_id:
            raise ValueError("request game ID differs from target game ID")
        if body.get("league") != "seriea" or body.get("market") != "moneyline":
            raise ValueError("get_line_at_time request must be Serie A moneyline")
        requested_at = _parse_utc(body.get("at"), "request at")
        if requested_at.isoformat().replace("+00:00", "Z") != quote_plan.get("request_started_at_utc"):
            raise ValueError("all at-time requests must use the exact planned request timestamp")
        kickoff = _parse_utc(request.get("scheduled_start_utc"), "scheduled_start_utc")
        source_receipt = request.get("source_receipt")
        if not isinstance(source_receipt, Mapping) or set(source_receipt) != {
            "source_archive_sha256",
            "source_archive_captured_at_utc",
            "source_parent_completed_at_utc",
        }:
            raise ValueError("at-time quote request must bind the exact source receipt")
        digest = _required_text(source_receipt.get("source_archive_sha256"), "source archive SHA-256").lower()
        if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
            raise ValueError("source archive SHA-256 is invalid")
        source_captured = _parse_utc(
            source_receipt.get("source_archive_captured_at_utc"),
            "source_archive_captured_at_utc",
        )
        parent_completed = _parse_utc(
            source_receipt.get("source_parent_completed_at_utc"),
            "source_parent_completed_at_utc",
        )
        if (
            source_captured > parent_completed
            or parent_completed >= requested_at
            or requested_at >= kickoff
            or (requested_at - source_captured).total_seconds() > AT_TIME_SOURCE_MAX_AGE_SECONDS
        ):
            raise ValueError("at-time quote request violates the source-before-quote freshness chronology")

    base = plan_full_capture_budget(
        source_plan,
        target_count,
        get_line_movement_credits=GET_LINE_AT_TIME_CREDITS,
    )
    base.pop("get_line_movement_calls", None)
    base.pop("get_line_movement_credits_per_call", None)
    base.pop("get_line_movement_credits", None)
    base.update({
        "endpoint": "POST /v1/get_line_at_time",
        "get_line_at_time_calls": target_count,
        "get_line_at_time_credits_per_call": GET_LINE_AT_TIME_CREDITS,
        "get_line_at_time_quote_credits": quote_credits,
        "quote_requests": list(requests),
        "quote_request_mode": "single_game_only",
        "date_batch_calls": 0,
        "target_quote_endpoint_runtime_authorized": False,
        "runtime_rights_gate_status": "HOLD",
        "actual_at_time_captured_at_verified": False,
        "at_time_captured_at_verification_required": True,
        "request_time_is_not_provider_capture_time": True,
        "response_schema_status": "DOCS_OPENAPI_MISMATCH",
        "closing_fields_used": False,
        "source_before_quote_required": True,
        "source_archive_sha256_bound": True,
        "target_fixture_schedule_independently_verified": False,
        "schedule_witness_required": True,
        "target_fixture_ids_assumed_preknown": True,
        "target_fixture_discovery_credits_included": False,
        "target_outcomes_read": False,
        "provider_calls_authorized": False,
        "provider_calls_performed": False,
        "strikerapi_quote_receipts_are_market_anchor": False,
        "market_anchor": "existing project-saved de-vigged market; active_lambda=0",
        "market_anchor_available": False,
        "active_lambda": 0.0,
        "shadow_lambda": 1.0,
        "credit_plan_is_execution": False,
    })
    return base
