# Original V2 — rolling at-time cohort credit plan (2026-12-28)

## Purpose

This is an offline-only planner for a 30-target-fixture research cohort using the StrikerAPI `POST /v1/get_line_at_time` endpoint. It complements, rather than replaces, the single-window and credit-arithmetic helpers in `serie_a_v2_strikerapi_credit_plan.py`.

It does **not** create 30 forecasts or open the 30-completed-primary-event evaluation gate. It plans quote receipts only. The original `MARKET_ANCHOR_1X2_V2` weights, 19-feature order, imputer/scaler, and candidate are not changed.

## Why a separate rolling planner is needed

The existing `plan_at_time_cohort_capture_budget` prices independent source/quote batches, but its inputs do not bind each batch to explicit source-capture, server-witness, schedule-witness, requested-as-of, and quote-request times. The separate `get_odds` rolling planner has a four-day planning cap; that cap must not be copied blindly to `get_line_at_time`.

The official `get_line_at_time` page, checked 2026-12-28, says:
- one call costs 5 credits and is included in the free plan;
- the call returns the line at a chosen ISO-8601 time and a separate closing line;
- an empty response is refunded;
- the top-league archive commonly has pre-game captures from one or two weeks before kickoff through the last capture about ten minutes before kickoff.

The separate Data Timing page says a strict point-in-time cut uses `minutes_before_scheduled_start > 0`; `is_pregame` alone can remain true slightly after the scheduled time. It also says odds records are overwritten as current versions, so a response SHA proves the bytes received, not a complete upstream revision history.

Official documentation:
- https://strikerapi.com/docs/get-line-at-time
- https://strikerapi.com/docs/timing-and-rights

No hard 96-hour horizon is applied to `get_line_at_time`: the public endpoint documentation does not specify that limit for this historical at-time lookup. This is not a guarantee that a line exists for every fixture or every requested time; only a real response can establish coverage.

## Per-window contract

Each rolling window must supply:

- a complete offline source plan pinned to the four original V2 source Git blobs and the frozen 30-match / 5-10-overall / venue-5 feature window;
- the exact target fixture IDs and kickoff times;
- source capture start, latest source row capture, and source capture completion;
- a source-witness server timestamp;
- schedule-discovery start/completion and a schedule-witness server timestamp;
- the requested quote `as` time, separate from the actual API request start/completion;
- the number of schedule-discovery pages.

The planned order is:

`source rows → source completion → source witness → schedule discovery → schedule witness → quote as-of → at-time quote request → kickoff`

The latest source row must be no more than 24 hours old at the requested quote as-of time. A later rolling window must start a fresh source capture after the preceding quote-request window has completed. Source costs are charged again; no cross-window cache or source reuse is assumed.

Each source-capture, schedule-discovery, and quote-request operation must stay within one UTC calendar month. The three operations may fall on opposite sides of a month boundary, so their credits are allocated to the month in which each operation is planned to occur.

## Credit arithmetic

- Historical `list_games` metadata: 2 credits per page.
- Historical `get_game` detail: 5 credits per unique required match.
- Scheduled fixture discovery: 2 credits per supplied page.
- `get_line_at_time`: 5 credits per target fixture.
- Free monthly allowance: at most 500 credits.

The planner requires a complete single-month source-detail batch for each window. It validates source IDs, detail counts, call batching, metadata pages, source totals, exact target fixture identity, and feature as-of equality. It reports monthly overage; it never reallocates overage to a paid plan.

Synthetic regression example only: three windows of ten targets each, each with 60 historical detail IDs, three metadata pages, one schedule page, and one at-time quote per target. Per window: 306 source + 2 schedule + 50 quote = 358 credits. Across three separate UTC months: 1,074 credits total, with 358 in each month. These are test inputs, not measured provider coverage or a real fixture schedule.

Synthetic month-boundary example only: source capture in December costs 306 credits; one schedule page and 30 at-time quotes in January cost 152; total 458 across the two UTC months. This demonstrates accounting, not an actual capture.

## Explicit non-claims and fail-closed status

All timestamps, schedule-page counts, and source plans are caller-supplied planning inputs. The planner does **not** verify:

- actual provider responses or account balance / prior monthly usage;
- SHA-256 of a real source archive, schedule response, or quote response;
- GitHub/server time witnesses;
- that every requested at-time quote has a row;
- source-provider completeness or historical revision history;
- source compatibility with the original historical market fields;
- actual feature values or V2 inference.

Accordingly the output always retains:
- `source_before_quote_runtime_verified=false`;
- `source_freshness_verified=false`;
- `source_archive_sha256_verified=false`;
- `schedule_server_time_witness_verified=false`;
- `quote_response_sha256_verified=false`;
- `provider_calls_performed=false`;
- `provider_calls_authorized=false`;
- `market_anchor_available=false`;
- `quote_receipt_eligible_for_evaluation=false`;
- `target_outcomes_read=false`;
- `model_inference_performed=false`;
- `prospective_evaluation_gate_open=false`;
- `active_lambda=0`, `shadow_lambda=1`.

The existing project-saved de-vigged market remains the market anchor. StrikerAPI at-time receipts are research evidence only and are not silently substituted for the original Bet365 → Pinnacle → Avg training-source priority.

The four frozen source Git blobs are verified by the offline test workflow. No provider request, API key, credit spend, Supabase operation, outcome read, model inference, training/refit, production artifact change, cron change, main update, or merge is performed by this planner.
