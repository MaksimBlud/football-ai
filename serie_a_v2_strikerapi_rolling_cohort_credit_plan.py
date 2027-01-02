"""Offline budget combiner for the frozen MARKET_ANCHOR_1X2_V2 30-event cohort.

It consumes per-window outputs from the existing offline source and quote planners.
It performs no provider calls, DB access, feature build, inference or outcome read.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta, timezone
import re
from typing import Any

# 500 is a nominal balance top-up ceiling, not a fresh allowance per UTC month.
FREE_MONTHLY_CREDITS = 500
GET_LINE_AT_TIME_CREDITS = 5
MAX_SOURCE_AGE_SECONDS = 24 * 60 * 60
FROZEN_SOURCE_BLOBS = {
    "feature_builder_git_blob_sha": "401b3a0893371bfa4a488ec92a4a54af2678c8f7",
    "asof_manifest_git_blob_sha": "06393c494e454149e679b2a0826c194de94ed3f5",
    "serie_a_runtime_config_git_blob_sha": "305472ca129459bda69a55a1c1c9501b3aea7b51",
    "league_runtime_config_git_blob_sha": "2bf99d6f80552021affff3a16c74019e3e78f633",
}


class CohortPlanError(ValueError):
    """Unsafe, incomplete or inconsistent cohort budget input."""


def _text(v: Any, label: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise CohortPlanError(f"{label} must be a non-empty string")
    return v.strip()


def _utc(v: Any, label: str) -> datetime:
    if isinstance(v, datetime):
        d = v
    elif isinstance(v, str) and v.strip():
        raw = v.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            d = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise CohortPlanError(f"{label} must be ISO-8601") from exc
    else:
        raise CohortPlanError(f"{label} must be timezone-aware ISO-8601")
    if d.tzinfo is None or d.utcoffset() is None:
        raise CohortPlanError(f"{label} must include an explicit timezone")
    return d.astimezone(timezone.utc)


def _month(v: Any, label: str) -> tuple[int, int]:
    raw = _text(v, label)
    if re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", raw) is None:
        raise CohortPlanError(f"{label} must be YYYY-MM")
    y, m = (int(x) for x in raw.split("-"))
    return y, m


def _month_add(v: tuple[int, int], n: int) -> tuple[int, int]:
    x = v[0] * 12 + v[1] - 1 + n
    return x // 12, x % 12 + 1


def _month_key(v: tuple[int, int]) -> str:
    return f"{v[0]:04d}-{v[1]:02d}"


def _date(v: Any, label: str) -> date:
    raw = _text(v, label)
    try:
        return date.fromisoformat(raw)
    except ValueError as exc:
        raise CohortPlanError(f"{label} must be YYYY-MM-DD") from exc


def _int(v: Any, label: str) -> int:
    if type(v) is not int or v < 0:
        raise CohortPlanError(f"{label} must be a non-negative integer")
    return v


def _source(plan: Any, window_id: str, start_month: tuple[int, int],
            allowance: int, monthly: dict[str, dict[str, int]],
            target_fixtures: Sequence[Mapping[str, Any]], quote_time: datetime) -> tuple[int, int]:
    if not isinstance(plan, Mapping):
        raise CohortPlanError(f"{window_id}: source_plan must be an object")
    if plan.get("metadata_discovery_included") is not True or plan.get("history_catalog_complete") is not True:
        raise CohortPlanError(f"{window_id}: complete list_games history catalog is required")
    if plan.get("provider_calls_performed") is not False:
        raise CohortPlanError(f"{window_id}: source plan must be offline-only")
    if plan.get("odds_fields_projected") is not False or plan.get("model_contract_changed") is not False:
        raise CohortPlanError(f"{window_id}: source plan must not project odds or change V2")
    for field, expected in FROZEN_SOURCE_BLOBS.items():
        if plan.get(field) != expected:
            raise CohortPlanError(f"{window_id}: source plan is not pinned to the original V2 {field}")
    feature_window = plan.get("feature_window")
    if not isinstance(feature_window, Mapping) or (
        feature_window.get("frozen_team_history_max_matches") != 30
        or feature_window.get("overall_mean_windows") != [5, 10]
        or feature_window.get("target_venue_mean_window") != 5
    ):
        raise CohortPlanError(f"{window_id}: source plan feature window differs from original V2")

    total = _int(plan.get("total_credits"), f"{window_id}.source total")
    details = _int(plan.get("get_game_match_count"), f"{window_id}.detail count")
    detail_credits = _int(plan.get("get_game_credits"), f"{window_id}.detail credits")
    metadata_credits = _int(plan.get("list_games_metadata_credits"), f"{window_id}.metadata credits")
    if plan.get("fixture_count") != len(target_fixtures):
        raise CohortPlanError(f"{window_id}: source plan fixture_count differs from target fixtures")
    fixture_plans = plan.get("fixture_plans")
    if not isinstance(fixture_plans, Sequence) or isinstance(fixture_plans, (str, bytes)) or len(fixture_plans) != len(target_fixtures):
        raise CohortPlanError(f"{window_id}: source fixture_plans are incomplete")
    target_by_id = {str(x["game_id"]): _utc(x["kickoff_utc"], f"{window_id}.target kickoff") for x in target_fixtures}
    seen_fixture_ids = set()
    for fixture_plan in fixture_plans:
        if not isinstance(fixture_plan, Mapping):
            raise CohortPlanError(f"{window_id}: source fixture plan must be an object")
        fixture_id = _text(fixture_plan.get("fixture_id"), f"{window_id}.source fixture_id")
        if fixture_id not in target_by_id or fixture_id in seen_fixture_ids:
            raise CohortPlanError(f"{window_id}: source fixture IDs differ from target fixtures")
        if _utc(fixture_plan.get("feature_as_of_utc"), f"{window_id}.feature_as_of_utc") != quote_time:
            raise CohortPlanError(f"{window_id}: frozen feature as-of time differs from quote capture")
        if _utc(fixture_plan.get("kickoff_utc"), f"{window_id}.source kickoff") != target_by_id[fixture_id]:
            raise CohortPlanError(f"{window_id}: source kickoff differs from target fixture")
        seen_fixture_ids.add(fixture_id)
    if seen_fixture_ids != set(target_by_id):
        raise CohortPlanError(f"{window_id}: source fixture plan does not cover every target")
    ids = plan.get("unique_required_game_ids")
    if not isinstance(ids, Sequence) or isinstance(ids, (str, bytes)):
        raise CohortPlanError(f"{window_id}: unique_required_game_ids must be a sequence")
    normalized_ids = [_text(x, f"{window_id}.source game id") for x in ids]
    if len(normalized_ids) != details or len(set(normalized_ids)) != details:
        raise CohortPlanError(f"{window_id}: complete source detail IDs do not match detail count")
    if detail_credits != details * 5 or total != detail_credits + metadata_credits:
        raise CohortPlanError(f"{window_id}: source detail/metadata credit totals are inconsistent")

    batches = plan.get("monthly_batches")
    if not isinstance(batches, Sequence) or isinstance(batches, (str, bytes)) or (total and not batches):
        raise CohortPlanError(f"{window_id}: source monthly_batches are missing")
    credit_sum = detail_sum = metadata_sum = 0
    batch_ids: list[str] = []
    for i, batch in enumerate(batches, 1):
        if not isinstance(batch, Mapping) or batch.get("month_index") != i:
            raise CohortPlanError(f"{window_id}: source month indexes must be consecutive")
        credits = _int(batch.get("credits"), f"{window_id}.source batch credits")
        d = _int(batch.get("detail_matches"), f"{window_id}.source batch details")
        m = _int(batch.get("metadata_credits"), f"{window_id}.source batch metadata")
        if credits > allowance or credits != d * 5 + m:
            raise CohortPlanError(f"{window_id}: source batch exceeds allowance or has inconsistent credits")
        game_ids = batch.get("game_ids")
        if not isinstance(game_ids, Sequence) or isinstance(game_ids, (str, bytes)):
            raise CohortPlanError(f"{window_id}: source batch game_ids are missing")
        batch_ids.extend(_text(x, f"{window_id}.source batch id") for x in game_ids)
        if len(game_ids) != d:
            raise CohortPlanError(f"{window_id}: source batch detail count mismatch")
        month = _month_add(start_month, i - 1)
        key = _month_key(month)
        bucket = monthly.setdefault(key, {"source_credits": 0, "schedule_discovery_credits": 0, "quote_credits": 0})
        bucket["source_credits"] += credits
        credit_sum += credits
        detail_sum += d
        metadata_sum += m
    if (credit_sum, detail_sum, metadata_sum) != (total, details, metadata_credits):
        raise CohortPlanError(f"{window_id}: source monthly totals differ from complete plan")
    if batch_ids != normalized_ids:
        raise CohortPlanError(f"{window_id}: monthly source IDs differ from complete required IDs")
    return total, len(batches)


def _quote(plan: Any, target_kickoffs: Mapping[str, datetime], quote_time: datetime,
           schedule_pages: int, window_id: str) -> int:
    endpoint = plan.get("endpoint") if isinstance(plan, Mapping) else None
    if endpoint not in {"POST /v1/get_odds", "POST /v1/get_line_at_time"}:
        raise CohortPlanError(f"{window_id}: quote plan must use reviewed get_odds or get_line_at_time")
    for flag in ("provider_calls_performed", "target_outcomes_read",
                 "model_inference_performed", "market_anchor_available"):
        if plan.get(flag) is not False:
            raise CohortPlanError(f"{window_id}: {flag}=false is required")
    if endpoint == "POST /v1/get_line_at_time":
        if plan.get("actual_book_capture_times_verified") is not False:
            raise CohortPlanError(f"{window_id}: offline line-at-time plan cannot claim actual book capture timestamps")
        if plan.get("source_before_actual_book_capture_verified") is not False:
            raise CohortPlanError(f"{window_id}: offline line-at-time plan cannot claim source-before-actual-book-capture")
        if plan.get("quote_capture_attestation_required") is not True:
            raise CohortPlanError(f"{window_id}: line-at-time plan must require actual capture attestation")
    request_started = _utc(plan.get("request_started_at_utc"), f"{window_id}.quote request start")
    if request_started != quote_time:
        raise CohortPlanError(f"{window_id}: quote request clock differs from the window quote time")
    request_day = _date(plan.get("request_utc_date"), f"{window_id}.request_utc_date")
    if request_day != quote_time.date():
        raise CohortPlanError(f"{window_id}: quote request date differs from quote timestamp")
    requests = plan.get("quote_requests")
    if not isinstance(requests, Sequence) or isinstance(requests, (str, bytes)):
        raise CohortPlanError(f"{window_id}: quote_requests must be a sequence")
    target_ids = set(target_kickoffs)
    target_dates = {game_id: kickoff.date() for game_id, kickoff in target_kickoffs.items()}
    found: list[str] = []
    credits = 0
    single_calls = date_batch_calls = date_batch_days = 0
    for request in requests:
        if not isinstance(request, Mapping):
            raise CohortPlanError(f"{window_id}: quote request must be an object")
        ids = request.get("target_game_ids")
        if not isinstance(ids, Sequence) or isinstance(ids, (str, bytes)) or not ids:
            raise CohortPlanError(f"{window_id}: quote target IDs are missing")
        normalized_ids = [_text(x, f"{window_id}.quote game id") for x in ids]
        if any(game_id not in target_dates for game_id in normalized_ids):
            raise CohortPlanError(f"{window_id}: quote request contains an unknown target ID")
        found.extend(normalized_ids)
        cost = _int(request.get("credits"), f"{window_id}.quote request credits")
        mode = request.get("request_mode")
        if mode == "single_game":
            expected_cost = GET_LINE_AT_TIME_CREDITS if endpoint == "POST /v1/get_line_at_time" else 5
            if len(normalized_ids) != 1 or cost != expected_cost:
                raise CohortPlanError(f"{window_id}: invalid single-game quote cost")
            game_id = normalized_ids[0]
            request_date = _date(request.get("date"), f"{window_id}.single-game request date")
            if request_date != target_dates[game_id]:
                raise CohortPlanError(f"{window_id}: single-game request date differs from target kickoff date")
            if endpoint == "POST /v1/get_line_at_time":
                expected_body = {
                    "game_id": game_id,
                    "market": "moneyline",
                    "at": quote_time.isoformat().replace("+00:00", "Z"),
                    "league": "seriea",
                }
            else:
                expected_body = {"game_id": game_id, "league": "seriea"}
            if not isinstance(request.get("request_body"), Mapping) or dict(request["request_body"]) != expected_body:
                raise CohortPlanError(f"{window_id}: single-game request body does not bind the exact Serie A target and quote contract")
            single_calls += 1
        elif mode == "date_batch":
            if endpoint != "POST /v1/get_odds":
                raise CohortPlanError(f"{window_id}: get_line_at_time supports only single-game quote requests")
            start_day = _date(request.get("date"), f"{window_id}.date-batch start date")
            end_day = _date(request.get("end_date"), f"{window_id}.date-batch end date")
            days = request.get("day_count")
            provider_count = request.get("provider_match_count")
            if schedule_pages <= 0:
                raise CohortPlanError(f"{window_id}: date-batch quotes require schedule discovery evidence")
            if plan.get("scheduled_match_counts_supplied") is not True:
                raise CohortPlanError(f"{window_id}: date-batch requires supplied schedule counts")
            if plan.get("schedule_counts_attested") is not False:
                raise CohortPlanError(f"{window_id}: caller schedule counts must remain explicitly unattested")
            if plan.get("target_fixture_schedule_independently_verified") is not False:
                raise CohortPlanError(f"{window_id}: offline quote plan cannot claim independent schedule verification")
            if (type(days) is not int or not 1 <= days <= 4
                    or (end_day - start_day).days + 1 != days
                    or start_day <= request_day
                    or end_day > request_day + timedelta(days=4)
                    or any(not start_day <= target_dates[game_id] <= end_day for game_id in normalized_ids)
                    or len(normalized_ids) < 2
                    or type(provider_count) is not int
                    or not len(normalized_ids) <= provider_count <= 40
                    or cost != 10 * days):
                raise CohortPlanError(f"{window_id}: invalid date-batch date coverage, cost or page bound")
            expected_body = {
                "date": start_day.isoformat(),
                "league": "seriea",
                "limit": 40,
            }
            if end_day != start_day:
                expected_body["end_date"] = end_day.isoformat()
            if not isinstance(request.get("request_body"), Mapping) or dict(request["request_body"]) != expected_body:
                raise CohortPlanError(f"{window_id}: date-batch request body differs from its declared date range")
            date_batch_calls += 1
            date_batch_days += days
        else:
            raise CohortPlanError(f"{window_id}: unsupported quote request mode")
        credits += cost
    if len(found) != len(set(found)) or set(found) != target_ids:
        raise CohortPlanError(f"{window_id}: quote target IDs differ from unique fixture IDs")
    same_day_count = sum(day == request_day for day in target_dates.values())
    if (
        plan.get("target_quote_count") != len(target_ids)
        or plan.get("quote_credits") != credits
        or plan.get("quote_http_calls") != len(requests)
        or plan.get("single_game_calls") != single_calls
        or plan.get("date_batch_calls") != date_batch_calls
        or plan.get("date_batch_days") != date_batch_days
        or plan.get("target_quote_days") != len(set(target_dates.values()))
        or plan.get("same_day_target_count") != same_day_count
        or plan.get("future_target_count") != len(target_ids) - same_day_count
    ):
        raise CohortPlanError(f"{window_id}: quote plan summary totals differ from exact target requests")
    return credits


def plan_rolling_cohort_credit_budget(
    windows: Sequence[Mapping[str, Any]],
    *,
    expected_primary_event_count: int = 30,
    monthly_credit_allowance: int = FREE_MONTHLY_CREDITS,
) -> dict[str, Any]:
    """Return a UTC-calendar-month scenario; provider credit feasibility is unverified.

    The provider's Free balance is conditionally topped up around each account
    signup anniversary, not reset to 500 at each UTC month boundary. The legacy
    monthly_credit_allowance parameter is retained as a nominal scenario ceiling.
    """
    if not isinstance(windows, Sequence) or isinstance(windows, (str, bytes)) or not windows:
        raise CohortPlanError("windows must be a non-empty sequence")
    if type(expected_primary_event_count) is not int or expected_primary_event_count <= 0:
        raise CohortPlanError("expected_primary_event_count must be positive")
    if type(monthly_credit_allowance) is not int or monthly_credit_allowance <= 0:
        raise CohortPlanError("monthly_credit_allowance must be positive")
    if monthly_credit_allowance > FREE_MONTHLY_CREDITS:
        raise CohortPlanError("monthly_credit_allowance is only a scenario ceiling and cannot exceed 500 credits; paid-credit planning is forbidden")

    monthly: dict[str, dict[str, int]] = {}
    seen_windows: set[str] = set()
    seen_targets: set[str] = set()
    summaries: list[dict[str, Any]] = []
    previous_quote: datetime | None = None
    totals = {"source_credits": 0, "schedule_discovery_credits": 0, "quote_credits": 0}
    event_count = 0

    for index, window in enumerate(windows):
        if not isinstance(window, Mapping):
            raise CohortPlanError(f"window {index} must be an object")
        wid = _text(window.get("window_id"), f"window {index}.window_id")
        if wid in seen_windows:
            raise CohortPlanError("window IDs must be unique")
        seen_windows.add(wid)
        source_start = _utc(window.get("source_capture_started_at_utc"), f"{wid}.source start")
        source_end = _utc(window.get("source_capture_completed_at_utc"), f"{wid}.source completion")
        quote_time = _utc(window.get("quote_capture_started_at_utc"), f"{wid}.quote start")
        if source_start > source_end or source_end >= quote_time:
            raise CohortPlanError(f"{wid}: source must complete before quote capture")
        latest_source_capture = _utc(
            window.get("latest_source_capture_at_utc"),
            f"{wid}.latest source capture",
        )
        if not source_start <= latest_source_capture <= source_end:
            raise CohortPlanError(
                f"{wid}: latest source capture must fall within the source capture window"
            )
        source_age_seconds = (quote_time - latest_source_capture).total_seconds()
        if source_age_seconds > MAX_SOURCE_AGE_SECONDS:
            raise CohortPlanError(
                f"{wid}: source capture exceeds the fixed 24-hour freshness limit at quote time"
            )
        if previous_quote is not None and quote_time <= previous_quote:
            raise CohortPlanError("cohort quote windows must be strictly chronological")
        previous_quote = quote_time
        start_month = _month(window.get("source_start_month_utc"), f"{wid}.source_start_month_utc")
        if (source_start.year, source_start.month) != start_month:
            raise CohortPlanError(f"{wid}: source start month differs from timestamp")

        fixtures = window.get("target_fixtures")
        if not isinstance(fixtures, Sequence) or isinstance(fixtures, (str, bytes)) or not fixtures:
            raise CohortPlanError(f"{wid}: target_fixtures must be non-empty")
        target_kickoffs: dict[str, datetime] = {}
        for fixture in fixtures:
            if not isinstance(fixture, Mapping) or set(fixture) != {"game_id", "kickoff_utc"}:
                raise CohortPlanError(f"{wid}: target fixture must contain only game_id and kickoff_utc")
            gid = _text(fixture.get("game_id"), f"{wid}.target game id")
            kickoff = _utc(fixture.get("kickoff_utc"), f"{wid}.target kickoff")
            if kickoff <= quote_time:
                raise CohortPlanError(f"{wid}: quote must precede every target kickoff")
            if kickoff - quote_time > timedelta(days=4):
                raise CohortPlanError(f"{wid}: target exceeds the four-day quote horizon")
            if gid in target_kickoffs or gid in seen_targets:
                raise CohortPlanError("target game IDs must be unique across the cohort")
            target_kickoffs[gid] = kickoff
            seen_targets.add(gid)
        target_ids = set(target_kickoffs)

        source_total, source_months = _source(
            window.get("source_plan"), wid, start_month, monthly_credit_allowance,
            monthly, fixtures, quote_time
        )
        source_complete_month = _month_add(start_month, max(0, source_months - 1))
        if (source_end.year, source_end.month) != source_complete_month:
            raise CohortPlanError(f"{wid}: source completion month differs from final source batch month")
        if (quote_time.year, quote_time.month) < source_complete_month:
            raise CohortPlanError(f"{wid}: quote month precedes source completion month")

        pages = _int(window.get("schedule_discovery_pages", 0), f"{wid}.schedule discovery pages")
        if pages:
            schedule_end = _utc(window.get("schedule_discovery_completed_at_utc"), f"{wid}.schedule completion")
            if schedule_end > quote_time:
                raise CohortPlanError(f"{wid}: schedule discovery must finish before quote capture")
        quote_credits = _quote(window.get("quote_plan"), target_kickoffs, quote_time, pages, wid)
        schedule_credits = pages * 2
        qmonth = f"{quote_time.year:04d}-{quote_time.month:02d}"
        bucket = monthly.setdefault(qmonth, {"source_credits": 0, "schedule_discovery_credits": 0, "quote_credits": 0})
        bucket["schedule_discovery_credits"] += schedule_credits
        bucket["quote_credits"] += quote_credits
        totals["source_credits"] += source_total
        totals["schedule_discovery_credits"] += schedule_credits
        totals["quote_credits"] += quote_credits
        event_count += len(target_ids)
        quote_endpoint = window["quote_plan"]["endpoint"]
        summaries.append({
            "window_id": wid, "quote_endpoint": quote_endpoint, "target_quote_count": len(target_ids),
            "source_credits": source_total, "source_months": source_months,
            "source_completion_month_utc": f"{source_complete_month[0]:04d}-{source_complete_month[1]:02d}",
            "latest_source_capture_at_utc": latest_source_capture.isoformat(),
            "source_age_seconds_at_quote": source_age_seconds,
            "schedule_discovery_pages": pages, "schedule_discovery_credits": schedule_credits,
            "quote_credits": quote_credits, "quote_month_utc": qmonth,
        })

    if event_count != expected_primary_event_count:
        raise CohortPlanError(f"cohort has {event_count} target events; expected exactly {expected_primary_event_count}")
    usage = []
    for month in sorted(monthly):
        row = monthly[month]
        used = sum(row.values())
        usage.append({
            "month_utc": month,
            "period_basis": "UTC_CALENDAR_MONTH_SCENARIO_ONLY",
            **row,
            "total_credits": used,
            "remaining_credits": monthly_credit_allowance - used,
            "remaining_credits_is_nominal_only": True,
            "prior_account_usage_included": False,
            "actual_remaining_credit_balance_verified": False,
            "overage_vs_500_credit_scenario_ceiling": max(0, used - monthly_credit_allowance),
            "within_500_credit_scenario_ceiling": used <= monthly_credit_allowance,
            "provider_credit_period_verified": False,
        })
    scenario_fits = all(row["within_500_credit_scenario_ceiling"] for row in usage)
    return {
        "schema_version": 2,
        "cohort_primary_event_count": event_count,
        "expected_primary_event_count": expected_primary_event_count,
        "credit_period_basis": "UTC_CALENDAR_MONTH_SCENARIO_ONLY",
        "credit_budget_semantics": "SCENARIO_ONLY_NOT_PROVIDER_TOP_UP_PERIOD",
        "provider_free_top_up_basis": "CONDITIONAL_SIGNUP_ANNIVERSARY_TOP_UP_TO_500",
        "provider_credit_periods_verified": False,
        "account_signup_anniversary_verified": False,
        "provider_credit_feasibility": "UNVERIFIED",
        "scenario_credit_ceiling_credits": monthly_credit_allowance,
        "prior_account_usage_included": False,
        "actual_remaining_credit_balance_verified": False,
        "provider_quota_preflight_required": True,
        "provider_calls_authorized": False,
        "budget_status_scope": "UTC_CALENDAR_MONTH_SCENARIO_ONLY; ACCOUNT_SIGNUP_ANNIVERSARY_AND_BALANCE_UNVERIFIED",
        "calendar_month_scenario": usage,
        "calendar_month_scenario_bucket_count": len(usage),
        "calendar_month_scenario_within_500_credit_ceiling": scenario_fits,
        "total_source_credits": totals["source_credits"],
        "total_schedule_discovery_credits": totals["schedule_discovery_credits"],
        "total_quote_credits": totals["quote_credits"],
        "total_credits": sum(totals.values()),
        "cross_window_source_cache_assumed": False,
        "source_recapture_is_conservative": True,
        "source_freshness_limit_seconds": MAX_SOURCE_AGE_SECONDS,
        "source_freshness_planned": True,
        "source_freshness_verified": False,
        "source_before_quote_order_planned": True,
        "quote_capture_precedes_every_target_kickoff": True,
        "quote_endpoints": sorted({row["quote_endpoint"] for row in summaries}),
        "quote_capture_timestamp_verified": False,
        "source_before_actual_book_capture_verified": False,
        "actual_book_capture_attestation_required": any(
            row["quote_endpoint"] == "POST /v1/get_line_at_time" for row in summaries
        ),
        "timestamps_are_planning_inputs": True,
        "server_time_witness_verified": False,
        "owner_token_verified": False,
        "schedule_count_server_witness_verified": False,
        "target_outcomes_read": False,
        "model_inference_performed": False,
        "market_anchor_available": False,
        "active_lambda": 0,
        "shadow_lambda": 1,
        "prospective_evaluation_gate_open": False,
        "provider_calls_performed": False,
        "status": "SCENARIO_ONLY_ACCOUNT_PERIOD_UNVERIFIED",
        "windows": summaries,
    }
