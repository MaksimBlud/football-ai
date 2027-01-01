# MARKET_ANCHOR_1X2_V2 — StrikerAPI minimum-credit and batched-request plan (research only)

**Checked:** 2026-12-24. **Decision remains HOLD for live capture.** This note and the companion planner do not create an account, call the provider, spend credits, read odds, read target outcomes, write Supabase, or change the frozen model.

## Why the exact 30-match window matters

The original `historical_football_signal_lab.py` stores a `deque(maxlen=30)` per team. The 19 frozen features then compute 5-match and 10-match overall means and 5-match venue means **inside that 30-match deque**. The V2 as-of manifest adds a second strict rule: because the original Football-Data history is date-only, it excludes **every match on the quote snapshot's UTC calendar date**, even if that match's kickoff was earlier than the quote. The planner therefore uses the provider's date-only `date` field (not `starts_at`'s UTC date) and selects the latest **30 completed league matches per team with match date strictly before the quote snapshot UTC date**. It groups and sorts by the same canonical home/away team keys as the V2 manifest. A venue match older than the latest 30 is not part of the original feature builder's state and must not be added.

The planner pins four sources: `historical_football_signal_lab.py` Git blob SHA `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, `serie_a_v2_asof_feature_manifest.py` SHA `06393c494e454149e679b2a0826c194de94ed3f5`, `serie_a_runtime_config.py` SHA `305472ca129459bda69a55a1c1c9501b3aea7b51`, and `league_runtime_config.py` SHA `2bf99d6f80552021affff3a16c74019e3e78f633`. CI verifies all four exact blobs. Provider team names are not treated as canonical automatically: the caller must apply the existing V2 team-alias mapping and supply `home_team_key` / `away_team_key`; no alias or model feature is changed here.

## Current provider documentation

Official pages checked on 2026-12-22:

- [StrikerAPI Serie A coverage](https://strikerapi.com/serie-a): page says data updated Dec 22, 2026; 2026-27 has 160 matches / 14,775 events, 2025-26 has 380 matches, box scores are held from 2007-08, and the free plan covers the latest two seasons.
- [get_game](https://strikerapi.com/docs/get-game): 5 credits per held match. The current endpoint accepts `game_ids` with up to 10 matches in one HTTP request; each match is still charged at 5 credits. Its example response includes `team_stats[].yellow_cards` and `red_cards`, but the formal response-field list currently enumerates `yellow_cards` and omits `red_cards`. The adapter therefore keeps all four original card inputs unverified until cross-source equivalence is demonstrated. `get_events(kind=cards)` is a separate 10-credit single-game call; its public schema exposes `events[].type` and `team_id` but does not enumerate card event types or second-yellow semantics.
- [list_games](https://strikerapi.com/docs/list-games): 2 credits per call, default page size 50, supports `stage=league`, `status=final`, and pagination.
- [Data timing and rights](https://strikerapi.com/docs/timing-and-rights): box scores/events refresh hourly and daily; records may be overwritten and the provider does not keep per-record revision history. The page says storing, deriving and model training are allowed on every plan, subject to the provider's ability to grant those rights.

The API's `get_game` response also contains an `odds` object. The V2 source adapter must discard that object entirely; it is not the market anchor and must never be substituted for the project's saved market snapshots.

## Credit arithmetic

The current official Serie A page lists 160 completed 2026-27 matches and 380 completed 2025-26 matches. The `list_games` endpoint paginates each `season` query separately. Its default page size is 50; the companion OpenAPI audit records a maximum `limit=200`, which this planner explicitly requests. Therefore the conservative two-season catalog costs `ceil(160 / 200) = 1` page for season 2026 and `ceil(380 / 200) = 2` pages for season 2025: **3 metadata pages / 6 credits**. The requested limit is capped at the documented OpenAPI maximum; no provider request is made by this planner.

The original builder keeps a 30-match deque per team, but the 19 frozen feature values use only the last 10 overall matches and last 5 matches at the target venue **within that 30-match deque**. The planner therefore preserves two distinct sets: the full 30-match state-window identities from cheap `list_games` metadata, and the smaller `get_game` detail set needed to calculate the 19 inputs. It never uses an older venue match that falls outside the frozen 30-match state window. A single target fixture needs at most 15 detail matches per team (10 overall + 5 venue), at most 30 unique details across both teams before overlap; this is not 60.

For the synthetic balanced 20-team / 30-round test schedule, the union contains 300 unique 30-window match identities but only 115 unique detail matches for the last-10/venue-5 feature inputs. This is a deterministic regression fixture, **not** a measured provider match-ID union. At 5 credits per detail, it costs 575 detail credits plus 6 metadata credits = **581 credits**, or two 500-credit free monthly periods. The planner splits the detail work into 98 billable match details in month one (496 credits including metadata) and 17 in month two (85 credits). The current OpenAPI request schema confirms `game_ids` as an array with `maxItems=10`, alongside the single-match `game_id` property. The executable plan therefore groups up to 10 match IDs per request. The #1242 offline validator now validates the grouped `data.games[]` response envelope, `game_count`, `not_found`, and exact requested/returned ID sets (no missing, duplicate or unexpected IDs); it binds each per-match projection to the parent transport SHA and its own canonical item digest. The #1244 private capture client uses this batch validator to write an owner-only write-once bundle. These PRs remain Draft and unmerged, and no real provider request has been performed: this is code-tested, not live API-validated. If a caller deliberately archives every match detail in the full 30-window state, the synthetic upper bound is 300 billable details / 1,500 detail credits; that is not required merely to calculate the frozen 19 features.


## Combined source + 30-primary quote-receipt budget (2026-12-23)

The current official [get_line_movement documentation](https://strikerapi.com/docs/get-line-movement) lists **10 credits per call**, a required single `game_id`, hourly updates for games in the next four days, and 500 free credits per month (50 calls, no card). The response contains each bookmaker snapshot's own `captured_at`; use only snapshots with a known capture time and `minutes_before_scheduled_start > 0` for the strict scheduled-kickoff cut. The response's game object can also contain scores and a result for completed games; the private target-quote client must continue rejecting every non-null target-outcome value. Explicit JSON-null placeholders on a still-scheduled fixture are not outcomes.

For the synthetic 115-detail source plan above plus **30 target quote receipts** (one `get_line_movement` call per target fixture), the combined offline budget is:

| Period | Source details + metadata | Quote calls | Total credits |
|---|---:|---:|---:|
| Free period 1 | 496 | 0 | **496** |
| Free period 2 | 85 | 300 (30 calls) | **385** |
| **Total** | **581** | **300** | **881** |

This fits within two 500-credit free periods and leaves 119 credits unused in total. The source planner's 115 detail matches require 12 grouped `get_game` HTTP requests (10 + 2) plus 3 `list_games` metadata pages; the quote receipt phase adds 30 single-game `get_line_movement` calls. Quote calls are allocated only after every source-detail batch has completed, preserving the required source-before-quote order. The executable helper `plan_full_capture_budget` validates that the source catalog is complete, the source-month credits reconcile, and quote capture starts no earlier than the final source month.

**This is a deterministic budget scenario, not a measured provider fixture union or a live entitlement check.** The 115-detail set comes from the synthetic balanced 20-team / 30-round regression schedule. It excludes retries, extra fixture discovery and any provider quota changes. The 30 target `game_id` values and kickoff metadata are assumed available for credit arithmetic; no target-fixture discovery or independent schedule-attestation credits are included. No live target schedule has yet been independently verified, so this budget is not authorization to issue a quote request. The 30 quote receipts are a planning allowance for a 30-primary prospective cohort; they do not themselves create 30 completed forecasts, open target outcomes, or open the separate 30-completed-event evaluation gate. Prospective eligibility remains closed until the preregistered protocol is satisfied.

StrikerAPI quote receipts are **not** the model's market anchor. The original `active_lambda=0` remains the existing project-saved/de-vigged market; `shadow_lambda=1` remains research-only. Never substitute StrikerAPI's odds array or line-movement feed for the frozen market baseline. Raw source and quote responses must remain in owner-only private storage outside the public repository/workspace; never upload them as public GitHub Actions artifacts or write them to Supabase. No account, key, API request, download or credit spend was performed for this plan.

The planner uses `feature_as_of_utc` when supplied, otherwise the planning clock, and applies the same date-only cutoff as the original V2 manifest. When catalog counts are supplied, callers must also supply an exact request-scope receipt of `{league: seriea, stage: league, status: final}` with no team/date filters; this is required because `summary.games` covers every final matching the request filters, not necessarily the whole league. It derives the required free-plan seasons from the upcoming fixture year (target season plus the prior season), requires both season catalogs even when one has zero rows, and rejects catalogs outside that latest-two free-plan window. The projected final league-row count must then equal the provider's `summary.games` count **for every required season**. A truncated page, omitted season or partial pagination fails closed rather than silently changing a team's selected last-30 state window. Without catalog counts, the output explicitly reports `history_catalog_complete=false` and `METADATA_COST_NOT_INCLUDED`; such a result is not an exact minimum plan. The scope receipt is a caller-supplied request contract, not independent proof of the actual HTTP request; the future capture wrapper must bind it to the request arguments and provider response. Duplicate canonical `(date, home, away)` identities fail closed even when provider game IDs differ. It then:

1. projects only `game_id`, `season`, `starts_at`, provider `date`, `status`, `stage`, and home/away team IDs/names from fixture metadata (never scores, results or odds);
2. excludes non-final history and non-league stages;
3. selects the latest 30 prior league matches for each side with provider `date` strictly before the planned quote snapshot UTC date, using canonical V2 team keys for identity and sort order;
4. requests details only for the union of the last 10 overall and last 5 target-venue matches within that 30-match state window;
5. deduplicates detail IDs across both sides and all upcoming fixtures;
6. calculates the exact billable match-detail count, batched HTTP request count and monthly credit batches without network access.

With 6 metadata credits included, 98 detail matches cost 496 credits and fit one free period; 99 cost 501 and require a second period. Team-filtered metadata queries could have different pagination costs; that optimization is not claimed or modeled here.

The credit estimate excludes any separate call used to discover upcoming fixtures. If upcoming fixtures are not already available from an allowed source, add those documented metadata-call costs separately before any capture.

## Required capture protocol if separately authorized

This planner does not authorize or perform capture. Before any later use, the project still needs a private, immutable, source-first capture implementation:

- request `league=seriea`, `stage=league`, `status=final`, and explicit `season=2026` plus `season=2025` metadata pages with `limit=200` and `timezone=UTC` before requesting only the selected last-10/venue-5 `get_game` IDs within each frozen 30-match state window;
- retain only the raw fields needed for the original V2 feature inputs; never persist or inspect the `odds` object;
- fail closed if either team's required goals/corners/yellow/red values are missing or inconsistent;
- record provider `game.updated_at`, local `received_at_utc`, exact raw-response SHA-256, source artifact SHA-256, source workflow HEAD and completed-run timestamp;
- enforce `provider_updated_at <= received_at_utc < artifact_created_at <= source_run_completed_at < quote_snapshot_time < kickoff` for each future market observation;
- keep raw source artifacts private; do not write Supabase or alter schedules, production artifacts, weights, feature definitions or model state.

Provider-level coverage and rights are not yet sufficient proof of every individual fixture's completeness or of upstream licensing for this specific project. The existing source audit therefore remains **HOLD**. No API key, account, provider call, credit spend, download, Supabase write, model inference or protected 2026/27 target-outcome read was performed for this work.


## 2026-12-22 — provider usage-rights and point-in-time timing re-check

The current StrikerAPI Usage Rights page states that storing pulled data, deriving values, research, backtesting and training your own models are allowed on every plan, including the free plan. It also permits commercial apps to show derived statistics, forecasts and model outputs. The restrictions still matter: do not redistribute the underlying data as a dataset/feed/file/API, do not export raw or bulk odds, do not build a competing service, and do not present the data as official league data. Stored data may be retained for internal research after cancellation, but an account must remain open while a product continues serving users. The provider does not grant league rights.

Official sources: https://strikerapi.com/docs/usage-rights and https://strikerapi.com/docs/timing-and-rights.

Point-in-time limitation: match details refresh hourly and daily; a finished match is refetched for about a day and a half, and the current record is overwritten. The current timing page says that, for soccer, changes to finished-game score/status and player/team counting stats are logged after a match ends. The `get_game_revisions` endpoint page documents `game_id` and `player_id` filters plus `revisions[]` fields (`field`, `old_value`, `new_value`, `revised_at`), but no `team_id` filter or team-stat example. The log began in December 2026, so earlier corrections are absent; `revised_at` is when StrikerAPI saw the change, not when the league made it. Therefore this is not a complete historical version store and cannot replace a raw source snapshot captured and hashed before the target quote.

For any separately authorized capture, preserve the exact private `get_game` response bytes and SHA-256 before the target quote, record the provider `game.updated_at` and local capture time, and require `updated_at <= capture_time < quote_time`. Revalidate the source run and artifact receipt before reading any quote. `get_game` costs 5 credits and its example response includes `team_stats.yellow_cards` and `red_cards`, but the formal response-field list currently documents `yellow_cards` and omits `red_cards`; neither card field is consumed until cross-source equivalence is demonstrated. The response also contains an `odds` array, which the feature adapter must ignore/drop and never use as the MARKET_ANCHOR market baseline. `get_team_stats` is not an exact substitute for this league-only history. Its current docs now expose `last` and `venue` aggregate filters, but the endpoint has no `stage` filter, its published method includes league and cup stages alike, it returns per-match averages rather than match rows, and its response has no points field. Until the provider confirms that `last`/`venue` exclude cup-stage games and exposes compatible point counts, it cannot reproduce the frozen 19-feature inputs; the four card-derived features also remain semantically unverified.

Conclusion: provider permission for private V2 research/model training is now explicitly documented on the free plan; rights are no longer the main blocker. Capture remains HOLD until the user separately authorizes an account/key and we verify per-fixture completeness and the source-before-quote/SHA contract. No StrikerAPI request, download, API-key use or credit spend occurred in this run.

## 2026-12-22 — documented get_game multi-match batching

The current official [get_game documentation](https://strikerapi.com/docs/get-game) explicitly supports `game_ids` arrays of up to 10 matches per HTTP request. The price remains 5 credits **per match held**, not per HTTP request. The planner separates `get_game_match_count` (billable detail rows) from `get_game_calls` (actual HTTP requests), and uses the OpenAPI-confirmed maximum of 10 IDs per request. It records `get_game_batching_status=SUPPORTED_OPENAPI_BATCH`. For the synthetic 115-detail fixture, the credit plan remains 581 total source credits across two free periods (98 details / 496 credits, then 17 / 85), with 12 grouped requests. The #1242 validator and #1244 private client now implement this grouped path; exact-head offline evidence is 71 validator tests, 24 private-client tests, and 33 source-capture tests on the later #1253 stack. All remain Draft/unmerged and no live API response has been tested. Live capture remains HOLD pending explicit account/key/credit authorization and owner-only private storage. No API request, key use, download or credit spend occurred.


The offline planner also rejects a custom monthly credit allowance smaller than one `get_game` match price. This prevents a zero-capacity pagination loop and fails closed before any request could be made.


The output contract is now `schema_version=2`: `get_game_calls` means actual HTTP requests, while `get_game_match_count` means per-match billable detail rows. Consumers of the earlier unmerged schema version 1 must not interpret the new field semantics as backward-compatible.


## 2026-12-23 — correction: OpenAPI confirms get_game batching

A second direct read of the current [OpenAPI document](https://mcp.strikerapi.com/openapi.json), specifically `/v1/get_game`, confirms that `game_ids` is present as an array with `minItems=1` and `maxItems=10`; `game_id` is the alternative single-match property. The response schema includes `games[]`, `game_count`, `not_found` and `count`. The prose [get_game page](https://strikerapi.com/docs/get-game) is consistent with that schema: up to 10 IDs per request, charged at 5 credits per match held.

The earlier claim that OpenAPI did not define `game_ids` was a misread and is withdrawn. The planner is restored to the supported maximum of 10 IDs per request. For the synthetic 115-detail fixture, this means 12 HTTP requests (10 + 2) and the same 581 credits across two free periods; batching reduces HTTP request count, not credits.

The response schema types grouped per-match objects generically. The #1242 validator now applies the single-match statistical/identity validator to each grouped `data.games[]` item and proves every requested ID is present exactly once, with no `not_found`, duplicate or unexpected IDs; the parent transport bytes are SHA-bound. This remains an offline code proof only; no live grouped response has been retrieved. No API request, key use, download or credit spend occurred.

## 2026-12-24 — include scheduled fixture-ID discovery in the offline 30-event budget

The previous 881-credit example assumed target fixture IDs were already known and explicitly excluded their discovery cost. This child PR adds a separate `target_fixture_discovery_calls` input to `plan_full_capture_budget`. Each call is priced at the documented 2-credit `list_games` rate. The planner does not infer page count from the number of target quotes: callers must count each scheduled-only page/query actually required by the independently witnessed target window.

The intended lookup is `list_games` with `league=seriea`, `stage=league`, `status=scheduled`, and the official fixture date range. The API documents 2 credits per call and supports date/range filters plus pagination. Its response also includes aggregate `summary` fields for completed matches; the planner's existing `project_game_metadata` reads only fixture identity/time/status/team fields and does not copy or use scores, results, summary, odds or provider probabilities. Do not use `get_schedule` for this identity step: its documented response includes sportsbook lines and a third-party `win_prob` model, neither of which may replace the project's saved/de-vigged market anchor.

### Outcome-blind response gate and strict documented-schema refinement

The public list_games response schema includes a summary over every final match matching the request filters, not only the current page. A scheduled-only page is therefore not assumed to be outcome-blind merely because every row has status=scheduled. The projection now requires the documented summary, the exact all-matching-finals scope statement, a zero completed-match count, and every documented outcome-rate field to be zero or null. A missing summary, missing metric, changed scope, non-zero count or non-zero metric fails closed.

The top-level response, each scheduled game row, and both nested team objects are allowlisted against the currently documented list_games schema. Any new or undocumented field—including an alternate score, outcome, event statistic or market field—fails closed until explicitly reviewed. Each row must have JSON-null result, home.score, and away.score; attendance and shot_coverage must remain null. The projection returns only fixture identity/time/team metadata.

No fallback to get_schedule, odds, provider probabilities, or target results is permitted. This is an offline parser contract only; no API request was made and it does not authenticate the official fixture schedule or source/quote chronology.


For a single 30-target source/quote batch, the aggregate arithmetic is 883 credits (581 history + 2 discovery + 300 quotes), but it is **not an executable schedule**: the 24-hour source-freshness contract forbids carrying a source archive across monthly resets, and the combined batch exceeds the 500-credit allowance. The executable cohort planner instead requires independent, freshly captured batches. For the synthetic 30-event fixture, it uses five batches of 7, 7, 7, 7 and 2 events, costs 2,075 credits total, and packs them into five free periods [478, 478, 478, 478, 163]. Each batch completes scheduled-fixture discovery, source capture and quote receipts within one free period, in discovery-before-source-before-quote order. This is offline synthetic planning only; no provider call or credit spend occurred. The five-discovery / 42-quote scenario remains a separate synthetic test with three periods [496, 495, 20].

This is still an offline budget projection, not an API execution. It does not prove that the official schedule and provider fixture IDs match; `target_fixture_schedule_independently_verified` remains false until the separate official schedule witness and exact fixture-identity binding pass. No provider request, key, credit, quote, model inference, target outcome or database write is used by this planner.


## Schedule-window feasibility is separate from credit feasibility

The offline planner now has a pure source-before-quote window calculation. It accepts only fixture IDs and timezone-aware kickoffs, optionally plus a source-capture timestamp. It does not read scores, results, odds, source bytes, or call StrikerAPI. It always reports runtime source-before-quote verification and source SHA verification as false; actual SHA and collector/server-time receipts remain mandatory.

For the official Lega Serie A 2026/27 Matchday 17 schedule (10 fixtures, 2–3 January 2027), the common 96-hour provider quote window is **2026-12-30 19:45 UTC through 2027-01-02 11:30 UTC** (63h45m). The earliest individual window opens earlier, but the common window for all ten fixtures is set by the last kickoff, Bologna–Juventus. A source archive must be captured no earlier than **2026-12-29 19:45 UTC** to leave at least one quote time within the 24-hour freshness limit; it must still precede the selected quote snapshot and the first kickoff.

The 2026-12-24 current-form source artifact (ID 17769705489, created 12:51:00 UTC) is too old for that future common window and must not be reused for Matchday 17. This is a scheduling calculation only: no StrikerAPI request was made, no quote was captured, no source SHA was re-attested for this future cohort, and no target outcome was read. StrikerAPI quote receipts still do **not** replace the original project-saved de-vigged market (active_lambda=0).

Sources: [Lega Serie A official fixtures](https://en.legaseriea.it/serie-a/fixtures-results); [StrikerAPI line-movement documentation](https://strikerapi.com/docs/get-line-movement).


## 2026-12-25 UTC — list_games nullable terminal page and explicit null-schema refinement

The current official [OpenAPI document](https://mcp.strikerapi.com/openapi.json), operation `POST /v1/list_games`, declares `data.next_offset` as `number|null` and does not mark it required. The terminal page may therefore return `next_offset: null`. The offline scheduled-fixture projection now accepts null as the terminal-page sentinel while still rejecting booleans, negative values, strings and fractional offsets. This prevents a valid last page from being rejected during scheduled identity discovery.

The same OpenAPI response example and the [list_games field reference](https://strikerapi.com/docs/list-games) document `neutral_site`, `attendance`, and `shot_coverage` as JSON null for scheduled fixtures, and `home.abbrev` / `away.abbrev` as team identity fields. The projection now requires those explicit placeholders and non-empty abbreviations rather than treating missing keys as equivalent to JSON null. Unknown or non-null values still fail closed.

This is parser-only regression work. No live StrikerAPI request, API key, credit, quote, market odds, target outcome, Supabase write/DDL, model inference, production artifact, frozen feature/weight/lambda or schedule was changed.


## 2026-12-25 — preserve outcome-blind fixture abbreviations for at-time identity

The scheduled `list_games` projection already required non-empty home/away abbreviations but discarded them from the returned metadata. That left the separate `get_line_at_time` client dependent on caller-supplied abbreviations even when a strict outcome-blind scheduled fixture projection was available.

The projection now preserves `home_team_abbrev` and `away_team_abbrev` in exact home/away order. The pure `bind_at_time_quote_fixture_identity` helper compares the four target identity fields from a re-verified private source receipt (game ID, home team ID, away team ID, kickoff) with one scheduled projection and derives the expected abbreviations from that projection. It emits a deterministic SHA-256 identity digest and keeps the receipt evaluation-ineligible.

This helper is not a source or schedule witness: the caller must still authenticate the exact raw `list_games` response bytes, their SHA, and the source bundle before using it. It performs no network request and does not change the original V2 candidate, 19 features, weights, medians, scaler, lambda, production artifacts, Supabase, or evaluation gate.


## 2026-12-25 — endpoint-accurate at-time quote budget

The at-time capture path uses the documented `get_line_at_time` endpoint at **5 credits per call**, not the separate `get_line_movement` endpoint at 10 credits per call. The offline planner now exposes `plan_at_time_capture_budget` and keeps the endpoint, HTTP method, API path, per-call price, call count and credit total separate. It reuses the existing source-catalog completeness, source-before-quote and 24-hour batch guards.

For the synthetic seven-fixture batch: 406 historical-source credits + 2 scheduled-fixture discovery credits + 35 at-time quote credits = **443 total**, leaving 57 of the 500 monthly free credits. The prior 10-credit line-movement path would cost 478 for the same synthetic batch. An eight-fixture at-time batch is 498 credits (2 remaining); a nine-fixture batch is rejected before quote capture because the source batch alone exceeds the free allowance.

This is deterministic offline arithmetic, not a live entitlement check or a provider call. It does not execute `list_games`, `get_game` or `get_line_at_time`, spend credits, read odds or target outcomes, write Supabase, or make a quote evaluation-eligible. The original project-saved/de-vigged market remains `active_lambda=0`; StrikerAPI quotes remain diagnostic-only with `shadow_lambda=1`.


## 2026-12-25 — endpoint-accurate 30-event cohort budget

The at-time quote correction also applies to the separate 30-event cohort planner. `plan_at_time_cohort_capture_budget` reuses the existing source-first monthly batch packing but prices each target receipt at 5 credits via `get_line_at_time`, not 10 credits via `get_line_movement`. It keeps endpoint-specific call/credit fields separate and leaves the prospective evaluation gate closed.

For the existing synthetic split of 7 + 7 + 7 + 7 + 2 target fixtures, the at-time plan is **1,925 credits across five independent monthly batches**: 443, 443, 443, 443 and 153 credits. This is the same synthetic source workload as the previous 10-credit movement plan (2,075 credits), reduced by 150 quote credits. The batching scenario is not an optimized global minimum and is not a measured live provider cohort.

No provider request, key use, credit spend, quote read, target-outcome read, Supabase operation, model inference, production artifact change or frozen V2 contract change occurs. A planned 30 quote receipts do not equal 30 completed eligible prospective forecasts and do not open the separate evaluation gate.


## 2026-12-25 — four-period synthetic 30-receipt split

The same deterministic fixture generator also supports a denser `8 + 8 + 8 + 6` target split. The endpoint-accurate at-time cohort planner returns four monthly batches of **498, 498, 498 and 388 credits**, for **1,882 credits total**. Each batch remains wholly inside one 500-credit period and retains its own source-before-quote / 24-hour boundary. This is a more credit-efficient synthetic split than the earlier 7 + 7 + 7 + 7 + 2 scenario, but it is still not a measured live provider union or a proof of global optimality.

This remains a budget for 30 planned quote receipts only. It does not mean 30 completed eligible forecasts, does not open the preregistered evaluation gate, and does not authorize provider requests or credit spend.


## 2026-12-26 — at-time endpoint budget correction

The current official [get_line_at_time endpoint documentation](https://strikerapi.com/docs/get-line-at-time) lists **5 credits per call**, not the 10-credit rate of `get_line_movement`. It also confirms that the free plan covers the latest two seasons and that an empty answer is refunded. The endpoint returns the chosen-time `at_time` object and a separate `closing` object; the V2 receipt must retain only the former for the requested timestamp and must not substitute closing prices.

The earlier **881-credit** combined example above is specifically a `get_line_movement` scenario. Do not reuse that figure for `get_line_at_time`: 30 at-time quote calls have a nominal quote cost of **150 credits**. This arithmetic alone is not an executable 30-event plan.

In particular, the synthetic 115-detail source plan totals 581 credits across two free periods. It cannot be treated as one source-first batch followed by quotes in the second period: `plan_full_capture_budget` deliberately rejects a source batch that spans monthly resets, because the newest source capture must remain within 24 hours of its quote. Do not add 581 + 150 and call the result a valid single-batch plan. The correct offline entrypoint is `plan_at_time_cohort_capture_budget`, supplied with separate per-batch source plans. Each batch must contain its own complete source detail, schedule-discovery allowance and at-time quote calls, fit within one monthly allowance, and preserve source-before-quote order. A valid cohort total can only be reported after the actual target fixtures and their per-batch history unions are known.

The current rendered [get_line_at_time page](https://strikerapi.com/docs/get-line-at-time) shows `books[].at_time.prices` as a **string** placeholder (`"{...}"`), while the current [OpenAPI 3.1 response schema](https://mcp.strikerapi.com/openapi.json) declares `at_time.prices` as an object with string keys and numeric-or-null values. The OpenAPI schema also allows optional `is_pregame` and `minutes_before_start` fields that the rendered example omits. This is a real provider-documentation mismatch, not evidence that either representation has been observed in a live response.

A direct inspection of the OpenAPI response block adds a second contradiction: its `at_time.prices` schema is an object, but the OpenAPI example in that same response block still serializes `prices` as a string. Thus the mismatch is not only between the rendered endpoint page and OpenAPI; the OpenAPI schema and its own example disagree. The current docs page was marked updated 48 minutes before this review. This remains unresolved without a real owner-authorized response or written provider clarification.

The validator therefore accepts either documented container as an opaque private payload: a non-empty string, or a non-empty object whose values are finite numbers or null. It preserves the exact raw response bytes and SHA separately. It does **not** parse string contents, infer price key semantics, convert American/decimal odds, calculate probabilities, or construct the original market anchor. `market_anchor_available` remains false.

The strict scheduled-kickoff cut is independently computed from the witnessed `scheduled_start` and each `captured_at`: the capture must be strictly earlier than the scheduled kickoff. The provider's `is_pregame` flag is not accepted as a substitute because the timing guide says it can remain true for captures made after the scheduled time; if optional provider fields are present, malformed or explicitly non-pre-game values fail closed. No `minutes_before_scheduled_start` field is documented in this endpoint's OpenAPI response, so the validator computes that interval from the authenticated timestamps.

Official checks: [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), [data timing and rights](https://strikerapi.com/docs/timing-and-rights), [usage rights](https://strikerapi.com/docs/usage-rights). The provider says data may be stored and used for research/model training on the free plan, but raw/bulk odds redistribution is prohibited and no per-dataset source list or full record-revision history is supplied. These limits do not change the project's original `active_lambda=0` market anchor; StrikerAPI receipts remain source/quote evidence only.

No provider request, account/key use, credit spend, target-outcome read, Supabase operation or model change was performed for this correction.


## 2026-12-26 — get_team_stats adds last/venue aggregates; exact V2 parity still fails closed

A fresh read of the official [`get_team_stats` documentation](https://strikerapi.com/docs/get-team-stats) on 2026-12-26 shows two parameters now documented: `last` (each club's most recent N matches) and `venue` (`home` or `away`). The endpoint remains 5 credits per call. This is a material addition compared with the earlier season-only description and is recorded here rather than relying on the stale wording.

It still cannot replace the original V2 history adapter. The documented parameter list has no `stage` selector, while the response method says its season aggregate includes league and cup stages alike. The `last`/`venue` wording does not establish that cup matches are excluded. The response is aggregate per-match averages, not an auditable set of individual match rows, and its documented fields contain no points/wins/draws/losses value from which the original `diff_points_5`, `diff_points_10` and `diff_points_venue5` can be reproduced. Yellow/red card totals also remain outside the verified feature mapping because the original Football-Data `HY/AY/HR/AR` semantics have not been established as equivalent, including second-yellow treatment.

Therefore `get_team_stats` may be considered only as a separate diagnostic cross-check until the provider documents league-stage-only behavior and exact point/card semantics. It must not be used to fill or replace any of the frozen 19 inputs. The existing source plan remains based on `list_games` with `stage=league`, followed by exact selected `get_game` detail rows, and continues to discard the `get_game.odds` field. No credit plan was reduced on the basis of this endpoint update.

Official evidence: [`get_team_stats`](https://strikerapi.com/docs/get-team-stats) (last/venue parameters, 5-credit cost, response fields and mixed-stage method); [`list_games`](https://strikerapi.com/docs/list-games) (explicit `stage=league` filter); [original frozen feature builder](https://github.com/MaksimBlud/football-ai/blob/main/historical_football_signal_lab.py) (19-feature calculation). No provider request, API key use, credit spend, Supabase operation, outcome read, inference, model change or workflow schedule change was performed.


## 2026-12-26 — card-field parity and credit-boundary correction

The original source's card semantics are now pinned to the live official Football-Data notes: `HY/AY` are team yellow-card counts and `HR/AR` are team red-card counts. The notes explicitly distinguish second-yellow dismissals: in European games the initial yellow is counted as a yellow **plus** a red; English and Scottish yellow-card totals do not include that initial yellow when a second yellow converts to red. Serie A therefore requires the European mapping, not the English/Scottish mapping. See [official Football-Data notes](https://www.football-data.co.uk/notes.txt).

The current StrikerAPI public documentation does not yet prove that mapping:

- `get_game`'s example includes `yellow_cards` and `red_cards`, but its formal response-field list documents `yellow_cards` and omits `red_cards`.
- `get_events(kind=cards)` costs 10 credits per call and requires one `game_id`; the public schema returns `events[].type` and `team_id`, but does not enumerate card event types or state how a second-yellow dismissal is represented.
- The `get_events` endpoint accepts `league=seriea` and `kind=cards`, but the public Serie A page publishes only aggregate match-event coverage and does not break card-event coverage out by season. The `2011-12` card-coverage statement in the `get_game` documentation is explicitly for the Premier League and must not be extrapolated to Serie A.

No authenticated StrikerAPI response or same-match Football-Data/StrikerAPI reconciliation was available in this run. Therefore the adapter continues to set `HY`, `AY`, `HR`, and `AR` to missing and uses only the frozen candidate's existing median imputer. The honest coverage is **15/19 observed source features plus four frozen-imputed card features**, not 19/19 observed. No feature definition, order, weight, scaler, imputer, candidate hash, or lambda is changed.

The existing **1,882-credit** 8/8/8/6 plan covers the current `get_game` history-detail batches, metadata discovery, and 30 `get_line_at_time` quote receipts; it does **not** include `get_events` card reconciliation. For the separate synthetic 115-unique-history-detail union, one additional `get_events(kind=cards)` call per detail match would add 1,150 credits (10 × 115). This is only an incremental illustration, not a valid 24-hour source-fresh cohort schedule: the 8/8/8/6 batches would have to be recalculated independently, and a batch that exceeds 500 free credits must be split rather than carried across a monthly reset. No paid tier, API call, or credit spend is authorized or used.

**Hold condition:** keep the four card features imputed until an authenticated, privately retained, SHA-verified same-match sample demonstrates the Serie A second-yellow mapping against the original source semantics. Do not claim full 19/19 source coverage before that check.

## 2026-12-27 correction — 96-hour rolling-window budget

The earlier 881-credit arithmetic is an alternative synthetic scenario using 30 `get_line_movement` receipts at 10 credits each. It is **not** a complete, validated 30-primary-event capture budget because it does not account for rolling source refreshes across the full target period.

The newer direct-main [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241), exact HEAD `a0eb451cb414ee613cb358b4aca019254f1b8ee5`, is the current planner authority. It caps one quote window at 96 hours because the provider documents hourly refresh only for matches in the next four days. Its synthetic one-window example is 12 target fixtures over four future UTC dates: 40 quote credits (10 per UTC date) + 2 schedule-page credits + 581 source-history credits = 623 credits, allocated 496 + 127 across two monthly free periods.

A 30-target cohort spread across ten days needs three rolling windows (4 + 4 + 2 days), with a new schedule witness and a refreshed/revalidated source archive before each window so newly completed matches are not omitted. The current planner does not yet budget the incremental source updates or prove source freshness across all three windows. Therefore **there is no complete 30-event end-to-end credit budget yet**. Do not present 881, 683, or 623 as the total cost of the full 30-event cohort; 623 applies only to the synthetic 12-target single-window example.

All figures remain synthetic planning only. No StrikerAPI key, request, download or credit spend occurred; no Supabase operation or target-outcome read occurred.


## 2026-12-31 correction — 30-event cohort budget with fresh source per batch

The earlier **881-credit / two-period** section above is not a valid budget for the complete 30-primary prospective cohort. It assumes one 115-detail source capture can be reused for all 30 quote receipts. That conflicts with the planner's 24-hour source-freshness boundary and the current cohort contract, which requires an independent source-first capture batch for each target group. The 881-credit arithmetic is retained as a historical single-source-plan scenario only; it must not be used as the 30-event cohort estimate.

The current `plan_at_time_cohort_capture_budget` regression uses four independent source plans with an 8/8/8/6 target split. It includes one target-fixture discovery call per batch, each batch's source details, and 5-credit `get_line_at_time` quote receipts:

| Free monthly period | Targets | Source plan | Fixture discovery | At-time quote calls | Total |
|---|---:|---:|---:|---:|---:|
| 1 | 8 | 456 | 2 | 40 | **498** |
| 2 | 8 | 456 | 2 | 40 | **498** |
| 3 | 8 | 456 | 2 | 40 | **498** |
| 4 | 6 | 356 | 2 | 30 | **388** |
| **Total** | **30** | **1,724** | **8** | **150** | **1,882** |

The exact offline regression is `test_thirty_event_at_time_cohort_fits_four_free_periods_with_8_8_8_6_split`. It asserts 4 batches / 4 monthly periods, totals `[498, 498, 498, 388]`, 1,882 credits overall, and no provider calls, target-outcome reads or evaluation-gate opening. The estimate is still synthetic, not a measured live fixture-ID union or a guarantee of future free-plan entitlement; retries, missing records, additional discovery, witness work or quota changes can increase the requirement.

This means the current code-tested plan is **four free monthly 500-credit allowances**, not two, if the 30-event cohort is executed with independent fresh source bundles. No API request, key use, estimate-only call, download or credit spend was performed. The 30 quote receipts would not themselves open the separate 30-primary-completed-event evaluation gate, and StrikerAPI quotes remain separate from the original saved/de-vigged market (`active_lambda=0`).


## 2026-12-31 card diagnostics — observed, not mapped

The current official [get_game response example](https://strikerapi.com/docs/get-game) contains team-level `yellow_cards` and `red_cards`, plus player-level card fields. Its formal response-field list explicitly documents `team_stats[].yellow_cards` but does not document `team_stats[].red_cards` or define how a second-yellow dismissal contributes to either total. The [get_events schema](https://strikerapi.com/docs/get-events) exposes `events[].type` as a string but does not publish an enum or second-yellow counting rule.

The original Football-Data [column notes](https://www.football-data.co.uk/notes.txt) define `HY`, `AY`, `HR`, and `AR` at lines 37–45 and state that English/Scottish yellow-card totals exclude the initial yellow when a second yellow becomes a red, while European games count that yellow as well as the red. That distinction makes an unverified provider-to-CSV mapping unsafe for the original Serie A V2 contract.

The offline prequote validator now preserves numeric provider card totals in a separate `provider_card_diagnostics` projection, tied to the same parent raw-response SHA and per-match receipt. It labels the diagnostic `COMPLETE_NOT_MAPPED` or `PARTIAL_OR_MISSING_NOT_MAPPED`, with `semantics_equivalent_to_football_data=false` and `feature_input_used=false`. The model-facing `team_stats.yellow_cards/red_cards` remain null, so the original `HY/AY/HR/AR` inputs remain missing and the frozen imputer remains unchanged.

This is preparation for a later paired historical-fixture semantic audit only. It is not proof of parity and does not open the card-feature gate. No live provider request, API key use, credit spend, Supabase operation, target-outcome read, inference, training, promotion, or production artifact change occurred.


## 2026-12-31 — account-specific free-credit entitlement is not verified

A fresh check of the official [Terms of Service, section 4](https://strikerapi.com/terms) confirms that 500 credits is a **nominal free-tier cap**, not an unconditional promise that every account receives another 500 credits each month. A new account starts with 500 credits. A monthly top-up to 500 is made within about three days after the signup anniversary only if the email is verified, there is no active or past-due paid subscription, and the total balance is below 500. Free credits do not stack or roll over. The same terms also allow storing data and using it for research, backtesting and training one's own models, while prohibiting redistribution of raw/bulk odds or the data as a standalone feed or dataset.

The offline planner now reports:
- `free_plan_allowance_basis=DOCUMENTED_NOMINAL_FREE_TIER_CAP`;
- `free_plan_account_entitlement_verified=false`;
- `free_plan_top_up_conditions_verified=false`.

The synthetic four-period 1,882-credit 30-receipt plan therefore remains a **conditional arithmetic scenario**. It is not proof of this account's current balance, verified-email status, subscription status, next top-up date or entitlement. No account was accessed, no API key was used, no estimate-only or provider request was made, and no credits were spent. The original V2 candidate, 19-feature contract, weights, imputer, scaler, lambdas and evaluation gates remain unchanged.


## 2027-01-01 recheck — confirm the implemented at-time endpoint price

The exact quote capture implementation in `serie_a_v2_strikerapi_at_time_quote_capture.py` sets `QUOTE_API_URL=/v1/get_line_at_time`; it does not call `get_line_movement`. The current official [get_line_at_time documentation](https://strikerapi.com/docs/get-line-at-time) prices the endpoint at **5 credits per call**, with `estimate_only` available, and documents 500 credits/month as the nominal free-plan cap. Its request is for one `game_id` and one market/time; the response includes `books[].at_time.captured_at` and a separate `closing` object. The validator must continue to project only `at_time` and discard closing/change fields.

The existing 2026-12-31 **four-independent-source-batch** cohort plan already uses this 5-credit endpoint. Its 8/8/8/6 target split, separate source archive per batch, 24-hour source freshness, and one target-fixture discovery call per batch remain the correct conservative synthetic plan:

| Free monthly period | Targets | Source plan | Fixture discovery | At-time quote calls | Total |
|---|---:|---:|---:|---:|---:|
| 1 | 8 | 456 | 2 | 40 | **498** |
| 2 | 8 | 456 | 2 | 40 | **498** |
| 3 | 8 | 456 | 2 | 40 | **498** |
| 4 | 6 | 356 | 2 | 30 | **388** |
| **Total** | **30** | **1,724** | **8** | **150** | **1,882** |

The earlier 881-credit / two-period scenario reused a single 115-detail source capture across quote receipts and is not a valid complete 30-event cohort budget under the 24-hour freshness rule. The 731-credit arithmetic appended in the initial Jan 1 recheck is also withdrawn: it incorrectly split one source plan across monthly periods and therefore reused stale source data. **Do not use 731 or 881 as the complete cohort budget.** The current code and regression `test_thirty_event_at_time_cohort_fits_four_free_periods_with_8_8_8_6_split` assert four fresh batches / four nominal 500-credit periods and 1,882 credits overall.

The 1,882-credit figure remains synthetic, not a measured live fixture-ID union or proof of this account's free-credit entitlement. The current docs confirm endpoint pricing only; no account was accessed, no API key or estimate-only call was used, no provider request was made, and no credits were spent. Each source archive must be captured and SHA-attested before its own at-time quote receipts, preserving strict source < at-time captured_at < kickoff. No target-outcome read, Supabase operation or model inference occurred in this documentation recheck.
