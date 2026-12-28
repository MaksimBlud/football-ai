"""Offline rolling-cohort planner for source-first StrikerAPI at-time receipts.

This is a budget/timestamp planner only. It never calls StrikerAPI, reads odds,
reads target outcomes, runs V2 inference, writes Supabase, or creates a market
anchor. The runtime source/schedule/quote witnesses remain mandatory.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta, timezone
from math import ceil
from typing import Any

from serie_a_v2_strikerapi_credit_plan import (
    FREE_MONTHLY_CREDITS,
    FREE_CREDIT_CYCLE_RULE,
    FREE_CREDIT_RESET_DELAY_DAYS_APPROX,
    FREE_CREDIT_TOP_UP_RULE,
    GET_GAME_CREDITS,
    GET_GAME_MAX_IDS_PER_REQUEST,
    GET_LINE_AT_TIME_CREDITS,
    LIST_GAMES_CREDITS,
    FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
    FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
    FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
    FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
    verify_original_feature_window_source,
)

MAX_SOURCE_AGE_SECONDS = 24 * 60 * 60
FROZEN_FEATURE_WINDOW = {
    "frozen_team_history_max_matches": 30,
    "overall_mean_windows": [5, 10],
    "target_venue_mean_window": 5,
    "selection_rule": "latest 30 completed league matches per team with UTC match date strictly before the quote snapshot UTC date",
    "detail_selection_rule": "union of the last 10 overall and last 5 target-venue matches, selected only from the frozen 30-match state window",
}


class AtTimeRollingCohortPlanError(ValueError):
    """Unsafe, incomplete, stale or inconsistent rolling-cohort plan input."""


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise AtTimeRollingCohortPlanError(f"{label} must be a non-empty string or integer")
    result = str(value).strip()
    if not result:
        raise AtTimeRollingCohortPlanError(f"{label} must be a non-empty string or integer")
    return result


def _int(value: Any, label: str, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise AtTimeRollingCohortPlanError(f"{label} must be an integer >= {minimum}")
    return value


def _id_list(value: Any, label: str, *, maximum: int | None = None) -> list[str]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise AtTimeRollingCohortPlanError(f"{label} must be a sequence")
    result = [_text(item, f"{label}[{index}]") for index, item in enumerate(value)]
    if len(result) != len(set(result)):
        raise AtTimeRollingCohortPlanError(f"{label} must contain unique IDs")
    if maximum is not None and len(result) > maximum:
        raise AtTimeRollingCohortPlanError(f"{label} exceeds its frozen maximum of {maximum}")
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
            raise AtTimeRollingCohortPlanError(f"{label} must be an ISO-8601 timestamp") from exc
    else:
        raise AtTimeRollingCohortPlanError(f"{label} must be an ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise AtTimeRollingCohortPlanError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _month(value: datetime) -> str:
    return f"{value.year:04d}-{value.month:02d}"


def _require_same_utc_calendar_month_estimate(start: datetime, end: datetime, label: str) -> str:
    first = _month(start)
    if _month(end) != first:
        raise AtTimeRollingCohortPlanError(
            f"{label} must stay within one UTC calendar-month estimate bucket"
        )
    return first


def _validate_source_plan(
    source_plan: Any,
    *,
    window_id: str,
    target_fixtures: list[dict[str, Any]],
    quote_as_of: datetime,
    monthly_credit_allowance: int,
) -> int:
    if not isinstance(source_plan, Mapping):
        raise AtTimeRollingCohortPlanError(f"{window_id}: source_plan must be an object")

    required_true = ("metadata_discovery_included", "history_catalog_complete")
    for field in required_true:
        if source_plan.get(field) is not True:
            raise AtTimeRollingCohortPlanError(f"{window_id}: {field}=true is required")
    required_false = (
        "provider_calls_performed",
        "odds_fields_projected",
        "model_contract_changed",
        "target_outcomes_read",
        "model_inference_performed",
        "market_anchor_available",
    )
    for field in required_false:
        if source_plan.get(field) is not False:
            raise AtTimeRollingCohortPlanError(f"{window_id}: {field}=false is required")

    frozen = {
        "feature_builder_git_blob_sha": FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
        "asof_manifest_git_blob_sha": FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
        "serie_a_runtime_config_git_blob_sha": FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
        "league_runtime_config_git_blob_sha": FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
    }
    for field, expected in frozen.items():
        if source_plan.get(field) != expected:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}: source plan is not pinned to original V2 {field}"
            )
    if source_plan.get("feature_window") != FROZEN_FEATURE_WINDOW:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: feature window differs from original frozen V2"
        )
    if _utc(source_plan.get("as_of_utc"), f"{window_id}.source_plan.as_of_utc") != quote_as_of:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: source plan as-of time must equal quote_as_of_utc"
        )

    fixture_count = _int(source_plan.get("fixture_count"), f"{window_id}.source fixture_count", minimum=1)
    if fixture_count != len(target_fixtures):
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: source fixture_count differs from target fixture count"
        )
    source_fixture_plans = source_plan.get("fixture_plans")
    if not isinstance(source_fixture_plans, Sequence) or isinstance(source_fixture_plans, (str, bytes)):
        raise AtTimeRollingCohortPlanError(f"{window_id}: source fixture_plans must be a sequence")
    if len(source_fixture_plans) != len(target_fixtures):
        raise AtTimeRollingCohortPlanError(f"{window_id}: source fixture_plans are incomplete")

    expected_targets = {row["game_id"]: row["kickoff_utc"] for row in target_fixtures}
    observed_targets: dict[str, datetime] = {}
    all_fixture_required_ids: set[str] = set()
    all_fixture_window_ids: set[str] = set()
    for row in source_fixture_plans:
        if not isinstance(row, Mapping):
            raise AtTimeRollingCohortPlanError(f"{window_id}: source fixture plan must be an object")
        fixture_id = _text(row.get("fixture_id"), f"{window_id}.source fixture_id")
        if fixture_id in observed_targets:
            raise AtTimeRollingCohortPlanError(f"{window_id}: duplicate source fixture plan")
        kickoff = _utc(row.get("kickoff_utc"), f"{window_id}.{fixture_id}.source kickoff")
        feature_as_of = _utc(
            row.get("feature_as_of_utc"), f"{window_id}.{fixture_id}.feature_as_of_utc"
        )
        if feature_as_of != quote_as_of:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}: every frozen feature as-of must equal quote_as_of_utc"
            )

        side_plans: dict[str, dict[str, Any]] = {}
        for role in ("home", "away"):
            side = row.get(role)
            if not isinstance(side, Mapping):
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}: {role} side feature plan is missing"
                )
            team_id = _text(side.get("team_id"), f"{window_id}.{fixture_id}.{role}.team_id")
            team_key = _text(side.get("team_key"), f"{window_id}.{fixture_id}.{role}.team_key")
            window_ids = _id_list(
                side.get("history_window_game_ids"),
                f"{window_id}.{fixture_id}.{role}.history_window_game_ids",
                maximum=30,
            )
            overall_ids = _id_list(
                side.get("overall_feature_game_ids"),
                f"{window_id}.{fixture_id}.{role}.overall_feature_game_ids",
                maximum=10,
            )
            venue_ids = _id_list(
                side.get("target_venue_feature_game_ids"),
                f"{window_id}.{fixture_id}.{role}.target_venue_feature_game_ids",
                maximum=5,
            )
            required_side_ids = _id_list(
                side.get("required_game_ids"),
                f"{window_id}.{fixture_id}.{role}.required_game_ids",
            )
            history_count = _int(
                side.get("history_matches_in_frozen_30_window"),
                f"{window_id}.{fixture_id}.{role}.history_matches_in_frozen_30_window",
            )
            history_shortfall = _int(
                side.get("history_shortfall_to_30"),
                f"{window_id}.{fixture_id}.{role}.history_shortfall_to_30",
            )
            overall_count = _int(
                side.get("overall_matches_in_feature_window"),
                f"{window_id}.{fixture_id}.{role}.overall_matches_in_feature_window",
            )
            venue_history_count = _int(
                side.get("target_venue_matches_in_frozen_30_window"),
                f"{window_id}.{fixture_id}.{role}.target_venue_matches_in_frozen_30_window",
            )
            venue_feature_count = _int(
                side.get("target_venue_matches_in_feature_window"),
                f"{window_id}.{fixture_id}.{role}.target_venue_matches_in_feature_window",
            )
            venue_shortfall = _int(
                side.get("target_venue_shortfall_to_5"),
                f"{window_id}.{fixture_id}.{role}.target_venue_shortfall_to_5",
            )
            if history_count != len(window_ids) or history_shortfall != max(0, 30 - history_count):
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}.{role}: 30-match history counts do not reconcile"
                )
            if overall_count != len(overall_ids) or overall_count != min(10, history_count):
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}.{role}: overall feature IDs do not match the frozen 5/10 windows"
                )
            if venue_history_count > history_count:
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}.{role}: target-venue history exceeds the 30-match window"
                )
            if (
                venue_feature_count != len(venue_ids)
                or venue_feature_count != min(5, venue_history_count)
                or venue_shortfall != max(0, 5 - venue_history_count)
            ):
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}.{role}: target-venue feature IDs/counts do not reconcile"
                )
            window_set = set(window_ids)
            overall_set = set(overall_ids)
            venue_set = set(venue_ids)
            if not overall_set.issubset(window_set) or not venue_set.issubset(window_set):
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}.{role}: feature IDs must come from the frozen 30-match window"
                )
            expected_side_required = overall_set | venue_set
            if set(required_side_ids) != expected_side_required:
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}.{role}: required IDs do not equal the original overall/venue feature union"
                )
            side_plans[role] = {
                "team_id": team_id,
                "team_key": team_key,
                "window_ids": window_set,
                "required_ids": expected_side_required,
            }

        home = side_plans["home"]
        away = side_plans["away"]
        if home["team_id"] == away["team_id"] or home["team_key"] == away["team_key"]:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}.{fixture_id}: home and away team identities must differ"
            )
        for field, role in (
            ("home_team_id", "home"),
            ("away_team_id", "away"),
            ("home_team_key", "home"),
            ("away_team_key", "away"),
        ):
            if _text(row.get(field), f"{window_id}.{fixture_id}.{field}") != side_plans[role][
                "team_id" if field.endswith("_id") else "team_key"
            ]:
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}.{fixture_id}: fixture and side team identities do not reconcile"
                )

        fixture_window_ids = _id_list(
            row.get("history_window_game_ids"),
            f"{window_id}.{fixture_id}.history_window_game_ids",
            maximum=60,
        )
        fixture_required_ids = _id_list(
            row.get("history_game_ids"),
            f"{window_id}.{fixture_id}.history_game_ids",
        )
        expected_fixture_window = home["window_ids"] | away["window_ids"]
        expected_fixture_required = home["required_ids"] | away["required_ids"]
        if set(fixture_window_ids) != expected_fixture_window:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}.{fixture_id}: fixture history window does not equal its home/away windows"
            )
        if set(fixture_required_ids) != expected_fixture_required:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}.{fixture_id}: fixture detail IDs do not equal its home/away feature IDs"
            )
        full_window = len(home["window_ids"]) == 30 and len(away["window_ids"]) == 30
        if type(row.get("both_sides_have_full_30_match_window")) is not bool or row.get(
            "both_sides_have_full_30_match_window"
        ) is not full_window:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}.{fixture_id}: full 30-match window flag does not reconcile"
            )
        observed_targets[fixture_id] = kickoff
        all_fixture_window_ids.update(expected_fixture_window)
        all_fixture_required_ids.update(expected_fixture_required)

    if observed_targets != expected_targets:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: source fixture IDs/kickoffs differ from the target schedule"
        )

    unique_window_ids = _id_list(
        source_plan.get("unique_history_window_game_ids"),
        f"{window_id}.unique_history_window_game_ids",
    )
    unique_window_count = _int(
        source_plan.get("unique_history_window_match_count"),
        f"{window_id}.unique_history_window_match_count",
    )
    if unique_window_count != len(unique_window_ids) or set(unique_window_ids) != all_fixture_window_ids:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: unique history-window IDs/count do not equal the per-fixture 30-match windows"
        )

    normalized_ids = _id_list(
        source_plan.get("unique_required_game_ids"),
        f"{window_id}.unique_required_game_ids",
    )
    if not normalized_ids:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: historical detail IDs must be non-empty and unique"
        )
    target_game_ids = set(expected_targets)
    if target_game_ids.intersection(normalized_ids) or target_game_ids.intersection(unique_window_ids):
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: target fixture IDs cannot appear in historical detail or history-window IDs"
        )
    if set(normalized_ids) != all_fixture_required_ids:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: top-level required IDs do not equal the per-fixture feature-ID union"
        )

    detail_count = _int(source_plan.get("get_game_match_count"), f"{window_id}.detail count", minimum=1)
    detail_credits = _int(source_plan.get("get_game_credits"), f"{window_id}.detail credits")
    metadata_credits = _int(
        source_plan.get("list_games_metadata_credits"), f"{window_id}.metadata credits"
    )
    total_credits = _int(source_plan.get("total_credits"), f"{window_id}.source total", minimum=1)
    source_allowance = _int(
        source_plan.get("monthly_credit_allowance"),
        f"{window_id}.source monthly allowance",
        minimum=1,
    )
    if source_allowance != monthly_credit_allowance:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: source plan allowance differs from cohort allowance"
        )
    if source_allowance > FREE_MONTHLY_CREDITS:
        raise AtTimeRollingCohortPlanError(
            "monthly allowance cannot exceed the 500-credit Free plan; paid-credit planning is forbidden"
        )
    if detail_count != len(normalized_ids) or detail_credits != detail_count * GET_GAME_CREDITS:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: historical detail IDs/count/credits do not reconcile"
        )
    metadata_pages = _int(source_plan.get("list_games_pages"), f"{window_id}.metadata pages")
    if metadata_credits != metadata_pages * LIST_GAMES_CREDITS:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: list_games page and metadata-credit totals do not reconcile"
        )
    if total_credits != detail_credits + metadata_credits or total_credits > monthly_credit_allowance:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: complete source detail and metadata batch must fit one free period"
        )
    if source_plan.get("get_game_max_ids_per_request") != GET_GAME_MAX_IDS_PER_REQUEST:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: get_game batch maximum differs from the reviewed OpenAPI contract"
        )
    expected_calls = ceil(detail_count / GET_GAME_MAX_IDS_PER_REQUEST)
    if source_plan.get("get_game_calls") != expected_calls:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: get_game HTTP call count does not match the detail batch size"
        )

    batches = source_plan.get("monthly_batches")
    if not isinstance(batches, Sequence) or isinstance(batches, (str, bytes)) or len(batches) != 1:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: one complete source batch is required; cross-month source capture is not fresh"
        )
    batch = batches[0]
    if not isinstance(batch, Mapping) or batch.get("month_index") != 1:
        raise AtTimeRollingCohortPlanError(f"{window_id}: source month batch must be index one")
    batch_ids = batch.get("game_ids")
    if not isinstance(batch_ids, Sequence) or isinstance(batch_ids, (str, bytes)):
        raise AtTimeRollingCohortPlanError(f"{window_id}: source batch game_ids are missing")
    if [_text(value, f"{window_id}.source batch game ID") for value in batch_ids] != normalized_ids:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: source monthly batch IDs differ from the complete detail plan"
        )
    batch_detail_count = batch.get("match_count", batch.get("detail_matches"))
    if (
        batch.get("credits") != total_credits
        or batch_detail_count != detail_count
        or batch.get("metadata_credits") != metadata_credits
        or batch.get("get_game_calls") != expected_calls
    ):
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: source monthly batch counters do not reconcile"
        )
    return total_credits


def plan_at_time_rolling_cohort_capture_budget(
    windows: Sequence[Mapping[str, Any]],
    *,
    required_target_events: int = 30,
    monthly_credit_allowance: int = FREE_MONTHLY_CREDITS,
) -> dict[str, Any]:
    """Plan a 30-event cohort as independent source-first at-time windows.

    Source details are charged again in every window; no cross-window cache is
    assumed. Credits are grouped into UTC calendar-month estimate buckets only;
    the provider account reset boundary and prior account usage are not known,
    so no free-period feasibility claim is made. The 24-hour source freshness
    and witness order are checked as caller-supplied planning times, never
    reported as runtime/server-verified evidence.
    """
    if not isinstance(windows, Sequence) or isinstance(windows, (str, bytes)) or not windows:
        raise AtTimeRollingCohortPlanError("windows must be a non-empty sequence")
    if type(required_target_events) is not int or required_target_events <= 0:
        raise AtTimeRollingCohortPlanError("required_target_events must be a positive integer")
    if type(monthly_credit_allowance) is not int or monthly_credit_allowance <= 0:
        raise AtTimeRollingCohortPlanError("monthly_credit_allowance must be a positive integer")
    if monthly_credit_allowance > FREE_MONTHLY_CREDITS:
        raise AtTimeRollingCohortPlanError(
            "monthly allowance cannot exceed the 500-credit Free plan; paid-credit planning is forbidden"
        )

    verify_original_feature_window_source()
    monthly: dict[str, dict[str, int]] = {}
    summaries: list[dict[str, Any]] = []
    seen_window_ids: set[str] = set()
    seen_target_ids: set[str] = set()
    previous_quote_as_of: datetime | None = None
    previous_quote_request_end: datetime | None = None
    totals = {"source_credits": 0, "schedule_discovery_credits": 0, "quote_credits": 0}

    for index, window in enumerate(windows):
        if not isinstance(window, Mapping):
            raise AtTimeRollingCohortPlanError(f"window {index} must be an object")
        window_id = _text(window.get("window_id"), f"window {index}.window_id")
        if window_id in seen_window_ids:
            raise AtTimeRollingCohortPlanError("window IDs must be unique")
        seen_window_ids.add(window_id)
        for field in ("target_outcomes_read", "model_inference_performed", "market_anchor_available"):
            if window.get(field) is not False:
                raise AtTimeRollingCohortPlanError(f"{window_id}: {field}=false is required")

        source_start = _utc(
            window.get("source_capture_started_at_utc"), f"{window_id}.source capture start"
        )
        latest_source = _utc(
            window.get("latest_source_capture_at_utc"), f"{window_id}.latest source capture"
        )
        source_end = _utc(
            window.get("source_capture_completed_at_utc"), f"{window_id}.source capture completion"
        )
        source_witness = _utc(
            window.get("source_witness_created_at_utc"), f"{window_id}.source witness server time"
        )
        schedule_start = _utc(
            window.get("schedule_discovery_started_at_utc"), f"{window_id}.schedule discovery start"
        )
        schedule_end = _utc(
            window.get("schedule_discovery_completed_at_utc"), f"{window_id}.schedule discovery completion"
        )
        schedule_witness = _utc(
            window.get("schedule_witness_created_at_utc"), f"{window_id}.schedule witness server time"
        )
        quote_as_of = _utc(window.get("quote_as_of_utc"), f"{window_id}.quote as-of time")
        quote_request_start = _utc(
            window.get("quote_request_started_at_utc"), f"{window_id}.quote request start"
        )
        quote_request_end = _utc(
            window.get("quote_request_completed_at_utc"), f"{window_id}.quote request completion"
        )

        if not source_start <= latest_source <= source_end:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}: latest source capture must fall inside the source capture window"
            )
        if not source_end < source_witness < schedule_start <= schedule_end <= schedule_witness:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}: source witness must precede schedule discovery and its server witness"
            )
        if not schedule_witness < quote_as_of:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}: schedule server witness must precede quote_as_of_utc"
            )
        if not quote_as_of <= quote_request_start <= quote_request_end:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}: quote request must start at/after the requested at-time snapshot"
            )
        source_age = (quote_as_of - latest_source).total_seconds()
        if source_age < 0 or source_age > MAX_SOURCE_AGE_SECONDS:
            raise AtTimeRollingCohortPlanError(
                f"{window_id}: latest source capture exceeds the fixed 24-hour freshness limit"
            )
        if previous_quote_as_of is not None and quote_as_of <= previous_quote_as_of:
            raise AtTimeRollingCohortPlanError("cohort quote as-of windows must be strictly chronological")
        if previous_quote_request_end is not None and source_start <= previous_quote_request_end:
            raise AtTimeRollingCohortPlanError(
                "each rolling window must recapture source after the preceding quote window completes"
            )
        previous_quote_as_of = quote_as_of
        previous_quote_request_end = quote_request_end

        source_month = _require_same_utc_calendar_month_estimate(source_start, source_end, f"{window_id}.source capture")
        schedule_month = _require_same_utc_calendar_month_estimate(
            schedule_start, schedule_end, f"{window_id}.schedule discovery"
        )
        quote_month = _require_same_utc_calendar_month_estimate(
            quote_request_start, quote_request_end, f"{window_id}.quote requests"
        )

        targets = window.get("target_fixtures")
        if not isinstance(targets, Sequence) or isinstance(targets, (str, bytes)) or not targets:
            raise AtTimeRollingCohortPlanError(f"{window_id}: target_fixtures must be non-empty")
        normalized_targets: list[dict[str, Any]] = []
        local_ids: set[str] = set()
        for row in targets:
            if not isinstance(row, Mapping):
                raise AtTimeRollingCohortPlanError(f"{window_id}: target fixture must be an object")
            game_id = _text(row.get("game_id"), f"{window_id}.target game_id")
            if game_id in local_ids or game_id in seen_target_ids:
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}: target game IDs must be unique across the full cohort"
                )
            local_ids.add(game_id)
            kickoff = _utc(row.get("kickoff_utc"), f"{window_id}.{game_id}.kickoff")
            if quote_as_of >= kickoff or quote_request_end >= kickoff:
                raise AtTimeRollingCohortPlanError(
                    f"{window_id}: requested at-time and quote request must precede every kickoff"
                )
            normalized_targets.append({"game_id": game_id, "kickoff_utc": kickoff})
        seen_target_ids.update(local_ids)

        source_credits = _validate_source_plan(
            window.get("source_plan"),
            window_id=window_id,
            target_fixtures=normalized_targets,
            quote_as_of=quote_as_of,
            monthly_credit_allowance=monthly_credit_allowance,
        )
        schedule_pages = _int(
            window.get("schedule_discovery_pages"), f"{window_id}.schedule_discovery_pages", minimum=1
        )
        schedule_credits = schedule_pages * LIST_GAMES_CREDITS
        quote_calls = len(normalized_targets)
        quote_credits = quote_calls * GET_LINE_AT_TIME_CREDITS

        for month, field, amount in (
            (source_month, "source_credits", source_credits),
            (schedule_month, "schedule_discovery_credits", schedule_credits),
            (quote_month, "quote_credits", quote_credits),
        ):
            bucket = monthly.setdefault(
                month,
                {"source_credits": 0, "schedule_discovery_credits": 0, "quote_credits": 0},
            )
            bucket[field] += amount
            totals[field] += amount

        summaries.append({
            "window_id": window_id,
            "target_event_count": len(normalized_targets),
            "source_credits": source_credits,
            "source_utc_calendar_month_estimate": source_month,
            "latest_source_capture_at_utc": latest_source.isoformat(),
            "source_age_seconds_at_quote_as_of": int(source_age),
            "schedule_discovery_pages": schedule_pages,
            "schedule_discovery_credits": schedule_credits,
            "schedule_utc_calendar_month_estimate": schedule_month,
            "quote_endpoint": "POST /v1/get_line_at_time",
            "quote_calls": quote_calls,
            "quote_credits": quote_credits,
            "quote_utc_calendar_month_estimate": quote_month,
            "quote_as_of_utc": quote_as_of.isoformat(),
            "earliest_kickoff_utc": min(row["kickoff_utc"] for row in normalized_targets).isoformat(),
            "source_before_quote_order_planned": True,
            "source_freshness_planned": True,
        })

    target_count = len(seen_target_ids)
    if target_count != required_target_events:
        raise AtTimeRollingCohortPlanError(
            f"cohort must contain exactly {required_target_events} unique primary target events"
        )

    usage: list[dict[str, Any]] = []
    for month in sorted(monthly):
        row = monthly[month]
        used = sum(row.values())
        overage = max(0, used - monthly_credit_allowance)
        usage.append({
            "utc_calendar_month_estimate": month,
            **row,
            "total_credits": used,
            "remaining_credits_under_500_utc_month_estimate": max(
                0, monthly_credit_allowance - used
            ),
            "overage_credits_under_500_utc_month_estimate": overage,
            "within_500_utc_calendar_month_estimate": overage == 0,
            "provider_credit_period_verified": False,
            "remaining_credits_is_nominal_only": True,
        })

    total_credits = sum(totals.values())
    return {
        "schema_version": 2,
        "status": "CREDIT_CYCLE_UNVERIFIED",
        "utc_calendar_month_estimate_status": (
            "EXCEEDS_500"
            if any(row["overage_credits_under_500_utc_month_estimate"] for row in usage)
            else "ALL_BUCKETS_AT_OR_BELOW_500"
        ),
        "credit_period_basis": "UTC_CALENDAR_MONTH_ESTIMATE_ONLY_NOT_ACCOUNT_ANNIVERSARY_PERIODS",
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
        "free_allowance_feasibility": "UNVERIFIED_ACCOUNT_ANNIVERSARY_ELIGIBILITY_AND_BALANCE",
        "quote_endpoint": "POST /v1/get_line_at_time",
        "quote_credits_per_call": GET_LINE_AT_TIME_CREDITS,
        "cohort_primary_event_count": target_count,
        "planned_quote_receipt_count": target_count,
        "window_count": len(summaries),
        "monthly_credit_allowance": monthly_credit_allowance,
        "utc_calendar_month_bucket_count": len(usage),
        "utc_calendar_month_usage_estimate": usage,
        "total_source_credits": totals["source_credits"],
        "total_schedule_discovery_credits": totals["schedule_discovery_credits"],
        "total_quote_credits": totals["quote_credits"],
        "total_credits": total_credits,
        "windows": summaries,
        "source_freshness_limit_seconds": MAX_SOURCE_AGE_SECONDS,
        "source_recapture_required_per_window": True,
        "cross_window_source_cache_assumed": False,
        "source_before_quote_order_planned": True,
        "source_before_quote_runtime_verified": False,
        "source_freshness_planned": True,
        "source_freshness_verified": False,
        "source_archive_sha256_verified": False,
        "source_server_time_witness_verified": False,
        "schedule_response_sha256_verified": False,
        "schedule_server_time_witness_verified": False,
        "quote_response_sha256_verified": False,
        "provider_96h_limit_applied": False,
        "provider_calls_performed": False,
        "provider_calls_authorized": False,
        "provider_quota_preflight_required": True,
        "prior_account_usage_included": False,
        "actual_remaining_credit_balance_verified": False,
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
        "quote_receipts_are_market_anchor": False,
        "quote_receipt_eligible_for_evaluation": False,
        "prospective_evaluation_gate_open": False,
        "active_lambda": 0.0,
        "shadow_lambda": 1.0,
        "no_bet": True,
        "supabase_writes": 0,
        "production_model_artifacts_changed": False,
        "timestamps_are_planning_inputs_only": True,
        "schedule_page_counts_are_unattested_inputs": True,
        "source_plans_are_not_runtime_receipts": True,
    }
