# StrikerAPI source audit for the frozen MARKET_ANCHOR_1X2_V2

Audit date: 2026-12-09. Operator: OWSH Unlimited LLC (New York LLC). The current terms are effective 2026-10-17 and were last updated 2026-12-07. Scope: free, pre-match feature-input candidate for the existing frozen Serie A V2 only. No account, key, API call, download, Supabase write, target-outcome read, or model change was performed.

## Decision

**HOLD — do not capture or use this source yet.**

StrikerAPI is the strongest candidate found in this run because its published free plan provides 500 monthly credits without a card, its terms explicitly permit research/model training and commercial derived outputs, and its documented Serie A match-detail response contains the main raw fields needed by the frozen 19-feature builder.

It is not approved for V2 yet. The provider does not disclose source rights per dataset, grants rights only to the extent it can, and says third-party sources may impose restrictions. Per-fixture completeness and the second-yellow/red-card counting convention are also unverified. No provider request was made to resolve those gaps.

## 1. Exact match to the frozen feature builder

The frozen artifact remains:
- experiment: MARKET_ANCHOR_1X2_V2;
- SHA-256: a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6;
- 19 ordered features;
- 20 × 2 weights;
- 3,799 training rows;
- active_lambda = 0;
- shadow residual lambda = 1;
- no automatic promotion.

The original builder in historical_football_signal_lab.py uses arithmetic means, not sums:
- _mean(history, attr, 5/10) for last-five and last-ten values;
- _venue_mean(history, attr, 5, venue) for last-five at the target venue;
- points are derived as 3/1/0 from the prior match result;
- home and away feature values are differenced in the original frozen order.

The official get_game response documents:
- game.result and home/away scores;
- team_stats[].home and team_stats[].goals;
- team_stats[].corners;
- team_stats[].yellow_cards;
- team_stats[].red_cards.

That is a plausible raw-field mapping for all 19 original features without changing feature definitions or weights. It is not yet an exact parity proof: null rates, per-fixture completeness, and card conventions have not been verified. In particular, the provider has not documented whether a second yellow is counted in the same way as the original Football-Data HY/HR fields.

The get_team_stats endpoint is deliberately excluded. Its own documentation says its averages include every final match in the season, league and cup stages alike, and it does not return the rolling points values required by the frozen builder. It is therefore not a valid drop-in replacement for the league-only feature history.

The get_game response also contains an odds object. V2 feature extraction must ignore it completely. It must not be used as the model's market input, copied to a public artifact, or redistributed as a raw odds feed.

## 2. Free-credit feasibility

Official documentation lists:
- 500 credits each month on the free plan, no card;
- list_games: 2 credits per call;
- get_game: 5 credits per match;
- get_data_status: 1 credit;
- get_events: 10 credits;
- get_team_stats: 5 credits.

The Serie A coverage page lists 140 matches and 12,899 events for 2026/27 as of 9 December 2026, with box scores documented from 2007/08.

The OpenAPI schema at https://mcp.strikerapi.com/openapi.json documents `list_games.limit` with a default of 50 and a maximum of 200. The offline planner now explicitly assumes `limit=200` (it does not make the request). For the 140-match provider coverage count documented on 9 December:
- 140 get_game calls × 5 = 700 credits;
- one list_games page at limit=200 × 2 = 2 credits;
- one get_data_status freshness preflight = 1 credit;
- minimum total 703 credits with the preflight (702 without it), before retries;
- at most 99 get_game calls fit after one list_games page and one preflight.

The full 140-match detail backfill still requires at least two 500-credit free periods. No paid plan or top-up is allowed.

### Current Matchday 16 cohort estimate — 18 December 2026

A separate identity-only planning query used only `match_date, home_team, away_team` from `public.league_finished_results` for Serie A 2026/27. It returned 153 raw identities, reduced to 150 canonical fixture identities after the documented `Atalanta BC` alias normalization and duplicate removal. No score, result, odds, settlement or target-outcome fields were selected.

The official Lega Serie A schedule lists eight remaining Matchday 16 fixtures for 19–20 December:
- Sassuolo–Parma;
- Milan–Como;
- Roma–Juventus;
- Fiorentina–Bologna;
- Torino–Cagliari;
- Venezia–Monza;
- Genoa–Udinese;
- Atalanta–Napoli.

