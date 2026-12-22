# MARKET_ANCHOR_1X2_V2 — StrikerAPI minimum-call plan (research only)

**Checked:** 2026-12-22. **Decision remains HOLD for live capture.** This note and the companion planner do not create an account, call the provider, spend credits, read odds, read target outcomes, write Supabase, or change the frozen model.

## Why the exact 30-match window matters

The original `historical_football_signal_lab.py` stores a `deque(maxlen=30)` per team. The 19 frozen features then compute 5-match and 10-match overall means and 5-match venue means **inside that 30-match deque**. The V2 as-of manifest adds a second strict rule: because the original Football-Data history is date-only, it excludes **every match on the quote snapshot's UTC calendar date**, even if that match's kickoff was earlier than the quote. The planner therefore uses the provider's date-only `date` field (not `starts_at`'s UTC date) and selects the latest **30 completed league matches per team with match date strictly before the quote snapshot UTC date**. It groups and sorts by the same canonical home/away team keys as the V2 manifest. A venue match older than the latest 30 is not part of the original feature builder's state and must not be added.

The planner pins four sources: `historical_football_signal_lab.py` Git blob SHA `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, `serie_a_v2_asof_feature_manifest.py` SHA `06393c494e454149e679b2a0826c194de94ed3f5`, `serie_a_runtime_config.py` SHA `305472ca129459bda69a55a1c1c9501b3aea7b51`, and `league_runtime_config.py` SHA `2bf99d6f80552021affff3a16c74019e3e78f633`. CI verifies all four exact blobs. Provider team names are not treated as canonical automatically: the caller must apply the existing V2 team-alias mapping and supply `home_team_key` / `away_team_key`; no alias or model feature is changed here.

## Current provider documentation

Official pages checked on 2026-12-22:

- [StrikerAPI Serie A coverage](https://strikerapi.com/serie-a): page says data updated Dec 22, 2026; 2026-27 has 160 matches / 14,775 events, 2025-26 has 380 matches, box scores are held from 2007-08, and the free plan covers the latest two seasons.
- [get_game](https://strikerapi.com/docs/get-game): 5 credits per match; one response includes both team box scores, goals, shots, corners, yellow/red cards, key events and odds. The original V2 input needs team goals, corners, yellow/red cards and points derived from the completed score. `get_events` is not needed for those 19 features and costs 10 credits per call.
- [list_games](https://strikerapi.com/docs/list-games): 2 credits per call, default page size 50, supports `stage=league`, `status=final`, and pagination.
- [Data timing and rights](https://strikerapi.com/docs/timing-and-rights): box scores/events refresh hourly and daily; records may be overwritten and the provider does not keep per-record revision history. The page says storing, deriving and model training are allowed on every plan, subject to the provider's ability to grant those rights.

The API's `get_game` response also contains an `odds` object. The V2 source adapter must discard that object entirely; it is not the market anchor and must never be substituted for the project's saved market snapshots.

## Credit arithmetic

The current official Serie A page lists 160 completed 2026-27 matches and 380 completed 2025-26 matches. At the documented default `list_games` page size of 50, the API's `season` filter requires separate pagination for the two season queries: `ceil(160 / 50) = 4` pages for season 2026 and `ceil(380 / 50) = 8` pages for season 2025. The conservative two-season plan is therefore **12 metadata pages / 24 credits**, not `ceil(540 / 50) = 11` (which would incorrectly assume one combined cross-season page sequence). Each required `get_game` detail call costs 5 credits.

For a complete 30-match history window for all 20 clubs, the balanced full-league requirement is 600 team-match appearances / 2 teams per match = 300 unique match details. This is a planning upper bound, not a measured fixture-ID union; postponed/rescheduled matches can change the exact count. It costs 1,500 `get_game` credits plus 24 metadata credits = **1,524 credits**, or four 500-credit free monthly periods. With the metadata pages charged in month one, the deterministic batches are 95, 100, 100 and 5 detail calls (499, 500, 500 and 25 credits respectively).

For a smaller upcoming fixture cohort, the exact number can be substantially lower. One target fixture requires at most 60 historical match details (30 for each side, before deduplication), so it can fit within one free period with the metadata pages above. The planner uses `feature_as_of_utc` when supplied, otherwise the planning clock, and applies the same date-only cutoff as the original V2 manifest. The companion planner:

1. projects only `game_id`, `starts_at`, provider `date`, `status`, `stage`, and home/away team IDs/names from fixture metadata (never scores, results or odds);
2. excludes non-final history and non-league stages;
3. selects the latest 30 prior league matches for each side with provider `date` strictly before the planned quote snapshot UTC date (not merely before kickoff), using canonical V2 team keys for identity and sort order;
4. deduplicates match IDs across both sides and all target fixtures;
5. calculates the exact `get_game` call count and monthly batches without network access.

The latest two seasons must both be listed to supply the frozen 30-match history window: the current season alone has only 160 matches (about 16 per club), so it cannot supply 30 prior matches for each club. For the league-wide catalog, the conservative two-season metadata cost is 12 pages / 24 credits. Under that cost, 95 detail calls total 499 credits and fit one free period; 96 total 504 and require a second period. A cohort requiring 98 or 99 unique detail calls costs 514 or 519 credits respectively and therefore spans at least two free periods. The planner does not treat the 160 current-season rows as the complete 30-match history catalog. Team-filtered metadata queries could have different pagination costs; that optimization is not claimed or modeled here.

The credit estimate excludes any separate call used to discover upcoming fixtures. If upcoming fixtures are not already available from an allowed source, add those documented metadata-call costs separately before any capture.

## Required capture protocol if separately authorized

This planner does not authorize or perform capture. Before any later use, the project still needs a private, immutable, source-first capture implementation:

- request `league=seriea`, `stage=league`, `status=final`, and explicit `season=2026` plus `season=2025` metadata pages (with `timezone=UTC`) before requesting the selected `get_game` IDs;
- retain only the raw fields needed for the original V2 feature inputs; never persist or inspect the `odds` object;
- fail closed if either team's required goals/corners/yellow/red values are missing or inconsistent;
- record provider `game.updated_at`, local `received_at_utc`, exact raw-response SHA-256, source artifact SHA-256, source workflow HEAD and completed-run timestamp;
- enforce `provider_updated_at <= received_at_utc < artifact_created_at <= source_run_completed_at < quote_snapshot_time < kickoff` for each future market observation;
- keep raw source artifacts private; do not write Supabase or alter schedules, production artifacts, weights, feature definitions or model state.

Provider-level coverage and rights are not yet sufficient proof of every individual fixture's completeness or of upstream licensing for this specific project. The existing source audit therefore remains **HOLD**. No API key, account, provider call, credit spend, download, Supabase write, model inference or protected 2026/27 target-outcome read was performed for this work.
