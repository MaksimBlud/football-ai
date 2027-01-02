# MARKET_ANCHOR_1X2_V2 — StrikerAPI minimum-credit and batched-request plan (research only)

**Checked:** 2026-12-23. **Decision remains HOLD for live capture.**

> **2027-01-02 credit-period clarification:** The “month” and `monthly_batches` calculations below are synthetic 500-credit capacity buckets only. The provider's conditional top-up is tied to the account signup anniversary and current balance; the actual account anniversary, eligibility and balance are not verified. These buckets cannot establish that the account can execute the plan without paid credits. This note and the companion planner do not create an account, call the provider, spend credits, read odds, read target outcomes, write Supabase, or change the frozen model.


## 2026-12-30 endpoint-schema refresh — exact feature completeness remains the constraint

Fresh official documentation and OpenAPI were re-read on 2026-12-30. No StrikerAPI request, estimate-only call, API-key operation, account creation, download or credit spend was performed.

- `get_team_stats` costs 5 credits and now documents `last=1..20` and `venue=home|away`. Its response is per-match averages and includes goals for/against, corners, yellow cards and `red_cards_total`; it does **not** expose `corners_against`, points, or exact match-level identities/timestamps. It may cross-check a subset, but it cannot replace the frozen per-match history required to compute all 19 inputs. The 115-detail synthetic union remains, but 581 credits is only a two-bucket arithmetic estimate, not verified provider-period feasibility: the account signup anniversary, eligibility and remaining balance are unknown (see open Draft PR #1298). This is not a measured live fixture union.
- `get_game` costs 5 credits per held match (up to 10 IDs in one HTTP request, still 5 credits per match). Its example shows `team_stats[].red_cards`, but the page's formal response-field list only enumerates `yellow_cards`; treat red-card completeness as unverified. The response also contains target score/result and an odds array. Only verified completed **prior** matches may be used for lagged features; target fixtures must not be queried through this endpoint, and the odds array must be discarded rather than substituted for the original market anchor.
- `get_events` costs 10 credits; the formal `events[].type` is a string with no documented enum. This does not resolve direct-red versus second-yellow semantics for the four frozen card-derived inputs.
- `get_game_revisions` costs 2 credits. The current OpenAPI response includes `stat_changes[]` with `scope=team|player`, but the request has no team-ID filter; the endpoint page describes score/status revisions and omits that response block, while the timing page says team counting-stat changes are logged. The log began in December 2026 and is not a complete historical version store. Treat it only as a correction signal, not proof of first-seen team-stat values.
- `get_line_at_time` remains a separate quote candidate: its docs page says `at_time.prices` is a string, the OpenAPI schema says object, and the example serializes a string. It returns both `at_time` and a later `closing` block; only an independently validated `at_time` projection may be retained. The schema mismatch and lack of an authorized live-wire response keep quote capture on HOLD.
- The current usage-rights page permits private storage, research, backtesting and training one's own models on every plan while the account remains open, but prohibits raw dataset/feed and raw/bulk odds redistribution, grants no league rights and publishes no per-dataset upstream source list. The docs advertise 500 free credits per month and no card. This is permission language, not proof of upstream lineage, field completeness or a live entitlement. No key/account was inspected or created.
- The current Serie A page lists 160 matches for 2026-27 and 380 for 2025-26, with free history limited to the latest two seasons. These are provider coverage counts, not per-field completeness or source-first timestamps.

**Decision remains HOLD for live capture.** Do not lower the frozen 19-feature completeness requirement, change the 115-detail planner, use imputer medians as a substitute for missing provider fields, or change any candidate weights/contract. The original `active_lambda=0` market and `shadow_lambda=1` research-only split remain unchanged.

## Why the exact 30-match window matters

The original `historical_football_signal_lab.py` stores a `deque(maxlen=30)` per team. The 19 frozen features then compute 5-match and 10-match overall means and 5-match venue means **inside that 30-match deque**. The V2 as-of manifest adds a second strict rule: because the original Football-Data history is date-only, it excludes **every match on the quote snapshot's UTC calendar date**, even if that match's kickoff was earlier than the quote. The planner therefore uses the provider's date-only `date` field (not `starts_at`'s UTC date) and selects the latest **30 completed league matches per team with match date strictly before the quote snapshot UTC date**. It groups and sorts by the same canonical home/away team keys as the V2 manifest. A venue match older than the latest 30 is not part of the original feature builder's state and must not be added.

