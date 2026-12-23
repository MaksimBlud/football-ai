# MARKET_ANCHOR_1X2_V2 — StrikerAPI target quote receipt

## Purpose

This is an offline, fail-closed validator for the actual StrikerAPI get_line_movement response. It closes a provenance gap in the current StrikerAPI source path: the existing get_game source validator receives a caller-supplied quote_time_utc and proves only that the source capture precedes that supplied timestamp. It does not independently bind that timestamp to an actual target-market snapshot.

The new validator instead reads the quote time from each real movement[*][*].captured_at value, hashes the exact request and response bytes, and requires:

- the verified historical source capture precedes every admitted target quote snapshot;
- every admitted target quote snapshot is strictly before scheduled kickoff;
- the quote HTTP response itself is received before kickoff;
- target game ID, home/away team IDs and kickoff match the expected fixture;
- the request is exactly POST /v1/get_line_movement with explicit league="seriea";
- at least one complete home/draw/away 1X2 snapshot exists after source capture.

It does not use the legacy caller-supplied quote_time_utc as evidence. It does not read target result, score, settlement or outcome fields. The response-time guard runs before JSON parsing and uses caller-supplied response-receipt metadata. This module cannot authenticate network timestamps: a private HTTP client must bind request_started_at_utc and response_received_at_utc to the actual exchange. Accordingly, the receipt is explicitly marked CALLER_SUPPLIED_UNVERIFIED and is not evaluation-eligible.

## Official provider contract checked 2026-12-23

- get_line_movement is documented as pre-kickoff sportsbook snapshots and exposes captured_at on each movement row: https://strikerapi.com/docs/get-line-movement
- It costs 10 credits per call and is included in the free plan: 500 credits/month, no card: https://strikerapi.com/docs/get-line-movement
- The timing policy says a strict point-in-time cut uses captured_at before scheduled start (equivalently minutes_before_scheduled_start > 0): https://strikerapi.com/docs/timing-and-rights
- Usage rights allow private storage, research, backtesting and training own models on every plan, while prohibiting raw/bulk odds export and redistribution: https://strikerapi.com/docs/usage-rights

A 30-event quote cohort would cost 300 credits at the published 10-credit rate. The separate offline source-history planner in PR #1241 estimated 581 credits for its synthetic 115-match example. Combined planning arithmetic is 881 credits, which can fit across two monthly free-credit periods if actual fixture completeness and call counts match the plan. This is a cost estimate only; no key, API call or credit was used here.

## Limits

- This module is a validator, not a live HTTP client. It makes no provider request and writes no files.
- It does not authenticate the HTTP exchange. request_started_at_utc and response_received_at_utc are caller-supplied; a future private client must bind them to the actual request/response. The output remains quote_receipt_eligible_for_evaluation=false until that exists.
- source_receipt must be the per-match receipt from verify_private_capture_bundle() and must already have been verified against its private bundle. This module re-hashes the canonical receipt object but does not independently re-hash the historical source bytes.
- The target fixture identity must be supplied from a separately checked schedule record. The API response is matched against it.
- It returns all complete 1X2 snapshots after source capture. It does not choose a bookmaker, aggregate a market consensus, compute fair probabilities, or make a forecast. That selection rule must be frozen separately before evaluation.
- It does not establish semantic parity for the four card-derived V2 features. Those remain blocked/missing under the existing source policy and must use only the unchanged frozen imputer when the explicitly permitted adapter path is used.
- Synthetic offline tests only. No StrikerAPI request, API key, credit spend, The Odds API call, Supabase access/write/DDL, target outcome read, model inference, training, production .pkl change, original feature/weight/lambda/gate change, schedule change or merge.

HUMAN-MERGE only. This branch is stacked on PR #1245 and must not be merged before its parent chain.