Using the unchanged last-10 overall plus last-5 target-venue windows for the 16 teams, the deduplicated union is 100 prior matches. Conditional on the provider returning no more than 200 matching league fixtures in one list_games page:
- 100 get_game calls × 5 = 500 credits;
- one list_games page = 2 credits;
- one get_data_status preflight = 1 credit;
- total = 503 credits, 3 above the free monthly allowance (502 if the status preflight is omitted).
- The first seven fixtures in schedule order require 93 unique history matches and 468 credits including list_games and status; the eighth fixture would take the full eight-match cohort over budget.

This is an offline planning estimate only. Supabase has no provider match-ID column in this identity table, the provider's list_games count and per-fixture completeness were not queried, and no StrikerAPI request was made. It is not the preregistered 30-primary-event cohort and does not authorize capture or inference.

## 3. Source-before-quote and SHA

The provider says game/event data refresh daily at about 10:00 UTC, matches are refetched for about a day and a half after the final whistle, and stat/event corrections overwrite the current record. A newly documented `get_game_revisions` endpoint provides a **partial** revision log for a finished game's final score or status only. The log began in December 2026; `revised_at` is when the provider saw the change, not when the league made it, and an empty response cannot prove that no earlier correction occurred. There is still no revision history for corners, cards, team stats or event payloads, and no provider first-observed timestamp. `get_data_status` reports dataset-level freshness, not per-fixture publication history.

A future project capture could prove what the project possessed before a target quote only if it preserves:
1. the exact raw response privately;
2. local received_at_utc;
3. exact raw-response SHA-256;
4. provider dataset status and last_updated metadata;
5. immutable private artifact creation time;
6. successful source workflow completion time and exact workflow HEAD;
7. the target quote snapshot time and kickoff time.

The required order is strict:
provider dataset last-updated <= local received-at < source artifact created-at <= source workflow completed-at < target quote snapshot < kickoff.

A provider timestamp alone is insufficient. A current response fetched after a quote cannot be backfilled into that quote's feature history. A changed response must create a new SHA/version, never overwrite the earlier project archive.

The raw response must remain private. The parser must use an explicit allowlist of the match identity, result, venue and team statistics; the odds object is excluded from feature extraction and publication. API credentials must be stored only as secrets and never appear in request URLs, logs or artifacts.

### Partial score/status revision endpoint — checked 22 December 2026

