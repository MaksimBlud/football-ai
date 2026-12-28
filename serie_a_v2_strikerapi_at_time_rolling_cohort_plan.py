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


def _require_same_month(start: datetime, end: datetime, label: str) -> str:
    first = _month(start)
    if _month(end) != first:
        raise AtTimeRollingCohortPlanError(
            f"{label} must stay within one UTC calendar month for auditable credit allocation"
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
        observed_targets[fixture_id] = kickoff
    if observed_targets != expected_targets:
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: source fixture IDs/kickoffs differ from the target schedule"
        )

    required_ids = source_plan.get("unique_required_game_ids")
    if not isinstance(required_ids, Sequence) or isinstance(required_ids, (str, bytes)):
        raise AtTimeRollingCohortPlanError(f"{window_id}: unique_required_game_ids must be a sequence")
    normalized_ids = [_text(value, f"{window_id}.historical game ID") for value in required_ids]
    if not normalized_ids or len(normalized_ids) != len(set(normalized_ids)):
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: historical detail IDs must be non-empty and unique"
        )
    target_game_ids = set(expected_targets)
    if target_game_ids.intersection(normalized_ids):
        raise AtTimeRollingCohortPlanError(
            f"{window_id}: target fixture IDs cannot appear in historical detail IDs"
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
    assumed. Source, schedule-discovery and quote credits are assigned to the
    UTC month in which those requests are planned to occur. The 24-hour source
    freshness and witness order are checked as caller-supplied planning times,
    never reported as runtime/server-verified evidence.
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

        source_month = _require_same_month(source_start, source_end, f"{window_id}.source capture")
        schedule_month = _require_same_month(
            schedule_start, schedule_end, f"{window_id}.schedule discovery"
        )
        quote_month = _require_same_month(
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
            "source_month_utc": source_month,
            "latest_source_capture_at_utc": latest_source.isoformat(),
            "source_age_seconds_at_quote_as_of": int(source_age),
            "schedule_discovery_pages": schedule_pages,
            "schedule_discovery_credits": schedule_credits,
            "schedule_month_utc": schedule_month,
            "quote_endpoint": "POST /v1/get_line_at_time",
            "quote_calls": quote_calls,
            "quote_credits": quote_credits,
            "quote_month_utc": quote_month,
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
            "month_utc": month,
            **row,
            "total_credits": used,
            "remaining_credits": max(0, monthly_credit_allowance - used),
            "overage_credits": overage,
            "within_free_allowance": overage == 0,
            "remaining_credits_is_nominal_only": True,
        })

    total_credits = sum(totals.values())
    return {
        "schema_version": 1,
        "status": (
            "EXCEEDS_FREE_ALLOWANCE"
            if any(row["overage_credits"] for row in usage)
            else "WITHIN_FREE_ALLOWANCE"
        ),
        "quote_endpoint": "POST /v1/get_line_at_time",
        "quote_credits_per_call": GET_LINE_AT_TIME_CREDITS,
        "cohort_primary_event_count": target_count,
        "planned_quote_receipt_count": target_count,
        "window_count": len(summaries),
        "monthly_credit_allowance": monthly_credit_allowance,
        "months_needed": len(usage),
        "monthly_usage": usage,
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
