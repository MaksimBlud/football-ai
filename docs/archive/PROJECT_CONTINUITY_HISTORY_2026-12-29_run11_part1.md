# 2026-12-29 17:05 UTC — current StrikerAPI endpoint contract and credit-plan check

The current public endpoint documentation was re-read after the latest main runs. This is documentation-only evidence; no API call or credit was spent.

- `get_game` costs 5 credits per match, accepts `game_ids` batches of up to 10, and is limited on the free plan to the latest two seasons. Its response documents `game.stage`, `game.updated_at`, final scores, and per-team goals, corners, yellow-card and red-card totals. It also contains odds and key-event fields; the V2 source adapter must keep those out of the feature projection. [Endpoint documentation](https://strikerapi.com/docs/get-game).
- This maps structurally to the original builder's match-level score/points, goals and corners inputs. It does **not** prove actual Serie A field completeness or card semantic parity.
- `get_team_stats` is not a safe cheap substitute: although it supports `last=N` and home/away splits, the provider explicitly says its averages cover every final match in the season, including league and cup stages alike. It also supplies aggregate averages rather than the original match-level points history. The original V2 builder is league-only and computes points from match results. [Endpoint documentation](https://strikerapi.com/docs/get-team-stats).
- The four card features remain blocked from provider values by the diagnostic-only card audit (#1310). The adapter path (#1249) discards provider card totals; the separate frozen-median opt-in (#1248) is still Draft. No feature, weight, imputer median, order or lambda was changed.

The exact push run for the full-window credit planner [#52213858643](https://github.com/MaksimBlud/football-ai/actions/runs/52213858643) passed **82 tests** on HEAD `f781c77567682143079b86ae69059fbd846b435d`. Its synthetic 30-primary-event test uses the frozen 30-match state window and 5/10 plus venue-5 feature IDs, with 8/8/8/6 target events across four nominal monthly windows: source credits 456/456/456/356, schedule credits 8 total, quote credits 150, **1,882 total**, and monthly totals 498/498/498/388. It explicitly asserts no provider calls, no quote capture, no inference, no market anchor and no target-outcome reads. This is a synthetic planner regression, not measured provider coverage or account balance. The provider confirms monthly non-rollover credits but not an exact UTC reset boundary, so the four-window budget is still nominal until the account cycle is verified. [Usage rights and credit terms](https://strikerapi.com/docs/usage-rights).

---

# 2026-12-29 16:50 UTC — second same-day original V2 runtime verification

Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. The frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 3,799 training rows, `active_lambda=0`, `shadow_residual_lambda=1`, failed stability gate. No candidate, weight, feature, imputer/scaler or production `.pkl` changed.

## New main-branch runtime evidence

- **Original Forward** [run #52563304234](https://github.com/MaksimBlud/football-ai/actions/runs/52563304234), completed 2026-12-29 16:26 UTC on exact main SHA: SUCCESS. It verified the earlier source artifact #18156000497 (10 original pre-prospective CSVs, 3,800 historical rows; source ZIP SHA-256 `9db7095f4450352a1ccc7cc653951f9d84345925a66bd2c6548a3248f58b2ce8`). The forward report says `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. Its output artifact #18163006927 has SHA-256 `f096167d0ebdc0162e4e5231422c60a00bb6caa549b1bdd31efee77d2b8357a3`. This is source-attestation runtime proof only, not a forecast.
- **Current-Form Forward** [run #52564639821](https://github.com/MaksimBlud/football-ai/actions/runs/52564639821), completed 2026-12-29 16:33 UTC: SUCCESS. It verified parent source run #52536462542 and artifact #18151271549, SHA-256 `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`; 10 old-season CSVs / 3,800 rows plus 160 prior-day current-season feature-input rows. Verification time 16:33:01 UTC, source age 9,069 seconds. `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`. Output artifact #18163452566 SHA-256 `91e9c42536f50a3bfc83e193975c2485f259f446b330dba621af87375beb88dd`. The 160 rows are feature-input history after the 30-event input gate, not prospective forecasts and not the separate outcome-evaluation gate.
- The current-form source parent [run #52536462542](https://github.com/MaksimBlud/football-ai/actions/runs/52536462542) had 19 tests PASS and 160 prior-day rows; it used the main-branch full-file parser. Do not treat its `target_outcomes_scored=false` flag as proof that same-day/future row tails were never decoded.

## Fresh all-league Supabase metadata query

Read-only SELECT on `public.odds_snapshots`; selected only league and timestamp metadata, not prices, scores or outcomes. Strict predicate: `snapshot_time_utc < created_at < commence_time_utc`.

- All leagues: **3,915** strict pre-match rows across **327** distinct events; **0** future strict rows/events.
- Serie A: 620 strict rows / 63 events; latest strict snapshot `2026-10-13 14:48:53 UTC`.
- No new prospective market snapshot exists in this table. No write or DDL was executed.

## Public source terms rechecked 2026-12-29

- [Football-Data data page](https://football-data.co.uk/data), updated 2026-12-28, now explicitly says its free files are intended for private individuals and not commercial or data-training products using automated bots/scrapers/AI. The current daily automated collector is therefore not a permissible basis for ongoing V2 feature collection under the published terms. Keep the root hold; do not make further source requests until the source plan changes.
- [StrikerAPI usage rights](https://strikerapi.com/docs/usage-rights) explicitly allow storing data and training one's own models on every plan, including free; raw/bulk dataset or odds-feed redistribution is prohibited, and no league rights are granted. This clarifies provider-level permission but does not establish per-dataset source lineage or completeness.
- [StrikerAPI get_line_at_time](https://strikerapi.com/docs/get-line-at-time), freshly updated at lookup, documents 5 credits/call and `at_time.prices` as a string. No live response or credit spend was performed; the separate OpenAPI contract mismatch is not claimed resolved.

## Exact-head PR state

- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`: **8/8** exact-head checks SUCCESS; still open, HUMAN-MERGE. Main continues to run live source steps until this is manually merged.
- Byte-level outcome-blind parser [#1308](https://github.com/MaksimBlud/football-ai/pull/1308), HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`: **135 tests PASS** on exact PR run #52453545349; still Draft and based on #1119. It has not been run on main or live-proven.
- Identity restack [#1312](https://github.com/MaksimBlud/football-ai/pull/1312), HEAD `3406368dee9151cf2cce1bea8605c152029070ec`: dedicated shadow-test workflow SUCCESS; still Draft and stacked on #1308.
- Continuity update PR #1225 itself is being refreshed with this evidence; its prior HEAD `a107c0dcef824c67535bf2ca4f96f95bbb80b056` had 7/7 repository checks SUCCESS. The new documentation commit requires its own exact-head checks before handoff.

No provider request, credit spend, Supabase write/DDL, model inference, target-outcome read, bet, promotion, main update, merge, schedule change or other-agent setting change occurred in this update.

---

# 2026-12-29 14:56 UTC — fresh original V2 runtime and rights-gate evidence

Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6` (19 ordered features, 3,799 training rows, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`). No model bytes, weights, feature definitions, imputer/scaler or production `.pkl` changed.

## New on-main runs

- **Free Real-Quote Diagnostic** [run #52546275892](https://github.com/MaksimBlud/football-ai/actions/runs/52546275892), completed 2026-12-29 14:55 UTC on exact main SHA: **53 tests PASS**; 10 public HTTP requests to Football-Data; 3,800 historical rows; 0 quoted fixtures; 0 diagnostic-scored rows; `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`; 0 paid-provider requests and 0 Supabase writes. Artifact #18156000497, ZIP SHA-256 `9db7095f4450352a1ccc7cc653951f9d84345925a66bd2c6548a3248f58b2ce8`. This is not a prospective observation or V2-vs-market result.
- **Current-Form Source Capture** [run #52536462542](https://github.com/MaksimBlud/football-ai/actions/runs/52536462542), completed 14:01 UTC: **19 tests PASS**; feature-input metadata gate 160 prior-day completed fixtures; 10 frozen historical CSVs plus one 2026/27 current-season CSV; candidate SHA unchanged; 0 paid calls, 0 Supabase writes, `target_outcomes_scored=false`. Artifact #18151271549, ZIP SHA-256 `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`.
- **Current-Form Forward-Only Preview** [run #52536631702](https://github.com/MaksimBlud/football-ai/actions/runs/52536631702), completed 14:02 UTC: **53 tests PASS**; authenticated source parent #52536462542 and artifact #18151271549, source age 41 seconds, 3,960 historical rows plus 160 current-season feature-input rows; 0 saved quotes, 0 V2 shadows, 0 target-outcome reads/scoring, 0 paid calls and 0 writes. Artifact #18149229986, ZIP SHA-256 `7b19724d79d6b4bb55ee51413e1b9e7766e14d02c0c896974099177da0163ffe`.

The current-form source run is not yet a byte-level outcome-blind proof: main still uses full-file pandas parsing before date filtering. Draft #1308 contains the byte-prefix parser/opaque future-tail regression; until it is integrated and live-proven, the current-season archive must not be represented as proof that same-day/future outcome bytes were never decoded.

## Read-only odds audit

A fresh SELECT on `public.odds_snapshots` queried only league, event identity and timestamps. Serie A: 625 total rows; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 63 distinct events; 0 future rows; latest strict snapshot 2026-10-13 14:48:53 UTC. This time filter is not itself source-before-quote proof; that requires the separate authenticated source-artifact witness. No database writes or DDL.

## Current blockers and PR evidence

- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open against main at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; all 8 exact-head checks pass. It gates all six original-V2 source/forward/recovery workflows (including the daily Football-Data diagnostic) behind `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes job-wide Supabase credentials, and preserves existing schedules. The 14:55 diagnostic still ran because this PR is not merged. HUMAN-MERGE only.
- Runtime rights gate [#1313](https://github.com/MaksimBlud/football-ai/pull/1313) exact HEAD `36baead62cf0e60b7e7fca24c5f22460764a84e3`: exact PR and push CI pass; 15 new rights-gate tests plus 115 client regressions (**130 total**). It is stacked on #1302 and does not enable calls: the source-rights manifest remains HOLD.
- Card semantics audit [#1310](https://github.com/MaksimBlud/football-ai/pull/1310) remains diagnostic-only; the four frozen card features are still ineligible pending verified taxonomy and second-yellow semantics.

Football-Data's official data/contact pages were rechecked 2026-12-29; they still limit free use to private personal/academic research, manual or at most twice-weekly light automation, and exclude AI data-training products. The daily main collector is therefore not admissible V2 training/source evidence; #1119 is the existing fail-closed remedy and no schedule was changed. StrikerAPI's current Usage Rights page permits private storage/research/training one's own models on the Free plan, but no per-dataset upstream source list is published; project-specific source lineage, card completeness and quote-time contract remain unresolved.

No prospective V2 forecast was created in these runs. The 30-primary-completed-event outcome-read gate remains CLOSED. The forward preview reports `target_outcomes_read=false` and `target_outcomes_scored=false`; the separate current-form source collector still parsed the complete current-season CSV before filtering, as noted above, so that source run is not byte-level proof that future result-bearing bytes were never decoded. No paid API request, model refit, bet, promotion, Supabase write/DDL, production artifact change, main update or merge occurred.

---

# 2026-12-28 17:56 UTC — fresh V2 runtime, strict pre-match odds and PR-chain recheck

This update is on the existing documentation branch for PR #1225 only. Current main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main write or merge.

## Fresh main runtime

- Current-Form Source Capture [run #52319717146](https://github.com/MaksimBlud/football-ai/actions/runs/52319717146), completed 2026-12-28 14:54 UTC: 19 tests PASS; feature-input gate 160 canonical completed prior-day fixtures; 10 old-season CSVs plus one current-season CSV; candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 0 paid calls and 0 Supabase writes. Artifact #18061200957, ZIP SHA-256 `09b3931c30d4cf41cd6bed5c95ff2bbeb0ddce5fc8f0cd5a51a7d386f9e75587`.
- Current-Form Forward [run #52319881111](https://github.com/MaksimBlud/football-ai/actions/runs/52319881111), completed 14:55 UTC: 53 tests PASS; authenticated parent source run/artifact and SHA; source age 52 seconds; 3,960 historical match rows and 160 current-season lagged rows. `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, evaluation gate closed, 0 paid calls and 0 writes. Artifact #18061220832, ZIP SHA-256 `89d6651449cb6689c9cd788bbc0b0c21593b0013e85d8c6f585b2bfc8577d8ae`.
- Free Real-Quote Diagnostic [run #52336548919](https://github.com/MaksimBlud/football-ai/actions/runs/52336548919), completed 16:26 UTC: 53 tests PASS; 10 public HTTP requests; `diagnostic_scored=0`; `quotes_with_source_observed_after_quote=0`; mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`; 0 paid-provider requests and 0 Supabase writes. Artifact #18066717804, ZIP SHA-256 `83cf859502933c88926f3b362a2fc6c24082c0c9251dd026d653ec24837b984`.
- Latest Original Forward schedule run remains [#52128571598](https://github.com/MaksimBlud/football-ai/actions/runs/52128571598), completed 2026-12-27 15:15 UTC: 71 tests PASS, verified 10 historical CSVs / 3,800 matches and source SHA, but `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, 0 paid calls and 0 Supabase writes. No newer Original Forward run exists in the current-main scheduled-run listing.

## Strict pre-kickoff Supabase read

Read-only query of `public.odds_snapshots`, filtering strictly `snapshot_time_utc < commence_time_utc`, and selecting only odds timestamps, event IDs and league metadata:

- All leagues: 3,915 strict pre-kickoff rows across 327 events.
- Serie A: 620 strict pre-kickoff rows across 63 events; latest snapshot 2026-10-13 14:48:53 UTC.
- Every league: 0 strict pre-kickoff rows in the last seven days and 0 rows for future fixtures.
- Do not use the earlier 625 Serie A figure as a strict-pre-kickoff count; the fresh exact predicate returns 620.
- No scores, results or settlement columns/tables were queried; no Supabase write/DDL occurred.

## Source-capture safety and rights

Current-main `serie_a_v2_current_form_source_capture.py` remains blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. It parses the complete current-season CSV before filtering and writes the unfiltered response bytes into the artifact. The 2026-12-28 source artifact therefore is not accepted as proof that same-day/future result-bearing rows were never parsed or retained. Do not use it to open the prospective evaluation gate or for model-quality claims.

Sanitizing implementation remains in Draft [#1222](https://github.com/MaksimBlud/football-ai/pull/1222), HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012`, with 365 + 53 exact-head tests passing. It is stacked on #1221/#1220 and is not merged. Its date-first parser filters before parsing the result-bearing fields and writes only the validated prior-day rows; the old public artifact remains unusable for the protected evaluation cohort.

Official Football-Data fair-use page was rechecked 2026-12-28: free CSV use is for personal betting/academic research, manual download or at most light automation twice weekly; automated AI-training projects are excluded. The daily main source-capture workflow remains a rights blocker. Keep the existing default-deny root PR; do not change cron or schedules. Source: https://football-data.co.uk/contact.php.

StrikerAPI official docs rechecked 2026-12-28: `get_line_at_time` is 5 credits; free accounts receive 500 credits/month; the strict pregame cut is `minutes_before_scheduled_start > 0`; no revision history is retained for ordinary stat corrections. Its usage-rights page allows internal storage/research/training on every plan but prohibits redistributing raw/bulk data or odds as a feed/file/dataset. No StrikerAPI request or credit was used. Sources: https://strikerapi.com/docs/get-line-at-time, https://strikerapi.com/docs/timing-and-rights, https://strikerapi.com/docs/usage-rights.

## Open PRs and exact-head status

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the broad default-deny root PR on main, non-Draft, HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe`, with 8/8 exact-head checks SUCCESS. It covers the four active original-V2 source/forward entrypoints plus recovery and frozen-shadow workflows, and preserves their schedules while gating live I/O/artifact steps. HUMAN-MERGE only.
- [#1130](https://github.com/MaksimBlud/football-ai/pull/1130) overlaps the same four entrypoints; prior patch comparison established #1119 is broader. Do not merge both as independent roots.
- [#1304](https://github.com/MaksimBlud/football-ai/pull/1304) is Draft, HEAD `858ad9240681164f804482b1c9adb431a16e71d4`, stacked on #1119. It enforces full source archive/parent verification before the first quote read.
- [#1305](https://github.com/MaksimBlud/football-ai/pull/1305) is Draft, HEAD `5227290260d8470ab6f7fbeec2a7491c2edf9574`, now correctly based on #1304 at SHA `858ad9240681164f804482b1c9adb431a16e71d4`. Its exact-head push suite passed 130 tests, but the 8/8 PR validation checks completed at 14:01 UTC before the 16:57 UTC base retarget. No fresh validation after the retarget is evidenced; do not represent the old 8/8 set as post-retarget validation.
- #1290 (same-day feature parity), #1291 (outcome-blind get_odds parser), #1294 (durable candidate/19-feature contract), and #1295 (original market fallback order) have successful exact-head checks. #1299–#1303 also have successful exact-head checks but remain a stacked manual-only StrikerAPI chain; no live provider call was made.
- PR #1225 itself is still open; this continuity update is documentation-only. Its previous 7/7 validation applies to the prior HEAD and must be rechecked after this commit.

## Frozen candidate and scientific gate

Original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows through 2026-06-30, exactly 19 ordered features, 20x2 original weights, `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED. No weights, feature order, medians, thresholds, scaler, lambdas or candidate bytes changed. The prospective evaluation gate remains 0/30 admissible completed forecasts. No Brier/LogLoss comparison exists and no superiority claim is justified.

No merge/main change, production `.pkl` change, Supabase write/DDL, paid The Odds API request, StrikerAPI request/credit spend, protected target-outcome read, model refit, bet, promotion, cron/schedule change or other-agent setting change occurred in this update.

---

## 2026-12-28 11:59 UTC — source-preflight clock consistency and fresh provider/schema audit

- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; this checkpoint is on the existing documentation PR #1225 branch only.
- Updated the existing Draft [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304), still stacked on #1119 (base SHA `8473282a7d35c2058c526e2fce02b54a19c39ffe`). A concrete clock-consistency defect was found in the new source-first runner: the source preflight used one `as_of_utc`, while the lazy Supabase quote callback independently sampled a later wall clock. That could admit a quote newer than the preflight cutoff and then fail against the earlier cutoff. The callback now receives the exact normalized preflight timestamp; the report records `quote_reader_as_of_utc`. Regressions cover the shared cutoff and all callback call sites.
- Exact branch HEAD `858ad9240681164f804482b1c9adb431a16e71d4`; exact push run [#52290087900](https://github.com/MaksimBlud/football-ai/actions/runs/52290087900) completed SUCCESS. Its log shows **126 passed**, exact source HEAD verified, and the production `.pkl` diff guard passed. No live access was enabled. #1304 remains Draft/HUMAN-MERGE and was not merged.
- Re-read the main Original Forward workflow and actual run history. The latest actual Original Forward run on main remains [#52128571598](https://github.com/MaksimBlud/football-ai/actions/runs/52128571598), schedule event on 2026-12-27 15:15:06 UTC, exact main SHA. It passed its offline tests and produced source artifact #17984240317, but its report still has `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, and `forecasts_created=0`. The newer scheduled main run #52288147091 is Research Orchestrator V4 (worker/preflight skipped), not Original Forward; #52274317140 is Research V4 Heartbeat. Neither is new V2 capture evidence.
- Fresh read-only Supabase query used only `public.odds_snapshots` rows with `snapshot_time_utc < commence_time_utc` and future kickoff. Result: 0 future pre-match rows and 0 future events. No prices, score/result, settlement or target-outcome columns were selected; no writes/DDL.
- Official StrikerAPI `get_line_at_time` documentation now lists optional `estimate_only` and says it returns the estimated cost without running the call (page updated 13 minutes before this audit). The raw OpenAPI URL could not be opened by the audit client, so schema parity is still unverified; no request was made. Current `get_events` docs still expose `events[].type` only as a string without a documented card-type enum or second-yellow mapping. The four original card inputs remain unverified/imputed; do not claim 19/19 observed features.
- Current StrikerAPI rights page continues to allow storage, research, backtesting and training on the free plan while the account remains open, while prohibiting raw/bulk odds redistribution. No StrikerAPI key, request or credit was used. The existing market-source mismatch (original Bet365 → Pinnacle → Average versus raw StrikerAPI bookmaker rows) remains unresolved.
- Supabase schema inspection surfaced a critical RLS advisory in the public schema: RLS is disabled on `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No DDL was run. See the current run note for the suggested RLS enablement SQL; do not apply it without first defining the required policies and checking application access.
- Frozen candidate remains unchanged (SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`), 19 ordered inputs, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`. Prospective target-outcome gate remains 0/30; no Brier/LogLoss comparison is admissible.
- No target outcomes were read, no model inference/training/refit or threshold/weight/feature/lambda changes occurred, no The Odds API/StrikerAPI request or credit spend occurred, no Supabase write/DDL occurred, no production `.pkl` changed, no PR was merged, and no schedule or other-agent setting changed.

---
## 2026-12-28 09:58 UTC — schedule-witness publisher, exact-head proof, and original V2 re-audit

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this update is confined to the existing documentation PR #1225.
- Re-read the main Original Forward workflow (blob `48ce3b0d8e31c4cf293b94500e9c320047311467`, active, cron `8 8 * * *`) and runner `serie_a_v2_forward_capture.py` (blob `5db02cbd1367ed25b994b152acf371421859a014`). The source-order defect remains: the runner reads saved Supabase quotes before discovering/verifying the source archive. Draft #1188 contains the source-first repair but remains stacked on #1186/#1120, not main.
- Main Original Forward schedule run #52128571598 (2026-12-27 15:15:06 UTC) passed 71 tests and verified 3,800 historical rows / 10 pre-prospective files, but produced `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`. Current-Form Forward #52129340670 produced 0 quotes and 0 shadows. Current-Form Source Capture #52106400419 supplied 160 prior-day feature-input rows; these are historical source inputs, not 160 prospective evaluation events and do not count toward the 30-event outcome-read gate.
- The Original Forward source parent #52112692644 was the scheduled Free Real-Quote Diagnostic run: its exact log confirms `PUBLIC_BASE=https://www.football-data.co.uk/mmz4281`, `historical_source=FOOTBALL_DATA_CSV`, `diagnostic_scored=0`, `quotes_with_source_observed_after_quote=0`, `supabase_writes=0`, and 53 offline tests passed. This is no forecast/score evidence, but it confirms automated Football-Data CSV use after the 24/12/26 rights update; the default-deny hold remains necessary.
- Fresh read-only Supabase query at 2026-12-28 10:01:39 UTC selected only strict pre-kickoff future snapshot metadata from `public.odds_snapshots`: 0 rows and 0 unique future events. No prices, scores, results, settlements or target-outcome fields were selected.
- Original candidate on main: blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 3,799 training rows through 2026-06-30, exactly 19 ordered features, 20x2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate FAILED. Protocol blob `65729e9639720e67624c1481190aa22ae606f151` keeps the first target-outcome read gate at 30 completed primary Serie A events only. No prospective cohort or Brier/LogLoss comparison is available.
- New dependent Draft [PR #1303](https://github.com/MaksimBlud/football-ai/pull/1303), final exact HEAD `16f62f9441fd48f3535c5a883bbf5a3e568a93fc`, adds a manual-only publisher for an already captured private `list_games` schedule bundle. It re-verifies schedule/source bundle SHA, fixture identity and owner-authored source witness; dry-run is default; `--publish` is required for a hash-only GitHub comment. Before any comment write it verifies the GitHub token identity via `/user` and requires the authenticated login to equal the repository owner, preventing an Actions/bot token from creating a non-owner witness. It publishes no raw schedule bytes and does not call StrikerAPI, Supabase or model code. If GitHub server creation time is not strictly before the requested quote time, the result is marked too late and quote capture remains blocked. No comment was posted in this run.
- Final exact-head CI for #1303: [PR validation #52272025154](https://github.com/MaksimBlud/football-ai/actions/runs/52272025154) SUCCESS; [exact-head PR #52272025235](https://github.com/MaksimBlud/football-ai/actions/runs/52272025235) SUCCESS. New publisher regressions passed 10/10, including rejection of non-owner tokens before any comment write; existing source-bundle, witness, frozen-feature and production-artifact checks passed. #1303 is Draft and based on #1302's branch, not main.
- Parent chain remains stacked: #1296 → #1297 → #1298 → #1299 → #1300 → #1302 → #1303; #1301 is a separate sibling on #1300. #1302 is Ready for review but its base #1300 is Draft; do not merge #1302/#1303 independently of the parent chain.
- Rechecked default-deny PRs #1119 (HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe`, 8/8 PR workflows SUCCESS) and #1130 (HEAD `ba572ac97708513fd0aadd67d379635975206520`, 8/8 SUCCESS). Both target main and modify the same four V2 workflow files plus the manual quote-trigger test; #1119 additionally holds the recovery workflow, while #1130 adds a dedicated access-hold validation workflow/test. They overlap and must not be merged as two independent un-restacked PRs. Neither was merged.
- Official StrikerAPI docs were re-read: `list_games` costs 2 credits, `get_line_at_time` costs 5, the free plan is 500 credits/month for the latest two seasons, and `estimate_only=true` estimates cost without charging or running the call. The `get_line_at_time` response's `at_time` has `captured_at` and `minutes_before_time`; the current parser correctly computes strict scheduled-time distance from `game.scheduled_start`, rejects `captured_at >= kickoff`, rejects captures after requested time/source capture, and discards `closing` and closing-derived fields. Provider docs warn `is_pregame` alone can remain true after scheduled kickoff. No StrikerAPI request or credit spend occurred. [list_games](https://strikerapi.com/docs/list-games) · [get_line_at_time](https://strikerapi.com/docs/get-line-at-time) · [timing and rights](https://strikerapi.com/docs/timing-and-rights).
- Current documentation refresh (2026-12-28): the official `get_line_at_time` page now explicitly lists optional `estimate_only` and describes it as a no-charge estimate. The raw `/openapi.json` endpoint was inaccessible to this audit client, so request-schema parity was not independently confirmed this run; do not send the field in a live request until the raw schema is re-read. No provider request or credit spend occurred.
- Market-source compatibility remains unproven: the original training source priority is Bet365 → Pinnacle → Average, while the StrikerAPI at-time parser currently preserves raw bookmaker rows and does not yet map them to that frozen source priority. It remains evidence-only and not an evaluation-ready market baseline.
- Football-Data's official fair-use page still shows Updated 24/12/26 and excludes automated AI data-training bots/scrapers from its free CSV permission. The daily main source path remains a rights hold; default-deny PRs #1119/#1130 remain unmerged. [Policy](https://football-data.co.uk/contact.php).
- No target outcomes were read, no inference/training/refit or threshold/weight/feature/lambda change occurred, no The Odds API or StrikerAPI call/credit was used, no Supabase write/DDL occurred, no production `.pkl` changed, no PR was merged, main/schedules/other-agent settings were not changed.

---

## 2026-12-28 04:56 UTC — fresh-main V2 audit, pre-match availability, and provider-rights correction

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` still has its latest main checkpoint at 2026-10-18. This update is confined to the existing docs PR #1225.
- Re-read main Original Forward workflow `.github/workflows/serie-a-v2-forward-preview.yml`, blob `48ce3b0d8e31c4cf293b94500e9c320047311467`, cron `8 8 * * *`, and `serie_a_v2_forward_capture.py`, blob `5db02cbd1367ed25b994b152acf371421859a014`. The source-order defect is still present: line 278 reads saved quotes before line 279 discovers source archives. Draft #1188 is still stacked on a non-main base; no source-first repair is on main.
- Latest Original Forward run #52128571598 succeeded on main but reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, and `forecasts_created=0`. Its source artifact SHA was verified; this is source-archive proof only, not a real quote or prediction. Current-Form Forward #52129340670 also succeeded but reported `quotes_seen=0` and `v2_current_form_shadow_captured=0`.
- Current-Form Source Capture #52106400419 was a scheduled main run and uploaded artifact #17974981661. Do not download or reuse that Football-Data artifact: the current-form raw-archive filtering hazard remains documented below, and the current fair-use policy excludes this project's daily automated AI-data collection path.
- Fresh read-only Supabase aggregate at 2026-12-28 04:56 UTC queried only `public.odds_snapshots` pre-match timestamps and fixture identity. It found 3,915 strict pre-kickoff rows across 327 events, **0 future-event pre-match rows**, and **0 strict pre-match rows in the previous 7 days**. Latest strict snapshot by league: Bundesliga 2026-09-11; EPL 2026-10-09; Eredivisie 2026-09-11; La Liga 2026-09-11; Ligue 1 2026-09-11; Primeira Liga 2026-09-11; RPL 2026-09-05; Serie A 2026-10-13; Turkey Super Lig 2026-09-11. No score, result, settlement or target-outcome fields were selected.
- Official StrikerAPI Terms of Service §4, effective 2026-10-17 and last updated 2026-12-07, now explicitly state that free credits are topped up to 500 within about three days after each monthly signup anniversary, only with verified email and no active/past-due paid subscription, and only if total balance (plan plus wallet/top-up) is below 500. This is not a UTC calendar-month or rolling-30-day reset. The account-specific signup anniversary, eligibility and current balance remain unknown. Existing Draft #1298 was updated to expose the verified provider rule separately from unverified account-specific boundaries; exact-head push run #52227696192 is still in progress at this checkpoint. No StrikerAPI request or credit spend occurred.
- Official Football-Data contact/fair-use page now displays Updated 24/12/26 and continues to restrict free CSV use to personal betting/academic research with manual or at most twice-weekly light automation; it excludes commercial or AI data-training projects involving automated bots/scrapers. Keep the daily main Football-Data collectors quarantined. Root default-deny PR #1119 remains open/non-Draft at HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe`, with 9/9 exact-head checks successful; it is still HUMAN-MERGE only and not merged. No cron was changed.
- PR #657, #659 and #660 are confirmed merged. PR #1298 remains Draft/stacked; #1297 and #1296 remain Draft ancestors. PR #1188 remains Draft/stacked. No PR was merged in this run.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 3,799 training rows, 19 features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`; production `.pkl` unchanged. The prospective primary-outcome gate remains 0/30; no Brier/LogLoss comparison is admissible.
- No target outcomes were read, no model inference/training/refit or threshold/weight/contract change occurred, no The Odds API or paid provider call was made, no Supabase write/DDL occurred, and no main merge, schedule change or other-agent setting change was made.

---

## 2026-12-27 23:03 UTC — original market-source timing and exact-head regression

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main continuity file still ends at its 2026-10-18 checkpoint. This update is confined to the existing docs PR #1225.
- Exact original market-input rule re-read from `historical_football_signal_lab.py`, blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`: `MARKET_TRIPLETS` chooses the first complete valid 1X2 triple in order Bet365 (`B365H/B365D/B365A`), Pinnacle (`PSH/PSD/PSA`), then Average (`AvgH/AvgD/AvgA`). The frozen candidate fingerprint includes derived market probabilities but does not preserve per-row source labels or quote timestamps.
- Official Football-Data documentation says the unsuffixed odds set is collected after market opening at times specified on its fixtures page; the second set is closing odds and carries a `C` suffix in the column names. The original V2 source builder uses unsuffixed columns, so its training market input is not established as a closing-line input. [Football-Data odds-column timing](https://football-data.co.uk/downloadm.php).
- StrikerAPI `get_odds` parser PR #1291 currently returns a closing triple and deliberately omits Avg. It is not interchangeable with the original market input. Provider source lineage is not published per dataset; source/time compatibility remains `UNVERIFIED`, and `market_anchor_available=false`. [StrikerAPI get_odds](https://strikerapi.com/docs/get-odds) · [usage rights/source limitations](https://strikerapi.com/docs/usage-rights).
- New Draft [PR #1295](https://github.com/MaksimBlud/football-ai/pull/1295), exact HEAD `c6f6d67cab982f69a3974778d352901fac64ee62`, adds five test-only regressions pinning the original source fallback order, de-vigging and invalid-source behavior. It also updates the dedicated V2 shadow workflow to pin checkout and assert the exact PR source SHA. Dedicated [V2 run #52185163336](https://github.com/MaksimBlud/football-ai/actions/runs/52185163336) checked out that exact SHA and passed 15 tests plus the production `.pkl` guard; all 7 PR checks completed SUCCESS. HUMAN-MERGE only; no merge.
- Fresh read-only Supabase: strict future pre-match `odds_snapshots` query returned `[]`. Serie A 2026/27 identity-only metadata query returned 163 rows / 163 raw identities; the current-form source artifact contains 160 canonical prior-day rows after existing alias normalization. No score, result, price, settlement or target-outcome fields were selected.
- Main original forward run #52128571598 still reported 0 quotes / 0 previews / 0 forecasts; current-form forward run #52129340670 reported 0 quotes / 0 shadows. Source artifact SHA and parent-run evidence remain verified, but no real inference occurred.
- Original candidate remains unchanged: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`, stability gate FAILED. Prospective outcome gate remains 0/30; no Brier/LogLoss comparison is admissible.
- No provider request/credit, The Odds API call, Supabase write/DDL, target-outcome read, model inference, training/refit, production artifact change, cron change, main merge, or other-agent change.

---

## 2026-12-27 19:52 UTC — fresh-main original V2 runtime, empty future-quote gate, and source-safety blockers

- Fresh `main` is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main's `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and its latest heading is still 2026-10-18. This update is confined to the existing documentation branch for [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225); no main change or merge.
- Current-form source capture [run #52106400419](https://github.com/MaksimBlud/football-ai/actions/runs/52106400419) completed SUCCESS on main at 2026-12-27 12:11:01 UTC. It ran 19 tests; the report says 160 completed prior-day 2026/27 feature-input events, 10 frozen old-season CSVs plus one current-season source file, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid provider calls, zero Supabase writes, and no target-outcome scoring. Source artifact #17974981661 has GitHub ZIP SHA-256 `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`.
- Current-form forward preview [run #52129340670](https://github.com/MaksimBlud/football-ai/actions/runs/52129340670) completed SUCCESS at 2026-12-27 15:21 UTC and ran 53 tests. It authenticated source artifact #17974981661 and its successful main parent run #52106400419; source age at verification was 11,441 seconds. The actual report has `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and zero paid calls/writes. Output artifact #17983084981 SHA-256: `78004c1a8b5b80c0adfcf72dde993abbfae8a5c363acf7d51324dcd26d03865c` (digest independently matched to the GitHub Actions artifact metadata).
- Original old-season forward preview [run #52128571598](https://github.com/MaksimBlud/football-ai/actions/runs/52128571598) completed SUCCESS and ran 71 tests. It verified the separate original source artifact #17977486910 from main run #52112692644: 3,800 historical results / 10 pre-prospective CSVs and the frozen candidate SHA. It then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`; no target outcomes, paid calls or Supabase writes. Output artifact #17984240317 SHA-256: `d6d6365003d491fb962ad8c51bdd2a2051d262da65121c6394a1218d2039eec0`.
- Read-only Supabase pre-match query on `public.odds_snapshots`, restricted to `commence_time_utc > now()` and grouped by league, returned an empty result (`[]`) on 2026-12-27 19:52 UTC. No future event currently has a saved pre-kickoff quote available for V2 inference. No prices, score/result columns, or settlement data were selected.
- Fresh main still has the source-order defect in `serie_a_v2_forward_capture.py`: line 278 reads `fetch_saved_upcoming_serie_a_quotes(...)` before line 279 calls `discover_archives(...)`. The source-before-quote repair remains in Draft #1188, stacked on a policy branch; do not duplicate it.
- Fresh main also still has the current-form raw-archive hazard in `serie_a_v2_current_form_source_capture.py`: after validating filtered rows, line 202 writes the original `raw` CSV bytes. The parser reads the full CSV before date filtering. A 160-row prior-day count therefore does not prove that same-day/future tails were excluded from the uploaded artifact. Draft #1191 contains the filtered-prefix archive repair and remains stacked on the rights/source-first chain.
- Default-deny protection is ready for human review, not merged: [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe`, 9/9 exact-head checks successful; and [PR #1130](https://github.com/MaksimBlud/football-ai/pull/1130), HEAD `ba572ac97708513fd0aadd67d379635975206520`, 8/8 checks successful. Both target the same main SHA and overlap in the V2 live-workflow hold. Review #1119 first, then re-evaluate #1130; do not merge both blindly. The proposed hold keeps existing cron definitions but gates live source/quote/inference and artifact-upload steps.
- [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294), HEAD `2e380b5be503896b29f2f9dbc3efc776645b4f69`, adds a regression that loads the persisted candidate and validates its exact 19-feature order, 20x2 weights, medians/scaler, training fingerprint, and lambda/gate contract. All 7 exact-head check runs passed. [PR #1291](https://github.com/MaksimBlud/football-ai/pull/1291) has 8 successful exact-head check runs for its offline get_odds parser; [PR #1293](https://github.com/MaksimBlud/football-ai/pull/1293) remains Draft/stacked and has only its dedicated offline parser check. The parser's market-source compatibility remains UNVERIFIED; no live provider call or credit was made.
- Frozen candidate remains unchanged: SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, 3,799 training rows, 19 features, 20x2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate false. The feature-input gate has 160 metadata identities; the separate prospective outcome-evaluation gate remains **0/30**. No Brier/LogLoss comparison is admissible and no V2-over-market claim is made.
- No provider request, StrikerAPI credit spend, The Odds API call, Supabase write/DDL, target-outcome read, production `.pkl` change, training/refit, threshold change, schedule change, main merge, or other-agent setting change occurred in this run.

---

## 2026-12-26 04:04 UTC — witnessed source bundle integrated with original V2 history features

- Draft [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288), exact HEAD `0f2c007d47efa3dda2c03b14a87a0e917a7883c3`, is a child of Draft #1286 at exact base `46cd0822095b54d9b01e18a520486295be76b9d6`. It ports the existing #1274 history adapter and #1287 frozen feature-manifest bridge onto the #1286 server-witness chain, and carries the explicit card-median behavior from #1248.
- The shared private capture receipt now binds each historical source row to one target game ID and ordered home/away team IDs. The frozen feature builder rechecks those IDs against the outcome-blind schedule fixture; the existing target-quote source verifier independently reads the same bundle and derives the same fixture identity. A cross-module synthetic regression proves both consumers accept the same validated receipt and manifest digest.
- The validator retains provider team names needed by the original rolling feature builder, records card fields as unused, and leaves the four original card-difference features missing for the original frozen imputer. The original 19-feature order, candidate SHA, medians, scaler, weights and lambda values are unchanged.
- Exact-head push and pull-request workflows both pass on the same SHA: [push exact-head #51894039883](https://github.com/MaksimBlud/football-ai/actions/runs/51894039883), [push source-bundle validation #51894039908](https://github.com/MaksimBlud/football-ai/actions/runs/51894039908), [PR exact-head #51894042968](https://github.com/MaksimBlud/football-ai/actions/runs/51894042968), [PR source-bundle validation #51894042923](https://github.com/MaksimBlud/football-ai/actions/runs/51894042923). Each exact-head job ran 327 unittest tests plus 69 pytest tests; the frozen candidate and production artifact guard passed. This is offline/synthetic evidence only.
- #1288 supersedes the separate #1287 feature branch for integrated review; do not merge #1287 independently if #1288 is accepted. It also contains the #1248 card-median policy changes; coordinate those sibling PRs before any merge/rebase.
- Remaining blockers: no live StrikerAPI capture or credit spend; the provider at-time price representation is still inconsistent between the endpoint page (string) and OpenAPI schema (object); no decimal odds parser or proven Bet365 → Pinnacle → Avg source-priority bridge; no real inference. The 30-primary-completed-event evaluation gate remains 0/30. No protected target outcomes were read or scored.

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. This is a documentation-branch update only: no main mutation, merge, provider request, Supabase write/DDL, production artifact change, paid API call, schedule change or other-agent change.

---

## 2026-12-26 00:47 UTC — recheck of original V2, at-time witness and provider provenance

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; this update is confined to the existing documentation branch for PR #1225. No main mutation or merge occurred.

### New at-time witness integration

- Draft [PR #1286](https://github.com/MaksimBlud/football-ai/pull/1286), exact HEAD `46cd0822095b54d9b01e18a520486295be76b9d6`, is based on Draft #1285 (`a84ae11072837efff72d8c284ac1c2b68b130bdd`). Its two push and two pull-request workflow runs all succeeded: [51853672505](https://github.com/MaksimBlud/football-ai/actions/runs/51853672505), [51853672623](https://github.com/MaksimBlud/football-ai/actions/runs/51853672623), [51853678082](https://github.com/MaksimBlud/football-ai/actions/runs/51853678082), [51853678100](https://github.com/MaksimBlud/football-ai/actions/runs/51853678100). Each exact-head job ran nine unittest groups totaling **324 tests** and confirmed the frozen candidate and production model artifacts were unchanged.
- #1286 now completes the third witness in `serie_a_v2_strikerapi_schedule_witness.py`: after re-verifying the private quote bundle it publishes only the quote-manifest SHA, source-archive SHA, prior witness IDs/digests and fixture identity. It re-fetches the owner-authored source, schedule and quote comments, then checks `source witness < schedule witness < every provider at_time.captured_at < quote-bundle witness < kickoff`. The receipt remains evaluation-ineligible. The verifier requires the comment author to equal the repository owner, so a live run needs a separately authorized owner credential able to create issue comments; the standard GitHub Actions bot token alone will not satisfy that identity check. The current CI workflows are offline-only and use synthetic comments/fake bundles; no live provider call, credit spend, GitHub comment publication, owner credential or Supabase write was used or verified.
- The generic timestamp-witness implementation in Draft #1256 is not an ancestor of #1285/#1286. Since #1286 now implements and tests the source/schedule/quote witness chain in the at-time capture path, treat #1256 as a parallel implementation to compare, not as a required dependency to merge independently.
- **Important integration split discovered:** the actual original-history adapter is in a separate Draft chain: #1274 (`e6dd29f5ca7d1f787f1a283382c2e14f394b9f6a`) adds `serie_a_v2_strikerapi_history_adapter.py`, then #1275 (`760650ae27ece71903d9853b8537f651d860fbbd`) adds at-time quote capture on top of #1274, and #1276 continues fixture identity. #1274 passed both exact push and PR checks (30 + 74 unittest tests and 60 pytest tests per job); its `test_validated_strikerapi_rows_feed_exact_frozen_manifest_and_shadow_with_card_medians` builds the exact 19-feature manifest and runs the original frozen `shadow_preview` on one synthetic fixture, asserting 15 observed / 4 median-imputed, `active_lambda=0`, no prospective/product eligibility, zero paid requests and zero DB writes. #1275 passed both exact push and PR checks (30 + 74 unittest tests, 60 pytest tests and 32 at-time tests per job). This is a synthetic integration test, not a live forecast.
- #1286 is **not** based on #1275/#1274. Its ancestry is #1277 → #1278 → #1282 → #1283 → #1284 → #1285 → #1286. The inherited `serie_a_v2_strikerapi_at_time_quote_capture.py` differs: #1275 branch blob `c0e18a53f44fb2628ad2e04eda4311b5253b7195`, #1286 branch blob `5f723e60a4faf8a3b01c92dd1e1fb2b025228f37`; the #1286 branch does not contain `serie_a_v2_strikerapi_history_adapter.py`. Therefore the 324-test server-witness chain is not yet integrated with the history adapter that produces the original V2 rolling inputs. No single open branch currently proves the complete path from StrikerAPI historical source → original 19-feature builder → at-time quote → three server-time witnesses. These two chains must be reconciled in a dedicated integration/rebase PR before any live capture; do not merge either as a complete pipeline.
- The #1274 adapter intentionally ignores provider yellow/red-card totals because second-yellow semantics are not proven equivalent to original `HY/AY/HR/AR`. The frozen V2 contract still has 19 features; the four card-difference features are therefore missing at source and are filled by the original frozen imputer, whose four corresponding medians are all `0.0`. Report this as **15/19 observed, 4/19 median-imputed**, not 19 observed. This does not change weights or the contract, but the missingness must be recorded in every shadow receipt and kept separate from full-feature source validation.

### Current provider evidence and its limits

- Official StrikerAPI docs currently state `get_line_at_time` costs 5 credits/call and is included in the free plan for the latest two seasons; `list_games` costs 2 credits/call and also covers the latest two seasons. Strict pre-match odds require `minutes_before_scheduled_start > 0`, not merely `is_pregame`. [get_line_at_time](https://strikerapi.com/docs/get-line-at-time) · [list_games](https://strikerapi.com/docs/list-games) · [timing and rights](https://strikerapi.com/docs/timing-and-rights).
- The provider says match details/events refresh hourly and again daily, usually within one to two hours after full time. It keeps only the current record version (with a limited score/status/stat change log), not a full revision history; it also does not publish an underlying source list per dataset. Therefore a private raw-response SHA plus server-time witness proves exactly what the project received and when, but it does not prove the provider's upstream source lineage or make its statistics official league data. Preserve the provider name and these provenance limits in every receipt. The provider's Terms of Service §7 permit storing/deriving data, research, model training and commercial apps on the free plan, but §9 says third-party source limits may apply and the provider does not grant league/team/player marks or claim to be the original data producer. Therefore provider-level permission is not proof of upstream licensing for every field; keep source-specific rights as HOLD unless disclosed/confirmed. The 500-credit monthly top-up is conditional on a verified email and no active/past-due paid subscription, occurs within about three days of the account signup anniversary (not a calendar-month reset), does not roll over, and the user's actual balance/anniversary was not checked. Raw/bulk odds-feed redistribution remains prohibited, and the account must remain open for a live product. [usage rights](https://strikerapi.com/docs/usage-rights).
- No StrikerAPI request or credit was used in this audit. The `at_time` projection is the only allowed pre-match quote projection; the endpoint response also contains later `closing` and closing-derived fields, which must not enter the pre-match feature or quote evidence.

### Fresh pre-match Supabase aggregate

- Read-only aggregate on `public.odds_snapshots` selected only league, event identity and timestamps; no prices, probabilities, scores or outcomes were selected. It returned **3,915 strict pre-kickoff rows across 327 events**, **0** strict rows in the last seven days and **0** future events with a strict pre-kickoff snapshot. Latest strict snapshots: Serie A 2026-10-13, EPL 2026-10-09, RPL 2026-09-05, other listed leagues 2026-09-11. No new quote material is available for prospective V2 capture.
- RLS remains disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger` and `public.epl_ai_market_pair_ledger`. This run performed no Supabase writes/DDL. Do not enable RLS without a separately reviewed policy plan; this inventory covered the public schema only.

### Main runtime and remaining source-order gap

- Re-read main workflow logs: Original Forward [run #51808276703](https://github.com/MaksimBlud/football-ai/actions/runs/51808276703) passed 71 tests and reported 3,800 historical rows / 10 files, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. Current-Form Forward [run #51809079596](https://github.com/MaksimBlud/football-ai/actions/runs/51809079596) passed 53 tests, verified 160 current-season feature-input events and the source artifact, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, and target outcomes remained unread/unscored.
- Main `serie_a_v2_forward_capture.py` still calls the saved-quote reader before its own `discover_archives` call. The workflow separately runs a source attestation step first, but the verified artifact identity is not passed into the quote reader; the reader re-discovers the artifact after the quote read. Thus the current workflow has a preliminary source attestation, but not a single immutable source receipt bound to the exact archive subsequently used. Draft #1188 remains the source-first code repair and is not in main.
- The current-form source and forward workflows still upload public Actions artifacts containing source files. [Source artifact #17848199336](https://github.com/MaksimBlud/football-ai/actions/runs/51786640649/artifacts/17848199336) is 445,430 bytes (SHA-256 `ac57f23454315524a8ca03a347b41415c7fc38b4e12a81d64bbfdf3ef3b00961`); [forward artifact #17857287962](https://github.com/MaksimBlud/football-ai/actions/runs/51809079596/artifacts/17857287962) is 446,617 bytes (SHA-256 `a2329a41dc112545e654a816cc9117c6700bcd493e7234c4fb6efe68c8efa987`). Neither was downloaded or opened. Draft #1119 remains the direct-main default-deny candidate and has not been merged.

### Original market-source compatibility (critical)

- The V2 source experiment is `MARKET_ANCHOR_1X2_V1`. Its historical market probabilities come from `historical_football_signal_lab.py`: `MARKET_TRIPLETS = [(B365H,B365D,B365A), (PSH,PSD,PSA), (AvgH,AvgD,AvgA)]`; `_market_probabilities` takes the first complete triple in that order and de-vigs inverse decimal odds. V2 trains its residual against those `market_home/market_draw/market_away` probabilities.
- The current main `save_serie_a_odds_snapshot.py` uses The Odds API's `aggregate_event_h2h`, which averages decimal prices across all returned bookmakers. `public.odds_snapshots` stores only `home_odds/draw_odds/away_odds`, `bookmakers_count` and timestamps; it has no bookmaker key or source field. `serie_a_v2_frozen_shadow_preview.py` currently builds its market baseline from this aggregate triple. This is **not proven equivalent** to the frozen V2 training market (B365 → Pinnacle → Avg). Do not use current aggregate `odds_snapshots` as a valid V2 market comparison until a preregistered source-compatibility bridge is proven; no table schema or data was changed.
- The StrikerAPI quote projection must preserve the same source priority and de-vig method: exact Bet365 first, exact Pinnacle second, and only a demonstrably equivalent historical `Avg` source as the third fallback. If no compatible source is present, exclude the event rather than average arbitrary books. American prices must be converted to decimal with a fixed tested formula before the existing market-probability function; this conversion and bookmaker selection do not yet exist.

### Quote-to-model odds normalization gap

- `validate_strikerapi_at_time_market_quote` in the #1286 chain returns only each book's raw `prices_raw` string from `at_time` and explicitly discards closing/closing-derived fields. It does not parse the three prices into decimal odds. The original `serie_a_v2_frozen_shadow_preview.py` requires decimal `home_odds`, `draw_odds`, `away_odds` and computes the market baseline from them. Therefore the current quote witness is evidence only; it is not yet a model-ready market snapshot.
- The separate #1286 `target_quote_capture.py` path uses `get_line_movement` (10 credits/call) and yields numeric American `home_ml`, `draw_ml`, `away_ml`; it still needs a frozen American-to-decimal conversion and a witness-bound quote projection before it can feed `shadow_preview`.
- The frozen training path's market definition is not an arbitrary multi-book consensus: `historical_football_signal_lab.py` uses `MARKET_TRIPLETS = [(B365H,B365D,B365A), (PSH,PSD,PSA), (AvgH,AvgD,AvgA)]`, selects the first complete triple in that order, then de-vigs inverse decimal odds. A StrikerAPI adapter must preserve this priority (Bet365 → Pinnacle → a demonstrably equivalent `Avg` source); do not average arbitrary books or substitute a provider-wide consensus. If the exact source cannot be identified for a fixture, fail closed and exclude that fixture from the frozen-market comparison. The current quote bundles contain multiple books but do not yet implement this contract-preserving selection.
- Official `get_odds` costs 5 credits/call and returns numeric American `home_ml_close`, `draw_ml_close`, `away_ml_close` plus `captured_at`; its response also contains completed-game `result`/`outcome` fields and can have `captured_at=null` for lines loaded after kickoff. It is a possible current-quote input at the same per-match cost as `get_line_at_time`, but only a scheduled target with non-null `captured_at < starts_at` may be admitted, and all result/outcome fields must be discarded. The exact `get_line_at_time` `prices` string format is not documented in the response example, so do not invent a parser. No odds-conversion code, real quote normalization, or live API request has been performed. See [get_odds](https://strikerapi.com/docs/get-odds), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), and [strict timing rules](https://strikerapi.com/docs/timing-and-rights).
### Frozen model and evaluation boundary

- Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 3,799 training rows through 2026-06-30, original 19 features and 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate FAILED. No weights, medians, scaler, feature contract or production `.pkl` changed.
- Prospective evaluation gate remains **0/30**. No protected target outcomes were read or scored; no Brier/LogLoss comparison, superiority claim, promotion or betting is admissible. No The Odds API request, Supabase write/DDL, schedule/cron change or other-agent setting change occurred.

---
## 2026-12-25 19:48 UTC — fresh main, forward-only runtime and pre-match Supabase audit

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current main `PROJECT_CONTINUITY.md` is still older than this audit; this update is on the existing documentation branch for PR #1225 only. No main mutation or merge occurred.

### Latest main workflow evidence

- Current-Form Source Capture [run #51786640649](https://github.com/MaksimBlud/football-ai/actions/runs/51786640649) completed successfully on main. Its log reports 19 offline tests passed, 3,800 historical rows plus 160 prior-day 2026-2027 feature-input rows, 160 canonical completed primary events after the frozen Atalanta alias, 11 source files, `feature_source_gate_passed=true`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `supabase_writes=0`.
- Its public Actions artifact [#17848199336](https://github.com/MaksimBlud/football-ai/actions/runs/51786640649/artifacts/17848199336) is 445,430 bytes, SHA-256 `ac57f23454315524a8ca03a347b41415c7fc38b4e12a81d64bbfdf3ef3b00961`, and expires 2027-03-25. The upload log confirms 12 files. The archive was not downloaded or opened in this audit.
- Current-Form Forward [run #51809079596](https://github.com/MaksimBlud/football-ai/actions/runs/51809079596) completed successfully on main. It re-verified the source archive, reports 3,960 historical rows / 160 current-season inputs, `fresh_for_new_quote=true`, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and `production_or_supabase_writes=0`.
- Its public Actions artifact [#17857287962](https://github.com/MaksimBlud/football-ai/actions/runs/51809079596/artifacts/17857287962) is 446,617 bytes, SHA-256 `a2329a41dc112545e654a816cc9117c6700bcd493e7234c4fb6efe68c8efa987`, expires 2027-03-25, and the upload log explicitly includes `artifacts/serie_a_v2_current_form_sources_used/`. The archive was not downloaded or opened.
- Original Forward [run #51808276703](https://github.com/MaksimBlud/football-ai/actions/runs/51808276703) completed successfully on main: source archive SHA verified, 3,800 historical rows / 10 old-season files, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Its output artifact [#17857402868](https://github.com/MaksimBlud/football-ai/actions/runs/51808276703/artifacts/17857402868) is only 1,460 bytes; the log says two files were uploaded. The run still uses `actions/checkout@v4`, `setup-python@v5`, and `upload-artifact@v4`, producing the Node 20 deprecation warning.

### Main source-order defect and root hold

- Fresh main `serie_a_v2_forward_capture.py` blob is `5db02cbd1367ed25b994b152acf371421859a014`. In `main()`, `fetch_saved_upcoming_serie_a_quotes(...)` is called before `discover_archives(...)`; source verification is therefore not performed before the quote read. The source-first runtime repair remains Draft PR #1188, stacked on #1186 → #1120 → #1119; it is not in main.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, direct-main and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. GitHub reports **9/9 exact-commit check runs successful**. It sets live access to default-deny across the original forward, current-form capture/forward, free diagnostic and candidate recovery workflows; live credentials are step-scoped and source artifact uploads are held. It does not change the existing schedules. HUMAN-MERGE only; no merge was performed.
- The two 2026-12-25 current-form artifacts above prove that the default-deny root is not yet on main. The root hold does not retroactively remove already-published artifacts. Do not treat these public artifacts as private source storage.

### Read-only Supabase pre-match metadata

- `public.odds_snapshots`: Serie A 625 rows, 620 strict pre-kickoff rows across 63 event IDs; latest strict snapshot `2026-10-13 14:48:53.042620 UTC`. The aggregate selected only event identity and timestamps, not prices, probabilities or outcomes.
- `public.league_finished_results`, Serie A season `2026-2027`: 163 raw rows / 163 raw fixture identities; applying the original V2 Atalanta alias produces **160 canonical identities**, latest match date 2026-12-20. This is the lagged feature-input count, not the prospective target-outcome evaluation gate.
- The separate preregistered evaluation gate remains **0/30**. No target outcomes were read or scored, and no Brier/LogLoss comparison is admissible.
- Supabase metadata also reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL or policy changes were made.

### Current at-time witness and free-provider status

- [PR #1285](https://github.com/MaksimBlud/football-ai/pull/1285) remains Draft at exact HEAD `a84ae11072837efff72d8c284ac1c2b68b130bdd`; all four exact-head check runs passed. Its server-time schedule witness correctly treats the caller clock as untrusted and requires the provider quote capture after the GitHub schedule witness. The integrated CI log includes 15 schedule-witness tests; the recorded full offline suite is 313 tests. No live StrikerAPI call or credit spend occurred.
- The generic private source/quote manifest witness is separately implemented in Draft PR #1256 (18 offline tests, exact-head validation successful). It is not an ancestor of the #1285 branch; retain this as an integration/rebase dependency before claiming a complete externally anchored quote-bundle proof.
- Current official [StrikerAPI get_line_at_time documentation](https://strikerapi.com/docs/get-line-at-time) states 5 credits per call and inclusion in the free plan for the latest two seasons. The official site states 500 free credits per month. [Timing and rights](https://strikerapi.com/docs/timing-and-rights) requires a strict scheduled-start cut using `minutes_before_scheduled_start > 0`; it distinguishes provider-captured timestamps from later closing fields and allows storage/research/training while prohibiting raw/bulk odds-feed redistribution. Use only the validated `at_time` projection; never use closing data as a pre-match snapshot. No API request, key use or credits were spent.

### Frozen V2 and safety

Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 3,799 training rows, original 19 features, original 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED. No feature, median, scaler, weight, lambda, production `.pkl`, Supabase row, DDL, schedule, cron or other-agent setting changed. No paid The Odds API call, target-outcome read, bet, promotion, main mutation or merge occurred.

---

## 2026-12-25 — At-time 1X2 market quote capture contract

### New code PR

- [PR #1275](https://github.com/MaksimBlud/football-ai/pull/1275), head `760650ae27ece71903d9853b8537f651d860fbbd`, is Draft, one commit / four files, and is stacked on [PR #1274](https://github.com/MaksimBlud/football-ai/pull/1274) at `e6dd29f5ca7d1f787f1a283382c2e14f394b9f6a`. It adds a manual-only `get_line_at_time` validator/private capture module, offline tests, a research note, and extends the existing private-capture validation workflow. It does not add a schedule or a new live-data workflow.
- Exact-head checks [#51730027586](https://github.com/MaksimBlud/football-ai/actions/runs/51730027586) and [#51730032958](https://github.com/MaksimBlud/football-ai/actions/runs/51730032958) both succeeded on the same SHA. The log confirms `PASS: exact HEAD 760650...`, 60 pytest tests, 30 private-capture tests, 74 prequote-validator tests, and 32 at-time quote tests: **196 successful test cases** across the integrated validation job. Frozen candidate / production artifact guards passed.

### New source-before-quote protection

- The official [StrikerAPI get_line_at_time endpoint](https://strikerapi.com/docs/get-line-at-time) costs 5 credits per call, is included in the free plan for the latest two seasons, and the page advertises 500 free credits per month / 100 calls if no credits are spent elsewhere. The response provides each bookmaker's actual `at_time.captured_at` and also later `closing`, `line_change`, `implied_probability_change` and `same_capture` fields.
- The new validator accepts only Serie A moneyline (1X2), binds the exact canonical request and raw response SHA-256, checks the supplied source archive SHA **before the API request**, and requires the source archive capture time to precede every included bookmaker's `at_time.captured_at`. It also requires `at_time.captured_at <= requested_time < kickoff`, exact game/market/label/kickoff identity, and a consistent `minutes_before_time`.
- Only bookmaker plus `at_time` is emitted into the validated projection. Later `closing` prices and closing-derived changes are deliberately excluded. The raw response (which contains those fields) is retained only inside the owner-only private bundle alongside exact request bytes, source archive bytes and a canonical SHA manifest; it is not uploaded to GitHub artifacts or Supabase.
- Parent source-run/manifest authentication remains an explicit caller prerequisite. This module re-hashes the supplied source bytes and checks the supplied capture timestamp, but it does not claim to authenticate the parent source run by itself.
- The capture client requires an explicit API key and HTTP session. CI uses fake responses only; no StrikerAPI request was made and no credits were spent.

### Evaluation boundary unchanged

- The projection is market evidence only: `target_outcomes_read=false`, `evaluation_gate_open=false`, `eligible_for_frozen_prospective_cohort=false`, `product_publishable=false`, `no_bet=true`.
- No 19-feature inference, Brier/LogLoss, target-outcome scoring, model-weight changes, lambda changes, production `.pkl` changes, Supabase writes/DDL, paid API calls or auto-promotion occurred.
- Manual dependency order for this branch is #1247 → #1274 → #1275. #1275 must not be merged before #1274 and remains Draft / HUMAN-MERGE.


## 2026-12-25 — Fresh original V2 source-order and runtime audit

**Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. No main mutation or merge occurred.**

### Exact-head integration result

- [PR #1274](https://github.com/MaksimBlud/football-ai/pull/1274), head `e6dd29f5ca7d1f787f1a283382c2e14f394b9f6a`, remains Draft and is stacked on #1247. Push run [#51721672246](https://github.com/MaksimBlud/football-ai/actions/runs/51721672246) and PR run [#51721678239](https://github.com/MaksimBlud/football-ai/actions/runs/51721678239) both succeeded on that exact head.
- The actual PR job log reports **60 passed**, not 164. It also confirms `PASS: exact HEAD e6dd29f5...` and `PASS: frozen candidate and production model artifacts unchanged`. No live StrikerAPI request or real provider response was used; the validator-to-adapter path is covered by offline integration fixtures only.
- The adapter consumes the validated projection, maps historical goals/corners and team identity, and leaves four unverified card fields missing for the unchanged frozen median imputer. It does not independently re-hash raw bytes; the upstream validator/private capture owns raw-byte SHA proof.

### Current-main Original Forward source-order defect

- Main `serie_a_v2_forward_capture.py` blob is `5db02cbd1367ed25b994b152acf371421859a014`. Its `main()` still calls `fetch_saved_upcoming_serie_a_quotes(...)` before `discover_archives(...)` (current lines 278–279). The workflow separately runs a source attestation step first, but the attestation output is not passed into the forward reader as a bound source receipt.
- [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188), head `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`, contains the actual source-first `main()` path: check the owner-controlled rights gate, discover and authenticate the parent source run, download and verify the exact ZIP SHA, then lazily initialize Supabase and read saved quotes. Its regression asserts `verify_parent → load_archive → verify_zip → read_quotes → prepare`.
- The safe manual dependency order is #1119 → #1120 → #1186 → #1188. Recorded exact-head CI: #1119 has 8 successful checks (Dec 6); #1120, #1186 and #1188 each have one successful `Serie A Frozen V2 Shadow Tests` run (#47712704580, #49475489264, #49633246777). These runs were not freshly rerun in this audit. No PR was merged.

### Fresh main runtime evidence

- Original Forward [run #51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761), 2026-12-24 15:36 UTC, succeeded on main SHA `84c9f61...`: 71 tests passed; actual source artifact #17771828272 and parent run #51597173529 were verified, with 10 original historical CSVs / 3,800 matches. It reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Output artifact #17780781395 is only 1,457 bytes and is a source-check report, not a forecast.
- Current-Form Forward [run #51617232512](https://github.com/MaksimBlud/football-ai/actions/runs/51617232512), 2026-12-24 15:42 UTC, succeeded on the same main SHA: 53 tests passed; it verified source artifact #17769705489, SHA-256 `c4e7bb3c2f618906691a67eab4b8b1a262ebe764924f181c6b5c9c008d26a605`, with 3,960 historical rows (10 old-season files plus 160 lagged current-season feature-input rows). It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and `production_or_supabase_writes=0`. The 160 rows are not forecasts and do not open the separate 30-primary-completed-event evaluation gate.

### Read-only market-data state

- A new SELECT-only aggregate against `public.odds_snapshots` used only `snapshot_time_utc`, `commence_time_utc`, event identity and league. Across all stored leagues: **3,915 strict pre-kickoff rows / 327 events**, zero future-event rows, zero strict rows in the last seven days. Serie A: 620 rows / 63 events; latest strict pre-kickoff snapshot `2026-10-13T14:48:53.04262Z`. No result tables were queried.

### Provider documentation correction

- Current [StrikerAPI `get_game` documentation](https://strikerapi.com/docs/get-game) says one call costs 5 credits per match, accepts up to 10 `game_ids` in one batch at the same per-match cost, and the free plan covers the latest two seasons. The response includes historical score/result, team stats, odds and `game.updated_at`; the V2 adapter must continue to consume only the allowed historical fields and never treat this as a target-fixture response.
- [StrikerAPI `get_game_revisions`](https://strikerapi.com/docs/get-game-revisions) and [data timing/rights](https://strikerapi.com/docs/timing-and-rights) describe score/status and team/player counting-stat change logs beginning in December 2026. They are not a complete historical version archive: earlier corrections are absent and current records otherwise overwrite prior versions. Therefore they do not replace prequote raw-byte capture, capture time, provider update time and SHA.

### Action runtime pinning remains open

- Main `.github/workflows/serie-a-v2-forward-preview.yml` still uses `actions/checkout@v4`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`; the latest Original Forward log emitted the Node.js 20 deprecation warning while the runner forced Node 24.
- The open stacked pinning chain #1234 → #1235 → #1236 has recorded successful checks 8/8, 1/1 and 2/2 respectively. All remain Draft; #1234 targets main, #1235 targets #1234, #1236 targets #1235. No workflow schedule was changed.

**This audit made no provider calls, spent no credits, performed no Supabase writes/DDL, read no protected target outcomes, changed no frozen V2 weights/features/lambda or production `.pkl`, and merged nothing.**

## 2026-12-25 01:56 UTC — nullable terminal-page fix, exact-head CI and fresh pre-match audit

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge occurred.

### Scheduled fixture parser restack

- The latest parent [PR #1269](https://github.com/MaksimBlud/football-ai/pull/1269) is exact HEAD `66235cec9b21bfce04709c5bf4ed7cd6a1afeb9d`.
- The older stacked [PR #1270](https://github.com/MaksimBlud/football-ai/pull/1270) and [PR #1271](https://github.com/MaksimBlud/football-ai/pull/1271) still point to the earlier #1269 parent and must not be merged as-is.
- New Draft [PR #1272](https://github.com/MaksimBlud/football-ai/pull/1272) restacks the outcome-blind parser/schema work directly on #1269 HEAD. Exact PR HEAD is `55fe12ef9b99e2f1a13617847b2d896c4aeabc57`, base SHA `66235cec9b21bfce04709c5bf4ed7cd6a1afeb9d`.
- Exact push run [#51705438521](https://github.com/MaksimBlud/football-ai/actions/runs/51705438521) and exact PR-event run [#51705444638](https://github.com/MaksimBlud/football-ai/actions/runs/51705444638) both completed SUCCESS on the exact HEAD; each passed **89 offline tests**, verified the four frozen feature-builder/config Git blob SHAs, compiled the planner/tests, and passed frozen-candidate / no-production-`.pkl` guards.
- New OpenAPI correction: [StrikerAPI OpenAPI](https://mcp.strikerapi.co/openapi.json) declares `list_games.data.next_offset` as `number|null` and not required. Null is a valid terminal-page sentinel. The prior parser rejected null whenever present; #1272 accepts null while still rejecting booleans, negative values, strings and fractional offsets.
- #1272 also requires non-empty `home.abbrev` / `away.abbrev` and explicit JSON-null `neutral_site`, `attendance`, and `shot_coverage` placeholders. Missing keys are no longer treated as equivalent to null.
- Corrected the stale credit-plan wording to the actual dependency order: **scheduled fixture discovery → historical source capture → target quote capture**. The historical source still must finish before each target quote and remain within the 24-hour freshness window.
- This remains an offline parser proof only. No provider request, key, credit, quote, market odds, target outcome or model inference occurred.

### Fresh main V2 forward evidence

- Original Forward [run #51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761), 2026-12-24 15:36 UTC, SUCCESS on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`: 71 tests passed; the historical source ZIP SHA was verified against artifact #17771828272 and its successful source run #51597173529; the result reported `forecasts_created=0`, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, and `supabase_writes=0`. The 1,457-byte output artifact #17780781395 is a source-check report, not a forecast.
- Current-Form Forward [run #51617232512](https://github.com/MaksimBlud/football-ai/actions/runs/51617232512), 2026-12-24 15:42 UTC, SUCCESS on the same main SHA: 53 tests passed; it verified source artifact #17769705489 (SHA-256 `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605` is intentionally not restated here; use the exact digest in the earlier source receipt). The source contains 160 lagged feature-input identities and 3,960 historical rows; the run reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, and `target_outcomes_scored=false`. Its 446,639-byte output artifact #17780069046 includes the `sources_used` directory. Do not treat the feature-input count as prospective forecasts or the 30-event evaluation gate.
- The current-form output artifact and the earlier source artifact remain in GitHub Actions storage. No artifact was downloaded or deleted in this update. [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) disables future V2 live access and raw artifact upload when manually merged; it does not retroactively delete existing artifacts.

### Default-deny / source-first status

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, direct-main and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. The exact commit has **9/9 successful check runs**, including push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) and PR run [#47703315333](https://github.com/MaksimBlud/football-ai/actions/runs/47703315333). HUMAN-MERGE only; no merge was performed.
- Main's `serie_a_v2_forward_capture.py` still reads saved quotes before discovering source archives. The source-first runtime correction remains in the unmerged #1222 → #1232 → #1240 chain; no live source-before-quote runtime proof exists.
- The separate 30-primary completed-event evaluation gate remains **0/30**. No protected target outcome was read or scored.

### Read-only Supabase pre-match aggregate

A fresh SELECT-only query against `public.odds_snapshots`, filtering strictly to `snapshot_time_utc < commence_time_utc`, returned 3,915 strict pre-kickoff rows across 327 event IDs, zero future strict rows, zero strict rows in the last seven days, and latest strict snapshot `2026-10-13 14:48:53.042620 UTC`. The query selected only timestamps and event IDs; no score/result/settlement fields. No Supabase write or DDL occurred.

### Frozen model and safety

Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 3,799 training rows, original 19 features, original 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, and `stability_gate_passed=false`. No feature, median, scaler, weight, lambda, production artifact or schedule changed. No StrikerAPI request/key/credit, The Odds API call, Supabase write/DDL, model refit, target-outcome read, bet, promotion, main mutation or PR merge occurred.

---

## 2026-12-24 22:52 UTC — Football-Data policy refresh and source-rights gate

Fresh official public evidence was rechecked without downloading match data:
- The official [Football-Data data page](https://football-data.co.uk/data) now displays `Updated: 24/12/26`. It continues to describe the free CSV/Excel archive as intended for private individuals and excludes commercial or data-training products using automated bots, scrapers or AI.
- The [contact/fair-use page](https://football-data.co.uk/contact.php) was rechecked on 2026-12-24. Its current wording still limits free use to personal betting or academic research via manual download or light automated access no more than twice per week, and excludes commercial or AI data-training projects involving bots/scrapers. The current retrieval did not independently expose a newer contact-page header date; the last separately observed date remains 2026-12-21.
- The twice-weekly ceiling is not authorization for this project's daily GitHub Actions collector. Keep Football-Data automated source capture, frozen inference and AI training denied pending applicable provider-issued authorization. This is an internal fail-closed control, not a legal conclusion about every possible manual personal or academic research use.

Existing [PR #1196](https://github.com/MaksimBlud/football-ai/pull/1196) was updated in its existing branch, not main:
- Latest exact source HEAD: `36af731ac744e9561535dadfa1b0f6bba86e94ac`.
- Data-page note SHA-256: `6f2a1d209c915faaa9fcb84152978292cd034e91f49959dd9290f7c5fad9d7f3`.
- Contact/fair-use note SHA-256: `6bd40ae273794a8fcd98c5fce0e8d2581dd75dd946685e9910538eae720a1700`.
- Updated rights-manifest Git blob SHA-1: `6a0fb50ec9564c14420b6f8642d229b866c6dcbb`; the workflow preflight now pins this exact blob.
- The first exact-head push/PR runs #51682466658 and #51682474855 failed closed because the updated manifest's Git blob SHA had not yet been pinned and the preflight assertions still referenced the previous evidence. The manifest pin, implementation constant and assertions were updated. Final exact-head push run [#51682635611](https://github.com/MaksimBlud/football-ai/actions/runs/51682635611) and PR run [#51682638477](https://github.com/MaksimBlud/football-ai/actions/runs/51682638477) both completed SUCCESS on exact HEAD; each passed 269 original V2/source/forward/runtime tests plus 53 provider-rights/private-artifact/preflight tests, py_compile, frozen-candidate unchanged and production-.pkl guards. The first failed pair is superseded and is not final validation.

No Football-Data CSV download, provider contact, API request, StrikerAPI key/request/credit, The Odds API call, Supabase access/write/DDL, quote read, target-outcome read, feature calculation, inference, training/refit, production .pkl change, frozen V2 contract change, main mutation or merge occurred in this update. HUMAN-MERGE only.

---

## 2026-12-24 — Original V2: outcome-blind fixture projection and strict schema CI

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge occurred in this cycle. The copy of this file on main is still the 2026-10-18 entry. This section records newer evidence in the existing documentation branch only.

**Frozen original candidate:** `research/models/market_anchor_v2_serie_a_frozen_candidate.json` on main has Git blob `ac1303f6b096664983fbf52443bd0a381b23ba21` and embedded artifact SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. It retains 3,799 training rows, the original 19 features, the original 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, and `stability_gate_passed=false`. No candidate, feature, weight, lambda or production .pkl change was made.

**New stacked fixture-projection work:**
- [PR #1270](https://github.com/MaksimBlud/football-ai/pull/1270), parent of the schema refinement, remains Draft. Updated exact HEAD `862637539da1cd7b5e470d9df4b6cbc330e5c239`; [push CI #51673921130](https://github.com/MaksimBlud/football-ai/actions/runs/51673921130) and [PR CI #51673926288](https://github.com/MaksimBlud/football-ai/actions/runs/51673926288) passed 80 tests, exact checkout SHA and frozen-candidate/production-artifact guards.
- [PR #1271](https://github.com/MaksimBlud/football-ai/pull/1271), stacked on #1270, remains Draft. Updated exact HEAD `0b5924a1871246893ca1d1076b2a6104a49b29c8`; [push CI #51673924972](https://github.com/MaksimBlud/football-ai/actions/runs/51673924972) and [PR CI #51673930622](https://github.com/MaksimBlud/football-ai/actions/runs/51673930622) passed 85 tests. The exact checkout SHA, frozen source hashes and production .pkl guard passed.
- The first #1271 push at `7c686e83` failed eight assertion-message expectations after the new allowlist correctly rejected unknown outcome/market fields earlier than the older blacklist. The rejection order and summary-schema diagnostic were corrected; the final exact HEAD above passes. Do not treat the failed intermediate SHA as the final result.
- The child workflow branch filters were corrected in the parent and child branches so the stacked child receives its own PR-event validation. No main workflow or branch was changed.

The new offline `project_scheduled_fixture_response` requires the documented `list_games` aggregate summary, the provider's all-matching-finals scope statement, zero completed matches, and the complete documented summary metric set with every rate zero or null. It allowlists the response, game-row and nested team schemas; undocumented fields fail closed. It also requires JSON-null result/score placeholders and null attendance/shot-coverage. It returns only fixture identity/time/team metadata. This is parser-only: no provider request, key, credit, quote, market odds, target outcome, Supabase write or model inference occurred.

Official provider references rechecked 2026-12-24:
- [StrikerAPI list_games](https://strikerapi.com/docs/list-games): 2 credits per call; response summary scope covers every final matching the filters, not only the current page; documented response includes scheduled null score/result placeholders.
- [Data timing and rights](https://strikerapi.com/docs/timing-and-rights): for strict scheduled-kickoff point-in-time selection require known `captured_at` and `minutes_before_scheduled_start > 0`; `is_pregame` alone can include captures after scheduled kickoff. A null historical `captured_at` is not a point-in-time observation.
- [get_line_movement](https://strikerapi.com/docs/get-line-movement): 10 credits per call; hourly updates for matches in the next four days. No call was made.

**Read-only Supabase pre-match aggregate, 2026-12-24:** project status was `ACTIVE_HEALTHY`; `public.odds_snapshots` returned 3,966 rows, 3,915 strict pre-kickoff rows, 327 distinct event IDs among those strict rows, zero future strict rows, 51 rows at/after kickoff, and latest strict snapshot `2026-10-13 14:48:53.042620 UTC`. Query used only snapshot/kickoff timestamps, event IDs and team/league identifiers; no outcome columns were read. No Supabase write or DDL occurred.

**Unchanged runtime blocker:** main's `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; source-first correction remains in the unmerged stacked #1222 → #1232 → #1240 chain. The current main source/forward evidence still has zero eligible new quotes and zero V2 prospective forecasts. The feature-input gate (160 lagged fixture identities) is not the 30-primary completed-event evaluation gate. Prospective evaluation remains closed.

**Supabase security advisory:** the public-schema inspection reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No policy or DDL change was made. Enabling RLS without designing policies first would block legitimate access; this advisory is separate from the V2 pre-match evidence.

HUMAN-MERGE remains mandatory. #1270 and #1271 are Draft and stacked; neither may be merged independently or automatically. No protected 2026/27 target outcomes were read.

---

## 2026-12-24 — final #1270 alias-identity hardening

- Final [PR #1270](https://github.com/MaksimBlud/football-ai/pull/1270) HEAD is now \`7664e1fb19527c5db23b273d41382da2f2d3cd55\`, stacked on #1269 HEAD \`d9b62d0ded01d003f077ad98e850f6b21c8dfcc2\`. This supersedes the earlier 49dc / 79-test entry above.
- The final follow-up rejects duplicate fixture identities both by provider team IDs and by normalized home/away team names, so a provider ID change cannot silently duplicate a fixture. It also rejects a fixture whose home/away identities collapse to the same team.
- Exact push run [#51666197098](https://github.com/MaksimBlud/football-ai/actions/runs/51666197098) and exact PR-event run [#51666205973](https://github.com/MaksimBlud/football-ai/actions/runs/51666205973) both completed SUCCESS on the exact final HEAD. Each passed **80 offline tests**, verified the four frozen feature-builder/config blob SHAs, and passed frozen-candidate / no-production-\`.pkl\` guards.
- PR #1270 remains Draft, mergeable, and stacked; no merge. No provider/API request, key, download or credit; no Supabase access/write/DDL; no target outcome read.

## 2026-12-24 — follow-up: final #1270 exact-head rerun and official schedule timezone receipt

### Final outcome-blind fixture projection
- The previous 76-test result on #1270 HEAD \`581d746435b8967b18698516924a1098a7bfd80a\` is superseded by final HEAD \`49dc718c819d133c17666903460f2ce75b771080\`.
- Exact push run [#51665555889](https://github.com/MaksimBlud/football-ai/actions/runs/51665555889) and exact PR-event run [#51665562854](https://github.com/MaksimBlud/football-ai/actions/runs/51665562854) both completed SUCCESS on the exact final HEAD. Each ran **79 tests**, verified the four frozen feature-builder/config blob SHAs, and passed frozen-candidate / no-production-\`.pkl\` guards.
- The final follow-up adds a 200-row response cap, rejects non-numeric season identifiers and identical home/away provider team IDs, and broadens rejection of singular market/price aliases. PR #1270 remains Draft, mergeable, and stacked on #1269; HUMAN-MERGE only.
- Official StrikerAPI docs describe the \`list_games\` summary as covering every final match matching the filters, not only the current page. This validates the fail-closed design: a scheduled-only page is not accepted if its aggregate summary reveals any completed matches or non-zero outcome metric. No live \`list_games\` call was made.

### Official matchday-17 timezone confirmation
- The exact-head official schedule receipt run [#51483247936](https://github.com/MaksimBlud/football-ai/actions/runs/51483247936), on #1258 HEAD \`5daff1a21e623c82c36e85e2ea789a00d3650ef9\`, downloaded and parsed the pinned official Lega Serie A PDF with SHA-256 \`6d0fbd6722cad9e6f71da74818a4215ec5f2628c934a173fd8f2d1bbdd7a3fd7\`. It confirmed Cagliari–Genoa as \`2027-01-02T12:30:00+01:00\` = \`2027-01-02T11:30:00+00:00\`; the ten-fixture table uses Europe/Rome conversion, not an assumed UTC display.
- The receipt deliberately remains \`server_time_attested=false\` and \`schedule_receipt_eligible_for_quote=false\`. It verifies publisher schedule bytes and timezone conversion only; it is not a server-time witness, source SHA receipt, or source-before-quote proof. The #1269 common-window calculation remains 2026-12-30 19:45 UTC through 2027-01-02 11:30 UTC (63h45m), with earliest feasible source capture 2026-12-29 19:45 UTC, subject to future schedule revision checks.

### Documentation PR status
- This continuity update is on [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225), not main. Its latest documentation-only HEAD is \`431363f44c474909903b64c7ae3764ca40b2fc37\`, base main \`84c9f61e0750e73d052a600b201c04a912edb5ae\`. The previous 7/7 PR-event checks were on prior HEAD \`d33877a1f1cf2f6ac1de47bf3bed2fd2ebf486cc\`; no new exact-head run was observed for the latest docs-only commit, so do not treat the earlier checks as validation of this new HEAD.
- No main update or merge occurred.

## 2026-12-24 20:56 UTC — scheduled fixture outcome-blind gate and fresh main forward runs

### New V2-only child PR and exact-head validation
- New [PR #1270](https://github.com/MaksimBlud/football-ai/pull/1270), stacked on [#1269](https://github.com/MaksimBlud/football-ai/pull/1269), adds \`project_scheduled_fixture_response\` to the offline V2 credit planner. The public \`list_games\` schema can include a completed-match \`summary\` even when the page is requested for scheduled fixtures. The new parser accepts a summary only when its completed-game count and all documented outcome metrics are zero/null; it requires scheduled rows with explicit JSON-null result/home-score/away-score placeholders; rejects alternate outcomes, market fields, unexpected fields, non-scheduled or already-started rows, duplicate IDs/identities, non-numeric seasons, identical teams and pages above the documented 200-row cap. It returns fixture identity/time/team metadata only.
- Latest PR #1270 HEAD: \`49dc718c819d133c17666903460f2ce75b771080\`, base #1269 HEAD \`d9b62d0ded01d003f077ad98e850f6b21c8dfcc2\`. Exact push run [#51665555889](https://github.com/MaksimBlud/football-ai/actions/runs/51665555889) and exact PR-event run [#51665562854](https://github.com/MaksimBlud/football-ai/actions/runs/51665562854) both SUCCESS. Both checked out the exact SHA, passed **79 offline tests**, verified frozen feature-builder/config blob SHAs \`401b3a0893371bfa4a488ec92a4a54af2678c8f7\`, \`06393c494e454149e679b2a0826c194de94ed3f5\`, \`305472ca129459bda69a55a1c1c9501b3aea7b51\`, \`2bf99d6f80552021affff3a16c74019e3e78f633\`, and passed frozen-candidate / no-production-\`.pkl\` guards. PR remains Draft, mergeable, and stacked; no merge.
- This is an offline fail-closed parser contract, not proof that the provider will return a zero summary, not official schedule authentication, and not source-before-quote runtime proof. No provider request, key, download or credit was used.

### Fresh main V2 forward evidence
- Fresh main remains \`84c9f61e0750e73d052a600b201c04a912edb5ae\`; no main write or merge.
- Main Original Forward run [#51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761), 2026-12-24 15:36 UTC, SUCCESS: 71 tests PASS; actual source attestation verified artifact \`17771828272\` from successful source run \`51597173529\`, 10 original pre-prospective source CSVs / 3,800 historical results, source ZIP SHA-256 \`9c762bf47bce04a464f310d5f83451c3bcd54fe0e351062548bfa0be8b0b22ff\`. The forward result was \`forecasts_created=0\`, \`quotes_seen=0\`, \`future_quotes_checked=0\`, \`v2_diagnostic_previews_captured=0\`, \`paid_provider_calls=0\`, \`supabase_writes=0\`. This is a genuine source-archive proof only, not a forecast.
- Main Current-Form Forward run [#51617232512](https://github.com/MaksimBlud/football-ai/actions/runs/51617232512), 2026-12-24 15:42 UTC, SUCCESS: 53 tests PASS; it re-verified the 11-file source archive \`17769705489\`, SHA-256 \`c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605\`, with 160 lagged current-season feature-input identities and 3,960 historical rows. Source age at verification was 10,330 seconds. It saw **0** saved quotes and captured **0** current-form shadow previews; target outcomes were neither read nor scored. The 160-row feature-input gate is not the separate 30-forecast evaluation gate.
- Read-only Supabase aggregate on \`public.odds_snapshots\` at 2026-12-24 20:xx UTC: 3,966 total rows, 3,915 strict pre-kickoff rows across 327 events, 0 future strict pre-kickoff rows, latest strict snapshot \`2026-10-13 14:48:53.042620 UTC\`. All 3,915 strict rows have \`created_at >= snapshot_time_utc\`; this only describes persistence chronology and does not prove source-before-quote. The table has no source-archive SHA / collector-run join, so that proof must come from GitHub source and collector receipts.
- Public-schema inspection still reports RLS disabled on \`public.teams\`, \`public.predictions\`, \`public.match_statistics\`, \`public.league_prediction_ledger\`, and \`public.epl_ai_market_pair_ledger\`. No remediation was applied because this task forbids Supabase writes/DDL; surface this separate security risk to the owner.

### Frozen model and safety
- Frozen candidate remains \`a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6\`; original 19 features, 20×2 weights, \`active_lambda=0\`, \`shadow_lambda=1\`, and all frozen gates unchanged. Feature-input gate remains 160; prospective evaluation gate remains **0/30**. No Brier/LogLoss comparison is admissible.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, mergeable and direct-main at exact HEAD \`2ad94f559a4e43a65379d9857d7c625e6908bf6f\`; exact push #47703292966 and all eight PR checks are successful. HUMAN-MERGE only.
- No StrikerAPI request/key/credit, The Odds API call, Supabase write/DDL, target-outcome read, V2 inference/refit, feature/weight/lambda change, production artifact change, main mutation, PR merge, bet, promotion, schedule change or other-agent setting change occurred in this update.

## 2026-12-24 18:48 UTC — latest exact-head and pre-match audit delta

### Exact-source-head correction and current PR state
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, mergeable, direct-main; HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`. The branch-push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) is attempt 2, updated 2026-12-24T17:08:18Z; it checked out the exact source HEAD and passed 118 offline tests plus the no-production-`.pkl` guard. This supersedes the older 16:24 note that treated the original December 6 attempt as stale. The PR remains HUMAN-MERGE only; no merge was performed.
- [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225) remains open, non-Draft, mergeable, direct-main; HEAD `6df58729a5c0cf5d1773252f87de8a9ff82ca8ee`, base `84c9f61e0750e73d052a600b201c04a912edb5ae`. Its December 24 documentation matrix remains successful; this continuity update is on that PR branch only.
- [PR #1269](https://github.com/MaksimBlud/football-ai/pull/1269) remains Draft and stacked on #1241. Latest PR HEAD `d9b62d0ded01d003f077ad98e850f6b21c8dfcc2`; code/test HEAD `6f4cbf524a97b2d38488bd7267560709234d82fd`. Exact branch-push run [#51658153933](https://github.com/MaksimBlud/football-ai/actions/runs/51658153933) completed SUCCESS on the code/test HEAD with 62 offline tests, exact checkout, four frozen feature-builder/config blob SHAs, and frozen-candidate/production-`.pkl` guards passing. The final HEAD adds only documentation after that tested code/test commit. A pure common source-before-quote window planner was added: for official 2026/27 Matchday 17, the common 96-hour quote window is 2026-12-30 19:45 UTC to 2027-01-02 11:30 UTC (63h45m), and the earliest source-capture time that can still support a quote is 2026-12-29 19:45 UTC. The 2026-12-24 source archive is too old for that future cohort. The helper is planning-only and still reports `source_before_quote_runtime_verified=false` and `source_sha_verified=false`; it does not call StrikerAPI, read odds/outcomes, or replace the original market anchor. The first test run exposed an incorrect 39h45m expectation; it was corrected and the exact code/test rerun passed.
- [PR #1262](https://github.com/MaksimBlud/football-ai/pull/1262) remains open, non-Draft, direct-main and test-only; exact HEAD `f1ce362c8dd73774eb99a39b6329bd45154adbaa`. Its exact push passed 20 tests; its exact-head PR V2 shadow job passed 86 tests. It pins the three existing Atalanta alias collisions (163 raw metadata rows to 160 canonical fixture identities) without changing runtime behavior or the frozen contract.
- [PR #1268](https://github.com/MaksimBlud/football-ai/pull/1268) remains Draft and stacked on #1267 → #1247. Exact HEAD `bd9f0ed0af9e276aba19e9db7d87c4813ab6379a`; exact push and PR checks passed, including 30 private-capture and 74 prequote-validator tests and the production-`.pkl` guard.

### Fresh read-only pre-match Supabase aggregate
- A new aggregate-only SELECT on `public.odds_snapshots` returned 3,966 total rows, 3,915 strictly pre-kickoff rows across 327 events, and 51 rows at or after kickoff. There were **0** rows with `created_at < snapshot_time_utc`. The latest strict pre-match snapshot remains `2026-10-13 14:48:53.042620 UTC`; no new saved pre-match quote is available for V2.
- No price, probability, score, outcome or settlement columns were selected in this audit.

### Current frozen-model and gate state
- Frozen candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; original 19 features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, and failed historical stability remain unchanged.
- The feature-input gate has 160 canonical completed primary fixture identities (minimum 30); this allows only prior-day current-form rows as lagged inputs. The separate prospective target-outcome evaluation gate remains **0/30**. No target outcomes were read or scored, and no Brier/LogLoss comparison is admissible.

No StrikerAPI request, API key use, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, production artifact change, model/feature/weight/lambda change, main mutation, PR merge, bet, promotion, schedule change or other-agent setting change occurred in this update.


## 2026-12-24 11:47 UTC — StrikerAPI correction-history contract and fresh source gate

### Main and original-forward state
- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The main-branch `PROJECT_CONTINUITY.md` blob is still `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and begins with the older 2026-10-18 entry. This update is on the existing documentation PR #1225 branch only; no main write or merge.
- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still calls the saved Supabase quote reader before discovering/verifying source archives. Main `.github/workflows/serie-a-v2-forward-preview.yml` also still exposes Supabase secrets at job scope and has no default-deny V2 live-access flag.
- Root hold PR #1119 remains open, non-Draft, direct-main, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. Its eight PR checks were re-run against that exact HEAD on 2026-12-24 10:59–11:00 UTC and all succeeded (attempt 2 or 3). It scopes Supabase secrets to the live step and defaults live access off, without changing cron. It does not by itself fix the quote-before-archive call order.
- Source-first PR #1240 remains Draft and stacked on #1232 → #1222. Its exact HEAD `bf63fa0729755b184f681f1164771f64108913c8` checks the V2 access preflight, discovers and verifies source archives and collector receipts, and only then calls the lazy Supabase quote reader. Its exact-head push #51496782574 and PR #51496789686 passed. It is not on main.

### Read-only pre-match Supabase check
- Only `public.odds_snapshots` timestamp/identity aggregates were selected; no odds prices, result table, score or settlement fields were queried.
- Current counts: 3,966 rows; 3,915 strict pre-match rows across 327 events; latest snapshot `2026-10-13 14:48:53.042620 UTC`; zero future strict pre-match rows/events.
- Strict rule remains `snapshot_time_utc < created_at < commence_time_utc`. There is no new admissible quote to run original V2 against.

### New official StrikerAPI revision-schema finding
- Official `get_game` costs 5 credits per match, accepts `game_ids` batches up to 10 (still 5 credits per match), and the free plan has 500 credits/month and the latest two seasons. The response includes `game.updated_at`; `team_stats.yellow_cards` is in the formal field list, while `red_cards` appears in the example but not the formal field list. Keep the four original card-derived V2 inputs blocked and on the unchanged frozen medians.
- The current `get_game_revisions` page summarizes score/status changes and documents `player_id` for player stat changes, but the live OpenAPI response schema additionally defines `stat_changes[]` with `scope=team|player`, `game_id`, `team`, `stat`, `old_value`, `new_value`, and `seen_at`. The Data Timing page also says post-match player and team counting-stat changes are logged. This is a useful documented correction channel, but the prose/schema presentation is not fully aligned; do not assume any undocumented filter or completeness guarantee. The revision log began in December 2026, so it cannot establish earlier corrections.
- `get_changes_since` costs 1 credit and exposes a `correction` event/cursor, but its documented event example is not a field-level old/new team-stat record. Treat it as a change trigger, not a substitute for `get_game_revisions.stat_changes` or the original raw response.
- Safe handling implication: preserve each exact raw `get_game` response bytes + SHA-256, provider `updated_at`, and local capture time before the target quote. If a team-stat correction is observed after capture but before a quote, refetch/re-hash before using the changed version or block that source snapshot. No revision endpoint or `get_game` request was made in this cycle; no credits or API key were used.

Official references:
- https://strikerapi.com/docs/get-game
- https://strikerapi.com/docs/get-game-revisions
- https://strikerapi.com/docs/timing-and-rights
- https://strikerapi.com/docs/get-changes-since
- https://mcp.strikerapi.com/openapi.json

### Adapter and scientific status
- StrikerAPI history adapter PR #1249 currently points to HEAD `9add1585eb572f93df3c1e12614ff30447f79ac8`. It validates provider-update ≤ local capture < target quote < target kickoff, source game identity, prior-day cutoff and receipt SHA syntax; raw-byte rehash remains the upstream validator/private-capture client's responsibility. Its CI uses synthetic fixtures only; no real provider response has been captured.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 frozen inputs, original medians/scaler/20×2 weights, `active_lambda=0`, `shadow_lambda=1`. No weight, feature, threshold, production artifact or lambda change.
- The prospective target-outcome gate remains 0/30. No protected target outcomes were read; no Brier/LogLoss comparison or V2-over-market claim is admissible.

No StrikerAPI request, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, production `.pkl` change, model inference/refit, schedule change, main mutation, merge, bet or promotion occurred in this cycle.

---

## 2026-12-24 06:59 UTC — canonical live feature-input gate and free-source timing

### Read-only Supabase metadata audit — 163 raw rows, 160 canonical fixtures

- Query scope: `public.league_finished_results`, `league='SERIE_A'`, `season='2026-2027'`; selected only `match_date,home_team,away_team`. No score, goals, result, settlement or target-outcome fields were selected.
- Raw metadata rows: **163**. After the existing V2-only `Atalanta BC → Atalanta` normalization: **160 unique fixture identities**.
- Exactly three alias collisions were observed: 2026-08-23 Atalanta–Sassuolo; 2026-08-31 Atalanta–Bologna; 2026-09-05 Roma–Atalanta. Each appears once under `Atalanta` and once under `Atalanta BC`.
- Fresh main's `count_unique_completed_primary_events` already canonicalizes before counting. The feature-input gate therefore sees 160, not 163; its minimum remains 30. This is only the feature-input gate. The separate prospective target-outcome gate remains **0/30**.
- Independent public cross-check: StrikerAPI's Serie A page, updated 2026-12-23, lists 160 matches for 2026-27. This corroborates the canonical count but is not a substitute for the Supabase query or a live source request: https://strikerapi.com/serie-a.

### New regression PR #1262 — exact-head CI PASS

- [PR #1262](https://github.com/MaksimBlud/football-ai/pull/1262) is open, non-Draft, direct-main from base `84c9f61e0750e73d052a600b201c04a912edb5ae`, HEAD `f1ce362c8dd73774eb99a39b6329bd45154adbaa`.
- The PR adds one synthetic metadata-only test reproducing the exact three alias collisions and a dedicated exact-head workflow. It does not change the already-correct runtime alias logic.
- Exact-head push [#51531275889](https://github.com/MaksimBlud/football-ai/actions/runs/51531275889): **20 tests PASS**, exact SHA verified, frozen candidate/original feature builder/production artifacts unchanged.
- Exact-head PR [#51531320152](https://github.com/MaksimBlud/football-ai/actions/runs/51531320152): SUCCESS. Full project PR matrix on the same HEAD: Research [#51531320437](https://github.com/MaksimBlud/football-ai/actions/runs/51531320437), Bundesliga [#51531320253](https://github.com/MaksimBlud/football-ai/actions/runs/51531320253), Frozen V2 Shadow [#51531320231](https://github.com/MaksimBlud/football-ai/actions/runs/51531320231), Product [#51531320171](https://github.com/MaksimBlud/football-ai/actions/runs/51531320171), Serie A [#51531320142](https://github.com/MaksimBlud/football-ai/actions/runs/51531320142), Ligue 1 [#51531320136](https://github.com/MaksimBlud/football-ai/actions/runs/51531320136), Eredivisie [#51531320104](https://github.com/MaksimBlud/football-ai/actions/runs/51531320104), plus the dedicated exact-head PR check: **8/8 PASS**.
- HUMAN-MERGE only. No merge performed.

### StrikerAPI documentation recheck — free capture window and card caveat

- Current docs say **500 free credits/month**; `get_game` costs 5 credits per match, accepts up to 10 `game_ids` in one call, and the free plan covers the latest two seasons. `get_line_movement` costs 10 credits per match and is updated hourly for games in the **next four days**. Sources: https://strikerapi.com/docs/get-game and https://strikerapi.com/docs/get-line-movement.
- The official usage-rights page says storage, derived values, research, backtesting and training own models are allowed on the free plan while the account is open; raw dataset/feed/API redistribution is not. Source: https://strikerapi.com/docs/usage-rights.
- Matchday 17's official schedule starts 2027-01-02/03. For Cagliari–Genoa at 2027-01-02 11:30 UTC, the four-day rolling line-movement window begins around **2026-12-29 11:30 UTC**. No request was made and no credits were spent.
- `get_game`'s example includes `team_stats.red_cards`, but its formal response-field list documents `yellow_cards` and does not list `red_cards`; the docs also do not establish second-yellow aggregation semantics for Serie A. Keep all four original card features on frozen median imputation until empirically reconciled. Do not map provider card values into V2 yet.

### Current blockers and safety

- Main Original Forward remains quote-before-archive in `serie_a_v2_forward_capture.py`; #1240 has the source-first correction but remains Draft and stacked on #1232. Root default-deny #1119 remains open and HUMAN-MERGE only.
- Main source-capture workflow is active. Its last scheduled run is #51335358765 (2026-12-23 12:44:32 UTC); no 2026-12-24 run was visible as of 06:49 UTC. Treat this as an unobserved/delayed scheduled run, not proof the workflow is disabled. Do not manually trigger the quarantined public Football-Data capture.
- Fresh odds metadata remains 3,915 strict pre-match snapshots across 327 events, zero upcoming strict pre-match snapshots; Serie A 620 across 63 events, latest 2026-10-13 14:48:53 UTC.
- Supabase's current critical security advisory still reports RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`. No DDL or policy changes were made; enabling RLS without designed policies may break clients.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`; historical stability FAILED; prospective evaluation remains 0/30. No model superiority claim.

No provider request, key use, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, schedule change, main change, production `.pkl` change, model/feature/lambda change, merge, bet or promotion occurred in this cycle.

---

## 2026-12-24 — Original Forward reader-order recheck

- Fresh `main` is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes(...)` at line 278 **before** `discover_archives(...)` at line 279. The separate workflow source-attestation step does not fix this ordering inside the reader.
- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240) now has exact HEAD `bf63fa0729755b184f681f1164771f64108913c8`. Its reader calls the V2 access preflight, discovers and verifies source archives and quote-capture runs, and only then invokes the lazy saved-quote reader. Exact-head Push [#51496782574](https://github.com/MaksimBlud/football-ai/actions/runs/51496782574) and PR [#51496789686](https://github.com/MaksimBlud/football-ai/actions/runs/51496789686) both completed SUCCESS. #1240 remains Draft and stacked on #1232; the source-first chain is not on main.
- Main Original Forward run [#51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116), 2026-12-23 15:41 UTC, passed 71 tests but reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, and `forecasts_created=0`. A successful empty run is not proof that main's reader order is safe.
- Root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, direct-to-main, mergeable, and non-Draft. Its exact-head push and eight PR checks are successful on the last recorded run; its patch changes no cron definition (only adds a regression assertion that the existing schedule remains unchanged). It keeps live access and source-artifact uploads disabled by default without changing schedules. HUMAN-MERGE only.

## 2026-12-24 — Scheduled quote null-placeholder compatibility (PR #1261)

### New fail-closed bug found in the private StrikerAPI quote receipt
- The official StrikerAPI OpenAPI examples for `list_games` and `get_schedule` represent an upcoming fixture with `status="scheduled"`, `result=null`, `home.score=null`, and `away.score=null` ([OpenAPI](https://mcp.strikerapi.com/openapi.json); [get_line_movement docs](https://strikerapi.com/docs/get-line-movement)).
- The original #1252 quote-receipt guard rejected every outcome-shaped key merely because the key existed, regardless of whether its value was JSON null. Its synthetic fixture omitted all three documented placeholders, so it did not cover this provider response shape. A real scheduled response carrying the documented nulls would have been rejected before a quote receipt could be formed.
- New Draft child PR [#1261](https://github.com/MaksimBlud/football-ai/pull/1261), exact HEAD `59ba7b4b2e4d80e25ada23a1370e3249fbb87843`, permits only these exact paths when null and only after confirming `game.status == "scheduled"`: `response.data.game.result`, `response.data.game.home.score`, and `response.data.game.away.score`. Any non-null outcome, any `outcome` object, alternate score key, or outcome-shaped field in bookmaker movement remains rejected even when null.
- The synthetic response fixture now includes the provider's scheduled null placeholders. New positive and negative tests cover the allowed exact paths and all other outcome-shaped fields.
- The dedicated workflow now checks out and asserts `github.event.pull_request.head.sha` for PR events (rather than the synthetic merge SHA), triggers on the child branch, and compares the no-`.pkl` guard against the actual PR base.

### Exact-head CI evidence
- Push run [#51504398798](https://github.com/MaksimBlud/football-ai/actions/runs/51504398798): exact HEAD verified; 22 private-capture tests and 26 quote-receipt tests passed; no production `.pkl` changes.
- PR run [#51504406105](https://github.com/MaksimBlud/football-ai/actions/runs/51504406105): same exact HEAD, same 22 + 26 tests passed, no production `.pkl` changes.
- #1261 remains Draft, open, stacked on #1252, and HUMAN-MERGE only. It is not merged and does not make any quote receipt evaluation-eligible.

### Safety and scope
- Offline synthetic tests only. No StrikerAPI request, API key use, credit spend, target-outcome read, The Odds API call, Supabase write/DDL, cron/schedule change, model inference, production artifact change, or merge.
- The original candidate SHA, 19 features, frozen medians, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, and the 30-event evaluation gate are unchanged.
- The correction is a transport-schema compatibility fix only. It does not relax the target-outcome embargo or establish real provider compatibility; a real request remains blocked pending separately authorized account/key and owner-only private storage.

## 2026-12-24 — Original V2 provenance hardening and official schedule SHA

### Fresh main and frozen candidate
- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main is still the older 2026-10-18 version (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`). This documentation branch is still based on that exact main and changes only this file.
- Original frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 3,799 training rows through 2026-06-30, ordered 19-feature contract, 20x2 weights, `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED.
- Prospective evaluation gate remains **0/30**. No Brier/LogLoss comparison or V2-over-market claim is admissible.

### Root safety hold — PR #1119
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, direct-main based, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; no merge was performed.
- Re-read the exact PR-head versions of the Original Forward, Current-Form Source Capture, Current-Form Forward, and Free Real-Quote Diagnostic workflows. Each sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`; live source/quote steps and artifact uploads are conditional on the explicit true flag. Supabase secrets are step-scoped rather than job-wide. Existing schedules are preserved.
- Recorded CI remains 8/8 PR-event checks plus the separate push regression from 2026-12-06; no fresh root-hold CI rerun was obtained in this cycle. HUMAN-MERGE only. The hold should be merged before any further use of the current main live workflows.

### Exact-head provenance work
- [PR #1255](https://github.com/MaksimBlud/football-ai/pull/1255), HEAD `e31a475417e8a2cdb61ac8fdbbf0200ef99dc7ab`: exact-head push #51448017369 and exact-head PR #51448041311 both PASS; 28 quote-receipt regressions and the no-production-`.pkl` guard passed.
- [PR #1256](https://github.com/MaksimBlud/football-ai/pull/1256), HEAD `eeaf928a401dfe9abd3c7718a88ee66fcacf93db`: exact-head push #51482727338 and exact-head PR #51482735449 PASS; 18 tests. The PR workflow was hardened to explicitly checkout and verify `github.event.pull_request.head.sha`, rather than rely on GitHub's synthetic merge ref.
- [PR #1257](https://github.com/MaksimBlud/football-ai/pull/1257), HEAD `eea3176a28cf7800b140704f03ce228dd04fd0b3`: exact-head push #51482731020 and exact-head PR #51482737498 PASS; 33 tests. If `minutes_before_scheduled_start` is present it must be finite and strictly positive; `is_pregame` cannot replace the strict captured-at-before-kickoff check. Absence of the optional minutes field is recorded, not silently treated as provider attestation.
- [PR #1258](https://github.com/MaksimBlud/football-ai/pull/1258), HEAD `5daff1a21e623c82c36e85e2ea789a00d3650ef9`: exact-head push #51483247936 and exact-head PR #51483250246 PASS; 6 parser regressions. The code pins the exact official PDF SHA-256 to `6d0fbd6722cad9e6f71da74818a4215ec5f2628c934a173fd8f2d1bbdd7a3fd7` and fails closed on any changed bytes. The first attempt failed only because the test runner lacked `PYTHONPATH=research`; the workflow was corrected, pypdf pinned to 7.4.2, and both exact-head checks on the final SHA-pinned revision now pass.
- These are code/contract and offline synthetic tests. They do not prove a real StrikerAPI request, live quote, V2 forecast, or predictive performance.

### Official Serie A schedule receipt
- PR #1258 downloads the official Lega Serie A match-program PDF to ephemeral runner storage, hashes exact bytes, parses only page 10's next-round fixture table, and does not upload the PDF or any artifact.
- Exact PDF SHA-256 from successful CI and the code-level preregistered pin: `6d0fbd6722cad9e6f71da74818a4215ec5f2628c934a173fd8f2d1bbdd7a3fd7`. A different PDF revision is rejected until separately reviewed.
- The PDF is printed 2026-12-16 16:01:50 Europe/Rome. Matchday 17 contains ten fixtures on 2027-01-02/03. Cagliari–Genoa is 2027-01-02 12:30 Europe/Rome = 11:30 UTC. This resolves the apparent one-hour difference from the official web listing, which presents UTC.
- The receipt deliberately keeps `server_time_attested=false`, `schedule_receipt_eligible_for_quote=false`, and `target_outcomes_read=false`. The printed PDF timestamp is a publisher assertion; schedule SHA still needs to be bound into the private source-bundle manifest and GitHub server-time witness before it can support a quote.
- Public source: [official Lega Serie A match-program PDF](https://images.legaseriea.it/image/private/fl_attachment/prd/wftn5ctagrv8erbwglgv.pdf). The parser does not extract previous-round result/stat pages.

### Provider schema research — cards remain untrusted for V2
- Current StrikerAPI docs show `get_game.team_stats.yellow_cards` and `red_cards`; `get_events` documents card events, and `get_lineups` documents player-level card totals.
- This is schema evidence only. No live API request was made, and provider second-yellow/red-card aggregation has not been empirically reconciled with the frozen V2 `HY/AY/HR/AR` semantics. PR #1249 therefore continues to ignore those fields and the four original card features remain median-imputed; do not silently substitute provider values.

### Current runtime and data limits
- Main Original Forward [run #51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116): 71 tests PASS, zero quotes admitted, zero forecasts created.
- Main Current-Form Forward [run #51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394): 53 tests PASS, zero quotes and zero shadow forecasts; target outcomes were not read or scored.
- Current-Form Source Capture [run #51335358765](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765) reports 160 prior-day feature-input rows and uploaded public artifact #17662213856 (ZIP SHA-256 `c6ab92782bd53125160f7538491ade2382a75c2cb02f2091ba6b8e28b0ffb029`). Artifact bytes were not opened. The public raw-source artifact path remains blocked by privacy/rights concerns; do not repeat this capture. PR #1191's filtered private-capture design and PR #1119's root hold remain the required safety path.
- Fresh read-only Supabase SELECT on 2026-12-24: 3,915 strict pre-match rows across 327 events, zero non-pre-match rows in that scope, and zero upcoming pre-match rows/events. First strict snapshot 2026-08-15 12:23:35 UTC; latest 2026-10-13 14:48:53 UTC. The separate upcoming query returned zero rows and null next kickoff. No odds prices, score/result fields, or settlement were selected.

No StrikerAPI request, API key use, credit spend, The Odds API call, Supabase write/DDL, main change, production `.pkl` change, model weight/feature/lambda change, promotion, schedule change, or target-outcome evaluation occurred in this cycle. All open PRs remain subject to HUMAN-MERGE.


## 2026-12-23 — Additional V2 source-budget and strict JSON hardening

### PR #1241 — combined free source + 30 quote-receipt budget

[PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) remains Draft and is based directly on fresh main `84c9f61e0750e73d052a600b201c04a912edb5ae`. Current exact HEAD: `3a2a45cb1147c3015200ca57f4c1fd651e72f60e`.

- The offline planner now budgets both the 115-match synthetic historical detail window (581 source credits) and 30 target quote receipts (300 credits at 10 per `get_line_movement` call).
- Combined total: **881 credits over two 500-credit free periods**.
- Period 1: 98 details + metadata = 496 credits.
- Period 2: 17 details = 85 credits, then 30 quote calls = 300 credits; total 385, leaving 115 credits.
- Quote calls are scheduled only after all source batches complete. The helper validates source-month totals, metadata/catalog completeness, and month-by-month capacity.
- The source batch counter uses the planner's actual `monthly_batches[].match_count` field; regression asserts [98, 17].
- StrikerAPI quote receipts are chronology evidence only, not the market anchor. Original `active_lambda=0` remains the project-saved/de-vigged market; `shadow_lambda=1` remains research-only. The prospective evaluation gate stays closed.
- Exact-head push run [51438767869](https://github.com/MaksimBlud/football-ai/actions/runs/51438767869): **43 tests PASS**, frozen feature-builder Git blobs verified, candidate JSON and production `.pkl` unchanged.
- Exact-head PR validation: 7/7 workflows PASS on the same SHA. PR remains Draft; no provider calls or credits were used.

### PR #1254 — strict JSON for source-before-quote validation

[PR #1254](https://github.com/MaksimBlud/football-ai/pull/1254) is a Draft child of [PR #1253](https://github.com/MaksimBlud/football-ai/pull/1253), with current exact HEAD `ce7f7c8766aa34eed9b5194c5b97855f64c0aa72` and parent `39d5a5b1c3b25272081c99a6d99d9a938f35b771`.

The source validator previously used default `json.loads` for raw single-match responses, grouped `data.games[]` responses and the exact POST request body. Default parsing silently accepts duplicate object keys and non-standard `NaN`/`Infinity` constants. The new strict parser rejects duplicate keys at every nesting level, non-standard constants and overflowing non-finite floats, while retaining the original transport SHA checks and source-before-quote identity/time validation.

Four exact-head push workflows passed on the same HEAD:

- [Prequote validator](https://github.com/MaksimBlud/football-ai/actions/runs/51439166993): 78 tests PASS.
- [Private source capture client](https://github.com/MaksimBlud/football-ai/actions/runs/51439166971): 33 tests PASS.
- [Target quote receipt](https://github.com/MaksimBlud/football-ai/actions/runs/51439166982): 25 tests PASS.
- [Private target quote capture](https://github.com/MaksimBlud/football-ai/actions/runs/51439167000): 33 private-capture + 26 quote-receipt + 25 target-capture tests PASS.

All four exact-head workflows reported no production `.pkl` changes. This is offline synthetic regression evidence only; no real StrikerAPI request or credit spend occurred. The PR is Draft and depends on #1253; do not merge it independently.

### Grouped source capture status — corrected

The grouped `get_game(game_ids=[...])` validator is **already implemented**, not missing. PR #1242 validates 1–10 requested IDs, the grouped `data.games[]` envelope, `game_count`, `not_found`, exact ID-set equality, duplicate/unexpected/missing IDs, per-match identity and time checks, the parent transport SHA, and canonical per-item digests. PR #1244 adds the private batch capture client. Both remain Draft/unmerged. The validator's exact-head suite passed 71 tests; the private client exact-head push passed 24 tests; the later #1253 stack passed 33 source-capture and 83 target-quote tests. These are code proofs, not a live API test.

### Provider revision-history qualification

Current StrikerAPI [data timing and rights documentation](https://strikerapi.com/docs/timing-and-rights) says it records post-match changes to final score/status and player/team counting stats. The [get_game_revisions endpoint documentation](https://strikerapi.com/docs/get-game-revisions) shows `game_id` and `player_id` filters, generic `revisions[]` fields and a log that began in December 2026; `revised_at` is when StrikerAPI saw the change, not when the league made it. No explicit team filter or team-stat example is shown. Treat this as a limited correction audit, not a complete point-in-time version store. The raw source response must still be captured, hashed and saved before the target quote.

### Safety and evaluation state

No StrikerAPI account/key was used, no request/download/credit was made, and no raw data was uploaded. No Supabase writes/DDL, main changes, PR merges, production `.pkl` edits, model refit, auto-promotion, bets, or target-outcome reads occurred. Football-Data-derived current-form archives remain quarantined pending rights clearance; PR #1119 remains the default-deny HUMAN-MERGE priority. Prospective evaluation remains **0/30**; no Brier/LogLoss superiority claim is permitted.

## 2026-12-23 12:46 UTC — Run 11 follow-up: latest main V2 runtime and current provider schema

### Fresh main V2 runtime (2026-12-23)

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; both runs below checked out that exact main SHA.
- [Current-Form Source Capture #51335358765](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765), scheduled 2026-12-23 12:44:32 UTC, completed successfully at 12:45:23 UTC. Python 3.12.16; source-specific suite **19 passed**. Runtime report: unchanged candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 160 completed primary events; 160 current-season prior-day rows; 10 frozen old-season CSVs; 11 source files total; internal row-count gate passed at capture time; later rights audit quarantined this Football-Data-derived source, so it is NOT an admissible V2 feature-input source and does NOT count toward the feature-input gate; 0 paid-provider calls; 0 Supabase writes; target outcomes not scored. Artifact **17662213856**, 445,431 bytes, ZIP SHA-256 `c6ab92782bd53125160f7538491ade2382a75c2cb02f2091ba6b8e28b0ffb029`.
- [Current-Form Forward-Only Preview #51335530149](https://github.com/MaksimBlud/football-ai/actions/runs/51335530149), workflow_run event, completed successfully at 12:46:12 UTC. **53 tests passed**. It verified source parent run #51335358765 and artifact 17662213856, including exact artifact SHA, parent main SHA, parent completion before verification, and source age 46 seconds. Runtime report: 3,960 historical rows; 160 current-season rows; `quotes_seen=0`; `v2_current_form_shadow_captured=0`; `target_outcomes_read=false`; `target_outcomes_scored=false`; 0 paid calls and 0 production/Supabase writes. Artifact **17663701887**, 446,626 bytes, ZIP SHA-256 `f5bd47cee613fd66d6e86b848c08ed1bb482c7af56a5247f87c23039d2a3f8f3`.
- Both are infrastructure/source-attestation successes, **not forecasts**. No eligible quote existed, so no shadow probability was produced.

### Safety finding: current main still executes the disallowed full-source capture

Fresh main blob for `serie_a_v2_current_form_source_capture.py` remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. `validate_current_season_csv` calls `pd.read_csv(BytesIO(raw))` on the complete response before filtering; `capture_source_archive` then writes the complete raw response with `current_path.write_bytes(raw)` and parses it again for total row count. The 12:45 UTC run therefore created another public GitHub artifact from this source. This does not satisfy private-source archival or the source policy. Do not treat the artifact as an authorized private source archive, and do not repeat this capture.

[PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the direct-main default-deny root: exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, **8/8 exact-head CI workflows SUCCESS**, open and mergeable, not merged. Its diff gates live source/quote/inference and artifact uploads while preserving existing schedule definitions. HUMAN-MERGE only.

### Fresh Supabase SELECT-only refresh

Only fixture identity/source-clock metadata and strict pre-match odds metadata were selected. No score, result, settlement, target-outcome or odds-price fields were selected.

- `public.league_finished_results`, Serie A 2026-2027: **163 rows / 163 distinct (date, home, away) identities**, 2026-08-22 through 2026-12-20; `source` missing/blank on **152/163**; `source_updated_at_utc` missing on **163/163**; latest `persisted_at_utc` 2026-12-22 06:31:35.723 UTC. Persistence time is not source-first proof.
- `public.odds_snapshots`, strict predicate `snapshot_time_utc < commence_time_utc`: **3,915** snapshots / **327** distinct events; latest qualifying snapshot 2026-10-13 14:48:53.042 UTC. No newer pre-match quote appeared in this refresh.
- The 163 identity count still differs from the source workflow's 160 prior-day rows. Do not inspect protected score/result columns to reconcile it; use only identity/date/alias/source-manifest SHA.

### StrikerAPI public schema correction (no API call)

Fresh official docs were read on 2026-12-23:

- [get_game](https://strikerapi.com/docs/get-game) says 5 credits per held match, up to 10 `game_ids` per request, and latest two seasons on the free plan (500 monthly credits). The example exposes `game.updated_at` and team goals/corners; it is not documented as the source's original first-observed timestamp.
- [Data timing and rights](https://strikerapi.com/docs/timing-and-rights) says match stats/events refresh hourly and daily, records can be overwritten, and a pre-kickoff odds cutoff must use `minutes_before_scheduled_start > 0` when a strict scheduled-time cutoff is required.
- The current official [OpenAPI schema](https://mcp.strikerapi.com/openapi.json), operation `get_game_revisions`, includes `stat_changes[]` with `scope=player|team`, old/new values and `seen_at`. The operation text documents `player_id` for player changes but no team filter or team-scope retrieval example. Therefore team-stat revision schema exists, but team retrieval and actual response remain unverified. This supersedes the older blanket statement that no team-stat revision schema exists; it does not establish full historical revision coverage or original league correction time.
- No key, live API request, raw response, credit spend or provider data was used. #1242/#1244/#1245/#1247/#1248/#1249 remain offline-only; the actual grouped response envelope and real per-fixture completeness are still unverified. Card semantics remain unverified, so HY/AY/HR/AR must remain missing and, if explicitly opted in, use only the unchanged frozen medians.

### Exact-head PR state and frozen invariants

- #1225 continuity branch before this update: HEAD `495797c10e866791b2270557a71a06e46a4769f0`; **7/7** exact-head PR workflows SUCCESS. Its PR body still references older HEAD `c145f3a0...`; refresh the PR description after this documentation commit and its new exact-head CI.
- #1222 exact HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012`: its dedicated exact-head Frozen V2 workflow SUCCESS. It remains stacked on #1221/#1220/#1218.
- #1248 exact HEAD `6d46a1845c4a91c9297690afefcb8b8e8d588c98`: 7/7 exact-head workflows SUCCESS. #1249 exact HEAD `0fca99624d7e7b820e24138f67dd4ba666fb197a`: 7/7 exact-head workflows SUCCESS. Both are Draft and offline-only; no real StrikerAPI response has been captured.
- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate FAILED, prospective evaluation gate 0/30. No Brier/LogLoss or superiority claim.
- No main update, merge, production `.pkl` change, candidate/weight/feature change, Supabase write/DDL, paid quote request, protected outcome read, schedule change or other-agent change was performed.

## 2026-12-23 11:54 UTC — Run 11 follow-up: fresh main, pre-match Supabase, current V2 PRs

### Exact repository and frozen candidate identity

- Default branch `main` is still at `84c9f61e0750e73d052a600b201c04a912edb5ae` (latest commit returned by the repository commit search; commit message: revert accidental V2 test-file addition from research automation).
- The main-branch `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its latest dated entry remains 2026-10-18. This follow-up is on the documentation PR branch only.
- Main candidate file blob SHA: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Embedded original candidate artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Original contract remains 19 features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, and `stability_gate_passed=false`. No candidate, weight, feature, median, scaler, or production `.pkl` change.

### Fresh Supabase SELECT-only checks (2026-12-23 11:54 UTC)

Only pre-kickoff quote metadata and fixture identity/provenance metadata were selected. No score, result, settlement, target-outcome, or prediction fields were selected.

Strict odds predicate: `snapshot_time_utc < commence_time_utc`.

| League | Strict pre-match snapshots | Distinct events | Latest snapshot UTC | Upcoming events with a saved quote |
|---|---:|---:|---|---:|
| Bundesliga | 394 | 35 | 2026-09-11 15:49:52 | 0 |
| EPL | 1,135 | 70 | 2026-10-09 15:25:57 | 0 |
| Eredivisie | 410 | 39 | 2026-09-11 15:50:20 | 0 |
| La Liga | 798 | 52 | 2026-09-11 15:45:28 | 0 |
| Ligue 1 | 387 | 35 | 2026-09-11 15:49:24 | 0 |
| Primeira Liga | 9 | 9 | 2026-09-11 16:06:24 | 0 |
| RPL | 153 | 15 | 2026-09-05 15:07:55 | 0 |
| Serie A | 620 | 63 | 2026-10-13 14:48:53 | 0 |
| Turkey Super Lig | 9 | 9 | 2026-09-11 16:06:26 | 0 |
| **Total** | **3,915** | **327** | — | **0** |

For `public.league_finished_results`, Serie A 2026-2027, the query selected only fixture identity and source-clock metadata: 163 rows / 163 distinct (date, home, away) identities; date span 2026-08-22 through 2026-12-20; `source` missing/blank on 152/163; `source_updated_at_utc` missing on 163/163; latest `persisted_at_utc` 2026-12-22 06:31:35.723 UTC. A persistence default is not source-first evidence.

This creates an unresolved three-identity difference versus the main Current-Form Source Capture report (160 current-season prior-day rows). Do not inspect score/result columns to reconcile it. Reconcile only exact fixture identities, date cutoffs, aliases and source-manifest SHA.

### Latest actual main V2 runtime logs

- [Current-Form Source Capture #51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925), completed 2026-12-22 13:00:37 UTC: SUCCESS; 19 tests; 10 frozen old-season CSVs plus 160 current-season prior-day rows (3,960 historical rows total); feature-input gate 160; artifact `17549401069`, ZIP SHA-256 `0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221`. The current-season URL is Football-Data; this public GitHub Actions artifact is not private.
- [Original Forward-Only #51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878), completed 2026-12-22 15:46:40 UTC: SUCCESS; 71 tests; real source ZIP SHA and parent run verified; 10 old-season files / 3,800 historical matches; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. It emitted a source-only report, not a forecast.
- [Current-Form Forward-Only #51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269), completed 2026-12-22 15:53:38 UTC: SUCCESS; 53 tests; source artifact `17549401069` and parent run/SHA verified; 160 current-season rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, evaluation gate closed.

These are workflow successes, not live forecasts or evidence of V2 beating the market.

### Main-branch safety blockers confirmed from code

1. Main `serie_a_v2_current_form_source_capture.py` still calls `pd.read_csv(BytesIO(raw))` on the entire current-season Football-Data response before filtering, writes the full raw response to the archive, and parses the full response again for row count. The current workflow still has its daily 05:50 UTC schedule. The official [Football-Data fair-use policy](https://football-data.co.uk/contact.php) excludes AI data-training projects using automated bots/scrapers and says to assume no permission when no permission is granted. Do not run this automated source capture or treat its public artifact as a private source archive.
2. [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, has 8/8 exact-head CI success. It default-denies live V2 access and gates live source/quote/inference and artifact-upload steps. Its diff does not change any cron expression. It is direct-main and should be the first HUMAN-MERGE review; no merge was performed.
3. Main `serie_a_v2_forward_capture.py` still reads saved quotes before discovering/validating source archives (quote-reader call precedes archive discovery). [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188) contains the source-before-quote reader fix but remains stacked on #1186 and its rights-preflight parents. Do not call main source-before-quote complete until the full stack is reviewed and merged in order.
4. [PR #1222](https://github.com/MaksimBlud/football-ai/pull/1222) contains the current-form date-prefix/source-response integrity fix, but is stacked on #1221/#1220/#1218. Its current exact HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012` has a successful frozen V2 workflow run; it is not a direct-main merge candidate.

### StrikerAPI documentation and private-capture boundary

- Official [get_game docs](https://strikerapi.com/docs/get-game) state 5 credits per held match, up to 10 `game_ids` in one request, and latest two seasons on the free plan. The documented single-match example includes `game.updated_at` and team stats including goals/corners. Free allowance is 500 credits/month.
- Official [data timing](https://strikerapi.com/docs/timing-and-rights) says match stats/events refresh hourly, usually 1–2 hours after full time and once daily at 10:00 UTC; matches are refetched for about 1.5 days and records are overwritten. There is no revision history for stats; the December 2026 revision log is limited to final score/status changes.
- Official [usage rights](https://strikerapi.com/docs/usage-rights) allow storage, derived values, research, backtesting and training the user's own models while the account is open, but prohibit redistribution of raw data/odds as a bulk dataset/feed/API.
- No API key, owner-authorized live request, raw response, or credits were available/used. The documented batch limit is clear, but the actual grouped response envelope has not been validated with a real response. Offline #1242 fixtures assume `data.games[]`; keep this as an explicit integration blocker.
- The private chain remains offline: #1242 exact HEAD `039554fc89b6901b7f91f4889df3592375b164ff` has 7/7 CI; #1244 exact HEAD `3b78b947217f76c25928c44d423efd9789c83f61` has its dedicated push workflow SUCCESS (24 tests); #1245 exact HEAD `d8fe9187351b81f83f6b6c20e995452b4ed6a609` has both dedicated push and PR workflows SUCCESS (29 tests on the push run). No live provider response was captured.
- #1247 exact HEAD `e1aa8b2e9ac0c773a9ff047208aa00335973939c` has its private-capture contract workflow SUCCESS; #1248 exact HEAD `6d46a1845c4a91c9297690afefcb8b8e8d588c98` has 7/7 CI and adds only an explicit opt-in that discards unverified card fields and leaves the original four card features to the unchanged frozen median imputer; strict default remains. #1249 exact HEAD `0fca99624d7e7b820e24138f67dd4ba666fb197a` has 7/7 CI and is a pure adapter for validated goals/corners; it depends on #1248 for manifest integration. All remain Draft; no merge.
- [PR #1149](https://github.com/MaksimBlud/football-ai/pull/1149) has moved since the prior continuity snapshot: current HEAD `11c7531f1235e6dae7f1862c75e9aa216df3f5aa`, with 3/3 current-head audit workflows SUCCESS. Its project-level authorization remains HOLD; provider terms alone do not authorize a live capture or frozen inference.

### Scientific status and next actions

- The 160-event feature-input count is not the prospective evaluation gate. Eligible prospective V2 forecasts remain 0/30; no target outcomes were read, and no independent Brier/LogLoss comparison exists.
- Keep the original candidate, 19-feature order, weights, medians, `active_lambda=0`, `shadow_lambda=1`, NO_BET and all frozen gates unchanged.
- HUMAN-MERGE: review #1119 first; then resolve source-rights and source-before-quote parent chains in dependency order. Keep Football-Data automated capture disabled until rights are cleared. Do not call StrikerAPI until an owner-authorized key and credit budget exist. Do not read protected target outcomes until the preregistered 30-primary-completed-event evaluation gate is satisfied.
- No main update, merge, Supabase write/DDL, paid Odds API request, StrikerAPI request, production `.pkl` change, model refit, threshold tuning or schedule change occurred in this follow-up.

---

## 2026-12-23 — Original MARKET_ANCHOR_1X2_V2 run11 audit: exact source, quote and private-capture evidence

### Main and frozen candidate identity

- Audited default branch `main` at exact commit `84c9f61e0750e73d052a600b201c04a912edb5ae` (current main head at this audit).
- The main-branch copy of this file still has its latest dated entry at 2026-10-18. This PR branch carries the newer continuity refresh; it is not merged.
- Candidate file Git blob SHA on main: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Candidate's embedded `artifact_sha256` remains the original `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; do not confuse the Git blob SHA with the model-artifact digest.
- Original contract unchanged: 19 features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, no automatic promotion.

### Latest verified main-branch V2 runtime

All runs below used main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`. They did not read or score any prospective forecast target outcomes. The source-capture run did read only already-completed 2026/27 matches that passed the separate 30-fixture feature-input gate, as lagged feature sources.

- [Current-Form Source Capture run 51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925), completed 2026-12-22 13:00:37 UTC: SUCCESS; 19 tests; 10 frozen old-season CSVs plus current-season prior-day source (11 files total, 3,960 historical match rows including 160 current-season prior-day rows). The feature-input gate saw 160 unique completed primary fixtures and passed. `target_outcomes_scored=false`, `paid_provider_calls=0`, `supabase_writes=0`.
- The source workflow uploaded artifact ID `17549401069`, 445,433 bytes, digest `sha256:0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221`, expiry 2027-03-22 12:59:37 UTC. The repository is public; this artifact must not be treated as private. It was not downloaded or opened in this audit.
- [Original Forward-Only run 51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878), completed 2026-12-22 15:46:40 UTC: SUCCESS; 71 tests; verified 10 historical source CSVs / 3,800 historical results; `forecasts_created=0`, `quotes_seen=0`, `future_quotes_checked=0`, `paid_provider_calls=0`. It emitted a source-archive-only report, not a prediction.
- [Current-Form Forward-Only run 51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269), completed 2026-12-22 15:53:38 UTC: SUCCESS; 53 tests; verified source artifact `17549401069` and exact parent run/SHA. Current-season history rows = 160; historical rows = 3,960; source age at verification = 10,381 seconds. `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `target_outcome_evaluation_gate_open=false`, and no Supabase/production writes.
- These runs do not establish a valid prospective V2 prediction or any model-vs-market performance.

### Read-only Supabase pre-match odds check

A SELECT-only aggregate on `public.odds_snapshots` filtered strictly by `snapshot_time_utc < commence_time_utc`. Serie A returned 620 pre-match snapshots across 63 events; latest snapshot was 2026-10-13 14:48:53.042620 UTC; future pre-match snapshots/events = 0. No result, score, settlement or prediction tables were queried. There are no new saved Serie A pre-match quotes for the current prospective source window.

### StrikerAPI official documentation re-check — no API request

- [Official get_game documentation](https://strikerapi.com/docs/get-game) now explicitly documents `game_ids` batches up to 10 matches, grouped by match; each held match costs 5 credits, and REST wraps the response in `data`. Free tier is 500 credits/month with the latest two seasons. This is documentation evidence only; no key, API call or credit spend occurred.
- [Usage rights](https://strikerapi.com/docs/usage-rights) explicitly allow storage, derived values, research, backtesting and training your own models on every plan while the account is open; the same page also permits derived commercial apps and showing individual data points/odds to the app's own users. It prohibits passing the provider data on as a dataset/feed/file/API and prohibits raw or bulk odds exports. The provider says data is best-effort, can be late/incomplete/changed, and does not provide a revision history.
- [Football-Data's current fair-use policy](https://football-data.co.uk/contact.php) limits free use to private personal betting or academic research, manual downloads or light automation at most twice weekly, and explicitly excludes AI data-training projects using automated bots/scrapers; it says to assume no permission if such a request receives no response. This project has an AI model and daily scheduled workflows, so the free Football-Data source is not rights-cleared for further automated capture/training. Preserve the default-deny hold; do not use those automated workflows as a data source until rights are resolved.
- The get_game example contains `red_cards`, but its formal response-field list currently enumerates `yellow_cards` and does not formally enumerate `red_cards`; `get_events` documents `type` as a string without a card-type enumeration. Second-yellow semantics are not documented. Keep all four original card features blocked: `diff_yellow_5`, `diff_yellow_10`, `diff_red_5`, `diff_red_10`.
- The exact batch container shape still has not been proven with a real response. The offline fixtures in #1242/#1244 assume `data.games[]`; do not claim live schema compatibility until an owner-authorized, credit-budgeted request is separately approved.
- The existing [source-rights candidate #1149](https://github.com/MaksimBlud/football-ai/pull/1149), exact HEAD `51a8dbf2f39aacc462f05738b99c7d6950c7379b`, correctly separates provider terms from project authorization: its license flags allow storage/research/model training, while `project_model_training_allowed=false`, `source_capture_allowed=false` and `frozen_inference_allowed=false` remain explicit project HOLDs. Keep that distinction; the user's frozen-model constraint means no retraining or weight changes in this task.
- Current free StrikerAPI allowance is 500 non-rolling credits/month. `get_game` costs 5 credits per held match (up to 10 IDs in a batch); `get_events` costs 10 credits per match and documents only a single `game_id` parameter. A 115-match feature window therefore costs 575 credits for `get_game` alone, or 1,725 credits if a separate `get_events` call is required for every match's card-event detail. No request or credit spend was made.

### Private capture chain and exact-head CI

- [PR #1244](https://github.com/MaksimBlud/football-ai/pull/1244), exact HEAD `3b78b947217f76c25928c44d423efd9789c83f61`, remains Draft and stacked on #1242. Dedicated push run [51251415340](https://github.com/MaksimBlud/football-ai/actions/runs/51251415340) SUCCESS, 24 offline fake-session tests. It has no CLI, schedule, secrets, artifact upload or live API request.
- Review found the verifier in #1244 used unbounded `Path.read_bytes()` and followed symlink members while checking a local bundle. [PR #1245](https://github.com/MaksimBlud/football-ai/pull/1245) adds bounded reads (128 KiB manifest, 8 KiB request, 4 MB raw response, 4 MB sanitized projection), no-follow regular-file checks, private-mode checks, exact four-file inventory and before/after file identity validation.
- #1245 exact HEAD `d8fe9187351b81f83f6b6c20e995452b4ed6a609`, Draft and stacked on #1244. Dedicated push run [51261032414](https://github.com/MaksimBlud/football-ai/actions/runs/51261032414) SUCCESS, 29/29 tests, exact checkout SHA and no production `.pkl` changes. Its PR-triggered run [51261038971](https://github.com/MaksimBlud/football-ai/actions/runs/51261038971) also completed SUCCESS on the same head. Neither PR has been merged; no real StrikerAPI request occurred.

### Original forward source-before-quote status — main still needs the stacked fix

- Main `serie_a_v2_forward_capture.py` blob SHA `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes(...)` at line 278 before `discover_archives(...)` at line 279. The main workflow `serie-a-v2-forward-preview.yml` (blob SHA `48ce3b0d8e31c4cf293b94500e9c320047311467`) has an earlier separate source-attestation step, but that does not change the order inside the forward reader. Main is therefore not yet source-before-quote at the reader boundary.
- [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188), exact HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`, implements lazy quote reading after source ZIP and parent verification. It remains Draft, stacked on #1186; its exact-head frozen V2 workflow run [49633246777](https://github.com/MaksimBlud/football-ai/actions/runs/49633246777) passed.
- [PR #1232](https://github.com/MaksimBlud/football-ai/pull/1232), exact HEAD `01832c296746897cb731a4270198f997ea05b29e`, contains the source-first helper plus immutable quote-capture receipt verification; it remains Draft, stacked on #1221. Its exact-head V2 and H2H checks [50921206290](https://github.com/MaksimBlud/football-ai/actions/runs/50921206290) and [50921206306](https://github.com/MaksimBlud/football-ai/actions/runs/50921206306) both passed.
- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240), exact HEAD `8b631afc0bb038ce67ae16a4e391d4f1a53713c7`, is stacked on #1232 and inherits that source-first reader. Its changes add provider market `last_update` attestation and Node 24 action pins; it is not itself the original source-first root. Its exact-head checks [51170824439](https://github.com/MaksimBlud/football-ai/actions/runs/51170824439) and [51170824588](https://github.com/MaksimBlud/football-ai/actions/runs/51170824588) both passed.
- [PR #1208](https://github.com/MaksimBlud/football-ai/pull/1208), exact HEAD `61315a0f161813b2c048aa9c2496489aaed7b531`, separately strengthens exact source-job completion attestation on a different stack (#1199); no PR-triggered run for that exact head was returned in this audit.
- Do not merge parallel stacks blindly. The current source-first + immutable quote-receipt path to review is #1232 → #1240, while #1188/#1208 are separate branches. Until the source-first chain is integrated into main, keep main's quote-first defect explicit and do not claim that #1240 is merged or that live runtime has been fixed.

### Public artifact safety hold

[PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the direct-to-main default-deny root hold, open for HUMAN-MERGE; its exact head is `2ad94f559a4e43a65379d9857d7c625e6908bf6f` and its dedicated checks previously passed 8/8. It does not retroactively delete existing artifacts. Do not upload raw current-form source or private provider responses to public GitHub Actions artifacts. Existing artifact `17549401069` remains un-opened and should be handled separately by the owner if removal is required.

### Binding evaluation boundary

The feature-input gate has 160 completed fixtures, but the separate prospective evaluation gate remains CLOSED until 30 eligible prospective V2 forecasts from the frozen cohort have completed. No Brier/LogLoss comparison is available. Preserve the original 19-feature order, weights, medians, candidate digest, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate and NO_BET policy. No prospective evaluation-target reads before the separate preregistered 30-forecast evaluation gate; current-season completed rows remain feature inputs only after the 30-fixture feature-input gate. No refit, threshold tuning, production `.pkl`, Supabase writes/DDL, paid odds calls, merge or promotion.

---

## 2026-12-22 23:29 UTC — Original V2: fresh runtime, catalog-completeness hardening, and provider-schema audit

**Scope:** original `MARKET_ANCHOR_1X2_V2` only. Fresh main, current V2 workflows, open V2 PRs, Actions logs/artifact metadata, official StrikerAPI docs, and a SELECT-only pre-match Supabase aggregate were checked. No source ZIP or odds-price payload was opened; no protected 2026/27 target outcome was read.

### Fresh main, frozen candidate, and real V2 runtime

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` is still the October 18 entry. The current #1225 documentation branch is separate and unmerged.
- Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, unchanged training fingerprint; `active_lambda=0`, `shadow_residual_lambda=1`, historical stability FAILED, target-outcome gate 0/30.
- Current-Form Source Capture [#51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925), exact main SHA: SUCCESS, 19 tests; 160 completed primary fixture identities and 160 prior-day current-season rows; candidate SHA matched; 0 paid calls, 0 Supabase writes, no target outcomes scored. Artifact #17549401069 has SHA-256 `0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221`; metadata only was inspected.
- Original Forward-Only [#51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878): SUCCESS, 71 tests; source archive SHA verified; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`; 0 paid calls and 0 Supabase writes.
- Current-Form Forward-Only [#51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269): SUCCESS, 53 tests; source artifact and SHA verified; 160 current-season feature-input rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`; `target_outcomes_read=false`, `target_outcomes_scored=false`; 0 paid calls and 0 writes.
- The 160-row feature-input gate is separate from the 30-event prospective outcome gate. It does not create 160 forecasts or open evaluation.

### Fresh Supabase SELECT-only pre-match aggregate

The query selected only league, event identity, snapshot/persistence/kickoff timestamps and aggregate counts from `public.odds_snapshots`; no prices, score/result/settlement fields or protected outcomes were selected.

- Strict pre-match rows: **3,915** across **327** event IDs.
- Persistence-order violations for `snapshot_time_utc < created_at < commence_time_utc`: **0**.
- New strict pre-match rows in the last 24 hours: **0**.
- Latest strict Serie A snapshot: **2026-10-13 14:48:53.042620 UTC**.
- No new usable quote cohort exists; both forward-only runs above saw zero quotes.

### New exact-head repair in existing PR #1241

[PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) remains Draft / HUMAN-MERGE, direct to main. Current exact HEAD: `025444a4f655bab233e939d467c8aa5d9e02292b`.

A review found that the offline credit planner rejected catalog over-counts but accepted under-counts. A truncated `list_games` pagination result could therefore silently omit recent fixtures and change a team's selected frozen 30-match state window. The existing PR now fails closed unless the projected final league-row count equals the provider's `summary.games` count **for every requested season**; missing seasons and short pagination fail. Output includes `history_catalog_complete`; without catalog counts the plan remains `METADATA_COST_NOT_INCLUDED` and is not an exact minimum plan.

- 26 offline unit tests PASS.
- Push workflow [#51197424604](https://github.com/MaksimBlud/football-ai/actions/runs/51197424604): SUCCESS.
- Dedicated PR workflow [#51197434649](https://github.com/MaksimBlud/football-ai/actions/runs/51197434649): SUCCESS.
- Six repository PR validations also SUCCESS: [Serie A #51197434713](https://github.com/MaksimBlud/football-ai/actions/runs/51197434713), [Bundesliga #51197434585](https://github.com/MaksimBlud/football-ai/actions/runs/51197434585), [Research #51197434579](https://github.com/MaksimBlud/football-ai/actions/runs/51197434579), [Product #51197434571](https://github.com/MaksimBlud/football-ai/actions/runs/51197434571), [Eredivisie #51197434569](https://github.com/MaksimBlud/football-ai/actions/runs/51197434569), [Ligue 1 #51197434530](https://github.com/MaksimBlud/football-ai/actions/runs/51197434530). Exact-head PR validation: **7/7 SUCCESS**.
- Four original source blobs (feature builder, as-of manifest, Serie A config, league config) verified in CI. Frozen candidate JSON and all production `.pkl` files unchanged.
- Current official OpenAPI sets `list_games.limit` maximum to 200. Separate seasons 2026 (160) and 2025 (380) require 3 metadata pages / 6 credits. The synthetic 20-team test uses 115 detail IDs + 6 metadata credits = 581 credits across two free periods; this is a deterministic test fixture, not a measured provider match-ID union. No StrikerAPI call or credit spend occurred.

### 2026-12-22 23:33 UTC — latest-two-season completeness in #1241

[PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) current exact HEAD: `35ed0be89376fabe6df75c39f6298097d01af625` (Draft, direct to main, HUMAN-MERGE only).

The offline planner now derives the required free-plan seasons from the upcoming fixture year and requires both the target season and the immediately prior season in the catalog map, even if one has zero completed rows. It rejects catalog seasons outside the latest-two free-plan window. It also requires exact per-season equality between projected final league rows and provider `summary.games`. This closes the whole-season-omission case in addition to truncated-page undercounts.

- Dedicated exact-head workflow [#51198524249](https://github.com/MaksimBlud/football-ai/actions/runs/51198524249): **28 tests PASS**, original frozen feature-builder Git blobs verified, candidate and production `.pkl` unchanged.
- Push [#51198518013](https://github.com/MaksimBlud/football-ai/actions/runs/51198518013): SUCCESS.
- Repository PR validation: **7/7 SUCCESS** on this exact HEAD: [Serie A #51198524517](https://github.com/MaksimBlud/football-ai/actions/runs/51198524517), [Ligue 1 #51198524463](https://github.com/MaksimBlud/football-ai/actions/runs/51198524463), [Bundesliga #51198524343](https://github.com/MaksimBlud/football-ai/actions/runs/51198524343), [Research #51198524270](https://github.com/MaksimBlud/football-ai/actions/runs/51198524270), [Eredivisie #51198524221](https://github.com/MaksimBlud/football-ai/actions/runs/51198524221), [Product #51198524209](https://github.com/MaksimBlud/football-ai/actions/runs/51198524209), plus the dedicated credit-plan check.
- Synthetic 20-team regression remains 115 detail IDs + 3 metadata pages / 6 credits = 581 total, split across two free periods. It is not a measured live provider union. No StrikerAPI request, API key, credit spend or source download occurred.

### New provider-schema correction in existing PR #1242

[PR #1242](https://github.com/MaksimBlud/football-ai/pull/1242) remains Draft / HUMAN-MERGE. Current HEAD after documentation/code comments: `f57d3547ba74efe2d316a4387adf60a3510e4e2a`.

- Dedicated exact-head prequote workflow [#51197703439](https://github.com/MaksimBlud/football-ai/actions/runs/51197703439): SUCCESS, 32 tests, Python 3.12 compile, exact checkout SHA and production-artifact guard. The other six repository PR validations and push workflow were still running at this checkpoint; do not reuse the previous HEAD's 7/7 result.
- The documented `list_games` response does not expose `competition`. The validator now states that `expected_competition` must be bound to the fixed `league=seriea` query scope, not claimed as a direct field match against `list_games`.
- The current `get_game` example shows `team_stats[].red_cards`, but the response-field list does not enumerate it explicitly and the OpenAPI schema types team-stat rows generically. The validator still requires the field and fails closed if absent; missing values are never converted to zero.
- `game.updated_at` is not a per-field revision log. The provider documents that match stats may be overwritten and prior team-stat revisions are not retained. Retrospective pulls cannot prove earlier stat values; only a raw response captured and hashed before the quote can satisfy the source-before-quote requirement.
- Official current StrikerAPI Usage Rights page allows private storage, research, backtesting and training your own models on every plan, including free, while prohibiting raw dataset/feed/odds redistribution and competing services. No account/key was used, no provider request or download was made, and no credits were spent. Per-fixture completeness remains unverified until separately authorized capture or written provider confirmation.

### 2026-12-22 23:31 UTC — target quote must be pre-kickoff in #1242

[PR #1242](https://github.com/MaksimBlud/football-ai/pull/1242) current exact HEAD: `b9d62be749b9402ca63fa3f7115529d0a969566f` (Draft, direct to main, HUMAN-MERGE only).

- The offline validator now requires an explicit timezone-aware `target_kickoff_utc` and enforces `captured_at < quote_time < target_kickoff`. Equal-to-kickoff, after-kickoff and timezone-naive target kickoff inputs fail closed. The validated receipt records the target kickoff and `target_quote_is_pre_match=true`.
- Dedicated exact-head workflow [#51198147591](https://github.com/MaksimBlud/football-ai/actions/runs/51198147591): **35 tests PASS**, Python 3.12 compile, exact checkout SHA and no production `.pkl` changes. Push [#51198143410](https://github.com/MaksimBlud/football-ai/actions/runs/51198143410) SUCCESS.
- Repository PR validation: **7/7 SUCCESS** on the exact HEAD: [Serie A #51198147782](https://github.com/MaksimBlud/football-ai/actions/runs/51198147782), [Bundesliga #51198147731](https://github.com/MaksimBlud/football-ai/actions/runs/51198147731), [Eredivisie #51198147658](https://github.com/MaksimBlud/football-ai/actions/runs/51198147658), [Research #51198147632](https://github.com/MaksimBlud/football-ai/actions/runs/51198147632), [Product #51198147551](https://github.com/MaksimBlud/football-ai/actions/runs/51198147551), [Ligue 1 #51198147524](https://github.com/MaksimBlud/football-ai/actions/runs/51198147524), plus the dedicated prequote workflow.
- This remains an offline validator, not a complete capture pipeline. `captured_at_utc` and `expected_sha256` are caller inputs; this function does not independently authenticate them or the artifact creation timestamp. A future runtime must bind the raw response to a private immutable artifact and independently verified GitHub artifact metadata before claiming full source-before-quote proof. No provider request, key use or credit spend occurred.

### 2026-12-22 23:38 UTC — explicit request-scope contracts in #1241 and #1242

**#1241 — offline credit planner**, current exact HEAD `e90df3c1403ca4daec77cad554f730e045d46da8`:
- With catalog counts, the planner now requires an explicit scope receipt containing exactly `league=seriea`, `stage=league`, `status=final`; it rejects missing scope, wrong league/stage/status, and team/date/extra filters. This prevents a filtered `summary.games` count from being mistaken for the complete league catalog.
- 31 offline tests PASS; dedicated PR [#51199194070](https://github.com/MaksimBlud/football-ai/actions/runs/51199194070) and push [#51199187014](https://github.com/MaksimBlud/football-ai/actions/runs/51199187014) SUCCESS; repository validation **7/7 SUCCESS** on this exact HEAD, including [Research #51199194287](https://github.com/MaksimBlud/football-ai/actions/runs/51199194287), [Bundesliga #51199194080](https://github.com/MaksimBlud/football-ai/actions/runs/51199194080), [Ligue 1 #51199194064](https://github.com/MaksimBlud/football-ai/actions/runs/51199194064), [Eredivisie #51199194049](https://github.com/MaksimBlud/football-ai/actions/runs/51199194049), [Product #51199194039](https://github.com/MaksimBlud/football-ai/actions/runs/51199194039), and [Serie A #51199194033](https://github.com/MaksimBlud/football-ai/actions/runs/51199194033).
- The query-scope receipt is caller-supplied, not independent proof of the HTTP request. The future capture wrapper must bind it to the actual request arguments and provider `summary.games`.

**#1242 — offline prequote validator**, current exact HEAD `7132bff711a523f006bfeffd12df575a41d11578`:
- Requires explicit `request_league="seriea"` for `get_game` (the provider API otherwise defaults to `soccer`), records it in the receipt, and retains the strict `captured_at < quote_time < target_kickoff` guard.
- 36 offline tests PASS; dedicated PR [#51198980443](https://github.com/MaksimBlud/football-ai/actions/runs/51198980443) and push [#51198973490](https://github.com/MaksimBlud/football-ai/actions/runs/51198973490) SUCCESS; repository validation **7/7 SUCCESS** on this exact HEAD, including [Product #51198980532](https://github.com/MaksimBlud/football-ai/actions/runs/51198980532), [Serie A #51198980460](https://github.com/MaksimBlud/football-ai/actions/runs/51198980460), [Research #51198980436](https://github.com/MaksimBlud/football-ai/actions/runs/51198980436), [Ligue 1 #51198980335](https://github.com/MaksimBlud/football-ai/actions/runs/51198980335), [Bundesliga #51198980327](https://github.com/MaksimBlud/football-ai/actions/runs/51198980327), and [Eredivisie #51198980319](https://github.com/MaksimBlud/football-ai/actions/runs/51198980319).
- `request_league`, `captured_at_utc` and `expected_sha256` remain caller inputs. The validator does not independently authenticate the outbound request, artifact upload time or artifact digest. Full proof still requires a private immutable artifact and independently verified GitHub artifact metadata.
- No StrikerAPI request, API key, download or credit spend occurred. Both PRs remain Draft / HUMAN-MERGE and unmerged.

### Root live-access hold and source-rights boundary

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, direct to main, mergeable, not merged and has no reviews. Exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: 8/8 PR checks and 1/1 push check SUCCESS. It remains a manual-review item; no merge or schedule change was made.
- Main's daily Football-Data source/diagnostic schedules remain present. The official Football-Data policy still does not authorize this project's daily automated AI/source workflow; do not continue new provider downloads until rights are resolved. Existing current-season source artifacts are public repository artifacts. The current main capture code writes original raw CSV bytes after parsing/filtering only in memory; same-day/future fields can therefore remain in the artifact. Do not download/open these artifacts or use them for target evaluation. Existing repairs #1191/#1222 and root hold #1119 remain unmerged; do not duplicate them.
- No workflow was dispatched, no cron was added or changed, and no other agent/task setting was touched.

### Safety and scientific status

No main update, merge, Supabase write/DDL, paid API call, StrikerAPI call, API-key use, credit spend, quote read, target-outcome read, production `.pkl` change, candidate/feature/weight/lambda change, threshold tuning, bet, publication or promotion occurred. The model still has no admissible independent Brier/LogLoss result and no evidence of superiority over the de-vigged market.

---

## 2026-12-22 17:56 UTC — Original V2: fresh main runtime, exact-head Node 24 verification, and source-rights hold

**Scope:** original `MARKET_ANCHOR_1X2_V2` only. This is a continuity-only checkpoint on the existing #1225 documentation branch. GitHub files and Actions metadata/logs were read; source ZIP bytes, odds prices, protected target outcomes, production model files, and Supabase write paths were not accessed.

### Fresh main and frozen candidate

- Fresh default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `main` is unprotected (`protected=false`, no required checks).
- Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its leading original-V2 entry is still dated 2026-10-18. This #1225 branch is 23 commits ahead / 0 behind and changes only `PROJECT_CONTINUITY.md`.
- Frozen candidate path: `research/models/market_anchor_v2_serie_a_frozen_candidate.json`; blob `ac1303f6b096664983fbf52443bd0a381b23ba21`; artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exactly 19 original ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, unchanged training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- `active_lambda=0` remains exact de-vigged market; `shadow_residual_lambda=1` remains research-only. Historical stability is FAILED. The primary Serie A prospective target-outcome gate remains 0/30. The frozen protocol requires comparison against de-vigged market, frozen incumbent, and inactive lambda-1 residual; the incumbent research comparator is not available in `research/models/`. No Brier/LogLoss or superiority claim is supported.

### Fresh real main-branch V2 runtime

All listed runs are scheduled/workflow-run executions on exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`. Only job logs and artifact metadata were inspected; no artifact ZIP was downloaded or opened.

- [Current-Form Source Capture #51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925): SUCCESS; 19 tests passed; 160 unique completed primary fixture identities and 160 completed prior-day 2026/27 rows; 10 historical CSVs plus one current-season source (11 files); frozen candidate SHA matched; paid calls 0; Supabase writes 0; target outcomes scored false. Source artifact #17549401069, created 2026-12-22 13:00:34 UTC, size 445,433 bytes, expires 2027-03-22; ZIP SHA-256 `0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221`.
- [Current-Form Forward-Only #51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269): SUCCESS; 53 tests passed; verified source artifact #17549401069 and exact ZIP SHA; parent run #51063630925 / source workflow path verified; parent completed 13:00:37 UTC; archive age at verification 10,381 seconds; 3,960 historical rows (3,800 old-season + 160 prior-day current-season); quotes seen 0; current-form shadow captured 0; target outcomes read/scored false; paid calls 0; production/Supabase writes 0. Forward artifact #17565702189, created 2026-12-22 15:53:39 UTC, size 446,639 bytes, expires 2027-03-22; ZIP SHA-256 `70304ad0ddb809740e6ebb901fd62f0f3872db91ac3c26f6d44fec715a6d6e64`.
- [Original Forward-Only #51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878): SUCCESS; 71 tests passed; verified original historical source artifact #17554007161 from parent free diagnostic #51074686468, 10 pre-prospective source files / 3,800 historical matches; quotes seen 0; future quotes checked 0; forecasts created 0; paid calls 0; Supabase writes 0. Output artifact #17564022233, created 2026-12-22 15:46:38 UTC, size 1,456 bytes, expires 2027-03-22; ZIP SHA-256 `c7ec4d3710a6fd0961c242928a0341de5e738b0cadf37f55af15a7ffe3e9f5fc`.
- Interpretation: 160 events pass only the separate lagged-feature input gate. They are not 160 prospective forecasts and do not open the 30-event target-outcome gate. Both forward workflows saw zero saved quotes, so no new shadow prediction exists.

### Fresh Supabase SELECT-only pre-match aggregate

A new SELECT queried only league, event identity, snapshot/persistence/kickoff timestamps and aggregates in `public.odds_snapshots`; no prices, score/result/settlement fields or protected outcomes were selected.

- 3,966 snapshots across 327 event IDs.
- 3,915 strictly pre-kickoff snapshots; all satisfy `snapshot_time_utc < created_at < commence_time_utc`.
- 0 future event IDs with a strict pre-kickoff snapshot; 0 strict pre-match rows persisted in the last 24 hours.
- Latest strict Serie A snapshot remains 2026-10-13 14:48:53.042620 UTC.
- This persistence ordering does not prove that the independent source archive existed before a quote. The `odds_snapshots` schema has no source artifact/run/SHA foreign reference; immutable collector receipt remains a separate requirement.

### Node 24 action-pin follow-up

[PR #1237](https://github.com/MaksimBlud/football-ai/pull/1237) remains Draft / HUMAN-MERGE, stacked on #1236 → #1235 → #1234. Exact current HEAD `db5d9848262a9d8f0ff91a9201dd1bfa107f4496`, base #1236 HEAD `ae7a8a1e3da286052acf584dac9a1117549d46dd`; 8 changed files (six V2 workflows, two tests), no cron changes.

- Push runtime validation [#51116673920](https://github.com/MaksimBlud/football-ai/actions/runs/51116673920): SUCCESS, 89 tests.
- PR runtime validation [#51116691985](https://github.com/MaksimBlud/football-ai/actions/runs/51116691985): SUCCESS, 89 tests.
- PR original shadow validation [#51116693253](https://github.com/MaksimBlud/football-ai/actions/runs/51116693253): SUCCESS, 15 tests.
- Verified at the pinned upstream SHAs that checkout v6.0.1, setup-python v6.1.0, and upload-artifact v6.0.0 declare `runs.using: node24`. The final-head job logs use those exact SHAs and no longer emit the GitHub Node 20 forced-runtime warning.
- An earlier push run [#51116444474](https://github.com/MaksimBlud/football-ai/actions/runs/51116444474) on intermediate commit `cbf6d9c00828d95288c1aa09e37e3da8bae165b6` failed two stale action-pin assertions. The branch then advanced to the current `db5d984...` head; all three final-head checks above passed. PR #1237 has no submitted reviews and was not merged.

### Provider-rights blocker — current official policy rechecked

Official Football-Data pages still show **Updated: 18/12/26**:

- https://football-data.co.uk/data
- https://football-data.co.uk/contact.php

The current contact/fair-use page limits the free files to private personal betting and/or academic research, manual download or at most light automation (twice per week maximum), and says the files are not intended for commercial or AI data-training projects involving automated bots/scrapers. It says to assume no permission if a request for other usage receives no response. The data page independently states the free files are intended for private individuals, not commercial or data-training products using automated bots/scrapers/AI.

This is not a legal determination, but it does not authorize this project's daily automated AI/source workflow. The checked-in rights manifest and existing rights chain keep automated source capture, inference and AI training false pending provider-issued authorization. Main nevertheless still has daily source/diagnostic schedules and the 2026-12-22 scheduled source run above actually executed. Do not treat that run as permission or continue new provider downloads while the rights gate is unresolved. Existing [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) default-deny hold and [#1196](https://github.com/MaksimBlud/football-ai/pull/1196) policy refresh are unmerged; preserve dependency order and HUMAN-MERGE. The root hold blocks future live access/artifact upload when integrated but does not delete already-created artifacts.

The repository is public (`private=false`). The source-bearing artifact #17549401069 remains unexpired; its ZIP bytes were not downloaded. No artifact deletion or privacy mutation was attempted.

### Main-branch defects and existing repairs — do not duplicate

- Main `serie_a_v2_current_form_source_capture.py` fully parses the current-season CSV at line 123 before filtering and writes unfiltered raw bytes at line 202 (also reparses at line 211). This is insufficient isolation for same-day/future fields. Existing repairs are stacked in [#1191](https://github.com/MaksimBlud/football-ai/pull/1191) and [#1222](https://github.com/MaksimBlud/football-ai/pull/1222).
- Main `serie_a_v2_forward_capture.py` reads saved Supabase quotes at line 278 before discovering source archives at line 279. Existing source-before-quote repair is [#1188](https://github.com/MaksimBlud/football-ai/pull/1188).
- Do not create duplicate implementations. All these branches remain unmerged.

### Supabase security advisory

The public-schema table audit still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. Supabase warns these tables are exposed to anon/authenticated client roles. No DDL or policies were changed; enabling RLS without appropriate policies can block existing application access. The audit covered only `public`, not every schema.

### Safety

No main update, merge, Supabase write/DDL, paid API call, quote collector dispatch, production `.pkl` access/change, candidate/feature/weight/lambda change, threshold tuning, target-outcome read, bet, publication, promotion, schedule change or other-agent setting change occurred in this checkpoint.

---

## 2026-12-22 05:57 UTC — Original V2: causal quote receipt aggregate and fresh live-access audit

**Scope:** original `MARKET_ANCHOR_1X2_V2` only. Documentation-only update on the existing #1225 branch. No source bytes, target outcomes, odds prices, production artifacts, Supabase writes, or model parameters were accessed or changed.

### Source of truth and immutable candidate

- Fresh default-branch SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` blob SHA: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its leading V2 entry remains dated 2026-10-18.
- Candidate JSON blob: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Frozen candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, unchanged training fingerprint.
- `active_lambda=0`; `shadow_residual_lambda=1`; historical stability gate FAILED; outcome gate remains 0/30; no Brier/LogLoss or superiority claim.

### Fresh main-branch V2 runtime evidence

Latest scheduled main V2 runs found through 2026-12-22 05:57 UTC remain the December 21 runs; no December 22 run for these four V2 workflows was present in the scheduled-run results. No workflow was dispatched.

- [Current-Form Source Capture #50812634138](https://github.com/MaksimBlud/football-ai/actions/runs/50812634138): SUCCESS; 19 tests passed; 150 completed primary fixture identities; 150 prior-day current-season rows; 10 historical CSVs plus one current-season source; candidate SHA matched; 0 paid calls and 0 Supabase writes. Source artifact ZIP SHA-256: `f0a57e91f025c7eef4e5da4b674ae7abab56550f05817f51143a664cc73aa6ff`.
- [Free Real-Quote Diagnostic #50828322078](https://github.com/MaksimBlud/football-ai/actions/runs/50828322078): SUCCESS; 53 tests passed; no quote-backed prospective cohort eligibility; 0 Supabase writes. Artifact ZIP SHA-256: `aa6306be2e54bc99d22a79f2b12357ee91774ba0ea13ecd0b20ffdfe99c24493`.
- [Original Forward-Only #50862076048](https://github.com/MaksimBlud/football-ai/actions/runs/50862076048): SUCCESS; 71 tests passed; verified source artifact #17449726209 from parent run #50828322078; 10 historical CSVs / 3,800 historical matches; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`; no paid calls or Supabase writes.
- [Current-Form Forward-Only #50863204967](https://github.com/MaksimBlud/football-ai/actions/runs/50863204967): SUCCESS; 53 tests passed; verified source artifact #17443147018 and the exact ZIP SHA above; 150 current-season history rows / 3,950 total historical rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`; no paid calls or writes. Forward output artifact ZIP SHA-256: `72b5b08239b2877fd4b87191aa8d704e46d01e1e0af10e8e750aecc33adaec0d`.

### Fresh Supabase SELECT-only pre-match audit

Database clock: **2026-12-22 05:57:31.087569 UTC**. The query touched only `public.odds_snapshots` timestamp/fixture identifiers and aggregates; no prices, scores, results, settlements, or protected outcomes were selected.

- 3,966 saved snapshots across 327 event IDs.
- 3,915 snapshots are strictly pre-kickoff.
- All 3,915 satisfy the database-persistence ordering `snapshot_time_utc < created_at < commence_time_utc`.
- 0 future rows and 0 future event IDs with a causal pre-kickoff snapshot.
- Latest saved snapshot overall and in Serie A: **2026-10-13 14:48:53.042620 UTC**.

**Interpretation boundary:** this proves the saved odds row was persisted after its snapshot timestamp and before kickoff. It does **not** prove that the independent source archive existed before the quote: the current `odds_snapshots` schema has no source artifact/run/SHA foreign reference. Source-before-quote still requires the separate GitHub parent-run + source-artifact attestation and corrected read order; do not infer it from `created_at` alone.

### Current direct-access and source-order repairs already exist; do not duplicate

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), root default-deny hold, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: exact-head **8/8 PR checks + 1/1 push check SUCCESS**. It sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, gates the four V2 live workflows and source artifact uploads, and scopes Supabase credentials to gated steps. It does not remove existing public artifacts. HUMAN-MERGE only.
- [#1190](https://github.com/MaksimBlud/football-ai/pull/1190), direct current-form source-capture access guard, HEAD `91848c829a633bb45d04a351d3c0a9d86cdb274b`: exact-head PR and push V2 tests SUCCESS. It checks the explicit live flag, canonical repository/main ref and provider/privacy preflight before direct metadata reads, source HTTP, CSV parsing or output. Main currently lacks this direct-entrypoint guard.
- [#1188](https://github.com/MaksimBlud/football-ai/pull/1188), original source-before-quote repair, HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`: exact-head PR and push V2 tests SUCCESS. Main still reads saved quotes before discovering/verifying the source archive.
- [#1191](https://github.com/MaksimBlud/football-ai/pull/1191), filtered prior-day current-form archive restack, HEAD `dfb15413a07354ec598ddb861789f5f8c2d23f41`: exact-head PR and push V2 tests SUCCESS; remains dependent on the rights/direct-access chain.
- [#1222](https://github.com/MaksimBlud/football-ai/pull/1222), source response integrity restack, HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012`: exact-head PR and push V2 tests SUCCESS.
- [#1232](https://github.com/MaksimBlud/football-ai/pull/1232), immutable quote receipt, HEAD `01832c296746897cb731a4270198f997ea05b29e`: exact-head 2/2 PR workflows and 1/1 push workflow SUCCESS.
- [#1233](https://github.com/MaksimBlud/football-ai/pull/1233), manual collector runtime-lock provenance plus noncausal persistence-time regressions, HEAD `c108e5fcf8fa1243a024944323d968d8887c60a8`: push run #50967931205 and PR run #50967937004 both SUCCESS.
- [#1234](https://github.com/MaksimBlud/football-ai/pull/1234): exact-head 8/8 PR + 1/1 push SUCCESS. [#1235](https://github.com/MaksimBlud/football-ai/pull/1235): exact-head 1/1 PR + 1/1 push SUCCESS.

All listed PRs remain unmerged; preserve dependency order and HUMAN-MERGE. Existing public source-bearing artifact bytes were not downloaded, opened, or deleted.

### Provider-rights status refreshed from official pages

The official Football-Data data page and contact/fair-use page both currently display **Updated: 18/12/26**. The contact page describes personal betting/academic research through manual downloads or at most light automated downloads (twice weekly maximum), and says no permission should be assumed if a request for other usage receives no response. The data page says the free files are intended for private individuals and not commercial or data-training products using automated bots/scrapers/AI. This is not a provider-issued licence for this project's automated ML workflow; the repository's conservative authorization gate remains closed. No provider request or source download was made in this checkpoint.

Official references:
- https://www.football-data.co.uk/data.php
- https://football-data.co.uk/contact.php

### Safety

No Supabase writes/DDL, paid API calls, workflow dispatch, schedule changes, production `.pkl` access/change, model inference, target-outcome query, protected outcome file read, threshold tuning, candidate/feature/weight/lambda change, main update, merge, bet or promotion occurred. The only change in this checkpoint is this continuity note on the existing #1225 branch.

---

## 2026-12-21 12:52 UTC — Original V2 fresh runtime, public-artifact and evaluation-hygiene checkpoint

**Scope:** original `MARKET_ANCHOR_1X2_V2` only. This addendum is documentation-only on the existing #1225 branch. It does not change main, code, workflows, schedules, model artifacts, Supabase, or production.

### Frozen identity and scientific blockers

- Main SHA: `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Candidate JSON blob: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Candidate artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Training fingerprint: `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`; 3,799 rows through 2026-06-30.
- Original 19-feature order and 20×2 weights unchanged; `active_lambda=0`, `shadow_residual_lambda=1`; historical stability gate FAILED; automatic promotion and betting remain false.
- The frozen parent protocol requires a three-way comparison: `DE_VIGGED_MARKET`, `FROZEN_PRODUCTION_INCUMBENT`, and `INACTIVE_LAMBDA_1_RESIDUAL_SHADOW`. The current `research/models/` directory contains only the V2 candidate JSON. No incumbent research artifact is present there. Do not inspect or load production `.pkl` files or revive the legacy XGBoost model; the incumbent comparator remains an unresolved scientific prerequisite.
- The 30-primary-completed-prospective-forecast target-outcome gate remains CLOSED at 0/30. No Brier/LogLoss or superiority claim is supported.

### Fresh main workflows and latest real runs

All four V2 workflows are reported `active`, but no Dec 21 scheduled run was present by 12:52 UTC. Latest scheduled main runs remain Dec 20:

- Current-Form Source Capture [#50617877056](https://github.com/MaksimBlud/football-ai/actions/runs/50617877056), completed 11:15:25 UTC.
- Free Real-Quote Diagnostic [#50622381210](https://github.com/MaksimBlud/football-ai/actions/runs/50622381210), completed 12:02:08 UTC.
- Original Forward-Only [#50636635500](https://github.com/MaksimBlud/football-ai/actions/runs/50636635500), completed 14:20:55 UTC.
- Current-Form Forward-Only [#50637999335](https://github.com/MaksimBlud/football-ai/actions/runs/50637999335), completed 14:33:33 UTC.

Counters were read from actual job logs; no artifact bytes or target-outcome fields were opened:

- Source capture: 150 completed prior-day 2026/27 feature-input rows, 10 old-season CSVs, 11 source files; candidate SHA matched; paid calls 0; Supabase writes 0; `target_outcomes_scored=false`.
- Original Forward: verified source ZIP SHA, parent run #50622381210, 10 historical CSVs / 3,800 matches; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, paid calls 0, Supabase writes 0.
- Current-Form Forward: verified source artifact #17362023980 and its parent run; 150 current-season history rows and 3,950 historical rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, paid calls 0, Supabase writes 0.

### Public source-artifact exposure — owner review required

Repository metadata confirms `private=false`. Both source-bearing artifacts remain unexpired; metadata only was read, and neither ZIP was downloaded or opened:

- [Artifact #17362023980](https://github.com/MaksimBlud/football-ai/actions/runs/50617877056/artifacts/17362023980): 444,237 bytes; created 2026-12-20 11:15:22 UTC; expires 2027-03-20 11:14:28 UTC; digest `sha256:e5bd8dbea86569f58a88b5336d91da3e9182070cab0ca18ee47e5b66c266df5c`.
- [Artifact #17364970545](https://github.com/MaksimBlud/football-ai/actions/runs/50622381210/artifacts/17364970545): 425,070 bytes; created 2026-12-20 12:02:04 UTC; expires 2027-03-20 12:01:21 UTC; digest `sha256:0fe8e0bd42badb811bdbe057085cdb3eea447fa09fd80d1641fc425fedb32eed`.

Current main source-capture script blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` calls full-file `pd.read_csv(BytesIO(raw), low_memory=False)` at line 123, before date filtering, and writes the unfiltered `raw` bytes at line 202. Thus the current source artifact contains the raw current-season CSV rather than only filtered prior-day rows. The diagnostic workflow also uploads its raw-source directory. Because the repository is public, these artifacts should be treated as potentially publicly downloadable source data. No deletion or other artifact mutation was attempted.

The exact-head root hold [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, has 8/8 exact-head PR workflow runs SUCCESS and is Ready for review. It defaults `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, gates live source/quote/inference and artifact-upload steps, moves Supabase credentials from job-wide environments into gated steps, and pins the workflow actions. It prevents future capture/upload while held; it does not remove existing artifacts. HUMAN-MERGE only.

### Runtime ordering and current-form parser defects on main

- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`. The operation order remains wrong even when no quote rows are returned.
- The source-before-quote repair is in Draft/stacked [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188), exact HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`. Its source preflight authenticates the parent run and ZIP SHA before invoking the lazy quote reader. Its exact-head V2 test run passed, but the full stack is not ready to merge independently.
- The current-form parser/archive repair is restacked in Draft [PR #1191](https://github.com/MaksimBlud/football-ai/pull/1191), exact HEAD `dfb15413a07354ec598ddb861789f5f8c2d23f41`, based on #1190. It parses the date prefix first, does not tokenize same-day/future row tails, archives only prior-day rows, and separately hashes raw response, filtered CSV and identity set. Exact-head tests recorded 250 original V2/source/forward tests and 53 provider-rights/private-archive tests passing. The later #1219/#1222 chain adds response-length/encoding and collector-attestation protections; #1222 remains Draft/stacked.
- Do not create a duplicate parser or source-order fix. Review the existing parent chain from #1119 through #1120/#1186/#1188/#1189/#1190/#1191 and the later #1219/#1222 children in dependency order.

### Exact-head PR state and source-candidate holds

- [PR #1214](https://github.com/MaksimBlud/football-ai/pull/1214), HEAD `bdb7ee0739cbce5e5ba7ad37395b59e0da6fd4dd`: 7/7 exact-head PR workflows SUCCESS, including 11 V2 candidate-contract tests and the production `.pkl` diff guard. Test-only integrity check; Ready for review; HUMAN-MERGE.
- This PR's Dec 19 discussion records an evaluation-hygiene incident: a prior automation run fetched `market_anchor_v2_saved_cohort_replay.py`, which contains result-bearing target rows, before the 30-event gate. The report states no target values, labels, probabilities or metrics were used, but that run must not be described as outcome-blind. This iteration did not reopen that file or use its contents. Exclude the exposed saved-cohort replay from all future feature construction, selection and evaluation; keep the gate CLOSED.
- [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225), current documentation-only HEAD `eda9bf3931cf79b3d9c2b9a04c3e89d2db78a273`: 7/7 exact-head PR workflow runs SUCCESS (Eredivisie, Ligue 1, Research, Product, Serie A, Bundesliga and La Liga Market Anchor Prospective). This supersedes the older PR-body text saying no checks were returned for this SHA.
- [PR #952](https://github.com/MaksimBlud/football-ai/pull/952), HEAD `c1989ed55f7a0e22cf591efcdc7418216ebb6992`, includes a Big Balls archive gate and feature adapter; its dedicated offline tests passed 57 on Python 3.11 and 57 on Python 3.12. The branch is 88 commits ahead and 2 behind current main and remains Draft. Provider integration remains `HOLD_NO_INTEGRATION`: upstream rights, current-season per-fixture/per-field completeness and first-observed/correction timestamps are unresolved.
- [PR #1228](https://github.com/MaksimBlud/football-ai/pull/1228), exact HEAD `2dc6c836b21a6aca3d29c17cb5ac96ad8511e440`, has 7/7 exact-head PR workflows SUCCESS but remains a source audit/HOLD; its free sample is only the last 7 days and upstream rights/provenance and full 19-feature coverage are not established.

### Fresh Supabase pre-match-only aggregate

Database time: 2026-12-21 12:52:15 UTC. Queries selected only timestamp, fixture-date and aggregate fields; no odds prices, score/result, target outcome or settlement columns:

- `public.odds_snapshots`: 3,966 rows total; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; zero upcoming snapshot rows, zero upcoming event IDs and zero upcoming strict rows; latest strict receipt 2026-10-13 14:48:53.157404 UTC.
- `public.matches`: zero rows dated today or later; latest fixture date 2026-12-20. Only date counts were selected; no result-bearing columns were read.

No new quote or future fixture identity is currently available from these Supabase tables. The last strict pre-match quote is stale; no prospective V2 preview can be created from the current database state.

### Safety record for this checkpoint

No Supabase writes/DDL, paid provider request, workflow dispatch, schedule change, production `.pkl` access/change, model inference, target-outcome query, protected outcome file read, threshold tuning, candidate/feature/weight/lambda change, main update, merge, bet or promotion occurred. Existing public artifact bytes were not downloaded/opened. The only GitHub change is this documentation update on the existing #1225 branch.

## 2026-12-21 — Original MARKET_ANCHOR_1X2_V2 fresh runtime checkpoint

**Audit clock:** 2026-12-21 01:52 UTC. **Scope:** original MARKET_ANCHOR_1X2_V2 only. This addendum is documentation-only; it does not change workflows, schedules, model artifacts, Supabase, or production.

### Source of truth and frozen candidate

- Fresh `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` blob before this addendum: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. Its leading V2 entry remains dated 2026-10-18; the main file does not yet contain the December 20–21 runtime evidence below.
- Frozen candidate JSON blob: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Candidate artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Original 19 ordered features and 20×2 weights are unchanged; training rows 3,799 through 2026-06-30; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- `active_lambda=0` remains exact de-vigged market fallback; `shadow_residual_lambda=1` remains research-only. Historical stability gate remains FAILED; automatic promotion and betting remain false.
- The 30-primary-completed-event feature-input gate is distinct from the separate 30-eligible-prospective-forecast target-outcome gate. The former was reported as 150 canonical Serie A events by the Dec 20 source run. The latter remains closed: no eligible prospective forecasts are evidenced, and no protected target outcomes were read.

### Fresh main-branch V2 runtime

The latest main-branch scheduled V2 runs found through 2026-12-21 01:52 UTC are still the Dec 20 runs:

- [Current-Form Source Capture #50617877056](https://github.com/MaksimBlud/football-ai/actions/runs/50617877056): SUCCESS. The job reports 150 completed primary events, 150 prior-day current-season rows, 10 old-season files plus one current-season file, zero paid calls and zero Supabase writes. It uploaded artifact [#17362023980](https://github.com/MaksimBlud/football-ai/actions/runs/50617877056/artifacts/17362023980), SHA-256 `e5bd8dbea86569f58a88b5336d91da3e9182070cab0ca18ee47e5b66c266df5c`. Artifact bytes were not downloaded or opened.
- [Free Real-Quote Diagnostic #50622381210](https://github.com/MaksimBlud/football-ai/actions/runs/50622381210): SUCCESS. It uploaded artifact [#17364970545](https://github.com/MaksimBlud/football-ai/actions/runs/50622381210/artifacts/17364970545), SHA-256 `0fe8e0bd42badb811bdbe057085cdb3eea447fa09fd80d1641fc425fedb32eed`. Artifact bytes were not downloaded or opened.
- [Original Forward-Only #50636635500](https://github.com/MaksimBlud/football-ai/actions/runs/50636635500): SUCCESS, but `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`.
- [Current-Form Forward-Only #50637999335](https://github.com/MaksimBlud/football-ai/actions/runs/50637999335): SUCCESS, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`; target outcomes were not read or scored.

A fresh read of the four main workflow YAMLs confirms their scheduled triggers remain 05:50, 06:13, 08:08 and 08:18 UTC. The current main source-capture script blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still parses the full current-season CSV with pandas before date filtering and writes the unfiltered raw response into the artifact. The original forward main path still reads saved quotes before discovering/verifying source archives. These are not accepted as strict source-before-quote / outcome-blind proof.

### Pre-match-only Supabase check

At database time 2026-12-21 01:52:29 UTC, a SELECT against `public.odds_snapshots` restricted to `commence_time_utc > now()` returned:

- upcoming snapshot rows: **0**;
- upcoming event IDs: **0**;
- rows satisfying `snapshot_time_utc < created_at < commence_time_utc`: **0**.

Only timestamp/event metadata was selected; no odds prices, scores, results, or settlement fields were queried. This means there is no currently saved upcoming quote on which to produce a real forward V2 observation.

### Open V2 PRs and exact-head evidence

- [#1119 — default-deny live workflow hold](https://github.com/MaksimBlud/football-ai/pull/1119): open, non-Draft, mergeable; exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, based on current main. Eight exact-head PR validation runs and one exact-head push run report SUCCESS. It gates the existing live V2 workflow steps, removes job-wide Supabase credentials, and gates source/forecast artifact uploads while preserving the existing schedule definitions. HUMAN-MERGE only.
- [#1218 → #1220 → #1221 → #1222 — source-first/current-form chain](https://github.com/MaksimBlud/football-ai/pull/1222): Draft and stacked. Exact #1222 HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012`; its PR and push runs both passed 365 original-V2/source/forward/runtime tests plus 53 rights/private-storage tests. The branch includes date-prefix-only parsing, prior-day-only archive rows, bounded response integrity, and authenticated quote-collector provenance. Do not merge a child independently of its ancestry.
- [#1224 — PitchAPI source audit](https://github.com/MaksimBlud/football-ai/pull/1224): Draft; exact HEAD `32bc42e98671c74d9d358d263998ed65995ebcde`; 7/7 PR workflows and the dedicated push workflow SUCCESS, including six offline audit tests. Decision remains HOLD: upstream competition-data rights, exact stable field mapping/19-feature parity, per-fixture completeness, and first-observed/correction timestamps are not proven. No API request or integration was performed.
- [#1223 — 11footy source audit](https://github.com/MaksimBlud/football-ai/pull/1223): Draft; exact HEAD `bccd7ee287510795c774fc4081d2fe716df0d927`; 7/7 PR workflows SUCCESS. Decision remains HOLD: CC BY-NC 4.0, unnamed upstream providers, no row-level first-seen/per-field clock, and no current 2026/27 release evidence.
- [#1121 — older continuity/source-audit stack](https://github.com/MaksimBlud/football-ai/pull/1121) is not used as the basis for this small update: its current branch contains 180 commits and 23 files, including a large continuity rewrite. This PR deliberately changes only this addendum in `PROJECT_CONTINUITY.md`.

### Storage and database safety blockers

The repository is public. Artifacts #17362023980 and #17364970545 are unexpired through 2027-03-20 and may be downloadable to repository readers. Their bytes remain unopened; no deletion, retention change, or repository-visibility change was made. Owner review is required.

The Supabase public-schema table inspection reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This is a critical security warning; only the public schema was inspected. Do not auto-enable RLS without designing compatible policies.

### Binding status

No new prospective V2 prediction was produced; independent target-outcome gate remains closed; Brier/LogLoss and market-superiority evidence remain unavailable. No provider rights were cleared. No paid request, Supabase write/DDL, production `.pkl` change, candidate/feature/weight/lambda change, schedule change, main update, merge, bet, publication, or promotion occurred in this audit.

# Football AI — Project Continuity


## 2026-10-18 — Original V2: preregistered current-form forward-only source and quote pipeline (runtime proof pending)

PRs #668 and #669 are now merged to main: exact original feature-builder parity is pinned to `historical_football_signal_lab.py` Git blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, and the original lambda-1 shadow vector is pinned to an exact 1e-12 reference; stale SHA weight tampering fails closed. Latest main before this new branch: `a3db1325f9ad29d2cbf412e0f8e1d7a43642acbf`.

**New contract, separate cohort:** `experiments/market_anchor_1x2_v2_current_form_policy.json` and `research/SERIE_A_V2_CURRENT_FORM_FORWARD_ONLY_CONTRACT_20261018.md` preregister the same unchanged frozen V2 candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with current-season history allowed only as lagged inputs to future quotes. The original old-season-only cohort and protocol remain unchanged; the October 13 quotes cannot be backfilled.

Feature-input gate queries only `match_date,home_team,away_team` (no score/result columns) from Serie A 2026/27 results metadata and requires 30 unique completed fixtures. Read-only metadata query on 2026-10-18 returned **63** unique fixtures; this is solely a feature-input gate and does **not** satisfy the separate evaluation gate. The latter remains CLOSED until **30 eligible prospective V2 forecasts** from the new cohort have completed. Target outcomes are never read or scored in source/forward capture; no model refit, selection, threshold tuning, production change, paid provider request, or Supabase write.

New code/workflows under review: `serie_a_v2_current_form_source_capture.py` plus daily `Serie A V2 Current-Form Source Capture` archives ten frozen history CSVs plus current `2627/I1.csv` after the input gate, with exact hashes and timestamps. `serie_a_v2_current_form_forward_capture.py` plus `Serie A V2 Current-Form Forward-Only Preview` accepts only source artifact + successful main parent run completed before quote, current source age <=24h, quote age <=24h and strictly pre-kickoff. It reads existing saved odds only and captures research-only lambda-1 residual shadow plus exact de-vigged market fallback; active lambda remains 0, NO_BET, no publication.

**Not yet verified:** new branch CI and first post-merge live source/forward runs. Expected first live run must capture 11 source CSVs only after the gate and prove hashes; existing Oct13 quotes must remain blocked as stale/source-after-quote. No prospective result metrics can be claimed until new pre-kickoff quotes and the 30-event target outcome gate are satisfied.


## 2026-10-14 — Original V2: actual 20/20 feature coverage restored, real runtime proof and stale-form limit

**PR #665 MERGED** to main `3afc76d2ca056a31623b3c5ff9a22389dc3518e4` after 8/8 full CI: exact original 19-feature V2 source team match counts, per-venue prior sample, date and imputation evidence; zero-evidence/all-median shadow pseudo forecasts fail closed, original weights/feature definitions/market-fallback untouched. [Real free source diagnostic run 38588541087](https://github.com/MaksimBlud/football-ai/actions/runs/38588541087) SUCCESS: 46 tests PASS, actual 20 bookmaker fixtures, 18/20 full features, 2/20 all-imputed, output source archive `11906114191`. Both all-imputed were exactly **Atalanta BC–Frosinone** and **AC Milan–Atalanta BC**. Verified all 10 real Football-Data historical CSVs spell club `Atalanta`, while bookmaker uses `Atalanta BC`.

**PR #666 MERGED** to main `ab6fa8b3010ad81d34c719afa77adf3f76c8fe46` after 8/8 exact-head CI: tiny **V2-local** historic football alias `Atalanta BC → Atalanta`, preserves exact bookmark fixture names/event IDs, original frozen 19 feature values/median scheme/weights, candidate SHA, active lambda=0/NO_BET; does NOT touch other leagues or production models. Adds `days_since_last_historical_match` to V2 source coverage audit, with no tuned freshness threshold, and dedicated synthetic-home/away alias + collision regression tests in all 3 original V2 CI workflows.

**Postmerge live successful proof:** [free diagnostic run 38589939799](https://github.com/MaksimBlud/football-ai/actions/runs/38589939799) PASS **49 tests**, 20/20 existing Serie A real fixture pairs now **19/19** computed historical features, 0 all-median, 0 imputed fields across fixtures; original historical sources **10 CSV / 3800 matches**, artifact `11906648084`. Parallel [forward source-checked V2 run 38589939938](https://github.com/MaksimBlud/football-ai/actions/runs/38589939938) SUCCESS **58 tests**, verified actual source artifact and parent SHA, but 0 new candidate shadow forecasts: 20 existing Oct13 quotes predate source archive (forward source gate) and are now older than the fixed 24h quote-age gate (daily diagnostic). NO prospective backfill, NO paid Odds API calls, NO Supabase writes, NO product publication.

**Important substantive V2 quality caveat:** all 19 historical fields can be numeric while old. Exact Oct13 quote-time history shows **6 of 20** fixture pairs contain a club whose most recent lawful pre-2026/27 historical match was **≥365 days earlier**: Frosinone (870d, 2 fixtures), Monza (507d, 2), Venezia (506d, 2). This is descriptive data age, NOT a threshold for bet/training/selection. Data for all teams are missing protected current 2026/27 form; cannot claim model is accurate, active V2 > market or scientifically finished. Archive report `research/SERIE_A_V2_REAL_20_FIXTURE_COVERAGE_LIVE_PROOF_20261014.md` has exact source/live URLs and per-match ages.

**Next:** without touching protected 2026/27 results, accumulate a genuinely new user-authorized bookmaker quote only AFTER the independently source-archived 2025/26 history, capture original V2 research shadow before kickoff, and await valid outcome-read gate (30 completed primary cohort) before any Brier/LogLoss improvement test. Separately solve independently timestamped *current form* source; do not loosen old model or use another paid API credit without fresh owner authorization. Autonomous Research Brain remains V2-only, no other changes here.



## 2026-10-14 — V2-only real data shows Atalanta BC identity gap; alias repair under CI

First actual live feature coverage after merged [PR #665](https://github.com/MaksimBlud/football-ai/pull/665): on-main [free run 38588541087](https://github.com/MaksimBlud/football-ai/actions/runs/38588541087) SUCCESS, **46 V2 tests PASS**, real saved **20 Serie A quotes**, source **10** old-season CSV/3800 matches, **18/20** full original 19 features and **2/20** all-median/missing. Diagnostics **0 scored** because all old 2026-10-13 bookmaker snapshots >24h stale on Oct14 15:21 UTC; **do not relax** quote expiry or backfill to frozen prospective cohort. Parallel live [forward run 38588540998](https://github.com/MaksimBlud/football-ai/actions/runs/38588540998) **55 tests PASS**, independent real source ZIP success, existing 20 correctly blocked by source later than quote, zero new V2 future predictions. No paid The Odds API requests, Supabase writes, protected 2026/27 results, model refits or production changes.

Downloaded verified **original live archive artifact ID 11906114191** with per-fixture history audit. Exact two 0/19 events: **Atalanta BC–Frosinone** and **AC Milan–Atalanta BC**. All ten Football-Data raw CSVs refer to the club as `Atalanta` but bookmaker saved labels use `Atalanta BC`. Zero evidence was an **alias failure**, NOT absence of Atalanta's match history. Other 18 fixtures 19/19 historical features observed. Some full-vectors are dangerously stale despite being nonmissing: Frosinone last pre-protected history May 2024; Venezia May 2025; current 2026/27 fixtures remain protected from result reads.

New V2-only branch locally reconciles `Atalanta BC -> Atalanta` **inside the 19-feature history adapter**, leaving market fixture identity, original frozen trained weights, imputer medians, active market fallback, lambda/shadow, frozen eligibility and production unchanged. Adds precise `days_since_last_historical_match` diagnostic without tuning thresholds, and synthetic 2025-only regressions for either fixture side, original V2 confidence/NO_BET and historic alias collisions. Tests added to all relevant frozen V2, free-source and forward-only workflows. See `research/SERIE_A_V2_ATALANTA_IDENTITY_REPAIR_20261014.md`.

**Next proof:** after exact-head CI and merge verify on-main free real report no longer sees 2 all-median Atalanta fixtures. Historical feature completeness is NOT enough to claim current form or superior forecasts; original frozen 30-completed-event protected outcomes gate and failed V2 stability gate remain in force. Do not change production .pkl or pay for more bookmaker quotes without new authorization.



## 2026-10-14 — Original frozen Serie A V2 input-completeness/median-imputation audit

**Owner direction:** only restored original `MARKET_ANCHOR_1X2_V2` research/recovery (not abandoned older product model). V2 original candidate remains frozen SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 football inputs, `active_lambda=0` (market fallback), `shadow_lambda=1` research-only, original stability/prospective gates FAILED/not yet fulfilled; no bets/promotion.

**Identified real V2 modeling quality gap:** frozen median imputer could take **all 19 absent features** (e.g. a 2026 promoted club with zero pre-2026/27 history) and still emit research shadow probabilities as though they were supported by team form. Original date-only feature manifester gave no per-team history or imputation disclosure. New V2-only patch, covered by `research/SERIE_A_V2_FEATURE_COVERAGE_IMPUTATION_AUDIT_20261014.md`:
- Original as-of 19-feature manifest now reports for home/away: count of prior matches inside unchanged 30-game state window, count at fixture side's home/away venue, last historical match date, observed original features and count requiring frozen training median imputation. No changes to frozen candidate inputs, weights or median values.
- Shadow preview now exposes those exact feature missingness counts and names for each scored diagnostic and **blocks entirely all-median/zero-evidence vectors** (`ALL_FEATURES_MEDIAN_IMPUTED`), while partial missingness still uses original frozen median semantics unchanged. The semantic empty-input block does not optimize on outcomes or tune probability thresholds.
- Original free daily 10-source V2 live diagnostic now outputs per-fixture missingness and summary counts. Regression tests cover entirely unseen clubs, normal partial historical venue gaps and preserved market-fallback identity, original `NO_BET`, protected source rules.
- Do not pretend this makes 2026/27 current form available: the free V2 source intentionally excludes any protected 2026/27 outcomes, and original Oct 13 paid market snapshots preceded source archive, so 0/20 are prospective admissible. Existing [GitHub real archive run 38583665006](https://github.com/MaksimBlud/football-ai/actions/runs/38583665006) remains independently proven 10 old season CSV/3800 matches, not a genuine V2 win over market.
- **Verification pending** on this PR: full exact-head CI, safe fresh-main merge, then on-main free real-quote coverage report. No new paid API, Supabase writes, protected outcomes, legacy model work, original V2 refit or auto-promotion.



## 2026-10-14 — Genuine GitHub source archive V2 attestation LIVE proof (no new paid quote)

**PR #663 MERGED:** [PR #663](https://github.com/MaksimBlud/football-ai/pull/663), full **8/8 exact-head CI SUCCESS**, resulting main `193acfa9878649e8cb8a738e3db96934766dbe17`. Adds `serie_a_v2_attest_real_source.py` and offline negative regressions to the original V2 free forward-only workflow, without changing candidate 19 features/weights/lambdas or product .pkl.

**Confirmed actual GitHub workflow:** [run 38583665006](https://github.com/MaksimBlud/football-ai/actions/runs/38583665006) on that exact main completed **SUCCESS**. Test step **51 PASS**. Source-only actual GitHub Actions ZIP attestation (zero bookmaker quotes read) SUCCESS: `source_artifact_id=11898045201`, authenticated creating free history `source_run_id=38569619954`, validated GitHub ZIP SHA256, exact **10** pre-prospective original CSV source files and **3,800** historical finished fixtures, original frozen V2 candidate SHA verified. New report is source evidence only: `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET`, **0** forecasts generated, **0** protected 2026/27 results read, **0** paid API calls, **0** Supabase reads/writes, **0** model refits/promotions. Run uploaded report artifact ID **11904595542**, GitHub ZIP SHA256 `21c78f70936ff038408a7e424db566bce12135e3d504b1e4a2c2dc00f6cab04d`.

Same on-main run's actual forward quote step SUCCESS and correctly classified **20/20** existing 2026-10-13 quotes `NO_EARLIER_SOURCE_ARCHIVE`, **0** prospective-valid V2 forecasts, no data backfill, zero paid calls/DB writes. This is a real live end-to-end source-read proof; **not** scientific validation of candidate prediction accuracy.

**Critical remaining external and scientific blocker:** no new bookmaker quotes after the independently archived source (Oct 13 15:22 onward) have been saved; existing authorized single paid collection cost 1 credit and separate consent is required for further paid calls. Even a later matched quote would still be research-only while current 2026/27 form is protected/unavailable, frozen V2 active lambda=0 (market fallback), old stability gate failed, original 30-primary-event outcome-read gate remains closed, independent matched prediction/evaluation not evidenced. User directed exclusive work on original V2; do NOT revive legacy model or claim V2 has beaten market.

**Next:** maintain free history/source and read-only forward V2 capture. With independently new authorized post-archive quote, confirm actual prekickoff V2 probabilities, source ID/SHA, GitHub parent completion time, quote time, and output archive BEFORE kickoff; then work on separately preregistered V2-only independent evaluation without reading frozen protected results prematurely.



## 2026-10-14 — Original V2: verify real pre-2026/27 CSV source bytes on GitHub without waiting for a new paid quote

- Already merged [PR #662](https://github.com/MaksimBlud/football-ai/pull/662) at main `3f0cc9c084a8a9841e4742ce50882731f6639a7d` after 8/8 CI PASS. Follow-up live [run 38582177791](https://github.com/MaksimBlud/football-ai/actions/runs/38582177791) SUCCESS: 47 tests PASS, 20/20 real existing pre-archive quotes correctly blocked, 0 new V2 predictions, 0 paid requests, 0 Supabase writes, immutable report artifact ID 11903421811. Original 19 frozen features, original candidate weights and market fallback untouched.
- **Further runtime validation needed before genuinely new future quote:** No source ZIP ever preceded the October 13 existing 20 quotes, so `verify_source_run` + `verify_archive` on a real GitHub archive had never been executed at runtime; all positive ZIP tests were synthetic.
- New V2-only `serie_a_v2_attest_real_source.py` performs an independent real GitHub Actions source proof even with **zero bookmaker quotes**. It finds the latest genuine `main` free history archive, checks authentic exact successful parent source collector (run ID/SHA/path, before now), downloads ZIP read-only, validates GitHub ZIP SHA, all 10 original pre-prospective Football-Data CSV bytes, per-source SHA, historical results before 2026-07-01 and candidate SHA, and writes strictly diagnostic NO_BET JSON. It **does not access Supabase/odds, produce forecasts, call paid Odds API, open protected 2026/27 outcomes, fit/train or promote**. Existing free forward V2 workflow runs it *before* checking future real quotes, uploads source attestation and forecast result together. New synthetic ZIP/error regressions run in both existing frozen and forward workflow CI.
- After exact-head PR CI and merge: **verify live actual ZIP metadata/path/content proof**. If it fails, diagnose actual ZIP format or API provenance and fix fail-closed. No artificial quote injection allowed. If successful, the V2 infrastructure is live-tested through the real raw historical archive but original V2 quality still not proven: original stability gate failed and protected prospective 30-event Brier+LogLoss rules must not be relaxed.
- Do not claim model is ready to beat market or full production until independent prospective evidence and current-season form exist. No permission for another paid bookmaker API credit.



## 2026-10-14 — Original V2 GitHub source-run attestation hardening (CI/PR pending)

Original frozen `MARKET_ANCHOR_1X2_V2` only. Initial `serie_a_v2_forward_capture.py` source-before-quote checks verified GitHub archive ZIP SHA/time, ten old-season CSVs, and `main` artifact metadata, but **the artifact name did not independently authenticate its creating GitHub workflow**. A different main-branch workflow could publish a same-named artifact. New research-only fix now requires a separate authenticated GitHub Actions parent run read: parent run ID/head SHA must match artifact metadata, exact free collector path `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml`, `main`, allowed `push|schedule|workflow_dispatch`, `completed`/`success`, and run finalized **strictly before** individual quote time. Parent provenance is saved per predicted observation, and missing/invalid/late source blocks before archive download/model inference.

Regression tests cover authentic parent and wrong path/SHA/status/event/time/missing-run denial; existing real 20 quotes stay `NO_EARLIER_SOURCE_ARCHIVE`. No paid Odds API, Supabase mutation, protected 2026/27 score read, legacy model analysis, production files, original weights, lambda, NO_BET or frozen outcome gates changed. See `research/SERIE_A_V2_SOURCE_WORKFLOW_PROVENANCE_20261014.md`. Follow exact-head CI → fresh-main → safe PR merge → on-main runtime proof before claiming deployment. No scientific inference about V2 > market.



## 2026-10-14 — Original V2 forward archive-to-quote workflow LIVE success; next automatic quote-trigger wiring

- [PR #660](https://github.com/MaksimBlud/football-ai/pull/660) **merged** into main `670022823a46439f65d10d01e7c90bfe8afda0f5`, after **8/8 exact-head GitHub CI SUCCESS** and zero old-model/production model changes.
- The new on-main [run 38576996823](https://github.com/MaksimBlud/football-ai/actions/runs/38576996823) **SUCCESS** end to end: **41** frozen-V2/offline tests PASS, 20/20 future Serie A stored quotes inspected, **20** blocked by `NO_EARLIER_SOURCE_ARCHIVE` (the first correct source artifact was created later than 2026-10-13 bookmaker quote), **0** retroactive V2 previews admitted, zero paid provider calls, zero Supabase writes, unchanged frozen model. The run attached audit artifact **11902550076** (GitHub ZIP sha256 `d13feadc592bf5bbe0ca0ba890124032def2c35a9501b9dc980eb05b16a99e1d`); do not falsely describe these 20 as V2-produced bona-fide prospective predictions.
- Discovered practical timing issue: the V2 reader only runs 08:08 UTC daily and can miss **later same-day** new paid-manual quote captures before kickoff. New separate V2-only change adds GitHub `workflow_run` subscriber on **completion** of existing owner-manual `Serie A Odds Snapshots` workflow, with a strict job guard: upstream success, source branch main, event `workflow_dispatch` exclusively. It executes ONLY read-only original V2 archive-before-quote inference, no paid Odds API request, no scheduling or dispatching the paid collector; original one-credit hard-reserve workflow remains **workflow_dispatch-only**. Existing daily/checkout triggers unchanged.
- Tests `tests/test_serie_a_v2_manual_quote_trigger_contract.py` assert manual-only paid source, `--max-cost 1` budget guard, main/success/manual-only listener condition, read-only permissions, original frozen NO_BET and no DB writes. Frozen V2 PR and forward workflow CI both include the new regression.
- **Not yet proven:** a genuinely *new* bookmaker quote captured after historical source ZIP upload and before kickoff (the existing 20 are all from 2026-10-13, older than first ZIP). Do not invent its existence or consume an additional paid credit without explicit NEW user authorization. Further **active** V2 eligibility needs resolved 2026/27 current-form data, preregistered outcome gate and independent evidence beating the market; cannot be guaranteed by automation.
- No old model diagnosis or training, no original frozen V2 19-feature/weights/lambda changes, no protected 2026/27 results. Work remains research-only/NO_BET until demonstrated criteria, not a product promotion.



## 2026-10-14 — Original V2-only free forward-prequote forecast capture (PR pending CI)

User requires exclusive focus on restored frozen V2 (NOT old XGBoost). Prior [PR #657](https://github.com/MaksimBlud/football-ai/pull/657) source-before-quote ZIP verifier merged `75c8f08dc3e2ce23e1c8ac787318f1055a975d55`; calculation-time forbidden 2026/27 source embargo from the source-conflicted #658 landed as [PR #659](https://github.com/MaksimBlud/football-ai/pull/659), merged `d196967ba0f4ab36afeebe75478e2e3352b46045`, full 8/8 CI PASS. Superseded #658 closed after code was carried forward.

**New source-to-V2 actual live readiness implementation:** `serie_a_v2_forward_capture.py`, tests and free GitHub Actions `.github/workflows/serie-a-v2-forward-preview.yml`:
- Quotes fetched exclusively read-only from existing Supabase `odds_snapshots` SERIE_A, with no new Odds API credential/call.
- Authenticated GitHub Actions artifact metadata supplies main-source ZIP digest/created UTC. Per quote, select latest previously uploaded original historical CSV archive with strict *source capture time and complete ZIP upload time before quote*. If none, fail closed as `NO_EARLIER_SOURCE_ARCHIVE`.
- SHA-verifies GitHub ZIP, all ten original pre-2026/27 CSVs, SHA/row/date/season embargo and frozen original 19-feature SHA, then calculates frozen inactive residual shadow on saved real prices using the exact archived bytes. Separate output+ZIP archival; **no protected outcomes, Supabase writes, retraining, promotion, or old-model research**.
- Automated free scheduled job at 08:08 UTC, after historical source capture 06:13 UTC. No paid bookmaker poll is scheduled. Forecasts remain **RESEARCH_ONLY, NO_BET, not prospective**, due frozen incumbent/current-form/stability/data-time gaps. October 13 original 20 quotes precede first archive, so are expected **0/20** prequote-ready; never retroactively enroll.
- `research/SERIE_A_V2_ORIGINAL_FORWARD_CAPTURE_20261014.md` explains scientific limits, original model status, tests, operational retry. Await full exact-head PR CI, then fast-forward-safe merge and real Action run proof before claiming deployed.

Next valid scientific gate: independent current-form availability without protected 2026/27 outcomes, and real pre-kickoff baseline comparison; original frozen 30-primary-event outcome gate must be observed. No guarantee model beats market; never change `active_lambda=0` or promote without separate valid prospective evaluation.



## 2026-10-14 — V2-only recovery: independent source archive and pre-inference embargo

**Owner directive:** concentrate solely on restoring and testing the original frozen `MARKET_ANCHOR_1X2_V2`. Do not revive, audit, retrain or promote the legacy production XGBoost. Keep the market as an external comparison only. Preserve original V2 SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, exact 19 inputs, trained weights, market fallback `active_lambda=0`, shadow `lambda=1`, failed stability gate, frozen prospective gate, NO_BET and no auto promotion.

[PR #657](https://github.com/MaksimBlud/football-ai/pull/657) **MERGED** at `75c8f08dc3e2ce23e1c8ac787318f1055a975d55` after all 8 exact-head CI checks succeeded. It added independent offline GitHub archive ZIP + raw historical source SHA/date checks and strict prequote information-time source gate. Exact 2026/27 prospective results remain off limits. The older 20 stored real Serie A quotes preceded independent source capture; 0/20 qualify retroactively.

PR #658 had passed all 8 CI checks but became merge-conflicted only after #657 updated the continuity document. This subsequent **fresh-main V2-only branch** faithfully forwards its calculation-time protect-season guard and tests without overwriting the just-merged #657 journal. `serie_a_v2_live_diagnostic_report.make_report` now rejects any injected direct 2026/27 result (history date on/after 2026-07-01), wrong or duplicated season manifest, wrong source URL/name, malformed SHA, empty source or future collection timestamp **before** original V2 feature inference. This fixes an actual bypass of the existing pre-HTTP embargo. Only pre-2026/27 synthetic fixture data are used in regression. Detailed note: `research/SERIE_A_V2_INFERENCE_OUTCOME_EMBARGO_20261014.md`.

This guard alone does not cryptographically link every in-memory historical row to archived ZIP; PR #657 addresses archive integrity separately. It also does not provide current 2026/27 form, valid incumbent as-of predictions, completed 30-event outcome evaluation, or prove market improvement. **No model promotion or protected outcome access.** Next concrete priority: use the verified old-season source archive as a prequote future input for V2 and independently record model-plus-market prediction at a legitimate later quote, with no further paid provider call absent new explicit consent.



## 2026-10-13 — prequote source-archive integrity gate for original Serie A V2 (PR #657, pending HUMAN-MERGE)

**STATUS: PR [#657](https://github.com/MaksimBlud/football-ai/pull/657) is NOT merged.** Preserve owner-requested HUMAN-MERGE policy for scheduled agents. Work is research-only: `serie_a_v2_prequote_source_archive_gate.py`, `tests/test_serie_a_v2_prequote_source_archive_gate.py`, accompanying research note and frozen-V2/free-source workflow regression coverage.

The existing independent daily free source job archives 10 raw 2016/17–2025/26 Football-Data CSVs, observed-at timestamps, and per-file SHA256. New **offline, zero-paid, zero-Supabase-read/write** tool validates the *exact GitHub Actions ZIP archive* and pre-2026/27 history. With independently obtained GitHub Actions artifact SHA and creation time supplied, it checks the full ZIP hash, all raw CSV hashes, exact season list, trusted quote/snapshot ordering, results pre-2026-07-01, source capture strictly before quote, artifact upload strictly before quote, exact frozen candidate SHA; invalid/duplicate identities and protected outcome fields fail closed. Caller-provided GitHub metadata cannot authenticate itself: output says `independently_authenticated_github_metadata=false`, and even if `source_archive_prequote_ready` is true, **V2 prospective eligibility, product publication and betting ALWAYS remain false**, pending full feature information-time proof, actual current form, incumbent and original stability/prospective gates.

Historical check: original archived 20 real Serie A quotes from 2026-10-13 14:48Z predate the 2026-10-13 15:22Z source archive: **0/20 can be claimed source-before-quote ready**. This is a timing comparison, not an empirical validation of V2 performance. The previous outcome-peeking first prototype archive remains disqualified, with 2026/27 source hard embargo in place. Do not ask for or spend another paid The Odds API credit without new explicit permission.

**Next step after owner merges PR #657:** inspect fresh main, run normal zero-cost diagnostic and verify future old-season archive matching using independent GitHub artifact metadata, then design non-peeking current-form source/true pre-match incumbent capture. No production .pkl, frozen threshold, prospective outcomes, quota or promotion changes.



## 2026-10-13 — Original Serie A V2 real-quote free diagnostic, outcome embargo tightened and rerun

- **PR #654 MERGED** to main `2e0538f5652d0d1dc804be7925b680305ab3da12`, after **7/7 full CI successful**: new `serie_a_v2_live_diagnostic_report.py` + tests + free, daily GitHub Actions `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml`. Reads already-persisted Serie A odds, downloads configured public Football-Data CSV, captures raw source bytes with sha256 + observed time, computes actual original SHA-pinned 19-feature frozen V2 (inactive residual) diagnostic, never calls paid Odds API, never mutates Supabase/production.
- The first technical [run 38420548335](https://github.com/MaksimBlud/football-ai/actions/runs/38420548335) succeeded and produced 20 original V2 diagnostics, **but it fetched current 2026/27 CSV containing outcomes that can overlap the frozen prospective protected period**. **SUPERSEDED / DO NOT USE** that artifact for frozen research evaluation. Source date-filter alone is not an acceptable embargo. Neither train nor promote from this diagnostic.
- **PR #655 MERGED** to main `ede9dfa9b71d7611a7dd17c83d8cda0e9448861d`, after **7/7 full CI successful**. The new free source collection now enforces current-season embargo **before HTTP requests**; does not fetch any `2627/I1.csv`, even temporarily. Latest results are necessarily stale to 2025/26, not a finished live model.
- Corrected [run 38421462384](https://github.com/MaksimBlud/football-ai/actions/runs/38421462384) verified **SUCCESS**, **28 tests PASS**, 10 public historical CSVs (2016/17–2025/26), 3,800 pre-prospective historical results, 20/20 authentic original V2 read-only diagnostic predictions, zero paid calls, zero Supabase writes, no `2026/27` source download, original `active_lambda=0`, `NO_BET`. SHA-archived source and all probability outputs: artifact ID **11827095266**.
- Directional analysis on *corrected* data: **0/20 market favourite changes**; average per-fixture maximum absolute market-vs-shadow probability shift **3.20 pp**, maximum **6.34 pp**. **Not evidence** of improved hit rate, log loss, Brier or value, and no frozen outcome read permitted. The 20 quote times preceded the new raw source retrieval, independently attested source availability is missing, and no original as-of production incumbent was captured.
- Research report `research/SERIE_A_V2_FREEZE_SAFE_REAL_QUOTE_DIAGNOSTIC_20261013.md` contains numeric examples and explicit limitations. Public source free daily 06:13 UTC observation workflow is autonomous only for its defined collection/scoring job; ChatGPT itself is **not** continuously working between chat sessions. Paid quote collection remains manual-only with hard 100 credit reserve and already-spent one-off permission.
- Next safe task: immutable forward capture linking feature-source SHA/timestamp and later quote with independently stored pre-kickoff incumbent, preserving freeze gate and not peeking at prospective outcomes; do not treat 20 `MARKET_ONLY` live ledger entries as V2 forecasts.



## 2026-10-13 — Paid Serie A market capture succeeded; research MARKET_ONLY live cycle completed

**Live, verified user-authorized once-only action:** owner triggered existing manual [Serie A Odds Snapshots run 38416542414](https://github.com/MaksimBlud/football-ai/actions/runs/38416542414), on main `5cc3c94a77c570f6ebc0890f06c2939d522f4ec7`, completed SUCCESS. No automatic paid cadence was enabled.
- Provider's zero-cost quota preflight passed with **499 remaining**, `max_cost=1`, hard reserve **100**. A single EU/1X2 `h2h` paid request cost **exactly 1 credit**, leaving **498** (`used=2`, `last_cost=1`) in provider-reported response; permission for additional paid calls **not** inferred.
- `public.odds_snapshots` Serie A increased from **605 to 625** rows. **20** new separate future fixtures, all 20 pre-kickoff, no null/invalid decimal 1X2 prices, source timestamp **2026-10-13T14:48:53.042620Z**; kickoffs 2026-10-16 through 2026-10-25; bookmaker contributions per averaged event **14–24**.
- Bookmaker-granularity sidecar **did not persist** (0 research rows), despite aggregated odds success: error `permission denied for table league_h2h_bookmaker_snapshots`; read-only grant attestation: current `service_role` SELECT=true, INSERT=true, UPDATE=false. A separately reviewed, scoped grant/migration is needed. Do not modify production DB privileges implicitly based on this diagnostic.
- Before live cycle, `league_prediction_ledger` and `league_structural_v2_observations` each contained 600 historical rows and zero future rows.
- Existing scheduled [Serie A Live Cycle run 38360656777](https://github.com/MaksimBlud/football-ai/actions/runs/38360656777), earlier failed from missing future fixtures, was safely rerun as **attempt 2 / SUCCESS**, **zero additional paid calls**. Re-run uses existing earlier workflow SHA `cd307c951623aa24da5649fe376b4c6bfa1b4a9e`; inspected relevant current/runtime modules and confirmed identical blobs to main except `league_supabase_persistence.py`, whose subsequent alias-finished-result fix is not used for result writes by this cycle. 
- Live-cycle proof: **20 upcoming fixtures**, **20 OK market-only shadows**, **20 observations inserted**, **20 prediction ledger rows inserted**, **0 conflicts**, finished-results count unchanged at **63**. Read-after-write SQL confirms **620** rows each in observation and prediction ledgers, **20** future records, and exact all-20 quote→ledger pairing by event, kickoff, snapshot and teams, **0** unexpected modes and **0** invalid market probability sums.
- **CRITICAL V2 boundary:** the 20 new records are the already operational **MARKET_ONLY** research infrastructure, *not* `MARKET_ANCHOR_1X2_V2` 19-feature AI forecasts. Original frozen candidate file remains SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows, 19 exact features, `active_lambda=0`, `shadow_residual_lambda=1`, failed original stability gate, no auto promotion, NO_BET. No independently verified 19-feature as-of cutoff manifest **as of the paid quote time** nor separately timestamped frozen-incumbent prediction has been captured; **do not backfill or relabel** these 20 as frozen prospective V2 evidence or read protected 2026/27 V2 cohort outcomes before its predeclared 30-completed-event gate.
- **Next:** establish independently auditable forward-only 19-feature source/availability capture and exact pre-kickoff incumbent comparison on the **next genuine quote window**, avoiding unapproved extra paid provider calls; separately audit/grant minimal required `UPDATE` on research bookmaker sidecar after security review. Production .pkl, site and frozen outcomes unchanged.


## 2026-10-13 — Serie A free finished-results sync restored end-to-end; paid odds remain manual

**User authorization:** user explicitly approved one further Serie A The Odds API credit, preserving shared 100-credit hard reserve. **No credit was actually spent in this conversation.** Attempt to re-run original manual Serie A H2H collector job `103325482610` from 11 September run `34618255157` failed with GitHub 403: a workflow run more than one month old cannot be rerun. The connected GitHub connector does not expose new `workflow_dispatch` invocation. Existing `.github/workflows/serie-a-odds-snapshots.yml` remains manual-only, with free quota preflight, `--max-cost 1`, and preserved 100-credit reserve. **Next required paid action**: the owner may manually launch the existing GitHub Actions 'Serie A Odds Snapshots' workflow on `main`; do not change its schedule or automatically spend other credits.

**Independent provider-free result-sync defect found and fixed:**
- GitHub scheduled [run 38357916942](https://github.com/MaksimBlud/football-ai/actions/runs/38357916942) previously failed when canonical team aliases `Atalanta` and `Atalanta BC` had two immutable stored rows for one 2026-08-31 fixture. Read-only Supabase comparison exposed **2 aliases with exactly 1 distinct score/outcome version**, differing *only in source provenance metadata*, without disclosing scores from any protected prospective cohort.
- [PR #650](https://github.com/MaksimBlud/football-ai/pull/650), **7/7 exact-head CI SUCCESS**, squash merge `0d9a5d6dbef89b441200fc348ca6e7cd96864b99`: `league_supabase_persistence.py` now tolerates only SERIE_A alias-spelling duplicates with exactly identical canonical fixture, goals, result and all other non-provenance attributes, retaining **both original immutable rows**. Changed scores/other fields/same-spelling duplicates/other leagues still hard-fail. Regression tests added. Existing provider-free sync push paths watched.
- The triggered [run 38414419017](https://github.com/MaksimBlud/football-ai/actions/runs/38414419017) proved the fix **wrote 10 new finished results, 50 unchanged, 0 conflicts, 0 paid calls** from the existing Football-Data source. It exposed another legacy duplicate handling issue in the separate read-only market evaluator; the sync step itself had succeeded.
- [PR #651](https://github.com/MaksimBlud/football-ai/pull/651), **6/6 exact-head CI SUCCESS**, squash merge `5b4d72abdc751cd6f24f70ef4adf063a73c2c69f`: `evaluate_serie_a_predictions.py` now de-duplicates only same canonical fixture with **different original raw team spelling AND identical known goals and result**; any missing/disagreeing score or same-spelling duplicate fails closed. Pure evaluation, no stored-row mutation. Synthetic regressions added; existing free workflow can retry after merge.
- Subsequent [run 38415369662](https://github.com/MaksimBlud/football-ai/actions/runs/38415369662) proved **complete GitHub Actions SUCCESS**, including free source-sync, explicit status verification and read-only legacy market evaluator. No model promotion, no production .pkl change, no paid Odds API request, no new V2 prospective evidence, and no frozen outcome gate changes.

**Remaining live blocker unchanged:** Serie A bookmaker `odds_snapshots` had 605 stored historical rows and zero future rows as checked before the user consented; newest quote was 2026-09-11. New results do not create pre-kickoff 1X2 prices. Valid live V2 requires genuinely fresh, time-stamped Serie A odds and independently attested point-in-time 19-feature source provenance; existing restored V2 candidate remains `active_lambda=0`, `shadow_lambda=1`, `NO_BET`, research-only, without production promotion.


## 2026-10-13 — Frozen Serie A V2 19-feature as-of adapter restored (research-only)

**Completed and verified:** [PR #648](https://github.com/MaksimBlud/football-ai/pull/648) merged after **all 7 exact-head CI checks SUCCESS** on head `677b287ac896c1ea5da81a1be3f508701532a6a6`, main merge SHA `c306d9f55ef170245d7b6d4ecfe0856c4a3212b7`; fresh main and new script confirmed post-merge.

- New `serie_a_v2_asof_feature_manifest.py` reads an **already stored Football-Data-compatible Serie A history CSV** and **existing saved odds JSON** offline. Reuses original historical `TeamMatch`/`_snapshot` feature calculations and checks that the 19 frozen `ALL_FOOTBALL` feature names match exact restored V2 artifact. Emits the input manifest expected by the runnable existing `serie_a_v2_frozen_shadow_preview.py`. No refit, source change, database mutation, .pkl alteration, paid provider call or automatic promotion.
- **Fail-closed boundaries:** excludes all historical match rows on the snapshot's UTC calendar day or later because the historical source has match dates but no independently attested publication times. Rejects missing corner/card/goal columns or values, corrupt results, duplicated historical identities, wrong-league or inconsistent market fixture identity, and quote after kickoff. Legitimate empty venue/rolling history uses JSON null for frozen original median-imputer semantics, not invented zeros. Audit hashes input files. Date-only data are NOT sufficient to attest true real-time knowledge: `eligible_for_frozen_prospective_cohort=false` and `eligible_for_product_publication=false` unchanged.
- Regression tests `tests/test_serie_a_v2_asof_feature_manifest.py` exercise real original frozen V2 shadow inference, 19-feature order, same-day/future leakage isolation and source fail-closed checks. Dedicated shadow workflow now includes the adapter. All seven CI jobs succeeded. Documentation `research/SERIE_A_V2_ASOF_FEATURE_MANIFEST_20261013.md`.
- **Live confirmed read-only:** Serie A `odds_snapshots`: **605** rows, latest **2026-09-11 15:48:24.896863Z**, zero upcoming observations. `league_finished_results` Serie A 2026/27 has **53** results only through **2026-09-20**; `matches` contains EPL only and cannot supply Serie A historical football stats. `league_multi_market_snapshots` has only **2 rows total** and is not full multi-market coverage.
- **Why collection is not automatically repaired:** existing `.github/workflows/serie-a-odds-snapshots.yml` permits `workflow_dispatch` only, by design: `tests/test_paid_provider_workflow_budget_contract.py` requires **manual-only paid workflows**, the existing free /sports/ budget guard, and preserved hard reserve. The two-hour Serie A live cycle reads snapshots but does not generate them. Do NOT enable paid schedule or invoke any paid Odds API endpoint without fresh explicit user permission.
- **Next priority:** independent source availability/provenance for current Serie A 19 features and genuine **fresh upcoming 1X2** odds under the user's existing source/quota approval process. Then complete frozen prospective V2 comparison with exact SHA-pinned incumbent and market, no data contamination or early gate reading. Keep failed original V2 stability gate and NO_BET. Separately audit old incumbent XGBoost and calibrator data flow and readiness of other leagues/markets.
- **Security notice discovered in Supabase metadata:** RLS currently disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, `public.epl_ai_market_pair_ledger`. DO NOT auto-enable RLS without scoped policies and reader/writer impact analysis. Inform owner and plan separate authorized security migration.


## 2026-10-13 — Restored MARKET_ANCHOR V2 is now runnable in safe Serie A shadow inference

**Concrete code and verified merge:** [PR #646](https://github.com/MaksimBlud/football-ai/pull/646) 7/7 exact-head CI SUCCESS, squash merged at `dca3a3c713e476198aeedeeb62a1caa73cf0b4c2`. New `serie_a_v2_frozen_shadow_preview.py`, `tests/test_serie_a_v2_frozen_shadow_preview.py`, dedicated scientific tests GitHub workflow, and [readme](research/SERIE_A_V2_RESTORED_SHADOW_INFERENCE_20261013.md) are now in main.

- **Not a new model.** Original September 2026 frozen **SERIE_A_ONLY** residual SHA256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 old training rows, exact 19-feature order, scaler/imputer and original weights recovered by PR #644 and reused **unchanged**. No new fit, no parameter-selection on settled outcomes.
- **Actual executable inference:** against an explicit offset-aware upcoming Serie A fixture, an already-saved pre-kickoff `odds_snapshots` quote and a separate 19-feature as-of history manifest, it emits margin-free market probabilities, **active-market fallback** (`lambda=0`) and the original **frozen residual shadow** (`lambda=1`) side by side, with full SHA and date-time provenance. Synthetic tests use the actual SHA-pinned original coefficients to prove shadow differs from market.
- **Strict fail-closed eligibility:** no prediction is scored for absent/stale (>24h) quote, invalid prices, bad kickoff, missing feature manifest, feature history cutoff newer than market snapshot, mismatched identity, duplicate snapshot, or outcome/settlement fields. The provided feature manifest's independent origin cannot yet be attested, so **every preview explicitly says NOT prospective-admissible and NOT product-publication-eligible**. No database writes, The Odds API calls, betting or production model promotion. Retains failed September V2 stability gate and `NO_BET`.
- **Live blocker measured read-only:** as of 13 October 2026, Supabase `odds_snapshots` has 605 old Serie A quote rows but **zero future fixtures / zero future quote observations**, latest quote timestamp **2026-09-11T15:48:24.896863Z**. There is no independently verified current-series 19-feature history manifest. Thus this PR truthfully creates **zero real new predictions**; never fill with fabricated odds/features.
- **Next real user-visible milestone:** ensure existing authorized quota-controlled The Odds API collection for Serie A produces genuinely fresh provider 1X2 snapshots, while the historical feature pipeline independently supplies verifiable as-of 19-feature Serie A inputs; only then begin *new, pre-kickoff, independently attested* V2 shadow capture with incumbent and canonical market provenance under frozen V2 protocol. No new paid API call without explicit permission. Do NOT relabel fallback odds as AI and do NOT modify old .pkl.
- **Safeguard:** separated scientific tests from lightweight `product-pr-validation.yml` to avoid installing NumPy/scikit-learn for all product checks. Dedicated `shadow-tests` green alongside six standard mandatory checks.

## 2026-10-13 — ORIGINAL MARKET_ANCHOR V2 SERIE A CANDIDATE RESTORED AND DURABLY SAVED

**Completed real restoration:** [PR #644](https://github.com/MaksimBlud/football-ai/pull/644) merged via exact-head after **7/7 CI success**, merge `c17f0b906ecaea96ae38e0918a657d0741056135`. The original Sept-2026 **frozen MODEL WEIGHTS** of `MARKET_ANCHOR_1X2_V2` for **SERIE_A_ONLY** are now permanently committed at [research/models/market_anchor_v2_serie_a_frozen_candidate.json](research/models/market_anchor_v2_serie_a_frozen_candidate.json); no more reliance on ephemeral Codespaces/Action artifacts.

- **Exact canonical candidate SHA256** `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. Validated against the frozen V2 Python internal SHA function using the original Python-generated JSON numeric strings; an earlier JavaScript JSON reserialization changed float decimal spelling and was rejected, then fixed by verbatim recovery from the successful original GitHub Actions run log.
- **Original training fingerprint SHA256** `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`; exactly **3,799 original rows**, all 2016/17–2025/26 CSV source file SHA256 hashes individually matched the September report.
- **Recovery run:** [GitHub Actions 38345664423](https://github.com/MaksimBlud/football-ai/actions/runs/38345664423) SUCCESS on exact PR head `293a6d11d49fd007dccb32c53b66269d594e2907`. Restored three exact September Git source blobs; pinned Python/dependencies and 1-thread BLAS; stored-original candidate and newly fitted candidate had **identical artifact SHA256**, weight matrices, scaler means/scales and imputer medians (max absolute difference **0**). Manifest makes exactness and deviations explicit; if future refit numerical results differ >1e-8 it fails, and no refit overwrites the SHA-pinned original.
- **Why prior PR #337 remained open:** old research replay passed, but its additional continuity-writing helper failed with a Python string syntax error. Its original canonical report and replay tests are restored separately into `main`; broken helper was **not** imported. 2026/27 mutable CSV now differs from its full September checksum, so strict recovery is done using only the 2016/17–2025/26 **training** source; later-match full replay is NOT claimed freshly reproduced. The old saved 10-match Serie A replay remains **post-outcome diagnostic only**, not prospective evidence: market Brier 0.566295 / log loss 0.967488, V2 shadow 0.561608 / 0.961292; tiny N=10. No results used to retroactively choose a candidate.
- **User's model concern answered:** published product 1X2 records (40 snapshots at audit) refer to old XGBoost artifact SHA `1e516fe91420fdc2d6479e9fb92b005c4a0c75c7f0f217493dd6b27fd64d99a5`. September MARKET_ANCHOR V2 source + weights were real and are recoverable, but **stability gate remains FAILED**, `active_lambda=0.0`, `shadow_lambda=1.0`, league scope **SERIE_A_ONLY**. Do **not** claim it is EPL model or that it has a verified advantage over market.
- **No production or budget change:** no .pkl writes, XGBoost promotion, main site deploy, Supabase data writes/DDL, paid The Odds API calls, bets or relaxation of frozen evaluation contracts.
- **Next meaningful product milestone:** join the existing saved V2 research model to the product **via read-only/shadow capture for Serie A**, using existing market snapshot source and pre-match time gates. Do not silently replace 1X2 with market-only odds represented as AI; keep no-bet state. Obtain a newly frozen prospective cohort and pass unchanged stability and sample gates before any production promotion. Separately investigate actual XGBoost input/calibrator pipeline; don't retrain what we already preserved.

## 2026-10-13 — independent-Poisson / Dixon–Coles market blend REJECTED after later-period comparison

**Actual finished research-only delivery:** [PR #642](https://github.com/MaksimBlud/football-ai/pull/642) merged safely after ALL SIX exact-head CI checks passed; merge SHA `19c5931434c33332c5e0322538084227ef402a9d`. Files: `epl_poisson_market_blend_v1.py`, `tests/test_epl_poisson_market_blend_v1.py`, [report](research/EPL_POISSON_MARKET_BLEND_V1_20261013.md), required Product CI. No production release, model promotion, database writes or Odds API spend.

**Data, time separation and real scores:**
- Live Supabase read-only `public.matches` **EPL matches 2016-08 to 2022-07 only**; historical old seasons, not frozen prospective research event datasets. 2,280 total historical matches; priced 1X2 observations 1,140 (2019/20–2021/22). Older fixtures provide ONLY prior scoring strengths. Same-date matches all receive as-of-prior-date goal histories; each day's results are incorporated only after that day's predictions are constructed.
- Predefined 36 Poisson/DC/market-blend candidates: goal smoothing 5/12/25, low-score DC rho -0.08/0/0.08, Poisson blend 0.1/0.25/0.4/0.6. Explicit 2019/20 validation 380, then later-period historical 2020/21–2021/22 evaluation 760.
- Selected on validation alone: smoothing **5**, rho **0**, Poisson 40% + normalized bookmaker market 60%. Validation improvement: Brier **0.572696** vs market **0.575034**; log loss **0.967385** vs market **0.972590**.
- **Failure on next 760 matches:** candidate Brier **0.577015** vs market **0.575253**, candidate log loss **0.972675** vs market **0.970092**; accuracy candidate **53.82%** vs market **54.74%**. Failure deltas +0.001762 Brier / +0.002583 log loss. **`FAILED_FORWARD_HISTORICAL_EVAL`**, NO promotion. All 6 CI checks green and tests prove same-day outcome isolation, deterministic 36-grid selection and refusal to accept later-period degradation.
- No candidate is proven at least market-equal as an independent AI model. A `market-only` fallback is mathematically identical to the no-vig bookmaker probability, **not** a new model nor proof of a betting edge.
- **Honest evidence level:** historic `matches` bookmaker odds do not have exact quote timestamps, and the 2020/21–2021/22 matches appeared in previous exploratory training. Thus later-period replay is **not pristine independent/prospective**. No frozen prospective outcomes were accessed.
- **Research-only safety:** no `.pkl`, new provider calls, research unblinding, Supabase writes, changed thresholds, ROI/CLV/value claims or live production predictions. Product reliability >=100 settled unique exact-model fixtures spanning >=4 months remains frozen. No automatic promotion.
- **Next direction:** test an explicitly preregistered NEW architecture with an independent not-previously-inspected forward period rather than tune to 2019/20, 2020–22, 2023–25 or 2026 already observed historical/product results. Where a market baseline is shown, always identify it as bookmaker-derived, never silently label it AI.

## 2026-10-12 — EPL 1X2 independent historical market-floor research COMPLETED; NO AI UPLIFT

**Research complete on latest verified main** `1f70b8b2ecf381e546a30f456b19313a5cb1cd52` (squash-merged [PR #640](https://github.com/MaksimBlud/football-ai/pull/640), all six exact-head CI checks SUCCESS). Prior [PR #639](https://github.com/MaksimBlud/football-ai/pull/639) created aggregate-only product-vs-market diagnostic.

- **Actual settled product score (diagnostic, not training):** on 29 EPL same exact model predictions 10/29 correct vs 12/29 for bookmaker favorite; model Brier 0.674421 vs no-vig market 0.646360. Split by registration provenance: legacy bootstrap 6/20 vs market 8/20; live_publish 4/9 vs market 4/9. Model top pick HOME 26, DRAW 0, AWAY 3. Not enough evidence to claim model outperforms market, and no prospective contract gates bypassed.
- **Time-separated historical replay using only pre-2025-08 EPL matches**, older than any model's 2026 product deployment: fit 2019/20–2021/22 **N=1140**; validation 2022/23 **N=380**; subsequent held-out 2023/24–2024/25 **N=760**. No-vig market reference: validation Brier **0.573674**, LL **0.965801**, accuracy **56.05%**; heldout Brier **0.556008**, LL **0.939901**, favorite accuracy **56.58%**.
- **Price-temperature + historical-prior correction** selected gamma=1.1 / shrink=0.1 from validation, but FAILED heldout, Brier **0.556902** and LL **0.942372** (both worse than market).
- **Market-anchored multiclass residual model** (as-of previous 5 matches / prior 10 venue games: points, goals, shots-on-target, home/away win rates) evaluated **64 fixed candidates** with training only in 2019/20–2021/22. No candidate beat baseline in BOTH Brier and log loss on validation; best observed Brier **0.574045**, LL **0.966357** vs market **0.573674**, **0.965801**. No candidate qualified to be evaluated for independent adoption.
- **Only verified floor = unmodified no-vig BOOKMAKER estimate**, guaranteed exactly equal to market scores when the SAME valid historical decimal odds are supplied; it is explicitly **NOT AN AI MODEL** and does not show any edge, ROI or market outperformance. `epl_market_floor_v1.py` runs historical read-only regression and outputs fail-closed status `MARKET_FLOOR_ONLY_NO_AI_UPLIFT`. GitHub `tests/test_epl_market_floor_v1.py` asserts frozen chronology, no same-match outcome leakage, no retrospective auto-selection on heldout, no paid calls/writes/model changes. Research note: [EPL_MARKET_FLOOR_V1_20261012.md](research/EPL_MARKET_FLOOR_V1_20261012.md).
- **Important comparison limitation:** historic `matches` odds lack quote timestamps, so that study is not a proven timestamped pre-match or live-prospective advantage. It never read any outcomes from frozen prospective research experiment tables. Existing product reliability gate (same model SHA/league `>=100` settled spanning `>=4` calendar months) remains unchanged.
- **Release status:** research code only, no production `.pkl` changed, no model promotion, no Supabase write, no Odds API request, no site deployment. Research-only code is merged; no new live betting forecast can truthfully be claimed at least as good as market from these tests.
- **Next independent step:** preregister genuine model architecture / calibration alternatives BEFORE a fresh, non-overlapping OOS period and collect permitted market data using existing provider quota/permission and settlement gates. Future comparisons must require both Brier and log loss not worse than same-time no-vig market, with an explicit statistical uncertainty interval; do not tune from the October 2026 29 settled product outcomes, the 2023/24–2024/25 heldout results, or protected prospective experiment targets. Request explicit promotion authorization only after the frozen evaluation gate.

## 2026-10-11 — two bot-created UI draft PRs completed after exact-head CI (06:12 UTC)

**Verified fresh main after code merges:** `2e46579557824e39fa41615897740e76254f89d5`. **Do not conflate interactive merge with unattended scheduled ChatGPT merge.**

- GitHub Actions relay had independently created safe code+test bot-drafts [#622](https://github.com/MaksimBlud/football-ai/pull/622) and [#625](https://github.com/MaksimBlud/football-ai/pull/625), and six required CI jobs had been dispatched and completed on their exact PR heads. #622 later received owner-attributed branch refresh `b1da8d1a0f05a3bbfb53073e7e1671d94ec196e8`, preserving both base and branch changes; exact-head **6/6 CI SUCCESS**, fresh main `3bb5008f39fbe3d52c4608c9f8380cdbfd2348cf`, behind_by=0, mergeable=true. This conversation **interactively** marked #622 ready, rechecked gates, and squash-merged to `6b50cd9b11d229f78f6c1c070182dc2e9506cc85`.
- #625 was now behind main, so interactive ChatGPT built a **no-force, fast-forward**, 2-parent merge commit `765eadb3aeb3b93b7932922aa69a1a09fe9a76ab` from branch head `fee8c33f89271634027b47aa5fd4245341ec1903` plus fresh main `6b50cd9b11d229f78f6c1c070182dc2e9506cc85`, preserving the only two intended UI code/test differences. After another **6/6 green CI on exact new head**, behind_by=0 and unchanged fresh main, interactively marked ready and squash-merged #625 to `2e46579557824e39fa41615897740e76254f89d5`; live GitHub main and both PR.merged confirmed.
- Two hourly **ChatGPT Frontend Builder / Backend Builder** automations remain enabled on the same hourly schedule. Their prompts have been updated to prioritize exact-head safe completion of their own code+test PRs (including github-actions[bot] drafts), requiring an allowlisted product file scope, all SIX exact-head completed SUCCESS CI checks, behind_by=0 relative to freshly read main, mergeable=true, expected_head_sha, and post-merge verification. Research/model and frozen gates remain excluded. **This is a prospective scheduled-autonomy test configuration, not proof of unattended ChatGPT coding/merging.**
- Remaining #609 acceptance: obtain externally attributable proof that an hourly scheduled ChatGPT Builder created real code+tests, and itself completes the safe PR→CI→exact-head merge in an independent scheduled run. No other model API, paid The Odds API, Supabase writes/DDL, production `.pkl` changes or production deployment.

## 2026-10-11 — autonomous bot-created PR and six exact-head CI successes (verified)

**Last verified engineering main:** `b38fe581c229329f5c2a9fc9bfb7b2b608db3d83`. The source PR branch was prepared **interactively**, but creation of its PR and dispatch of its six CI suites were performed autonomously by GitHub Actions, without model or paid API calls.

- [PR #623](https://github.com/MaksimBlud/football-ai/pull/623), commit `b45bcab7937e5b19f63965ebd83f2c29712eb44f` after **7/7 executed green PR checks**, added `workflow_dispatch` + required pinned `expected_head_sha` to six existing required validators (Product, Research, Bundesliga, Ligue1, SerieA, Eredivisie) and added bot-draft-only relay dispatch and resume. The relay's `actions:write` permission is limited to its job; no code push, PR merge, production deploy, fake checks, or permissive human-PR access.
- **Legacy case:** the first post-merge relay [run 38116246423](https://github.com/MaksimBlud/football-ai/actions/runs/38116246423) resumed bot-created [draft #622](https://github.com/MaksimBlud/football-ai/pull/622) at head `6084ecb02dbc1e583fb2451a2471f6780f7d9365` but pinned validation dispatch failed **HTTP 422** because that source branch predated the workflow-dispatch trigger. The draft remains OPEN, UNVALIDATED and UNMERGED. Do not claim CI or auto-rebase it.
- [PR #624](https://github.com/MaksimBlud/football-ai/pull/624), commit `b38fe581c229329f5c2a9fc9bfb7b2b608db3d83` after **7/7 executed green PR checks**, made the relay log only that exact legacy-branch 422, preserve old draft and continue scanning new eligible branches. Unrelated errors continue to fail closed. Main merge is still never automatic.
- The automatic [relay run 38116463938](https://github.com/MaksimBlud/football-ai/actions/runs/38116463938) from the #624 main push **created [draft PR #625](https://github.com/MaksimBlud/football-ai/pull/625)** as `github-actions[bot]`, using real scoped code+test on `dev/ui-z-loading-status-announcement-20261011`, exact head `fee8c33f89271634027b47aa5fd4245341ec1903`. Relay autonomously dispatched real Product [38116479617], Research [38116480690], Bundesliga [38116481867], Ligue1 [38116483184], SerieA [38116484357], Eredivisie [38116486044] workflows; **all SIX reported completed SUCCESS at the exact #625 head**. #625 remains OPEN DRAFT and UNMERGED; no auto-merge claims.
- **Autonomy status:** `SCHEDULED_BRANCH_COMMIT_PARTIAL_EVIDENCE + DETERMINISTIC_BOT_PR_AND_6_CHECK_CI_CONFIRMED`, but **unattended ChatGPT authoring of full code+tests and exact-head PR merge remains UNPROVEN**. Next safe work is resolving the legacy draft #622 via a reviewed update, then deciding any gated merge policy without loosening safety contracts. No paid/model APIs, frozen-outcome peeking, Supabase writes/DDL, production `.pkl` changes or production deployment.

## 2026-10-11 — LIVE autonomous draft PR blocker proven (05:05 UTC)

**Source of truth:** fresh main `f6041ec6317423bc8de9d7fe9acff1909886d571`. **Manual repository Actions permission gate confirmed. No unattended end-to-end autonomy.**

- [PR #618](https://github.com/MaksimBlud/football-ai/pull/618): safe draft-PR relay now tolerates a bounded 0–6-commit `behind_by` drift while keeping strict source+test allowlist, freshness, branch/head/main race gates, no production writes, and **no auto-merge**. Added path-filtered immediate post-merge `push` trigger in addition to hourly `43 * * * *` schedule. Verified **7/7 executed CI successes** plus intentionally skipped on-PR relay job; exact-head squash merge to `3bea6eac0831f7ce9d7a53294df77d5005d981fe`.
- Real automatic push-triggered GitHub Actions [run 38113525560](https://github.com/MaksimBlud/football-ai/actions/runs/38113525560): **10/10 relay unit tests passed**; discovered Frontend agent branch `dev/ui-match-error-focus-20261011-0405` (old original agent commit `93dd5fd4d739441c26d7528848bb70d335a8f606`; modified `static/match.html` plus new `tests/test_match_detail_error_accessibility.py`). **Draft PR creation attempted autonomously and definitively rejected by GitHub: `HTTP 403 GitHub Actions is not permitted to create or approve pull requests`.** No bypass tried. GitHub Actions repository admin must enable **Settings → Actions → General → Workflow permissions → Allow GitHub Actions to create and approve pull requests**. A workflow-created PR might not auto-trigger `pull_request` CI; it is not safe to merge without exact-head green checks.
- [PR #619](https://github.com/MaksimBlud/football-ai/pull/619) **interactive** recovery of agent's UI error-focus code. Added `9137fa8b7414dbfcb277b70446d8881f92e72507` to make required Product PR Validation actually run the new Node-backed accessibility tests; **6/6 green CI**, safe exact-head squash merge, verified fresh main `f6041ec6317423bc8de9d7fe9acff1909886d571`.
- Agent scheduled triggers are enabled, branch-only code commits are observed. **Creating a PR from a scheduled GitHub Actions relay is blocked by repository settings.** Do not claim full autonomy or propose waiting another hourly cycle to solve this administrator permission. No paid/model API, frozen outcomes, Supabase writes/DDL, Vercel production deployment or production `.pkl` changes.

Этот файл — каноническая память проекта между чатами. Source of truth: **fresh GitHub `main` + live Supabase**. Git history хранит полный исторический detail; здесь фиксируются binding rules, действующие contracts/gates, доказанные live facts, существенные решения текущего рабочего дня и официальный execution pointer.

## 2026-10-11 — guarded unattended branch-to-draft-PR handoff installed (04:18 UTC)

**Verified main at implementation merge:** `efa98193af37eeece1d817e55466935b4b956340`. This mechanism was implemented **interactively by ChatGPT**, NOT by an unattended model run. No independent scheduled draft PR has yet been proven.

- [PR #616](https://github.com/MaksimBlud/football-ai/pull/616) safely squash-merged to `efa98193af37eeece1d817e55466935b4b956340`, with **7 executed CI checks successful** at exact PR head `11871712cc2f012e40435670b916b62754b8856f` (the new relay job intentionally skipped on the PR event; this is not a failing check).
- Installed `engineering_pr_relay.py`, `tests/test_engineering_pr_relay.py` (8 passing tests), and `.github/workflows/football-ai-engineering-pr-relay.yml` (`43 * * * *` hourly, plus manual dispatch). Existing read-only heartbeat untouched.
- This is a **deterministic, zero-model-API GitHub Actions** handoff from independently created Builder branches into DRAFT PRs only, not an autonomous coder. Rejects non-fresh/behind-main branches, missing code or tests, out-of-allowlist paths, deletes, excessive diffs, existing PRs, concurrent HEAD races, and old commits. Max one candidate per Frontend and Backend per run. No writes to code/main, no paid API, production .pkl or DB mutations; NEVER auto-merge/deploy.
- Both existing ChatGPT Backend Builder and Frontend Builder hourly tasks were updated **without schedule or enable-state changes** to prioritize finishing incomplete source-plus-tests branches and opening PR before long CI waits.
- **Remaining gates:** on first live GitHub Actions schedule/dispatch, establish whether repository settings allow `GITHUB_TOKEN` PR creation (otherwise log `PR_RELAY_WRITE_BLOCKED`); `GITHUB_TOKEN`-created draft PRs may not trigger `pull_request` CI. Exact-head green CI and protected merge still required. **Unattended ChatGPT code → PR → CI → merge remains UNPROVEN**, see [Issue #609](https://github.com/MaksimBlud/football-ai/issues/609).
- No direct production deployment, model training/promotion, frozen prospective outcome reading, live Supabase changes, or paid Odds API calls occurred.

## 2026-10-11 — recovered scheduled Backend Builder branch / strict kickoff boundary (03:58 UTC)

**Verified current main after code merge:** `a9a04dee8aa6236a2da301d49c1012e111f309df`. [PR #614](https://github.com/MaksimBlud/football-ai/pull/614) merged after **6/6 exact-head CI successes** from head `be5c5a160ef2bb64bf719a0cb6da3c67e9b202ec`.

- During an hourly scheduled-task window, a **branch-only Backend test commit** `98a85c4316374a333605aa31c2b11b3aff8afcef` appeared at 03:39 UTC on `dev/backend-581-kickoff-boundary-20261011`; no PR had been created by that worker. Timestamp/branch proximity is evidence of background work but **the task's full tool log was not available to independently prove invocation attribution**.
- Original commit introduced a failing boundary test: at `now == kickoff`, the public upcoming forecast and bookmaker query should exclude the fixture. The code still used `gte` and the fake PostgREST test adapter lacked `gt`.
- In an **interactive** ChatGPT conversation, committed `6a6de972d30be46d325d38141f0b585db509dcee` to use strict `gt` for both prediction and odds kickoff filters; committed `be5c5a160ef2bb64bf719a0cb6da3c67e9b202ec` adding `gt` fake-query semantics and extra exactly-at-kickoff regression tests. Opened PR #614, verified 6/6 CI, unchanged fresh main, exact PR head, safely squash merged, verified GitHub main `a9a04dee8aa6236a2da301d49c1012e111f309df`.
- Research Scout also wrote branch-only note `578ee8ef04beccca2a4fd5ab6f0fefa7241fa716` at 03:23 UTC: an outcome-free stadium altitude source audit with `IDEA / BLOCKED_BY_SOURCE_AND_MARKET_BASELINE`. It is NOT a confirmed signal and was not merged or promoted.
- The **end-to-end unattended scheduled ChatGPT code → PR → CI → merge remains UNPROVEN**, despite durable branch-only code and Scout documentation. Issue #609 stays open. No model API, paid Odds API, production model changes, Supabase writes/DDL, frozen-outcome reads or production deployment.

## 2026-10-11 — backend 1X2 normalization gate proof (02:10 UTC)

**Verified post-merge main:** `cfe0a499df6f46fddc2f11e67092382caf5fbcc4`. This change was completed **interactively in ChatGPT**, NOT by an unattended hourly task.

- [PR #612](https://github.com/MaksimBlud/football-ai/pull/612) merged safely at exact PR head `58d1ffd1df443298178f8d7ca9045fd4d2a325dd` after **6/6 green CI**; source commit `b3e8c0dcba0c4ab8e60de8b6fbebf0c862ed42e8`, test commit `58d1ffd1df443298178f8d7ca9045fd4d2a325dd`.
- `product_snapshot_store.py` now rejects missing/non-finite/out-of-range/inconsistent 1X2 probabilities before selecting the latest pre-kickoff snapshot, preserving an older valid snapshot. `tests/test_product_snapshot_store.py` covers invalid inputs, preservation, and rounded probabilities. No production model artifacts were changed.
- Live Supabase **read-only** sanity check of recent 60 days: 40 prediction rows, zero missing and zero >0.015 non-normalized 1X2 distributions. No Supabase writes/DDL.
- Connected GitHub schedule event for `Football AI Engineering Checkpoint (No API)` on 2026-10-11 at 01:00 UTC succeeded, but its workflow remains **read-only with zero AI calls and zero code writes**. No attributable autonomous ChatGPT coding PR found at this check; Issue #609 stays OPEN, `AUTONOMY_NOT_PROVEN`.
- No Gemini/Groq/OpenAI model APIs, paid The Odds API requests, production `.pkl` promotion, frozen-outcome peeking, direct-main modification or production deployment.

## 2026-10-11 — real interactive ChatGPT UI development proof (01:53 UTC)

**Verified post-merge main:** `43020bd37667639412e0d296ddf7db2f83a14e93`. This result was completed **interactively in ChatGPT**, NOT by an unattended scheduled task. It must not be counted as scheduled AI autonomy.

- Resumed stranded Frontend Builder branch `dev/ui-match-trust-20261010-1506` with pre-existing commit `77f147b781d2e33ec85778a09c6a5767f3778d75` (originally based on main `96d9a4f8be6cd6fd9f7412603c0695ad48bcf7bb`).
- Added executed-Node regression contract tests to `tests/test_product_ui_contract.py` as `eb6d7b7a1ee7863b0c429111748f3820c7f95579`: quoted bookmaker odds display only with verified pre-kickoff provenance, missing/future/ambiguous market quotes hidden, string odds rejected, missing timezone labelled, keyboard focus/alert semantics.
- [PR #610](https://github.com/MaksimBlud/football-ai/pull/610) passed **6/6 exact-head CI checks** (Eredivisie, Ligue 1, Research, Serie A, Product and Bundesliga). Pre-merge main remained `96d9a4f8be6cd6fd9f7412603c0695ad48bcf7bb`, PR mergeability verified; exact-head squash merged to `43020bd37667639412e0d296ddf7db2f83a14e93`, then confirmed live GitHub main and merged PR state.
- Actual changes: `static/match.html` and `tests/test_product_ui_contract.py`. No production model .pkl, Supabase, paid Odds API, additional model API, direct-main write, frozen prospective outcome reads or deployment.
- Evidence recorded on [Issue #609](https://github.com/MaksimBlud/football-ai/issues/609) and [Issue #582](https://github.com/MaksimBlud/football-ai/issues/582). **Autonomous scheduled ChatGPT code → PR → CI remains unproven**, notwithstanding this successful interactive cycle. Next autonomous task must read fresh main and avoid redoing PR #610.

## 2026-10-10 — no-API GitHub/ChatGPT build proof and state (12:19 UTC)

**Verified main:** `a407d9496eca440cb084e883eefd28b4deadb068`. All changes below were made through connected GitHub in an interactive ChatGPT session; do **not** attribute them to a scheduled autonomous AI worker.

- PR [#603](https://github.com/MaksimBlud/football-ai/pull/603) merged as `7ee3c5c606d07d2c2ce7f56b03bd76a8df1c2b06`. Installed an engineering GitHub Action plus strict write-scope guard/tests. The original action called Gemini and was **not** a viable zero-API autonomous coding worker.
- PR [#598](https://github.com/MaksimBlud/football-ai/pull/598) merged as `1334c5876150015237f0f5ff1b3d46af38ebd0a7` after six required CI successes: snapshot as-of timestamp DB filters, matching provider event identity/fixture kickoff, pricing sanity, and fail-closed saturation. No automatic DB DDL or .pkl promotion.
- PR [#604](https://github.com/MaksimBlud/football-ai/pull/604) merged as `12aed7dbe65201c93cd6c89d08c261b43833444e` after six required CI successes: match-page snapshot timestamp/provenance and explicit unavailable/ambiguous market states.
- PR [#605](https://github.com/MaksimBlud/football-ai/pull/605) merged as `13275ad9cbe2061a357f22b96a8fa85223b18073` after required CI: removed the Gemini API dependency. `.github/workflows/football-ai-engineering-autopilot.yml` is now an **hourly read-only GitHub engineering checkpoint** (cron minute 17) that reports main SHA, engineering issues, and open PRs. It never invokes an AI model or writes code. It does **not** wake this ChatGPT conversation.
- PR [#606](https://github.com/MaksimBlud/football-ai/pull/606) merged as `c9cc29f7c2aa8f1b420b08078671c56b01cf2c98` after 6/6 CI: homepage verifies backend market timestamps and pre-kickoff identity; unverified prices/value signals are hidden, with mobile/desktop UI and Node-backed tests.
- PR [#607](https://github.com/MaksimBlud/football-ai/pull/607) merged as `a407d9496eca440cb084e883eefd28b4deadb068` after 6/6 CI: independent keyless EPL fixture **schedule-only** endpoint and responsive fallback if model feed has no forecasts; official published matchweek-6 fallback automatically expires. No synthetic AI forecast or bookmaker quote. Superseded draft PR [#599](https://github.com/MaksimBlud/football-ai/pull/599) closed, not merged.
- Independent GitHub checkpoint's **pull_request** validation job succeeded, but **first schedule-triggered execution remains unverified** at this checkpoint. Do not infer successful hourly operation from a CI event.
- Existing ChatGPT Backend Builder, Frontend Builder, Research Brain and Signal Scout hourly tasks are configured, but the prior task self-disable/recovery pattern means **end-to-end unattended ChatGPT coding is still not proven stable**. A green GitHub heartbeat without SHA/PR created by an AI worker is **not** autonomous development.
- No new Gemini/Groq/OpenAI model APIs were configured or called in this work. No paid Odds API request, Supabase write/DDL, research frozen-outcome read, production .pkl change or production Vercel deployment was performed. Production Vercel site still requires a separately authorised promotion to include new main commits.

**Next execution pointer:** verify a **schedule** event for the no-API GitHub checkpoint (not merely PR CI), continue regression-tested engineering/research work with explicit PR/CI evidence, confirm old #599 is not reused, review stale PRs, and obtain **new explicit user permission** before any production deploy. Without a separate model service or always-on local model, GitHub alone cannot awaken consumer ChatGPT for autonomous code generation; never claim that this gap is solved.

---

## Правила работы

- Repo: `MaksimBlud/football-ai`, default branch `main`.
- Существенный change: fresh main -> isolated branch -> tests -> PR -> полный required CI -> fresh-main compare -> exact-head merge -> post-merge/live proof -> continuity-only update.
- Production `.pkl` нельзя менять как побочный эффект research/training. Training/research != production promotion. Automatic model promotion запрещён.
- Не делать mass-clean/reset/mass-format и не перетирать параллельные изменения.
- Frozen/preregistered research contracts нельзя ослаблять задним числом; prospective outcomes нельзя читать до разрешённого gate.
- Paid provider calls остаются manual-only и требуют explicit permission; сначала использовать zero-cost/read-only proof.
- Реальные дефекты закрывать regression-тестами. Fail-closed red нельзя искусственно превращать в green.
- Point-in-time history нельзя реконструировать ретроспективно, если durable source её не сохранил.
- Forecast, value, bet decision и portfolio exposure — разные сущности и не подменяют друг друга.
- Unsupported markets/results нельзя синтезировать ради полноты UI.

---

# Research state

## `ALL_LEAGUES_MARKET_ONLY_V1_1` — FROZEN / SAMPLE_CLOSED / COLLECT, DON'T PEEK

- Freeze: `2026-09-12T02:04:34Z`; first seed kickoff: `2026-09-12T12:00:00Z`.
- Frozen seed: exact `127` immutable keys across 8 leagues.
- Gate: минимум `100` eligible events **в каждой** лиге + минимум `4` distinct UTC kickoff months **в каждой** лиге; все 8 проходят одновременно.
- Primary sample = deterministic prefix by kickoff/event/key; outcomes закрыты минимум до 24h после latest primary-prefix kickoff.
- Interim outcome peeking, threshold search, subgroup selection и performance-based optional stopping запрещены.
- Primary metrics после открытия gate: multiclass log loss + multiclass Brier; secondary: argmax accuracy; report per league + pooled micro + unweighted league macro.
- До gate разрешены только outcome-blind health/identity/completeness checks и frozen future-only capture.

## `EPL_AI_MARKET_PAIR_V1` — SEPARATE FROZEN EPL EXPERIMENT

- Не смешивать с eight-league MARKET_ONLY cohort и не backfill product rows как research evidence.
- Production EPL model нельзя переносить на другие лиги ради ускорения sample.
- Product bootstrap использует durable paired-AI outputs, но не меняет frozen membership/gates.
- Frozen model artifact SHA: `1e516fe91420fdc2d6479e9fb92b005c4a0c75c7f0f217493dd6b27fd64d99a5`.

## Historical corners — CLOSED / STOP RULE

`CORNERS10` остаётся полезным football-only signal для 1X2, но не доказательством качества corner-total prediction. Historical corner-total V1–V4 не переоткрывать на тех же данных без independent evidence.

---

# Signal Discovery 2026-09-13 — BLOCKS 1–7 COMPLETE / RESEARCH-ONLY

Этот bounded historical pass завершён полностью. Он **не заменяет P0–P4 anti-jump strategy, не меняет frozen cohorts, не открывает prospective outcomes и не разрешает Candidate V2/production promotion**.

Общая методология:
- existing Historical Football Signal Lab reused; no second incompatible framework;
- Football-Data seasons `2016-2017` through `2025-2026`, EPL + La Liga + Serie A, `11,400` historical fixtures total;
- expanding-season walk-forward: first 3 seasons train, next season test, then expand; 7 evaluated seasons per league;
- feature/capability contracts fixed before reading each new result;
- no post-result window/threshold/combination search;
- point-in-time feature construction only; regression contracts protect current-match leakage;
- performance candidates separated football-only quality from incremental value beyond `MARKET_MODEL`;
- unsupported lineup/tactical/xG inputs fail closed instead of being fabricated;
- no frozen prospective outcome reads, no Supabase writes, no paid-provider calls, no training/promotion;
- production `.pkl` hashes remained unchanged through full historical runs.

### Block 1 — `TEAM_STRENGTH_TRAJECTORY_V1`

Status: **FOOTBALL-ONLY STRONG / MARKET-INCREMENTAL NOT PROVEN**.

Fixed signals: pre-match Elo level difference; five-prior-match Elo trajectory difference; five-prior-match performance-vs-Elo-expectation residual difference.

Vs `CORNERS10`:
- EPL: accuracy `+0.003759`, Brier `-0.010168`, log loss `-0.012839`; Brier wins `7/7`, log-loss wins `6/7`;
- La Liga: accuracy `+0.018421`, Brier `-0.012917`, log loss `-0.016970`; Brier/log-loss wins `7/7`;
- Serie A: accuracy `+0.007895`, Brier `-0.009481`, log loss `-0.013597`; Brier/log-loss wins `7/7`.

Vs `MARKET_MODEL`:
- EPL Brier `+0.000235`, log loss `+0.000741`;
- La Liga Brier `+0.000092`, log loss `+0.000356`;
- Serie A Brier `-0.000435`, log loss `-0.000412`.

Decision: retain as a promising portable football-only candidate; no production/prospective insertion without a new allowed contract.

PR #291: head `0c0332555bcf30af931ad3083ff8ce75e80d254d`; run `34747661915`; artifact `10315155019`; exact-head merge `174775e5f80710aac36aa492b065ab6b1bc25ceb`.

### Block 2 — `REST_CONGESTION_V1`

Status: **NEGATIVE / CLOSED**.

These are league-schedule proxies, not full physical congestion because the source does not contain complete cup/Europe/travel calendars.

Fixed signals: relative rest days; relative prior-7-day league match count; relative prior-14-day league match count.

Vs `CORNERS10`: EPL Brier/logloss `+0.002043/+0.005107`; La Liga `+0.000933/+0.001509`; Serie A `+0.002033/+0.013757`.

Vs `MARKET_MODEL`: EPL `+0.002429/+0.007620`; La Liga `+0.001607/+0.002576`; Serie A `+0.002104/+0.015254`.

Decision: exact V1 is closed. Do not tune alternative windows/thresholds on the same sample. Reopen only with independent richer schedule evidence or genuinely new hypothesis.

PR #292: head `a5467159b7baae1872277180e2677b5a54c61c44`; run `34747790372`; artifact `10314692143`; exact-head merge `0eda74a2bc9dd5a0bbd8246add263b26ca79edd2`.

### Block 3 — `SHOT_QUALITY_PROXY_V1`

Status: **FOOTBALL-ONLY PROMISING / MARKET-INCREMENTAL NEGATIVE; TRUE xG SEPARATE**.

The real 30 downloaded season files contain shots/shots-on-target but no detected true-xG pair. Shots/SOT are therefore a proxy and must never be called xG.

PRIMARY EPL + La Liga vs `CORNERS10`:
- EPL: accuracy `-0.003008`, Brier `-0.001493`, log loss `-0.001770`; Brier/log-loss wins `5/7`;
- La Liga: accuracy `+0.001880`, Brier `-0.004266`, log loss `-0.006725`; wins `7/7`.

PRIMARY vs `MARKET_MODEL`:
- EPL: accuracy `-0.004511`, Brier `+0.002504`, log loss `+0.004006`;
- La Liga: accuracy `+0.003383`, Brier `+0.001169`, log loss `+0.001616`.

Serie A remains sensitivity-only due source shots-definition caveat.

Decision: retain as football-only research evidence; market-incremental negative; no same-sample feature/window search. True xG remains separate data-source gate.

PR #293: head `e3252edbbda71b975b65f01d8c20b268b134d534`; run `34747980991`; artifact `10315020904`; exact-head merge `2dfc375d51a6d0c825597c1280b77d5120c0bd00`.

### Block 4 — `LINEUP_STRENGTH_CAPABILITY_V1`

Status: **DATA_GAP / FAIL-CLOSED**.

Current source lacks supported point-in-time lineup/player-strength inputs. Generic team aggregates such as `TeamStrength` are explicitly forbidden as substitutes for lineup strength. A future experiment requires identifiable XI/lineup data, explicit player/lineup value and pre-kickoff temporal provenance.

PR #295: head `ee3f765f4afa934d556451be7097dc0a2bc50494`; historical run `34750466337`, job `103705987342`; all required CI + `.pkl` guard green; merge `c6872f5fe244fb4c42175e513d7bf6be97e69dfc`.

### Block 5 — `TACTICAL_MATCHUP_CAPABILITY_V1`

Status: **DATA_GAP / FAIL-CLOSED**.

Shots/corners/fouls/cards remain team-stat proxies and are not relabeled tactical data. A tactical experiment requires explicit tactical context such as formation, possession/passing structure or pressing fields plus point-in-time provenance.

PR #296: head `b26ae4b59a94657180553a883fc22d5f430ce9dc`; historical run `34750626439`; all required CI green; merge `c33fc73d7ed78a1e50403315d22cb42a325290bd`.

### Block 6 — `TRUE_XG_CAPABILITY_V1`

Status: **DATA_GAP / FAIL-CLOSED**.

True-xG experiment requires a genuine paired home/away xG schema plus temporal provenance. Shots/SOT are never synthesized into xG; a partial xG schema also fails closed.

PR #297: head `7e8cfbb3a5c1b9ca4d374ab4b814c83f53e2da1e`; historical run `34750911202`, job `103707181172`; full lab + production-hash guard green; merge `f9dcf4576164fb92b41fb7ce3dce39d1b1d69c43`.

### Block 7 — `TRAJECTORY_SHOT_INTERACTIONS_V1`

Status: **NEGATIVE / CLOSED**.

This was a bounded interaction test. Baseline already contained full Trajectory + Shot Quality main effects. Candidate added only two fixed predeclared moderation terms; `REST_CONGESTION_V1` was excluded because it was already closed.

PRIMARY incremental deltas, positive = worse:
- EPL vs football main-effect baseline: Brier `+0.000481`, log loss `+0.000745`;
- EPL vs market + main-effect baseline: Brier `+0.000334`, log loss `+0.000515`;
- La Liga vs football main-effect baseline: Brier `+0.001188`, log loss `+0.001955`;
- La Liga vs market + main-effect baseline: Brier `+0.000899`, log loss `+0.001462`.

Decision: exact interaction hypothesis closed. No same-sample interaction mining/retuning.

PR #298: all required CI + Historical Signal Interactions + production-hash guard green; exact-head merge `63623a30441725247ba1092ec783e6b55667f174`.

Continuity closure for blocks 4–7: PR #299, documentation-only head `79d193c0a80e30fb96c975651d9a072f46cb4daa`, all six validations green, merge `d5a82c6d684f08a94d6406f3849cfeccd9f4f425`.

### Signal Discovery synthesis

- strongest new football-only result: `TEAM_STRENGTH_TRAJECTORY_V1`;
- `SHOT_QUALITY_PROXY_V1`: smaller but directionally useful football-only evidence;
- neither proved robust historical incremental superiority over bookmaker market;
- league-only Rest/Congestion exact V1 is negative/closed;
- Lineup Strength, Tactical Matchup and True xG are current-source capability gates, not fabricated negative performance results;
- fixed trajectory × shot-quality interaction is negative/closed;
- no new prospective cohort created; no frozen membership changed; Candidate V2/model promotion stays closed until existing evidence gates permit a new separately preregistered decision.

---

# Product state / contracts

Binding invariant: **forecast != value != bet != portfolio position**.

Current market maturity:
- EPL / 1X2 = `OPERATIONAL`;
- EPL / Total Goals = `PROVISIONAL` / model-only;
- EPL / Handicap = `RESEARCH_ONLY`;
- EPL / Corners Total = `RESEARCH_ONLY`;
- `bet_decision = no_bet` in Decision Framework v1.

Durable product path:
`immutable prediction snapshot -> Supabase -> independent odds join by provider event_id -> server contract -> UI/API`.

Last proven live state before the current deployment block:
- product prediction snapshots = `20`, duplicate provider event IDs = `0`;
- future EPL product coverage = `13/13` at last live product proof;
- lifecycle = `20 PREDICTION_REGISTERED / 7 MARKET_OBSERVED / 7 SETTLED = 34` rows;
- duplicate lifecycle event keys = `0`;
- settled exact-scope reliability sample = `7`, all EPL and exact frozen model SHA;
- reliability state = `ACCUMULATING_SAMPLE / INCONCLUSIVE`; required gate remains >=`100` settled exact-scope predictions + >=`4` kickoff months;
- descriptive tiny-sample metrics: accuracy `1/7`, mean multiclass Brier `0.8476987182`, mean log loss `1.3455261760`; these are not a promotion/reliability verdict;
- Portfolio/Risk v1 remains structural-only; zero actionable positions at last proof; no staking/Kelly/bankroll policy;
- new scopes can automatically reach at most `REVIEWABLE`; `OPERATIONAL` requires explicit approval.

## Product Operational Automation v1 — LIVE RUNTIME / IDEMPOTENCY PROVEN

- workflow cadence `37 */2 * * *` plus manual dispatch;
- private Supabase append-only path only;
- no paid-provider call, model inference/training/promotion, frozen research target read, bet or stake;
- first-prediction-only revision guard prevents repeated forecasts of one fixture from inflating evidence;
- lifecycle reads paginated; >5000-row regression exists.

Implementation PR #286: head `66a42a559f792d4f2d6fd187509c1b521c947f84`; six required CI green; merge `680ce8a694f6f49dd83452f0e3c776593c70a5e2`.

Bounded runtime bootstrap PR #288: exact head `2c75d1470ba0e28bbfa8a88dd565e41d47daa9ce`; path-scoped workflow push only; merge `182f0fc0a3fbd0e392b08a3c77f8579ae7b61ebd`.

First real runtime run `34745945144`, first job `103693795481`: exact main checkout, private credential contract passed, appended exactly `2 MARKET_OBSERVED + 7 SETTLED`, product snapshots `0`, no paid/model/betting actions. Same run rerun job `103693963665` applied `0/0`, proving idempotency.

Cleanup PR #289 removed its temporary push bootstrap and merged as `26608134c1cb68a6ce68da5d8c3c304870d88f4c`.

---

# Exact-main Vercel deployment — CONTRACT MERGED / EXECUTION BLOCKED BY MISSING SECRET

Target Vercel project:
- project name `football-ai-real-epl-snapshot`;
- project ID `prj_lXttnTmlPncJPn2nKGSlid2vaxvg`;
- team ID `team_EDncljUUtFDTumz5hYleW8R3`;
- public alias `https://football-ai-real-epl-snapshot.vercel.app`;
- Vercel project is not Git-linked (`link=null`).

Previous public/runtime audit established that the deployed site lagged repository main. The connector's generic deployment action did not expose a safe repository+exact-SHA source contract, so a blind no-arg deploy was deliberately rejected.

## Real repository web contract

The actual Vercel runtime in fresh main is:
- `pyproject.toml`: `[tool.vercel] entrypoint = "web_app:app"`;
- `vercel.json`: function `web_app.py`;
- public routes: `/`, `/match`, `/health`, `/product-market-view`, `/portfolio-risk-view`, `/production-readiness-view`, `/product-market-view/{match_id}`.

Important correction: earlier provisional smoke planning referenced `/api/product/markets`, `/api/product/reliability`, `/api/product/portfolio`, `/api/product/readiness`. Those are **not** the current `web_app.py` routes and must not be used as canonical deployment smoke targets.

## PR #300 — exact-main deployment proof contract

Branch: `ops/exact-main-vercel-deploy`, based on `d5a82c6d684f08a94d6406f3849cfeccd9f4f425`.

Final tested head: `9ec514a55105e13c2fb9c8437921fc6bb78a1ff0`.

Changes:
- dependency-free `deployment_identity.py` reads explicit `DEPLOYMENT_GIT_SHA`, falls back to `VERCEL_GIT_COMMIT_SHA`, otherwise `unknown`;
- `/health` now includes `deployment_git_sha` without changing model/product semantics;
- new regression `tests/test_exact_main_vercel_deployment.py`;
- Product PR Validation runs the deployment regression;
- `.github/workflows/exact-main-vercel-deploy.yml` stages a Production-environment build with `vercel deploy --prod --skip-domain`, injects exact source SHA, validates staged `/health`, real product routes, rechecks `origin/main`, promotes only after proof, then verifies the public alias;
- workflow has no Odds API or Supabase write credentials and cannot train/infer/promote a model.

First PR CI attempt on head `4005ef26c028ae2e20a05518c9ef7ad24f1d1d02` found a real test-environment issue: new test imported `web_app`, while Product PR Validation intentionally installs only `pytest`; job `103734328113` failed with missing FastAPI. Fix moved source identity into dependency-free `deployment_identity.py` and tested that helper directly while source-checking the `web_app.py` wiring.

Final head `9ec514a55105e13c2fb9c8437921fc6bb78a1ff0` passed all six required PR workflows:
- Product PR Validation run `34761449717` — success;
- Research PR Validation run `34761449740` — success, including production `.pkl` guard;
- Serie A PR Validation run `34761449723` — success;
- Bundesliga PR Validation run `34761449746` — success;
- Ligue 1 PR Validation run `34761449741` — success;
- Eredivisie PR Validation run `34761449756` — success.

Because the connected GitHub execution surface cannot create a `workflow_dispatch` run, PR #300 uses the previously proven bounded bootstrap pattern: `push` on `main` **only when `.github/workflows/exact-main-vercel-deploy.yml` itself changes**. There is no schedule or PR deploy trigger; ordinary product/research commits do not auto-deploy.

Fresh-main before merge remained exact base `d5a82c6d684f08a94d6406f3849cfeccd9f4f425`. PR #300 was exact-head merged as:

`4e2e8d5848d07ef6ba924e669833f20d807ddd32`

## First real exact-main deployment attempt

Bounded merge trigger created:
- workflow `Exact Main Vercel Deployment`;
- run ID `34761518406`, run number `1`, event `push`;
- exact head/source SHA `4e2e8d5848d07ef6ba924e669833f20d807ddd32`;
- job ID `103735079637`.

Runtime proof:
- checkout succeeded on exact `main` SHA `4e2e8d5848d07ef6ba924e669833f20d807ddd32`;
- `Capture exact main source identity` succeeded;
- `Check Vercel credential contract` failed explicitly with `VERCEL_TOKEN is not configured`;
- Actions environment showed `VERCEL_TOKEN` empty; no secret value was exposed;
- Vercel CLI installation, settings pull, staged deploy, staged SHA smoke, product smoke, main recheck, promotion and public-production verification were all **skipped**;
- therefore **no Vercel deployment or production alias change occurred**;
- no paid provider, Supabase write, model inference/training/model promotion, bet or stake occurred.

This converts the former deployment uncertainty into a concrete infrastructure gate:

**`EXACT_MAIN_DEPLOYMENT = BLOCKED_BY_MISSING_GITHUB_ACTIONS_SECRET(VERCEL_TOKEN)`**.

Do not claim exact-main is live until this secret exists and the workflow completes staged SHA proof + product smoke + promotion + public SHA proof.

## Post-merge public runtime proof — 2026-09-13 14:17 UTC

After continuity PR #301 merged, a new read-only verification was performed against both Vercel deployment metadata and the public production alias:
- current GitHub `main` after PR #301 = `142bfd1d1d0604cbf7b92f15909a243639f5c8a9`;
- Vercel deployment listing from `2026-09-13T14:00:00Z` onward returned `0` deployments, consistent with the fail-closed credential stop;
- public `/health` returned HTTP `200` but exposed only `status`, `mode`, `credential_mode`, and `match_identity`; the new `deployment_git_sha` field from PR #300 is absent;
- public `/product-market-view` returned HTTP `200` and still serves the older product-market contract;
- public `/portfolio-risk-view` returned HTTP `404`;
- public `/production-readiness-view` returned HTTP `404`.

Therefore the public alias is not merely unproven: these route/health observations positively demonstrate that it is **not running the PR #300 exact-main runtime contract**. No deployment was created by this post-check and production remained unchanged.

---

# Durable PR reference — 2026-09-13

Product/runtime chain: #267–#277 foundation/live pipeline; #278 Decision Framework; #279 Lifecycle; #280 lifecycle security hardening; #281 Reliability; #282 Portfolio/Risk; #283 continuity correction; #284 Production Readiness; #286 Operational Automation; #287 pre-runtime continuity; #288 runtime bootstrap; #289 bootstrap cleanup; #300 exact-main Vercel deployment contract.

Signal discovery chain: #291 `TEAM_STRENGTH_TRAJECTORY_V1`; #292 `REST_CONGESTION_V1`; #293 `SHOT_QUALITY_PROXY_V1`; #294 blocks 1–3 continuity; #295 Lineup capability; #296 Tactical capability; #297 True xG capability; #298 fixed interactions; #299 blocks 4–7 continuity.

Continuity chain: #301 records the exact-main deployment blocker and execution pointer; the current continuity-only follow-up records the post-merge public runtime proof.

All substantive PRs were required to pass their applicable Product/Research/league CI and production artifact guards before exact-head merge.

---

# Current checkpoint

- Latest substantive repository change: PR #300 merge `4e2e8d5848d07ef6ba924e669833f20d807ddd32`; latest merged continuity checkpoint before this follow-up: PR #301 merge `142bfd1d1d0604cbf7b92f15909a243639f5c8a9`.
- Production `.pkl` state was not changed by Signal Discovery or deployment work.
- Signal Discovery blocks 1–7: **COMPLETE** with stop-rules above.
- Frozen V1.1 and EPL paired-AI outcome gates remain closed; no-peek remains binding.
- Product snapshots/lifecycle/reliability last proven state remains `20` snapshots, `34` lifecycle events (`20/7/7`), `7` exact-scope settled, `ACCUMULATING_SAMPLE / INCONCLUSIVE`.
- Readiness remains EPL 1X2 operational; goals provisional; handicap/corners research-only.
- Exact-main deployment contract is merged and CI-proven, but production deploy is **not complete** because `VERCEL_TOKEN` is missing from GitHub Actions.
- Public production is positively proven to lag PR #300: `/health` lacks `deployment_git_sha`, `/product-market-view` is `200`, while `/portfolio-risk-view` and `/production-readiness-view` are `404`; no Vercel deployments appeared after `14:00 UTC` during the deployment attempt window.

# Текущий execution pointer

## Research

- `ALL_LEAGUES_MARKET_ONLY_V1_1`: **COLLECT, DON'T PEEK / SAMPLE_CLOSED**.
- `EPL_AI_MARKET_PAIR_V1`: separate frozen experiment; no cohort inference from product bootstrap.
- Any paid refresh remains a separate manual gate.
- Candidate V2/model promotion remains closed.
- No same-sample reopening of closed Rest/Interaction/Corner-total hypotheses.
- Lineup/Tactical/True-xG wait for genuinely supported point-in-time data sources and new preregistered contracts.

## Product — immediate next action

1. **Provision GitHub Actions secret `VERCEL_TOKEN` with access to the known Vercel team/project.** This is now the only proven blocker to the exact-main deploy workflow.
2. Rerun `Exact Main Vercel Deployment` on current `main` (prefer `workflow_dispatch`; the path-scoped push remains only a bounded bootstrap mechanism).
3. Require staged `/health.deployment_git_sha == current GitHub main SHA`.
4. Require staged smoke success for `/product-market-view`, `/portfolio-risk-view`, `/production-readiness-view`.
5. Recheck that `main` did not move before `vercel promote`.
6. Promote only the verified staged deployment and repeat public `/`, `/health` and three product-route checks; exact production SHA must match current GitHub main.
7. After exact-main live proof, close this deployment block in continuity and proceed to **Total Goals readiness** as the next product expansion block.

Do **not** jump to Total Goals activation while exact-main public deployment remains blocked/unproven. Goal total work starts only after the deployment gate above is closed, unless a future explicitly approved roadmap change says otherwise.

---

# Research cycle 2026-09-14/15 — OPENED EVIDENCE + MARKET_ANCHOR_1X2_V1

Этот раздел **суперседит устаревший research checkpoint выше**, где EPL outcome gate ещё считался полностью закрытым. Старую запись оставляем как исторический audit trail.

## Eval43 cross-league replay — PR #322 / #323

PR #322 froze deterministic mature `43`-event evaluation cohort from the 47-event point-in-time replay; four not-yet-mature identities remained rollover. Merge: `23b86b03e0af66adf7ace06a87718373b8a18982`.

PR #323 recorded the allowed Eval43 outcome join and fixed pooled metrics; merge: `28b7a4a3bf02e1cf13c0ca21b2dc53901413e68f`.

Canonical report: `experiments/point_in_time_cross_league_replay_v1_eval43_report.json`.

Eval43, `n=43`:
- AI Brier `0.6125651124394431` vs Market `0.5975406259362642`; delta `+0.015024486503178891` — AI worse.
- AI LogLoss `1.0249478419454585` vs Market `0.9958508866152331`; delta `+0.029096955330225382` — AI worse.
- AI accuracy `17/43 = 39.53%`; Market `21/43 = 48.84%`.
- top-1 disagreements `10`: AI correct / market wrong `0`; market correct / AI wrong `4`; both wrong `6`.
- formal status `WARNING`; `bet_decision = NO_BET`.

League deltas, AI-Market:
- Bundesliga: Brier `+0.0291226809`, LogLoss `+0.0440517904`;
- Eredivisie: `+0.0114017352`, `+0.0316031669`;
- La Liga: `+0.0760267328`, `+0.1229242526`;
- Ligue 1: `+0.0074269370`, `+0.0232138378`;
- Serie A: Brier `-0.0671068156`, LogLoss `-0.1064237240` — the only positive league slice, too small for a standalone claim.

Eval43 remains valid research evidence; it was **not retired**. Do not repeat the earlier transient claim that PR #324 invalidated its identity contract.

## EPL early exploratory 11 — PR #324

Under explicit user authorization, `11` already-settled prospective EPL paired-AI outcomes were opened early. PR #324 merge: `57cace46bcf61557837a8235f1239b06813f39eb`.

Canonical report: `experiments/epl_ai_market_pair_v1_early_interim_11_report.json`.

Exact exploratory metrics, `n=11`:
- AI Brier `0.7387143340906316` vs Market `0.7153976428033418`; delta `+0.023316691287289748`.
- AI LogLoss `1.1913041652574738` vs Market `1.1545062906860382`; delta `+0.036797874571435685`.
- AI accuracy `2/11 = 18.18%`; Market `4/11 = 36.36%`.
- top-1 disagreements `2`; AI wins `0`, market wins `2`.
- `bet_decision = NO_BET`.

The predictions themselves were genuinely frozen pre-outcome, but opening these outcomes before the original `2026-11-01T12:16:54.672903Z` gate means the old pristine 100-match EPL primary no-peek claim is **no longer available**. Do not present the 11 as a completed primary experiment and do not silently restore the old no-peek claim.

## Architectural diagnosis

Production `football_model_xgboost_elo.pkl` consumes bookmaker odds as ordinary model features together with football state. It therefore has no structural obligation to preserve bookmaker probabilities as a strong prior and can arbitrarily deform them. The 43-event replay and 11-event EPL exploratory evidence both showed the same practical failure mode: current AI probabilities were worse than market on Brier, LogLoss and top-1 accuracy.

This motivated a new architecture rather than another unconstrained `market + features -> classifier` refit.

## `MARKET_ANCHOR_1X2_V1` — historical temporal OOT / research-only

PR #325 branch: `research/market-anchor-1x2-v1`, created from exact main `57cace46bcf61557837a8235f1239b06813f39eb`.

Final exact tested head: `ace9d9f346c78a1532b5956913fafe9c4bfb3ba5`.
Exact-head merge: `5a818b0babf013d79227a78f3e62237e85c3d16f`.
All 8 final head checks completed without failure; production artifact guards stayed green.

Architecture:
- mandatory prior = de-vigged market H/D/A distribution `m`;
- football-only residual logits `r(x)`;
- candidate `p = softmax(log(m) + lambda * r(x))`;
- `lambda = 0` is exact market identity, not an approximation;
- regularized residual uses football-only state; market is an offset, not a trainable football feature;
- fixed feature variants: `FORM`, `FORM_GOALS`, `FORM_GOALS_CORNERS`, `ALL_FOOTBALL`;
- fixed lambda grid: `[0.0, 0.10, 0.25, 0.50, 0.75, 1.0]`;
- train `2016-2017..2023-2024`;
- validation `2024-2025`;
- untouched final OOT `2025-2026`;
- opened September 2026 outcomes are excluded from train, selection and final OOT;
- within each league, non-zero residual is admissible on validation only if it improves **both** Brier and LogLoss; otherwise exact market fallback;
- pooled final OOT accepts residual only if both Brier and LogLoss beat market; otherwise active output is exact market.

Canonical frozen OOT report: `experiments/market_anchor_1x2_v1_report.json`.
First fixed OOT run: `34917928502`; artifact `10376584443`; digest `sha256:d015b35f305fe934e99559184425ec3b69f165e1f85e57294eddb5a06b771746`.

Untouched 2025-2026 pooled OOT, `n=1140`:
- Market Brier `0.588996235405689`; active candidate `0.5886577613918851`; delta `-0.0003384740138039355`.
- Market LogLoss `0.9881046787642729`; active candidate `0.9877190854806019`; delta `-0.0003855932836709375`.
- Market accuracy `52.63%`; active candidate `52.72%`.
- formal V1 gate: `residual_accepted = true`, `active_mode = RESIDUAL`.

League selection remained fail-closed:
- EPL: `MARKET`, `lambda=0`; exact market equality on final OOT.
- La Liga: `MARKET`, `lambda=0`; exact market equality on final OOT.
- Serie A: `ALL_FOOTBALL`, `lambda=1.0`; `n=380`; Brier `0.5844386773 -> 0.5834232552`, delta `-0.0010154220`; LogLoss `0.9821022022 -> 0.9809454224`, delta `-0.0011567799`; accuracy `53.95% -> 54.21%`.

Interpretation: the new architecture reached the user's minimum in a defensible structural sense — where incremental football signal is not proven, the active candidate falls back to exact market rather than degrading it. The pooled untouched V1 sign is also slightly positive, but the magnitude is small and **does not authorize production promotion**.

## V1 robustness — corrected post-selection diagnostic

A real implementation defect was found during robustness work: an initial diagnostic version would have refit the final Serie A model using validation 2024-2025, while frozen V1 final OOT used training only through 2023-2024. That path was rejected before being treated as authoritative. Regression tests now explicitly require the frozen split and prohibit validation from entering final refit.

Corrected robustness run: `34918346551`; job `104220736279`; artifact `10377595106`; digest `sha256:56ebad616726e6c3f690a4b2c05949e4a5971d1a3a60d828bf65bb054b9b4734`.
Canonical report: `experiments/market_anchor_1x2_v1_robustness_report.json`.

Exact frozen Serie A OOT (`n=380`):
- Brier mean delta `-0.0010154220414116213`; paired bootstrap 95% CI `[-0.005165043497376611, +0.003236877119355216]`; bootstrap probability better than market `0.6831`.
- LogLoss mean delta `-0.0011567798510132698`; 95% CI `[-0.008068947941734678, +0.006038957657259541]`; probability better than market `0.6317`.
- candidate beats market per-match on Brier in `53.68%` and LogLoss in `57.63%` of fixtures.
- fixed post-selection configuration wins both metrics in only `2/6` earlier retrospective seasons.

Therefore V1's formal historical OOT acceptance remains true, but persistent superiority is **not robustly proven**: both uncertainty intervals cross zero and historical season stability is weak. Status stays research/shadow only, `NO_BET`, **NO PRODUCTION PROMOTION**.

## Freeze/safety hardening in PR #325

- `market_anchor_1x2_v1_freeze_guard.py` compares the complete frozen JSON structure and all non-floats exactly; finite floats may drift only within `1e-12` to avoid false failures from platform/library last-bit differences.
- Separate regression tests cover the freeze guard.
- Corrected robustness is cross-checked against the exact frozen Serie A V1 sample/training split.
- Dedicated workflows snapshot production `.pkl` hashes before/after and fail on any change.
- No paid Odds API calls, no Supabase writes, no model promotion, no bet/stake action occurred in this research block.

---

# Current checkpoint — 2026-09-15 (supersedes the stale checkpoint above)

- Current substantive `main` after PR #325 = `5a818b0babf013d79227a78f3e62237e85c3d16f`.
- Production `.pkl` artifacts remain unchanged by Eval43, EPL exploratory read, MARKET_ANCHOR V1 and robustness work.
- Existing production XGBoost is **not** considered proven competitive with the market; opened 43-event replay and 11-event EPL exploratory evidence both favor market.
- `MARKET_ANCHOR_1X2_V1` is the new research baseline architecture: exact market fallback by construction; historical OOT residual edge is positive but small and not robust enough for production.
- EPL old pristine 100-match primary no-peek claim is no longer available after the authorized early 11-outcome read. Do not claim otherwise.
- `ALL_LEAGUES_MARKET_ONLY_V1_1` remains a separate frozen collect/don't-peek experiment; its binding gate must not be weakened.
- Product/deployment facts from the 2026-09-13 section remain unchanged unless separately re-verified; this research cycle did not deploy or promote a model.

# Текущий execution pointer — research

1. **Do not retune V1 on the now-opened 2025-2026 OOT or September-2026 Eval43/EPL outcomes.** Those samples are evidence, not reusable selection data.
2. Define `MARKET_ANCHOR_1X2_V2` as a new preregistered contract with a stricter stability gate before any fresh prospective outcomes are read. Stability must be a requirement, not post-hoc decoration.
3. V2 should keep the exact market fallback invariant. A football residual may become active only under predeclared multi-period / uncertainty requirements; otherwise `lambda=0`.
4. Create a **new prospective 2026-2027 shadow cohort** after V2 freeze. Previously opened September-2026 outcomes are excluded from tuning and cannot be relabeled prospective evidence.
5. Keep V1/Serie-A residual shadow-only while fresh prospective sample accumulates. `NO_BET`; no production `.pkl` promotion.
6. Paid refresh remains manual-only; use already durable/future-only inputs and zero-cost/read-only checks first.
7. Continue to search for genuinely supported point-in-time lineup/tactical/true-xG sources separately; do not fabricate them from generic aggregates.

Minimum target going forward: **active probability output must never be allowed to abandon a proven market baseline without predeclared evidence that the residual adds value**. The next milestone is not a larger backtest score; it is a stable, prospective proof that any non-zero residual survives fresh data.

---

# Research cycle 2026-09-15 — BOOKMAKER RECONSTRUCTION + LIVE H2H TRANSFERABILITY

Этот раздел **суперседит research execution pointer выше** и фиксирует завершённый bookmaker-reconstruction/live-capture блок. Он не меняет product/deployment state и не разрешает production promotion.

## Historical bookmaker reconstruction chain — PR #330–#333

### PR #330 — `BOOKMAKER_RECONSTRUCTION_DEVIG_V1`

Merge: `f1264785a0f1b0a4e2ad8f2f5b0843ed0782f3e3`.

Fixed contract:
- raw Football-Data decimal odds only; already de-vigged market probabilities are not reused because they have lost overround information;
- fixed methods: `PROPORTIONAL`, `POWER`, `SHIN`;
- selection season: `2024-2025`, primary selector LogLoss then Brier tie-break;
- untouched OOT: `2025-2026`;
- no 2026-2027 outcomes;
- research-only / `NO_BET`; no Supabase writes, paid-provider calls, production `.pkl` writes or promotion.

`POWER` was selected in the frozen V1 comparison, but one selected OOT season is not enough to claim persistent superiority.

### PR #331 — de-vig robustness

Merge: `b1cf18f19cca944e4d42d07e1593b34816c8ce49`.

`POWER` vs `PROPORTIONAL` was replayed with no method re-selection across retrospective pre-validation seasons, the selection season and final OOT. This is robustness evidence only. The result does **not** justify replacing proportional de-vig in production by itself; persistent advantage must survive fresh evidence.

### PR #332 — bookmaker source/consensus diagnostic

Merge: `df6dafd1ea8b98b9c79b399d0fda91e76e06ffaf`.

Fixed source comparison: B365 vs PS vs Football-Data `AVG` on common fixtures. Coverage audit found an important data limitation on 2025-2026 OOT:
- B365 coverage = `1140/1140`;
- AVG coverage = `1140/1140`;
- PS coverage = `599/1140`;
- PS is temporally truncated toward the first half of the season, so the common-source cohort is not representative of the full 2025-2026 season.

Therefore the common-source performance comparison is diagnostic only; no post-hoc PS/AVG/B365 fallback or hybrid rule is authorized from it.

### PR #333 — full-coverage AVG vs B365

Merge: `8630e4ad338ea533b5b90c9c0aaef404cb7be5d9`.

`AVG` was compared with B365 on the full-coverage same-fixture historical cohort using fixed proportional de-vig. `AVG` is a multi-book aggregate and remains available across the full 2025-2026 three-league cohort, unlike PS.

**Evidence-class caveat is binding:** PR #333 is explicitly a **post-outcome diagnostic**, not a new untouched OOT experiment, because 2025-2026 outcomes had already been inspected in the preceding source work. Its results may motivate a separately frozen prospective source/consensus contract, but must not be used to declare AVG a proven production replacement after the fact.

## PR #334 — `H2H_BOOKMAKER_V1` durable live capture

Exact tested head: `0924353ac93d4a3865a175a8490298599b3e0b59`.
Merge: `0c6f9e5afc22ed665ce66e3834c6247c57abfbb0`.

Purpose: preserve bookmaker-level H2H quotes from the **same already-fetched The Odds API response** instead of discarding them after aggregate odds are computed.

Binding safety/cost contract:
- **zero additional provider requests** for bookmaker capture;
- each league's existing collector/freshness/quota gate remains authoritative for whether a paid H2H request happens at all;
- strict pre-kickoff persistence only;
- research payload forbids outcome/result/score fields;
- deterministic `snapshot_key` and payload hash;
- idempotent `upsert` on `snapshot_key`;
- research persistence is best-effort and cannot turn a successful paid aggregate snapshot into collector failure/retry;
- separate table avoids coupling H2H research writes to Multi-Market freshness logic;
- no new probability output, POWER/SHIN activation, model promotion, betting or staking is authorized.

Wired collectors: EPL, Serie A, Bundesliga, Eredivisie, Ligue 1, La Liga, RPL, Turkey Super Lig and Primeira Liga. Manual-only collectors remain manual-only.

Dedicated H2H PR workflow on final head passed compile, `7/7` regression tests and production `.pkl` diff guard. All eight PR validation workflows on the exact final head were green before merge.

## Live Supabase migration + discovered privilege defect

PR #334 migration created `public.league_h2h_bookmaker_snapshots` with:
- primary key `snapshot_key`;
- pre-kickoff check `snapshot_time_utc < kickoff_utc`;
- mandatory `research_only=true` payload flag;
- mandatory schema version `H2H_BOOKMAKER_V1`;
- provider fixed to `THE_ODDS_API`;
- bookmaker-count and payload-hash constraints;
- RLS enabled;
- service-role SELECT/INSERT policies.

Post-merge live verification found a real Supabase default-privilege issue: despite the intended narrow grant, `service_role` inherited broader table privileges including UPDATE/DELETE/TRUNCATE. This was treated as a defect, not accepted as residual risk.

## PR #335 — live grant hardening

Merge: `f7e7bc98305a91c4a4cb0f7f189b3d9d2fbaf252`.

Additive migration `20260915142500_h2h_bookmaker_grant_hardening.sql` now explicitly:
- `REVOKE ALL` table privileges from `anon`, `authenticated`, and `service_role`;
- grants back only `SELECT, INSERT` to `service_role`.

A regression test protects the ordering and forbids grants of UPDATE/DELETE/TRUNCATE. Dedicated H2H CI and all applicable Research/Product/league validations were green before exact-head merge.

### Final live Supabase proof

After both merged migrations were applied:
- table exists and `row_count = 0`;
- RLS = enabled;
- `anon` grants = none;
- `authenticated` grants = none;
- `service_role` grants = exactly `INSERT`, `SELECT`;
- policies = service-role `INSERT` + `SELECT` only;
- pre-kickoff, research-only, schema-version, provider, counts and payload-hash constraints are live;
- migrations `league_h2h_bookmaker_snapshots` and `h2h_bookmaker_grant_hardening` are registered in live Supabase.

`row_count=0` is expected at closure because **no paid Odds API call was made merely to manufacture a proof row**. The first rows should arrive only when an already-authorized existing collector performs its normal provider read and the same response contains usable H2H bookmaker quotes.

Supabase security advisor produced no new H2H security finding after hardening. Performance advisor marked the two new H2H indexes unused, which is expected while the table is empty and is not a reason to remove them now.

## Current checkpoint — bookmaker reconstruction block CLOSED

- Current substantive `main` after PR #335 = `f7e7bc98305a91c4a4cb0f7f189b3d9d2fbaf252`.
- Production `.pkl` artifacts were not changed by PR #330–#335.
- No production model promotion occurred.
- `MARKET_ANCHOR_1X2_V2` remains fail-closed to the market baseline; current active residual state is not promoted by this work.
- `NO_BET` remains binding.
- No prospective outcome gate was weakened or opened by this block.
- No extra Odds API request was consumed for H2H bookmaker capture or live proof.
- Historical findings around POWER and AVG are research evidence only; neither is authorized as a production baseline replacement without a new preregistered prospective transferability contract.

# Текущий execution pointer — bookmaker reconstruction / market baseline

1. **Collect forward bookmaker-level H2H evidence without increasing provider-call frequency.** `H2H_BOOKMAKER_V1` should piggyback only on provider responses that existing league collectors already decided to fetch.
2. Do not backfill bookmaker-level point-in-time history from later states and do not synthesize missing books. Durable pre-kickoff rows are the evidence source.
3. Before reading outcomes from the new H2H bookmaker rows, freeze a separate prospective transferability contract. At minimum predeclare candidate de-vig methods/source representations, cohort identity, minimum sample/time coverage, metrics and acceptance gate.
4. Candidate baseline work should distinguish three separate questions: margin removal (`PROPORTIONAL`/`POWER`/`SHIN`), market representation (single book vs consensus/aggregate), and football residual value beyond that market baseline. Do not tune all three layers on the same opened sample.
5. Keep exact-market fallback as the safety invariant for Market Anchor work. A non-zero football residual must earn activation under the predeclared stability/prospective gate; otherwise active probability remains the market baseline.
6. Do not promote POWER, AVG, consensus weighting, dispersion features or any residual based solely on PR #330–#333 historical/post-outcome evidence.
7. Continue zero-cost/read-only health checks while the live bookmaker sample accumulates. Any deliberate extra paid refresh remains a separate explicit manual gate.
8. Production `.pkl`, betting/staking and automatic model promotion remain out of scope until a separately authorized gate is satisfied.

Next research milestone: **prospectively prove which market reconstruction is the strongest stable prior on fresh bookmaker-level data, then test whether football information adds incremental value beyond that stronger prior without ever allowing the active output to degrade below the proven market fallback.**

---

# La Liga prospective Market Anchor micro-cohort — 2026-09-15

## `LA_LIGA_MARKET_ANCHOR_PROSPECTIVE_20260915_V1` — FROZEN PRE-MATCH / OUTCOME-BLIND

PR #338 merged to `main` as `3d03fbb1613b2858fc10acbff5cf1b08a13d2d32`.

Purpose: create a genuinely forward, pre-match check of a La Liga analogue of the fixed Market Anchor residual architecture on the three 2026-09-15 fixtures, without transferring the Serie A artifact across leagues and without reading target outcomes.

Frozen contract before first kickoff:
- league = `LA_LIGA`;
- feature set = exact historical `ALL_FOOTBALL`;
- L2 = `1.0`;
- training = La Liga `2016-2017..2025-2026`, `3800` rows;
- training cutoff = `2026-06-30T23:59:59Z`;
- target feature-history cutoff = `2026-09-15T00:00:00Z`;
- active lambda = `0.0` (exact market fallback);
- shadow lambda = `1.0`;
- no feature/lambda/threshold/source tuning is authorized on these three outcomes;
- Brier + LogLoss are primary; accuracy is secondary;
- a directional micro-cohort win requires shadow to beat market on both pooled Brier and pooled LogLoss;
- `n=3` can never authorize production promotion, betting or staking by itself.

Durable market baseline:
- all three market rows were captured in live Supabase at `2026-09-11T15:45:28.192487Z`;
- all three used `19` bookmakers;
- no paid Odds API refresh was made for this experiment.

Canonical pre-kickoff freeze:
- capture time = `2026-09-15T15:55:40.251172Z`;
- first kickoff = `2026-09-15T17:00:00Z`;
- candidate artifact SHA256 = `9c0f004e14c075851ae874528e7d587ad344b12cdd89e227be68e84801b9d614`;
- freeze SHA256 = `58338f7f8823693aee81b5b0cf709e96c180af61c83204f904d55b972306d461`;
- canonical file = `experiments/la_liga_market_anchor_prospective_20260915_freeze.json`.

Frozen probabilities H/D/A:

1. Rayo Vallecano vs Espanyol — event `b9a6e597fd597637efa24b92d51dda62`, kickoff `17:00Z`
   - market / active lambda=0: `0.46932048598728 / 0.275291229511983 / 0.255388284500737`
   - shadow lambda=1: `0.4499889040086503 / 0.3122695776275001 / 0.23774151836384952`

2. Alavés vs Valencia — event `d6474326396cdd0e300afd0193c7c93d`, kickoff `18:00Z`
   - market / active lambda=0: `0.447759791488515 / 0.304537995169928 / 0.247702213341557`
   - shadow lambda=1: `0.5030653349939371 / 0.2749672990334827 / 0.22196736597258007`

3. Elche CF vs Real Madrid — event `0b57607f4a514ee24df31b0c2db9ddc5`, kickoff `19:30Z`
   - market / active lambda=0: `0.104522793893611 / 0.165700942434781 / 0.729776263671608`
   - shadow lambda=1: `0.09562785290451811 / 0.18196752022617652 / 0.7224046268693054`

Safety / proof:
- freeze runner contains no result/score/outcome fields;
- exact frozen historical source blobs are verified from commit `df19777087fb89af049eedce44ff93f0aa6e6360`;
- six dedicated regression tests passed before freeze generation;
- canonical freeze validation passed after the JSON was committed;
- all seven applicable PR CI workflows were green on exact head `6f5835cb836cf83cec77df52f9c4b56540abf95b`;
- tracked production `.pkl` hashes were unchanged;
- `NO_BET`, no production promotion, no Supabase write and no paid provider call occurred.

Outcome gate:
- evaluator = `evaluate_la_liga_market_anchor_prospective_20260915.py`;
- evaluation is fail-closed before `2026-09-15T21:30:00Z`;
- all three final H/D/A outcomes are required at once; no one-match early peek is authorized;
- evaluator validates the freeze SHA and cannot refit or retune the model.

An exact one-time post-match check is scheduled for `2026-09-16 00:00 Europe/Warsaw` to verify all three finals and report market vs frozen shadow Brier, LogLoss, accuracy and per-match deltas without retuning.

## Current execution pointer — this micro-cohort

1. Do not modify or regenerate the canonical freeze.
2. Do not inspect/evaluate target outcomes before the gate and do not evaluate a partial cohort.
3. After all three fixtures are final and the gate is open, run the locked evaluator on exactly these three event IDs.
4. Record pooled Brier/LogLoss first, accuracy second, plus per-match deltas and the predeclared dual-metric verdict.
5. Regardless of result, do not tune on these three outcomes. Treat them as prospective directional evidence only.
6. Keep active Market Anchor fail-closed to market and keep `NO_BET` / no production promotion unless a separately defined larger evidence gate is satisfied.


---

# Continuity update — 2026-09-15 16:01:43Z → 2026-09-18 current

Последнее сохранение `PROJECT_CONTINUITY.md` до этого блока было сделано commit `90262677902102ac33421109179d8bcf7649d86d` at `2026-09-15T16:01:43Z` (`Record La Liga prospective freeze continuity`). Всё ниже — работа после этой точки.

Current canonical merged `main` before this continuity-only update: `17bf1ac9a2e1b27df54b519b2972860037eaf733`.

Binding interpretation for this whole interval:
- research/training never promoted production `.pkl`;
- `NO_BET` remained binding;
- no result below authorizes staking, automatic betting or model promotion;
- historical/post-outcome diagnostics are not to be relabeled prospective;
- opened OOT samples must not be retuned;
- market-state movement research is distinct from predicting match outcomes or the final number of corners.

## La Liga prospective three-match micro-cohort — evaluation completed

PR #339 was a documentation-only continuity checkpoint after the already-frozen three-match La Liga prospective cohort.

PR #340 merged as `f528d01ba08d10ebbdbe17946a5abd4f7f013230` and recorded the locked evaluation of `LA_LIGA_MARKET_ANCHOR_PROSPECTIVE_20260915_V1`.

Final three-match result:
- market Brier = `0.4644053497`;
- shadow `lambda=1` Brier = `0.5032927022`;
- market LogLoss = `0.8223382306`;
- shadow LogLoss = `0.8763090448`;
- both accuracies = `2/3`;
- delta Brier vs market = `+0.0388873525` (worse);
- delta LogLoss vs market = `+0.0539708142` (worse);
- frozen dual probabilistic metric win = **false**.

Decision: `FAIL_DUAL_PROBABILISTIC_METRIC_WIN`. The micro-cohort is prospective evidence that the fixed full football residual did not improve the market on these three matches. No lambda/feature retuning from this sample is authorized.

## 1X2 market-state / repricing research chain — PR #341–#361

This block moved the project away from trying to force a football residual over the market and toward asking whether **pre-close market state predicts the market's own later repricing**.

Chronology:

- **PR #341 — POWER Market Anchor V3**, merge `350a59910f05fcb6c4dd1c1b0bf4e4be4389175a`: tested the existing football residual on top of a fixed POWER de-vigged La Liga market prior. The global residual did not establish a production-worthy incremental win.
- **PR #342 — Conditional Residual V4**, merge `0756347408ee3d53e8597fdf500832a7a4ba577b`: froze a small selective gate using pre-match residual disagreement + market entropy. The untouched OOT gate did not justify activation.
- **PR #343 — Multi-Market Anchor V5**, merge `01310a0019fde188b37bf537885966c9ba08a60a`: tested whether O/U 2.5 and Asian Handicap prices add 1X2 information beyond the fixed POWER 1X2 prior. This remained research-only and did not authorize a production baseline change.
- **PR #344 — Standard-to-Close Signal V6**, merge `4ba6603917e298fcfb042550d582f56795f90d20`: changed the target from match outcome to explicit Bet365 STANDARD→closing 1X2 movement. STANDARD fields were deliberately not mislabeled as opening prices.
- **PR #345 — Market Movement Regimes V7**, merge `49310172395425a152b4fa4a2fa9390cf41bc2c5`: after the directional regression was not a sufficient path, reframed the task as classification of **material repricing** using a train-only 75th-percentile movement threshold and constant-prevalence baseline. This produced the accepted repricing-risk research signal that became the basis of the next robustness work.
- **PR #346 — Regime Direction V8**, merge `8637964c4c80c3a83b1cd66fb7c5fcfb883c2124`: tested sign/direction inside the already-frozen material-movement regime without retuning V7. Direction was kept separate from magnitude/risk.
- **PR #347 — Incremental Robustness V9**, merge `4c6b0a2bc5edbf5b0774f14fd4e68253c8dc0fcc`: decomposed the accepted V7 signal into MARKET_STATE vs FORM contribution. The robust research path increasingly pointed to market-state geometry, not to a new football residual.
- **PR #348 — Walk-Forward Robustness V10**, merge `6c216d86b9b674cb5a84ffe8171635ec55d3490b`: expanding temporal folds re-tested the repricing-risk construction with all fitting performed only on earlier seasons.
- **PR #349 — Market-State Decomposition V11**, merge `608cf3785dc66b092d30a2a30519ebd5602a91f3`: decomposed the market-state signal into fixed interpretable geometry: full probabilities, favorite strength, draw level, entropy, top-two gap and fixed combinations.
- **PR #350 — Market-State Walk-Forward V12**, merge `4c76fa4d6749723d3d18f8a0229b7ae1d0065cf3`: walked the interpretable components forward across seasons, preserving the same V7 target construction.
- **PR #351 — Serie A Repricing V13**, merge `a183000ed20933221cd0ff12e5b354708fcfec9a`: transferred the frozen La Liga repricing-risk construction to Serie A without Serie A tuning.
- **PR #352 — EPL Repricing V14**, merge `548a6387b6c7624f6fc923ae17561f73f1f85bce`: independent EPL replication of the market-state repricing-risk question.
- **PR #353 — EPL Cross-Book Direction V15**, merge `4950a63f2386a758d6f3425cb73b32c21870de26`: tested whether STANDARD Pinnacle-vs-Bet365 fair-probability disagreement predicts subsequent B365 repricing direction.
- **PR #354 — EPL Direction Decomposition V16**, merge `80abfb8588dd10ed9a1019d184f03af7dabd8cd9`: decomposed the cross-book direction evidence without retuning.
- **PR #355 — Serie A Direction V17**, merge `dd7655f34bd50bd7c7789a5e9bdd8c72c6e6d324`: transferred the frozen EPL disagreement-only direction signal to Serie A.
- **PR #356 — La Liga Direction V18**, merge `f3824e94cf19e7ddfe6acc20ae4802ef7bc40bb2`: second independent league transfer of the same frozen cross-book direction construction.
- **PR #357 — Structural Break V19**, merge `0d09aae8148bcaed441ab8f8fa9b26c314bdcd84`: identified a synchronized 2025-26 failure/break in the frozen cross-book direction behavior across EPL, Serie A and La Liga.
- **PR #358 — Regime Calibration V20**, merge `49576124c40263f779ad19eee864a80d09c1ba05`: tested a predeclared two-season recent-history calibration against expanding history; it did not remove the need to treat the 2025-26 break as a real unresolved problem.
- **PR #359 — Source Drift V21**, merge `b51fce06a63ead23dfb84bd24971678c5dd2b39a`: separated bookmaker-specific STANDARD→closing movement from cross-book disagreement and diagnosed the 2025-26 Pinnacle coverage break.
- **PR #360 — Common-Support V22**, merge `b0d0b17e1e3afb4045b032d3002b5a6ad835a5a2`: tested whether Pinnacle availability alone selected a different Bet365 movement subset. Common-support selection did **not** explain away the directional break.
- **PR #361 — Historical Cross-Book Closure V23**, merge `2799a1362d1fd8f1571852e9bc96a1c55e01bfd3`: formally closed the historical cross-book direction branch as **NO_BET**. The 2025-26 coverage break is a confounder, but not a sufficient explanation of the failed direction transfer. Any future direction work must use explicit timestamped prospective snapshots rather than further same-sample historical tuning.

Synthesis of PR #341–#361:
- strongest durable concept from this branch is **repricing-risk / movement magnitude**, not a stable universal direction classifier;
- market-state geometry proved more interesting than forcing additional football residuals;
- cross-book direction looked promising in earlier folds/transfers but failed a synchronized later-period robustness check;
- therefore the historical direction path is closed and must not be reopened by threshold/window mining on the same data.

## Direct O/U 2.5 and Asian Handicap research — PR #362–#366

- **PR #362** (`Research market-anchored O/U 2.5 V1`) remains **open / non-merged**. It is not canonical `main` evidence and should not be treated as an active accepted experiment.
- **PR #363**, merge `40aba10087558f213d595474764e948ef4031079`, became the canonical direct-market experiment across EPL, La Liga and Serie A: O/U 2.5 plus Asian Handicap, temporal train 2016-17..2023-24, validation 2024-25, untouched OOT 2025-26.
- **PR #364**, merge `b342d34ae5f029fcf02716dda111abd5d1e1cac4`, recorded the frozen result:
  - O/U 2.5 = **0/3 league PASS → SKIP**;
  - Asian Handicap = **0/3 league PASS → SKIP**;
  - EPL and Serie A AH were validation-admissible but reversed on untouched 2025-26;
  - bookmaker corners = `DATA_UNAVAILABLE → COLLECT`.
- **PR #365**, merge `a8bdf7859a5b7d08c3710d531b79897057fbf814`, froze and executed a separate O/U 2.5 **opening-to-closing movement** test: fixed Ridge(`alpha=1.0`), football-state candidate vs no-movement baseline, MAE+RMSE gate.
- **PR #366**, merge `96ee5a27ff0481148d4270237cff902eced70696`, recorded:
  - EPL FAIL;
  - La Liga FAIL;
  - Serie A FAIL;
  - pass count `0/3`;
  - pooled decision **SKIP**.

Binding conclusion: direct O/U/AH outcome modeling did not beat the paired market under frozen V1, and the tested O/U closing-movement football-state model also failed. Do not retune these exact V1s on their opened OOT.

## Bookmaker corners data-source qualification — PR #367–#378

This block first solved the missing-data problem before any corner model-vs-market claim.

- **PR #367**, merge `8e5c09f9d2d0fe9f440ae6969223d172396cc725`: audited historical corner-price sources and added a fail-closed TotalCorner parser/client. OddsPapi history was too shallow; 7M lacked a reproducible bulk contract; TotalCorner had suitable historical depth but required VIP/token.
- **PR #368**, merge `60218392a7aea6bee73520215ceb72c1d066d416`: froze a 30-match TotalCorner acquisition-only pilot (10 each EPL/Serie A/La Liga; source qualification requires >=8/10 in every league).
- **PR #369**, merge `77ab0c10529272fb7090f67c0dc25b164577dfbb`: added the manual-only TotalCorner live runner.
- **PR #370** was closed **unmerged as a duplicate** of #369.
- **PR #371**, merge `c8f0b38a314739f9d028355a68babeb785f90f2c`: temporarily closed the TotalCorner path as `CLOSED / COLLECT / EXTERNAL_CREDENTIAL_REQUIRED`.
- **PR #372**, merge `5a7843f1517716e09cd3b173c8e178f0a69b9908`: qualified 5DollarFootballAPI using a frozen acquisition-only Bet365 corner pilot on five latest finished fixtures per league.
- **PR #373**, merge `6ef875d8fd2bdf3f125f61012180bbe24e45fc7f`: immutable source result = **15/15 covered**, EPL 5/5, La Liga 5/5, Serie A 5/5; decision `SOURCE_QUALIFIED_FOR_BACKFILL`.
- **PR #374**, merge `ad110a6cc7800284b8881ce48544925e8c0a27c3`: froze the first `CORNERS10 vs Bet365 opening corner market` experiment before backfill. Half-lines only, fixed rolling corner-state features, C=0.1, validation gate + untouched 2025-26 OOT, dual Brier/LogLoss acceptance.
- **PR #375**, merge `b2965c78cc2585d2f3c542f54ab5ffe6aa2c21d0`: implemented fail-closed 2016-17..2025-26 historical 5Dollar backfill with preflight, raw/normalized separation, hard request budget and no model metrics during acquisition.
- **PR #376** was closed **unmerged as a duplicate** of #375.
- **PR #377**, merge `2cc81873ae5141ae4214551a360e9872f7049dc1`: added an explicit one-request PR-gated historical access preflight; full backfill remained manual-only.
- **PR #378**, merge `f547aa7fc68288ee23dadc3704247647bcaf6da5`: one-request live preflight result = **`HISTORY_ACCESS_BLOCKED_BY_PLAN`** for the earliest frozen EPL 2016-17 bulk-odds window. No full historical backfill and no CORNERS10-vs-market evaluation were run.

Binding conclusion: 5Dollar is qualified for currently exposed Bet365 corner opening/closing data, but the frozen deep historical backfill is blocked by the plan. Do not claim the unavailable 2016-17..2025-26 bookmaker-history experiment was executed.

## Free corners football-vs-market screen — PR #379–#382

Because the historical plan blocked the original backfill, a separate free-window screen was created instead of weakening the historical contract.

### PR #379 — `FREE_CORNERS_SIGNAL_SCREEN_V1`

Merge: `9a5c29a0b65ff67a191440ddd64907ca75da69d5`.

Frozen screen:
- five free top leagues;
- 11 most recent finished fixtures per league, max 55;
- Bet365 opening corner line/prices;
- historical football corner model trained only on 2016-17..2025-26 public corner outcomes;
- 2026-27 held out;
- fixed 25% football / 75% market blend;
- Brier, LogLoss and residual-alignment screen;
- no ROI/betting/production use.

Important implementation work inside this PR:
- bounded provider rate-limit handling was added and regression-tested;
- the final aggregate evaluation was converted to a **zero-provider-request offline replay** using immutable acquired Bet365 artifacts;
- pinned Football-Data mirrors were used where official transport failed;
- source-native missing corner rows were preserved rather than silently fabricated/dropped;
- Serie A mirror season mapping was corrected before the final frozen replay.

### PR #381 — immutable result

Merge: `5ed605de71d8ebac8d69ff593402c531f421205f`.

Result = **`NO_CLEAR_SIGNAL_SCREEN`**:
- 55 selected fixtures;
- 55 market rows;
- 44 eligible evaluation rows;
- all five leagues passed sample coverage gate;
- pooled fixed blend improved Brier/LogLoss only marginally;
- pooled residual alignment was near zero and its 90% bootstrap interval crossed zero;
- only `2/5` leagues had positive residual alignment;
- Serie A was retained only as a **post-result diagnostic hypothesis**, not a confirmed edge.

### PR #382 — Serie A prospective replication

Merge: `2fc3396f12879f745c5d23b9b9cb45a11dd8102c`.

A separate prospective Serie A-only replication was preregistered:
- fixtures from `2026-09-19T00:00:00Z` onward;
- opening capture >=6h before kickoff;
- same frozen model/blend;
- first 30 eligible finished fixtures;
- no performance metrics opened before the 30-row gate;
- free plan only.

This track was later judged to answer the **wrong question** for the intended market-movement research and was superseded before confirmatory evaluation.

## Corner market-state repricing signal — PR #383–#386

This is the most important new research result of the interval.

### PR #383 — correctly scoped market-only corner repricing experiment

Merge: `653b0c10433f522d0b8a2becdc3608a8f2bba57b`.

The project returned to the same question that had been productive in 1X2:
> can opening bookmaker state predict **how much the bookmaker's own corner market will be repriced by closing?**

Frozen design:
- market-only; no match outcomes, CORNERS10 or football-state inputs;
- existing free Bet365 opening+closing corner artifacts;
- proportional de-vig + Poisson-reconstructed comparable opening/closing market centre;
- material move = top quartile;
- fixed `q=.75`, LogisticRegression `C=.1`;
- fixed interpretable opening-state variants;
- leave-one-league-out across EPL, La Liga, Serie A, Bundesliga and Ligue 1;
- Brier + LogLoss vs constant prevalence baseline.

At the same time the Serie A football-model prospective collector from PR #382 was **paused/superseded** so it would not consume free quota answering a different question.

### PR #384 — discovery result

Merge: `ab81ccec5daf9e965a5c23ad55f34a27fed567b2`.

Frozen verdict = **`STRONG_REPRICING_SIGNAL`**.

Primary feature = `FAIR_CENTRE` (Poisson-reconstructed opening market centre):
- `4/5` held-out leagues beat the constant baseline on **both** Brier and LogLoss;
- pooled Brier = `0.18173669` vs baseline `0.19886364`;
- pooled LogLoss = `0.53968369` vs baseline `0.58730361`;
- pooled ROC AUC = `0.7458`;
- coefficient was negative in all five folds: lower opening `FAIR_CENTRE` associated with higher probability of a material repricing.

Interpretation limit: this established **repricing magnitude/risk**, not profitability and not a proven movement sign.

Artifact: `10550262038`; digest `sha256:92177e4ddb39331b33e9c97fc75541b0371f744f17a9dd6a2355188839960b92`.

### PR #385–#386 — fresh unseen replication

PR #385 merge: `ed16e6551e2b567e147c76905c02642cbc7b0803`.
PR #386 merge/current main: `17bf1ac9a2e1b27df54b519b2972860037eaf733`.

Frozen before opening the new closing data:
- old 55 rows immutable discovery/training only;
- `FAIR_CENTRE` only as primary feature;
- same market-centre reconstruction;
- 10 previously unused fixtures per league = 50 new rows;
- frozen V1 q75 threshold and LogisticRegression(`C=0.1`);
- magnitude replication by pooled Brier + LogLoss;
- separate high-risk direction diagnostic.

Fresh 50-row result:
- baseline Brier = `0.1826115702`;
- frozen FAIR_CENTRE Brier = `0.1631186776`;
- baseline LogLoss = `0.5516446554`;
- frozen FAIR_CENTRE LogLoss = `0.5174742619`;
- magnitude/risk signal therefore **replicated on previously unused fixtures**.

Frozen high-risk direction gate also technically passed:
- non-zero high-risk moves = `9`;
- upward = `9`;
- downward = `0`;
- positive share = `1.00`;
- one-sided binomial p vs 0.50 = `0.001953125`.

Critical caveat:
- non-high-risk non-zero rows = `12`;
- upward among them = `11/12`;
- overall non-zero fresh moves = `20` up vs `1` down.

Therefore the supported claim is:
> opening corner-market state, especially `FAIR_CENTRE`, contains replicated information about **whether the market will be materially repriced**.

The unsupported/unfinished claim is:
> `FAIR_CENTRE` uniquely predicts **the sign** of repricing.

The fresh window had a broad upward market regime, so direction must be tested against a contemporaneous regime baseline, not against 50/50.

Fresh replication artifact: `10551727936`; digest `sha256:ca3c0f96338cf213e1dc76dbf47e88d01f7ad551f18e83ef2c185d4bc9eb6ba3`.
Provider requests: `55/60`.
Paid subscription used: false.
Match outcomes used: false.
Production `.pkl` changed: false.

## Non-canonical/open corner branch note — PR #380

PR #380 (`Run free EPL corners market screen V2`) remains **open / non-merged**.

It attempted a football-model-vs-opening-market EPL-only screen after V1 acquisition difficulties. That question is now **superseded** by the market-only repricing line in PR #383–#386. Do not treat PR #380 as current canonical direction and do not resume it merely because it remains open.

## Active current work — PR #387 `CORNER_REGIME_ADJUSTED_DIRECTION_V1`

Status at this continuity update:
- PR #387 = **open / unmerged**;
- head = `92df9d88b1998dd01f7496f7979acbca880a830d`;
- canonical main remains `17bf1ac9a2e1b27df54b519b2972860037eaf733`;
- dedicated final live workflow run `35361459609` is **in progress**;
- offline contract on that head is green, including compile, focused regression tests, frozen-constant assertions and production `.pkl` hash guard.

Purpose: determine whether `FAIR_CENTRE` contains **individual direction discrimination after removing a contemporaneous league-day market regime**.

Frozen primary construction:
- only candidate score: `direction_score = -opening_lambda`;
- regime block = `(league, UTC kickoff date)`;
- compare only pairs of matches inside the same regime block;
- concordant pair = lower opening FAIR_CENTRE subsequently has the larger `centre_delta`;
- primary effect = pooled within-block pairwise concordance;
- null = **20,000** deterministic permutations, seed `20260918`, shuffling `centre_delta` only inside the same regime block;
- this preserves the exact upward/downward regime of each league-day while destroying individual match assignment.

Frozen sample gate:
- >=30 eligible fresh rows;
- >=4 leagues with at least one comparable pair;
- >=8 contributing regime blocks;
- >=40 comparable pairs.

Frozen confirmation gate:
- concordance >= `0.60`;
- one-sided regime-preserving permutation p < `0.10`.

Third-sample acquisition amendments were made **before any third-sample odds/closing data were opened**:
1. run `35360780913` stopped in fixture metadata discovery because first-page Bundesliga exclusions left only 6 unseen IDs; no fixture odds request had occurred;
2. pagination was added, but run `35361107211` proved from metadata that the Free Bundesliga inventory itself had only 27 finished fixtures and `has_more=false`; 21 were already consumed by the two earlier frozen samples, leaving exactly 6 unseen. Again, no third-sample odds request had occurred;
3. final metadata-only frozen rule: up to 10 unseen fixtures per league, minimum 6, no cross-league backfill. Expected selection = **46**: EPL 10, La Liga 10, Serie A 10, Bundesliga 6, Ligue 1 10.

The statistical feature, sign hypothesis, regime blocks, concordance threshold and permutation p-value gate were **not changed** by these metadata-only amendments.

The live marker was removed from the PR body after the final run was triggered so no accidental repeated provider run should start from later PR events.

Until the immutable final `report.json` from the currently running frozen execution exists, **do not claim regime-adjusted direction replication**.

## Current research checkpoint — 2026-09-18

Canonical merged facts:
- strongest new replicated movement signal: **corner-market repricing magnitude/risk via opening FAIR_CENTRE**;
- discovery: 55 rows, cross-league leave-one-league-out, strong pooled discrimination;
- replication: independent 50-row fresh sample improved both Brier and LogLoss;
- movement sign remains unresolved because the replication window was overwhelmingly upward market-wide;
- PR #387 is the correct next test because it removes the common league-day regime before testing individual direction;
- historical 1X2 cross-book direction branch is closed `NO_BET` after the 2025-26 structural break;
- direct O/U 2.5 and AH V1 both ended `SKIP`;
- O/U 2.5 football-state closing-movement V1 ended `SKIP`;
- free corners football-vs-market screen ended `NO_CLEAR_SIGNAL_SCREEN`;
- deep historical 5Dollar corner backfill is blocked by plan and must not be represented as completed;
- no production `.pkl` promotion occurred in any of these blocks.

## Current execution pointer

1. Let the already-running PR #387 frozen live execution finish; do not create a parallel/replacement sample after odds access has begun.
2. Read the immutable `report.json` only after the run completes and record the frozen verdict without changing feature/sign/sample/statistical gates.
3. If PR #387 passes: treat it as evidence of individual direction discrimination **conditional on league-day regime**, still research-only / NO_BET.
4. If PR #387 fails: keep the replicated magnitude/risk signal, but close the current FAIR_CENTRE direction hypothesis; do not rescue it with post-hoc thresholds, alternative signs or subgroup mining on the opened sample.
5. Do not resume PR #380 as the canonical corner path; it answers a different, already-superseded football-model question.
6. Do not treat open PR #362 as canonical direct-market evidence; merged PR #363–#366 are the source of truth for O/U/AH.
7. Continue separating:
   - probability of the match/corner outcome;
   - probability of material market repricing;
   - direction of repricing;
   - betting/value profitability.
   Evidence for one does not automatically prove the others.
8. Production artifacts, automatic promotion, betting and staking remain out of scope unless a separate explicitly frozen evidence gate is satisfied.


---

# Continuity update — 2026-09-19 — CORNER_REGIME_ADJUSTED_DIRECTION_V1 CLOSED

This section supersedes the prior execution pointer that left PR #387 in progress.

## PR #387 — regime-adjusted corner direction V1

Merged to `main` as:

`47b9c42a909992e3f0a3cd114e57f452cb240870`

Final implementation/result head before merge:

`346fbfeae579c477a1f8eea65cd1c420c7d4847f`

Purpose:

test whether the previously observed FAIR_CENTRE direction pattern survives after removing a contemporaneous league-day market regime.

The frozen primary construction remained:

- candidate score = `-opening_lambda` / `-FAIR_CENTRE`;
- regime block = same league + same UTC kickoff date;
- primary statistic = within-regime unordered pairwise concordance;
- 20,000 regime-preserving permutations;
- RNG seed = `20260918`;
- minimum eligible rows = 30;
- minimum contributing leagues = 4;
- minimum contributing regime blocks = 8;
- minimum comparable pairs = 40;
- confirmation requires concordance >= 0.60 and one-sided permutation p < 0.10.

No threshold, feature, sign, regime definition or statistical gate was changed after opening third-sample data.

## Third-sample acquisition and bounded-timeout recovery

The final frozen selected cohort contains 46 previously unused fixtures:

- EPL: 10;
- La Liga: 10;
- Serie A: 10;
- Bundesliga: 6;
- Ligue 1: 10.

The Bundesliga reduction was frozen from metadata before third-sample odds were opened. The Free provider inventory contained only six unseen Bundesliga fixtures after excluding the previous 55-row discovery and 50-row replication samples. No cross-league backfill was allowed.

Initial final live run:

`35361459609`

The run froze all 46 selected fixture IDs first and then began odds acquisition. It preserved 17 successful raw odds responses before the 75-minute GitHub Actions timeout was reached while using the bounded provider rate-limit path.

Timeout artifact:

- artifact ID: `10557603810`;
- digest: `sha256:5530abd643fa4bac1c6ca25609bd9979dd3e0e90ce1c05601d234aca807e406b`.

Important boundary:

- no aggregate `report.json` existed at timeout;
- therefore no statistical result had been opened;
- production `.pkl` hash guard passed.

Because closing data were partially opened at that point, the 46-fixture selection became immutable.

A same-sample resume path was then added and regression-tested. It:

- reads the exact selected fixture IDs from the timeout artifact;
- reuses the 17 already-preserved raw odds responses;
- performs no fixture discovery;
- requests only the 29 missing fixture odds;
- forbids replacement/backfill of selected fixtures;
- runs the original frozen analysis unchanged.

Final authorized resume run:

`35369631434`

Result artifact:

- artifact ID: `10557706131`;
- digest: `sha256:5ff43199cdf1bb73e6b87649c3e68aa57bac628c68888a06a809c5df473b8d1f`.

Resume facts:

- `acquisition_mode = IMMUTABLE_SAME_SAMPLE_RESUME`;
- reused raw odds responses = 17;
- provider requests during resume = 29;
- selected fixture count = 46;
- eligible normalized rows = 46;
- production `.pkl` hash guard = PASS;
- paid subscription used = false;
- match outcomes used = false;
- CORNERS10 / football-state used = false.

No further provider run is authorized for V1.

## Frozen statistical result

Sample-gate components:

- eligible rows = 46 — PASS vs minimum 30;
- contributing leagues = 5 — PASS vs minimum 4;
- contributing regime blocks = 9 — PASS vs minimum 8;
- comparable within-regime pairs = **30 — FAIL vs frozen minimum 40**.

Therefore the binding verdict is:

**`SAMPLE_TOO_SMALL`**

Because the sample gate failed, the frozen contract correctly did not run/interpret the 20,000-permutation confirmation statistic:

- `permutation_pvalue = null`;
- `direction_discrimination_confirmed = false`.

The 40-pair threshold must not be weakened after seeing this sample.

## Diagnostic-only effect

Although it cannot be promoted to confirmation:

- comparable pairs = 30;
- concordant pairs = 21;
- observed concordance = **0.70**.

By league:

- EPL = 4/11 = 0.3636;
- La Liga = 4/6 = 0.6667;
- Serie A = 5/5 = 1.00;
- Bundesliga = 4/4 = 1.00;
- Ligue 1 = 4/4 = 1.00.

These numbers are diagnostics only because the preregistered comparable-pair sample gate failed.

Movement diagnostics across 46 rows:

- positive centre moves = 13;
- negative = 5;
- zero = 28;
- positive share among non-zero = 0.7222;
- top-minus-bottom regime-adjusted mean = +0.1252142136.

This third window was much less one-sided than the prior 50-row replication, but there still were not enough comparable same-league/day pairs to authorize the frozen direction claim.

## Binding interpretation

The correct conclusion is **inconclusive direction evidence because of insufficient comparable-pair structure**.

Do not restate V1 as:

- direction replicated;
- direction statistically failed;
- p-value approximately significant;
- 0.70 concordance confirmed the hypothesis.

None of those statements is authorized.

The separately replicated result that remains intact is:

> opening FAIR_CENTRE contains out-of-sample information about the probability that the Bet365 corner market will later undergo a material repricing.

That is a **repricing magnitude/risk** result, not a direction result.

## Current execution pointer

1. PR #387 is closed/merged. Do not rerun its provider workflow.
2. Do not retune the 46-row third sample and do not weaken the 40-pair gate.
3. If direction research continues, create a **new separately frozen future-data continuation** designed to accumulate enough untouched same-league/day blocks for the preregistered comparable-pair requirement.
4. Preserve the separation between:
   - repricing magnitude/risk;
   - repricing direction;
   - final match/corner outcome;
   - tradable value/CLV;
   - betting profitability.
5. The strongest current corner result remains replicated repricing magnitude/risk via FAIR_CENTRE.
6. Direction remains unresolved.
7. `NO_BET`, no production promotion and no production `.pkl` changes remain binding.


---

# Continuity update — 2026-09-19 — CORNER_REGIME_ADJUSTED_DIRECTION_V2 FROZEN

This section supersedes the prior execution pointer that said direction research should continue only through a separately frozen future-data continuation.

## PR #390 — future block-locked corner direction V2

Merged to `main` as:

`1431cec32bec5c039a4ac396d2ab383fdd77efcf`

Final PR head:

`c922ea39aeaa378ca9af9c1d3bedb289c7c6295a`

Purpose:

continue the unresolved FAIR_CENTRE direction question on **new future data only**, while fixing the sample-structure problem that caused V1 to end `SAMPLE_TOO_SMALL`.

V2 does **not** change the statistical hypothesis or confirmation gate.

The only design change is acquisition planning: fixture metadata must first lock sufficiently dense **whole league-day blocks** before any V2 corner opening/closing odds may be read.

## Evidence boundary

All previously opened corner samples are excluded from V2 tuning:

- original 55-row repricing discovery;
- fresh 50-row repricing replication;
- 46-row V1 regime-adjusted direction sample.

Prior samples may be used only for fixture-ID exclusion and to preserve the already-defined market representation/statistical contract.

The V1 diagnostic observed concordance of 0.70 is **not** used as a V2 target, threshold or effect-size gate.

## Future-only cutoff

V2 candidate fixtures require:

`kickoff_utc >= 2026-09-19T00:00:00Z`

Leagues remain:

- EPL;
- La Liga;
- Serie A;
- Bundesliga;
- Ligue 1.

## Metadata-only cohort planner

Before any V2 odds request:

1. read fixture metadata only;
2. retain finished fixtures after the future cutoff;
3. exclude every prior corner-sample fixture ID;
4. group fixtures by `(league, UTC kickoff date)`;
5. discard metadata blocks with fewer than two fixtures because they cannot contribute a primary within-block pair;
6. include **whole blocks**, never cherry-pick individual matches;
7. order candidate blocks by UTC date ascending and frozen league order.

For metadata block size `n`:

`potential_pairs = n * (n - 1) / 2`

No FAIR_CENTRE, opening odds, closing odds, centre_delta, outcome or football-state information enters the planner.

## Frozen V2 cohort-lock gate

A cohort may be locked only when the earliest deterministic block prefix contains all of:

- all 5 leagues;
- at least 2 metadata blocks per league;
- at least 12 metadata blocks pooled;
- at least 80 metadata potential pairs pooled.

The 80-pair target is an operational 2x buffer over the unchanged 40-comparable-pair statistical minimum. It is not derived from V1's observed concordance.

If the metadata inventory does not satisfy the lock:

`WAIT_FOR_COHORT`

No odds acquisition or statistical evaluation is authorized.

Once the lock is reached:

- selected block membership and fixture IDs become immutable;
- later metadata must not change the earliest locked prefix;
- fixtures may not be removed/replaced because later market data are inconvenient or missing.

Regression tests explicitly verify this prefix stability.

## Statistical contract remains unchanged from V1

Primary candidate:

`direction_score = -opening_lambda = -FAIR_CENTRE`

Regime block:

`league + UTC kickoff date`

Primary statistic:

within-regime unordered pairwise concordance.

Frozen permutation test:

- 20,000 permutations;
- seed `20260918`;
- shuffle `centre_delta` only inside each regime block.

Frozen statistical sample gate:

- >=30 eligible rows;
- >=4 leagues with comparable pairs;
- >=8 contributing regime blocks;
- >=40 comparable pairs.

Frozen confirmation gate:

- sample gate passes;
- concordance >=0.60;
- one-sided permutation p <0.10.

Verdicts remain:

- `INDIVIDUAL_DIRECTION_DISCRIMINATION_REPLICATED`;
- `INDIVIDUAL_DIRECTION_DISCRIMINATION_NOT_CONFIRMED`;
- `SAMPLE_TOO_SMALL`.

The 80 metadata potential-pair lock does not replace or weaken the 40 **actual comparable-pair** requirement.

## Current implementation state

PR #390 deliberately implemented **offline planning only**:

- `corner_regime_adjusted_direction_v2.py` contains deterministic metadata normalization/block selection/cohort-lock logic;
- regression tests protect cutoff, exclusions, whole-block selection, fail-closed WAIT state and stable earliest-prefix lock;
- dedicated V2 CI passed;
- general Research/Product/league validations passed;
- production `.pkl` hash guard passed.

Critically:

- V2 currently has **no live odds transport**;
- no provider odds endpoint exists in the V2 module;
- no live marker exists;
- no V2 opening/closing odds have been read;
- no Supabase write occurred;
- no paid provider action occurred.

The preregistration document was committed **before** planner implementation.

## Binding current execution pointer

1. Treat PR #390 / merge `1431cec32bec5c039a4ac396d2ab383fdd77efcf` as the frozen V2 source of truth.
2. Do not add live odds acquisition until the metadata-only planner can be run against future fixture inventory and either:
   - returns `WAIT_FOR_COHORT`, in which case no odds call is allowed; or
   - returns an immutable `COHORT_LOCKED` artifact satisfying the frozen metadata gate.
3. The first live-capable change must consume the exact locked fixture IDs only and must preserve resume semantics for partial acquisition.
4. Do not use V1's 0.70 diagnostic to alter V2 thresholds.
5. Do not weaken the V2 metadata lock or the unchanged 40-comparable-pair statistical gate after future market data are opened.
6. The strongest confirmed corner finding remains **repricing magnitude/risk via FAIR_CENTRE**.
7. Repricing direction remains unresolved pending V2 future evidence.
8. `NO_BET`, no production promotion and no production `.pkl` changes remain binding.


---

# Continuity update — 2026-09-19 — V2 metadata check = WAIT_FOR_COHORT

This section extends the V2 execution pointer after PR #390.

## Metadata-only live planner path

PR #392 merged as:

`fa7745519fb7f919b0b064a46670e0b98b1660a6`

It added the bounded metadata-only live inventory runner for `CORNER_REGIME_ADJUSTED_DIRECTION_V2`.

Allowed live surface:

- fixture-list metadata only;
- no odds endpoint;
- no market prices;
- no match-outcome evaluation;
- no Supabase writes;
- no paid provider action;
- maximum 2 fixture-list pages per league / 10 provider requests pooled;
- exact exclusion of the 151 fixture IDs from the three prior corner samples.

PR #393 merged as:

`2043de27f4877355f3f5c1c3a510ce8bb6ccfa7d`

It hardened the same-repo explicit metadata trigger because the connected GitHub integration did not expose `workflow_dispatch` directly.

An accidental pre-full-CI metadata-only trigger occurred when the literal execution marker appeared in explanatory PR prose. That run is non-authoritative and must not be used as a cohort lock. Trigger matching was hardened before the authoritative execution. No odds endpoint was involved.

## Authoritative V2 metadata check

Authoritative workflow run:

`35424349695`

Tested PR head:

`0746a721554b03ae28eca575b489fe4399e55385`

Immutable artifact:

- artifact ID: `10578826642`;
- digest: `sha256:d486527409bed8e4a0cc11ed562ac7574e9362f3c9c83808038b90918d9388e4`.

Safety/results:

- provider requests = **5 / 10**;
- live fixture metadata rows returned = **197**;
- prior excluded fixture IDs = **151**;
- odds endpoint used = false;
- market prices opened = false;
- paid subscription used = false;
- production `.pkl` hash guard = PASS.

Frozen future cutoff:

`2026-09-19T00:00:00Z`

Planner result:

- normalized finished future fixtures = **0**;
- candidate future regime blocks = **0**;
- metadata potential pairs = **0**;
- selected/locked fixtures = **0**.

Binding status:

**`WAIT_FOR_COHORT`**

The empty future cohort is expected at this time. The metadata check ran shortly after the frozen cutoff, while the provider's currently finished inventory still ended before the cutoff (latest captured EPL finished fixture: `2026-09-18T19:00:00Z`).

## Current V2 execution pointer

1. V2 direction research is now in **WAIT_FOR_COHORT** state.
2. Do not open any V2 corner odds while the planner returns WAIT_FOR_COHORT.
3. Do not lower the metadata lock:
   - all 5 leagues;
   - >=2 blocks per league;
   - >=12 blocks pooled;
   - >=80 metadata potential pairs.
4. Do not weaken the unchanged downstream V1 statistical gate:
   - >=30 eligible rows;
   - >=4 leagues with comparable pairs;
   - >=8 contributing regime blocks;
   - >=40 actual comparable pairs;
   - concordance >=0.60;
   - one-sided 20,000-permutation p <0.10.
5. A future check may rerun the **same metadata-only planner** after more fixtures have finished.
6. If a future metadata check first returns `COHORT_LOCKED`, save the exact fixture IDs/block membership immutably before creating any separate odds-acquisition PR.
7. Even `COHORT_LOCKED` does not itself authorize betting, staking, production promotion or post-hoc retuning.
8. The strongest confirmed corner result remains replicated **repricing magnitude/risk via FAIR_CENTRE**. Repricing direction remains unresolved.
9. `NO_BET`, no production promotion and no production `.pkl` changes remain binding.


---

# Continuity update — 2026-09-19 — V2 immutable cohort-lock readiness merged

This section extends the current V2 `WAIT_FOR_COHORT` state with the next offline-only safety layer.

## PR #395 — immutable cohort-lock validator

Merged to `main` as:

`65993504cce3e4cc6580702abd592c658a324f79`

Purpose:

prepare the exact fail-closed transition from a future authoritative metadata result:

`COHORT_LOCKED`

to an immutable lock manifest **before any V2 odds acquisition is allowed**.

The validator is implemented in:

`corner_regime_adjusted_direction_v2_lock.py`

Preregistration:

`research/CORNER_REGIME_ADJUSTED_DIRECTION_V2_COHORT_LOCK.md`

Dedicated regression coverage:

`tests/test_corner_regime_adjusted_direction_v2_lock.py`

Dedicated CI:

`.github/workflows/corner-regime-adjusted-direction-v2-lock.yml`

## Lock validator contract

Accepted source state:

`COHORT_LOCKED`

Rejected source state:

`WAIT_FOR_COHORT`

The validator rechecks all critical frozen conditions, including:

- V2 experiment identity;
- metadata-live experiment identity;
- research-only / metadata-only flags;
- no odds endpoint / no market prices;
- future cutoff `2026-09-19T00:00:00Z`;
- exact prior exclusion count = **151**;
- metadata lock gate:
  - >=2 blocks per league;
  - >=12 blocks pooled;
  - >=80 metadata potential pairs;
- unchanged downstream statistical gate inherited from V1:
  - >=30 eligible rows;
  - >=4 leagues with comparable pairs;
  - >=8 contributing regime blocks;
  - >=40 actual comparable pairs;
  - concordance >=0.60;
  - 20,000 regime-preserving permutations;
  - seed `20260918`;
  - one-sided p <0.10.

It then recomputes the deterministic earliest qualifying prefix from `candidate_blocks` and requires exact equality with the source plan's:

- selected blocks;
- selected fixture IDs;
- selected block count;
- selected fixture count;
- metadata potential pairs;
- blocks-by-league counts.

Any reorder, removal, replacement, backfill, duplicate fixture ID or inconsistent pair total fails closed.

## Immutable manifest identity

For a valid future `COHORT_LOCKED` artifact the validator will emit:

- exact source run/artifact provenance;
- exact ordered selected blocks;
- exact ordered selected fixture IDs;
- selected counts;
- frozen gates;
- prior exclusion count;
- deterministic `selection_sha256`.

The selection hash is computed from canonical JSON containing only frozen selection identity:

- cutoff;
- lock-gate constants;
- selected blocks;
- selected fixture IDs.

Regression tests confirm that the hash is stable to irrelevant source JSON key ordering.

## Authorization boundary remains unchanged

A valid lock manifest will explicitly contain:

- `odds_acquisition_authorized = false`;
- `betting_enabled = false`;
- `production_promotion_authorized = false`.

Therefore even after future `COHORT_LOCKED`:

1. the exact cohort must first be materialized as this immutable lock manifest;
2. only then may a **separate** odds-acquisition PR be designed;
3. that later PR must consume the exact lock manifest and must not perform fixture reselection.

PR #395 itself contains:

- no provider HTTP transport;
- no odds endpoint;
- no market prices;
- no Supabase writes;
- no paid action;
- no live marker;
- no production promotion.

Dedicated V2 cohort-lock CI and full repository validations passed, including production `.pkl` hash guard.

## Current execution pointer

Current authoritative V2 metadata state is still:

**`WAIT_FOR_COHORT`**

from run:

`35424349695`

artifact:

`10578826642`

digest:

`sha256:d486527409bed8e4a0cc11ed562ac7574e9362f3c9c83808038b90918d9388e4`

Current planner facts remain:

- normalized finished future fixtures = 0;
- candidate future regime blocks = 0;
- metadata potential pairs = 0;
- selected/locked fixtures = 0;
- no V2 odds opened.

Therefore:

- do **not** run the cohort-lock validator against the current WAIT artifact as if it were a lock;
- do **not** add or enable V2 odds acquisition yet;
- do **not** lower metadata or statistical gates;
- the next live action, when enough future matches have finished, is another run of the **same metadata-only planner**;
- only the first authoritative future `COHORT_LOCKED` artifact may proceed to immutable lock validation;
- after that lock is created, odds acquisition still requires a separate explicitly controlled PR.

The strongest confirmed corner finding remains the replicated **repricing magnitude/risk signal via FAIR_CENTRE**.

Repricing direction remains unresolved.

`NO_BET`, no automatic model promotion and no production `.pkl` changes remain binding.


---

# Continuity update — 2026-09-19 — V2 offline odds-acquisition plan merged

This section extends the V2 readiness chain after the immutable cohort-lock validator.

## PR #397 — deterministic offline odds-acquisition plan

Merged to `main` as:

`3bd1f7565c722d03b083e93a3ce35b7a3d69739a`

Purpose:

prepare, before any V2 odds are opened, the exact deterministic request plan that may later be used only after a valid immutable V2 cohort lock exists.

Preregistration:

`research/CORNER_REGIME_ADJUSTED_DIRECTION_V2_ODDS_PLAN.md`

Implementation:

`corner_regime_adjusted_direction_v2_odds_plan.py`

Regression coverage:

`tests/test_corner_regime_adjusted_direction_v2_odds_plan.py`

Dedicated CI:

`.github/workflows/corner-regime-adjusted-direction-v2-odds-plan.yml`

## Source requirement

The planner accepts only a manifest from:

`CORNER_REGIME_ADJUSTED_DIRECTION_V2_COHORT_LOCK`

with:

- `lock_status = IMMUTABLE_COHORT_LOCKED`;
- `immutable = true`;
- `research_only = true`;
- `offline_only = true`;
- `odds_acquisition_authorized = false`;
- valid `selection_sha256`;
- unchanged V2 cutoff/metadata gate;
- unchanged V1/V2 statistical gate.

It re-computes the frozen selection hash before building any request plan.

Any tampering with:

- selected fixture order;
- selected fixture membership;
- duplicate IDs;
- lock gate;
- statistical gate;
- source selection hash;
- prior authorization flags

fails closed.

## Frozen deterministic batching rule

Maximum planned odds requests per future live run:

**30**

This is an operational safety cap fixed before any V2 market prices are opened. It responds to the earlier V1 bounded provider-rate-limit wait / 75-minute CI timeout and does not alter statistical sample membership.

Rules:

1. preserve exact ordered locked fixture IDs;
2. split sequentially into chunks of at most 30 IDs;
3. every locked fixture appears in exactly one batch;
4. no reselection, replacement, backfill or dropping is allowed;
5. total planned odds requests equals locked fixture count;
6. any later partial acquisition must resume by requesting only missing IDs from the same immutable locked cohort.

## Authorization boundary

The generated acquisition plan explicitly contains:

- `live_odds_acquisition_authorized = false`;
- `requires_explicit_live_authorization = true`;
- `fixture_reselection_allowed = false`;
- `betting_enabled = false`;
- `production_promotion_authorized = false`.

PR #397 itself contains:

- no provider HTTP transport;
- no odds endpoint;
- no market-price reads;
- no Supabase writes;
- no paid action;
- no live marker;
- no production model changes.

Dedicated odds-plan CI and all repository validations passed, including production `.pkl` hash guards.

## Current V2 execution pointer

The authoritative V2 state remains:

**`WAIT_FOR_COHORT`**

The latest authoritative metadata artifact is still:

- run `35424349695`;
- artifact `10578826642`;
- digest `sha256:d486527409bed8e4a0cc11ed562ac7574e9362f3c9c83808038b90918d9388e4`.

It contains:

- 0 normalized finished fixtures after cutoff;
- 0 candidate future regime blocks;
- 0 metadata potential pairs;
- 0 locked fixtures.

Therefore, despite the new offline readiness:

- there is currently **no immutable V2 cohort lock**;
- there is currently **no valid V2 odds-acquisition plan instance** generated from real future data;
- no V2 odds endpoint may be opened;
- no live acquisition workflow may be enabled yet.

The next real live action remains another run of the **same metadata-only planner** after future matches have finished.

Only if that returns `COHORT_LOCKED`:

1. create/validate immutable cohort lock;
2. generate deterministic offline acquisition plan from that lock;
3. record both artifacts;
4. only then create a separate live-capable odds-acquisition PR.

The strongest confirmed corner result remains replicated **repricing magnitude/risk via FAIR_CENTRE**.

Repricing direction remains unresolved.

`NO_BET`, no automatic model promotion and no production `.pkl` changes remain binding.


---

# Continuity update — 2026-09-19 — V2 lock fixture-metadata identity hardened

This section extends the V2 pre-live safety chain after PR #397.

## PR #399 — bind exact fixture metadata into immutable lock identity

Merged to `main` as:

`624b28d3f38004327c0e34e1f6922d0f1bade802`

This hardening was frozen and implemented **before any real V2 `COHORT_LOCKED` artifact existed and before any V2 corner market prices were opened**.

Reason:

future odds normalization depends not only on provider fixture IDs, but also on exact fixture context:

- league;
- provider league ID;
- kickoff UTC;
- home team;
- away team.

The metadata-only live artifact already persists these fields in `future_fixture_metadata.json`.

Without binding them into the immutable lock, a later evaluation could accidentally depend on re-fetched or drifted fixture metadata even while fixture IDs themselves remained frozen.

## Updated immutable lock contract

The future cohort-lock validator now requires the source metadata artifact to contain exactly one:

- `cohort_plan.json`;
- `future_fixture_metadata.json`.

For every selected fixture it validates:

- fixture ID appears exactly once;
- fixture ID remains numeric/provider-native;
- league matches the selected regime block;
- league ID matches the frozen provider league mapping;
- kickoff is valid and at/after `2026-09-19T00:00:00Z`;
- kickoff UTC date matches the selected league-day regime block;
- home team is non-empty;
- away team is non-empty.

Extra non-selected metadata rows may exist in the source artifact but do not enter the immutable cohort identity.

## Updated selection identity

The deterministic `selection_sha256` now binds:

- future cutoff;
- frozen metadata lock gate;
- exact ordered selected blocks;
- exact ordered selected fixture IDs;
- exact ordered selected fixture metadata.

The lock also records a dedicated:

`fixture_metadata_sha256`

for the canonical ordered metadata rows.

The immutable manifest persists:

`selected_fixture_metadata`

in exact `selected_fixture_ids` order.

Regression tests verify:

- missing selected metadata fails closed;
- duplicate metadata fails closed;
- changed league ID fails closed;
- changed kickoff/block membership fails closed;
- missing home/away fails closed;
- irrelevant source JSON key order does not change the lock hash;
- extra non-selected metadata does not change the selected lock identity.

## Offline odds-plan propagation

The already-merged offline V2 odds acquisition planner was hardened in the same PR.

It now:

- requires `selected_fixture_metadata`;
- recomputes and verifies `fixture_metadata_sha256`;
- recomputes and verifies the metadata-bound `selection_sha256`;
- requires metadata order to exactly match selected fixture-ID order;
- carries immutable selected fixture metadata into the acquisition plan;
- carries matching fixture metadata inside each deterministic <=30-request batch.

This means a later live acquisition/evaluation path does not need to re-fetch fixture identity/context in order to interpret raw odds.

## What did NOT change

PR #399 does not change:

- V2 future cutoff;
- eligible leagues;
- whole league-day block selection;
- >=2 blocks per league metadata gate;
- >=12 pooled block metadata gate;
- >=80 metadata potential-pair gate;
- >=40 actual comparable-pair statistical gate;
- FAIR_CENTRE direction score;
- 20,000 regime-preserving permutations;
- seed `20260918`;
- concordance >=0.60;
- p <0.10 confirmation gate;
- any historical/opened result.

It also adds no:

- provider HTTP transport;
- odds endpoint;
- market-price read;
- live marker;
- paid action;
- Supabase write;
- production promotion.

Both dedicated V2 lock and V2 odds-plan workflows passed, as did all repository validations and production `.pkl` hash guards.

## Current execution pointer

The authoritative V2 state remains:

**`WAIT_FOR_COHORT`**

Latest authoritative metadata run/artifact remain:

- run `35424349695`;
- artifact `10578826642`;
- digest `sha256:d486527409bed8e4a0cc11ed562ac7574e9362f3c9c83808038b90918d9388e4`.

That artifact has:

- 0 finished future fixtures after cutoff;
- 0 candidate future regime blocks;
- 0 metadata potential pairs;
- 0 locked fixtures;
- no V2 odds opened.

Therefore the metadata-identity hardening is **readiness only**. No real V2 lock manifest or odds-plan instance exists yet.

Next real live action remains another run of the same metadata-only planner after future fixtures have finished.

Only after the first authoritative future `COHORT_LOCKED`:

1. validate and materialize the metadata-bound immutable lock;
2. generate the metadata-bound offline acquisition plan;
3. record both artifacts and hashes;
4. only then design a separate live-capable odds-acquisition PR.

The strongest confirmed corner result remains replicated **repricing magnitude/risk via FAIR_CENTRE**.

Repricing direction remains unresolved.

`NO_BET`, no automatic model promotion and no production `.pkl` changes remain binding.


---

# END-OF-DAY CONSOLIDATED SNAPSHOT — 2026-09-19

This section is the **authoritative end-of-day transfer snapshot for 2026-09-19**. It consolidates all substantive project work performed today, including merged work, closed/unmerged probes, and the current unmerged WIP evaluator branch.

Canonical merged `main` before this documentation-only update:

`b78b4219aa6892e5bcc1eff1c802294c88e9ece0`

The detailed historical context remains in the earlier sections of this file. The purpose of this section is to make cross-account/chat transfer safe without requiring reconstruction from individual PRs.

## 1. PR #387 — V1 regime-adjusted corner direction closed

PR #387 merged as:

`47b9c42a909992e3f0a3cd114e57f452cb240870`

Final frozen V1 verdict:

**`SAMPLE_TOO_SMALL`**

Final third-sample facts:

- 46 selected / 46 eligible rows;
- 5 contributing leagues;
- 9 contributing league-day regime blocks;
- only **30 actual comparable within-regime pairs**;
- frozen minimum required = **40**;
- diagnostic concordance = **21/30 = 0.70**;
- permutation p-value was intentionally **not computed** because the preregistered sample gate failed;
- `direction_discrimination_confirmed = false`.

Correct interpretation:

- this result is **inconclusive**, not a positive confirmation and not a statistical rejection;
- V1 must not be rescued by lowering the 40-pair minimum after seeing the sample;
- the separately replicated corner **repricing magnitude/risk** signal via `FAIR_CENTRE` remains intact;
- repricing **direction** remains unresolved.

The V1 acquisition required a same-sample timeout recovery:

- timed-out run: `35361459609`;
- timeout artifact: `10557603810`;
- timeout artifact digest: `sha256:5530abd643fa4bac1c6ca25609bd9979dd3e0e90ce1c05601d234aca807e406b`;
- 46 fixture IDs were already frozen;
- 17 raw odds responses were preserved;
- no statistical `report.json` existed yet.

Same-sample resume:

- run: `35369631434`;
- final result artifact: `10557706131`;
- digest: `sha256:5ff43199cdf1bb73e6b87649c3e68aa57bac628c68888a06a809c5df473b8d1f`;
- reused raw odds responses: 17;
- missing odds fetched during resume: 29;
- no fixture reselection;
- no threshold/sign/gate change;
- production `.pkl` hash guards passed.

## 2. Continuity after V1

PR #389 recorded the final V1 state in continuity and merged as:

`6f7b06163b5535a778ea406978431c9c6e25e08f`

This means V1 is formally closed and must not be rerun or retuned.

## 3. PR #390 — V2 future-data continuation preregistered and implemented offline-only

PR #390 merged as:

`1431cec32bec5c039a4ac396d2ab383fdd77efcf`

Experiment:

`CORNER_REGIME_ADJUSTED_DIRECTION_V2`

V2 preserves the V1 statistical hypothesis and changes only prospective sample acquisition so the next untouched sample has enough same-day pair density.

Frozen future cutoff:

`2026-09-19T00:00:00Z`

Frozen leagues:

- EPL
- LA_LIGA
- SERIE_A
- BUNDESLIGA
- LIGUE_1

Frozen metadata block:

`(league, UTC kickoff date)`

Frozen metadata cohort-lock gate:

- all 5 leagues represented;
- >=2 metadata blocks per league;
- >=12 metadata blocks pooled;
- >=80 metadata potential unordered pairs pooled.

Selection rule:

- whole blocks only;
- candidate blocks ordered by UTC kickoff date ascending, then fixed league order;
- stop at the first deterministic prefix that satisfies all metadata gates;
- no cherry-picking individual matches;
- no cross-league backfill.

Frozen downstream statistical gate remains unchanged from V1:

- >=30 eligible normalized rows;
- >=4 leagues with comparable pairs;
- >=8 contributing regime blocks;
- >=40 actual comparable pairs;
- direction score = `-opening_lambda` / `-FAIR_CENTRE`;
- concordance >=0.60;
- 20,000 regime-preserving permutations;
- seed `20260918`;
- one-sided p <0.10.

Implementation is intentionally metadata/offline-first and did not open V2 odds.

## 4. PR #391 — V2 continuity checkpoint

PR #391 merged as:

`af1fd3ca04b3874bf15f53aff9c40e78b4495296`

It recorded the frozen V2 contract before any V2 odds access.

## 5. PR #392 — metadata-only live planner

PR #392 merged as:

`fa7745519fb7f919b0b064a46670e0b98b1660a6`

It added a bounded metadata-only live inventory path.

Allowed provider surface:

- fixture-list metadata only;
- no odds endpoint;
- no market prices;
- no outcomes used for research evaluation;
- no Supabase writes;
- no paid provider action.

Request budget:

- max 2 fixture-list pages per league;
- max 10 provider requests pooled.

Prior frozen corner fixture IDs excluded:

- 55 discovery fixtures;
- 50 fresh repricing-replication fixtures;
- 46 V1 regime-adjusted direction fixtures;
- total = **151 excluded fixture IDs**.

## 6. PR #393 — metadata trigger hardening

PR #393 merged as:

`2043de27f4877355f3f5c1c3a510ce8bb6ccfa7d`

Purpose:

allow controlled same-repository triggering of the metadata-only planner where direct `workflow_dispatch` was not available through the connected GitHub integration.

Important incident:

- a literal execution marker in explanatory PR prose accidentally triggered a metadata-only run before full CI;
- that run is **non-authoritative**;
- trigger matching was hardened before the authoritative run;
- no odds endpoint was exposed and no market prices were opened.

## 7. Authoritative V2 metadata run = WAIT_FOR_COHORT

Authoritative run:

`35424349695`

Immutable artifact:

`10578826642`

Digest:

`sha256:d486527409bed8e4a0cc11ed562ac7574e9362f3c9c83808038b90918d9388e4`

Observed facts:

- provider metadata requests: **5 / 10**;
- fixture metadata rows returned: **197**;
- prior excluded fixture IDs: **151**;
- odds endpoint used: false;
- market prices opened: false;
- paid subscription used: false;
- production `.pkl` hash guard: PASS;
- normalized finished future fixtures at/after cutoff: **0**;
- candidate future regime blocks: **0**;
- metadata potential pairs: **0**;
- locked fixtures: **0**.

Binding state:

**`WAIT_FOR_COHORT`**

This is expected because the run happened almost immediately after the future cutoff; the latest captured EPL finished fixture was still `2026-09-18T19:00:00Z`.

No V2 odds acquisition is authorized while the planner returns WAIT_FOR_COHORT.

## 8. PR #394 — metadata result + continuity

PR #394 merged as:

`acdbf823b31b3eb6540afb411b1700833455bc4c`

It created:

`research/CORNER_REGIME_ADJUSTED_DIRECTION_V2_METADATA_RESULTS.md`

and recorded the authoritative WAIT_FOR_COHORT result in `PROJECT_CONTINUITY.md`.

## 9. PR #395 — immutable cohort-lock validator

PR #395 merged as:

`65993504cce3e4cc6580702abd592c658a324f79`

It added an offline-only immutable lock validator:

`corner_regime_adjusted_direction_v2_lock.py`

Preregistration:

`research/CORNER_REGIME_ADJUSTED_DIRECTION_V2_COHORT_LOCK.md`

Purpose:

when a future authoritative metadata artifact first returns `COHORT_LOCKED`, independently revalidate the frozen deterministic earliest qualifying prefix and produce an immutable lock manifest.

Current WAIT_FOR_COHORT artifacts are rejected fail-closed.

The lock does **not** authorize odds acquisition.

## 10. PR #396 — lock-readiness continuity

PR #396 merged as:

`4ca0ca4790731a1feab13cf5dc81fab5bb32c524`

It recorded cohort-lock readiness while preserving WAIT_FOR_COHORT as the authoritative state.

## 11. PR #397 — offline odds acquisition plan

PR #397 merged as:

`3bd1f7565c722d03b083e93a3ce35b7a3d69739a`

It added:

`corner_regime_adjusted_direction_v2_odds_plan.py`

Preregistration:

`research/CORNER_REGIME_ADJUSTED_DIRECTION_V2_ODDS_PLAN.md`

Purpose:

for a future immutable V2 lock only, deterministically define the exact provider fixture IDs and batching that a later separately authorized live acquisition may use.

Frozen operational batching:

- preserve exact locked fixture order/membership;
- max **30 odds requests per future live run**;
- sequential deterministic batches;
- no reselection;
- no replacement;
- no backfill;
- partial acquisition may resume only missing IDs from the same immutable locked cohort.

The offline plan explicitly sets:

- `live_odds_acquisition_authorized = false`;
- `requires_explicit_live_authorization = true`;
- `fixture_reselection_allowed = false`;
- `betting_enabled = false`;
- `production_promotion_authorized = false`.

No live provider transport exists in this block.

## 12. PR #398 — odds-plan continuity

PR #398 merged as:

`f3f39c7b42925304620e51daf8c80edfbaee9228`

It recorded the deterministic offline acquisition-plan readiness.

## 13. PR #399 — fixture metadata bound into immutable lock identity

PR #399 merged as:

`624b28d3f38004327c0e34e1f6922d0f1bade802`

This hardening happened **before any real V2 COHORT_LOCKED artifact and before any V2 market prices were opened**.

Reason:

future odds normalization requires immutable fixture context, not only fixture IDs.

The lock now binds exact selected fixture metadata:

- `fixture_id`;
- `league`;
- `league_id`;
- `kickoff_utc`;
- `home_team`;
- `away_team`.

Future lock input must contain exactly one:

- `cohort_plan.json`;
- `future_fixture_metadata.json`.

The lock validates:

- selected fixture ID appears exactly once;
- league matches selected block;
- league_id matches frozen provider mapping;
- kickoff is valid and >= future cutoff;
- kickoff UTC date matches selected regime block;
- home/away names are non-empty.

The immutable identity now includes:

- cutoff;
- metadata lock gate;
- exact selected blocks;
- exact selected fixture IDs;
- exact selected fixture metadata.

New hash:

`fixture_metadata_sha256`

The main:

`selection_sha256`

also includes selected fixture metadata.

The offline odds plan was hardened in the same PR to propagate the immutable metadata without a later metadata re-fetch.

## 14. PR #400 — fixture-metadata lock continuity

PR #400 merged as current canonical main:

`b78b4219aa6892e5bcc1eff1c802294c88e9ece0`

It recorded the metadata-bound lock identity and offline odds-plan propagation in continuity.

All dedicated V2 workflows and repository validations passed, including production `.pkl` hash guards.

## 15. Current unmerged WIP — offline frozen evaluator

A new branch exists:

`research/corner-regime-v2-offline-evaluator`

It is currently **ahead of main by 2 commits and unmerged**.

Commits:

1. `5a0832dc8efa198465014086c3272c87817105d5`
   - `Preregister offline V2 frozen evaluator`
2. `1d75e76025f6fd99121ee8c85d68b4df659310b9`
   - `Implement offline V2 frozen evaluator`

Files currently present only on that branch:

- `research/CORNER_REGIME_ADJUSTED_DIRECTION_V2_EVALUATOR.md`;
- `corner_regime_adjusted_direction_v2_evaluator.py`.

Current evaluator design:

- offline-only;
- no provider HTTP transport;
- consumes:
  1. immutable V2 lock manifest;
  2. deterministic V2 acquisition plan;
  3. immutable raw-odds artifact;
- validates lock/acquisition-plan identity;
- verifies raw artifact SHA-256 supplied by provenance;
- raw artifact must contain one response for every locked fixture ID;
- duplicate raw responses fail closed;
- non-locked raw responses fail closed;
- if any locked raw response is missing:
  - status = `ACQUISITION_INCOMPLETE`;
  - `statistical_evaluation_performed = false`;
  - no market normalization;
  - no FAIR_CENTRE reconstruction;
  - no concordance;
  - no permutations;
  - no direction verdict.

Only after complete raw acquisition does it:

- use the existing Bet365 full-time corner normalizer;
- use immutable selected fixture metadata from the lock;
- derive opening/closing market centre with the existing V1 representation;
- run the already-frozen V1 regime-adjusted direction evaluator unchanged.

Important current WIP status:

- preregistration exists;
- implementation file exists;
- **tests have NOT yet been added**;
- **dedicated CI has NOT yet been added**;
- **no PR has been opened for the evaluator**;
- therefore this branch is **not canonical main** and must not be treated as completed.

The correct next coding step after transfer is:

1. add fail-closed evaluator regression tests;
2. add dedicated offline evaluator CI with production `.pkl` hash guard;
3. verify there is no network/provider transport;
4. compare branch vs fresh main;
5. open separate PR;
6. run full CI;
7. fresh-main check;
8. exact-head merge only if green;
9. immediately update `PROJECT_CONTINUITY.md`.

## 16. PR #401 — late no-goal historical totals probe (closed / unmerged)

PR #401:

`Guarded probe for late no-goal historical totals`

State:

**closed / NOT merged**

Head:

`58758a5748d21fc7350731918832b92a1c44493b`

Result:

- configured The Odds API key was on a Free plan;
- historical odds endpoint was unavailable;
- result status from provider path: `HISTORICAL_UNAVAILABLE_ON_FREE_USAGE_PLAN`;
- no credits consumed: **185 -> 185**;
- production model hash unchanged;
- PR deliberately closed without merge.

Interpretation:

this is a research-access probe only. It does **not** add canonical code/data to main and must not be treated as a completed historical late-no-goal market dataset.

## 17. PR #402 — Betfair BASIC direct-access probe (closed / unmerged)

PR #402:

`Probe Betfair BASIC direct access`

State:

**closed / NOT merged**

Head:

`0fd81f343e83bcfa0eae22b0355d27cbe362e4bd`

Zero-cost probe result:

- unauthenticated BASIC direct file access returned HTTP 403;
- `DownloadFile` access returned HTTP 403;
- `GetCollectionOptions` access returned HTTP 403;
- no merge required.

Interpretation:

unauthenticated direct Betfair BASIC access is blocked in the tested path. No canonical project code/data resulted from this probe.

## 18. PR #403 — public Smarkets live-archive probe (closed / unmerged)

PR #403:

`Probe public Smarkets live archive for late no-goal prices`

State:

**closed / NOT merged**

Head:

`029b03a29ff3b21c89708a0117908ad88a844cf7`

Research-only public archive probe facts:

- scanned **234** Smarkets live archive files;
- covered **200** top-5 events in the final scan;
- no provider keys used;
- no paid requests used;
- production model hash unchanged;
- results were extracted externally;
- PR deliberately closed without merge.

Interpretation:

this probe establishes only that the public Smarkets live archive was inspected through a zero-cost research path. Because the PR was not merged, it is not canonical main code/data and must not be treated as a durable project dataset unless its extracted result is separately materialized and reviewed.

## 19. Canonical corner research state at end of day

Strongest supported corner result:

> opening `FAIR_CENTRE` contains replicated out-of-sample information about whether the Bet365 corner market will later undergo a material repricing.

This is a **repricing magnitude/risk** result.

Not yet supported:

> FAIR_CENTRE provides statistically confirmed individual repricing direction after controlling contemporaneous league-day market regime.

V1 direction status:

**inconclusive / SAMPLE_TOO_SMALL**

V2 direction status:

**WAIT_FOR_COHORT**

No V2 odds have been opened.

No real V2 immutable lock exists.

No real V2 acquisition-plan instance exists from future data.

No V2 raw odds artifact exists.

No V2 statistical evaluation exists.

## 20. Current V2 execution pointer

Current authoritative metadata provenance:

- run: `35424349695`;
- artifact: `10578826642`;
- digest: `sha256:d486527409bed8e4a0cc11ed562ac7574e9362f3c9c83808038b90918d9388e4`.

Current state:

**`WAIT_FOR_COHORT`**

Next real live action is **not** an odds call.

It is:

> rerun the same metadata-only V2 planner later, after enough future matches have actually finished.

Do not lower:

- 5-league requirement;
- >=2 blocks per league;
- >=12 pooled blocks;
- >=80 metadata potential pairs;
- >=40 actual comparable pairs;
- concordance >=0.60;
- p <0.10;
- 20,000 permutations;
- seed `20260918`.

If/when the first authoritative future run returns `COHORT_LOCKED`:

1. create the metadata-bound immutable lock;
2. verify `selection_sha256` and `fixture_metadata_sha256`;
3. generate deterministic offline acquisition plan;
4. record both artifacts;
5. only then design a separate controlled live odds acquisition PR;
6. raw acquisition must use the exact locked fixture IDs and immutable fixture metadata;
7. only after full acquisition may the frozen offline evaluator produce the direction verdict.

## 21. End-of-day safety state

Still binding:

- `NO_BET`;
- research-only;
- no automatic model promotion;
- research/training != production promotion;
- production `.pkl` must not change as a research side effect;
- no mass clean/reset/format;
- no post-result weakening of frozen gates;
- no opened OOT retuning;
- no synthetic replacement of missing selected fixtures;
- free/read-only checks before paid actions;
- no paid provider-plan upgrade without explicit user approval;
- GitHub `main` + live Supabase remain source of truth;
- Vercel must be checked when deployment/live-site state matters.

## 22. Transfer-critical state

For a new account/chat:

- first read this entire `PROJECT_CONTINUITY.md`;
- then read `AGENTS.md`;
- then verify fresh GitHub `main`;
- then inspect open branches/PRs;
- do **not** assume the WIP evaluator branch is merged;
- do **not** repeat closed V1 research;
- do **not** open V2 odds while status is WAIT_FOR_COHORT;
- do **not** treat PR #401 or #402 as canonical merged project state;
- continue the current coding task from the WIP evaluator branch only after checking fresh main for conflicts.


---

# Continuity update — 2026-09-26 — V2 offline frozen evaluator completed

This section supersedes the 2026-09-19 transfer note that described the evaluator as WIP.

## PR #405 — offline frozen evaluator

Merged to `main` as:

`3abb807dca9f88bdabb269998ff760f1f3cb9662`

Final PR head:

`b1006223094f978c5965d24a29e371723b0167e4`

Canonical files now in `main`:

- `research/CORNER_REGIME_ADJUSTED_DIRECTION_V2_EVALUATOR.md`;
- `corner_regime_adjusted_direction_v2_evaluator.py`;
- `tests/test_corner_regime_adjusted_direction_v2_evaluator.py`;
- `.github/workflows/corner-regime-adjusted-direction-v2-evaluator.yml`.

The old branch:

`research/corner-regime-v2-offline-evaluator`

is now historical/superseded. Do not continue from it. The canonical evaluator implementation is the one merged by PR #405 from:

`research/corner-regime-v2-offline-evaluator-fresh`.

## Frozen evaluator contract

The evaluator is strictly offline-only.

Required inputs:

1. immutable V2 cohort-lock manifest;
2. matching deterministic V2 offline odds-acquisition plan;
3. immutable raw-odds artifact.

Before any normalization/statistics it validates:

- lock identity;
- acquisition-plan identity;
- `selection_sha256`;
- `fixture_metadata_sha256`;
- raw artifact SHA-256 provenance;
- exact locked fixture membership;
- no duplicate raw responses;
- no raw responses for non-locked fixture IDs;
- one raw response for every locked fixture ID.

If any locked raw response is missing:

`status = ACQUISITION_INCOMPLETE`

and:

`statistical_evaluation_performed = false`

In that state the evaluator does **not**:

- call the Bet365 corner normalizer;
- reconstruct FAIR_CENTRE;
- calculate centre_delta;
- calculate pairwise concordance;
- run permutations;
- produce a direction verdict.

This prevents a partial provider acquisition from silently becoming a smaller post-hoc evaluation sample.

## Complete-acquisition path

Only after every locked fixture has a captured raw odds response, the evaluator:

- uses exact immutable `selected_fixture_metadata` from the lock;
- uses the already-existing Bet365 full-time corner normalizer;
- uses the unchanged opening/closing market-centre representation;
- preserves selected cohort identity;
- permits structurally invalid/missing market rows to become ineligible only at normalization;
- never replaces/backfills an ineligible selected fixture;
- invokes the already-frozen V1 regime-adjusted direction evaluator unchanged.

Frozen downstream direction contract remains:

- direction score = `-opening_lambda` / `-FAIR_CENTRE`;
- regime block = league + UTC kickoff date;
- within-block unordered pairwise concordance;
- ties omitted;
- >=30 eligible rows;
- >=4 leagues with comparable pairs;
- >=8 contributing regime blocks;
- >=40 actual comparable pairs;
- concordance >=0.60;
- 20,000 regime-preserving permutations;
- seed `20260918`;
- one-sided p <0.10.

Allowed evaluated verdicts remain:

- `INDIVIDUAL_DIRECTION_DISCRIMINATION_REPLICATED`;
- `INDIVIDUAL_DIRECTION_DISCRIMINATION_NOT_CONFIRMED`;
- `SAMPLE_TOO_SMALL`.

No new thresholds, feature search, sign changes or post-result tuning were introduced.

## Regression/CI proof

Dedicated evaluator regression tests cover:

- incomplete acquisition stops before normalizer/statistics;
- complete synthetic acquisition reaches the frozen evaluation orchestration;
- structurally ineligible selected fixtures are reported without replacement;
- non-locked raw fixture rejection;
- duplicate raw response rejection;
- lock/acquisition-plan mismatch rejection;
- selection/fixture-metadata identity mismatch rejection;
- raw artifact digest mismatch rejection;
- no-network/no-live-transport source guard.

Dedicated workflow:

`Corner Regime-Adjusted Direction V2 Evaluator`

passed fully.

Full repository validations also passed:

- Research PR Validation;
- Product PR Validation;
- Bundesliga PR Validation;
- Serie A PR Validation;
- Ligue 1 PR Validation;
- Eredivisie PR Validation.

Production `.pkl` hash guard passed.

## Current V2 execution pointer after evaluator merge

The live/prospective state is still the last authoritative metadata state:

**`WAIT_FOR_COHORT`**

Latest authoritative metadata provenance remains:

- run `35424349695`;
- artifact `10578826642`;
- digest `sha256:d486527409bed8e4a0cc11ed562ac7574e9362f3c9c83808038b90918d9388e4`.

That run occurred on 2026-09-19 and found:

- 0 finished future fixtures after cutoff;
- 0 candidate future regime blocks;
- 0 metadata potential pairs;
- 0 locked fixtures;
- no V2 odds opened.

Now that the offline evaluator is canonical, the full pre-live chain is ready:

1. metadata-only planner;
2. immutable metadata-bound cohort lock;
3. deterministic offline odds-acquisition plan;
4. frozen offline evaluator.

The next real live action remains a **metadata-only** V2 inventory check using the same frozen planner. It must not open odds.

If a future metadata check returns `WAIT_FOR_COHORT`, remain blocked and do not change gates.

If it first returns `COHORT_LOCKED`:

1. materialize/validate the immutable lock;
2. record `selection_sha256` and `fixture_metadata_sha256`;
3. generate the deterministic offline acquisition plan;
4. record lock + plan;
5. only then design a separately authorized live odds-acquisition PR;
6. after complete raw acquisition, pass the immutable raw artifact to the canonical evaluator.

## Safety remains binding

- research-only;
- `NO_BET`;
- no automatic model promotion;
- no production `.pkl` changes as research side effect;
- no paid provider-plan upgrade without explicit approval;
- no odds access while metadata state is WAIT_FOR_COHORT;
- no fixture reselection/backfill after lock;
- no weakening of metadata or statistical gates;
- no opened-sample retuning.

---

# Continuity update — 2026-09-26 — second V2 metadata check remains WAIT_FOR_COHORT

This section supersedes the previous execution pointer that referenced the 2026-09-19 zero-fixture metadata state.

## PR #407 — execution harness only

PR #407:

`Run 2026-09-26 metadata-only V2 cohort recheck`

Exact head:

`62420be164e744be2db2a7b08da5921f53476746`

The PR was used only to trigger the already-merged metadata-only workflow after all exact-head CI checks were green.

The live marker was:

- added only after required CI passed;
- placed as the first PR-body line per the hardened trigger contract;
- removed immediately after `live-metadata` entered `in_progress`.

PR #407 was then closed **without merge** after the authoritative result was captured.

No contract/code from this execution harness is canonical main.

## Authoritative 2026-09-26 metadata-only run

Workflow run:

`36218178333`

Immutable artifact:

- artifact ID: `10898320900`;
- digest: `sha256:276812a4c34c4c1fac5ea9c3f45e82c997bbda85a8fc629eb0c930f76577d635`;
- size: 23,329 bytes.

Safety:

- provider requests = **5 / 10**;
- fixture-list metadata only;
- odds endpoint used = false;
- market prices opened = false;
- match outcomes used = false;
- football-state used = false;
- paid subscription used = false;
- production `.pkl` hash guard = PASS.

Frozen cutoff remains:

`2026-09-19T00:00:00Z`

Prior excluded fixture IDs remain:

**151**

## Current metadata inventory

Observed:

- live fixture metadata rows returned = **231**;
- normalized finished future fixtures after cutoff = **43**;
- qualifying league-day candidate blocks = **10**;
- candidate fixtures inside those blocks = **43**;
- metadata potential pairs = **74**.

Blocks by league:

- EPL = 2;
- La Liga = 2;
- Serie A = 2;
- Bundesliga = 2;
- Ligue 1 = 2.

Therefore all five leagues now satisfy the frozen per-league requirement of >=2 blocks.

The pooled lock gate still fails:

- pooled qualifying blocks = **10 / 12**;
- metadata potential pairs = **74 / 80**.

Binding planner status remains:

**`WAIT_FOR_COHORT`**

No cohort has been locked:

- selected blocks = 0;
- selected fixture IDs = 0.

## Interpretation

V2 has progressed materially since the 2026-09-19 metadata run:

- previous normalized future fixtures: 0;
- current normalized future fixtures: 43;
- previous candidate blocks: 0;
- current candidate blocks: 10;
- previous metadata potential pairs: 0;
- current metadata potential pairs: 74.

However, this is still **not** `COHORT_LOCKED`.

Relative to the preregistered metadata gate, the current inventory is short by:

- 2 qualifying pooled blocks;
- 6 metadata potential pairs.

This distance is descriptive only.

Do not:

- lower 12 pooled blocks;
- lower 80 potential pairs;
- manually choose two blocks;
- open odds for the existing 43 fixtures;
- pre-lock fixture IDs;
- run the direction evaluator;
- substitute current 74 potential pairs for the later >=40 actual comparable-pair statistical gate.

## Current execution pointer

The full pre-live V2 chain is now canonical and ready:

1. metadata-only planner;
2. metadata-bound immutable cohort-lock validator;
3. deterministic offline odds-acquisition planner;
4. frozen offline evaluator.

The live state remains:

**`WAIT_FOR_COHORT`**

The next allowed live action is another run of the **same metadata-only planner** after more future matches have finished.

Only when the first authoritative future result is exactly:

`COHORT_LOCKED`

may the project:

1. materialize the exact metadata-bound immutable cohort lock;
2. record `selection_sha256` and `fixture_metadata_sha256`;
3. generate the deterministic offline acquisition plan;
4. record lock + plan provenance;
5. create a separate explicitly authorized live odds-acquisition PR.

Until then:

- no V2 odds;
- no market-price reads;
- no live acquisition workflow;
- no direction statistic;
- no betting/staking;
- no production promotion.

The strongest confirmed corner result remains replicated **repricing magnitude/risk via FAIR_CENTRE**.

Regime-adjusted direction remains unresolved.

---

# Continuity update — 2026-09-26 — immediate V2 metadata recheck unchanged

At user request, the already-frozen metadata-only planner was run again immediately rather than waiting for another full league round.

Execution harness:

- PR #409;
- exact head `8ebab42da35d69f11d199975011a2128b7f9c194`;
- exact-head CI passed before live marker insertion;
- marker was removed immediately after the live job was created;
- PR #409 was closed **without merge** after the result.

Authoritative run:

`36218898253`

Immutable artifact:

- ID `10898297066`;
- digest `sha256:eb163d097dc2713b8f8f03370eacead91a15d3a38c0757e48b301d82e799446c`;
- size 23,329 bytes.

Safety remained intact:

- 5 metadata requests;
- no odds endpoint;
- no market prices;
- no match outcomes;
- no football-state input;
- no paid subscription;
- production `.pkl` unchanged.

Result was exactly unchanged from the immediately preceding authoritative metadata check:

- 231 provider fixture metadata rows;
- 43 normalized future finished fixtures;
- 10 qualifying league-day blocks;
- 43 candidate fixtures in those blocks;
- 74 metadata potential pairs;
- 2 blocks in each of all five leagues.

Binding state:

**`WAIT_FOR_COHORT`**

Frozen shortfall remains:

- 10 / 12 pooled blocks;
- 74 / 80 metadata potential pairs.

No V2 cohort lock exists.

No V2 odds acquisition is authorized.

Operational note:

because this immediate duplicate check produced identical provider inventory, do not spend further metadata requests repeatedly without a plausible provider-inventory change. The next metadata-only run should be triggered only when newly finished league-day inventory is reasonably expected or another specific operational reason exists.

All previously frozen V2 gates remain unchanged.

---

# Continuity update — 2026-09-26 — V2B 10/74 cohort is now immutably locked

This section supersedes the prior V2 `WAIT_FOR_COHORT` execution pointer for the active direction experiment.

## Why V2B was created

At explicit user instruction, the operational metadata gate was changed from V2's:

- 12 pooled qualifying blocks;
- 80 metadata potential pairs;

to a new experiment:

`CORNER_REGIME_ADJUSTED_DIRECTION_V2B`

with:

- 10 pooled qualifying blocks;
- 74 metadata potential pairs.

This was done as a **new experiment**, not by rewriting V2 history.

Important methodological note:

- fixture metadata density had already been observed;
- no V2B odds/market prices had been opened;
- therefore V2B is a post-metadata / pre-odds operational amendment;
- the downstream statistical direction gate remains unchanged.

The original V2 remains historically valid as `WAIT_FOR_COHORT` under its original 12/80 metadata gate.

## PR #411 — V2B implementation

Merged as:

`385df56a54d36a8326f02ae07c02dd868111dca1`

Added:

- `research/CORNER_REGIME_ADJUSTED_DIRECTION_V2B.md`;
- `corner_regime_adjusted_direction_v2b.py`;
- `corner_regime_adjusted_direction_v2b_lock.py`;
- `tests/test_corner_regime_adjusted_direction_v2b.py`;
- dedicated V2B offline CI.

Frozen V2B metadata gate:

- >=2 blocks per league;
- >=10 pooled blocks;
- >=74 metadata potential pairs.

Frozen downstream statistical gate remains:

- >=30 eligible normalized rows;
- >=4 leagues with comparable pairs;
- >=8 contributing blocks;
- >=40 actual comparable pairs;
- concordance >=0.60;
- 20,000 regime-preserving permutations;
- seed `20260918`;
- p <0.10.

## PR #412 — immutable lock materialization workflow

Merged as:

`277f53c3717c468c21ac704e1ca041bd5a91c007`

Authoritative offline lock run:

`36219786013`

Immutable lock artifact:

- artifact ID: `10899325930`;
- digest: `sha256:ad6bba499cc12abf5ca10732d88e0403565e2582e6c6c8a642ca7bb81248726f`;
- size: 9,198 bytes.

Source immutable metadata artifact:

- run `36218898253`;
- artifact `10898297066`;
- digest `sha256:eb163d097dc2713b8f8f03370eacead91a15d3a38c0757e48b301d82e799446c`.

The source artifact digest was verified before replanning.

No provider call was made while materializing the V2B lock.

## Current V2B locked cohort

Binding status:

**`IMMUTABLE_COHORT_LOCKED`**

Locked cohort:

- selected blocks = **10**;
- selected fixtures = **43**;
- metadata potential pairs = **74**;
- blocks by league:
  - EPL = 2;
  - La Liga = 2;
  - Serie A = 2;
  - Bundesliga = 2;
  - Ligue 1 = 2.

This exact 43-fixture cohort is now frozen.

No fixture may be:

- removed;
- replaced;
- reordered for selection purposes;
- backfilled;
- rediscovered from provider metadata.

## Immutable hashes

`selection_sha256`:

`sha256:9f4470ee2e11d94e821e37bf1e3a5d9ebd40da893290d0c636c1ed3c62600f73`

`fixture_metadata_sha256`:

`sha256:dd057a3fc9c6a069f4717ecc7f3863f1e7dc991e6b01e82a4c84f13c40271bbb`

These hashes bind the exact selected blocks, fixture IDs and immutable fixture metadata.

Fixture metadata includes:

- fixture_id;
- league;
- league_id;
- kickoff_utc;
- home_team;
- away_team.

## Safety state

Lock materialization was:

- offline-only;
- no odds endpoint;
- no market-price reads;
- no outcomes;
- no football-state inputs;
- no paid action;
- no Supabase writes;
- no production model change.

Production `.pkl` hash guard passed.

The lock explicitly sets:

- `odds_acquisition_authorized = false`;
- `betting_enabled = false`;
- `production_promotion_authorized = false`.

## Current execution pointer

The project no longer waits for additional finished fixtures for V2B.

The next allowed step is now:

**generate the deterministic offline odds-acquisition plan from immutable lock artifact `10899325930`.**

That plan must:

- consume only this immutable lock;
- preserve exact 43 fixture IDs;
- preserve immutable fixture metadata;
- verify `selection_sha256`;
- verify `fixture_metadata_sha256`;
- define deterministic request batches;
- prohibit fixture reselection/backfill;
- keep live odds acquisition disabled until a separate controlled live PR is created.

Only after the acquisition plan is frozen may live odds requests be made.

The later statistical direction test remains unchanged and must still pass the >=40 actual comparable-pair gate after normalization.

---

# Continuity update — 2026-09-26 — V2B deterministic acquisition plan materialized

PR #414 merged as:

`8809fc7b61b2a1d9807a536a8d4de1a876cc2e2c`

Canonical module:

`corner_regime_adjusted_direction_v2b_odds_plan.py`

Preregistration:

`research/CORNER_REGIME_ADJUSTED_DIRECTION_V2B_ODDS_PLAN.md`

Authoritative offline plan workflow run:

`36220204953`

Immutable acquisition-plan artifact:

- artifact ID: `10899305926`;
- digest: `sha256:8fe2203443f4e59a5800fd7315df6d333a19771e9827d3cad64ef4f658119c56`;
- size: 3,142 bytes.

Source immutable lock:

- run `36219786013`;
- artifact `10899325930`;
- digest `sha256:ad6bba499cc12abf5ca10732d88e0403565e2582e6c6c8a642ca7bb81248726f`.

The acquisition plan verifies and preserves:

- `selection_sha256 = sha256:9f4470ee2e11d94e821e37bf1e3a5d9ebd40da893290d0c636c1ed3c62600f73`;
- `fixture_metadata_sha256 = sha256:dd057a3fc9c6a069f4717ecc7f3863f1e7dc991e6b01e82a4c84f13c40271bbb`;
- exact 43 fixture IDs;
- exact immutable fixture metadata;
- exact fixture order.

Deterministic batches:

- batch 1 = **30** fixture IDs;
- batch 2 = **13** fixture IDs;
- total planned odds requests = **43**.

Resume rule:

`REQUEST_ONLY_MISSING_IDS_FROM_SAME_LOCKED_COHORT`

The plan explicitly forbids:

- fixture reselection;
- fixture replacement;
- backfill;
- provider fixture discovery.

Authorization state in the plan remains:

- `live_odds_acquisition_authorized = false`;
- `requires_explicit_live_authorization = true`;
- `fixture_reselection_allowed = false`;
- `betting_enabled = false`;
- `production_promotion_authorized = false`.

No provider request was made while building the plan.

## Current execution pointer

The V2B cohort is locked and the deterministic acquisition plan is now frozen.

The next step is a **separate controlled live odds-acquisition PR** that must:

1. consume only artifact `10899305926`;
2. verify its digest;
3. consume only the exact locked fixture IDs;
4. make no fixture-list/discovery requests;
5. fetch only the corner odds endpoint for the planned IDs;
6. preserve raw responses immutably;
7. if partial, resume only missing IDs from the same cohort;
8. never evaluate a partial acquisition;
9. keep production `.pkl` unchanged.

---

# Continuity update — 2026-09-26 — V2B raw odds acquisition complete

PR #416 merged as:

`5902c6fb99e34b03f97e20638ac824c25b6b6cd7`

Canonical live-acquisition module/workflow:

- `corner_regime_adjusted_direction_v2b_acquisition.py`;
- `.github/workflows/corner-regime-adjusted-direction-v2b-acquisition.yml`;
- `research/CORNER_REGIME_ADJUSTED_DIRECTION_V2B_LIVE_ACQUISITION.md`.

The V2B cohort was already frozen before acquisition:

- 10 league-day blocks;
- 43 selected fixtures;
- 74 metadata potential pairs;
- `selection_sha256 = sha256:9f4470ee2e11d94e821e37bf1e3a5d9ebd40da893290d0c636c1ed3c62600f73`;
- `fixture_metadata_sha256 = sha256:dd057a3fc9c6a069f4717ecc7f3863f1e7dc991e6b01e82a4c84f13c40271bbb`.

Source immutable lock:

- run `36219786013`;
- artifact `10899325930`;
- digest `sha256:ad6bba499cc12abf5ca10732d88e0403565e2582e6c6c8a642ca7bb81248726f`.

Source deterministic acquisition plan:

- run `36220204953`;
- artifact `10899305926`;
- digest `sha256:8fe2203443f4e59a5800fd7315df6d333a19771e9827d3cad64ef4f658119c56`.

## Authoritative acquisition run

Workflow run:

`36222282829`

Batch 1:

- planned requests = 30;
- captured raw responses = 30;
- missing locked fixtures = 13;
- status = `ACQUISITION_PARTIAL`;
- no normalization;
- no statistical evaluation;
- artifact `10898524057`;
- digest `sha256:5a15902ea9b73cc778bd8a116010f83edf24af38973dcf45de619e4a729f0fee`.

Batch 2:

- planned requests = 13;
- used batch-1 raw artifact as same-run resume;
- fetched only the 13 remaining locked IDs;
- captured locked raw responses after completion = **43**;
- missing locked fixtures = **0**;
- status = `ACQUISITION_COMPLETE`;
- no normalization;
- no statistical evaluation.

Final immutable complete raw artifact:

- artifact ID `10899611444`;
- digest `sha256:c2f5313efad4afb8663d9980f5ea004f52fe02827a83b5c99a8b775c35498a57`;
- size 15,623 bytes.

Total provider raw-odds requests:

**43 = 30 + 13**

There were no:

- fixture-list requests;
- provider fixture discovery;
- reselection;
- replacement;
- backfill;
- outcomes;
- football-state features;
- paid subscription use;
- production `.pkl` changes.

Production artifact hash guards passed.

## Current execution pointer

The V2B acquisition phase is complete.

Do **not** make more provider requests for this locked cohort.

The next step is now strictly offline:

1. use complete raw artifact `10899611444`;
2. verify digest `sha256:c2f5313efad4afb8663d9980f5ea004f52fe02827a83b5c99a8b775c35498a57`;
3. use only immutable V2B lock `10899325930`;
4. use only immutable V2B plan `10899305926`;
5. normalize raw odds with the already-frozen Bet365 corner normalizer;
6. preserve selected cohort identity;
7. never backfill structurally ineligible rows;
8. run the unchanged V1/V2 regime-adjusted direction statistic;
9. preserve the unchanged statistical gate:
   - >=30 eligible rows;
   - >=4 leagues with comparable pairs;
   - >=8 contributing regime blocks;
   - >=40 actual comparable pairs;
   - concordance >=0.60;
   - 20,000 regime-preserving permutations;
   - seed `20260918`;
   - one-sided p <0.10.

At this point no V2B statistical result has yet been inspected.

The raw acquisition being complete does not imply signal confirmation.

---

# Continuity update — 2026-09-26 — V2B regime-adjusted corner direction final result

The V2B direction block is now statistically evaluated and closed.

Canonical evaluator implementation was merged through PR #418 as:

`fbd66a5201a2bbcf1b51d25c7134b56f4fe04399`

Preregistered evaluator contract:

`research/CORNER_REGIME_ADJUSTED_DIRECTION_V2B_EVALUATOR.md`

Canonical evaluator:

`corner_regime_adjusted_direction_v2b_evaluator.py`

## Frozen cohort and provenance

The V2B cohort was frozen before any V2B corner odds were opened:

- selected regime blocks = **10**;
- selected fixtures = **43**;
- metadata potential pairs = **74**;
- two selected league-day blocks in each of EPL, La Liga, Serie A, Bundesliga and Ligue 1.

Immutable cohort identity:

- `selection_sha256 = sha256:9f4470ee2e11d94e821e37bf1e3a5d9ebd40da893290d0c636c1ed3c62600f73`;
- `fixture_metadata_sha256 = sha256:dd057a3fc9c6a069f4717ecc7f3863f1e7dc991e6b01e82a4c84f13c40271bbb`.

Immutable lock:

- run `36219786013`;
- artifact `10899325930`;
- digest `sha256:ad6bba499cc12abf5ca10732d88e0403565e2582e6c6c8a642ca7bb81248726f`.

Immutable acquisition plan:

- run `36220204953`;
- artifact `10899305926`;
- digest `sha256:8fe2203443f4e59a5800fd7315df6d333a19771e9827d3cad64ef4f658119c56`;
- frozen batching = 30 + 13.

Complete raw acquisition:

- run `36222282829`;
- artifact `10899611444`;
- digest `sha256:c2f5313efad4afb8663d9980f5ea004f52fe02827a83b5c99a8b775c35498a57`;
- 43 / 43 locked raw responses;
- zero missing;
- no fixture discovery/reselection/replacement/backfill;
- total provider odds requests = 43.

## Important operational amendment

Historical V2 expected a metadata stopping rule of 12 blocks / 80 metadata potential pairs.

After metadata availability was observed but **before any V2B odds were opened**, V2B was separately preregistered with:

- minimum 2 blocks per league unchanged;
- pooled metadata gate = **10 blocks / 74 potential pairs**.

Therefore V2B must **not** be described as a fully untouched replication of the original V2 12/80 metadata stopping rule.

The final statistical direction test itself was **not weakened**:

- >=30 eligible normalized rows;
- >=4 leagues with comparable pairs;
- >=8 contributing regime blocks;
- >=40 actual comparable pairs;
- concordance >=0.60;
- 20,000 regime-preserving permutations;
- seed `20260918`;
- one-sided p <0.10.

## First evaluator execution attempt was non-statistical

Workflow run:

`36222975287`

Result artifact:

- `10899821631`;
- digest `sha256:ae0f6e2b88cd5df211699c56d9c513539cac2999915b60e87d78c74c189a5f1c`.

The immutable source digests verified, but the inherited ZIP loader only matched paths containing `/raw/odds/`, while the GitHub artifact stored files as root-level `raw/odds/<fixture_id>.json`.

Consequently that attempt reported:

- captured raw responses = 0;
- missing = 43;
- status = `ACQUISITION_INCOMPLETE`;
- statistical evaluation performed = false;
- verdict = null.

This attempt is **not** a statistical result.

No normalizer, FAIR_CENTRE, concordance or permutation statistic was run.

The only amendment was a path-normalization fix plus a regression test for root-level artifact layout. No sample/statistical parameter changed.

## Authoritative successful evaluation

Authoritative workflow run:

`36223204711`

Immutable evaluation artifact:

- artifact ID `10899842049`;
- digest `sha256:7d4ecad191518cc551567ad1513b5f6c53121d56154a6de86b51b99d54f078ff`;
- size 4,120 bytes.

Evaluation completeness:

- locked fixtures = **43**;
- captured locked raw responses = **43**;
- eligible normalized rows = **43**;
- ineligible selected fixtures = **0**;
- missing selected fixtures = **0**.

Rows by league:

- EPL = 9;
- La Liga = 9;
- Serie A = 9;
- Bundesliga = 8;
- Ligue 1 = 8.

Frozen sample gate result:

- contributing leagues = **5**;
- contributing regime blocks = **9**;
- actual comparable pairs = **42**;
- concordant pairs = **25**;
- sample gate = **PASS**.

Observed concordance:

`25 / 42 = 0.5952380952380952`

Frozen minimum:

`0.60`

Permutation result:

- 20,000 permutations;
- seed `20260918`;
- one-sided p = **0.207939603019849**.

Frozen maximum p-value:

`< 0.10`

## Final verdict

**`INDIVIDUAL_DIRECTION_DISCRIMINATION_NOT_CONFIRMED`**

`direction_discrimination_confirmed = false`

This is **not** a `SAMPLE_TOO_SMALL` outcome.

The frozen sample gate passed. The direction hypothesis failed the frozen confirmation gate because:

- concordance = 0.595238 < 0.60;
- p = 0.207940 > 0.10.

## Diagnostics only

League concordance:

- Bundesliga = 5 / 7 = 0.7143;
- EPL = 0 / 7 = 0.0000;
- La Liga = 6 / 7 = 0.8571;
- Ligue 1 = 6 / 9 = 0.6667;
- Serie A = 8 / 12 = 0.6667.

Overall centre-movement diagnostics:

- positive = 9;
- negative = 4;
- zero = 30;
- positive share among non-zero = 0.6923076923.

Regime-adjusted top-minus-bottom score diagnostic:

`0.14700833159517418`

These diagnostics must not be used to exclude EPL, reverse the score, change thresholds or otherwise retune V2B after opening the sample.

## Binding interpretation

The replicated `FAIR_CENTRE` **repricing magnitude/risk** signal remains valid.

What V2B does **not** confirm is a stronger claim:

> after controlling for contemporaneous league-day market regime, lower opening FAIR_CENTRE does not currently show sufficient frozen evidence to predict the individual match's repricing direction.

Therefore:

- do not turn V2B into a live direction betting rule;
- do not lower the concordance threshold;
- do not relax the p-value gate;
- do not exclude unfavorable leagues post hoc;
- do not rerun a tuned version on these same 43 matches and call it replication.

## Safety

The complete block remained research-only:

- no match outcomes;
- no football-state/CORNERS10 inputs;
- no betting/staking;
- no production promotion;
- no Supabase writes;
- production `.pkl` hash guards passed;
- no provider calls were made during evaluation.

## Current execution pointer

The V2B individual-direction hypothesis is now **closed as NOT CONFIRMED** on the frozen 43-match cohort.

The next research step should not try to rescue this same direction rule on the opened sample.

The strongest surviving corner-market finding is still:

**opening FAIR_CENTRE carries replicated information about the probability/magnitude of material pre-match repricing, but not a confirmed regime-adjusted direction.**

A safe next block is therefore to use already-opened datasets only for **hypothesis generation**, and preregister any new directional mechanism on a future unseen cohort before opening its odds.

No additional provider request is required to close or reinterpret V2B.

---

# Continuity update — 2026-09-26 — FAIR_CENTRE simple timing filter not portable

After closing V2B direction as NOT CONFIRMED, a secondary retrospective portability audit tested whether the already-replicated FAIR_CENTRE repricing-risk signal could support a simple operational timing rule.

Experiment:

`CORNER_REPRICING_TIMING_POLICY_V1`

Canonical implementation:

`corner_repricing_timing_policy_v1.py`

Contract:

`research/CORNER_REPRICING_TIMING_POLICY_V1.md`

Result:

`research/CORNER_REPRICING_TIMING_POLICY_V1_RESULTS.md`

Implementation/audit PR:

- PR #420;
- merged as `d22e025057443e9deb141e74481c786d00e907c0`.

Authoritative audit run:

`36225197468`

Immutable artifact:

- ID `10900099199`;
- digest `sha256:2f3c41a393e7cfad67cc26f00bad1c5184372557244c1ae403451bb345617785`;
- size 7,724 bytes.

## Evidence boundary

All three evaluation cohorts were already opened in prior research.

Therefore this is:

- secondary retrospective reuse;
- not an untouched prospective replication;
- not a new betting/execution validation.

The frozen risk predictor was fitted only on the original 55-row discovery cohort.

Frozen policy reused without search:

- top 25% risk per league = `WAIT`;
- remaining 75% = `STABLE_OPEN`.

Frozen original-55 material-move threshold:

`0.362835012901983`

No provider calls were made.

## Cohort results

### Fresh 50

WAIT versus STABLE_OPEN:

- material-move prevalence = **53.33% vs 11.43%**;
- risk ratio = **4.67**;
- mean movement magnitude difference = **+0.230884**.

Consistent with WAIT policy.

### V1 46

WAIT versus STABLE_OPEN:

- material-move prevalence = **14.29% vs 28.13%**;
- risk ratio = **0.508**;
- mean movement magnitude difference = **-0.024117**.

Both relationships reverse.

This cohort is not consistent with the WAIT policy.

### V2B 43

WAIT versus STABLE_OPEN:

- material-move prevalence = **23.08% vs 6.67%**;
- risk ratio = **3.46**;
- mean movement magnitude difference = **+0.136950**.

Consistent with WAIT policy.

## Pooled descriptive view

Across 139 later rows:

- WAIT rows = 42;
- STABLE_OPEN rows = 97;
- WAIT material-move prevalence = **30.95%**;
- STABLE_OPEN material-move prevalence = **15.46%**;
- pooled risk ratio = **2.00**;
- WAIT minus STABLE mean movement magnitude = **+0.117011**.

The pooled effect is favorable but cannot erase the complete reversal in V1_46.

## Binding classification

**`NOT_PORTABLE_AS_SIMPLE_WAIT_FILTER`**

The simple rule:

> top 25% FAIR_CENTRE risk => WAIT

must not be promoted to product/betting/execution logic from current evidence.

Do not:

- tune the 25% cutoff on these opened cohorts;
- discard V1_46;
- weight cohorts post hoc;
- claim the pooled RR=2.0 proves a stable timing edge.

The stronger surviving conclusion remains narrower:

> FAIR_CENTRE contains replicated information about repricing magnitude/risk, but neither a stable individual direction rule nor a portable simple WAIT/STABLE execution rule has been established.