The official [`get_game_revisions`](https://strikerapi.com/docs/get-game-revisions) endpoint costs 2 credits per call, is included in the free plan, and refunds calls that return no revisions. For a supplied game ID it returns changed final-score or status fields with old/new values and `revised_at`. Its log began in December 2026, so earlier corrections are absent. It does **not** version corners, yellow/red cards, team box scores or event arrays. It is therefore an optional score/points audit for eligible prior-history matches, not a substitute for private raw-response SHA-256 capture and not a full stats immutability proof. It must not be called for protected 2026/27 target outcomes before the preregistered gate. No such call was made in this audit.

## 4. Rights and unresolved upstream restrictions

The current provider terms explicitly permit research, analysis, model training, storage while the account is active, and commercial applications that show derived statistics or forecasts. They prohibit redistributing the underlying data as a standalone dataset/feed/API and prohibit raw/bulk odds redistribution.

The same terms say StrikerAPI is not the original producer of sports facts, combines public sites/feeds, open datasets and paid providers, and does not disclose a source list per dataset. It grants no league/team marks or official affiliation. For private research and model training, the published Usage Rights page now explicitly permits storage, derivation, research, backtesting and training on every plan. The remaining caution is provenance and upstream source transparency, not a blanket prohibition on internal research. Raw-data and raw-odds redistribution remain prohibited.

## 5. Admission conditions

Keep this candidate on HOLD until all of the following are satisfied:
1. keep use within the published internal-research/derived-output rights: no raw dataset/feed/API redistribution, no raw odds export, and no claim of official league affiliation;
2. explicit confirmation of how second-yellow dismissals are represented in yellow_cards and red_cards, compared with the frozen source semantics;
3. a documented per-fixture coverage/completeness and per-field null-rate report for the 2026/27 Serie A matches and all required fields;
4. a separately authorized free-tier capture with no paid top-up, followed by schema validation on non-target prior matches only;
5. private source-first archive and SHA proof under the default-deny workflow, with no public raw-data or odds artifact;
6. exact feature parity tests against the original 19-feature builder, without modifying its code, weights, scaler, medians or contract.

Until then: no account/key, no API requests, no current-season result download, no feature inference, no source promotion and no change to the original model.

## Official documentation

- [StrikerAPI overview and free credits](https://strikerapi.com/docs)
- [Serie A coverage and season counts](https://strikerapi.com/serie-a)
- [get_game response fields and price](https://strikerapi.com/docs/get-game)
- [get_events response and price](https://strikerapi.com/docs/get-events)
- [list_games, league-stage filter and pagination](https://strikerapi.com/docs/list-games)
- [OpenAPI schema, including the list_games maximum limit of 200](https://mcp.strikerapi.com/openapi.json)
- [get_team_stats and its league-plus-cup aggregation method](https://strikerapi.com/docs/get-team-stats)
- [Data timing and rights](https://strikerapi.com/docs/timing-and-rights)
- [Usage rights](https://strikerapi.com/docs/usage-rights)
- [Terms of service, sections 7–10](https://strikerapi.com/terms)


## 22 December 2026 — public Serie A coverage refresh (offline only)

The official StrikerAPI Serie A page now says **Data updated Dec 22, 2026** and lists **160 matches** and **14,775 match events** for 2026/27. This is a public page count only; no account, key, provider endpoint, download or API request was used. The prior 9 December snapshot (140 matches / 12,899 events) is retained above as a historical audit checkpoint.

At the documented rates, a conservative full 160-match detail backfill upper bound is:

- 160 `get_game` calls × 5 credits = 800;
- one `list_games` page at the documented maximum limit 200 = 2 credits;
- one `get_data_status` freshness preflight = 1 credit;
- total **803 credits**, which is **303 above** the 500-credit free monthly allowance. Without the status preflight it is 802. After one list page and one status preflight, at most 99 match-detail calls fit in a 500-credit month; 61 remain for a second allowance period, before retries or any other usage.

This is an upper-bound full-season archive estimate, not a calculation of the exact union for a particular future target cohort. The 18 December Matchday 16 eight-fixture estimate (503 credits) is now a stale historical planning example, not a current prospective cohort. Do not reuse those fixtures or read their outcomes.

The HOLD decision remains for per-fixture field completeness, per-field null rates, second-yellow/red-card semantics and point-in-time proof. The free entitlement for the two current Serie A seasons and the provider's internal-research/model-training permission are now confirmed by public documentation. The provider's general model-training permission does not establish that it can grant every underlying league/data right. No capture, feature calculation, inference, paid top-up, odds use, Supabase write or target-outcome read is authorized by this page refresh.

Official current references: [Serie A coverage](https://strikerapi.com/serie-a), [get_game (5 credits)](https://strikerapi.com/docs/get-game), [list_games (2 credits; max limit 200)](https://strikerapi.com/docs/list-games), [get_data_status](https://strikerapi.com/docs/get-data-status), [usage rights](https://strikerapi.com/docs/usage-rights), [data timing and rights](https://strikerapi.com/docs/timing-and-rights).


## 22 December 2026 — free-tier history entitlement clarified (public documentation only)

A further review of the current official StrikerAPI documentation distinguishes the provider-wide Serie A history range from the free-plan entitlement. The Free plan is documented as covering only the **latest two seasons**; older seasons require a paid plan or credit top-up. The public Serie A page's provider-wide range of 2001/02–2026/27 must not be interpreted as free-tier access to that entire history.

For this project:
- the latest-two-season rule is now explicitly shown on the Serie A page itself, confirming Free-plan history access for 2026/27 and 2025/26; this does not establish that every required fixture/field is present in every response;
- the latest-two-season window is sufficient in principle for the current rolling feature horizon, but the per-fixture completeness and null rates still require validation;
- the free plan cannot be relied on to reconstruct the full 2016/17–2025/26 historical research dataset;
- the already documented 160-match full-detail upper bound remains 803 credits, 303 above the 500-credit monthly allowance; the seven-fixture 468-credit estimate is a historical offline planning example only, not a current authorization or a prospective cohort.

The public timing documentation also describes hourly event/box-score refreshes and a full daily refresh around 10:00 UTC. These frequencies are indicative, not a guaranteed provider first-seen receipt or immutable correction history. A project-side UTC receipt plus response SHA can prove local possession time, but not the provider's original publication time.

Decision remains HOLD for per-fixture completeness, null rates, HY/HR card semantics and source-before-quote proof; the free-season entitlement and internal-research rights are no longer blockers. No account, key, API call, quota use, download, feature calculation, inference, training, odds use, Supabase write or target-outcome read occurred.


## 23 December 2026 — free-tier entitlement confirmed for both current Serie A seasons

The official Serie A page now says **Data updated Dec 23, 2026**. On that same Serie A-specific page, the Free plan is explicitly stated to cover the latest season and the one before it. The listed seasons are:

- 2026-27: **160 matches / 14,775 events**;
- 2025-26: **380 matches / 29,262 events**.

This closes the earlier uncertainty about whether the latest-two-season free entitlement applies to Serie A specifically. It does not grant free access to older seasons; older history requires a paid plan or credit top-up. The 500 monthly credits and no-card allowance remain unchanged. The full 160-match 2026-27 detail upper bound remains 803 credits with catalog and freshness preflight, so it cannot be fully backfilled in one free period. The current rolling feature window may require a much smaller cached union; #1241 contains the synthetic 115-detail / 581-credit planner and explicitly does not claim that it is a measured provider ID set.

The current get_game documentation says 5 credits per held match, supports up to 10 game IDs per HTTP request, and returns team box scores. Its response-field list documents team_stats goals, corners and yellow_cards; the example also shows red_cards, but red_cards is not separately enumerated in the response-field list. The get_events response exposes events[].type as a generic string, not a documented card-type enum. Therefore the exact second-yellow and red-card counting conventions remain unverified against the frozen Football-Data HY/HR semantics. The four original card features remain blocked; no missing values may be filled with zero and no feature definitions may be changed.

The Usage Rights page explicitly permits storing pulled data, deriving values, research, backtesting and training one's own models on every plan, including Free. It prohibits redistributing raw data as a dataset/feed/file/API and prohibits raw or bulk odds exports; it grants no league marks or official affiliation. This is sufficient for internal research under the published provider terms, but the provider still does not publish a source list per dataset and says data may be wrong, late, incomplete, duplicated or changed after the fact.

The get_game_revisions operation text documents final-score/status revisions and a player_id filter for one player's changed stats. The current OpenAPI response schema also declares stat_changes[] with scope=player or scope=team, stat, old/new values, seen_at and changed_between_loads. However, the request documentation does not describe a team_id filter or a team-scope retrieval example. Team-stat revision retrieval is therefore a promising schema capability, not a verified source-history guarantee. The log began in December 2026 and seen_at is when StrikerAPI observed a change between its loads, not when the league made the change; no complete historical revision history or first-observed timestamp is established. For any separately authorized capture, preserve exact raw response bytes privately, hash them before parsing, record local capture time and game.updated_at, and require source receipt/artifact completion before the saved market quote. Ignore and discard the response odds object entirely; it is not the MARKET_ANCHOR market baseline.

**Decision:** free access and internal research rights are now documented, but the provider remains HOLD for live V2 feature use until per-fixture completeness, null rates, card semantics, private immutable storage and source-before-quote proof are demonstrated. No account, key, API call, free-credit spend, download, feature calculation, inference, training, odds use, Supabase write or protected target-outcome read occurred in this review.

Official references checked 2026-12-23: [Serie A coverage](https://strikerapi.com/serie-a), [get_game](https://strikerapi.com/docs/get-game), [get_events](https://strikerapi.com/docs/get-events), [get_game_revisions](https://strikerapi.com/docs/get-game-revisions), [Usage Rights](https://strikerapi.com/docs/usage-rights).


## 23 December 2026 — OpenAPI revision-schema clarification

A fresh read of the official OpenAPI document adds an important qualification to the earlier HOLD:

- `POST /v1/get_game_revisions` response schema includes `stat_changes[]` with `scope` values `player` and `team`, plus `game_id`, `stat`, `old_value`, `new_value`, `seen_at` and `changed_between_loads=true`.
- The operation text explains `player_id` for one player's changed stats, but does not document a `team_id` filter or provide a team-scope response example.
- Therefore the old statement that the endpoint has no team-stat revision schema was too strong. The correct state is: **team-scope revision schema present; team-stat retrieval contract and live response unverified**.
- This does not establish a complete revision history, the original league correction time, first-seen time, or equivalence of yellow/red-card counting. No provider request was made.

Official OpenAPI reference reviewed 2026-12-23: https://mcp.strikerapi.com/openapi.json (operation `get_game_revisions`, response schema `stat_changes`).


## 24 December 2026 — provider correction log and point-in-time implications

The official [StrikerAPI corrections log](https://strikerapi.com/corrections) was rechecked on 24 December 2026. It states that StrikerAPI serves the current version of each record rather than a full revision history. The log lists two 23 December corrections outside the target Serie A cohort: Nantes–Toulouse in Ligue 1 2025/26 changed from cancelled/no score to a completed 0–0, and ten Granada matches in La Liga 2011/12 changed from 0–0 to their real scores. These examples do **not** show a correction to Serie A 2026/27; they demonstrate that historical provider values can change after initial publication.

The same log records a 3 December correction affecting about 1.4 million historical odds lines across six brands: lines first read after a match now have `captured_at=null` plus a note, because the load time was not the price's original capture time. The provider's [timing and rights documentation](https://strikerapi.com/docs/timing-and-rights) requires a strict point-in-time cut to use `minutes_before_scheduled_start > 0`; `is_pregame=true` alone is looser and may include a capture after scheduled kickoff. Null `captured_at` is therefore not an admissible historical timestamp.

**V2 consequence:** keep raw source responses private, hash exact bytes at receipt, preserve the project-side capture time and immutable source artifact, and require source artifact/workflow completion before the saved project market quote. Do not treat the provider's current record as a complete revision history, and do not use its odds payload as the project's `active_lambda=0` market anchor. The published [usage rights](https://strikerapi.com/docs/usage-rights) permit internal storage, research, backtesting and training on the Free plan, but that permission does not establish per-fixture completeness, card semantics, provider first-observed times, or source-before-quote runtime proof.

No API request, key use, download, credit spend, Supabase operation, feature calculation, inference, training, or target-outcome read occurred for this review. The existing HOLD decision and all frozen V2 invariants remain unchanged.


## 25 December 2026 — current get_game and revision-contract review (public docs only)

The official Serie A page now says **Data updated Dec 25, 2026**. It still lists 160 matches / 14,775 events for 2026-27 and 380 matches / 29,262 events for 2025-26; the free plan still covers those latest two seasons and provides 500 credits per month. This is a refreshed public-page snapshot, not an API response, per-fixture completeness result, or authorization to capture.

The current [get_game documentation](https://strikerapi.com/docs/get-game) was re-read. Its example includes `game.updated_at` and team-level `yellow_cards` and `red_cards`, but the documented team-stat response-field list enumerates `yellow_cards` and does not enumerate `red_cards`. The documentation does not define `game.updated_at` as a provider first-observed/publication timestamp. Therefore:
- keep `yellow_cards` as a documented candidate field, but do not claim exact parity with the frozen source;
- keep `red_cards` unverified even though it appears in the example payload;
- do not use `game.updated_at` as proof of first publication or source-before-quote timing;
- keep all four original card-derived V2 features blocked and preserve the frozen median-imputation behavior.

The current [get_game_revisions page](https://strikerapi.com/docs/get-game-revisions) and [OpenAPI operation](https://mcp.strikerapi.com/openapi.json) were also checked. The request contract documents `game_id` for one game's final-score/status revisions, `since` for revisions across games, and `player_id` for one player's changed counting stats. It exposes no `team_id` request filter. The response schema nevertheless includes `stat_changes[].scope = player|team` and a team label. Separately, the [data-timing guide](https://strikerapi.com/docs/timing-and-rights) says changes to player and team counting stats are recorded after a game ends. These pages do not explain how a caller retrieves team-scope changes or how to bind them to a particular game. Treat this as a documentation/retrieval-contract gap, not as a usable team-stat revision feed.

The revision log began in December 2026; `revised_at` / `seen_at` mean when StrikerAPI observed a change between its loads, not when the league made the correction. It is not a complete historical revision log. No live call was made to test the ambiguous team-scope path.

**Decision remains HOLD.** No account/key, API call, free-credit use, download, source capture, feature calculation, inference, training, odds use, Supabase write/DDL, target-outcome read, or model change occurred. No feature, weight, median, scaler, lambda, production artifact, or evaluation gate was changed.

Official references checked 2026-12-25: [Serie A coverage](https://strikerapi.com/serie-a), [get_game](https://strikerapi.com/docs/get-game), [get_game_revisions](https://strikerapi.com/docs/get-game-revisions), [OpenAPI](https://mcp.strikerapi.com/openapi.json), [data timing and rights](https://strikerapi.com/docs/timing-and-rights).


## 29 December 2026 — current provider rights, third-party caveat and point-in-time re-check

The official [Usage Rights page](https://strikerapi.com/docs/usage-rights) and controlling [Terms](https://strikerapi.com/terms) were re-read on 2026-12-29. The Terms are effective 2026-10-17 and last updated 2026-12-07. They explicitly permit storing pulled data while the account is open, research/backtesting, training one's own models, and commercial apps that show derived statistics/probabilities on every plan including Free. They prohibit standalone dataset/feed/file/API redistribution and raw/bulk odds redistribution.

This is **not** blanket clearance for every underlying match-stat source: Terms section 9 says StrikerAPI is not the original producer, combines public sites/feeds, open datasets and paid providers, and third-party source limits may apply and must be passed through. The public documentation does not identify upstream sources per dataset. No project-specific upstream rights clearance for the Serie A fields has been established. Therefore the provider's general permission for research/model training does not resolve the source-rights gate.

The current [data timing guide](https://strikerapi.com/docs/timing-and-rights) continues to say corrected records can be overwritten without a complete per-record revision history. For strict pre-match odds, require a known `captured_at` and `minutes_before_scheduled_start > 0`; `is_pregame=true` alone is insufficient. The [list_games contract](https://strikerapi.com/docs/list-games) says its aggregate `summary` covers every final match matching the filters, not only the current page. A fixture collector must keep score/result fields and that aggregate summary outside the outcome-blind capture path unless a narrowly filtered response contract is independently verified. [get_line_at_time](https://strikerapi.com/docs/get-line-at-time) costs 5 credits and exposes separate `at_time` and `closing` blocks; the closing block cannot substitute for a known pre-kickoff `at_time` observation.

**Decision remains HOLD** for the original V2 source candidate. Storage/research/model training are permitted under StrikerAPI's general terms, but per-dataset upstream rights, per-fixture/per-field completeness, card/second-yellow semantics, provider first-observed/revision provenance, and a real private source-before-quote SHA chain remain unverified. No account/key, API call, download, credit spend, feature calculation, inference, training, Supabase operation, or target-outcome read occurred. The original 19-feature candidate, weights, imputer/scaler, `active_lambda=0`, `shadow_lambda=1`, production files and evaluation gates remain unchanged.

Evidence note: `research/source_rights/evidence/strikerapi_usage_rights_timing_20261229.md`, SHA-256 `34291fe0664bec2d7b663d5a3ac9abd29f12731b2889b51bfa6795dfb0e52ef3`.


## 29 December 2026 — get_line_at_time OpenAPI schema/example mismatch

The current [OpenAPI 3.1 document](https://mcp.strikerapi.com/openapi.json) declares `books[].at_time.prices` as an object of numeric/null values, while its response example renders the field as a string; the [endpoint guide example](https://strikerapi.com/docs/get-line-at-time) also renders a string. No live response was requested, so the response contract remains unverified. Keep the parser fail-closed; do not silently accept either type.

The OpenAPI schema requires `at_time.captured_at` and makes `game.scheduled_start` nullable. `minutes_before_time` is measured relative to the requested `at` time, not scheduled kickoff. A strict pre-kickoff quote gate must require both timestamps and compare `captured_at < game.scheduled_start` in UTC; do not substitute `is_pregame` or `minutes_before_time`. Exclude `closing` from the as-of quote.

This is an additional technical HOLD, not a reason to spend credits testing blindly. No live call, key use, free-credit spend, source capture, feature calculation, inference, training, Supabase write, or target-outcome read occurred. The original Bet365/Pinnacle/Avg anchor remains unproven against this provider.

Evidence note: `research/source_rights/evidence/strikerapi_get_line_at_time_openapi_20261229.md`, SHA-256 `8e6901000f0cc841a3978351d38b0f1682ddfdac73ba0b0be1c3433466388995`.


## 29 December 2026 — free-credit top-up is conditional, not a guaranteed monthly grant

The current [Terms, section 4](https://strikerapi.com/terms) say a new account starts with 500 free credits. After each monthly signup anniversary, within about three days, the total balance is topped up to 500 only if the email is verified, there is no active or past-due paid subscription, and the balance is below 500. Credits do not stack or roll over. Thus the planner's 500-credit monthly figure is a conditional balance ceiling/top-up target, not a guaranteed new grant of 500 credits each month. No account balance was inspected and no credits were spent.

The offline credit estimates remain unchanged; their free-plan budget should be interpreted as a maximum available balance after the terms' conditional top-up, before retries and other usage. The 30-event cohort is not authorized by this budget estimate.

Evidence note updated: `research/source_rights/evidence/strikerapi_usage_rights_timing_20261229.md`, SHA-256 `93e731e3860a9885666dbae6be57b5108bf02964ed60ae1acbd43b7958df5ca8`.
