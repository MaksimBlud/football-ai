# MARKET_ANCHOR_1X2_V2 — StrikerAPI card-semantics audit (diagnostic only)

## Purpose

This is an offline parser for private, SHA-bound historical source bundles. It compares candidate yellow-card event counts with the same match's documented get_game.team_stats.yellow_cards value. It deliberately does not read the example-only get_game.team_stats.red_cards field because the formal response-field list does not document it. It does not write HY/AY/HR/AR, does not change the frozen 19-feature contract, and never makes the four original card features eligible for V2.

## Why this remains blocked

The original Serie A source uses Football-Data HY/AY/HR/AR. Its official notes state that European games count the first yellow plus red for a second-yellow dismissal, while English/Scottish data exclude the first yellow in that case. Current StrikerAPI documentation (checked 2026-12-30) has three material limits:

- The get_game example contains team_stats[].red_cards, but the formal response-field list documents team_stats[].yellow_cards and omits red_cards. The parser therefore does not read or require the undocumented field.
- get_team_stats exposes red_cards_total, but the endpoint is a per-match aggregate over final league and cup matches; it does not provide the exact per-match, league-only event sequence required to reconstruct the original last-5/last-10 rolling history. It also cannot supply the original points history.
- The current get_game_revisions OpenAPI schema includes stat_changes[] with scope=team|player and a team field, but the request has no team-ID filter; the endpoint page describes score/status revisions plus player_id-specific stat changes and omits the stat_changes response block. The timing page says team counting-stat changes are logged. This documentation mismatch and the December 2026 log start mean it is only a possible correction signal, not a complete team-card revision history or first-seen timestamp. get_events still documents events[].type only as a string, without an event-type enum or second-yellow mapping.

The audit therefore treats yellow-card events as a candidate diagnostic only, treats red/second-yellow semantics as unverified, and always returns source_parity_status=UNVERIFIED. None of these aggregate or event endpoints currently proves all four original HY/AY/HR/AR values.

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


## 2026-12-30 documentation recheck — card gate unchanged

Fresh official pages and OpenAPI were re-read on 2026-12-30. No API request, estimate-only call, API-key operation, account creation, download or credit spend occurred.

- `get_game` still shows `team_stats[].red_cards` in an example, but its formal response-field list does not enumerate that field. This audit therefore continues to read only documented `yellow_cards` and never uses the example-only red-card field.
- `get_team_stats` now supports `last=1..20` and `venue=home|away`, and documents `red_cards_total`; however it returns per-match aggregates rather than the exact match-level, league-only event sequence required for the frozen rolling features, and it lacks the original points and corners-against history. It cannot certify HY/AY/HR/AR parity.
- `get_game_revisions` OpenAPI includes team-scoped `stat_changes[]`, but no team-ID request filter; the endpoint page omits that response block and describes score/status revisions plus player-specific changes. The data-timing page says team counting-stat changes are logged, but the log began in December 2026 and is not a complete revision history. Do not treat it as a complete card-source witness.
- `get_events[].type` remains an un-enumerated string. Direct red, second-yellow, and provider-specific event mapping are still unresolved.

The audit remains diagnostic-only: `source_parity_status=UNVERIFIED`; all four frozen card-derived inputs remain ineligible. No feature, weight, imputer, scaler, threshold, lambda, candidate or production artifact changed.


## 2026-12-30 addendum — new get_changes_since correction feed

The official StrikerAPI updates page says that, from 2026-12-23, corrections in every league include counted player and team statistics. The newly documented `get_changes_since` endpoint costs 1 credit, supports `scope=league`, `types=["correction"]`, a cursor, and a 24-hour default window. Its OpenAPI response still defines `events[].detail` only as an arbitrary object; the public example shows final-score and line events, not a typed team-stat correction. It does not define the exact corrected team field, old/new value semantics, or a per-field first-observed source timestamp.

This is a useful correction signal for a future, separately authorized source audit, but it is **not** a substitute for the original per-match source record and cannot establish HY/AY/HR/AR parity or source-before-quote. A correction event may concern a score, status, player statistic or team counting statistic. The diagnostic helper added in this PR verifies only the exact correction-only request/response SHA, complete page, event IDs, league/game metadata and timestamps. Its offline JSON parser decodes the synthetic response envelope but never accesses or interprets correction `summary` or `detail`; it reports `target_outcomes_interpreted=false`, not `target_outcomes_read=false`, because JSON decoding itself is not a safe claim of non-reading. No live correction response is supplied, and the helper must not be run on protected target-outcome data. It always returns `source_parity_status=UNVERIFIED`, `source_before_quote_verified=false`, and both card-feature eligibility flags false.

No StrikerAPI request, estimate-only call, API-key operation or credit spend occurred. The endpoint remains blocked by the separate project-specific rights manifest and private-storage requirements. No model feature, weight, imputer, scaler, threshold, lambda, candidate or production artifact changed.
