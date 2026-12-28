"""Offline minimum-call planner for the frozen MARKET_ANCHOR_1X2_V2 inputs.

This module only projects fixture identity metadata and plans get_game calls.
It performs no network, provider, odds, database, or model operation.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from math import ceil
from collections.abc import Mapping, Sequence
import hashlib
import json
from pathlib import Path
from typing import Any

GET_GAME_CREDITS = 5
LIST_GAMES_CREDITS = 2
LIST_GAMES_DEFAULT_PAGE_SIZE = 50
LIST_GAMES_MAX_PAGE_SIZE = 200
GET_GAME_MAX_IDS_PER_REQUEST = 10
GET_LINE_MOVEMENT_CREDITS = 10
GET_LINE_AT_TIME_CREDITS = 5
FREE_MONTHLY_CREDITS = 500
FREE_CREDIT_CYCLE_RULE = "MONTHLY_SIGNUP_ANNIVERSARY_TOP_UP_WITHIN_APPROX_3_DAYS"
FREE_CREDIT_RESET_DELAY_DAYS_APPROX = 3
FREE_CREDIT_TOP_UP_RULE = "TOTAL_BALANCE_TOPPED_UP_TO_500_ONLY_IF_BELOW_500"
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



_SCHEDULED_SUMMARY_FIELDS = frozenset({
    "scope", "games", "goals_per_game", "over_1_5", "over_2_5", "over_3_5",
    "both_teams_scored", "home_win", "draw", "away_win",
})
_SCHEDULED_SUMMARY_METRICS = frozenset({
    "goals_per_game", "over_1_5", "over_2_5", "over_3_5",
    "both_teams_scored", "home_win", "draw", "away_win",
})
_SCHEDULED_OUTCOME_KEYS = frozenset({
    "score", "result", "goals", "home_goals", "away_goals",
    "home_score", "away_score", "home_score_ft", "away_score_ft",
    "scoreline", "outcome", "winner", "winning_team",
})
_SCHEDULED_MARKET_KEYS = frozenset({
    "odds", "prices", "bookmakers", "win_prob", "probabilities",
    "market", "line", "price", "bookmaker", "market_odds",
    "home_odds", "draw_odds", "away_odds", "home_ml", "draw_ml", "away_ml",
    "home_price", "draw_price", "away_price", "win_probability",
    "implied_probability", "implied_probabilities", "fair_probability", "fair_odds",
})
_SCHEDULED_NULL_PLACEHOLDER_PATHS = frozenset({
    "game.result", "game.home.score", "game.away.score",
})
_SCHEDULED_GAME_FIELDS = frozenset({
    "game_id", "season", "stage", "date", "starts_at", "status",
    "status_detail", "home", "away", "result", "neutral_site", "venue",
    "city", "attendance", "updated_at", "shot_coverage",
})
_SCHEDULED_TEAM_FIELDS = frozenset({"team_id", "abbrev", "name", "score"})
_SCHEDULED_SUMMARY_SCOPE = "every final match the filters match, not only this page"


def project_scheduled_fixture_response(
    response_data: Mapping[str, Any],
    *,
    as_of_utc: datetime | str,
) -> list[dict[str, str]]:
    """Project only future fixture identity from an outcome-blind list_games page.

    The provider's list_games response can include an aggregate summary of
    completed matches even when the requested page is for scheduled fixtures.
    Before the protected-outcome gate, a page is accepted only if the
    documented summary is present, has the provider's all-matching-finals scope,
    and proves that its completed-match count and every outcome metric are zero
    or null. The response, game-row and team-row schemas are allowlisted against
    the documented response fields; unknown fields fail closed. Scheduled rows
    must carry documented JSON-null result/score placeholders and null
    attendance/shot-coverage. Any non-null outcome or market field fails closed.
    The function performs no network, persistence, or model operation.
    """
    if not isinstance(response_data, Mapping):
        raise ValueError("list_games response data must be an object")
    allowed_top_level = {"games", "count", "next_offset", "summary"}
    unexpected_top_level = set(response_data) - allowed_top_level
    if unexpected_top_level:
        raise ValueError(
            "list_games response contains unexpected top-level fields: "
            + ", ".join(sorted(str(key) for key in unexpected_top_level))
        )

    games = response_data.get("games")
    if not isinstance(games, Sequence) or isinstance(games, (str, bytes)):
        raise ValueError("list_games response games must be an array")
    if len(games) > LIST_GAMES_MAX_PAGE_SIZE:
        raise ValueError("list_games response exceeds the documented maximum page size")
    count = response_data.get("count")
    if type(count) is not int or count != len(games):
        raise ValueError("list_games response count must equal the page length")
    if "next_offset" in response_data:
        next_offset = response_data.get("next_offset")
        # OpenAPI declares next_offset as number|null; null is the terminal page.
        if next_offset is not None and (type(next_offset) is not int or next_offset < 0):
            raise ValueError("list_games next_offset must be a non-negative integer or null")

    if "summary" not in response_data:
        raise ValueError("list_games response is missing its documented completed-match summary")
    summary = response_data.get("summary")
    if not isinstance(summary, Mapping):
        raise ValueError("list_games summary must be an object")
    if set(summary) != _SCHEDULED_SUMMARY_FIELDS:
        missing = _SCHEDULED_SUMMARY_FIELDS - set(summary)
        unexpected = set(summary) - _SCHEDULED_SUMMARY_FIELDS
        details = []
        if missing:
            details.append("missing: " + ", ".join(sorted(missing)))
        if unexpected:
            details.append("unexpected: " + ", ".join(sorted(str(key) for key in unexpected)))
        raise ValueError("list_games summary schema mismatch; unrecognized fields or missing documented fields (" + "; ".join(details) + ")")
    if summary.get("scope") != _SCHEDULED_SUMMARY_SCOPE:
        raise ValueError("list_games summary scope does not prove all matching completed fixtures are covered")
    if type(summary.get("games")) is not int or summary.get("games") != 0:
        raise ValueError(
            "list_games summary exposes completed matches; scheduled fixture page is outcome-tainted"
        )
    for field in _SCHEDULED_SUMMARY_METRICS:
        value = summary[field]
        if value is not None and not (
            type(value) in (int, float) and value == 0
        ):
            raise ValueError(
                f"list_games summary contains a non-zero outcome metric: {field}"
            )

    as_of = _parse_utc(as_of_utc, "as_of_utc")
    projected: list[dict[str, str]] = []
    seen_game_ids: set[str] = set()
    seen_fixture_ids: set[tuple[str, str, str]] = set()
    seen_fixture_name_ids: set[tuple[str, str, str]] = set()

    def reject_outcome_or_market_fields(value: Any, path: str) -> None:
        if isinstance(value, Mapping):
            for key, child in value.items():
                if not isinstance(key, str):
                    raise ValueError("list_games row contains a non-string field name")
                normalized = key.strip().casefold()
                child_path = f"{path}.{key}"
                if normalized in _SCHEDULED_MARKET_KEYS:
                    raise ValueError(
                        f"list_games scheduled page contains forbidden market field: {child_path}"
                    )
                if normalized in _SCHEDULED_OUTCOME_KEYS:
                    if (
                        child_path in _SCHEDULED_NULL_PLACEHOLDER_PATHS
                        and child is None
                    ):
                        continue
                    raise ValueError(
                        f"list_games scheduled page contains forbidden outcome field: {child_path}"
                    )
                reject_outcome_or_market_fields(child, child_path)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                reject_outcome_or_market_fields(child, f"{path}[{index}]")

    for index, row in enumerate(games):
        if not isinstance(row, Mapping):
            raise ValueError(f"list_games games[{index}] must be an object")
        reject_outcome_or_market_fields(row, "game")
        unexpected_row_fields = set(row) - _SCHEDULED_GAME_FIELDS
        if unexpected_row_fields:
            raise ValueError(
                f"list_games games[{index}] has undocumented fields: "
                + ", ".join(sorted(str(key) for key in unexpected_row_fields))
            )

        if "result" not in row or row.get("result") is not None:
            raise ValueError("scheduled fixture result must be the documented JSON null placeholder")
        home = row.get("home")
        away = row.get("away")
        if not isinstance(home, Mapping) or not isinstance(away, Mapping):
            raise ValueError("scheduled fixture requires documented home and away team objects")
        for side, team in (("home", home), ("away", away)):
            unexpected_team_fields = set(team) - _SCHEDULED_TEAM_FIELDS
            if unexpected_team_fields:
                raise ValueError(
                    f"scheduled fixture {side} team has undocumented fields: "
                    + ", ".join(sorted(str(key) for key in unexpected_team_fields))
                )
            abbreviation = team.get("abbrev")
            if not isinstance(abbreviation, str) or not abbreviation.strip():
                raise ValueError(
                    f"scheduled fixture {side} team abbreviation must be a non-empty string"
                )
        if (
            "score" not in home
            or "score" not in away
            or home.get("score") is not None
            or away.get("score") is not None
        ):
            raise ValueError("scheduled fixture home/away scores must be documented JSON null placeholders")
        for field in ("neutral_site", "attendance", "shot_coverage"):
            if field not in row or row[field] is not None:
                raise ValueError(
                    f"scheduled fixture {field} must be present as a documented JSON null placeholder"
                )

        metadata = project_game_metadata(row)
        metadata["home_team_abbrev"] = home["abbrev"].strip()
        metadata["away_team_abbrev"] = away["abbrev"].strip()
        if metadata["status"] != "scheduled":
            raise ValueError("list_games fixture page must contain scheduled rows only")
        if metadata["stage"] != "regular season":
            raise ValueError("list_games fixture page must contain Serie A regular-season rows only")
        if not metadata["season"].isdigit():
            raise ValueError("list_games Serie A season must be a numeric start year")
        if (
            metadata["home_team_id"] == metadata["away_team_id"]
            or metadata["home_team_name"].casefold() == metadata["away_team_name"].casefold()
        ):
            raise ValueError("list_games fixture cannot have identical home and away team identities")
        kickoff = _parse_utc(metadata["kickoff_utc"], "scheduled kickoff")
        if kickoff <= as_of:
            raise ValueError("scheduled fixture kickoff must be strictly after the planning clock")

        game_id = metadata["game_id"]
        fixture_identity = (
            metadata["match_date"],
            metadata["home_team_id"],
            metadata["away_team_id"],
        )
        fixture_name_identity = (
            metadata["match_date"],
            metadata["home_team_name"].casefold(),
            metadata["away_team_name"].casefold(),
        )
        if game_id in seen_game_ids:
            raise ValueError("list_games scheduled page contains duplicate game IDs")
        if fixture_identity in seen_fixture_ids or fixture_name_identity in seen_fixture_name_ids:
            raise ValueError("list_games scheduled page contains duplicate fixture identities")
        seen_game_ids.add(game_id)
        seen_fixture_ids.add(fixture_identity)
        seen_fixture_name_ids.add(fixture_name_identity)
        projected.append(metadata)

    return sorted(
        projected,
        key=lambda item: (item["kickoff_utc"], item["game_id"]),
    )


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


def _nominal_credit_batches(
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
    batches = _nominal_credit_batches(
        required_ids,
        metadata_credits=metadata_cost,
        monthly_credit_allowance=monthly_credit_allowance,
        get_game_credits=get_game_credits,
    )
    for batch in batches:
        batch["batch_index"] = batch["month_index"]
        batch["batch_period_semantics"] = "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS"
        batch["provider_credit_period_verified"] = False
    return {
        "schema_version": 3,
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
        "credit_batch_semantics": "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
        "credit_batches_needed_at_nominal_500_credit_ceiling": len(batches),
        "provider_credit_cycle_boundaries_verified": False,
        "provider_credit_cycle_rule_verified": True,
        "provider_credit_cycle_rule": FREE_CREDIT_CYCLE_RULE,
        "provider_credit_reset_delay_days_approx": FREE_CREDIT_RESET_DELAY_DAYS_APPROX,
        "provider_credit_top_up_rule": FREE_CREDIT_TOP_UP_RULE,
        "provider_free_credit_requires_verified_email": True,
        "provider_free_credit_requires_no_active_or_past_due_paid_subscription": True,
        "provider_top_up_counts_plan_and_wallet_balance": True,
        "provider_free_credit_eligibility_verified": False,
        "account_signup_anniversary_verified": False,
        "actual_remaining_credit_balance_verified": False,
        "free_allowance_feasibility": "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
        "status": (
            "METADATA_COST_NOT_INCLUDED" if not metadata_discovery_included
            else "NO_CALLS_REQUIRED" if not batches
            else "CREDIT_CYCLE_UNVERIFIED"
        ),
        "get_events_calls": 0,
        "provider_calls_performed": False,
        "odds_fields_projected": False,
        "model_contract_changed": False,
        "target_outcomes_read": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
    }


def plan_full_capture_budget(
    source_plan: Mapping[str, Any],
    target_quote_count: int,
    *,
    get_line_movement_credits: int = GET_LINE_MOVEMENT_CREDITS,
    target_fixture_discovery_calls: int = 0,
    list_games_credits: int = LIST_GAMES_CREDITS,
) -> dict[str, Any]:
    """Plan one source-fresh batch: source, scheduled-ID discovery, then quotes.

    A source archive must be completed before its quote and be no more than
    24 hours old at quote time. Therefore one source+discovery+quote batch must
    fit under the published nominal 500-credit ceiling. The provider reset
    boundary and prior account usage are unknown; this is not proof of a free
    billing period. The planner refuses to split one fresh source batch.
    """
    if not isinstance(source_plan, Mapping):
        raise ValueError("source_plan must be a mapping")
    if type(target_quote_count) is not int or target_quote_count < 0:
        raise ValueError("target_quote_count must be a non-negative integer")
    if type(get_line_movement_credits) is not int or get_line_movement_credits <= 0:
        raise ValueError("get_line_movement_credits must be a positive integer")
    if type(target_fixture_discovery_calls) is not int or target_fixture_discovery_calls < 0:
        raise ValueError("target_fixture_discovery_calls must be a non-negative integer")
    if type(list_games_credits) is not int or list_games_credits <= 0:
        raise ValueError("list_games_credits must be a positive integer")
    if target_fixture_discovery_calls and target_quote_count == 0:
        raise ValueError("scheduled fixture discovery requires at least one target quote")
    if target_quote_count == 0:
        # A zero-quote plan is a true no-op: do not price historical catalog
        # discovery or create a source-capture period when no target cohort exists.
        return {
            "schema_version": 4,
            "fixture_count": 0,
            "source_total_credits": 0,
            "target_fixture_discovery_calls": 0,
            "target_fixture_discovery_credits_per_call": list_games_credits,
            "target_fixture_discovery_credits": 0,
            "target_fixture_discovery_credits_included": False,
            "target_fixture_discovery_endpoint": None,
            "target_fixture_discovery_status_filter": None,
            "target_fixture_discovery_projection": None,
            "target_fixture_discovery_response_outcome_fields_used": False,
            "target_fixture_discovery_response_market_fields_used": False,
            "target_fixture_discovery_execution": False,
            "target_fixture_discovery_before_quote_capture": False,
            "target_quote_count": 0,
            "get_line_movement_calls": 0,
            "get_line_movement_credits_per_call": get_line_movement_credits,
            "get_line_movement_credits": 0,
            "total_credits": 0,
            "monthly_credit_allowance": FREE_MONTHLY_CREDITS,
            "monthly_batches": [],
            "credit_batch_estimates": [],
            "credit_batches_needed": 0,
            "credit_batch_semantics": "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
            "provider_credit_cycle_boundaries_verified": False,
            "provider_credit_cycle_rule_verified": True,
            "provider_credit_cycle_rule": FREE_CREDIT_CYCLE_RULE,
            "provider_credit_reset_delay_days_approx": FREE_CREDIT_RESET_DELAY_DAYS_APPROX,
            "provider_credit_top_up_rule": FREE_CREDIT_TOP_UP_RULE,
            "provider_free_credit_requires_verified_email": True,
            "provider_free_credit_requires_no_active_or_past_due_paid_subscription": True,
            "provider_top_up_counts_plan_and_wallet_balance": True,
            "provider_free_credit_eligibility_verified": False,
            "account_signup_anniversary_verified": False,
            "actual_remaining_credit_balance_verified": False,
            "free_allowance_feasibility": "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
            "source_capture_freshness_window_hours": 24,
            "source_and_quote_batch_under_nominal_500_credit_ceiling": False,
            "source_capture_completes_before_fixture_discovery": False,
            "source_capture_completes_before_quote_capture": False,
            "quote_capture_starts_after_source_month": None,
            "quote_capture_starts_after_target_discovery_month": None,
            "source_before_quote_runtime_verified": False,
            "credit_plan_is_execution": False,
            "target_fixture_ids_assumed_preknown_for_credit_math": False,
            "target_fixture_schedule_independently_verified": False,
            "source_before_quote_required": True,
            "strikerapi_quote_receipts_are_market_anchor": False,
            "market_anchor": "existing project-saved de-vigged market; active_lambda=0",
            "shadow_lambda": 1.0,
            "prospective_evaluation_gate_open": False,
            "provider_calls_performed": False,
            "status": "NO_QUOTES_REQUIRED",
        }
    if source_plan.get("metadata_discovery_included") is not True:
        raise ValueError("combined budget requires complete list_games metadata discovery")
    if source_plan.get("history_catalog_complete") is not True:
        raise ValueError("combined budget requires a complete frozen history catalog")
    if source_plan.get("provider_calls_performed") is not False:
        raise ValueError("offline budget planner must not perform provider calls")

    fixture_count = source_plan.get("fixture_count")
    if type(fixture_count) is not int or fixture_count != target_quote_count:
        raise ValueError("source plan fixture_count must equal target_quote_count")

    allowance = source_plan.get("monthly_credit_allowance")
    source_total = source_plan.get("total_credits")
    if type(allowance) is not int or allowance <= 0:
        raise ValueError("source plan monthly_credit_allowance must be a positive integer")
    if type(source_total) is not int or source_total < 0:
        raise ValueError("source plan total_credits must be a non-negative integer")
    if target_quote_count and allowance < get_line_movement_credits:
        raise ValueError("monthly allowance cannot cover one quote call")
    if target_fixture_discovery_calls and allowance < list_games_credits:
        raise ValueError("monthly allowance cannot cover one scheduled fixture discovery call")

    source_batches = source_plan.get("monthly_batches")
    if not isinstance(source_batches, Sequence) or isinstance(source_batches, (str, bytes)):
        raise ValueError("source plan credit-batch list must be a sequence")
    source_credit_sum = 0
    source_detail_matches = 0
    source_get_game_calls = 0
    source_metadata_credits = 0
    for expected_batch, batch in enumerate(source_batches, start=1):
        if not isinstance(batch, Mapping):
            raise ValueError("source credit batch must be an object")
        if batch.get("batch_index", batch.get("month_index")) != expected_batch:
            raise ValueError("source credit batch indexes must be consecutive from one")
        credits = batch.get("credits")
        if type(credits) is not int or credits < 0 or credits > allowance:
            raise ValueError("source batch credits must fit the nominal 500-credit ceiling")
        detail_matches = batch.get("match_count", batch.get("detail_matches", 0))
        metadata_credits = batch.get("metadata_credits", 0)
        get_game_calls = batch.get("get_game_calls", 0)
        if any(type(value) is not int or value < 0 for value in (detail_matches, metadata_credits, get_game_calls)):
            raise ValueError("source month counters must be non-negative integers")
        source_credit_sum += credits
        source_detail_matches += detail_matches
        source_metadata_credits += metadata_credits
        source_get_game_calls += get_game_calls

    if source_credit_sum != source_total:
        raise ValueError("source batch credits do not sum to source plan total_credits")
    if target_quote_count and (source_total == 0 or not source_batches):
        raise ValueError("non-zero quote cohort requires captured source detail batches")
    if source_total > allowance or len(source_batches) > 1:
        raise ValueError(
            "source capture exceeds the nominal 500-credit ceiling or needs multiple source batches; "
            "one fresh source archive cannot be split across batches; split target fixtures"
        )

    discovery_credits = target_fixture_discovery_calls * list_games_credits
    quote_credits = target_quote_count * get_line_movement_credits
    total_credits = source_total + discovery_credits + quote_credits
    if total_credits > allowance:
        raise ValueError(
            "combined source, scheduled fixture discovery and quote batch exceeds the nominal 500-credit ceiling; "
            "do not reallocate to paid usage; split target fixtures"
        )

    credit_batches = []
    if total_credits:
        credit_batches.append({
            "batch_index": 1,
            "month_index": 1,
            "source_credits": source_total,
            "source_detail_matches": source_detail_matches,
            "source_get_game_calls": source_get_game_calls,
            "source_metadata_credits": source_metadata_credits,
            "target_fixture_discovery_calls": target_fixture_discovery_calls,
            "target_fixture_discovery_credits": discovery_credits,
            "quote_calls": target_quote_count,
            "quote_credits": quote_credits,
            "total_credits": total_credits,
            "remaining_credits": allowance - total_credits,
            "remaining_credits_is_nominal_only": True,
            "batch_period_semantics": "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
            "provider_credit_period_verified": False,
        })

    return {
        "schema_version": 4,
        "fixture_count": fixture_count,
        "source_total_credits": source_total,
        "target_fixture_discovery_calls": target_fixture_discovery_calls,
        "target_fixture_discovery_credits_per_call": list_games_credits,
        "target_fixture_discovery_credits": discovery_credits,
        "target_fixture_discovery_credits_included": target_fixture_discovery_calls > 0,
        "target_fixture_discovery_endpoint": "list_games" if target_fixture_discovery_calls else None,
        "target_fixture_discovery_status_filter": "scheduled" if target_fixture_discovery_calls else None,
        "target_fixture_discovery_projection": (
            "fixture identity/time/status only; do not use score/result/summary/odds/probabilities"
            if target_fixture_discovery_calls else None
        ),
        "target_fixture_discovery_response_outcome_fields_used": False,
        "target_fixture_discovery_response_market_fields_used": False,
        "target_fixture_discovery_execution": False,
        "target_fixture_discovery_before_quote_capture": target_fixture_discovery_calls > 0,
        "target_quote_count": target_quote_count,
        "get_line_movement_calls": target_quote_count,
        "get_line_movement_credits_per_call": get_line_movement_credits,
        "get_line_movement_credits": quote_credits,
        "total_credits": total_credits,
        "monthly_credit_allowance": allowance,
        "monthly_batches": credit_batches,
        "credit_batch_estimates": credit_batches,
        "credit_batches_needed": len(credit_batches),
        "credit_batch_semantics": "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
        "provider_credit_cycle_boundaries_verified": False,
        "provider_credit_cycle_rule_verified": True,
        "provider_credit_cycle_rule": FREE_CREDIT_CYCLE_RULE,
        "provider_credit_reset_delay_days_approx": FREE_CREDIT_RESET_DELAY_DAYS_APPROX,
        "provider_credit_top_up_rule": FREE_CREDIT_TOP_UP_RULE,
        "provider_free_credit_requires_verified_email": True,
        "provider_free_credit_requires_no_active_or_past_due_paid_subscription": True,
        "provider_top_up_counts_plan_and_wallet_balance": True,
        "provider_free_credit_eligibility_verified": False,
        "account_signup_anniversary_verified": False,
        "actual_remaining_credit_balance_verified": False,
        "free_allowance_feasibility": "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
        "source_capture_freshness_window_hours": 24,
        "source_and_quote_batch_under_nominal_500_credit_ceiling": total_credits <= allowance,
        "source_capture_completes_before_fixture_discovery": target_fixture_discovery_calls > 0,
        "source_capture_completes_before_quote_capture": True,
        "quote_capture_starts_after_source_month": 1 if target_quote_count else None,
        "quote_capture_starts_after_target_discovery_month": 1 if target_fixture_discovery_calls else None,
        "source_before_quote_runtime_verified": False,
        "credit_plan_is_execution": False,
        "target_fixture_ids_assumed_preknown_for_credit_math": target_fixture_discovery_calls == 0,
        "target_fixture_schedule_independently_verified": False,
        "source_before_quote_required": True,
        "strikerapi_quote_receipts_are_market_anchor": False,
        "market_anchor": "existing project-saved de-vigged market; active_lambda=0",
        "shadow_lambda": 1.0,
        "prospective_evaluation_gate_open": False,
        "provider_calls_performed": False,
        "status": "NO_QUOTES_REQUIRED" if target_quote_count == 0 else "CREDIT_CYCLE_UNVERIFIED",
    }



def plan_at_time_capture_budget(
    source_plan: Mapping[str, Any],
    target_quote_count: int,
    *,
    target_fixture_discovery_calls: int = 0,
    list_games_credits: int = LIST_GAMES_CREDITS,
) -> dict[str, Any]:
    """Plan one source-fresh batch using the 5-credit get_line_at_time endpoint.

    This reuses the same strict source/catalog/24-hour batch checks as the
    get_line_movement planner, but keeps endpoint-specific call and credit
    fields explicit. It is arithmetic only: no provider request or quote read.
    """
    plan = plan_full_capture_budget(
        source_plan,
        target_quote_count,
        get_line_movement_credits=GET_LINE_AT_TIME_CREDITS,
        target_fixture_discovery_calls=target_fixture_discovery_calls,
        list_games_credits=list_games_credits,
    )
    quote_credits = target_quote_count * GET_LINE_AT_TIME_CREDITS
    plan["quote_endpoint"] = "get_line_at_time"
    plan["quote_method"] = "POST"
    plan["quote_api_path"] = "/v1/get_line_at_time"
    plan["quote_credits_per_call"] = GET_LINE_AT_TIME_CREDITS
    plan["quote_credits"] = quote_credits
    plan["get_line_at_time_calls"] = target_quote_count
    plan["get_line_at_time_credits_per_call"] = GET_LINE_AT_TIME_CREDITS
    plan["get_line_at_time_credits"] = quote_credits
    plan["get_line_movement_calls"] = 0
    plan["get_line_movement_credits_per_call"] = GET_LINE_MOVEMENT_CREDITS
    plan["get_line_movement_credits"] = 0
    plan["quote_receipt_eligible_for_evaluation"] = False
    plan["quote_receipts_are_market_anchor"] = False
    for batch in plan.get("monthly_batches", []):
        if isinstance(batch, dict):
            batch["quote_endpoint"] = "get_line_at_time"
    return plan


def plan_at_time_cohort_capture_budget(
    source_plans: Sequence[Mapping[str, Any]],
    *,
    target_fixture_discovery_calls_per_batch: int = 1,
    list_games_credits: int = LIST_GAMES_CREDITS,
) -> dict[str, Any]:
    """Pack independent source-first batches using 5-credit at-time quote calls.

    This is the cohort counterpart to plan_at_time_capture_budget. It preserves
    each batch's source freshness and monthly boundary, but labels the quote
    endpoint explicitly so movement-feed costs cannot leak into the at-time plan.
    The function is arithmetic only and never calls a provider.
    """
    plan = plan_cohort_capture_budget(
        source_plans,
        target_fixture_discovery_calls_per_batch=target_fixture_discovery_calls_per_batch,
        get_line_movement_credits=GET_LINE_AT_TIME_CREDITS,
        list_games_credits=list_games_credits,
    )
    plan["quote_endpoint"] = "get_line_at_time"
    plan["quote_method"] = "POST"
    plan["quote_api_path"] = "/v1/get_line_at_time"
    plan["quote_credits_per_call"] = GET_LINE_AT_TIME_CREDITS
    plan["get_line_at_time_calls"] = plan["target_event_count"]
    plan["get_line_at_time_credits_per_call"] = GET_LINE_AT_TIME_CREDITS
    plan["get_line_at_time_credits"] = sum(
        month["quote_credits"] for month in plan.get("monthly_batches", [])
    )
    plan["get_line_movement_calls"] = 0
    plan["get_line_movement_credits_per_call"] = GET_LINE_MOVEMENT_CREDITS
    plan["get_line_movement_credits"] = 0
    plan["quote_receipt_eligible_for_evaluation"] = False
    plan["quote_receipts_are_market_anchor"] = False
    plan["market_anchor"] = "existing project-saved de-vigged market; active_lambda=0"
    plan["shadow_lambda"] = 1.0
    for batch in plan.get("batch_plans", []):
        if not isinstance(batch, dict):
            continue
        batch["quote_endpoint"] = "get_line_at_time"
        batch["quote_method"] = "POST"
        batch["quote_api_path"] = "/v1/get_line_at_time"
        batch["quote_credits_per_call"] = GET_LINE_AT_TIME_CREDITS
        batch["get_line_at_time_calls"] = batch["fixture_count"]
        batch["get_line_at_time_credits_per_call"] = GET_LINE_AT_TIME_CREDITS
        batch["get_line_at_time_credits"] = batch["get_line_movement_credits"]
        batch["get_line_movement_calls"] = 0
        batch["get_line_movement_credits_per_call"] = GET_LINE_MOVEMENT_CREDITS
        batch["get_line_movement_credits"] = 0
        batch["quote_receipt_eligible_for_evaluation"] = False
        batch["quote_receipts_are_market_anchor"] = False
        for month in batch.get("monthly_batches", []):
            if isinstance(month, dict):
                month["quote_endpoint"] = "get_line_at_time"
    for month in plan.get("monthly_batches", []):
        if not isinstance(month, dict):
            continue
        month["quote_endpoint"] = "get_line_at_time"
        month["get_line_at_time_calls"] = month["quote_calls"]
        month["get_line_at_time_credits_per_call"] = GET_LINE_AT_TIME_CREDITS
        month["get_line_at_time_credits"] = month["quote_credits"]
        month["get_line_movement_calls"] = 0
        month["get_line_movement_credits"] = 0
    return plan



def bind_at_time_quote_fixture_identity(
    source_fixture: Mapping[str, Any],
    scheduled_fixture: Mapping[str, Any],
) -> dict[str, Any]:
    """Derive at-time quote abbreviations from an outcome-blind fixture projection.

    source_fixture must come from the already re-verified private source receipt.
    scheduled_fixture must be one row returned by project_scheduled_fixture_response
    after the caller has authenticated the exact list_games response bytes and
    their SHA/witness. This pure helper does not authenticate either external
    bundle, perform network I/O, or make a quote evaluation-eligible.
    """
    source_fields = {"game_id", "home_team_id", "away_team_id", "kickoff_utc"}
    projection_fields = {
        "game_id", "season", "kickoff_utc", "match_date", "status", "stage",
        "home_team_id", "away_team_id", "home_team_name", "away_team_name",
        "home_team_abbrev", "away_team_abbrev",
    }
    if not isinstance(source_fixture, Mapping) or set(source_fixture) != source_fields:
        raise ValueError("verified source fixture must contain exactly the four target identity fields")
    if not isinstance(scheduled_fixture, Mapping) or set(scheduled_fixture) != projection_fields:
        raise ValueError("scheduled fixture must be the exact outcome-blind identity projection")

    source_identity = {
        "game_id": _required_text(source_fixture.get("game_id"), "source game_id"),
        "home_team_id": _required_text(source_fixture.get("home_team_id"), "source home_team_id"),
        "away_team_id": _required_text(source_fixture.get("away_team_id"), "source away_team_id"),
        "kickoff_utc": _parse_utc(source_fixture.get("kickoff_utc"), "source kickoff_utc").isoformat(),
    }
    projected_identity = {
        "game_id": _required_text(scheduled_fixture.get("game_id"), "fixture game_id"),
        "home_team_id": _required_text(scheduled_fixture.get("home_team_id"), "fixture home_team_id"),
        "away_team_id": _required_text(scheduled_fixture.get("away_team_id"), "fixture away_team_id"),
        "kickoff_utc": _parse_utc(scheduled_fixture.get("kickoff_utc"), "fixture kickoff_utc").isoformat(),
    }
    if scheduled_fixture.get("status") != "scheduled" or scheduled_fixture.get("stage") != "regular season":
        raise ValueError("at-time quote identity requires a scheduled regular-season fixture")
    if source_identity != projected_identity:
        raise ValueError("verified source target fixture does not match the outcome-blind fixture projection")

    home_name = _required_text(scheduled_fixture.get("home_team_name"), "home_team_name")
    away_name = _required_text(scheduled_fixture.get("away_team_name"), "away_team_name")
    home_abbrev = scheduled_fixture.get("home_team_abbrev")
    away_abbrev = scheduled_fixture.get("away_team_abbrev")
    if not isinstance(home_abbrev, str) or not home_abbrev.strip():
        raise ValueError("outcome-blind fixture home abbreviation is missing")
    if not isinstance(away_abbrev, str) or not away_abbrev.strip():
        raise ValueError("outcome-blind fixture away abbreviation is missing")
    home_abbrev = home_abbrev.strip()
    away_abbrev = away_abbrev.strip()
    if home_name.casefold() == away_name.casefold() or home_abbrev.casefold() == away_abbrev.casefold():
        raise ValueError("home and away fixture identities must differ")

    identity_payload = {
        **projected_identity,
        "season": _required_text(scheduled_fixture.get("season"), "fixture season"),
        "match_date": _required_text(scheduled_fixture.get("match_date"), "fixture match_date"),
        "stage": "regular season",
        "home_team_name": home_name,
        "away_team_name": away_name,
        "home_team_abbrev": home_abbrev,
        "away_team_abbrev": away_abbrev,
    }
    canonical = json.dumps(
        identity_payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return {
        "game_id": projected_identity["game_id"],
        "expected_home_abbrev": home_abbrev,
        "expected_away_abbrev": away_abbrev,
        "fixture_identity_sha256": hashlib.sha256(canonical).hexdigest(),
        "fixture_identity_payload": identity_payload,
        "fixture_identity_source": "OUTCOME_BLIND_LIST_GAMES_PROJECTION",
        "quote_receipt_eligible_for_evaluation": False,
    }

def plan_source_before_quote_window(
    fixtures: Sequence[Mapping[str, Any]],
    *,
    source_captured_at_utc: Any | None = None,
    provider_lookahead_hours: int = 96,
    max_source_age_hours: int = 24,
) -> dict[str, Any]:
    """Plan a common provider quote window without reading odds or outcomes.

    Only fixture IDs and scheduled kickoff timestamps are used. The optional
    source timestamp is planning input, not a source receipt: SHA verification,
    collector attestation, and actual source-before-quote proof remain separate.
    """
    if not isinstance(fixtures, Sequence) or isinstance(fixtures, (str, bytes)) or not fixtures:
        raise ValueError("fixtures must be a non-empty sequence")
    if type(provider_lookahead_hours) is not int or provider_lookahead_hours <= 0:
        raise ValueError("provider_lookahead_hours must be a positive integer")
    if type(max_source_age_hours) is not int or max_source_age_hours <= 0:
        raise ValueError("max_source_age_hours must be a positive integer")

    seen_ids: set[str] = set()
    fixture_times: list[tuple[str, datetime]] = []
    for fixture in fixtures:
        if not isinstance(fixture, Mapping):
            raise ValueError("fixture schedule row must be an object")
        fixture_id = _required_text(fixture.get("fixture_id"), "fixture_id")
        if fixture_id in seen_ids:
            raise ValueError("duplicate fixture_id in source-before-quote schedule")
        seen_ids.add(fixture_id)
        kickoff = _parse_utc(fixture.get("kickoff_utc"), f"{fixture_id}.kickoff_utc")
        fixture_times.append((fixture_id, kickoff))

    max_age = timedelta(hours=max_source_age_hours)
    lookahead = timedelta(hours=provider_lookahead_hours)
    earliest_kickoff = min(kickoff for _, kickoff in fixture_times)
    common_quote_start = max(kickoff - lookahead for _, kickoff in fixture_times)
    if common_quote_start >= earliest_kickoff:
        raise ValueError("fixture batch has no common provider quote window")

    result: dict[str, Any] = {
        "schema_version": 1,
        "fixture_count": len(fixture_times),
        "fixture_ids_by_kickoff": [
            fixture_id
            for fixture_id, _ in sorted(fixture_times, key=lambda item: (item[1], item[0]))
        ],
        "provider_lookahead_hours": provider_lookahead_hours,
        "max_source_age_hours": max_source_age_hours,
        "common_quote_window_start_utc": common_quote_start.isoformat(),
        "common_quote_window_end_exclusive_utc": earliest_kickoff.isoformat(),
        "common_quote_window_duration_seconds": int(
            (earliest_kickoff - common_quote_start).total_seconds()
        ),
        "source_capture_window_start_inclusive_utc": (
            common_quote_start - max_age
        ).isoformat(),
        "source_capture_window_end_exclusive_utc": earliest_kickoff.isoformat(),
        "source_captured_at_utc": None,
        "source_time_feasible": None,
        "quote_capture_window_start_inclusive_utc": None,
        "quote_capture_window_end_inclusive_utc": None,
        "source_before_quote_runtime_verified": False,
        "source_sha_verified": False,
        "target_fixture_schedule_independently_verified": False,
        "provider_calls_performed": False,
        "target_outcomes_read": False,
        "strikerapi_quote_receipts_are_market_anchor": False,
        "market_anchor": "existing project-saved de-vigged market; active_lambda=0",
        "shadow_lambda": 1.0,
        "prospective_evaluation_gate_open": False,
        "status": "PLANNING_ONLY_NO_SOURCE_RECEIPT",
    }

    if source_captured_at_utc is None:
        return result

    source_at = _parse_utc(source_captured_at_utc, "source_captured_at_utc")
    result["source_captured_at_utc"] = source_at.isoformat()
    if source_at >= earliest_kickoff:
        result["source_time_feasible"] = False
        result["status"] = "SOURCE_AFTER_EARLIEST_KICKOFF"
        return result

    quote_start = max(common_quote_start, source_at + timedelta(microseconds=1))
    quote_end = min(
        earliest_kickoff - timedelta(microseconds=1),
        source_at + max_age,
    )
    if quote_start > quote_end:
        result["source_time_feasible"] = False
        result["status"] = (
            "SOURCE_TOO_OLD_FOR_COMMON_WINDOW"
            if source_at + max_age < common_quote_start
            else "NO_QUOTE_TIME_AFTER_SOURCE"
        )
        return result

    result["source_time_feasible"] = True
    result["quote_capture_window_start_inclusive_utc"] = quote_start.isoformat()
    result["quote_capture_window_end_inclusive_utc"] = quote_end.isoformat()
    result["quote_capture_window_duration_seconds"] = int(
        (quote_end - quote_start).total_seconds()
    )
    result["status"] = "SOURCE_TIME_FEASIBLE"
    return result

def plan_cohort_capture_budget(
    source_plans: Sequence[Mapping[str, Any]],
    *,
    target_fixture_discovery_calls_per_batch: int = 1,
    get_line_movement_credits: int = GET_LINE_MOVEMENT_CREDITS,
    list_games_credits: int = LIST_GAMES_CREDITS,
) -> dict[str, Any]:
    """Pack independent source-before-quote batches under a nominal 500-credit ceiling.

    Each source plan must describe exactly the fixtures quoted in that batch.
    The returned batch count is a credit-packing estimate, not a provider-period
    count: the account reset boundary and prior usage are not verified.
    """
    if not isinstance(source_plans, Sequence) or isinstance(source_plans, (str, bytes)):
        raise ValueError("source_plans must be a sequence")
    if type(target_fixture_discovery_calls_per_batch) is not int or target_fixture_discovery_calls_per_batch < 0:
        raise ValueError("target_fixture_discovery_calls_per_batch must be a non-negative integer")
    if not source_plans:
        return {
            "schema_version": 2,
            "target_event_count": 0,
            "batch_count": 0,
            "total_credits": 0,
            "monthly_credit_allowance": FREE_MONTHLY_CREDITS,
            "credit_batches_needed": 0,
            "monthly_batches": [],
            "credit_batch_estimates": [],
            "credit_batch_semantics": "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
            "provider_credit_cycle_boundaries_verified": False,
            "provider_credit_cycle_rule_verified": True,
            "provider_credit_cycle_rule": FREE_CREDIT_CYCLE_RULE,
            "provider_credit_reset_delay_days_approx": FREE_CREDIT_RESET_DELAY_DAYS_APPROX,
            "provider_credit_top_up_rule": FREE_CREDIT_TOP_UP_RULE,
            "provider_free_credit_requires_verified_email": True,
            "provider_free_credit_requires_no_active_or_past_due_paid_subscription": True,
            "provider_top_up_counts_plan_and_wallet_balance": True,
            "provider_free_credit_eligibility_verified": False,
            "account_signup_anniversary_verified": False,
            "actual_remaining_credit_balance_verified": False,
            "free_allowance_feasibility": "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
            "source_capture_freshness_window_hours": 24,
            "each_batch_under_nominal_500_credit_ceiling": True,
            "source_before_quote_runtime_verified": False,
            "credit_plan_is_execution": False,
            "provider_calls_performed": False,
            "target_outcomes_read": False,
            "prospective_evaluation_gate_open": False,
            "status": "NO_BATCHES",
        }

    batch_plans: list[dict[str, Any]] = []
    allowance: int | None = None
    for source_plan in source_plans:
        if not isinstance(source_plan, Mapping):
            raise ValueError("each source plan must be a mapping")
        fixture_count = source_plan.get("fixture_count")
        if type(fixture_count) is not int or fixture_count <= 0:
            raise ValueError("each cohort source plan must contain a positive fixture_count")
        batch_plan = plan_full_capture_budget(
            source_plan,
            fixture_count,
            get_line_movement_credits=get_line_movement_credits,
            target_fixture_discovery_calls=target_fixture_discovery_calls_per_batch,
            list_games_credits=list_games_credits,
        )
        batch_allowance = batch_plan["monthly_credit_allowance"]
        if allowance is None:
            allowance = batch_allowance
        elif allowance != batch_allowance:
            raise ValueError("all cohort source plans must use the same monthly credit allowance")
        batch_plans.append(batch_plan)

    monthly: list[dict[str, Any]] = []
    for batch_index, batch_plan in enumerate(batch_plans, start=1):
        batch_total = batch_plan["total_credits"]
        if not monthly or monthly[-1]["total_credits"] + batch_total > allowance:
            monthly.append({
                "batch_index": len(monthly) + 1,
                "month_index": len(monthly) + 1,
                "batch_indices": [],
                "batch_period_semantics": "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
                "provider_credit_period_verified": False,
                "target_events": 0,
                "source_credits": 0,
                "target_fixture_discovery_calls": 0,
                "target_fixture_discovery_credits": 0,
                "quote_calls": 0,
                "quote_credits": 0,
                "total_credits": 0,
            })
        month = monthly[-1]
        month["batch_indices"].append(batch_index)
        month["target_events"] += batch_plan["fixture_count"]
        month["source_credits"] += batch_plan["source_total_credits"]
        month["target_fixture_discovery_calls"] += batch_plan["target_fixture_discovery_calls"]
        month["target_fixture_discovery_credits"] += batch_plan["target_fixture_discovery_credits"]
        month["quote_calls"] += batch_plan["get_line_movement_calls"]
        month["quote_credits"] += batch_plan["get_line_movement_credits"]
        month["total_credits"] += batch_total

    for month in monthly:
        month["remaining_credits"] = allowance - month["total_credits"]

    return {
        "schema_version": 2,
        "target_event_count": sum(plan["fixture_count"] for plan in batch_plans),
        "batch_count": len(batch_plans),
        "total_credits": sum(plan["total_credits"] for plan in batch_plans),
        "monthly_credit_allowance": allowance,
        "credit_batches_needed": len(monthly),
        "monthly_batches": monthly,
        "credit_batch_estimates": monthly,
        "credit_batch_semantics": "NOMINAL_500_CREDIT_CEILING_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
        "provider_credit_cycle_boundaries_verified": False,
        "provider_credit_cycle_rule_verified": True,
        "provider_credit_cycle_rule": FREE_CREDIT_CYCLE_RULE,
        "provider_credit_reset_delay_days_approx": FREE_CREDIT_RESET_DELAY_DAYS_APPROX,
        "provider_credit_top_up_rule": FREE_CREDIT_TOP_UP_RULE,
        "provider_free_credit_requires_verified_email": True,
        "provider_free_credit_requires_no_active_or_past_due_paid_subscription": True,
        "provider_top_up_counts_plan_and_wallet_balance": True,
        "provider_free_credit_eligibility_verified": False,
        "account_signup_anniversary_verified": False,
        "actual_remaining_credit_balance_verified": False,
        "free_allowance_feasibility": "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
        "source_capture_freshness_window_hours": 24,
        "each_batch_under_nominal_500_credit_ceiling": True,
        "source_before_quote_runtime_verified": False,
        "batch_plans": batch_plans,
        "source_before_quote_required": True,
        "credit_plan_is_execution": False,
        "provider_calls_performed": False,
        "target_outcomes_read": False,
        "prospective_evaluation_gate_open": False,
        "status": "CREDIT_CYCLE_UNVERIFIED",
    }
