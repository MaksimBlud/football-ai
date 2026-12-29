# MARKET_ANCHOR_1X2_V2 — StrikerAPI card-semantics audit (diagnostic only)

## Purpose

This is an offline parser for private, SHA-bound historical source bundles. It compares candidate StrikerAPI card event counts with the same match's get_game.team_stats card totals. It does not write HY/AY/HR/AR, does not change the frozen 19-feature contract, and never makes the four original card features eligible for V2.

## Why this remains blocked

The original Serie A source uses Football-Data HY/AY/HR/AR. Its official notes state that European games count the first yellow plus red for a second-yellow dismissal, while English/Scottish data exclude the first yellow in that case. StrikerAPI exposes team-level yellow_cards/red_cards, but its public get_events schema documents events[].type only as a string, without an event-type enum or a second-yellow mapping. The audit therefore treats yellow-card as a candidate event type only, treats red/second-yellow types as unverified, and always returns source_parity_status=UNVERIFIED.

## Local inputs and chronology

The parser requires exact SHA-256 for each request and response:
- get_game request/response, with explicit league=seriea;
- get_events request/response, with kind=cards, league=seriea, limit=300, offset=0;
- get_data_status request/response, with dataset=events, league=seriea.

It requires provider game.updated_at <= local get_game capture, event dataset last_updated <= get_data_status as_of <= status capture <= get_events capture, both source captures strictly before the target quote, and target quote strictly before target kickoff. Historical source match date must be strictly before the quote's UTC date. The data-status timestamp is dataset-level only; it does not expose a per-match get_events update time, so the module deliberately reports source_before_quote_verified=false. It does not access historical scores/results, target outcomes, odds, players, key-event text, or model code.

## Credit budget — planning only

Current official documentation lists 5 credits per get_game match (up to 10 IDs per HTTP request), 10 credits per get_events call, and 1 credit for get_data_status. A 30-match paired diagnostic would cost up to 150 + 300 + 1 = 451 credits, plus up to 6 credits for the two-season list_games metadata catalog: 457 credits total. This fits the nominal 500-credit free allowance only if the account has the full balance and no other spend. Account balance is unknown. This PR makes no provider request, uses no API key, and spends 0 credits.

## Hard output limits

- No raw response is written or uploaded by this module.
- No Supabase access or writes.
- No model inference, training, refit, bets, or predictions.
- No original feature, weight, median, threshold, scaler, imputer, lambda, or candidate change.
- eligible_for_v2_card_features and eligible_for_frozen_19_feature_cohort are always false.
- active_lambda=0 remains the market; shadow_lambda=1 remains research-only.
