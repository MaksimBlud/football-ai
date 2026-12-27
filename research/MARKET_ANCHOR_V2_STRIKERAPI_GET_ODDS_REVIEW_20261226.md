# MARKET_ANCHOR_1X2_V2 — StrikerAPI get_odds pre-match parser (2026-12-26)

## Purpose and status

This is an isolated, offline parser for the StrikerAPI REST get_odds response. It is not a live collector and is not wired into model inference.

The parser accepts only a scheduled fixture and a source-bundle attestation produced by the existing V2 source/schedule/quote witness verifier. It selects a valid closing 1X2 triple in the original source order where a supported source exists:

1. Bet365
2. Pinnacle
3. Avg — deliberately unsupported by this adapter

It never synthesizes Avg from other bookmakers, never uses an average of books, and never promotes this provider's quotes to the original market anchor.

Every returned object has:

- market_anchor_available = false
- source_compatibility_status = UNVERIFIED
- target_outcomes_read = false
- shadow_inference_executed = false
- no_bet = true

No probabilities, forecasts, Brier scores, LogLoss values, or production changes are produced.

## Why test get_odds separately from get_line_at_time

The current get_line_at_time documentation and OpenAPI disagree about the type of the prices field. The existing V2 at-time adapter therefore keeps that raw field private and refuses to treat it as an anchor.

The get_odds endpoint exposes bookmaker-specific numeric American prices and a provider capture timestamp in its OpenAPI contract. The endpoint documentation says captured_at may be null when a line is loaded after the scheduled start; this parser rejects null timestamps and requires a strict pre-kickoff timestamp.

The parser additionally requires minutes_before_scheduled_start > 0 and checks that it agrees with the timestamp-derived interval within 0.25 minutes. If either timestamp field is absent or inconsistent, the row is rejected. It rejects duplicate JSON keys, non-canonical manifests, mismatched request/response/source SHA values, endpoint substitution, and any quote witness that does not bind the exact manifest bytes.

