# MARKET_ANCHOR_1X2_V2 — StrikerAPI minimum-credit and batched-request plan (research only)

**Checked:** 2026-12-22. **Decision remains HOLD for live capture.** This note and the companion planner do not create an account, call the provider, spend credits, read odds, read target outcomes, write Supabase, or change the frozen model.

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

For the synthetic balanced 20-team / 30-round test schedule, the union contains 300 unique 30-window match identities but only 115 unique detail matches for the last-10/venue-5 feature inputs. This is a deterministic regression fixture, **not** a measured provider match-ID union. At 5 credits per detail, it costs 575 detail credits plus 6 metadata credits = **581 credits**, or two 500-credit free monthly periods. The planner splits the detail work into 98 billable match details in month one (496 credits including metadata) and 17 in month two (85 credits). Although the prose endpoint page now claims a 10-match `game_ids` request limit, the current OpenAPI request schema still requires `game_id`, does not define `game_ids`, and sets `additionalProperties=false`. Until those contracts agree or the provider confirms the request shape, the executable plan conservatively uses one match per HTTP request: **115 HTTP requests**. No live request was made to test the undocumented batch shape. If a caller deliberately archives every match detail in the full 30-window state, the synthetic upper bound is 300 billable details / 1,500 detail credits; that is not required merely to calculate the frozen 19 features.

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

Point-in-time limitation: match details are refreshed hourly and daily; a finished match is refetched for about a day and a half, and its current record is overwritten. The provider does not retain per-record revisions for team statistics. The new `get_game_revisions` endpoint logs only final-score/status changes, began in December 2026, and does not cover player/team-stat corrections. Therefore retrospective pulls cannot prove what corners/cards/goals data was available at an earlier quote time.

For any separately authorized capture, preserve the exact private `get_game` response bytes and SHA-256 before the target quote, record the provider `game.updated_at` and local capture time, and require `updated_at <= capture_time < quote_time`. Revalidate the source run and artifact receipt before reading any quote. `get_game` costs 5 credits and exposes match-level `team_stats` including goals, corners, yellow cards and red cards, but also returns an `odds` array: the feature adapter must ignore/drop that array and never use StrikerAPI odds as the MARKET_ANCHOR market baseline. `get_team_stats` is not a substitute: it returns season-level averages over league and cup matches, not exact match rows.

Conclusion: provider permission for private V2 research/model training is now explicitly documented on the free plan; rights are no longer the main blocker. Capture remains HOLD until the user separately authorizes an account/key and we verify per-fixture completeness and the source-before-quote/SHA contract. No StrikerAPI request, download, API-key use or credit spend occurred in this run.

## 2026-12-22 — documented get_game multi-match batching

The current official [get_game documentation](https://strikerapi.com/docs/get-game) now explicitly supports `game_ids` arrays of up to 10 matches per HTTP request. The price remains 5 credits **per match held**, not per HTTP request. The planner separates `get_game_match_count` (billable detail rows) from `get_game_calls` (actual HTTP requests), but sets the effective request batch size to **1** because the machine-readable OpenAPI contract is stricter than the prose page. It records `get_game_documented_game_ids_max=10` and `get_game_batching_status=HOLD_DOCS_OPENAPI_CONFLICT`. For the synthetic 115-detail fixture, the credit plan remains 581 total credits across two free periods (98 details / 496 credits, then 17 / 85), and the executable request count remains **115**. The previously calculated 12-request plan is withdrawn until the provider's docs and OpenAPI agree. The companion #1242 validator also accepts only a single-match response shape. No API request, key use, download or credit spend occurred.


The offline planner also rejects a custom monthly credit allowance smaller than one `get_game` match price. This prevents a zero-capacity pagination loop and fails closed before any request could be made.


The output contract is now `schema_version=2`: `get_game_calls` means actual HTTP requests, while `get_game_match_count` means per-match billable detail rows. Consumers of the earlier unmerged schema version 1 must not interpret the new field semantics as backward-compatible.


## 2026-12-22 — superseding correction: get_game batching is not executable yet

The current prose [get_game page](https://strikerapi.com/docs/get-game) says `game_ids` can contain up to 10 matches (lines 118–125). However, the current machine-readable [OpenAPI schema](https://mcp.strikerapi.com/openapi.json) for `/v1/get_game` defines only `game_id` as a required request property and sets `additionalProperties=false`; it does not define `game_ids`. This is a direct contract conflict.

Because no live provider call is authorized, the project cannot resolve the conflict empirically. The planner therefore uses the conservative OpenAPI contract: one match per request, `get_game_calls=115` for the synthetic 115-detail set, and `get_game_batching_status=HOLD_DOCS_OPENAPI_CONFLICT`. It records the prose-page claim separately but does not rely on it. The prior 12-request plan is withdrawn. Credits remain 581 across two free periods; batch support would reduce HTTP request count but never the per-match credit charge if the provider confirms it.

Do not switch to `game_ids` until the OpenAPI schema is updated or the provider supplies an authoritative machine-readable request/response contract. No API request, key use, download or credit spend occurred.
