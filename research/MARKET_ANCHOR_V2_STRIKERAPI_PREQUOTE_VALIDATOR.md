# MARKET_ANCHOR_1X2_V2 — StrikerAPI pre-quote snapshot validator

## Purpose

This is an offline, fail-closed validator for one StrikerAPI `get_game` response representing a completed historical match used as prior-day input to the original frozen 19-feature V2 contract. It does not call StrikerAPI, read Supabase, write files, train, infer, or inspect a target event outcome.

The caller must preserve the exact response bytes in a private immutable artifact, compute SHA-256 over those bytes, record the local capture timestamp, and supply the actual market quote snapshot timestamp. This module verifies the bytes and temporal/identity contract and returns a sanitized stats-only projection.

## Required temporal contract

- `game.updated_at <= captured_at_utc < quote_time_utc < target_kickoff_utc`.
- `game.date < quote_time_utc.date()` using the V2 date-only UTC cutoff; same-day matches are rejected even if kickoff preceded the quote.
- `game.starts_at < quote_time_utc`.
- `game.status == final`.
- The game ID, season, date, stage, home team ID and away team ID must exactly match the identity-only `list_games` metadata supplied by the planner.
- The documented `list_games` response does **not** expose a `competition` field. The validator checks `game.competition` against `expected_competition`, which the caller must bind to the fixed `league=seriea` query scope; this is not a direct field-to-field match against `list_games`. The validator also requires the actual `get_game` request league argument to be passed explicitly as `request_league="seriea"`; the API otherwise defaults to `soccer`.
- `team_stats` must contain exactly one row for each expected team, with a matching `home` flag and keys for goals, corners, yellow cards and red cards. Null values remain null; they are never coerced to zero.

Points are derived from the two historical team-stat goal counts. The provider result string and game-level score fields are not used.

## Provider-schema caveats that remain fail-closed

- The current `get_game` example shows `team_stats[].red_cards`, but the documented response-field list does not enumerate that property explicitly. The validator still requires it and rejects a missing value; it must never silently replace a missing red-card count with zero. A real, separately authorized response or written provider confirmation is still required before claiming per-fixture completeness.
- The `get_game` OpenAPI response schema types `team_stats` rows generically rather than declaring every property. The example is evidence of the current shape, not a strict guarantee that every Serie A fixture contains every required field.
- `game.updated_at` is a provider record timestamp, not a per-field revision history. The provider says match stats can be overwritten and does not retain prior team-stat revisions. Retrospective pulls therefore cannot prove what a statistic contained at an earlier quote time; only a raw response captured and hashed before the quote can satisfy this validator's source-before-quote requirement.

## Excluded fields

The projection does not return the provider `odds` array, player rows, key events, game result, home/away score, attendance, venue or city. StrikerAPI odds are not the MARKET_ANCHOR market baseline; the baseline remains the saved market snapshot already used by the frozen model.

The receipt also records the explicit `request_league="seriea"`, target fixture kickoff and asserts the market quote was strictly pre-kickoff. The raw response hash covers the complete private provider response, including fields excluded from the projection. Do not publish or attach raw response artifacts to a public PR. The sanitized projection contains only match identity, timestamps and the four required team-stat counts plus derived points.

## Provider rights and timing limits

Current StrikerAPI Usage Rights documentation allows private storage, deriving values, research, backtesting and training your own models on every plan, including free. Commercial apps may show derived outputs, but raw dataset/feed/API redistribution, raw or bulk odds exports, competing services and presenting data as official league data remain prohibited. The account must remain open while a product continues serving users; the provider grants no league rights.

The Data Timing documentation says match stats refresh hourly/daily and a finished match is refetched for about 1.5 days. The current record is overwritten and there is no per-record revision history for team statistics. `get_game_revisions` covers final score/status changes only, not stat corrections. Therefore a retrospective pull cannot prove earlier stat values. This validator requires a pre-quote immutable capture; it does not reconstruct missing history.

Official sources: https://strikerapi.com/docs/usage-rights, https://strikerapi.com/docs/timing-and-rights, https://strikerapi.com/docs/get-game, https://strikerapi.com/docs/get-game-revisions.

## Operational boundary

This PR adds only an offline validator and synthetic tests. It does not add an API client, credentials, Supabase integration, scheduled workflow, cron, paid provider request, or capture job. A separate authorization and private capture design is required before any free-plan credits are used. The existing credit planner is tracked in PR #1241; its 581-credit two-period estimate is a synthetic feature-detail plan, not an observed provider fixture union.

Original V2 features, weights, candidate, active_lambda=0 market baseline and shadow_lambda=1 research-only behavior are unchanged. No production `.pkl` is touched.