Official documentation:
- [get_odds endpoint](https://strikerapi.com/docs)
- [OpenAPI schema](https://mcp.strikerapi.com/openapi.json)
- [Pricing and free plan](https://strikerapi.com/pricing)
- [Usage rights](https://strikerapi.com/docs/usage-rights)
- [Serie A data coverage](https://strikerapi.com/serie-a)

## Source-before-quote and SHA contract

The parser requires the existing authenticated source_bundle_attestation from the V2 witness flow. It fails closed unless all of the following are true:

- source witness authenticated;
- schedule witness authenticated;
- quote witness authenticated;
- source witness server time precedes schedule witness server time;
- schedule witness server time precedes every quote capture;
- each selected bookmaker captured_at is after the schedule witness and no later than the quote witness;
- quote witness is before the scheduled kickoff;
- the selected captured_at is strictly before kickoff;
- source archive SHA, witness payload SHAs and quote bundle manifest SHA are valid lowercase SHA-256 digests;
- evaluation eligibility remains false and target outcomes remain unread.

The parser does not fetch or authenticate GitHub comments and does not call StrikerAPI. It accepts raw request, response, source-archive and manifest bytes, hashes all four itself, checks the exact `POST /v1/get_odds` endpoint and canonical manifest, and requires the full quote-witness payload whose SHA binds that manifest and source archive. A generic `get_line_at_time` bundle or attestation cannot be reused. The caller must still supply the authenticated source/schedule/quote attestation returned by the existing GitHub witness verifier; the parser independently checks its payload digest and manifest/source bindings.

The public witness projection contains only source IDs, timestamps, SHA values, selected provider and gate metadata. It does not contain raw bookmaker prices, decimal odds, close_prob or outcome fields. Raw request/response bytes, source archive and manifest must remain in private storage; do not upload them to public GitHub Actions artifacts or write them to Supabase. The `get_odds` endpoint also returns outcomes for finished fixtures, so this parser accepts only `status=scheduled` and never accesses score/result/outcome fields.

## Original market source compatibility

The original historical code uses Bet365, then Pinnacle, then Avg. This parser preserves the first two source priorities and deliberately refuses the Avg fallback because an individual-book response is not equivalent to the original AvgH/AvgD/AvgA fields.

The provider response examples currently show `books[].source` as `archive` or `final`, but the formal response-field table types it only as a string and does not enumerate an enum. The parser therefore accepts exactly those two reviewed labels and rejects any unknown/new label until the provider documents its meaning. This is a conservative provenance guard, not proof that either label is equivalent to the historical Football-Data market source.

Only home_ml_close, draw_ml_close and away_ml_close are selected. Opening prices and provider-supplied close_prob are ignored. American prices are converted to decimal odds only in the private result for audit. The parser does not de-vig or calculate probabilities. No private-bundle writer, live collector or inference integration is added here; without an endpoint-specific bundle and quote witness, the parser fails closed.

Even when Bet365 or Pinnacle is present, the result remains UNVERIFIED. A paired historical source-equivalence audit against the original training market is still required before any quote can be used as the active market baseline. Until then, active_lambda=0 remains the original market implementation and shadow_lambda=1 remains research-only.

## Free-plan feasibility and limitations

The provider's current usage-rights page says that storing data and using it for research/backtesting/model training is permitted on every plan, including free, while raw odds must not be redistributed. The account must remain active while the data are used. This is materially different from the current Football-Data.co.uk automated AI-training restriction.

The published free plan provides 500 credits per month and access to the latest two seasons. The game-specific get_odds endpoint is listed at 5 credits per call; get_game is 5 credits per match and get_events is 10 credits per match. A game-specific get_odds capture therefore has a ceiling of 100 calls per free monthly allowance before any source-statistics calls. No paid top-up is assumed.

The current Serie A coverage page lists 160 matches for 2026/27 and 380 for 2025/26. Those two seasons are potentially sufficient for a rolling 30-match input window, but no live coverage or field-completeness test was run here.

The original 19-feature history adapter still has four card-derived inputs that remain on the frozen imputer. The get_game prose schema enumerates yellow_cards but does not formally enumerate red_cards; although examples and the card-events endpoint show card data, the exact red-card/second-yellow event semantics are not documented well enough to replace the imputer. This PR does not change those features.

## Tests

The offline tests use synthetic scheduled fixtures only. They cover:

- Bet365-before-Pinnacle source priority;
- no Avg or arbitrary-book fallback;
- strict source/schedule/quote/kickoff chronology;
- captured_at and minutes-before-start consistency;
- exact fixture identity;
- duplicate provider rejection;
- missing, non-finite, zero or incomplete prices;
- American-to-decimal conversion, with non-American magnitudes below 100 rejected;
- explicit `league=seriea` scope on single-game requests as well as date batches;
- redaction of raw prices from the public witness;
- refusal to read result, score or outcome fields;
- raw response/source archive SHA binding to the canonical get_odds manifest;
- quote-witness payload binding to the exact manifest SHA;
- endpoint substitution, duplicate JSON key and request-identity rejection;
- closed evaluation gate and no inference.

No StrikerAPI request, API key, credit, Supabase write/DDL, The Odds API request, production .pkl change, cron change, main merge or target-outcome read occurred while preparing this parser.


## Upstream provenance limitation — rechecked 2026-12-26

The provider's current [usage-rights page](https://strikerapi.com/docs/usage-rights) says it combines public sources and archives but does not publish a source list per dataset; it also describes the data as best-effort, potentially wrong, late, incomplete, duplicated or changed after the fact, with no revision history. Therefore the private SHA/witness chain proves which bytes were captured and when the bundle was attested; it does **not** prove the upstream source identity, completeness or correctness. Keep `source_compatibility_status=UNVERIFIED`, do not equate this provider's Bet365/Pinnacle rows with the original training source, and do not claim model superiority from this parser.

The same page permits storage, research, backtesting, model training and individual odds display in the user's own app/dashboard on every plan, including free, while prohibiting redistribution of raw odds as a bulk feed/export. The project keeps raw captures private regardless. An account must remain active while a product is served from the stored data.


## Future-only date-batch parser — added 2026-12-26

The offline parser now accepts either the original single-game request or a target-specific manifest over a future-only Serie A date-batch response:

- Request shape: `{"date":"YYYY-MM-DD","end_date":"YYYY-MM-DD","league":"seriea","limit":40}` (end_date may be omitted for one day).
- The requested range is 1–7 UTC days, starts strictly after the request UTC date, and must contain the witnessed target kickoff. Same-day and historical ranges are rejected so a batch cannot include already-finished fixtures from the request date.
- Only the first 40-game page is accepted; offsets and other league/request shapes are rejected. Duplicate game IDs, non-scheduled rows, more than 40 rows, a missing target, or a duplicate target fail closed.
- The parser selects exactly the witnessed game ID. For other rows it reads only game_id/status metadata; it never accesses score, result or outcome fields. Every returned game must be scheduled.
- Request start, response receipt, source/schedule/quote witness times, bookmaker captured_at and kickoff are checked in strict order. The selected bookmaker capture must precede the client response receipt.
- Each target fixture still needs its own schedule witness, quote witness and target-specific manifest. The same private batch request/response bytes and response SHA may be referenced by each per-fixture bundle; raw bytes remain owner-only and are never uploaded or written to Supabase.

This reduces HTTP request count for a Serie A matchday. The current official OpenAPI (`https://mcp.strikerapi.com/openapi.json`, `paths./v1/get_odds.post.description`) specifies 10 credits per UTC day for `date`/date-range requests, up to seven days and 40 matches per page; it separately specifies 5 credits for one `game_id` and 2 credits per match returned for `season`. Pagination is exposed through `offset`/`next_offset`; the documentation does not clearly state whether extra pages incur another daily charge, so this parser does not claim a page-level saving. The endpoint page's generic cost table still says 5 credits per call, which is less specific than the OpenAPI billing description. `estimate_only` is not a documented property in this endpoint's request schema, despite a generic note on the page; do not send it or assume it works.

## Free-tier source-statistics limitation — rechecked 2026-12-26

The current [get_game documentation](https://strikerapi.com/docs/get-game) says one request can include up to 10 game IDs, but the cost is 5 credits **per match**, not per HTTP request. Its sample includes match-level goals, corners and yellow/red-card values; its formal response field list does not fully specify red-card semantics. The endpoint is suitable for investigating historical match rows, but a 10-ID batch does not mean 5 credits for 10 games.

The current [get_season_file documentation](https://strikerapi.com/docs/get-season-file) says the quote/estimate call is free but buying/downloading the season file requires a paid plan. It is therefore not a free bulk-history route.

The current [get_team_stats documentation](https://strikerapi.com/docs/get-team-stats) returns per-match averages for all final games in a season, including league and cup stages. It does not expose the original rolling points_5/points_10/venue-points contract, so it cannot replace the frozen 19-feature builder without changing the model inputs.

Consequently, 500 free credits/month is not yet proven sufficient to obtain both complete, league-only match-level history for the frozen 19 features and independent pre-match odds for 30 prospective events. The source-statistics path remains **BLOCKED / UNVERIFIED** until an exact free-tier credit plan and field-completeness test are demonstrated. No paid top-up, credit use, provider request or source substitution is authorized by this PR.


## Current published credit schedule — rechecked 2026-12-26

The current official OpenAPI gives a mode-specific price for `POST /v1/get_odds`:

| Request mode | Documented charge | Pagination |
|---|---:|---|
| `game_id` | 5 credits for one match | Not applicable |
| `date` / `date` + `end_date` | 10 credits per UTC day | Up to 7 days; 40 matches per page; `offset` / `next_offset` |
| `season` (optionally `team`) | 2 credits per match returned | Up to 100 matches per page |

The endpoint page's prose also says 5 credits for a match or 10 for a day, but its generic “Credits per call: 5” table is ambiguous for batch modes. The OpenAPI operation description is more specific and is the current implementation contract. The pricing page's season calculator agrees with 2 credits per match (380 matches = 760 credits), while the separate historical-odds overview still advertises 1,900 credits for a 380-match season. That season-history discrepancy remains unresolved; it does not change the OpenAPI's explicit future-date request price.

Other relevant published costs and limits:

- `get_game`: 5 credits per match; `game_ids` can carry up to 10 matches in one HTTP request, but each held match is charged separately.
- `list_games`: 2 credits per request, maximum 200 matches per page.
- `get_team_stats`: 5 credits per request; `last` and `venue` splits exist, but its documented averages include league and cup matches, so it is not a substitute for the original league-only rolling 19-feature builder.
- Free allowance: 500 credits per month.
- `estimate_only` is absent from the documented `get_odds` request properties. The generic endpoint-page note does not prove that this operation accepts it.

The existing offline planner's synthetic balanced-schedule estimate remains 115 unique `get_game` details × 5 credits + three `list_games` metadata pages × 2 = 581 credits. This is a synthetic planning case, not a measured live fixture union. It exceeds one 500-credit month before any target quote capture. A future date-batch quote budget must be calculated from actual distinct UTC dates and pagination metadata; do not assume that one request or one page covers a full round.

The response for completed fixtures can include score, result and outcome fields. The parser must continue to accept only scheduled targets and never access those fields. No API key, request, credit spend, private capture, Supabase operation or inference occurred for this review.

Official references checked on 2026-12-26:
- [get_odds endpoint](https://strikerapi.com/docs/get-odds)
- [OpenAPI 3.1 schema](https://mcp.strikerapi.com/openapi.json)
- [Pricing calculator](https://strikerapi.com/pricing)
- [get_game](https://strikerapi.com/docs/get-game)
- [get_team_stats](https://strikerapi.com/docs/get-team-stats)
- [usage rights](https://strikerapi.com/docs/usage-rights)


## Current public API recheck — 2026-12-27T01:56:32Z

Read-only review of the live endpoint pages and OpenAPI 3.1 schema. No API endpoint was called.

- The current `get_odds` page says it updates hourly for games in the next four days. It also explicitly documents that completed-game responses can contain scores, result and outcome fields. The parser must continue to admit only a scheduled target and must not access those fields.
- Billing remains mode-specific in the OpenAPI operation description: `game_id` = 5 credits for one match; `date` or `date` + `end_date` = 10 credits per UTC day (up to seven days, 40 matches per page); `season` = 2 credits per returned match. The operation-level `x-credits: 5` and the page's generic “Credits per call: 5” display do not override the explicit dynamic date/season pricing. The prose on the endpoint page also says “a match (5) or a day (10)”, so the page's generic table is internally inconsistent. Use the higher, mode-specific amount; do not assume pagination is included in one date-range charge because the documentation does not clearly specify page billing.
- The same page's current freshness statement is not proof that any particular Serie A fixture has a usable row. Each selected bookmaker still needs a non-null provider `captured_at`, strict pre-kickoff chronology, exact fixture identity and the authenticated source/schedule/quote witness.
- `get_line_at_time` costs 5 credits per call and returns both `at_time` and `closing` objects. Only `at_time` can be considered for a pre-kickoff observation; `closing.captured_at` may be after kickoff and must never be substituted for it. The response example also shows the requested-time capture can differ by bookmaker, so the selected bookmaker's own timestamp remains mandatory.
- `get_schedule` costs 2 credits per call and returns fixture identity together with median market prices and third-party `win_prob` / goals estimates. Any schedule witness projection must whitelist only fixture identity, scheduled status and kickoff; it must not import those provider model outputs or median lines into the frozen V2 input or market anchor.
- `get_game` costs 5 credits per match. A `game_ids` request may contain up to ten IDs in one HTTP call, but the per-match charge still applies. `get_team_stats` is not a substitute for the original league-only rolling feature builder because its documented averages include league and cup matches.
- The free allowance is 500 credits per month. A real plan must sum unique match-level source details, target quote days, and any additional pages using the endpoint-specific charges before any owner-authorized request. The existing synthetic 581-credit source-history estimate remains above one free month; this recheck does not make the complete source-plus-quote plan feasible.
- The pages were checked at the timestamp above. No API key, request, credit spend, private capture, quote, target outcome, Supabase read/write/DDL, model inference, training/refit, production artifact change or schedule change occurred.

Official references:
- [get_odds endpoint](https://strikerapi.com/docs/get-odds)
- [OpenAPI 3.1 schema](https://mcp.strikerapi.com/openapi.json)
- [get_line_at_time](https://strikerapi.com/docs/get-line-at-time)
- [get_schedule](https://strikerapi.com/docs/get-schedule)
- [get_game](https://strikerapi.com/docs/get-game)
- [get_team_stats](https://strikerapi.com/docs/get-team-stats)


## Exact market-input scope hardening — 2026-12-27

A single-game `get_odds` request must now explicitly include `league: "seriea"`; a bare `game_id` or another league value is rejected. This keeps the original Serie A candidate's quote parser from accepting a cross-league request shape. The exact request bytes remain SHA-bound by the private manifest.

The official endpoint guide demonstrates American moneyline values and the American implied-probability conversion. The private converter now rejects absolute price magnitudes below 100, which are not valid standard American moneyline prices, rather than converting malformed decimal-like values into extreme implied prices. It still does not calculate probabilities or create a market anchor.

References checked 2026-12-27:
- https://strikerapi.com/docs/get-odds
- https://strikerapi.com/guides/soccer-three-way-odds-to-probabilities-python

No live provider request, key use, credit spend, Supabase operation, inference, target-outcome read, production change or merge occurred.

## 2026-12-27 — reject incomplete get_odds date-batch pages

The current official OpenAPI contract for `POST /v1/get_odds` documents date batches as up to 40 matches per page, with `offset` for further pages; the response exposes `game_count` and `next_offset`. The parser previously limited the returned `games[]` array to 40 and rejected non-first-page requests, but did not reject a first-page response whose `next_offset` showed that more rows remained. A target present on that partial page could therefore be accepted while the request was incorrectly treated as a complete date batch.

The parser now fails closed for date-batch responses when `next_offset` is non-null. It also requires `game_count` and checks that it is an integer exactly equal to the returned `games[]` length. Missing or inconsistent counts are rejected because a target on page one alone cannot prove the date-batch response is complete. A missing `next_offset` remains compatible with the endpoint's optional response field; when supplied, it must be null. Single-game requests are unchanged. Regression tests cover a target present on a paginated first page, missing/inconsistent/non-integer counts, and a valid complete page. The non-target outcome-guard test still confirms that only fixture IDs and scheduled status are read for other rows.

This is pagination-integrity validation only. It does not read scores, results, outcome fields, prices beyond the selected target quote, or settlement; it does not create a market anchor or run inference. No provider request, API key, credit spend, Supabase operation, source/quote capture, target-outcome read, production artifact change, main update or merge occurred.

Official contract: [StrikerAPI get_odds OpenAPI](https://mcp.strikerapi.com/openapi.json), checked 2026-12-27.


### Completeness follow-up — 2026-12-27

The OpenAPI response schema exposes `game_count` but does not mark it required. For a future-only date batch, absence of that count leaves no independent way to compare the returned page against the number of matches represented by the response. The parser now requires an integer `game_count` equal to `len(games)`; otherwise it rejects the batch before reading any non-target field beyond fixture ID/status. The `next_offset` field remains optional in the schema: if present it must be null, while a non-null value rejects the page. A new offline regression pins the missing-`game_count` denial. No live request, credits, Supabase operation, outcome read, inference, or model change.


## 2026-12-27 — validate date-batch row-count metadata without assuming example-array completeness

The current official `get_odds` OpenAPI description defines `count` as the number of sportsbook line rows across the returned matches and says `book_rows` is the same number. It separately defines `game_count` as the number of matches. The documentation's own example reports `count=16` and `book_rows=16`, while the rendered example shows only two `books[]` objects. Therefore the example does not support an assertion that the reported total must equal the number of visible `books[]` objects; the rendered example may be abbreviated. The parser must not reject the provider's own documented response shape by assuming that equality.

The date-batch path now requires `count` and `book_rows` to be present, non-negative integer-valued metadata and requires the two reported totals to agree. Existing `game_count == len(games)` and `next_offset is null` checks remain the actual match-page completeness guards. The parser deliberately does not compare the provider's row total with the length of the rendered example arrays and does not inspect non-target bookmaker values or any score/result/outcome fields. The single-game path is unchanged. Regression tests cover missing metadata, mismatched/non-integer/negative counts, and acceptance of the documented pattern where the provider's row total exceeds the visible example array length.

This is offline response-integrity hardening only. It validates metadata consistency but does not claim independent proof that every bookmaker row is present. No provider request, API key, credit spend, Supabase operation, source/quote capture, target-outcome read, inference, production artifact change or main update occurred.

Official contract checked 2026-12-27: [StrikerAPI get_odds](https://strikerapi.com/docs/get-odds) and [OpenAPI 3.1](https://mcp.strikerapi.com/openapi.json).


### OpenAPI numeric game_count compatibility — 2026-12-27

The same OpenAPI response schema types `game_count` as JSON `number`, not `integer`. The parser previously required a Python `int` and rejected an integral numeric representation such as `1.0`, even though the value is a valid whole-match count under the published schema. The date-batch path now uses the same non-negative integer-valued number validator for `game_count`, `count` and `book_rows`: integral numeric values are accepted; booleans, negative values, fractional numbers and strings are rejected. The parsed count must still equal `len(games)`. A regression pins acceptance of `game_count=1.0` and rejection of malformed values. This does not relax pagination, fixture, source-witness, pre-kickoff or outcome-blind checks.