The planner pins four sources: `historical_football_signal_lab.py` Git blob SHA `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, `serie_a_v2_asof_feature_manifest.py` SHA `06393c494e454149e679b2a0826c194de94ed3f5`, `serie_a_runtime_config.py` SHA `305472ca129459bda69a55a1c1c9501b3aea7b51`, and `league_runtime_config.py` SHA `2bf99d6f80552021affff3a16c74019e3e78f633`. CI verifies all four exact blobs. Provider team names are not treated as canonical automatically: the caller must apply the existing V2 team-alias mapping and supply `home_team_key` / `away_team_key`; no alias or model feature is changed here.

## Current provider documentation

Official pages checked on 2026-12-22:

- [StrikerAPI Serie A coverage](https://strikerapi.com/serie-a): page says data updated Dec 22, 2026; 2026-27 has 160 matches / 14,775 events, 2025-26 has 380 matches, box scores are held from 2007-08, and the free plan covers the latest two seasons.
- [get_game](https://strikerapi.com/docs/get-game): 5 credits per held match. The current endpoint accepts `game_ids` with up to 10 matches in one HTTP request; each match is still charged at 5 credits. One response groups the per-match result objects and includes team box scores, goals, shots, corners, yellow/red cards, key events and odds. The original V2 input needs team goals, corners, yellow/red cards and points derived from the completed score. `get_events` is not needed for those 19 features and costs 10 credits per call.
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

For any separately authorized capture, preserve the exact private `get_game` response bytes and SHA-256 before the target quote, record the provider `game.updated_at` and local capture time, and require `updated_at <= capture_time < quote_time`. Revalidate the source run and artifact receipt before reading any quote. `get_game` costs 5 credits and exposes match-level `team_stats` including goals, corners, yellow cards and red cards, but also returns an `odds` array: the feature adapter must ignore/drop that array and never use StrikerAPI odds as the MARKET_ANCHOR market baseline. `get_team_stats` is not a substitute: it returns season-level averages over league and cup matches, not exact match rows.

Conclusion: provider permission for private V2 research/model training is now explicitly documented on the free plan; rights are no longer the main blocker. Capture remains HOLD until the user separately authorizes an account/key and we verify per-fixture completeness and the source-before-quote/SHA contract. No StrikerAPI request, download, API-key use or credit spend occurred in this run.

## 2026-12-22 — documented get_game multi-match batching

The current official [get_game documentation](https://strikerapi.com/docs/get-game) explicitly supports `game_ids` arrays of up to 10 matches per HTTP request. The price remains 5 credits **per match held**, not per HTTP request. The planner separates `get_game_match_count` (billable detail rows) from `get_game_calls` (actual HTTP requests), and uses the OpenAPI-confirmed maximum of 10 IDs per request. It records `get_game_batching_status=SUPPORTED_OPENAPI_BATCH`. For the synthetic 115-detail fixture, the credit plan remains 581 total source credits across two free periods (98 details / 496 credits, then 17 / 85), with 12 grouped requests. The #1242 validator and #1244 private client now implement this grouped path; exact-head offline evidence is 71 validator tests, 24 private-client tests, and 33 source-capture tests on the later #1253 stack. All remain Draft/unmerged and no live API response has been tested. Live capture remains HOLD pending explicit account/key/credit authorization and owner-only private storage. No API request, key use, download or credit spend occurred.


The offline planner also rejects a custom monthly credit allowance smaller than one `get_game` match price. This prevents a zero-capacity pagination loop and fails closed before any request could be made.


The output contract is now `schema_version=2`: `get_game_calls` means actual HTTP requests, while `get_game_match_count` means per-match billable detail rows. Consumers of the earlier unmerged schema version 1 must not interpret the new field semantics as backward-compatible.


## 2026-12-23 — correction: OpenAPI confirms get_game batching

A second direct read of the current [OpenAPI document](https://mcp.strikerapi.com/openapi.json), specifically `/v1/get_game`, confirms that `game_ids` is present as an array with `minItems=1` and `maxItems=10`; `game_id` is the alternative single-match property. The response schema includes `games[]`, `game_count`, `not_found` and `count`. The prose [get_game page](https://strikerapi.com/docs/get-game) is consistent with that schema: up to 10 IDs per request, charged at 5 credits per match held.

The earlier claim that OpenAPI did not define `game_ids` was a misread and is withdrawn. The planner is restored to the supported maximum of 10 IDs per request. For the synthetic 115-detail fixture, this means 12 HTTP requests (10 + 2) and the same 581 credits across two free periods; batching reduces HTTP request count, not credits.

The response schema types grouped per-match objects generically. The #1242 validator now applies the single-match statistical/identity validator to each grouped `data.games[]` item and proves every requested ID is present exactly once, with no `not_found`, duplicate or unexpected IDs; the parent transport bytes are SHA-bound. This remains an offline code proof only; no live grouped response has been retrieved. No API request, key use, download or credit spend occurred.

## 2026-12-27 — free get_odds request planner aligned to the official endpoint contract

The earlier `plan_full_capture_budget` remains a conservative plan for one `get_line_movement` call per target. The original V2 source-first quote path now has a separate offline planner for `POST /v1/get_odds`, using the official OpenAPI rules checked 2026-12-27:

- one `game_id`: 5 credits per match;
- `date` / `date` + `end_date`: 10 credits per UTC day; the API accepts up to 7 days and 40 matches per page, but the planner conservatively caps a quote window at 4 days because the provider says odds refresh hourly only for matches in the next four days;
- the parser rejects same-UTC-day date batches to avoid responses that could contain completed fixtures, so same-day targets are planned as single-game calls;
- future date batches are used only when at least two target fixtures share a day and a caller-supplied complete schedule count shows the whole range fits the first 40-game page;
- absent schedule counts or counts above 40 fall back to per-game requests; a count smaller than the target count fails closed;
- contiguous date-batch days are grouped only while the range is at most 4 days (the conservative refresh horizon) and the summed provider schedule count is at most 40.

The planner exposes the exact request bodies, target IDs, request mode, provider-match count, day count and credit cost. It does not call the provider, read odds/outcomes, run inference or assert that caller-supplied schedule counts are attested. A future capture wrapper must bind the exact `list_games` schedule bytes and SHA to a server witness, then create a target-specific quote manifest/witness for each target in a shared `get_odds` response.

### Synthetic single-window budget example — not live provider data

For 12 target fixtures arranged as 3 targets per day over four consecutive future UTC dates, with a witnessed schedule count of 10 Serie A matches per date and all kickoffs within 96 hours of the request clock:

- one `get_odds` date-range HTTP request covers the four dates and 40 scheduled fixtures;
- quote cost is 10 credits per UTC day × 4 days = **40 credits**;
- one `list_games` schedule-discovery page adds 2 credits;
- the existing 115-match historical source plan remains 581 credits across two free periods (496 + 85);
- after the source archive is complete, the 2-credit schedule discovery and 40-credit quote capture fit into the second period: 85 + 2 + 40 = 127;
- combined source + schedule + quote cost is **623 credits across two 500-credit periods**, assuming source completeness and exact source/schedule/quote witnesses are later proven.

The provider's public page says odds refresh hourly for matches in the next four days. The planner therefore rejects target kickoffs more than 96 hours after the request clock, even though the API accepts date ranges up to seven days. This is a conservative capture horizon, not a claim that the API can never return a farther-out line.

A 30-target cohort spread across 10 days cannot be treated as one capture window. It needs at least three rolling windows (4 + 4 + 2 days), with a new schedule witness and a source archive that is revalidated/refreshed before each window. The current combined planner budgets one quote window only; it does not yet budget incremental historical matches or prove source freshness across a multi-window cohort. Therefore the earlier 683-credit 30-target estimate is superseded and must not be used as a full-cohort budget. The true free-credit cost for 30 valid prospective events remains unproven.


The planner keeps `active_lambda=0` as the existing market and `shadow_lambda=1` as research only. StrikerAPI quotes remain chronology evidence, not the original market anchor. `market_anchor_available=false`, `target_outcomes_read=false`, `provider_calls_performed=false`, and the prospective evaluation gate remains closed.

No StrikerAPI request, API key use, credit spend, Supabase operation, outcome read, model inference, training/refit, production artifact change, cron change, main update or merge occurred.

## 2026-12-27 — provider rights and timing constraints rechecked

The current StrikerAPI usage-rights page explicitly permits storing data, deriving values, research, backtesting and training one's own models on every plan, including Free. It prohibits redistributing raw odds/lines as a bulk feed, export, file or dataset; it also says the provider does not publish a source list per dataset and supplies data best-effort, with possible late, incomplete, duplicate or retroactively changed values. The project can use the provider for private V2 research, but raw quote bundles must remain private and the source's lineage/compatibility still requires independent verification.

The same provider page says `captured_at` is the actual line capture time; opening/closing are the first/last pre-game captures, and a closing line may be captured slightly after the scheduled start if it is still before the sportsbook's own start. For a strict cut at scheduled kickoff, keep only rows with `minutes_before_scheduled_start > 0`. The V2 get_odds parser already enforces that stricter condition rather than relying on `is_pregame` alone.

Football-Data's current fair-use policy remains limited to personal betting/academic research with manual or light automation no more than twice weekly, and explicitly excludes AI data-training projects using automated bots/scrapers. The existing daily Football-Data workflow therefore remains behind the unmerged default-deny root hold; no new automated Football-Data capture is authorized by this report.

Sources checked 2026-12-27: [StrikerAPI usage rights](https://strikerapi.com/docs/usage-rights), [StrikerAPI timing and rights](https://strikerapi.com/docs/timing-and-rights), [StrikerAPI coverage/pricing](https://strikerapi.com/), [Football-Data fair-use policy](https://football-data.co.uk/contact.php).


## 2026-12-27 safety correction — free-plan cap and unknown prior usage

All offline source and quote budget entrypoints now reject a caller-supplied monthly allowance above the documented 500-credit Free plan. A larger allowance would silently plan against paid credits, which is not permitted for this V2 recovery task. Lower test/planning caps remain supported.

Budget outputs explicitly state that prior account-wide StrikerAPI usage is not included, the actual remaining balance is not verified, a provider-dashboard quota preflight is required, and no provider calls are authorized. Any `remaining_credits` field is nominal headroom before prior account usage, not proof of available credits. No API call or credit was spent.


## 2027-01-02 — approved-candidate at-time quote planner

The earlier `get_line_movement` and `get_odds` planners remain offline-only legacy scenarios. They are **not** the project runtime-allowlisted quote path. The only quote endpoint retained as an approved candidate by the V2 rights-gate work is `POST /v1/get_line_at_time`; runtime access is still HOLD and no provider call is authorized.

The credit planner now has `plan_get_line_at_time_quote_requests()` and `plan_full_capture_budget_with_get_line_at_time()`. They model exactly one game per request at **5 credits**, with no date batching. Each planned request binds a source archive SHA-256, source capture time, parent workflow completion time, request time and scheduled kickoff. Planning rejects a missing/invalid SHA, a source parent completing at or after the request, a source archive older than 24 hours, a request at/after kickoff, duplicate game IDs, or a naive timestamp. The combined planner allocates the at-time requests only after the source batches and never performs a provider request.

The requested `at` timestamp is not the provider's actual `at_time.captured_at`. A future runtime must still verify each bookmaker's actual capture time is strictly after the source archive and strictly before kickoff. The current endpoint page/OpenAPI mismatch for `at_time.prices` remains unresolved; the plan records `DOCS_OPENAPI_MISMATCH`, leaves runtime authorization false, and does not use the later `closing` block. StrikerAPI receipts remain chronology evidence only, not the frozen market anchor; `active_lambda=0`, `shadow_lambda=1`.

**Budget correction:** a synthetic seven-fixture source plan with 93 historical detail matches costs 468 credits before quote receipts. Seven `get_line_at_time` requests add 35 credits, for **503 total**. The planner therefore places six quote calls in the first 500-credit scenario bucket (498 total) and one in the next bucket (5 credits). This is a synthetic allocation, not an account-balance or signup-anniversary check. No live schedule was verified, no provider request or credit spend occurred, and no protected target outcome was read.


## 2027-01-02 — partial provider revision log is not a full point-in-time archive

The current StrikerAPI data-timing page now says that, since December 2026, changes to final score/status **and player/team counting stats after a game ends** are logged. However, the `get_game_revisions` endpoint page still explicitly documents score/status revisions and player-scoped revisions; it does not enumerate the team-stat field contract. The provider also states that most current records are overwritten and earlier versions/revision IDs are not retained. Treat this as a partial correction signal, not complete per-record version history. No initial pre-December-2026 revision history is established.

The separate `get_changes_since` endpoint is a one-credit cursor feed whose correction events can include final-score changes. It must not be called for a league-wide scope before the protected-outcome gate, because that could expose target results. A future historical-input-only audit may use game-specific revision requests only after the field contract and rights are verified; no such request was made in this run.

This new documentation does not clear the source-rights or feature-completeness HOLD. The source archive SHA and local capture/parent timestamps remain mandatory, and every at-time bookmaker `captured_at` must still be checked against the source archive and scheduled kickoff. No API call, key use, credit spend, target-outcome read, or market-anchor substitution occurred.
