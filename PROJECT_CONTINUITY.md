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

## Independent football-state direction idea

A conceptually stronger future direction mechanism would use an independent football-only signal for the sign of movement and FAIR_CENTRE only for repricing risk/magnitude.

The canonical football-only signal available in the repository is CORNERS10.

However, current 2026/27 corner-history coverage is not sufficient to reconstruct exact point-in-time CORNERS10 for the opened market cohorts across all required leagues without introducing a new external data source:

- `public.match_statistics` currently has 0 rows;
- `public.league_corner_results` currently has 0 rows;
- current EPL 2026/27 rows in `public.matches` have no populated home/away corner counts.

Do not synthesize missing CORNERS10 histories from goals or later data.

A future CORNERS10-vs-opening-market-centre direction experiment requires a timestamp-safe current-season corner-result source first.

## Supabase security advisory discovered during read-only source audit

A read-only Supabase schema inspection returned a critical advisory that Row Level Security is disabled on five public tables:

- `public.teams`;
- `public.predictions`;
- `public.match_statistics`;
- `public.league_prediction_ledger`;
- `public.epl_ai_market_pair_ledger`.

This is a security/configuration issue, not a corner-research result.

Do **not** blindly enable RLS in production: enabling it without appropriate policies could break application/client access.

Before remediation:

1. identify which client/server roles read or write each table;
2. define explicit select/insert/update policies where needed;
3. test policies safely;
4. then enable RLS through a reviewed migration.

No RLS change was made during this audit.

## Current research pointer

Closed findings:

- FAIR_CENTRE repricing magnitude/risk = replicated;
- regime-adjusted individual direction = not confirmed;
- simple top-25%-risk WAIT filter = not portable.

The next useful direction research should introduce genuinely new independent information rather than keep tuning opening-market state on the same opened cohorts.

Preferred candidate remains:

**football-only expected corner pressure/total minus opening market centre**

but only after a reliable point-in-time current-season corner-history source is established.

---

# Continuity update — 2026-09-26 — V2B CORNERS10 replay feasibility established

A zero-cost source/identity feasibility audit was completed for the frozen 43-fixture V2B cohort.

Experiment:

`V2B_CORNERS10_REPLAY_FEASIBILITY`

Workflow run:

`36227211286`

Immutable artifact:

- ID `10900784704`;
- digest `sha256:66c83b96f8c1143397aca660701d0a7f5950c3b59a1bd0158bbefe6501d7ecfb`;
- size 2,634 bytes.

Frozen cohort source remained the immutable V2B lock:

- artifact `10899325930`;
- digest `sha256:ad6bba499cc12abf5ca10732d88e0403565e2582e6c6c8a642ca7bb81248726f`;
- 43 fixtures.

## What was checked

Only public/repository-owned Football-Data corner-result sources were used:

- 2025/26 top-flight season;
- 2026/27 top-flight season;
- EPL, La Liga, Serie A, Bundesliga, Ligue 1.

The audit used continuous point-in-time history across the season boundary and counted only matches strictly before each locked fixture.

It did **not**:

- read V2B odds;
- compute opening/closing market features;
- calculate centre_delta;
- test direction;
- make Odds API requests;
- write Supabase;
- modify production models.

## Source/identity result

All frozen fixtures matched uniquely:

**43 / 43**

Therefore provider-to-Football-Data fixture identity is no longer the blocker for this research path.

## Canonical CORNERS10 availability

Fixtures with >=10 prior top-flight corner-result matches for **both teams**:

**31 / 43**

By league:

- EPL = 6 / 9;
- La Liga = 6 / 9;
- Serie A = 7 / 9;
- Bundesliga = 6 / 8;
- Ligue 1 = 6 / 8.

Binding feasibility status:

**`PARTIAL_REPLAY_FEASIBLE`**

The 12 ineligible fixtures are caused by insufficient prior top-flight history, primarily promoted/returning clubs.

Examples:

- Hull = 4 prior top-flight matches;
- Ipswich = 4;
- Coventry = 4;
- Racing Santander = 6;
- Malaga = 6;
- Deportivo A Coruna = 6;
- Venezia = 4;
- Frosinone = 4;
- Schalke = 3;
- Elversberg = 3;
- Paderborn = 3;
- Le Mans = 4;
- Troyes = 4.

No lower-division history was synthesized or used to fill those gaps.

## Current research pointer

The next safe research step is now possible offline:

> construct the canonical pre-match CORNERS10 football-state signal for the exact 31 eligible V2B fixtures and explore whether an independent football-only signal explains the sign of already-opened market centre movement.

Important boundary:

- this will be hypothesis generation on an opened sample, not independent confirmation;
- the eligible 31-fixture subset is frozen by the feasibility rule and must not be altered after viewing direction results;
- the 12 ineligible fixtures must remain explicit and cannot be backfilled/replaced;
- any promising mechanism must later be preregistered and tested on a new unseen market cohort before being treated as evidence.

The previously closed findings remain unchanged:

- FAIR_CENTRE repricing magnitude/risk = replicated;
- regime-adjusted individual direction = not confirmed;
- simple top-25%-risk WAIT filter = not portable.

---

# Continuity update — 2026-09-28 — V2B CORNERS10 direction hypothesis explored

The next post-V2B hypothesis-generation block has been completed and merged through PR #430.

Merge commit:

`c4e32bbb186f97f1cac119d8107ebc38b568cc65`

Experiment:

`V2B_CORNERS10_DIRECTION_HYPOTHESIS_V1`

This block used only the exact 31 fixtures previously frozen as CORNERS10-replay-feasible by PR #427.

The other 12 V2B fixtures remained ineligible and were not replaced or backfilled.

## Signal tested

Using only prior top-flight corner history:

`corners10_total = 0.5 * (home_for10 + home_against10 + away_for10 + away_against10)`

`football_gap = corners10_total - opening_lambda`

The sign of football_gap was compared with the already-opened V2B market `centre_delta`.

This was hypothesis generation only, not independent confirmation.

## Authoritative result

Workflow run:

`36427498130`

Artifact:

- ID `10971841803`;
- digest `sha256:4bf2ef0c7defa48c6fef5cc96b56e08309a6cacdd0aed872e88759590264a4f1`;
- size 2,647 bytes.

Evaluated rows:

**31**

Observed zero-movement rows:

**21**

Comparable non-zero direction rows:

**10**

Concordant:

**8 / 10 = 0.80**

League diagnostics:

- Bundesliga 2/2;
- EPL 1/2;
- La Liga 2/2;
- Ligue 1 1/1;
- Serie A 2/3.

However, the preregistered exploratory consistency condition failed:

- positive football-gap mean centre_delta = +0.132574;
- negative football-gap mean centre_delta = **+0.032076**, not negative;
- Pearson football_gap vs centre_delta = -0.138894;
- Spearman = 0.013111.

Final classification:

**`WEAK_OR_INCONSISTENT_DIRECTION_HYPOTHESIS`**

Do not interpret the 8/10 subset agreement as an 80% predictive direction edge. Only 10/31 eligible fixtures had non-zero movement, while the continuous relationship was weak and the negative-gap group did not move down on average.

## Current corner-market research state

Still supported:

- FAIR_CENTRE repricing magnitude/risk = replicated.

Not supported as reliable portable rules:

- regime-adjusted individual direction;
- simple top-25% FAIR_CENTRE WAIT filter;
- current scalar CORNERS10 football-gap direction mechanism.

The next useful research step should introduce a genuinely different pre-match direction mechanism or a more informative target structure, rather than tune this opened 31-fixture sample.

No further tuning of the current CORNERS10 formula, thresholds or league subset is allowed on these opened rows.



---

# Continuity update — 2026-09-28 — Stage-B mechanism screen completed

A bounded, zero-cost mechanism screen was completed for the proposed two-stage corner
market direction structure.

Research record:

`research/CORNER_STAGE_B_MECHANISM_SCREEN_V1.md`

No new provider odds were requested, no Supabase rows were written, and no direction
model was fitted on V2B outcomes.

Four mechanism families were screened:

- `RESULT_STRENGTH_TRAJECTORY_5`;
- `CORNER_TREND_5V5`;
- `SHOT_QUALITY_TREND`;
- `CROSS_MARKET_H2H_LEAD`.

## Selected feasibility winner

**`RESULT_STRENGTH_TRAJECTORY_5`**

Reason:

- it uses result/Elo state rather than corner-history level or opening corner-market state;
- it reuses the existing leakage-safe team-strength trajectory implementation;
- it is reconstructable from free prior completed-match data;
- it avoids reopening the formally closed SHOTS10 family;
- it does not require a new paid provider call.

Using the already-frozen V2B prior-history counts, a strict five-prior-top-flight-match
trajectory state is reconstructable for:

**34 / 43 V2B fixtures**

This is only a feasibility result. It is not a direction-accuracy result.

The 34 comes from:
- all 31 existing CORNERS10-feasible fixtures (both teams >=10 prior top-flight matches);
- plus three La Liga fixtures whose promoted/returning side has 6 prior top-flight matches;
- the remaining nine fixtures contain at least one team with only 3-4 prior top-flight matches.

## Rejected / deferred candidates

`CORNER_TREND_5V5`:
- technically available for 31/43;
- rejected as the primary next mechanism because it reuses the same corner-history family
  and is too close to post-hoc retuning of the opened CORNERS10 signal.

`SHOT_QUALITY_TREND`:
- not selected because SHOTS10 / HS-AS-HST-AST feature-family retuning is already closed;
- reopening requires genuinely richer information such as timestamp-safe true xG or
  shot-location quality.

`CROSS_MARKET_H2H_LEAD`:
- conceptually independent, but not reconstructable for V2B from current durable data;
- read-only live audit on 2026-09-28 found no rows in
  `league_h2h_bookmaker_snapshots`, only 2 EREDIVISIE rows in
  `league_multi_market_snapshots`, and top-five `odds_snapshots` ending on
  2026-09-11, before the V2B cutoff 2026-09-19.

## Current execution pointer

Next bounded block:

> reconstruct and freeze the exact 34-fixture `RESULT_STRENGTH_TRAJECTORY_5` V2B feature
> cohort without reading V2B odds, then preregister one small interpretable Stage-B mapping.

Important:
- do not inspect row-level V2B direction and then search signs/thresholds/formulas;
- any V2B direction evaluation remains hypothesis generation only;
- confirmation still requires a genuinely new unseen market cohort.


---

# Continuity update — 2026-09-28 — V2B result-strength Stage-B features frozen

The next bounded corner-direction block has been completed without opening any new
market-direction information.

Experiment:

`V2B_RESULT_STRENGTH_TRAJECTORY_FREEZE_V1`

Primary mapping:

`JOINT_PERFORMANCE_RESIDUAL_5_SIGN_V1`

Formula frozen before direction evaluation:

`stage_b_score = home_performance_residual_5 + away_performance_residual_5`

- score > 0 -> UP;
- score < 0 -> DOWN;
- score == 0 -> NO_CALL.

No fitted weights, thresholds, league-specific signs or subset search are allowed.

## Authoritative zero-cost freeze

Workflow run:

`36434578760`

Successful live-zero-cost job:

`108969276571`

Artifact:

- ID `10975465958`;
- digest `sha256:d30f4231e7e0a9149d0869ac6d775eac9d2182316593610f2b42637afc26dbe3`;
- generated at branch head `b7c5f00a458931ff9a4264aeff4754ddad81a127`.

Exact five-match eligible cohort:

**34 / 43**

By league:

- EPL 6;
- La Liga 9;
- Serie A 7;
- Bundesliga 6;
- Ligue 1 6.

Eligible fixture identity hash:

`sha256:ccfd8c7cdc7b80a9ea2c725bc0da792ead21cd2232f495c6041eecc699edb1a1`

Frozen feature-only calls:

- UP = **16**;
- DOWN = **18**;
- NO_CALL = **0**.

These counts are not market-direction results.

## Safety proof

The successful job confirmed:

- direction test = false;
- V2B odds read = false;
- opening_lambda read = false;
- centre_delta read = false;
- Odds API requests = 0;
- Supabase operations = 0;
- production model operations = 0;
- production `.pkl` hashes unchanged.

The first CI attempt found only a test-harness issue involving NaN equality in the
leakage regression. The test was corrected without weakening any research rule, and
the repeated regression run passed.

## Current execution pointer

The exact Stage-B feature cohort and sign rule are now frozen.

Next bounded block may evaluate this exact frozen mapping against the already-opened V2B
market-direction artifact, but only as **hypothesis generation**.

The evaluator must:

1. consume the exact artifact ID/digest and eligible-fixture hash above;
2. never alter the mapping after reading direction;
3. preserve all leagues and all 34 eligible fixture identities;
4. report zero movement separately from UP/DOWN-comparable rows;
5. not introduce a Stage-A threshold based on the same opened outcomes;
6. keep confirmation reserved for a genuinely new unseen cohort.

Still binding:

- FAIR_CENTRE repricing magnitude/risk = replicated;
- reliable portable direction remains unconfirmed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-28 — V2B result-strength Stage-B evaluated and closed

The frozen `JOINT_PERFORMANCE_RESIDUAL_5_SIGN_V1` Stage-B mapping has now been
evaluated against the already-opened V2B market rows.

Experiment:

`V2B_RESULT_STRENGTH_TRAJECTORY_EVALUATOR_V1`

Workflow run:

`36436521309`

Authoritative evaluator artifact:

- ID `10975498533`;
- digest `sha256:0cf19ad84659227ad85197c4d3e8f6453a6f67db65f213e521f35dd86c07f004`;
- exact frozen feature cohort remained 34 fixtures.

No provider call, Supabase write, model training or production promotion occurred.

## Result

Evaluated rows:

**34**

Observed V2B market movement inside those rows:

- UP = 7;
- DOWN = 3;
- ZERO = 24.

Direction-comparable rows:

**10**

Concordant:

**6 / 10 = 0.60**

Frozen consistency gate required pooled concordance **>0.60**, so this condition failed.

By league:

- Bundesliga 2/2 = 1.00;
- EPL 1/2 = 0.50;
- La Liga 1/2 = 0.50;
- Ligue 1 0/1 = 0.00;
- Serie A 2/3 = 0.6667.

Supporting leagues with >=2 comparable rows and concordance >0.50:

**2**, below the frozen requirement of >=3.

Call-group mean centre movement:

- frozen UP calls: **+0.126077**;
- frozen DOWN calls: **+0.054838**.

The DOWN group therefore moved upward on average instead of downward.

Continuous association:

- Pearson = +0.126471;
- Spearman = +0.143616.

Final classification:

**`WEAK_OR_INCONSISTENT_DIRECTION_HYPOTHESIS`**

## Binding conclusion

The exact result/Elo residual Stage-B mapping is closed on V2B.

Do not:

- reverse its sign;
- threshold its score;
- change the five-match window;
- fit weights after this result;
- exclude unfavorable leagues;
- combine it with a post-hoc Stage-A threshold on these same V2B outcomes.

The Stage-A FAIR_CENTRE repricing magnitude/risk result remains separately supported.
Reliable individual direction remains unresolved.

## Current execution pointer

Continue direction research only by introducing another genuinely independent
point-in-time information family.

Do not reopen the already-seen families by same-sample transformation:

- CORNERS10;
- SHOTS10 / HS-AS-HST-AST;
- result/Elo residual Stage B;
- FAIR_CENTRE opening-state direction.

Next step: perform another bounded **source/mechanism feasibility screen** before any
new direction outcome comparison.

Still binding:

- NO_BET;
- no automatic model promotion;
- research/training != production promotion;
- free/read-only feasibility checks before paid acquisition.


---

# Continuity update — 2026-09-28 — V2B true-xG source feasibility established

A new independent Stage-B source family has passed point-in-time source feasibility.

Experiment:

`V2B_TRUE_XG5_REPLAY_FEASIBILITY_V1`

Workflow run:

`36438275056`

Artifact:

- ID `10976063737`;
- digest `sha256:a5431c36071fe378791c7d4ace446133fcada6a5b2ba67e51b0dacea7a0de28c`.

Source:

public Understat true xG/npxG league history for 2025/26 + 2026/27.

All five source leagues/seasons were fetched without paid credentials.

## Identity and coverage

After source-driven alias normalization:

**43 / 43 V2B fixtures identity-matched**

Strict five-prior-match true-xG feasibility:

**34 / 43**

By league:

- EPL 6/9;
- La Liga 9/9;
- Serie A 7/9;
- Bundesliga 6/8;
- Ligue 1 6/8.

The nine ineligible fixtures are caused by promoted/returning clubs with only 3-4
prior top-flight xG rows. No lower-division backfill was used.

## Safety boundary

This feasibility audit did not read:

- V2B market rows;
- opening lambda / FAIR_CENTRE;
- centre_delta;
- observed direction.

It made:

- zero Odds API requests;
- zero Supabase writes;
- zero production-model operations.

Production .pkl hashes remained unchanged.

## Current execution pointer

True xG/npxG is now the preferred next Stage-B candidate because:

- it is genuinely richer than SHOTS10 counts;
- source feasibility is established across all five V2B leagues;
- exact point-in-time five-match features exist for 34 fixtures;
- no market-direction result has been used to select an xG mapping.

Next block:

> freeze one simple, interpretable xG-based total-pressure mapping for the exact
> 34-fixture xG5 cohort before any direction comparison.

Do not:

- search xG formulas after opening direction;
- fit weights on V2B;
- change league subset;
- backfill lower divisions;
- reopen closed CORNERS10/SHOTS10/result-Elo mappings.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- individual direction remains unresolved;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-28 — true-xG Stage-B mapping frozen

After true-xG source feasibility passed, one mapping was frozen before opening any
new market-direction comparison.

Experiment:

`V2B_TRUE_XG_STAGE_B_FREEZE_V1`

Mapping:

`POOLED_2025_NPXG_ENVIRONMENT_SIGN_V1`

Previous-season pooled top-five baseline:

**2.8041087623 npxG**

The baseline used 3,504 completed 2025/26 Understat team-match rows across EPL,
La Liga, Serie A, Bundesliga and Ligue 1.

Frozen formula:

- expected home npxG = 0.5 * (home attack npxG5 + away npxGA5);
- expected away npxG = 0.5 * (away attack npxG5 + home npxGA5);
- joint expected npxG = sum;
- score = joint expected npxG - 2.8041087623;
- score >0 -> UP;
- score <0 -> DOWN.

No fitted weight, league-specific threshold, opening line, FAIR_CENTRE or market
direction was used.

## Frozen artifact

Workflow run:

`36442273923`

Artifact:

- ID `10978762060`;
- digest `sha256:e48adcc90274fbb06b6d915d0e1bb521d75cbcc564a86a6290f17da3cd8f189f`.

Exact cohort:

**34 / 43**

Eligible fixture hash:

`sha256:ccfd8c7cdc7b80a9ea2c725bc0da792ead21cd2232f495c6041eecc699edb1a1`

Frozen feature hash:

`sha256:f4128f41a541788a4690bd8f1065cef468622494fe56de2a561a4ba07b59b0a5`

Frozen calls:

- UP = **30**;
- DOWN = **4**;
- NO_CALL = **0**.

This strong UP imbalance was observed from feature values only. It is not a market
result and does not authorize rebalancing or threshold adjustment.

## Current execution pointer

Next bounded block:

> evaluate the exact frozen true-xG Stage-B artifact against the already-opened V2B
> market-direction artifact.

Because the frozen calls are 30/4, the evaluator must contextualize raw concordance
rather than treating a high hit rate alone as evidence.

Still prohibited:

- change pooled baseline;
- use league-specific xG thresholds;
- switch to another xG formula after direction is opened;
- combine Stage A through a post-hoc threshold;
- claim confirmation from V2B.

Still binding:

- opened-sample evaluation only;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-28 — true-xG Stage-B evaluated and closed

The exact frozen true-xG mapping has been evaluated on the opened V2B sample.

Experiment:

`V2B_TRUE_XG_STAGE_B_EVALUATOR_V1`

Workflow run:

`36443401120`

Artifact:

- ID `10978848942`;
- digest `sha256:966521425bbed4a589e6e1c9b59d335b519ce2a0cd7784724f895c2e64d6358c`.

## Result

Frozen rows:

**34**

Observed movement:

- UP 7;
- DOWN 3;
- ZERO 24.

Comparable non-zero movers:

**10**

Frozen mapping concordance:

**7 / 10 = 0.70**

However, frozen calls were strongly imbalanced:

- 30 UP;
- 4 DOWN.

All 10 comparable movers received an UP call. The four DOWN calls all had zero
market movement.

Therefore:

- constant-UP baseline = **7/10 = 0.70**;
- Stage-B excess over constant UP = **0.00**;
- UP recall = 1.00;
- DOWN recall = 0.00;
- balanced accuracy = **0.50**.

Frozen DOWN-call mean centre_delta:

**0.000000**, not negative.

Continuous score relationship:

- Pearson = +0.325976;
- Spearman = +0.097325.

Final classification:

**`WEAK_OR_INCONSISTENT_DIRECTION_HYPOTHESIS`**

## Binding conclusion

Close `POOLED_2025_NPXG_ENVIRONMENT_SIGN_V1`.

Do not retune:

- pooled baseline;
- xG/npxG weights;
- horizon;
- league subset;
- call balance;
- Stage-A threshold.

The 7/10 raw number is not a direction edge because it exactly equals the constant-UP
baseline and provides no DOWN discrimination.

Reliable individual direction remains unresolved.

## Current execution pointer

The following Stage-B families are now closed on this opened V2B sample:

- scalar CORNERS10 football-gap;
- result/Elo residual mapping;
- absolute true-npxG environment mapping.

SHOTS10 same-family retuning was already closed.

Next work should be a **new source/time-provenance feasibility screen**, not another
formula search on these families.

Priority candidates:

1. genuinely point-in-time squad availability / confirmed lineup state, if a historical
   first-seen source exists;
2. full-calendar congestion/travel including cup and European fixtures, not league-only
   rest proxies;
3. pre-match corner-market microstructure from independent books, if the existing locked
   raw V2B artifact already contains cross-book information at the relevant timestamp.

Do free/read-only source audits before any new paid acquisition.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- individual direction remains unconfirmed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-28 — Understat tactical-pressure source feasible

A new independent source family has passed point-in-time feasibility.

Experiment:

`V2B_UNDERSTAT_TACTICAL_PRESSURE5_FEASIBILITY_V1`

Workflow run:

`36444258107`

Artifact:

- ID `10979534783`;
- digest `sha256:c44f2494d53e627c04aa21b5cc6d733fd4d7373004e959f77892b6af9c9d77a2`.

Source:

public Understat prior-match:

- deep;
- deep_allowed;
- PPDA;
- PPDA_allowed.

All required fields were present across EPL, La Liga, Serie A, Bundesliga and Ligue 1.

## Coverage

Identity:

**43 / 43 matched**

Strict five-prior-tactical-match feasibility:

**34 / 43**

By league:

- EPL 6/9;
- La Liga 9/9;
- Serie A 7/9;
- Bundesliga 6/8;
- Ligue 1 6/8.

The same nine promoted/returning fixtures remain below five prior top-flight rows.
No lower-division backfill was used.

## Method safety

Snapshots use only rows strictly before target kickoff.

PPDA dicts are normalized as `att / def` with finite positive denominator; malformed
values fail closed.

No V2B market row, opening line, FAIR_CENTRE, centre_delta or observed direction was read.

## Current execution pointer

The source is suitable for one separately frozen Stage-B hypothesis.

Next bounded block:

> freeze one simple and interpretable tactical-pressure mapping for the exact 34-fixture
> cohort before opening direction.

Important:

- lower PPDA means more aggressive pressing, so orientation must be frozen explicitly;
- no fitted weights;
- no league-specific threshold;
- no outcome-based feature selection;
- no Stage-A threshold selection on V2B.

Still binding:

- scalar CORNERS10 Stage B = closed;
- result/Elo Stage B = closed;
- absolute true-npxG Stage B = closed;
- SHOTS10 same-family tuning = closed;
- FAIR_CENTRE repricing magnitude/risk = replicated;
- reliable direction remains unconfirmed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-28 — territorial-depth Stage-B frozen

After tactical-pressure source feasibility passed, one primary mapping was frozen before
opening any new V2B direction comparison.

Experiment:

`V2B_DEEP_STAGE_B_FREEZE_V1`

Mapping:

`POOLED_2025_DEEP_ENVIRONMENT_SIGN_V1`

PPDA was deliberately excluded from the primary mapping to avoid mixing an inverse
pressure metric with absolute deep counts without an independent normalization contract.

## Frozen artifact

Workflow run:

`36448872259`

Artifact:

- ID `10982056918`;
- digest `sha256:e92112d98805a06e2452ce70c365735c2a2dd308a7a62be66b1081182fa7f812`.

Pooled completed-2025/26 top-five baseline:

**12.8561643836 deep environment**

from **3,504** valid team-match rows.

Exact cohort:

**34 / 43**

Eligible fixture hash:

`sha256:ccfd8c7cdc7b80a9ea2c725bc0da792ead21cd2232f495c6041eecc699edb1a1`

Frozen feature hash:

`sha256:7d114e4fb36ef08dc9e2e7998bc4560ea1b10b28e6296743a68ca08bb073b483`

Frozen calls:

- UP = **28**;
- DOWN = **6**;
- NO_CALL = **0**.

This imbalance was observed before market direction and must not be corrected post-hoc.

## Current execution pointer

Next bounded block:

> evaluate this exact frozen deep/deep_allowed mapping against the already-opened V2B
> market-direction artifact.

The evaluator must include a constant-UP comparison and balanced-direction diagnostics so
that an imbalanced 28/6 call distribution cannot create a misleading raw hit rate.

Still prohibited:

- move baseline;
- switch to PPDA;
- fit weights;
- change horizon;
- exclude leagues;
- add Stage-A threshold from the same V2B outcomes.

Still binding:

- opened-sample hypothesis generation only;
- FAIR_CENTRE repricing magnitude/risk remains replicated;
- reliable individual direction remains unconfirmed;
- NO_BET;
- no automatic production promotion.

---

# Continuity update — 2026-09-29 — territorial-depth Stage-B evaluated and closed

The exact frozen `POOLED_2025_DEEP_ENVIRONMENT_SIGN_V1` mapping has now been
evaluated against the already-opened V2B market-direction artifact.

Experiment:

`V2B_DEEP_STAGE_B_EVALUATOR_V1`

Workflow run:

`36579933258`

Artifact:

- ID `11039795640`;
- digest `sha256:6bb5aa4131189a518b3e57a2878c615d67a2afe0e75ceb1d4c57975d6ee382f3`.

## Result

Frozen rows:

**34**

Observed movement:

- UP = 7;
- DOWN = 3;
- ZERO = 24.

Comparable non-zero movers:

**10**

Frozen deep mapping:

**6 / 10 = 0.60**

Constant always-UP baseline:

**7 / 10 = 0.70**

Stage-B excess over always-UP:

**-0.10**

Direction discrimination:

- UP recall = 0.8571;
- DOWN recall = 0.0000;
- balanced accuracy = **0.4286**.

Frozen DOWN-call group:

- 6 rows;
- 5 ZERO;
- 1 observed UP;
- 0 observed DOWN;
- mean centre_delta = **+0.136056**, not negative.

Continuous relationship:

- Pearson = -0.005102;
- Spearman = +0.100145.

Final classification:

**`WEAK_OR_INCONSISTENT_DIRECTION_HYPOTHESIS`**

## Binding conclusion

Close `POOLED_2025_DEEP_ENVIRONMENT_SIGN_V1`.

Do not:

- move the pooled deep baseline;
- switch to PPDA on this sample;
- reverse the sign;
- fit weights or a threshold;
- change the five-match horizon;
- drop unfavorable leagues;
- add a post-hoc Stage-A threshold.

The 6/10 raw result is worse than the 7/10 constant-UP baseline and provides no DOWN
discrimination.

## Current execution pointer

Reliable individual direction remains unresolved.

Closed opened-sample Stage-B families now include:

- CORNERS10 scalar gap;
- result/Elo residual;
- absolute true-npxG environment;
- absolute deep/deep_allowed environment;
- SHOTS10 same-family tuning.

Next bounded direction block should be a **new source/time-provenance feasibility audit**,
not another formula search on these opened feature families.

Priority:

1. inspect immutable raw V2B response structure for cross-book / market-microstructure
   information already paid for and already stored;
2. if insufficient, inspect full-calendar congestion/travel source feasibility;
3. keep availability externally gated unless a genuine point-in-time first-seen source
   becomes available.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- individual direction remains unconfirmed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-29 — existing V2B cross-book path closed

The immutable raw V2B odds artifact has now been audited directly for bookmaker diversity.

Experiment:

`V2B_CROSS_BOOK_RAW_FEASIBILITY_V1`

Workflow run:

`36582565629`

Audit artifact:

- ID `11040276332`;
- digest `sha256:e8f83be1ed950b53d32788b921b678971d8cb7bc4d8d4cf38a46104aea8626e2`.

Immutable raw source:

- artifact `10899611444`;
- digest `sha256:c2f5313efad4afb8663d9980f5ea004f52fe02827a83b5c99a8b775c35498a57`.

## Result

Raw responses:

**43 / 43**

Bookmaker-count distribution:

- 1 bookmaker = **43**;
- >=2 bookmakers = **0**.

Unique bookmaker:

**Bet365**

Bet365 coverage:

**43 / 43**

All 43 have Bet365 corner opening, closing and in-play structures, but these are states
of one bookmaker and are not cross-book microstructure.

Final status:

**`INSUFFICIENT_CROSS_BOOK_DIVERSITY`**

No direction target or centre_delta was read.

No provider request, Supabase write or production model operation occurred.

## Binding conclusion

The already-paid V2B raw artifact cannot support:

- bookmaker disagreement;
- consensus-vs-sharp;
- leader/laggard book;
- cross-book dispersion;
- multi-book direction.

Do not create a synthetic second bookmaker from Bet365 or its opening/closing states.

A future cross-book experiment would require a different source that demonstrably returns
>=2 independent bookmaker corner lines at the same timestamp.

## Current execution pointer

Move to the next independent zero-cost source feasibility block:

> full-calendar congestion / recovery / travel, including domestic cups and European
> fixtures where point-in-time historical schedules are available.

Do source coverage/time provenance first. Do not define a direction sign until feasibility
is established.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- individual direction remains unconfirmed;
- CORNERS10 / SHOTS10 / result-Elo / absolute npxG / absolute deep Stage-B mappings are closed;
- existing V2B cross-book path is now also closed;
- NO_BET;
- no automatic production promotion.

---

# Continuity update — 2026-09-29 — full-calendar congestion source feasible

The exact V2B 14-day pre-match calendar has now been reconstructed with materially more
complete information than the old league-only schedule proxy.

Experiment:

`V2B_FULL_CALENDAR_LOAD_FEASIBILITY_V1`

Workflow run:

`36586153137`

Artifact:

- ID `11041174634`;
- digest `sha256:366ac99df321757c0a12bf306c0bbef0512632adb29023c7b5465b06dc61be87`.

## Exact scope

Targets:

19–20 September 2026.

Lookback:

**14 days strictly before target date.**

League source:

Understat 2026/27.

Frozen official non-league manifest:

- UEFA Champions League;
- UEFA Europa League;
- Carabao Cup;
- relevant Coppa Italia fixtures.

Other top-five domestic/UEFA competitions were explicitly checked against their official
2026/27 calendars and fall outside this exact target window.

## Result

Identity matched:

**43 / 43**

Full-calendar feasible:

**43 / 43**

Final status:

**`FULL_43_RECONSTRUCTABLE_14D`**

The source change is material:

- 42/86 team-sides have >=1 non-league event in the 14-day window;
- 27/43 V2B fixtures change their load profile vs league-only;
- 25/86 team-sides have a different most-recent-match date;
- mean rest reduction among those changed sides = 3.84 days;
- home-minus-away rest differential changes in 15/43 fixtures.

Changed V2B fixtures by league:

- EPL 9/9;
- La Liga 6/9;
- Serie A 6/9;
- Bundesliga 3/8;
- Ligue 1 3/8.

## Binding interpretation

The prior negative league-only `SCHEDULE_V1` experiment does not close this family.
The full-calendar source contains genuinely new information that the old experiment did
not have.

Do not yet claim direction value.

No centre_delta, market row or V2B direction outcome was read.

## Current execution pointer

Next bounded block:

> freeze one simple full-calendar recovery/load Stage-B mapping before any direction join.

Requirements:

- use only frozen full-calendar load fields;
- no fitted weights;
- no post-outcome choice between 7d/14d windows;
- no league-specific threshold;
- no FAIR_CENTRE combination;
- keep travel separate until venue/distance provenance is audited.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- reliable individual direction remains unconfirmed;
- CORNERS10 / SHOTS10 / result-Elo / absolute npxG / absolute deep Stage-B mappings are closed;
- existing V2B cross-book path is closed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-29 — full-calendar recovery Stage-B frozen

The new full-calendar congestion source has now been converted into one frozen
outcome-blind Stage-B hypothesis.

Experiment:

`V2B_FULL_CALENDAR_REST_STAGE_B_FREEZE_V1`

Mapping:

`JOINT_FULL_REST_COHORT_MEDIAN_SIGN_V1`

Workflow run:

`36588058549`

Artifact:

- ID `11042123742`;
- digest `sha256:5157a50d2516aa7088eb1c89a0b95e8d31a8c328a6c0b8ee4488489ee8559918`.

## Frozen mapping

For each of all 43 V2B fixtures:

`joint_full_rest_days = home_full_rest_days + away_full_rest_days`

Feature-only cohort median:

**11.0 days**

`stage_b_score = joint_full_rest_days - 11.0`

- positive -> UP;
- negative -> DOWN;
- zero -> NO_CALL.

Frozen calls:

- UP = **17**;
- DOWN = **19**;
- NO_CALL = **7**.

Fixture identity hash:

`sha256:c2891591d871b3ad8432915761f90065f6941f9055204d4d0b5327d71e4e52ea`

Frozen feature hash:

`sha256:d876b37f9315a535a0a92ef9ff2f06e62a3c70321c96982ba6395ec7be5feec6`

## League distribution

- EPL: 1 UP / 8 DOWN / 0 NO_CALL;
- La Liga: 0 UP / 8 DOWN / 1 NO_CALL;
- Serie A: 4 UP / 1 DOWN / 4 NO_CALL;
- Bundesliga: 6 UP / 0 DOWN / 2 NO_CALL;
- Ligue 1: 6 UP / 2 DOWN / 0 NO_CALL.

This heterogeneity is frozen, not corrected.

Do not introduce league-specific medians or a different load feature after direction is
opened.

## Safety proof

The freeze read no V2B market row, opening line, FAIR_CENTRE or centre_delta.

No Odds API request, Supabase write, model training or production promotion occurred.

## Current execution pointer

Next bounded block:

> evaluate the exact frozen 43-fixture full-calendar rest Stage-B artifact against the
> already-opened V2B market-direction artifact.

Required:

- preserve exact 17/19/7 calls;
- keep NO_CALL and ZERO movement separate;
- compare against constant directions on the same comparable subset;
- report UP/DOWN recall, balanced accuracy, by-league results and continuous association;
- no threshold/sign/window/league change.

Still binding:

- opened-sample hypothesis generation only;
- FAIR_CENTRE repricing magnitude/risk remains replicated;
- reliable individual direction remains unconfirmed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-29 — full-calendar rest Stage-B evaluated and closed

The exact frozen `JOINT_FULL_REST_COHORT_MEDIAN_SIGN_V1` mapping has now been evaluated
against the already-opened V2B market-direction artifact.

Experiment:

`V2B_FULL_CALENDAR_REST_STAGE_B_EVALUATOR_V1`

Workflow run:

`36589336181`

Artifact:

- ID `11042867553`;
- digest `sha256:f45c216801e991d1629ecba347cc522360aa55059b142dbe6b70cf11b570810b`.

## Result

All rows:

**43**

Frozen calls:

- UP 17;
- DOWN 19;
- NO_CALL 7.

Observed movement:

- UP 9;
- DOWN 4;
- ZERO 30.

Direction-comparable rows after excluding frozen NO_CALL and observed ZERO:

**12**

Frozen rest mapping:

**7 / 12 = 0.5833**

Constant always-UP baseline on the same comparable subset:

**8 / 12 = 0.6667**

Stage-B excess:

**-0.0833**

Direction discrimination:

- UP recall = 0.625;
- DOWN recall = 0.500;
- balanced accuracy = **0.5625**.

Frozen call-group means:

- UP mean centre_delta = **+0.100342**;
- DOWN mean centre_delta = **+0.026434**.

The DOWN group mean has the wrong sign.

Continuous association:

- Pearson = +0.102621;
- Spearman = +0.078583.

Supporting leagues with >=2 comparable and concordance >0.50:

**3**

But pooled concordance and sign-alignment conditions fail.

Final classification:

**`WEAK_OR_INCONSISTENT_DIRECTION_HYPOTHESIS`**

## Binding conclusion

Close `JOINT_FULL_REST_COHORT_MEDIAN_SIGN_V1` on opened V2B.

Do not:

- move the 11-day threshold;
- introduce league-specific medians;
- reverse sign;
- switch to home-away rest differential;
- select 7d/14d counts;
- reassign NO_CALL;
- weight competitions;
- exclude unfavorable leagues;
- combine with FAIR_CENTRE post hoc.

The full-calendar source remains a valid and materially improved schedule reconstruction,
but this exact directional mechanism is not supported.

## Current execution pointer

Reliable individual direction remains unresolved.

Next bounded research block should use a genuinely different source family, not another
rest/congestion transformation on the opened V2B outcomes.

Priority candidates:

1. travel/venue burden with independently audited geography/distance provenance;
2. point-in-time squad availability / confirmed lineup state if a first-seen historical
   source becomes available.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- full-calendar schedule source is feasible;
- exact joint-rest direction mapping is closed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-29 — travel venue identity fully feasible

The first travel-specific source layer is now complete without using coordinates or
market outcomes.

Experiment:

`V2B_TRAVEL_VENUE_IDENTITY_FEASIBILITY_V1`

Workflow run:

`36591494472`

Artifact:

- ID `11044111558`;
- digest `sha256:8c895a500169760c1fe36fe5eeb40861d06d2aa23a4b26e15d3f580f3243837b`.

## Result

Immediately previous competitive fixture:

**86 / 86 team-sides resolved**

Both sides resolved:

**43 / 43 V2B fixtures**

Final status:

**`FULL_86_VENUE_IDENTITY_FEASIBLE`**

Previous fixture was away:

**39 / 86 sides**

Immediately previous fixture was non-league:

**25 / 86 sides**

Previous venue identity differs from target venue identity:

**72 / 86 sides**

The only first-pass identity gap was Rayo Vallecano because Football-Data uses
`Vallecano`. Adding that alias alone closed coverage from 85/86 to 86/86.

## Interpretation

For every frozen V2B team-side we now have a deterministic route identity:

`previous fixture venue -> target fixture venue`

This does not yet represent kilometers.

Do not infer distance from club-label inequality.

## Current execution pointer

Next bounded block:

> audit public stadium/club coordinate coverage for the exact unique venue identities
> present in the frozen route artifact.

Requirements:

- freeze coordinate source provenance;
- distinguish stadium coordinates from city-level fallback;
- report ambiguous/unresolved labels;
- no market rows or direction outcomes;
- no travel-direction formula until coordinate coverage is fixed.

Still binding:

- full-calendar aggregate-rest Stage B is closed as weak/inconsistent;
- FAIR_CENTRE repricing magnitude/risk remains replicated;
- reliable individual direction remains unconfirmed;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-09-29 — exact stadium coordinate layer complete; travel direction remains closed

The exact travel route identities are now fully mapped to stadium-level coordinates
without using market direction.

Experiment:

`V2B_TRAVEL_COORDINATE_FEASIBILITY_V1`

Workflow run:

`36596063770`

Coordinate artifact:

- ID `11046082462`;
- digest `sha256:f6b334614adde392ad9195c00c883ecf2d1e4d5f1d810b87e86c4d21ae549b02`.

Immutable route source:

- `V2B_TRAVEL_VENUE_IDENTITY_FEASIBILITY_V1`;
- artifact `11044111558`;
- digest `sha256:8c895a500169760c1fe36fe5eeb40861d06d2aa23a4b26e15d3f580f3243837b`.

## Coordinate result

Unique previous/target venue labels:

**93**

Stadium coordinates:

**93 / 93**

Club-coordinate fallbacks:

**0**

Ambiguous active venues:

**0**

Unresolved club identities:

**0**

Team-side routes with both endpoints resolved at stadium level:

**86 / 86**

Fixtures with both teams fully coordinate-feasible:

**43 / 43**

Final status:

**`FULL_86_STADIUM_COORDINATE_FEASIBLE`**

The final audit used batched English-Wikipedia pageprops -> Wikidata QID resolution,
then Wikidata club P115 -> stadium P625. Only 6 public HTTP requests were required.

Five generic English title collisions were disambiguated as football-club titles:
Chelsea, Crystal Palace, Everton, Fulham and Liverpool.

SC Freiburg required one source-backed current-venue override to
Europa-Park-Stadion (`Q64586775`) because Wikidata exposed two active
coordinate-bearing P115 values. OpenFootball independently identifies
Europa-Park-Stadion as SC Freiburg's current home.

No market row, centre_delta or direction target was read by this coordinate audit.

## Parallel travel-direction result now binding

While the coordinate audit was running, `main` independently completed the
city-centroid travel Stage-B path.

Frozen mapping:

`JOINT_TRAVEL_CITY_COHORT_MEDIAN_SIGN_V1`

Opened-sample result:

- comparable rows = **13**;
- concordant = **4 / 13 = 30.77%**;
- constant-UP baseline = **9 / 13 = 69.23%**;
- excess vs constant-UP = **-38.46 pp**;
- UP recall = **33.33%**;
- DOWN recall = **25.00%**;
- balanced accuracy = **29.17%**;
- final = **`WEAK_OR_INCONSISTENT_DIRECTION_HYPOTHESIS`**.

Therefore travel as an opened-sample corner-direction family is closed.

Do not use the improved stadium coordinates to:

- tune a new travel threshold on V2B;
- reverse the travel sign;
- switch to away-only/max travel;
- add a travel/rest interaction;
- choose favorable leagues;
- combine travel with FAIR_CENTRE post hoc.

## Current execution pointer

Exact stadium Haversine distances may still be computed as reusable infrastructure for
future unseen cohorts, but not as another direction test on the already-opened V2B sample.

For current direction research, move to a genuinely different information family
before any outcome join.

Preferred next source-feasibility direction:

1. **time-aligned market-path structure** using genuinely pre-move historical states if a
   durable source exists;
2. **cross-market relationships** from independent point-in-time markets if their
   timestamps and source coverage can be proven;
3. otherwise wait for an **unseen prospective cohort** rather than re-engineer opened
   travel/schedule features.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- individual corner-market direction remains unconfirmed;
- full-calendar rest and travel-city directional mappings are closed;
- exact stadium coordinate layer is infrastructure only on opened V2B;
- NO_BET;
- no automatic production promotion.


---

# Continuity update — 2026-10-02 — V2B raw source cannot support time-aligned corner paths

A dedicated structural audit of the already-paid V2B raw corner artifact is complete.

Experiment:

`V2B_CORNER_MARKET_PATH_SOURCE_AUDIT_V1`

Workflow run:

`37025543210`

Artifact:

- ID `11234538332`;
- digest `sha256:7b7be3476112b6f1cb2811d5d249c9cfb3f8bebc72c2752f47b533e07e4461d8`.

Immutable raw source:

- artifact `10899611444`;
- digest `sha256:c2f5313efad4afb8663d9980f5ea004f52fe02827a83b5c99a8b775c35498a57`.

## Structural finding

Across all 43 V2B raw corner payloads:

- exactly one bookmaker = **43/43**;
- bookmaker = Bet365 in **43/43**;
- `corner_line.opening` present = **43/43**;
- `corner_line.closing` present = **43/43**;
- `corner_line.inplay` present = **43/43**;
- timestamp/date/update fields = **0/43**;
- history/snapshot/timeline/sequence fields = **0/43**;
- multiple bookmakers = **0/43**.

Final status:

**`NO_TIME_ALIGNED_PATH_SOURCE`**

## Binding interpretation

The V2B endpoint artifact cannot be used to construct honest pre-move path features.

Do not derive or claim:

- slope;
- speed;
- acceleration;
- early path volatility;
- revision count;
- time since last move;
- cross-book dispersion;
- bookmaker lead/lag.

`closing` and `inplay` are not permissible substitutes for timestamped pre-decision
observations.

No new provider request is justified for the same endpoint payloads.

## Existing 1X2 path experiment

`PROSPECTIVE_MARKET_PATH_V1` remains separately frozen and active for timestamped 1X2
snapshots. It must not be expanded with new corner-path features.

## Current execution pointer

The next useful zero-cost block is source feasibility for a **new prospective corner-path
collector**, not retrospective engineering on V2B.

Before defining any Stage-B direction rule, prove whether current multi-market corner
infrastructure can persist repeated timestamped observations containing:

- fixture identity;
- observation timestamp;
- bookmaker;
- corner line;
- over/under prices;
- at least three pre-kickoff observations across a useful span.

If that prospective source is unavailable, move to another independent information
family rather than reuse opened schedule/travel/xG/deep features.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains replicated;
- reliable individual corner-market direction remains unconfirmed;
- rest and travel directional mappings are closed on opened V2B;
- exact stadium coordinate layer is infrastructure only;
- V2B raw endpoint source has no time-aligned path;
- NO_BET;
- no automatic production promotion.

---

# Continuity update — 2026-10-04 — six remaining corner signal families closed

Experiment:

`CORNER_SIX_SIGNAL_SCREEN_V1`

Authoritative workflow run:

`37179398571`

Artifact:

- ID `11294063833`;
- digest `sha256:92b958e6f5f8c911236f5e6451ed2f974d4e02af727637644dc2ad037cd78aa0`.

Evidence:

- V1_55 = 55;
- REP50 = 50;
- V1_46 = 46;
- V2B_43 = 43;
- total = **194 unique already-opened corner-market fixtures**.

No new prospective fixture collection occurred.

## Final six-family verdicts

1. `OPENING_PRICE_PRESSURE_DIRECTION_V1`
   -> **`NO_PORTABLE_OPENING_PRICE_PRESSURE_DIRECTION_SIGNAL`**

   Pooled comparable 73, balanced accuracy 43.16%, Spearman -0.1101,
   majority-direction baseline 79.45% vs signal raw accuracy 41.10%.

2. `OPENING_PRESSURE_LINE_TRANSITION_V1`
   -> **`NO_LINE_TRANSITION_MECHANICS_SIGNAL`**

   Actual line-step balanced accuracy 58.05%, but any-line-move AUC only 0.4792 and only
   2/4 cohorts were directionally positive. Not portable.

3. `CROSS_MARKET_MATCH_SHAPE_CORNER_GAP_V1`
   -> **`PROMISING_CROSS_MARKET_CORNER_DIRECTION_SIGNAL`**

   Historical match-shape corner-count model won 2025/26 MAE vs league mean in 3/3:
   EPL, La Liga, Serie A.

   On saved corner cohorts:
   - 117 usable rows;
   - 56 non-zero comparable direction rows;
   - balanced accuracy = 66.06%;
   - pooled Pearson = +0.6815;
   - pooled Spearman = +0.6239;
   - Spearman positive in 4/4 cohorts.

   Critical caveat:
   raw accuracy = 78.57% vs always-UP majority = 80.36%.
   DOWN recall = 45.45%, and V2B DOWN recall = 0%.

   Therefore this is a **promising rank/direction hypothesis**, not a confirmed betting
   edge or a 78.6% accuracy claim.

4. `REFEREE_CORNER_BIAS_DIRECTION_V1`
   -> **`NO_PORTABLE_REFEREE_CORNER_SIGNAL`**

   Historical referee model failed even in EPL; referee field absent in La Liga and
   Serie A source files. Current small direction diagnostic cannot override that gate.

5. `CORNER_ENV_VOLATILITY_INCREMENTAL_REPRICING_V1`
   -> **`NO_INCREMENTAL_VOLATILITY_REPRICING_SIGNAL`**

   Eligible 84.
   Volatility-vs-movement Spearman -0.0122.
   FAIR_CENTRE+volatility lost Brier and LogLoss in **0/4** held-out cohorts.
   Pooled deltas: +0.00548 Brier, +0.01224 LogLoss.

6. `COACH_LINEUP_AVAILABILITY_REGIME_CHANGE_V1`
   -> **`EXISTING_SOURCE_DATA_GAP_FOR_REGIME_CHANGE_SIGNAL`**

   Existing Football-Data schemas expose no manager/coach/lineup/injury/suspension
   point-in-time fields. Existing prospective availability lab remains externally gated
   and retrospective injury reconstruction remains prohibited.

## Binding interpretation

Only family #3 survives this retrospective screen.

Do not retune #3 on these opened 2026/27 corner movement cohorts:

- no sign reversal;
- no league selection;
- no threshold search;
- no dropping V2B;
- no coefficient fitting to centre_delta;
- no claim of tradable edge.

#1, #2, #4 and #5 are closed for same-sample feature/window/sign retuning.

#6 is source-gated rather than empirically rejected.

## Current execution pointer

For research without new data collection:

- preserve `CROSS_MARKET_MATCH_SHAPE_CORNER_GAP_V1` as the best surviving Stage-B
  hypothesis;
- do not call it confirmed;
- any further work on existing opened corner cohorts should be limited to method/safety
  documentation, not tuning;
- independent confirmation requires untouched evidence when the user later chooses to
  resume new-data work.

Still binding:

- FAIR_CENTRE repricing magnitude/risk remains the strongest confirmed Stage-A signal;
- individual Stage-B direction is not yet independently confirmed;
- NO_BET;
- no automatic production promotion.

---

# Continuity update — 2026-10-07 — multi-market 1X2 repricing representation closed

Research program:

`multi_market_repricing_state`

Child Issue:

`#573 — Multi-market state -> future 1X2 repricing vector`

Deterministic V5 result:

**`NO_STABLE_MULTI_MARKET_REPRICING_SIGNAL`**

## Frozen design

The experiment compared an identical temporal Ridge pipeline on exactly the same fixtures:

- baseline: Bet365 STANDARD/PRE-CLOSE 1X2 state only;
- candidate: the same 1X2 state plus O/U 2.5 and Asian Handicap state;
- target: later Bet365 closing 1X2 repricing in two log-ratio coordinates;
- reference: 2019/20–2023/24;
- validation: 2024/25;
- retrospective test: 2025/26;
- five leagues: EPL, La Liga, Serie A, Bundesliga, Ligue 1;
- no match outcomes;
- no paid API;
- no Supabase writes;
- no production operation or promotion.

All five leagues passed the preregistered zero-cost source/coverage gate.

## Validation 2024/25

Candidate minus 1X2-only baseline:

- MSE = **-0.00005356** (better);
- MAE = **+0.00016130** (worse).

Therefore the validation gate was already not fully passed.

## Retrospective test 2025/26

Candidate minus baseline:

- MSE = **-0.00007956** (better);
- MAE = **-0.00011262** (better);
- league-stratified 5,000-draw bootstrap 95% CI for MSE delta =
  **[-0.00015624, -0.00000395]**.

However the cross-league stability gate failed:

- Bundesliga MSE delta = **+0.00008991**;
- EPL = **+0.00005737**;
- Ligue 1 = **+0.00006907**;
- La Liga = **-0.00016175**;
- Serie A = **-0.00039097**.

The candidate worsened MSE in **3 of 5 leagues**, while the frozen contract allowed at most one.

## Binding interpretation

The pooled effect is interesting but not portable enough to count as a stable signal.

Do not rescue #573 on the same opened history by:

- adding corner-market state;
- selecting only La Liga / Serie A;
- changing Ridge alpha;
- changing the market feature subset;
- changing AH line scope;
- changing target coordinates;
- mining sign thresholds;
- reversing signs or dropping unfavorable leagues.

Historical closing targets through 2025/26 were already opened by related research, so they cannot be reused for iterative tuning.

Parent program status:

**`PROGRAM_DONE`**

Product status:

**NO_BET**

A future restart requires genuinely new prospectively frozen information or a new independent research question.

## 2026-10-08 — WEBSITE_H2H_BATCH_BUDGET_DRY_RUN_V1

- User corrected prior false source blocker: The Odds API league-wide H2H endpoint already batches **all provider-offered future fixtures of one league into one 1-market/1-region request** (typical one-credit cost). No new odds provider is necessary for this feature; coverage horizon is provider-limited.
- P0 #579 source root cause: paid odds snapshot GitHub Actions remain intentionally **manual-only**; API budget guard preserves 100-credit reserve. The last live market snapshot was 2026-09-11, and at 2026-10-08 read-only check there were 0 future EPL/product snapshots; the existing AI product bridge correctly cannot create future rows from absent markets.
- Implementation P1 #580: PR #591 merged exact-head after **7/7 required PR workflows PASS**, source head `9bbd2689c8fa4a5580c89544cf757cfd8e076738`, merge main `3877cc1bfa49ebb7dd3749e3e6e13860f92ba0fb`.
- New `odds_h2h_batch_dry_run.py` + `tests/test_odds_h2h_batch_dry_run.py` and Provider Budget PR Validation wiring. Plan is **OFFLINE_DRY_RUN_ONLY**; no API, Supabase, model or deployment operations. EPL-first Monday/Friday 12 UTC candidate windows; one league-wide `uk/h2h` quote batch costs max 1 credit; shared provider billing-cycle ceiling 80 used credits counts all consumers; existing 100 hard reserve, verified counter and >=48h gap requirements. Optional other leagues are preview-only.
- Critical contract: PR #591 **does not add cron to paid collectors or authorize a single paid call**. `.github/workflows/odds-snapshots.yml` and tests continue to forbid automatic paid collection. The dry-run cap is independent of real provider usage and is not proof that quota is currently available. The website's real upcoming AI predictions remain blocked until point-in-time odds return via a separately approved paid collection path.
- Autonomous ChatGPT Website Builder and Research Brain hourly tasks reenabled on 2026-10-08 following user request. Their activation does not authorize paid calls and does not reopen closed frozen research programs (#584/#585 remain blocked by independent source/provenance).
- Next engineering pointer: safe P1 follow-up plan for **explicit, bounded user-authorized paid activation** if desired; meanwhile continue independent read-only public API freshness/unknown states #581, front-end #582 and historical track record #583. No public Vercel production release without separate gate.
- Evidence: https://github.com/MaksimBlud/football-ai/pull/591 ; https://github.com/MaksimBlud/football-ai/issues/580 .


## 2026-10-10 — WEBSITE_MOBILE_MATCH_CARDS_V1, PR #601

- User identified a ~13-hour gap with no merged code and an unexpectedly disabled Frontend Builder. Frontend automation `6ac90b5ada548191a43bf8f06f610a98` was re-enabled on 2026-10-10 and retargeted to mobile match-detail UX; backend remains separate on #581 and PR #598.
- PR [#601](https://github.com/MaksimBlud/football-ai/pull/601) introduced real responsive match cards in `static/index_v2.html` for screens <=900px, three 1X2 outcome probabilities and already-saved bookmaker odds, a stable match-detail link, focus-visible navigation, fail-closed loading/error states and explicit data-source/freshness honesty: the public contract does not supply the market snapshot timestamp, so prices are labelled as saved, **not live**. No browser-side recalc of odds/EV. Tests in `tests/test_product_ui_contract.py` cover mobile, provenance warnings, keyboard links, and Node JS syntax.
- CI: **6/6 required PR workflows PASS** on exact source head `ff253530d3c532d437670ea3baf766a9a7f30e12` (Product, Research, Serie A, Bundesliga, Eredivisie, Ligue 1). Fresh `main` before merge `668f1841a753993478c2070b395eebb409581ae7`; PR clean/mergeable. Exact-head squash merged to `main` **`0ebec4089df38d7dc1922dd014073b71412b70e9`**.
- Independent Vercel **preview** `dpl_5YnYbaEEsqJBcvwjHc7tL3yqU7BW` READY: https://football-ai-real-epl-snapshot-pvrf0iym3-max-7d3e.vercel.app/ . HTTP home 200 with new card/freshness code; `/product-market-view` HTTP 200 with 20 matches, 20 model forecasts, 20 priced events. No production deployment done: stable production alias https://football-ai-real-epl-snapshot-max-7d3e.vercel.app/ remained READY at older SHA `202d46796f031caa0c9d7138c402eefb0cc56971`. A production release requires separate explicit authorization.
- Live Supabase read-only proof 2026-10-10: 20 future EPL odds snapshots across 20 events, 20 public model-prediction snapshots, 20 AI/market pairs; newest paid-provider market snapshot is `2026-10-09T15:25:57Z`. The separately user-authorized single H2H request spent **one** The Odds API credit; **499/500** remained at the last provider preflight. That consent is exhausted; **no additional paid API calls or paid cron** without a new explicit authorization (hard reserve >=100).
- Next: Frontend Builder owns responsive `static/match.html` and #582; Backend Builder handles #581 / PR #598 with as-of paging/atomic consistency caveats. Research Brain and Signal Scout separately validate independent new signal ideas. No model `.pkl` changes, promotion, research frozen gate relaxation, live DB writes, or production Vercel promotion.


## 2026-12-21 — current-form source receipt verified; no prospective quote

Fresh read-only evidence after the earlier continuity checkpoint:

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the original candidate file blob remains `ac1303f6b096664983fbf52443bd0a381b23ba21`, with internal frozen artifact SHA256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Current-form source capture run [#50617877056](https://github.com/MaksimBlud/football-ai/actions/runs/50617877056) completed successfully on main. Its GitHub Actions artifact is ID `17362023980`, created `2026-12-20T11:15:22Z`, GitHub digest `sha256:e5bd8dbea86569f58a88b5336d91da3e9182070cab0ca18ee47e5b66c266df5c`. A read-only local verification of the downloaded artifact matched the full ZIP digest and all 11 CSV SHA256 values in its manifest.
- The feature-input gate counted **150** unique completed Serie A 2026/27 event identities using only `match_date, home_team, away_team`; the frozen minimum is 30. The gate passed before current-season source capture. This is the **feature-input gate**, not the target-outcome evaluation gate.
- The archive contains 10 old-season CSVs (380 rows each; 3,800 total) plus the current-season CSV (150 prior-day rows). The current CSV SHA256 is `eff5a629080f566c7f03026da411c532f60f340b922fbe25e1d27394b3a1bfa6`; its source observation time is `2026-12-20T11:15:21.849770Z`. A date-only first pass found all 150 rows strictly before the capture UTC date, with zero same-day/future/blank/unparseable dates. After the feature-input gate had passed, the 150 lagged rows had no missing required original V2 source fields, no invalid/negative numeric values, and no duplicate date/team identities. The exact original feature-builder blob remains `401b3a0893371bfa4a488ec92a4a54af2678c8f7`; feature count remains 19.
- Current-form forward run [#50637999335](https://github.com/MaksimBlud/football-ai/actions/runs/50637999335) verified the source archive and parent workflow, but found `quotes_seen=0` and `v2_current_form_shadow_captured=0`. It recorded `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid provider calls and zero writes.
- Original old-season-only forward run [#50636635500](https://github.com/MaksimBlud/football-ai/actions/runs/50636635500) also succeeded but reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, zero paid calls and zero Supabase writes. No newer Original Forward run was present in the latest main Actions listing checked at `2026-12-21T08:52Z`.
- Fresh SELECT-only `public.odds_snapshots` aggregates found **3,915** strict persisted pre-match rows across **327** events, but **zero future rows/events** even before applying the strict chronology test. Latest strict Serie A snapshot remains `2026-10-13T14:48:53.042620Z`. The existing `public.matches` table also returned zero future fixture rows. No prices or result/settlement fields were selected.
- Metadata-only `product_prediction_snapshots` audit found 40 strictly pre-kickoff incumbent-hash snapshots, all EPL and zero Serie A. These do not satisfy the V2 protocol's Serie A primary-cohort incumbent comparator. The old production artifact was not loaded or executed; its SHA remains only the frozen comparator identity in the existing V2 code/protocol.
- The target-outcome evaluation gate remains closed: **0 / 30 eligible prospective V2 forecasts**. The 150 completed historical fixtures only passed the separate feature-input gate and do not count as prospective forecasts or authorize target-outcome evaluation.

## Binding next steps

- Do not calculate or label any forecast until a genuine future Serie A fixture identity and a strictly pre-kickoff saved quote exist.
- Keep the original `active_lambda=0` market fallback and `shadow_residual_lambda=1` research-only. Do not read target outcomes before 30 eligible prospective forecasts have completed.
- The current main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; source-first correction remains in Draft PR #1188 and its parent/root-hold chain, not in main.
- Root default-deny PR #1119 remains Ready for review at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; 8/8 PR workflows plus its exact push validation succeeded. HUMAN-MERGE only.
- Sports Data Vault audit PR #1228 remains Ready for review at exact HEAD `2dc6c836b21a6aca3d29c17cb5ac96ad8511e440`; 7/7 PR workflows plus its exact push audit succeeded. Its source decision remains HOLD; no API/sample access was performed.
- Candidate integrity PRs #1226/#1227 remain stacked on #1214; do not merge them out of order. #1227 exact-head validation passed but remains Draft.

No main update, merge, production `.pkl` change, model/candidate/protocol change, paid API call, Supabase write/DDL, target-outcome read, bet, publication or promotion occurred in this checkpoint.


## 2026-12-21 09:51 UTC — fresh V2 workflow, pre-match database, and security checkpoint

**Source of truth:** GitHub default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (main commit dated 2026-12-06). The original candidate file blob remains `ac1303f6b096664983fbf52443bd0a381b23ba21`; its internal frozen artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. Candidate content still has 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, and failed historical stability gate. Protocol blob is `65729e9639720e67624c1481190aa22ae606f151`; the first target-outcome read gate remains 30 eligible prospective primary events.

### Exact main workflow state

The four original V2 workflows are enabled in GitHub Actions:
- Original Forward-Only workflow ID 384396543.
- Free Real-Quote Diagnostic workflow ID 383357181.
- Current-Form Source Capture workflow ID 388278243.
- Current-Form Forward-Only workflow ID 388278241.

Their main-branch YAML schedules remain 08:08, 06:13, 05:50 and 08:18 UTC respectively. A fresh query of main-branch scheduled runs through 2026-12-21 09:51 UTC found no Dec 21 run for these four V2 workflows. The latest confirmed main V2 runs remain on Dec 20:
- Current-Form Source Capture [#50617877056](https://github.com/MaksimBlud/football-ai/actions/runs/50617877056), SUCCESS, 2026-12-20 11:14–11:15 UTC.
- Free Real-Quote Diagnostic [#50622381210](https://github.com/MaksimBlud/football-ai/actions/runs/50622381210), SUCCESS, 2026-12-20 12:01–12:02 UTC.
- Original Forward-Only [#50636635500](https://github.com/MaksimBlud/football-ai/actions/runs/50636635500), SUCCESS, 2026-12-20 14:20–14:20 UTC.
- Current-Form Forward-Only [#50637999335](https://github.com/MaksimBlud/football-ai/actions/runs/50637999335), SUCCESS, 2026-12-20 14:32–14:33 UTC.

The last two successful forward runs report zero saved quotes and zero forecasts. Workflow files remain enabled, but absence of Dec 21 scheduled executions is an operational observation, not proof that the cron definitions were changed. Do not edit schedules as part of this checkpoint.

### Read-only pre-match Supabase check

Project `besxwboamipygwvrsblz` is `ACTIVE_HEALTHY`. Database clock returned 2026-12-21 09:51:08 UTC. One aggregate SELECT against `public.odds_snapshots` read only event/time metadata and no odds prices, scores, results or settlement fields:
- upcoming snapshot rows: **0**;
- upcoming event IDs: **0**;
- upcoming rows satisfying `snapshot_time_utc < created_at < commence_time_utc`: **0**;
- all historical rows satisfying that strict timestamp order: **3,915**.

No real future V2 forward observation can be generated from the currently saved quotes. No Supabase write or DDL was performed.

### Public-schema security warning

A read-only inspection of all 61 non-system tables confirmed the Supabase advisor's critical warning for five public tables with RLS disabled:
`public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. These public tables are exposed to the `anon` and `authenticated` client roles. Other RLS-disabled entries are in internal/system schemas and are not included in this public-table warning.

Suggested enable-only statements, **not executed**:
```sql
ALTER TABLE public.teams ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.match_statistics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.league_prediction_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.epl_ai_market_pair_ledger ENABLE ROW LEVEL SECURITY;
```
Do not execute these without designing and testing compatible policies; enabling RLS without policies can block existing access. This is a separate security decision, not an automatic V2 research action.

### Exact-head PR state at this checkpoint

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): open, non-Draft, based on current main; exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; eight exact-head PR validation workflows SUCCESS. It gates live V2 source/quote/inference and artifact upload steps, removes job-wide Supabase credentials, and keeps schedules unchanged. HUMAN-MERGE only.
- [#1225](https://github.com/MaksimBlud/football-ai/pull/1225): open, non-Draft, exact HEAD before this addendum `2db87c55176f1c4caa8704a7c0e2c44d25e8482e`; all seven exact-head PR validation workflows SUCCESS. This commit adds only this continuity evidence; re-run CI on the resulting new HEAD before treating the updated PR as fully validated.
- [#1227](https://github.com/MaksimBlud/football-ai/pull/1227): Draft child of #1226, exact HEAD `fbcacb6e3bb8e38d419b62c82ce9ae62dc246915`; two exact-head candidate-integrity runs SUCCESS. Candidate/protocol content is unchanged.
- [#1228](https://github.com/MaksimBlud/football-ai/pull/1228): open, non-Draft, exact HEAD `2dc6c836b21a6aca3d29c17cb5ac96ad8511e440`; seven exact-head PR workflows SUCCESS. Sports Data Vault remains HOLD: free sample is only seven days; upstream rights, automated-capture authorization, exact 19-feature mapping and point-in-time provenance are unverified. No sample/API request or download occurred.

The source-before-quote defect remains in main: `serie_a_v2_forward_capture.py` reads saved quotes before discovering source archives. #1188 contains the source-first correction but is a Draft child of the root/rights chain; do not cherry-pick or merge it independently. The date-prefix-first current-form parser and collector-attestation restack #1218→#1222 likewise remain unmerged.

### Scientific and safety status

No new prospective V2 forecasts exist; the target-outcome read gate remains CLOSED at 0/30 eligible completed primary forecasts. No Brier/LogLoss comparison was calculated and no superiority claim is supported. The 150-event current-form input gate is not a forecast/evaluation sample. No 2026/27 target outcomes were read.

No main update, merge, Supabase write/DDL, paid request, production `.pkl` change, model/feature/weight/lambda change, threshold tuning, bet, publication, promotion, schedule edit, or other-agent configuration change occurred in this checkpoint.


### Additional `odds_snapshots` timestamp-integrity check — 2026-12-21 09:54 UTC

Read-only PostgreSQL catalog inspection of `public.odds_snapshots` found:
- RLS is enabled, but `FORCE ROW LEVEL SECURITY` is false.
- No non-internal triggers are defined on the table.
- The only policy returned is `anon reads upcoming product odds` with command `SELECT`; no `authenticated` row policy was returned.
- The `authenticated` table ACL nevertheless includes SELECT, INSERT, UPDATE, DELETE, TRIGGER and TRUNCATE grants (`arwdDxtm`).
- The `created_at` column default is `now()`, but no trigger makes it immutable.

RLS does not constrain TRUNCATE. This is a separate table-integrity concern and reinforces that `created_at` must not be treated as an immutable or independently trusted source receipt. Strict source-before-quote proof must rely on the authenticated collector workflow/run identity, exact source response/archive SHA-256, and timestamps bound to that source artifact. No mutation or attempted client write was made. Do not change grants, policies, triggers or RLS in this V2 task without separate owner authorization and a reviewed access design.

## 2026-12-21 10:58 UTC — exact-head CI and fresh read-only storage/security recheck

**GitHub state:** main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current documentation branch before this addendum was `47262237f9a40ccc7b2d6ab17e370310ea6102ff`. Its seven exact-head PR workflows were re-read from the GitHub commit-run endpoint and all seven completed SUCCESS: Product, Bundesliga, Serie A, Ligue 1, Eredivisie, La Liga Market Anchor Prospective, and Research. No push-triggered run exists for this documentation-only commit.

**Original candidate:** main candidate file blob remains `ac1303f6b096664983fbf52443bd0a381b23ba21`; internal artifact SHA256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. The candidate still declares 19 frozen feature entries, 20×2 weights, 3,799 training rows, training cutoff 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, and `stability_gate_passed=false`. No candidate bytes or model parameters were changed.

### Main source-order and workflow check

- Main `serie_a_v2_forward_capture.py` blob: `5db02cbd1367ed25b994b152acf371421859a014`.
- Its current call order is still line 278 `fetch_saved_upcoming_serie_a_quotes(...)` followed by line 279 `discover_archives(...)`. The main implementation therefore still reads saved quotes before discovering/verifying source archives.
- The four V2 workflow files remain enabled in GitHub Actions. Their main-branch YAML schedule expressions are unchanged: Original Forward `8 8 * * *`; Free Real-Quote Diagnostic `13 6 * * *`; Current-Form Source Capture `50 5 * * *`; Current-Form Forward-Only `18 8 * * *`.
- A fresh scheduled-run listing for the exact main SHA returned no Dec 21 run for these four V2 workflows; the latest listed V2 runs remain Dec 20: source capture `50617877056`, free diagnostic `50622381210`, original forward `50636635500`, current-form forward `50637999335`. Workflow definitions are active; this observation does not establish why the Dec 21 scheduled executions are absent. No workflow was dispatched and no schedule was edited.
- The source-before-quote fix remains in the open stacked #1186 → #1188 → #1189 → #1190/#1191 line, not in main. #1188 is Draft and has its own exact-head frozen V2 test success; it must not be merged independently of its rights/root ancestry. The separate direct-main default-deny #1119 remains open, non-Draft, mergeable, with eight exact-head PR checks and one exact-head push check SUCCESS. HUMAN-MERGE only.

### Fresh Supabase SELECT-only aggregate

At database time `2026-12-21 10:58:18.818232+00`, a single aggregate over `public.odds_snapshots` selected only event identity and chronology fields:

| Metric | Observed |
|---|---:|
| Total stored rows | 3,966 |
| Distinct events | 327 |
| Rows with kickoff still in the future | 0 |
| Distinct future events | 0 |
| Strict `snapshot_time_utc < created_at < commence_time_utc` rows | 3,915 |
| Future events with a strict pre-match quote | 0 |
| Latest strict pre-match `created_at` | 2026-10-13 14:48:53.157404 UTC |

No odds prices, probabilities, scores, results, settlement fields, or protected 2026/27 target outcomes were selected. This confirms there is no currently saved upcoming quote for a new prospective V2 calculation.

### Fresh catalog-only effective privilege matrix

At `2026-12-21 10:58:11.233966+00`, SELECT-only PostgreSQL catalog functions checked RLS and effective table privileges. This was schema metadata only; no application rows were read or changed.

| Table | RLS | anon effective privileges | authenticated effective privileges |
|---|---|---|---|
| `odds_snapshots` | enabled, not forced | none | SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER |
| `teams` | disabled | SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER | same |
| `predictions` | disabled | SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER | same |
| `match_statistics` | disabled | SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER | same |
| `league_prediction_ledger` | disabled | SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER | same |
| `epl_ai_market_pair_ledger` | disabled | SELECT, INSERT, TRIGGER | SELECT, INSERT, TRIGGER |

The five non-`odds_snapshots` tables above have RLS disabled and the listed direct table privileges for `anon`; this is a serious independent project-security exposure, not a V2 model-quality result. For `odds_snapshots`, authenticated table grants do not by themselves prove row-level PostgREST write access because RLS is enabled and no authenticated write policy was established by this query; TRUNCATE is a table privilege outside row-level policy filtering. The earlier #1184 audit remains the detailed source for quote-table policy, trigger, timestamp and role-bypass interpretation.

No grants, policies, triggers, RLS settings, schema, tables, or rows were changed. Do not apply a blanket RLS/ACL change from this automation; any remediation requires a separately reviewed access contract and human authorization.

### Binding V2 status

No new future quote or prospective forecast was found. The primary target-outcome gate remains **0 / 30**. The historical stability gate remains FAILED. No Brier/LogLoss comparison or market-superiority claim is available. No paid provider request, Supabase write/DDL, production `.pkl` change, frozen candidate/feature/weight/lambda change, main update, merge, bet, publication, or promotion occurred in this checkpoint.


## 2026-12-21 11:56-12:05 UTC — exact runtime, source-parser and provenance recheck

Fresh main remains 84c9f61e0750e73d052a600b201c04a912edb5ae. The frozen MARKET_ANCHOR_1X2_V2 candidate remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6; 19 features, 20x2 weights, active_lambda=0, shadow_residual_lambda=1. No candidate, feature, weight, lambda, scaler, imputer, protocol, or production .pkl change.

### Supabase — SELECT-only pre-match check at 2026-12-21 11:56:49 UTC

The aggregate query selected only event identity and timestamp metadata from public.odds_snapshots; no prices, scores, results, or settlement fields were selected.

- snapshot rows: 3,966
- distinct events: 327
- strict pre-match rows under snapshot_time_utc < created_at < commence_time_utc: 3,915
- future snapshot rows: 0
- future events: 0
- future strict pre-match rows: 0
- latest strict pre-match created_at: 2026-10-13 14:48:53.157404 UTC

A separate SELECT of future public.matches identities (match_date > current_date; league, season, date, home and away names only) returned no rows. There is still no saved future fixture identity or future quote from which to produce a real prospective V2 preview. No Supabase write or DDL occurred.

### Distinct source artifacts and exact Dec-20 run counters

These are two different source paths and must not be conflated.

1. Current-Form Source Capture run 50617877056 (2026-12-20 11:14:28 UTC) reported 150 completed prior-day current-season rows, 10 old-season source files and 11 total source files. GitHub artifact metadata identifies artifact 17362023980, 444,237 bytes, digest sha256:e5bd8dbea86569f58a88b5336d91da3e9182070cab0ca18ee47e5b66c266df5c. This iteration rechecked the GitHub artifact metadata only; it did not download or reopen the archive. The earlier continuity entry records a prior per-file verification; do not infer per-file SHA checks from the artifact-level digest alone.
2. Current-Form Forward run 50637999335 used that current-form source path and reported historical_match_rows=3950, current_season_history_rows=150, source_age_seconds=11884, quotes_seen=0 and v2_current_form_shadow_captured=0. It did not create a forecast or read/score target outcomes.
3. Free Real-Quote Diagnostic run 50622381210 produced a separate artifact 17364970545, 425,070 bytes, digest sha256:0fe8e0bd42badb811bdbe057085cdb3eea447fa09fd80d1641fc425fedb32eed. The Original Forward run 50636635500 used this diagnostic archive path and reported 3,800 verified historical results from 10 source files, quotes_seen=0, future_quotes_checked=0, v2_diagnostic_previews_captured=0 and forecasts_created=0.

All four Dec-20 workflows reported zero paid provider calls and zero Supabase writes. The source-capture and forward runs remain successful infrastructure runs, not evidence of prospective predictions.

### Scheduled workflow timing — do not change schedules

The current main workflow definitions retain these UTC cron times: Current-Form Source Capture 05:50; Free Real-Quote Diagnostic 06:13; Original Forward-Only 08:08; Current-Form Forward-Only 08:18.

The Dec-20 scheduled runs actually started at 11:14:28, 12:01:21, 14:20:15 and 14:32:55 UTC respectively, i.e. about 5h24m to 6h15m after their cron times. At the 11:56:49 UTC database check, no Dec-21 run had been confirmed in the schedule results available to this audit. Given the previous 5-6 hour GitHub scheduling delays, this is not proof that the schedules are disabled. Do not change schedules, manually dispatch workflows, or declare a missed run until the delayed window has elapsed and a workflow-specific run list is available.

### Source-before-quote and same-day/future-row parsing

Main still has the original-forward ordering defect in serie_a_v2_forward_capture.py: fetch_saved_upcoming_serie_a_quotes is called before discover_archives. PR #1188 contains the source-before-quote correction but remains Draft in the #1119 -> #1120 -> #1186 -> #1188 -> subsequent source/provenance stack.

A second, separate main-branch issue is confirmed in serie_a_v2_current_form_source_capture.py (main blob 9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4): validate_current_season_csv calls pandas.read_csv on the full CSV at line 123, then reads FTR and score/stat columns before same-day/future rows are removed. That means same-day/future row tails are tokenized before the date filter.

The integrated restack PR #1222 (exact HEAD 521a2ee14100f4272a78adb9f5eae4f9f65a8012) carries a date-prefix-only parser (source script blob 1d7b7be439c0fe77f89554abed168190edf63fef). Its parser explicitly does not pass same-day/future row tails to csv.reader and does not inspect their FTR, goals, corners or cards. It also carries the #1219 identity-encoding/Content-Length fix and #1218 collector attestation. Exact-head push run 50666329230 and PR run 50666344629 both succeeded; each ran 365 original-V2/source/runtime tests and the production .pkl/candidate diff guard passed. PR #1222 remains Draft, child of #1221, and must not be merged independently of its parent chain. This is the current tested route for the current-form parser fix; do not create a duplicate parser patch.

The root default-deny PR #1119 remains Ready for review at exact HEAD 2ad94f559a4e43a65379d9857d7c625e6908bf6f. All eight exact-head PR validation workflows completed successfully (8/8). It keeps the existing schedules but disables V2 live access by default, scopes/removes job-wide credentials, gates live steps and artifact uploads, and retains offline tests. It has not been merged; HUMAN-MERGE only.

### Big Balls source adapter — synthetic only

Existing Draft PR #952 was extended on its own branch to HEAD c1989ed55f7a0e22cf591efcdc7418216ebb6992. It adds a pure Big Balls-to-original-V2 source-row normalizer and synthetic tests that pass constructed rows through the unchanged historical_football_signal_lab feature builder. The test verifies the exact ordered 19-feature vector and known values, requires explicit source_match_date (no UTC/local date guessing), validates per-team stats_as_of and local receipt order, and rejects missing stats instead of zero-filling.

Exact-head push run 50796231722 and PR run 50796242664 both succeeded on Python 3.11 and 3.12; each environment passed 57 tests. This is synthetic structural mapping only: no Big Balls API call, key/account, real source response, real feature calculation, inference, training, or outcome read. The source remains HOLD_NO_INTEGRATION because upstream field-level rights, Free-plan season entitlement, current per-fixture completeness and date semantics remain unresolved. PR #952 remains Draft and is not a merge candidate.

### Evaluation and safety status

- prospective primary forecasts: 0
- eligible completed prospective outcomes: 0/30
- target-outcome gate: CLOSED
- historical stability gate: FAILED
- Brier/LogLoss on an admissible independent prospective cohort: NOT AVAILABLE
- V2 superiority over market: NOT CLAIMED

No protected 2026/27 target outcomes were opened. No paid The Odds API request, provider dispatch, Supabase write/DDL, production .pkl change, main update, PR merge, schedule change, bet, automatic promotion, or other-agent configuration change occurred.


---

## Addendum — 2026-12-21 14:59 UTC (fresh runtime, source and rights audit)

### Main and merged history

- Fresh `main` is still `84c9f61e0750e73d052a600b201c04a912edb5ae`, commit dated 2026-12-06 11:05:01 UTC. The main continuity file is still the older version; this addendum is on this documentation PR branch only.
- PR #657 is merged at `75c8f08dc3e2ce23e1c8ac787318f1055a975d55`; #659 at `d196967ba0f4ab36afeebe75478e2e3352b46045`; #660 at `670022823a46439f65d10d01e7c90bfe8afda0f5`. Do not recreate these changes.

### New Dec-21 Current-Form source and forward runs

1. [Current-Form Source Capture #50812634138](https://github.com/MaksimBlud/football-ai/actions/runs/50812634138), scheduled on main SHA `84c9f61e...`, ran 13:36:09–13:37:07 UTC and succeeded. Its log reported `feature_source_gate_passed=true`, `completed_primary_events=150`, `current_season_completed_prior_day_rows=150`, 10 old-season files, 11 total source files, the frozen candidate SHA, zero paid calls and zero Supabase writes. `target_outcomes_scored=false`.
   - Artifact 17443147018, 444,242 bytes, digest `sha256:f0a57e91f025c7eef4e5da4b674ae7abab56550f05817f51143a664cc73aa6ff`, created 13:37:04 UTC, expires 2027-03-21 13:36:09 UTC.
   - Metadata only was checked. The archive was not downloaded or opened.
2. [Current-Form Forward-Only #50812815978](https://github.com/MaksimBlud/football-ai/actions/runs/50812815978), workflow_run on the same main SHA, ran 13:37:11–13:38:10 UTC and succeeded. It verified the current-form source archive before the saved-quote read, then reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero Supabase writes.
   - Artifact 17443167013, 445,432 bytes, digest `sha256:30a3d4b4d4a2e0e2e9b2b796060c05e9f7c9f0df7e8619401600957394e14488`, created 13:38:06 UTC, expires 2027-03-21 13:37:11 UTC.
   - Metadata only was checked. The artifact was not downloaded or opened.

Do not conflate the 150-event **feature-source gate** with the separate prospective target-outcome evaluation gate. The former is reported as passed; the latter remains closed at 0/30 admissible prospective completed outcomes. No prospective target outcomes were read or scored in these forward runs.

### Fresh main-code audit: two distinct paths

- `serie_a_v2_current_form_source_capture.py` on main still calls `pandas.read_csv` on the full current-season CSV before same-day/future row filtering and archives the raw response bytes. The successful run and its `target_outcomes_scored=false` flag do not prove those row tails were not parsed. Do not open the artifact to investigate. The already-existing #1191/#1222 chain is the tested fix: date-prefix-only parsing, only strictly prior-day eligible rows serialized, raw response not archived, original response SHA/length retained as provenance.
- `serie_a_v2_current_form_forward_capture.py` on main already verifies the latest source archive before it reads saved quotes. #1222 strengthens this with exact parent/collector attestations and exact preverified source identity.
- Separately, `serie_a_v2_forward_capture.py` for the **Original Forward** still reads saved quotes before discovering/verifying source archives. Main workflow `.github/workflows/serie-a-v2-forward-preview.yml` has job-wide Supabase credentials and an unconditional `if: always()` artifact upload. The workflow retains its existing 08:08 UTC cron; do not change it. #1188 contains the source-before-quote correction; #1119 is the root default-deny/credential-scope/artifact-upload hold. Both remain unmerged.
- #1188 exact-head push/PR shadow checks succeeded (runs 49633229970 and 49633246777). #1191 exact-head push/PR checks succeeded (50445931827 and 50445934213). #1222 exact-head push/PR checks succeeded (50666329230 and 50666344629); its 365 original-V2/source/runtime tests and 53 private-response/rights tests passed, with candidate/production artifact guards passing. These are stacked Draft/child PRs and must be reviewed/merged in dependency order, never independently.

### Current pre-match Supabase aggregate — SELECT only

At 2026-12-21 14:59:33.442697 UTC, the query selected only timestamp/event metadata from `public.odds_snapshots`; no prices, scores, results or settlement columns were selected:

- 3,966 total snapshots; 3,915 strictly before kickoff; 51 not strictly pre-match.
- 327 distinct events among strict pre-match rows.
- 0 strict pre-match snapshots for future events.
- Latest strict pre-match snapshot: 2026-10-13 14:48:53.042620 UTC.

No Supabase writes or DDL occurred. No outcome-bearing table was queried in this check.

### Critical Supabase security advisory — do not auto-fix

The Supabase security linter reports **RLS disabled in public schema** (critical) on five tables: `public.epl_ai_market_pair_ledger`, `public.league_prediction_ledger`, `public.match_statistics`, `public.predictions` and `public.teams`. This is a separate security blocker. No policy, grant, RLS or schema changes were made because this task forbids Supabase writes/DDL; owner review is required.

### New free-source candidate audits — no integration

- [PR #1229 — BALLDONTLIE](https://github.com/MaksimBlud/football-ai/pull/1229), HEAD `253fbfdaf7eee280e189ebb3576a820b19590de1`, ready for review, mergeable, not merged. Exact-head push audit passed 7 tests plus candidate/protocol and .pkl guards; all 7 PR workflows passed. Free tier excludes matches, match events and team/player match stats; GOAT is $39.99/month per league and the 7-day trial requires a payment method. No account, key, trial, request or paid call was used. HOLD.
- [PR #1230 — SportAPI.ai](https://github.com/MaksimBlud/football-ai/pull/1230), HEAD `289489409919c86b2817434541f251b4ab12bdb9`, ready for review, mergeable, not merged. Exact-head push audit passed 7 tests plus candidate/protocol and .pkl guards; all 7 PR workflows passed. Free tier advertises 1,000 requests/day and Serie A, but reviewed field docs omit corners, leaving six of the original 19 features unavailable; upstream rights and per-field point-in-time provenance remain unproven. No account, key, request or paid call was used. HOLD.
- These are documentation-only negative source audits, not source integrations or model experiments.

### Manual review queue and scientific status

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): ready, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, 8/8 CI success; root default-deny and artifact/credential safety. Highest priority for manual review.
- [#1214](https://github.com/MaksimBlud/football-ai/pull/1214): ready, exact HEAD `bdb7ee0739cbce5e5ba7ad37395b59e0da6fd4dd`, 7/7 CI success; persisted frozen-candidate integrity.
- [#1225](https://github.com/MaksimBlud/football-ai/pull/1225): this continuity document; exact-head checks must be re-run after this addendum.
- #1188/#1191/#1222 remain a dependent source-provenance chain; do not merge out of order.

Original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20x2 weights, `active_lambda=0`, `shadow_residual_lambda=1`. Historical stability gate remains FAILED. Prospective primary evaluation remains 0/30; Brier/LogLoss on an admissible independent cohort are unavailable; no V2 superiority over market is claimed.

No main update, merge, production .pkl change, candidate/protocol/feature/weight/lambda/threshold change, paid API call, provider trial, Supabase write/DDL, schedule change, betting, auto-promotion, protected prospective target-outcome read, or other-agent configuration change occurred.


## Fresh original V2 recheck — 2026-12-21 15:58 UTC

### Main and real workflow execution

Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current main source-capture and forward workflows are still active; no main update or merge occurred.

- [Current-Form Source Capture #50812634138](https://github.com/MaksimBlud/football-ai/actions/runs/50812634138) completed successfully on main at 13:37:07 UTC. The job log reports 150 completed-primary metadata identities, 150 strictly prior-day current-season rows, 10 frozen old-season CSVs plus one current-season file, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid calls, zero Supabase writes and no target-outcome scoring. Artifact #17443147018: 444,242 bytes; SHA-256 `f0a57e91f025c7eef4e5da4b674ae7abab56550f05817f51143a664cc73aa6ff`. Metadata only; not downloaded/opened.
- [Current-Form Forward-Only #50812815978](https://github.com/MaksimBlud/football-ai/actions/runs/50812815978) completed successfully at 13:38:10 UTC. The exact job log reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero writes. It verified the source artifact and parent run before the quote read. Artifact #17443167013: 445,432 bytes; SHA-256 `30a3d4b4d4a2e0e2e9b2b796060c05e9f7c9f0df7e8619401600957394e14488`. Metadata only; not downloaded/opened.
- A later metadata-only Supabase query at 15:58 UTC counted 153 distinct Serie A 2026/27 `(match_date, home_team, away_team)` identities, selecting no score/result fields. This is the lagged-feature input gate only; it does not open the separate 30-eligible-prospective-forecast target-outcome evaluation gate.

### Pre-match quote availability — SELECT only

The timestamp-only query found 3,966 snapshots across leagues, 3,915 strictly before kickoff and zero strict pre-kickoff snapshots for future events. Serie A specifically has 625 snapshots, 620 strictly before kickoff, zero for future events; latest strict pre-kickoff snapshot is 2026-10-13 14:48:53.042620 UTC. No odds prices, scores, results or settlement fields were selected.

### Additional Supabase security finding — no remediation applied

The latest security advisor reports five public tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger` and `epl_ai_market_pair_ledger`. It also reports four tables with RLS enabled but no policies: `competitions`, `match_stats`, `matches` and `standings`. The V2-relevant `league_prediction_ledger` is among the five disabled tables. No policy, grant, RLS or schema changes were made.

### Frozen V2 integrity recheck

- Main feature-builder blob remains exactly `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, matching the pinned original builder.
- Candidate has 19 features; its ordered feature list exactly matches `FEATURE_SETS["ALL_FOOTBALL"]`; frozen runtime `FROZEN_SHA` exactly matches candidate artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Current-form policy pins protocol blob `65729e9639720e67624c1481190aa22ae606f151), exactly matching the main protocol file.
- Candidate remains 20x2 weights, `active_lambda=0`, `shadow_residual_lambda=1`; no feature, weight, scaler, imputer, candidate, protocol or threshold change.
- Historical stability remains FAILED; the preregistered target-outcome evaluation gate remains 0/30. No prospective Brier/LogLoss or superiority claim is available.

### Open fixes and HUMAN-MERGE

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the ready root default-deny PR; exact head `2ad94f559a4e43a65379d9857d7c625e6908bf6f` has 8/8 PR workflow runs plus 1/1 push regression run SUCCESS. Not merged.
- Main current-form capture still parses the full raw CSV before date filtering and archives the full response; the filtered prior-day-only correction is already in stacked #1191/#1222.
- Main original forward still reads saved quotes before discovering/verifying source archives; source-before-quote correction is already in stacked #1188.
- No duplicate PR was created. Keep the existing dependency order; do not merge stacked children independently.

No main update, merge, Supabase write/DDL, paid request, production `.pkl` access/change, protected target-outcome read, model inference, training/refit, betting, publication, promotion, schedule change or other-agent configuration change occurred.


## Fresh original V2 recheck — 2026-12-21 16:52 UTC

### New main diagnostic run — exact job log inspected

- [Serie A V2 Free Real-Quote Diagnostic #50828322078](https://github.com/MaksimBlud/football-ai/actions/runs/50828322078) ran on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, scheduled, and completed SUCCESS at 15:00:18 UTC.
- The exact job log confirms **53 offline/regression tests passed** and prints `PASS: public-only source; no paid provider key in workflow`.
- Its report log shows `history_rows=3800`, `feature_count=19`, `quoted_fixtures=0`, `feature_rows_with_all_19_observed=0`, `feature_rows_with_missing_values=0`, and `quotes_with_source_observed_after_quote=0`. Because there were zero quoted fixtures, the zero missing/all-observed row counters are empty-cohort counts, not evidence of full 19-feature coverage. No forecast or prospective observation was created.
- Artifact #17449726209: 425,073 bytes; uploaded ZIP SHA-256 `aa6306be2e54bc99d22a79f2b12357ee91774ba0ea13ecd0b20ffdfe99c24493`. Metadata/log only; the artifact was not downloaded or opened.
- The main free diagnostic still fetches Football-Data CSV and uploads raw source bytes. Its rights/automated-use concern is not cleared by the successful run. Root default-deny #1119 includes this workflow and remains unmerged.

### Exact-head CI completion for this continuity PR

The current #1225 HEAD before this addendum, `fb96c1cca38fe7a7a1bafbf1e3d4de1fff179776`, has now completed all seven exact-head PR validation workflows successfully:
- Research PR Validation #50841083101 — SUCCESS.
- Serie A PR Validation #50841082803 — SUCCESS.
- Bundesliga PR Validation #50841082821 — SUCCESS.
- Ligue 1 PR Validation #50841082901 — SUCCESS.
- Eredivisie PR Validation #50841082782 — SUCCESS.
- Product PR Validation #50841082827 — SUCCESS.
- La Liga Market Anchor Prospective #50841082893 — SUCCESS.

These results apply to the prior HEAD only. The new documentation commit requires its own exact-head validation; no CI result is transferred to a later SHA.

### Fresh read-only Supabase recheck

At 16:52 UTC, a SELECT-only aggregate on `public.odds_snapshots` selected timestamps, league and event IDs only; no prices, score/result or settlement fields:
- 3,966 snapshots total; 3,915 strictly before kickoff.
- 327 distinct events with strict pre-kickoff snapshots.
- 0 strict pre-kickoff snapshots for future events.
- Serie A: 625 total, 620 strict pre-kickoff, 63 distinct events, 0 future strict pre-kickoff snapshots.
- Latest strict pre-kickoff snapshot remains 2026-10-13 14:48:53.042620 UTC.

The current Supabase security issues query still reports five critical public tables with RLS disabled: `epl_ai_market_pair_ledger`, `league_prediction_ledger`, `match_statistics`, `predictions`, and `teams`. No RLS, policy, grant or schema change was made.

### Current merge and evaluation status

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no merge was performed.
- #1119 remains open, Ready for review, mergeable, not merged. It is still the highest-priority root hold because main continues to run the daily source capture and free diagnostic paths while rights/private-artifact controls are unresolved.
- #1188/#1191/#1222 remain a dependent source-provenance chain; no child was merged independently.
- Original candidate SHA, 19-feature order, 20x2 weights, `active_lambda=0`, and `shadow_residual_lambda=1` remain unchanged. Historical stability FAILED; prospective target-outcome evaluation remains 0/30; Brier/LogLoss and market superiority remain unestablished.

No source archive was downloaded/opened, no protected target outcome was read, no paid API call, Supabase write/DDL, production `.pkl` access/change, model/feature/weight/threshold change, main update, merge, schedule change or other-agent setting change occurred.


## New free-source candidate audit — Highlightly — 2026-12-21 16:59 UTC

- [PR #1231 — Highlightly free-tier coverage and rights](https://github.com/MaksimBlud/football-ai/pull/1231), exact HEAD `490323e1faf0a99b9497277e6a1b094c13adf86a`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, Ready for review, mergeable, not merged.
- Exact-head CI is **7/7 SUCCESS**, including dedicated offline source audit #50852118253. The first commit's brittle YAML-quoting assertion failed once; it was corrected on the current HEAD and all seven exact-head workflows then passed.
- Official Highlightly page advertises a $0 Basic plan, 100 requests/day, no card, Serie A, and match statistics including corners. The match-statistics endpoint is one request per match; docs expose generic `displayName`/`value` pairs and warn detailed coverage varies by league/match. Exact 19-feature Serie A 2026/27 completeness and historical depth remain unproven.
- Terms last updated 2026-11-03 allow storage/use in own apps/products but prohibit use of data to support gambling/betting operations. The scope for this project's research-only probability model without betting execution is not explicit; upstream rights and AI/ML training permission are not verified. Written clarification is required before any account, API request, capture, inference or training.
- The five-minute statistics refresh interval is documented, but no per-field first-seen receipt or correction history is. Local capture timestamp + SHA could prove project-level source-before-quote only after rights and exact field coverage are cleared.
- Audit is documentation/manifest/offline-tests only. No account/key, API call, free quota, paid call, dataset download, Supabase access/write/DDL, target-outcome read, inference, training, model/feature/weight/threshold change or integration occurred. Decision remains `HOLD_TERMS_SCOPE_AND_FIELD_PROVENANCE_UNVERIFIED`.


## Original V2 runtime recheck — 2026-12-21 17:53 UTC

### New scheduled Original Forward run — exact job output

- [Serie A V2 Original Forward-Only Preview #50862076048](https://github.com/MaksimBlud/football-ai/actions/runs/50862076048) ran on exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, scheduled at 17:49:13 UTC, and completed SUCCESS at 17:49:54 UTC.
- The job completed the offline V2/source-gate regression step, real GitHub source-archive attestation, forward preview step, and diagnostic artifact upload.
- The source attestation printed: `source_archive_sha256_verified=true`, source artifact ID `17449726209`, source parent run `50828322078`, **10** pre-prospective source CSV files, and **3,800** historical completed rows. The exact source ZIP digest from GitHub artifact metadata is `aa6306be2e54bc99d22a79f2b12357ee91774ba0ea13ecd0b20ffdfe99c24493`. The source artifact was not downloaded or opened in this recheck.
- The forward report printed `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `blocked_no_prior_source=0`, `eligible_for_frozen_prospective_cohort=false`, `paid_provider_calls=0`, `supabase_writes=0`, `no_bet=true`. No new forecast or prospective observation was created.
- The uploaded forward diagnostic artifact is ID `17463579765`, 1,455 bytes, GitHub digest `sha256:f4209eb214294ee97d605a390d886a21ad69ba312dd1c4198c0275288e344fb8`, expires 2027-03-21 17:49:13 UTC. Metadata only; not downloaded/opened.

### Important operation-order caveat remains on main

The workflow's separate source-attestation step ran before the forward-preview step, but the current `serie_a_v2_forward_capture.py::main()` still calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()`. Therefore the actual forward reader has not yet been repaired to perform source discovery/parent/SHA verification before its first quote query. This run returned zero quotes, but that does not make the code order safe. The existing source-first/lazy-quote repair is already in stacked [#1188](https://github.com/MaksimBlud/football-ai/pull/1188), child of the default-deny rights chain; do not duplicate or merge it independently.

The main current-form collector also still parses the complete raw CSV before filtering and archives the upstream raw response. The existing filtered prior-day-only correction remains in [#1191](https://github.com/MaksimBlud/football-ai/pull/1191) and [#1222](https://github.com/MaksimBlud/football-ai/pull/1222). The root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, Ready for review, mergeable, and not merged; its exact head `2ad94f559a4e43a65379d9857d7c625e6908bf6f` has 8/8 PR runs SUCCESS. No schedule change is needed or authorized.

### Fresh Supabase pre-match-only aggregate — 17:53 UTC

A SELECT-only aggregate on `public.odds_snapshots` read only league, event identity, snapshot timestamp and kickoff timestamp; it selected no odds prices, score, result or settlement columns.

- All leagues: **3,966** snapshots; **3,915** strictly before kickoff; **327** distinct events with strict pre-kickoff observations; **0** strict pre-kickoff observations for future kickoffs.
- Serie A: **625** snapshots; **620** strictly before kickoff; **63** distinct events with strict pre-kickoff observations; **0** strict pre-kickoff observations for future kickoffs.
- Latest strict Serie A pre-kickoff snapshot remains **2026-10-13 14:48:53.042620 UTC**.

The metadata-only table inspection also reconfirmed five public tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No remediation, grant, policy or schema change was applied. No result-bearing table or target outcome was queried.

### Frozen V2 and gate

Candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20x2 weights; `active_lambda=0`; `shadow_residual_lambda=1`. Historical stability remains FAILED. The separate prospective target-outcome gate remains closed; no Brier/LogLoss or superiority claim is available.

No source archive was opened, no paid provider request, Supabase write/DDL, production `.pkl` access/change, protected 2026/27 outcome read, model/feature/weight/threshold change, main update, merge, schedule change or other-agent configuration change occurred.


## Current-form forward runtime recheck — 2026-12-21 17:57 UTC

### New scheduled run and exact log evidence

- [Serie A V2 Current-Form Forward-Only Preview #50863204967](https://github.com/MaksimBlud/football-ai/actions/runs/50863204967) ran on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, scheduled at 17:55:14 UTC, and completed SUCCESS at 17:56:14 UTC.
- The exact job log reports a verified source artifact `17443147018` with SHA-256 `f0a57e91f025c7eef4e5da4b674ae7abab56550f05817f51143a664cc73aa6ff`, parent source run `50812634138` on the same main SHA, and 10 old-season CSVs / 3,800 historical rows plus 150 current-season history rows (3,950 historical rows total; 11 source files). The source was observed at 13:37:02.625344 UTC and its artifact parent completed at 13:37:07 UTC; it was fresh at forward verification.
- The same log reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`, and `no_bet=true`. No new prospective observation or forecast was captured.
- Forward artifact ID `17464596943`, size 445,436 bytes, GitHub digest `sha256:72b5b08239b2877fd4b87191aa8d704e46d01e1e0af10e8e750aecc33adaec0d`, expires 2027-03-21 17:55:14 UTC. Metadata only; not downloaded/opened.

### Runtime report is not sufficient proof of outcome blindness

Static reinspection of the exact main blobs found that `serie_a_v2_current_form_source_capture.py` still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering the current CSV by date and still writes the complete raw response to the archive. The main current-form forward reader's `verify_and_load_archive()` then calls that full-response parser while loading the archived current-season CSV. Therefore the workflow's self-reported `target_outcomes_read=false` must not be treated as proof that same-day/future row tails were not tokenized. No archived bytes were downloaded/opened in this audit; this finding is from source-code inspection only.

The existing #1191/#1222 chain already implements the required date-prefix-only parser, does not tokenize same-day/future row tails, archives only validated completed prior-day rows, and stores the raw response SHA/length without archiving the raw response. Keep that chain stacked and do not duplicate it. The root default-deny #1119 remains open/unmerged, so main's current scheduled source/forward paths are still not held.

### Pre-match quote availability

The fresh SELECT-only `public.odds_snapshots` aggregate remains unchanged: 3,966 total snapshots, 3,915 strictly before kickoff, 327 distinct events with strict pre-kickoff observations, and zero future strict pre-kickoff snapshots. Serie A has 625 total, 620 strict pre-kickoff, 63 strict events, and zero future strict pre-kickoff snapshots. No prices or result-bearing columns were selected.

Frozen candidate SHA, 19-feature order, 20x2 weights, lambdas and both scientific gates are unchanged. No target outcome was queried in this recheck, no archive was downloaded/opened, no provider call, Supabase write/DDL, production `.pkl` access/change, model/feature/weight/threshold change, main update, merge, schedule change or other-agent configuration change occurred.


## Quote receipt integrity and exact source-job audit — 2026-12-21 18:52 UTC

### Exact live runtime logs

- [Original Forward-Only #50862076048](https://github.com/MaksimBlud/football-ai/actions/runs/50862076048), main `84c9f61e0750e73d052a600b201c04a912edb5ae`: the exact job log shows **71 regression tests passed**, source attestation verified artifact `17449726209` / SHA-256 `aa6306be2e54bc99d22a79f2b12357ee91774ba0ea13ecd0b20ffdfe99c24493`, 10 pre-prospective CSVs / 3,800 historical rows, then `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, paid calls 0 and Supabase writes 0. Forward output artifact `17463579765`, SHA-256 `f4209eb214294ee97d605a390d886a21ad69ba312dd1c4198c0275288e344fb8`. Artifacts were not downloaded/opened.
- [Current-Form Forward-Only #50863204967](https://github.com/MaksimBlud/football-ai/actions/runs/50863204967), same main: exact log shows **53 regression tests passed**, verified source artifact `17443147018` / SHA-256 `f0a57e91f025c7eef4e5da4b674ae7abab56550f05817f51143a664cc73aa6ff`, 10 old-season CSVs / 3,800 historical rows plus 150 lagged current-season rows, parent source run `50812634138` completed at 13:37:07 UTC, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes read/scored false, paid calls 0 and writes 0. Forward artifact `17464596943`, SHA-256 `72b5b08239b2877fd4b87191aa8d704e46d01e1e0af10e8e750aecc33adaec0d`. Artifacts were not downloaded/opened.

### Fresh pre-match-only Supabase aggregates

- `public.odds_snapshots`: 3,966 rows, 3,915 strictly pre-kickoff rows, 327 distinct events, zero strict pre-kickoff rows for future kickoffs. Serie A: 625 rows, 620 strict pre-kickoff, 63 distinct events, zero future strict pre-kickoff rows. Latest strict Serie A snapshot remains 2026-10-13 14:48:53.042620 UTC. Query selected only league, event ID and snapshot/kickoff timestamps; no prices, probabilities, scores, results or settlement fields.
- The 2026/27 Serie A feature-input metadata query selected only `match_date, home_team, away_team` and aggregate counts from the results metadata table: 153 distinct fixture identities, 2026-08-22 through 2026-12-14. No score/result/outcome fields were selected. This is only the lagged-feature source gate; the separate prospective target-outcome evaluation gate remains closed at 0/30.

### Quote-row SHA is not an immutable database receipt

- [PR #1184](https://github.com/MaksimBlud/football-ai/pull/1184), exact HEAD `c7569a5e852e28ef03365c8f5c00bff951483e31`, has 7/7 exact-head PR checks SUCCESS. Its reproducible SELECT-only catalog audit found no non-internal trigger on `public.odds_snapshots`, `created_at` has only a default and no immutability trigger, `track_commit_timestamp=off`, and the table has no per-row source-run/artifact/SHA receipt. `service_role` and table-owner `postgres` bypass RLS and have UPDATE/DELETE/TRUNCATE; `authenticated` has SQL grants but no applicable row policy and no BYPASSRLS, so ordinary authenticated PostgREST write access is not established. This is not evidence that any row was altered.
- [PR #1208](https://github.com/MaksimBlud/football-ai/pull/1208), exact HEAD `61315a0f161813b2c048aa9c2496489aaed7b531`, has exact push run [#49964385794](https://github.com/MaksimBlud/football-ai/actions/runs/49964385794) SUCCESS: 314 V2/source/forward tests plus 53 rights/preflight tests. It binds the original source archive to exactly one successful `free-diagnostic` job, exact run attempt/head SHA and workflow/script blob SHAs, requires artifact creation inside that job, and uses the job's `completed_at` strictly before the quote. It remains Draft, stacked on #1200.
- [PR #1218](https://github.com/MaksimBlud/football-ai/pull/1218), exact HEAD `29530feb036e282d65dd50d1eb508f4fe3dd49a8`, has push run [#50628389727](https://github.com/MaksimBlud/football-ai/actions/runs/50628389727) SUCCESS: 355 original V2/source/forward tests plus 53 rights/preflight tests. It authenticates the existing manual quote collector's exact successful `snapshot` job and 14-file local code dependency closure; it does not dispatch the collector or make a paid request.
- The canonical quote-row SHA in #1208/#1218 is a tamper-evident hash of the row projection observed by the reader, **not** a provider signature or immutable persistence receipt. Source/quote chronology remains research-only until a separately authorized private immutable receipt or owner-reviewed storage control exists. No Supabase DDL/grants/policies/triggers or writes are proposed or performed here.

### Merge and scientific boundary

- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open/unmerged; exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` has 8/8 PR checks plus 1/1 push check SUCCESS. Main live workflow definitions remain unchanged; HUMAN-MERGE is required.
- #1208 → #1209 → #1218 → #1220 → #1221 → #1222 and the current-form #1186 → #1188 → #1189 → #1190 → #1191 chain remain stacked; no child is to be merged independently. The older #1188 source-first change alone does not supersede the later exact-job/quote-collector provenance requirements.
- Original candidate SHA, ordered 19 features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, historical FAILED stability gate and prospective 0/30 target-outcome gate are unchanged. No V2 superiority claim is available.

No main update/merge, Supabase write/DDL, paid or free provider request, quote collector dispatch, protected 2026/27 outcome read, production `.pkl` access/change, model/feature/weight/threshold change, betting, publication, promotion, schedule change or other-agent configuration change occurred.


## Fresh Big Balls official-documents recheck — 2026-12-21

### New first-party documentation evidence

- The official [Terms of Service](https://bigballsdata.com/legal/terms), effective 2026-08-10, expressly permit storing API responses in the customer's own systems and using stored data in internal models for training, evaluation and backtesting. It permits publishing/selling derived models, scores and predictions, but prohibits reselling the raw feed or republishing raw fields as served. This is materially clearer for internal research than the previously screened providers; it does not resolve upstream rights.
- The current [OpenAPI](https://bigballsdata.com/openapi.json), `GET /v1/matches/{id}/statistics`, explicitly sets `x-bbs-min-plan=free`; `expected_goals` and `expected_goals_as_of` are field-gated to Solo. The endpoint is a stored, post-match team-stat line (possession, shots, fouls, corners, offsides, cards, saves, passes); upstream stats are generally posted within about 30 minutes after full time and the store refreshes hourly. This is a lagged source only, not a live pre-kickoff statistic.
- The official [Serie A product page](https://bigballsdata.com/serie-a-api) remains internally inconsistent: its capability matrix marks advanced match statistics as Edge, while its FAQ says the statistics route is Free and only xG is Solo+. The global [pricing page](https://bigballsdata.com/pricing) says Free covers current plus most-recent season, while the Serie A page says Free covers only the current season. No Free entitlement or historical depth should be assumed until the provider confirms the conflicting league-specific statements.
- The official [attribution page](https://bigballsdata.com/attribution) says football data is provided by Football-Data.org. This identifies at least one upstream attribution, but does not map individual match-stat fields to providers or establish a sublicense for the full corners/cards/shots feed. The provider's Terms authorize the customer's use of Big Balls API responses; they do not independently establish that each upstream rights holder authorized Big Balls to sublicense those fields for ML training. Written upstream/field-level confirmation remains required.
- The current product page itself reports inconsistent archive totals (4,941 matches / 13 seasons in its headline versus 4,716 finished games in the archive table), another reason not to infer historical completeness from the marketing summary. No authenticated response or per-fixture 2026/27 completeness evidence was reviewed.

### Decision and safe next step

Big Balls remains a promising **conditional** candidate: its own Terms allow private retention and internal model research, and its OpenAPI now explicitly documents the match-statistics route as Free with xG omitted below Solo. It remains `HOLD_NO_INTEGRATION` because (1) the league-specific plan matrix conflicts with the OpenAPI/FAQ, (2) Free season depth conflicts across official pages, (3) upstream field-level rights/sublicensing are not mapped, (4) current-season per-fixture/per-field completeness and 19-feature parity are not evidenced, and (5) its `stats_as_of` is a last-written timestamp rather than first-observed/correction history. No account/key, API call, free quota, download, Supabase operation, feature calculation, inference, or outcome read was performed. Existing offline adapter tests remain synthetic only; no real response was supplied to the adapter.

The existing [#952 audit](https://github.com/MaksimBlud/football-ai/pull/952) remains Draft and must be restacked/revalidated before review; this documentation recheck does not authorize integration. No duplicate provider adapter or capture workflow was created.


## Serie A feature-gate identity reconciliation — 2026-12-21

A fresh SELECT-only check of `public.league_finished_results` used only `match_date, home_team, away_team` for prior-date 2026/27 Serie A rows. It returned **153 raw distinct fixture tuples** from 2026-08-22 through 2026-12-14. Applying the exact configured Serie A aliases (`Inter → Inter Milan`, `Milan → AC Milan`, `Roma → AS Roma`, `Verona → Hellas Verona`) plus the V2-local `Atalanta BC → Atalanta` alias returned **150 canonical fixture identities**. This exactly reconciles with the live current-form source capture [#50812634138](https://github.com/MaksimBlud/football-ai/actions/runs/50812634138), which reported 150 completed primary events and 150 archived current-season prior-day rows (artifact `17443147018`, SHA-256 `f0a57e91f025c7eef4e5da4b674ae7abab56550f05817f51143a664cc73aa6ff`). The 153-versus-150 difference is alias canonicalization, not a missing-source mismatch.

No score, goals, result, settlement, price or prediction fields were selected. The separate prospective target-outcome evaluation gate remains closed at **0/30**. No source download, artifact download, Supabase write/DDL, provider call, main update, merge, or model/feature/weight change occurred.


## 2026-12-22 04:51 UTC — Original V2 fresh-main, exact-head CI and pre-match-only database checkpoint

**Main and frozen candidate.** Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the last main commit is the 2026-12-06 revert of an accidental research-test addition. The persisted candidate JSON blob is `ac1303f6b096664983fbf52443bd0a381b23ba21`, its declared artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, and the frozen protocol blob remains `65729e9639720e67624c1481190aa22ae606f151`. Candidate contract: 3,799 training rows through 2026-06-30; unchanged ordered 19 features and 20×2 weights; `active_lambda=0`; `shadow_residual_lambda=1`; historical stability gate FAILED. No candidate, production artifact, feature, weight, median, threshold or protocol change.

**Latest actual scheduled V2 main runs found by 2026-12-22 04:51 UTC** (all completed on the exact main SHA above; no later V2 scheduled run appeared in the latest main schedule-run listing):
- Current-Form Source Capture [#50812634138](https://github.com/MaksimBlud/football-ai/actions/runs/50812634138), 2026-12-21 13:36 UTC: SUCCESS; 19 tests PASS; 150 completed primary events and 150 strictly prior-day current-season rows; ten old-season CSVs / eleven source files; candidate SHA matched; target outcomes not scored; paid calls 0; Supabase writes 0. Artifact #17443147018, 444,242 bytes, digest `f0a57e91f025c7eef4e5da4b674ae7abab56550f05817f51143a664cc73aa6ff`.
- Free Real-Quote Diagnostic [#50828322078](https://github.com/MaksimBlud/football-ai/actions/runs/50828322078), 2026-12-21 14:59 UTC: SUCCESS; 53 tests PASS; 3,800 historical rows; paid provider requests 0; Supabase writes 0. Artifact #17449726209, digest `aa6306be2e54bc99d22a79f2b12357ee91774ba0ea13ecd0b20ffdfe99c24493`.
- Original Forward-Only [#50862076048](https://github.com/MaksimBlud/football-ai/actions/runs/50862076048), 2026-12-21 17:49 UTC: SUCCESS; 71 tests PASS; ten source CSVs / 3,800 historical matches; source archive SHA and parent run verified; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`; paid calls 0; Supabase writes 0. Artifact #17463579765, digest `f4209eb214294ee97d605a390d886a21ad69ba312dd1c4198c0275288e344fb8`.
- Current-Form Forward-Only [#50863204967](https://github.com/MaksimBlud/football-ai/actions/runs/50863204967), 2026-12-21 17:55 UTC: SUCCESS; 53 tests PASS; source artifact #17443147018 verified against its parent run and SHA; 150 current-season rows / 3,950 total history rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`; target outcomes read/scored false; paid calls 0; production/Supabase writes 0. Artifact #17464596943, digest `72b5b08239b2877fd4b87191aa8d704e46d01e1e0af10e8e750aecc33adaec0d`.
No artifact ZIP bytes were downloaded or opened in this checkpoint; only workflow logs and artifact metadata were inspected.

**Pre-match-only Supabase evidence.** SELECT-only aggregate on `public.odds_snapshots` read only league, event identity, snapshot, database-created timestamp and kickoff (no odds or outcomes): 3,966 rows across nine leagues; 327 distinct events; 3,915 rows satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; zero future events have a strict pre-kickoff row. Latest strict snapshots remain Serie A 2026-10-13 14:48:53 UTC, EPL 2026-10-09 15:25:57 UTC, Bundesliga/Eredivisie/La Liga/Ligue 1 2026-09-11, RPL 2026-09-05; Primeira Liga and Turkey Super Lig 2026-09-11. No fresh future quote exists for a new forward preview.
A separate metadata-only query of `public.league_finished_results` for Serie A season `2026-2027` returned 153 fixture tuples (2026-08-22 through 2026-12-14), 11 rows with a non-empty source label, **0/153** with `source_updated_at_utc`, and 153 with `persisted_at_utc`; latest persistence is 2026-12-15 09:58:18 UTC. The existing exact alias mapping reconciles 153 raw tuples to 150 canonical fixture identities. This table's persistence timestamp is not an upstream first-observed timestamp. Only metadata columns were selected; no goals, scores, result, settlement, prices or prediction fields were read.

**Open safety/source chain — no merge performed.**
- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, based directly on current main; 9/9 exact-head checks SUCCESS, but checks date from 2026-12-06. It defaults live V2 access off, gates source/quote/inference and artifact-upload steps, and removes job-wide Supabase credentials. HUMAN-MERGE only; its merge is still required before downstream live/runtime PRs can be considered.
- Main `serie_a_v2_forward_capture.py` still reads saved quotes before source archive discovery/preflight. [#1188](https://github.com/MaksimBlud/football-ai/pull/1188) remains Draft on the rights chain; its exact HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef` has 2/2 offline checks SUCCESS (2026-12-15). Do not claim source-before-quote is live on main.
- Main current-form source parser still has the previously documented full-CSV/raw-archive defect; [#1191](https://github.com/MaksimBlud/football-ai/pull/1191) remains Draft, HEAD `dfb15413a07354ec598ddb861789f5f8c2d23f41`, 2/2 offline checks SUCCESS (2026-12-19), and is stacked on the rights/source-first chain.
- Immutable quote receipt parent [#1232](https://github.com/MaksimBlud/football-ai/pull/1232), HEAD `01832c296746897cb731a4270198f997ea05b29e`, has 3/3 checks SUCCESS. Child [#1233](https://github.com/MaksimBlud/football-ai/pull/1233), current HEAD `c108e5fcf8fa1243a024944323d968d8887c60a8`, has exact-head push #50967931205 and PR #50967937004 both SUCCESS: 393 V2/source/forward tests + 53 rights/privacy tests, candidate unchanged and production `.pkl` unchanged. The four added synthetic timestamp cases reject persistence at/before snapshot and at/after kickoff. #1233 is a Draft child; it must not be merged independently of #1232 and ancestors.
- Python 3.12 runtime PR [#1234](https://github.com/MaksimBlud/football-ai/pull/1234), HEAD `e93d14ce85abf3e283a140d998625e3e6a7f9785`, has 9/9 exact-head checks SUCCESS; [#1235](https://github.com/MaksimBlud/football-ai/pull/1235), HEAD `eb60068d74aa013c97b34f0ddebed80a882252b1`, has 2/2 SUCCESS. #1235 is stacked on #1234; both remain behind #1119. The Python lock is version-pinned but not wheel-hash-pinned.

**Security and scientific gates.** Supabase table inspection still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`; `public.odds_snapshots` has RLS enabled. No DDL or policy change was made. Existing public source artifacts were not deleted; the root hold prevents future live capture/upload only after human merge.
The 150/30 feature-input gate is satisfied for lagged current-form source preparation. The separate prospective target-outcome evaluation gate remains **0/30**; no protected 2026/27 outcome was read or scored. No independent Brier/LogLoss comparison exists, so no V2-over-market claim is allowed. No paid The Odds API call, collector dispatch, Supabase write/DDL, model inference on new quotes, bet, publication, promotion, main update, merge, schedule change or other-agent configuration change occurred.


---

## 2026-12-22 06:55 UTC — exact-head workflow action pinning and fresh-main recheck

**Fresh main and continuity source.**
- Default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main commit API reports its latest commit timestamp as 2026-12-06 11:05:01 UTC. The main continuity file was re-read before this checkpoint.
- The latest scheduled main runs for the four original V2 source/forward workflows remain #50812634138 (Current-Form Source Capture), #50828322078 (Free Real-Quote Diagnostic), #50862076048 (Original Forward-Only), and #50863204967 (Current-Form Forward-Only). No later scheduled run for those four workflows appeared in the exact-main-SHA schedule lookup. The last two forward runs still report zero saved quotes and zero shadow/diagnostic previews; they do not prove a new V2 inference.

**New PR #1236 — exact SHA pinning of original V2 workflow actions.**
- [PR #1236](https://github.com/MaksimBlud/football-ai/pull/1236), Draft / HUMAN-MERGE, is stacked on #1235 exact HEAD `eb60068d74aa013c97b34f0ddebed80a882252b1`; its own exact HEAD is `ae7a8a1e3da286052acf584dac9a1117549d46dd`.
- Changed files are limited to six original V2 workflows and two regression tests. The four existing cron expressions are asserted unchanged.
- `actions/checkout` is pinned to upstream tag v4.2.2 commit `11bd71901bbe5b1630ceea73d27597364c9af683`; `actions/setup-python` to v5.6.0 commit `a26af69be951a213d495a4c3e4e4022e16d87065`; `actions/upload-artifact` to v4.6.2 commit `ea165f8d65b6e75b540449e92b4886f43607fa02`. Each SHA was resolved from its upstream GitHub tag ref on 2026-12-22.
- Exact HEAD push CI: Market Anchor Shadow #50994673719 SUCCESS (**15 passed**, production .pkl diff guard PASS); Python 3.12 Runtime Lock #50994673781 SUCCESS (**89 passed**, `pip check` PASS, production .pkl unchanged guard PASS).
- Exact HEAD PR-event CI: Market Anchor Shadow #50994680468 SUCCESS; Python 3.12 Runtime Lock #50994680461 SUCCESS.
- The first runtime-lock attempt failed because an existing static trigger-contract test expected the old `actions/upload-artifact@v4` tag. The test was corrected to require the verified v4.6.2 SHA. Both superseding push and PR-event runs passed on the final exact HEAD.
- PR #1236 must not be merged independently of #1235/#1234. PR #1234 itself remains blocked behind the separate root default-deny HUMAN-MERGE prerequisite #1119.

**Fresh pre-match-only odds ledger aggregate.**
- SELECT on `public.odds_snapshots` read only league, event ID, snapshot timestamp, database-created timestamp and kickoff; no prices, probabilities, scores, outcomes or settlements were selected.
- Total remains **3,966 snapshots / 327 events**, with **3,915** satisfying `snapshot_time_utc < created_at < commence_time_utc`; **zero future events** have a strict persisted pre-kickoff quote.
- Per-league totals remain: Bundesliga 404/394 strict; EPL 1,151/1,135; Eredivisie 412/410; La Liga 806/798; Ligue 1 394/387; Primeira Liga 9/9; RPL 156/153; Serie A 625/620; Turkey Super Lig 9/9. The numerator is strict persisted pre-kickoff snapshots, not unique fixtures.
- Newest saved snapshots remain EPL 2026-10-09 15:25:57 UTC, Serie A 2026-10-13 14:48:53 UTC, RPL 2026-09-05 15:07:55 UTC, and 2026-09-11 for the other listed leagues. No future quote exists for a new forward preview.
- This proves database persistence ordering for the quote row only. `odds_snapshots` has no source-artifact/run/SHA foreign link; therefore it does **not** prove source-before-quote for the original match statistics.

**Free-source audit inventory refreshed from open V2 PRs.**
- #1231 Highlightly: HOLD — gambling-use scope ambiguous, generic stat schema, no point-in-time first-seen receipts.
- #1230 SportAPI: HOLD — documented Free stats omit corners, which are required by the frozen 19-feature contract.
- #1229 BALLDONTLIE: HOLD — Free tier excludes match/team statistics and events.
- #1228 Sports Data Vault: HOLD — free sample is short, paid archive, unresolved upstream rights and per-match provenance.
- #1224 PitchAPI: HOLD — exact field parity and upstream competition rights unresolved.
- #1223 11footy: HOLD — CC BY-NC 4.0, no row-level first-seen/correction provenance, stale release.
- #1217 Lega Serie A SDP: HOLD — official data rights and feature parity not established.
- #1215 open-matchday: HOLD — non-commercial compilation, unresolved upstream rights and point-in-time provenance.
- #1212 SoccerdataAPI: HOLD — terms prohibit systematic retrieval without written permission.
- #1210 Football Soccer API: HOLD — Free statistics/season depth conflict; no API probe made.
No candidate is approved for integration, no free-provider endpoint was called, and no data sample was downloaded.

**Frozen model and safety.**
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`.
- Historical stability remains FAILED; prospective target-outcome gate remains **0/30**. No protected 2026/27 outcome was read or scored. No independent Brier/LogLoss comparison exists.
- Root hold #1119 remains open; exact-head lookup shows eight PR validation workflows plus its dedicated push workflow SUCCESS (9 total). No merge or approval was performed in this run.
- No main update/merge, Supabase write/DDL, paid API call, quote collector dispatch, production .pkl change, candidate/feature/weight/lambda/protocol/gate change, schedule change, other-agent configuration change, bet, publication or promotion occurred.


---

## 2026-12-22 09:55 UTC — fresh Supabase pre-match check and live-source compliance hold

**Fresh-main and PR state.**
- Re-read the default branch and the full current main `PROJECT_CONTINUITY.md`. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main change was made.
- The current documentation PR [#1225](https://github.com/MaksimBlud/football-ai/pull/1225) is open / HUMAN-MERGE, exact HEAD `5a328f6f9581a291da4a0ca6df9fd09a231635e6`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`. GitHub's exact-HEAD check-runs endpoint reports **7/7 completed SUCCESS** on this exact SHA (runs #50994963922, #50994963921, #50994965206, #50994963906, #50994963923, #50994963809, #50994963904). The prior 04:56 UTC checkpoint SHA `b4e28d1` is superseded by this current head.
- Root default-deny PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; exact-HEAD check-runs endpoint reports **9/9 SUCCESS**. It has not been merged. Its patch holds live V2 source/inference steps behind `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes workflow-level Supabase credentials, and leaves existing cron expressions unchanged.

**Important source-rights blocker.**
- Main's four original V2 source/forward workflows are still reported by GitHub as `state=active`. Main YAML still contains daily schedules: current-form source capture `50 5 * * *`, free real-quote diagnostic `13 6 * * *`, original forward `8 8 * * *`, and current-form forward `18 8 * * *`.
- Open Draft [#1196](https://github.com/MaksimBlud/football-ai/pull/1196) records the official Football-Data policy recheck through 2026-12-18: the twice-weekly light-download ceiling is explicitly **not authorization for this project's daily collector**; automated source capture, inference and training remain false pending provider authorization. Therefore the unmerged root hold #1119 remains the immediate safety/compliance prerequisite. No schedule was changed, no workflow was dispatched, and no provider URL was requested in this run.

**Fresh Supabase read-only check — 2026-12-22 09:55 UTC.**
- Ran one SELECT aggregate on `public.odds_snapshots`, filtered strictly to `commence_time_utc > NOW()`; selected only counts and timestamps (no prices, outcomes, scores or settlements).
- Result: `future_snapshot_rows=0`, `future_events=0`, `strictly_prematch_rows=0`, `timing_violations=0`; no next kickoff or future snapshot timestamp was present.
- Thus there is no currently saved future quote from which to produce a real forward V2 preview. No Supabase write or DDL occurred.

**Code-level causal-persistence gap and existing repair.**
- Main `serie_a_v2_frozen_shadow_preview.py` currently defines `MARKET_KEYS` without `created_at`; `fetch_saved_upcoming_serie_a_quotes` selects only event/league/team/kickoff/snapshot/prices. The shadow preview therefore checks `snapshot_time_utc < kickoff` but cannot independently require database persistence `created_at < kickoff`.
- Existing open Draft [#1232](https://github.com/MaksimBlud/football-ai/pull/1232) adds the metadata-only immutable quote receipt and validates the strict causal relation `snapshot_time < created_at < kickoff`, exact saved-row SHA, collector run/attempt/head SHA, and source-parent completion before quote. It also binds the quote receipt artifact to the original forward capture. [#1233](https://github.com/MaksimBlud/football-ai/pull/1233) adds the exact Python runtime lock to the collector provenance closure. These are existing repairs; no duplicate implementation was created.
- #1232 is stacked on #1222, and #1233 is stacked on #1232. The root hold #1119 remains a separate prerequisite; do not treat these PRs as independent main-ready changes or bypass HUMAN-MERGE ordering.

**Frozen candidate remains untouched.**
- Original candidate SHA: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows through 2026-06-30; `active_lambda=0`; `shadow_residual_lambda=1`; historical stability FAILED; prospective outcome gate 0/30.
- No target outcomes were read or scored. No independent Brier/LogLoss comparison exists and no superiority claim is permitted.
- No main update/merge, Supabase write/DDL, paid API call, quote-collector dispatch, production `.pkl` access/change, candidate/feature/weight/lambda/protocol/gate change, schedule change, other-agent configuration change, bet, publication or promotion occurred. HUMAN-MERGE only.

---

## 2026-12-22 13:53 UTC — same-day source/forward proof; no eligible quotes

**Fresh main and scheduled runtime.**
- Rechecked the repository default branch: latest main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Re-read the main source collector, current-form forward reader, original forward reader, and source workflow. The main current-form source collector is still blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`; its current implementation fully calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering and writes the unfiltered `raw` response to `serie_a_2627.csv`.
- Main scheduled Current-Form Source Capture run [#51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925) completed successfully on exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae` at 2026-12-22 13:00:37 UTC. Its log summary reports `completed_primary_events=160`, `current_season_completed_prior_day_rows=160`, `feature_source_gate_passed=true`, 10 historical files plus 1 current-season file, frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, `paid_provider_calls=0`, `supabase_writes=0`, and `target_outcomes_scored=false`.
- Source artifact #17549401069: 445,433 bytes, GitHub artifact SHA-256 `0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221`. **The artifact was not downloaded or opened.** The current-main source code's raw-response archive behavior remains a reason to keep the filtered-archive repair in the existing PR chain.
- Main Current-Form Forward-Only Preview run [#51063854912](https://github.com/MaksimBlud/football-ai/actions/runs/51063854912) completed successfully immediately after source capture. Its log verifies source artifact #17549401069 and the exact SHA above, parent run #51063630925 completed before forward capture, source age 41 seconds, and candidate SHA unchanged. It reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcome_evaluation_gate_open=false`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Forward artifact #17549181861: 446,634 bytes, SHA-256 `7c19bc68532998ab108c73fd2d715ee1222e71880eb29e3b87ec7482929c2fdb`; not downloaded/opened.
- Main Free Real-Quote Diagnostic run [#51074686468](https://github.com/MaksimBlud/football-ai/actions/runs/51074686468) completed successfully at 2026-12-22 13:53:41 UTC. Its log reports `history_rows=3800`, `quoted_fixtures=0`, `FUTURE_QUOTE=0`, and no source-after-quote rows. Artifact #17554007161: 425,067 bytes, SHA-256 `adeb18dc0c93ce508c564574023edbb4f7d926f00c1db159b56c0d52bf281712`; not downloaded/opened.

**Existing filtered-source repair and exact CI.**
- The current-main raw CSV behavior is already addressed in the existing source branch: PR [#1191](https://github.com/MaksimBlud/football-ai/pull/1191) implements date-prefix-only parsing and prior-day-only archive serialization. The newer restack [#1222](https://github.com/MaksimBlud/football-ai/pull/1222), exact HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012`, carries that parser/archive behavior plus identity encoding and exact Content-Length verification. Its exact-head push run #50666329230 and PR run #50666344629 both succeeded; the PR job log confirms 365 V2/source/forward/runtime tests plus 53 provider-rights/private-archive tests passed, with frozen candidate and production `.pkl` unchanged. #1222 remains Draft/stacked; do not duplicate or merge it independently.
- Root default-deny PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, unmerged, and has no recorded reviews. Exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; eight PR-event workflows completed SUCCESS and its dedicated push V2 test also completed SUCCESS (118 tests in 2.22 seconds). The patch is not on main yet. The scheduled main source/forward runs above therefore used the unguarded main workflow/code, not the root-hold branch. HUMAN-MERGE remains required.
- Action/runtime hardening PR [#1236](https://github.com/MaksimBlud/football-ai/pull/1236) remains Draft and stacked on #1235 → #1234 → #1119. Its exact-head push and PR workflows succeeded (Python 3.12 runtime regression: 89 tests; frozen shadow validation: 15 tests). No branch was merged.

**Read-only Supabase checks — 2026-12-22 13:52 UTC.**
- `public.odds_snapshots` aggregate selected counts/timestamps only: 3,966 total rows; 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`; zero future events with a strict pre-match row; zero strict rows created in the last 24 hours; latest valid snapshot time `2026-10-13 14:48:53.04262+00` UTC. No odds, probabilities, scores, results or settlement fields were selected.
- Metadata-only primary event count from `public.league_finished_results` selected only `match_date, home_team, away_team` under the `SERIE_A`, `2026-2027` scope: 163 distinct raw fixture identities through 2026-12-20. The workflow's own canonicalized gate count was 160; these are different counting definitions and must not be conflated. No score/result fields were selected in the metadata query.
- Catalog-only RLS check reconfirmed `relrowsecurity=false` for `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No DDL or data writes were made; this remains a separate security issue, not a reason to change V2.

**Frozen evaluation status and safety.**
- The original V2 candidate remains SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with the original 19-feature/20×2-weight contract, `active_lambda=0` and `shadow_lambda=1`. The 30-primary-event feature-input gate has passed for lagged current-form source; the separate prospective target-outcome evaluation gate remains CLOSED at 0/30 because no eligible prospective forecasts were captured.
- No target outcomes were read or scored by the forward run. No independent Brier/LogLoss comparison exists; no superiority claim is permitted. No main update/merge, Supabase write/DDL, paid request, quote-collector dispatch, production `.pkl` change, model/feature/weight/lambda/protocol change, schedule change, other-agent setting change, bet, publication or promotion occurred. All new artifact bytes remain unopened.


---

## 2026-12-22 16:00 UTC — later main original/current-form forward runs; zero eligible quotes

**Fresh main and exact scheduled runs.**
- Re-read main, PROJECT_CONTINUITY.md, the original/current-form workflows, and their Python entrypoints. Main remains 84c9f61e0750e73d052a600b201c04a912edb5ae; main continuity blob is 2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b. No main update was made.
- Main Original Forward-Only Preview [#51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878) ran on that exact main at 2026-12-22 15:45:51–15:46:40 UTC. Its job passed **71** V2/source/forward regression tests, then authenticated the actual source artifact #17554007161 and source run #51074686468. The log reports 3,800 historical results / 10 pre-prospective source files, source_archive_sha256_verified=true, quotes_seen=0, future_quotes_checked=0, forecasts_created=0, v2_diagnostic_previews_captured=0, paid_provider_calls=0, and supabase_writes=0. Output artifact #17564022233 is 1,456 bytes, GitHub digest sha256:c7ec4d3710a6fd0961c242928a0341de5e738b0cadf37f55af15a7ffe3e9f5fc; metadata only, not downloaded/opened.
- Main Current-Form Forward-Only Preview [#51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269) ran on the same main at 2026-12-22 15:52:57–15:53:42 UTC. Its job passed **53** tests and independently verified source artifact #17549401069, SHA-256 0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221, parent source run #51063630925, exact main head SHA and workflow path. The source manifest reports 160 current-season prior-day rows, 3,960 historical match rows, 10 old-season CSVs / 11 source files, and source age **10,381 seconds (2h 53m 1s)** at verification. It reports quotes_seen=0, v2_current_form_shadow_captured=0, target_outcomes_read=false, target_outcomes_scored=false, paid_provider_calls=0, and production_or_supabase_writes=0. Output artifact #17565702189 is 446,639 bytes, digest sha256:70304ad0ddb809740e6ebb901fd62f0f3872db91ac3c26f6d44fec715a6d6e64; metadata only, not downloaded/opened.
- The separate Source Capture run #51063630925 remains the authenticated parent of the current-form preview. Its artifact #17549401069 was not opened. These are source/forward integrity observations only, not eligible V2 forecast observations.

**Main defects and existing, non-duplicated repairs.**
- Main original forward script serie_a_v2_forward_capture.py remains blob 5db02cbd1367ed25b994b152acf371421859a014. Its current main() still calls fetch_saved_upcoming_serie_a_quotes(...) before discover_archives(...). The workflow separately attests a source ZIP before invoking the script, but the CLI itself does not bind that attestation to its quote read; the stronger function-level source-before-first-quote ordering is still absent on main.
- Existing Draft [#1188](https://github.com/MaksimBlud/football-ai/pull/1188), exact HEAD f2d3c8904b6684aa5705648f0a69cbcd8e3956ef, fixes this with a default-deny rights/private-artifact preflight, newest-source parent + ZIP verification before the lazy quote callback, and a direct main() orchestration-order regression. Its exact-head PR run [#49633246777](https://github.com/MaksimBlud/football-ai/actions/runs/49633246777) completed SUCCESS: **126** V2/source/forward tests and **53** provider-rights/private-artifact tests passed; the frozen candidate and production .pkl guard passed. #1188 is stacked on #1186 → #1120 → root #1119; do not merge it independently.
- Main current-form source collector remains blob 9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4 and still fully parses the raw CSV before filtering and archives the unfiltered response bytes. Existing Draft [#1222](https://github.com/MaksimBlud/football-ai/pull/1222), exact HEAD 521a2ee14100f4272a78adb9f5eae4f9f65a8012, carries the date-prefix-only parser, prior-day-only archive, response-length/encoding integrity and artifact privacy checks. Exact-head PR run [#50666344629](https://github.com/MaksimBlud/football-ai/actions/runs/50666344629) completed SUCCESS: **365** V2/source/forward/runtime tests plus **53** rights/private-artifact tests passed; frozen candidate and production .pkl unchanged guard passed. #1222 remains stacked on #1221 → #1220 → #1218 and the provider-rights chain; no duplicate fix was created.
- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains OPEN, non-Draft, unmerged, and has **no submitted reviews**. Exact HEAD remains 2ad94f559a4e43a65379d9857d7c625e6908bf6f; the previously verified eight PR-event checks, including 118 original V2 tests, are successful. Main still contains active scheduled workflows, job-wide Supabase credentials and raw source artifact uploads until HUMAN-MERGE and a post-merge exact-main audit. No live workflow was dispatched by this audit.

**Read-only Supabase pre-match aggregate — 2026-12-22 16:00 UTC.**
- One SELECT grouped only by league and selected row/event counts plus timestamps from public.odds_snapshots; no prices, probabilities, scores, results or settlement columns were read.
- Across leagues: **3,966** rows total; **3,915** satisfy the observed timing predicate snapshot_time_utc < created_at < commence_time_utc; **327** distinct event IDs among those strict rows.
- A second aggregate returned **0** future strict pre-match rows and **0** future strict pre-match events. Latest row satisfying the predicate remains 2026-10-13 14:48:53.04262+00 UTC.
- This predicate is not an immutable persistence receipt: privileged roles can update created_at. Existing Draft [#1232](https://github.com/MaksimBlud/football-ai/pull/1232) provides the collector-time quote-row SHA receipt and exact collector-run provenance; #1233 pins the runtime-lock blob. Both remain stacked and offline/synthetic only.
- Catalog-only Supabase inspection again reports RLS disabled on public.teams, public.predictions, public.match_statistics, public.league_prediction_ledger, and public.epl_ai_market_pair_ledger. No DDL or data write was performed. Enabling RLS without designed policies would block existing access, so no automatic remediation was attempted.

**Public artifact / provider-rights hold.**
- Repository metadata still reports the repository as public. Source-bearing artifacts #17549401069 and #17554007161 remain unexpired; the artifact bytes were not downloaded/opened. Because main's current-form collector archives the raw response, #17549401069 must be treated as potentially containing unfiltered current-season source rows and therefore as potentially public source data pending owner review.
- Root #1119 can hold future workflow execution after HUMAN-MERGE; it does not delete already-created artifacts or retroactively make them private. No artifact deletion, retention change, repository-visibility change or schedule modification was attempted.
- The provider-rights chain still has no explicit authorization for automated Football-Data capture/inference. Free availability is not a licence; the source remains HOLD until the rights issue is resolved. No provider request was made.

**Frozen candidate and scientific status.**
- Original candidate remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, active_lambda=0, shadow_lambda=1.
- Feature-input gate is 160 completed primary identities for lagged current-form inputs; this is not the prospective target-outcome gate. Prospective gate remains **0/30**; historical stability remains FAILED; no admissible independent Brier/LogLoss comparison exists.
- No target outcomes were read or scored. No main update/merge, Supabase write/DDL, paid API call, quote-collector dispatch, production .pkl change, candidate/feature/weight/lambda/protocol/gate change, schedule/other-agent setting change, bet, publication or promotion occurred. HUMAN-MERGE only.


### Superseding runtime/source checkpoint — 2026-12-22 17:00 UTC

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main was read before this update. No main change occurred.
- Re-read the exact main Original Forward, Current-Form Forward, and Current-Form Source Capture workflows and Python entrypoints. Main Original Forward still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` in `main()`; the existing source-first fix is stacked in Draft #1188. Main Current-Form Source Capture still parses the complete raw current-season CSV before prior-day filtering and writes the original raw bytes into the archive; the existing filtered-source fix is stacked in Draft #1222. The current source/forward claims therefore do not yet prove that protected same-day/future result fields were never parsed or archived. Do not inspect those archived bytes or read protected outcomes; require the safe parser/receipt chain before using this source for V2.
- Fresh main V2 runtime logs:
  - Original Forward [#51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878): SUCCESS, 71 tests; attested source artifact #17554007161 from run #51074686468, digest `adeb18dc0c93ce508c564574023edbb4f7d926f00c1db159b56c0d52bf281712`; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, paid calls 0, Supabase writes 0. Forward artifact #17564022233 digest `c7ec4d3710a6fd0961c242928a0341de5e738b0cadf37f55af15a7ffe3e9f5fc`.
  - Current-Form Source Capture [#51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925): SUCCESS, 19 tests; feature-input metadata gate 160; 10 historical CSV + current-season CSV (11 files); candidate SHA unchanged; artifact #17549401069 digest `0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221`; paid calls 0, Supabase writes 0, target outcomes scored false.
  - Current-Form Forward [#51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269): SUCCESS, 53 tests; source artifact #17549401069 verified; source age 10,381 seconds at inspection; 0 V2 shadow captures; target outcomes read/scored false; artifact #17565702189 digest `70304ad0ddb809740e6bbb901fd62f0f3872db91ac3c26f6d44fec715a6d6e64`.
  - Free Real-Quote Diagnostic [#51074686468](https://github.com/MaksimBlud/football-ai/actions/runs/51074686468): SUCCESS, 53 tests; 3,800 historical rows; zero quotes; zero source-observed-after-quote rows; artifact #17554007161 above.
- Read-only Supabase aggregate on `public.odds_snapshots` (timestamps only; no prices or outcomes): 3,966 rows; 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`; zero future events with such a quote; zero such rows persisted in the last 24 hours; latest strict snapshot 2026-10-13 14:48:53.042620 UTC. `created_at` remains mutable by privileged roles, so this is not an immutable collector receipt. No Supabase write/DDL.
- Main workflow logs still warn that checkout@v4, setup-python@v5 and upload-artifact@v4 (Node 20 actions) are forced onto Node 24. New child [PR #1237](https://github.com/MaksimBlud/football-ai/pull/1237), stacked on #1236 → #1235 → #1234, pins verified Node 24 releases in six original V2 workflows and updates two existing regression tests. Upstream tags and action.yml runtime were checked: checkout v6.0.1 SHA `8e8c483db84b4bee98b60c0593521ed34d9990e8`, setup-python v6.1.0 SHA `83679a892e2d95755f2dac6acb0bfd1e9ac5d548`, upload-artifact v6.0.0 SHA `b7c566a772e6b6bfb58ed0dc250532a479d7789f`; each declares Node 24.
- Exact #1237 HEAD `db5d9848262a9d8f0ff91a9201dd1bfa107f4496`; 8 commits ahead / 0 behind parent #1236 HEAD; exactly 6 workflow + 2 test files. Exact-head push runtime [#51116673920](https://github.com/MaksimBlud/football-ai/actions/runs/51116673920) SUCCESS, 89 tests; PR runtime [#51116691985](https://github.com/MaksimBlud/football-ai/actions/runs/51116691985) SUCCESS, 89 tests; PR shadow validation [#51116693253](https://github.com/MaksimBlud/football-ai/actions/runs/51116693253) SUCCESS, 15 tests. An initial run caught one stale hard-coded upload-artifact SHA in the manual quote-trigger regression; it was corrected before the final exact-head runs. The Node 20 forced-runtime warning is absent from the final logs. #1237 remains Draft / HUMAN-MERGE and must not be merged independently of its parent chain. Existing V2 cron strings were asserted unchanged.
- The separate repository auto-merge workflow [#51104520525](https://github.com/MaksimBlud/football-ai/actions/runs/51104520525) ran a healthy no-op: `SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI`; it did not merge a V2 PR. Main branch metadata currently reports `protected=false` and no required status checks. HUMAN-MERGE remains the explicit operating rule; repository-level enforcement is not configured.
- Public-schema Supabase advisor still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS/DDL change was made. This check covered only the public schema.
- Frozen original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`; feature-input gate 160/30; prospective target-outcome gate 0/30; no admissible independent Brier/LogLoss result and no superiority claim. No candidate/weight/threshold/production `.pkl` change, paid provider request, quote dispatch, protected outcome read, main update or merge.


### Superseding feature-input metadata check — 2026-12-22 18:49 UTC

- A fresh read-only Supabase query against `public.league_finished_results` selected only `match_date, home_team, away_team` through aggregate expressions. Filter: `league='SERIE_A'`, `season='2026-2027'`, dates from 2026-07-01 strictly before the current UTC date. It returned **163 unique primary-event identities**, first date 2026-08-22 and latest date 2026-12-20. No score, result, odds, settlement, or target-outcome columns were selected.
- The latest successful main Current-Form Source Capture [run #51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925) had recorded **160** feature-input metadata identities and 160 completed prior-day CSV rows at its 2026-12-22 13:00 UTC capture. The later metadata-only Supabase count is three higher. This is a source/count reconciliation gap, not evidence that the three identities are present in the Football-Data archive; no identities or result values were compared in this check.
- The preregistered feature-input threshold remains passed (163 >= 30), but this does not open the separate target-outcome evaluation gate, which remains **0/30**. No target outcomes were read, no feature vector or forecast was calculated, and no source was admitted: Football-Data rights remain HOLD and current main still has the full-CSV parser/raw-archive defect addressed by the existing filtered-source PR chain.
- No Supabase write/DDL, provider request, quote read, paid API call, model/weight/protocol change, main update, merge, or schedule/other-agent change occurred.


### Live Football API public-documentation refresh — 2026-12-22

- Official docs and Terms were rechecked on 2026-12-22. The new-account grant is **500 one-time credits**, 1 credit each for `league_fixtures`, `team_matches`, and `live_match_details`; credits do not expire. This is not a recurring monthly allowance.
- The historical guide documents `team_matches` fixture/result lookup with a `season` parameter, but does not prove that `live_match_details` returns complete historical match statistics. The Serie A page lists 2026/27 and 96 past seasons; this is not a per-fixture statistics-completeness statement.
- The `live_match_details` event schema now documents optional `detail.is_second_yellow` / `detail.is_penalty` flags. The flag is useful but the docs do not specify exact second-yellow event/count semantics against the frozen Football-Data `HY/HR` fields. The four card features remain unverified.
- Terms v2.2 (effective 2026-12-05) permit use/storage/redistribution of API data in customer applications while the account is active, but the licence ends after 12 months without subscription/payment/successful request and stored data must be deleted or irreversibly anonymised within 30 days. The provider disclaims completeness/accuracy/timeliness and mentions unnamed third-party upstream data providers.
- Existing source audit [PR #1149](https://github.com/MaksimBlud/football-ai/pull/1149) was extended offline with these facts, manifest assertions and tests. Current branch HEAD is `627a0b22e0800a0f1a8a2c2ce653a3c42784ed69` (131 commits ahead / 0 behind); exact-head CI for this new commit has not yet been observed, so it is **not** counted as validated. The audit remains `HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED`; no account/key/API call/download, feature calculation, inference, paid request, odds use, Supabase operation or target-outcome read occurred.
- The audit-only workflow was updated to include the Live Football API manifest/report/tests, pin the already verified Node 24 checkout/setup-python action SHAs, and validate on PR events as well as branch pushes. No schedule or cron was added or changed.

Official references: [API docs](https://www.live-football-api.com/docs), [Serie A page](https://www.live-football-api.com/serie-a-api), [historical archive guide](https://www.live-football-api.com/blog/access-historical-football-data-archive-api), [pricing](https://www.live-football-api.com/pricing), [Terms v2.2](https://www.live-football-api.com/terms).


### Stacked source-audit synchronization checkpoint — 2026-12-22 19:03 UTC

- Parent source-audit branch `research/v2-live-football-api-source-audit-20261209-run11` is at `398e5af955375dd80abeba2f7e82c0ad7f6f1913`, 101 commits ahead / 0 behind main. Its existing Live Football API audit workflow is now Node 24 pinned and has a `pull_request` trigger for child PRs based on that parent branch; it runs the Live Football API tests and, on a child PR, the StrikerAPI audit/credit-planner tests. No schedule or cron was added.
- Child [PR #1149](https://github.com/MaksimBlud/football-ai/pull/1149) is at `034813b90946bebc5dfda932558de2b35ea2c5f2`. Current compare against the parent branch is **34 commits ahead / 2 behind**. The parent branch gained two workflow commits after the child base SHA `bca2d454bdb257bfac65684e6c5740bd655830fc`; no rebase, merge or force-push was performed. Do not treat the child PR as fully synchronized until its base is refreshed.
- The duplicate child workflow was removed; the child test now asserts the parent workflow's Node 24 pins, PR path filters and offline test commands. **No exact-head Actions run has yet been observed for child HEAD `034813b...`**. Earlier run #51130988285 (25/25) applies only to the earlier HEAD `cca5ad608d512b96ae915a39ed0169d55bd4ab3d`.
- Live Football API decision remains HOLD: documented `is_second_yellow` flag is not exact frozen HY/HR parity; historical fixture results do not prove historical match-stat completeness; upstream source identities/rights are not disclosed; terms disclaim completeness/accuracy/timeliness. No account/key/API call/download, feature calculation, inference, paid request, quote read, Supabase operation or target-outcome read occurred.
- Both source-audit PRs remain open/Draft/unmerged in the existing parent chain. HUMAN-MERGE only; main, schedules, Supabase and production artifacts are unchanged.


### Exact source-candidate stack CI — 2026-12-22 19:01 UTC

- Parent Live Football API audit branch HEAD: `398e5af955375dd80abeba2f7e82c0ad7f6f1913`; its Node 24-pinned offline workflow passed [#51142805062](https://github.com/MaksimBlud/football-ai/actions/runs/51142805062): **8/8 tests**.
- Child StrikerAPI source-audit branch HEAD: `034813b90946bebc5dfda932558de2b35ea2c5f2`; parent workflow validated the exact child PR context in [#51142858695](https://github.com/MaksimBlud/football-ai/actions/runs/51142858695): **10/10 Live Football API audit tests + 25/25 StrikerAPI/credit-planner tests = 35/35 PASS**. Checkout v6.0.1 and setup-python v6.1.0 are pinned to verified Node 24 SHAs. The separate La Liga path-triggered run is not V2 evidence.
- Current child-versus-parent compare remains **34 ahead / 2 behind** because the parent branch received two workflow commits after the child's recorded base SHA `bca2d454bdb257bfac65684e6c5740bd655830fc`. No rebase, merge or force-push was performed. Both PRs remain Draft / open / unmerged in the existing stack; HUMAN-MERGE only.
- This CI validates only offline source-rights/manifest/test contracts. Live Football API remains HOLD because historical match-stat completeness, exact second-yellow/HY-HR semantics and upstream rights are unverified. No account/key/API call/download, feature calculation, inference, paid request, quote read, Supabase operation or target-outcome read occurred.


### Scientific provenance clarification — V2 stability gate versus V1 robustness evidence

- The original V2 candidate JSON on main records `stability_gate_passed=false`, 19 frozen features, 3,799 training rows, `active_lambda=0`, `shadow_residual_lambda=1`, and SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. It does **not** contain its own Brier/LogLoss report.
- The V2 runtime's `stability_gate(report)` in `market_anchor_1x2_v2_shadow.py` explicitly requires `experiment_id=MARKET_ANCHOR_1X2_V1_ROBUSTNESS`, Serie A, `ALL_FOOTBALL`, and frozen lambda 1, then evaluates six fixed multi-period/uncertainty checks. Thus the often-quoted values 2/6 dual-metric prior-season wins, Brier bootstrap probability 0.6831, and LogLoss 0.6317 are **V1 robustness-report evidence consumed by the V2 gate**, not V2 prospective predictions or a V2-specific independent backtest.
- Verified source file: `experiments/market_anchor_1x2_v1_robustness_report.json`; exact values: six prior seasons, two dual-metric wins, Brier 95% CI [-0.0051650435, +0.0032368771], LogLoss 95% CI [-0.0080689479, +0.0060389577]. Both upper bounds cross zero and both probabilities are below the fixed 0.95 threshold, so the V2 gate correctly remains false. Do not attribute these numeric metrics to V2 itself.
- No new V2 Brier/LogLoss result exists: prospective outcome gate remains 0/30, no protected target outcomes were read, and no V2 shadow forecast was produced in this run. This clarification prevents mixing V1 robustness evidence with V2's frozen candidate status.


### Football-Data automated-frequency rights blocker — 2026-12-22

- Main workflow `.github/workflows/serie-a-v2-current-form-source-capture.yml` has `cron: 50 5 * * *`; `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml` has `cron: 13 6 * * *`. Both retain push/manual triggers and fetch/archive Football-Data CSVs. The two daily schedules together imply up to 14 automated source-download days per week. No schedule was modified.
- The current official [Football-Data fair-use policy](https://football-data.co.uk/contact.php), rechecked 2026-12-22, limits free automated access to light automation no more than twice weekly and describes the data as intended for private personal betting or academic research. It says the free files are not intended for commercial or AI data-training projects using automated bots/scrapers, and that no permission should be assumed for uses outside the stated scope without a grant. This project uses a frozen model (no new training in this run), so the AI-training clause is not treated as an automatic finding about inference; however, the current daily automation plainly exceeds the published frequency limit and no separate rights grant is recorded.
- This is a source-rights blocker, not authorization to change schedules. Per owner instruction, no cron/trigger was edited. Root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, 8/8 PR checks plus the exact push shadow check SUCCESS, no review approval and no merge. It must be manually considered before further live access; merging it would gate access, not grant source rights.
- The main source-capture and free-diagnostic runs on 2026-12-22 are operational evidence only, not rights approval or admissible new V2 forecasts. No source was fetched in this audit, no target outcomes were read, no paid API or quote request occurred, and no Supabase write/DDL, main update, merge, production .pkl change, schedule change or other-agent configuration change occurred.


### Historical match-ID linkage blocker — 2026-12-22

- The official Live Football API docs state `GET /live_match_details` requires `match_id` **from `/matches`**, a date-based real-time endpoint. `GET /team_matches` documents historical season fixtures/results and returns match IDs, but does not document that those historical IDs are accepted by `/live_match_details`. Historical fixture coverage therefore does not prove historical match-stat coverage for V2's lagged corners/card features.
- Existing source audit [PR #1149](https://github.com/MaksimBlud/football-ai/pull/1149) was updated to lock this distinction. Latest child HEAD `f8cf3eef06fbb0d76ce19f188887f0395dda4f20`; current compare against parent branch is 37 ahead / 2 behind. Exact child PR CI [#51144339037](https://github.com/MaksimBlud/football-ai/actions/runs/51144339037) passed 10/10 Live Football API tests + 25/25 StrikerAPI/credit-planner tests (35/35 total). Parent branch HEAD `398e5af955375dd80abeba2f7e82c0ad7f6f1913` has 8/8 push audit tests in [#51142805062](https://github.com/MaksimBlud/football-ai/actions/runs/51142805062).
- The source candidate remains HOLD; no account/key/API call, match ID, download, feature calculation, inference, paid request, quote read, Supabase write/DDL or target-outcome access occurred. The child PR is Draft/open/unmerged and remains HUMAN-MERGE only.


### Superseding source/runtime checkpoint — 2026-12-22 (latest verified runs)

**Fresh main and V2 runtime.**
- Re-read current main, main `PROJECT_CONTINUITY.md`, the original/current-form workflow files and Python entrypoints. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge occurred.
- Main Original Forward run [#51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878) is SUCCESS on exact main. Its job completed 71 V2/source/forward regression tests, then authenticated the prior source artifact and parent run. It reports `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, paid calls 0 and Supabase writes 0.
- Main Current-Form Source Capture run [#51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925) is SUCCESS with 19 tests. It reports 160 completed primary identities, 160 current-season prior-day rows, 10 historical files plus one current-season file, and unchanged frozen candidate SHA. This is not a fresh forecast.
- Main Current-Form Forward run [#51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269) is SUCCESS with 53 tests; source artifact SHA and parent run are verified, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, and target outcomes read/scored are false.
- Main Free Real-Quote Diagnostic [#51074686468](https://github.com/MaksimBlud/football-ai/actions/runs/51074686468) is SUCCESS with 53 tests and zero quoted fixtures. No saved pre-match quote has become available.

**Current-form source parser review and existing repair.**
- Main still uses the old full-CSV parser/raw-response archive path. The current main source workflow has not been replaced by the safer branch.
- Re-read the exact source parser in Draft [#1222](https://github.com/MaksimBlud/football-ai/pull/1222), HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012`. It validates the frozen protocol blob before parsing; the 30-primary-event gate reads only fixture identity metadata `match_date, home_team, away_team`, not score/result fields. Its date-prefix parser stops before same-day/future row tails, fully parses only strictly prior-day rows, and archives only the filtered prior-day CSV. The raw response SHA/length is recorded, but the raw response itself is not archived. The branch still requires its parent rights/default-deny chain and HUMAN-MERGE; it is not on main.
- Exact #1222 push run [#50666329230](https://github.com/MaksimBlud/football-ai/actions/runs/50666329230) and PR run [#50666344629](https://github.com/MaksimBlud/football-ai/actions/runs/50666344629) are SUCCESS. The previously recorded PR job reports 365 V2/source/forward/runtime tests plus 53 provider-rights/private-archive tests. Do not merge this stacked PR independently.

**Original forward source-before-quote and root hold.**
- Main original forward still calls the saved-quote fetch before archive discovery inside its CLI orchestration. Existing Draft [#1188](https://github.com/MaksimBlud/football-ai/pull/1188) puts the lazy quote callback behind the verified source parent/run/archive gate. Its exact push run [#49633229970](https://github.com/MaksimBlud/football-ai/actions/runs/49633229970) and PR run [#49633246777](https://github.com/MaksimBlud/football-ai/actions/runs/49633246777) are SUCCESS. #1188 is stacked on the rights/default-deny chain and is not independently mergeable.
- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and unmerged, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. Its eight PR checks and dedicated push V2 test are SUCCESS; no review approval is recorded. HUMAN-MERGE remains mandatory.

**Read-only Supabase pre-match-only aggregate — 2026-12-22.**
- This run queried only `public.odds_snapshots` and only rows satisfying `snapshot_time_utc < commence_time_utc AND created_at < commence_time_utc`. It selected league, row/event counts and timestamps only; no odds, probabilities, score, result, settlement or target-outcome columns were read.
- Aggregate: **3,915** strict pre-match snapshots across **327** events. Serie A contributes **620** strict snapshots across **63** events. There are **0** future events with a strict pre-match snapshot. The latest strict snapshot remains **2026-10-13 14:48:53.042620 UTC**. No strict pre-match row was created in the last 24 hours.
- No `league_finished_results` query, result-table read, Supabase write or DDL was performed in this run. The 30-event metadata-only gate behavior described above was inspected in code, not re-queried.

**New API-Football source audit.**
- New Draft [#1238](https://github.com/MaksimBlud/football-ai/pull/1238), exact HEAD `86a26d330c9eb20f9b9eb5e491b25249587a02a4`, adds a documentation-only audit, JSON rights manifest, eight offline regression tests and an offline Node 24 SHA-pinned workflow. Exact push run [#51156201948](https://github.com/MaksimBlud/football-ai/actions/runs/51156201948) and PR run [#51156213711](https://github.com/MaksimBlud/football-ai/actions/runs/51156213711) are SUCCESS; the PR job log confirms **8/8** tests.
- The current official pricing page advertises Free at $0, 100 requests/day, no card, all endpoint families but limited seasons. The official guide dated 2026-10-26 identifies the Free window as Year-4 through Year-2 (2022, 2023, 2024 in that article), so 2025/26 and 2026/27 access is not documented for Free. The statistics endpoint documents corners/yellow/red cards, but the provider says coverage flags do not guarantee every fixture and fields may be null.
- Terms say data comes from partners, third-party competition/statistic rights may apply, no explicit AI/ML training or durable private archive grant was found, and update frequency is not guaranteed. Decision remains HOLD; no account, key, API request, sample, download, free quota, paid plan or provider odds were used. This source cannot currently supply the required 2026/27 free current-form history.

**StrikerAPI documentation refresh.**
- Official docs now state that `get_game` costs 5 credits and `get_events` costs 10; the free plan has 500 credits/month and free history is limited to the latest two seasons, with older seasons requiring a paid plan or top-up. `get_game` documents team goals, corners, yellow cards and red cards, but its response also contains an odds object that must be discarded entirely by any future V2 feature adapter.
- The current data atlas describes box-score coverage for other European leagues in ambiguous date-range wording; the public docs do not provide a Serie A per-fixture completeness/null matrix. Timing documentation says match stats/events refresh hourly and in full daily around 10:00 UTC, with records overwritten on correction and no general per-stat revision history. The local SHA/UTC receipt can prove project capture time, not provider first-seen time.
- Existing Draft [#1149](https://github.com/MaksimBlud/football-ai/pull/1149) remains HOLD for exact Serie A free-season entitlement, per-fixture completeness/null rates, HY/HR card semantics and point-in-time revision provenance; exact HEAD `59f4a752cc31df3546d3a1a76f798b5c5255f156` passed 10 + 26 = **36/36** source-audit tests in [#51157768208](https://github.com/MaksimBlud/football-ai/actions/runs/51157768208). The provider's current [usage-rights page](https://strikerapi.com/docs/usage-rights) explicitly permits storage, research, backtesting, own-model training and derived forecasts on the Free plan; it prohibits raw dataset/feed/odds redistribution, grants no league rights/marks, publishes no per-dataset source list, and requires an open account while a product serves users from stored data. After account closure, internal research/backtesting may continue. [Timing and rights](https://strikerapi.com/docs/timing-and-rights) says stats can be overwritten on correction and no general per-stat revision history is retained; only a final-score/status change log started in December 2026. Thus provider-use rights are clearer than previously stated, but upstream provenance, exact feature parity and point-in-time receipts remain unproven. Free history is latest two seasons; the 500-credit monthly allowance is insufficient for the 160-match full-detail backfill estimate of 803 credits. No account, API request, key or quota was used.

**Quote receipt, source-before-quote and runtime closure.**
- Draft [#1233](https://github.com/MaksimBlud/football-ai/pull/1233), exact HEAD `bb57714303c103b80663562c4bbbbfbdacb59020`, is based on #1232 and passed the exact push run [#51159180263](https://github.com/MaksimBlud/football-ai/actions/runs/51159180263) and PR run [#51159188582](https://github.com/MaksimBlud/football-ai/actions/runs/51159188582). Each reports 395 frozen V2/source/runtime tests plus 53 provider-rights/quote tests, all successful. Earlier intermediate commits exposed stale workflow-SHA and action-pin assertions; those were corrected before this final exact HEAD.
- The branch now pins Node 24 actions across the manual quote collector and all relevant V2 forward/current-form/recovery/shadow workflows. The quote collector uses checkout v6.0.1, setup-python v6.1.0 and upload-artifact v6.0.0 by full SHA. It remains `workflow_dispatch` only, requires explicit `enable_paid_collection=true`, defaults false, and has no cron. It was not dispatched; no paid API call or Supabase write occurred.
- Recomputed the quote-capture dependency closure against repository Git blob SHAs: all **16/16** pinned components match exact bytes, including quote workflow, wrapper, writer, receipt module, Python lock, odds service, bookmaker snapshot, DB writer/config and identity helpers. The source and current-form forward scripts' expected workflow SHA pins were refreshed to the new exact workflow blobs.
- Receipt code verifies `source_parent_completed_at < collector_job_started_at < quote_snapshot_time < row_created_at < receipt_artifact_created_at`, and both quote snapshot and row-created timestamps must precede kickoff. The uploaded receipt contains event identity, timestamps and SHA commitments, not raw odds values; odds are used only inside the row hash to detect later row mutation.
- The same branch now checks committed `.pkl` changes against `origin/main...HEAD`, rather than only checking an uncommitted working-tree diff. The offline frozen-shadow workflow is explicitly classified and tested as no-provider/no-Supabase/no-public-artifact/no-schedule. #1233 remains Draft and stacked on #1232/#1222; HUMAN-MERGE only. Main still has the older manual collector workflow without this explicit paid-collection flag until the branch is manually integrated.

**Runtime and frozen-model status.**
- Node 24 action-pin child [#1237](https://github.com/MaksimBlud/football-ai/pull/1237), exact HEAD `b9769e0bec6074978164bbea2e0acddbdb72ad56`, has four exact successful runs: push [#51157897322](https://github.com/MaksimBlud/football-ai/actions/runs/51157897322) and PR [#51157915502](https://github.com/MaksimBlud/football-ai/actions/runs/51157915502) each pass 89 Python 3.12 runtime-lock tests; push [#51157897286](https://github.com/MaksimBlud/football-ai/actions/runs/51157897286) and PR [#51157915527](https://github.com/MaksimBlud/football-ai/actions/runs/51157915527) each pass 15 shadow/action-pin tests. It now covers the previously omitted `serie-a-frozen-v2-shadow-tests.yml` and `recover-market-anchor-v2-candidate.yml` in addition to the V2 forward/current-form workflows. All action refs are full verified Node 24 release SHAs; no Node 20 warnings appeared in the exact-head logs. The candidate-recovery workflow did not execute on this stacked PR. It remains Draft, based on the #1234–#1236 chain; no merge.
- Documentation PR [#1225](https://github.com/MaksimBlud/football-ai/pull/1225) had 7/7 checks SUCCESS at its preceding exact HEAD; this checkpoint is the next documentation-only update.
- Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED. The prospective target-outcome gate remains **0/30**. No admissible independent V2 Brier/LogLoss result exists; no superiority claim is permitted.

**Safety.**
- No main update/merge, Supabase write/DDL, paid/free provider API request, The Odds API call, quote-collector dispatch, production `.pkl` change, candidate/feature/weight/lambda/protocol/gate change, schedule/other-agent change, bet, publication, promotion or protected 2026/27 target-outcome read occurred. HUMAN-MERGE only.


### Superseding source-before-quote integration — 2026-12-22 20:22 UTC

- Re-read the current exact head of the original V2 source/quote integrity stack, Draft [#1233](https://github.com/MaksimBlud/football-ai/pull/1233), HEAD `bb57714303c103b80663562c4bbbbfbdacb59020`. Its `serie_a_v2_forward_capture.py::main()` now calls the fail-closed rights/private-archive preflight before external access, discovers the source archive catalog and quote-capture run metadata, and passes a lazy `fetch_quotes` callback into `capture_forward_with_source_preflight`. The callback does not import/create the Supabase client or read saved quotes until the helper has verified the newest eligible source parent run, downloaded source ZIP, GitHub SHA-256, source-before-quote chronology, and the quote collector receipt/job provenance.
- The exact #1233 branch contains the regression `test_main_uses_source_first_helper_and_keeps_supabase_quote_reader_lazy`, plus negative tests for absent source archives, bad digest, late source-parent completion, missing/unpinned quote collector runs, and mutated quote rows. Its original frozen candidate and production model-file guard remain in the CI job.
- Exact-head push run [#51159180263](https://github.com/MaksimBlud/football-ai/actions/runs/51159180263) and PR run [#51159188582](https://github.com/MaksimBlud/football-ai/actions/runs/51159188582) both completed SUCCESS. Each exact job log confirms **395** original V2/source/forward/runtime regressions plus **53** provider-rights/private-artifact preflight tests passed; the job also reports no broken requirements and verifies the frozen candidate and production model files are unchanged. These are offline/synthetic contract tests, not a live quote capture or forecast.
- This current #1233 stack therefore already carries the functional source-before-quote fix previously isolated in Draft #1188, with the newer immutable quote-receipt and collector-runtime provenance. Do **not** merge #1188 separately or duplicate its code; treat #1188 as a superseded parallel implementation for this ordering requirement. #1233 remains Draft/open/unmerged and must be considered only in its existing dependency order through #1232 and #1222 and their parents.
- The separate runtime-lock stack [#1237](https://github.com/MaksimBlud/football-ai/pull/1237), HEAD `b9769e0bec6074978164bbea2e0acddbdb72ad56`, has two exact successful push runs [#51157897322](https://github.com/MaksimBlud/football-ai/actions/runs/51157897322) and [#51157897286](https://github.com/MaksimBlud/football-ai/actions/runs/51157897286), and two exact successful PR runs [#51157915502](https://github.com/MaksimBlud/football-ai/actions/runs/51157915502) and [#51157915527](https://github.com/MaksimBlud/football-ai/actions/runs/51157915527): 89 Python 3.12 runtime-lock tests and 15 shadow/action-pin tests on both event types. #1237 is a separate stack based on #1234–#1236, not yet integrated into #1233; do not claim the combined source/receipt branch has passed the Python 3.12 runtime suite until those branches are composed and tested.
- No branch was merged, no main change, Supabase write/DDL, quote collector dispatch, paid/free provider API request, protected outcome read, production `.pkl` change, model/feature/weight/lambda/protocol change, schedule change or other-agent configuration change occurred. HUMAN-MERGE remains mandatory.

### Provider market last_update attestation and combined runtime stack — 2026-12-22 21:08 UTC

**New correctness gap found in the immutable quote receipt.**
- The existing #1233 receipt chronology proved source-job completion < collector-job start < local response-capture time < database persistence < receipt artifact creation. However, the collector's local `snapshot_time_utc` is assigned after the API response. The unchanged `aggregate_event_h2h` already reads the Odds API's market-level `last_update`, but the receipt discarded it. Thus local capture after source completion did not prove that the provider's market quote itself had been updated after the source archive.
- The provider's current [V4 documentation](https://the-odds-api.com/liveapi/guides/v4/) says the market-level `last_update` is the last time the API system saw odds for that market from the bookmaker; it stops advancing while a market is suspended/closed. The same endpoint returns both live and upcoming events. The new collector uses market-level timestamps, not the deprecated bookmaker-level timestamp. This is an API last-observed clock, not a bookmaker-signed or independently cryptographic timestamp.

**Integrated Draft PR #1240.**
- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240), exact HEAD `7e154ac9dbc2997a58f87ac1cb6d4720763ad2bf`, is based on #1232's exact branch HEAD `01832c296746897cb731a4270198f997ea05b29e`. It consolidates #1233's Node 24 workflow/action pinning with the new provider-side quote timestamp attestation, so the existing frozen-V2 validation workflow can target this combined exact head.
- The new helper records a deterministic metadata-only manifest for every bookmaker contributing to the unchanged H2H aggregate: bookmaker key + market `last_update` timestamp, min/max/count and SHA-256 commitment. No odds/prices, probabilities, raw provider payload or match outcomes are copied into the receipt.
- Receipt schema is V2. The verifier now requires source-job completion < earliest provider market update <= latest provider market update <= local snapshot < database `created_at` < receipt artifact creation. Missing/naive/duplicate/future provider timestamps fail closed.
- The manual collector now filters live/past events before local or Supabase persistence and aborts before persistence if timestamp metadata does not exactly cover the eligible pre-match rows. The original aggregate prices and market semantics are unchanged.
- The PR retains the Node 24 full-SHA action pins from #1233 across the relevant V2 workflows and the manual collector workflow. The collector remains `workflow_dispatch` only, `enable_paid_collection=false` by default, with no schedule.
- Exact PR runs were queued at 2026-12-22 21:08 UTC: [Frozen V2 Shadow Tests #51170357653](https://github.com/MaksimBlud/football-ai/actions/runs/51170357653) and [H2H Bookmaker Snapshot PR Validation #51170357570](https://github.com/MaksimBlud/football-ai/actions/runs/51170357570). At this checkpoint neither had completed; do not claim full V2 CI success yet.
- The earlier child [#1239](https://github.com/MaksimBlud/football-ai/pull/1239), based on #1233, passed its isolated H2H validation [#51169298665](https://github.com/MaksimBlud/football-ai/actions/runs/51169298665) (8 tests + compile + unchanged-production-artifact guard), but its base branch did not trigger the full frozen-V2 workflow. #1240 is the consolidated integration PR intended to obtain the exact full suite. Do not merge #1233/#1239 separately if #1240 completes and supersedes them; no PR was closed or merged in this run.

**Fresh main and pre-match Supabase check.**
- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge occurred. The latest main V2 scheduled runs remain source capture [#51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925), free diagnostic [#51074686468](https://github.com/MaksimBlud/football-ai/actions/runs/51074686468), original forward [#51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878), and current-form forward [#51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269). No newer main V2 run appeared in the latest run listing.
- Repeated only a metadata aggregate on `public.odds_snapshots`; no prices, probabilities, results, settlement or target-outcome fields were selected. Result: 3,966 rows, 327 event IDs, 3,915 strict pre-match rows, 0 future events with a strict quote, 0 strict rows in the last 24 hours; latest strict Serie A snapshot remains 2026-10-13 14:48:53 UTC.
- There is still no new admissible pre-match quote or forecast. The source-rights/default-deny chain is not on main.

**Frozen V2 and safety.**
- Frozen candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`. Prospective outcome gate remains 0/30; no independent Brier/LogLoss evidence exists and no superiority claim is allowed.
- No The Odds API request, workflow dispatch, account/key use, Supabase write/DDL, production `.pkl` change, model/feature/weight/lambda/protocol change, schedule/other-agent change, bet, publication, promotion or protected 2026/27 outcome read occurred. HUMAN-MERGE only.

### Provider timestamp gate — final exact-head CI and PR consolidation — 2026-12-22 21:12 UTC

**Final integrated code HEAD:** [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240), `8b631afc0bb038ce67ae16a4e391d4f1a53713c7`, Draft, mergeable, not merged. Base is #1232's branch at `01832c296746897cb731a4270198f997ea05b29e`.

**Exact-head CI completed successfully:**
- [Frozen V2 Shadow Tests #51170824439](https://github.com/MaksimBlud/football-ai/actions/runs/51170824439): 404 passed in 3.76s across the original V2/source/forward/quote-receipt/current-form/runtime-lock regression set; then 53 source-rights/provider-policy/workflow-preflight tests passed in 0.27s. The workflow also compiled the V2 modules including `serie_a_v2_quote_receipt.py` and `save_serie_a_odds_snapshot.py`.
- [H2H Bookmaker Snapshot PR Validation #51170824588](https://github.com/MaksimBlud/football-ai/actions/runs/51170824588): 8 passed in 0.12s; touched collector compilation and production-artifact-unchanged guard passed.
- A final strict explicit-offset regression was added after the initial integrated run; these 404 + 53 and 8-test results are for the resulting exact final HEAD `8b631afc...`, not the earlier `7e154ac9...` head.

**Deduplication:** Draft [#1233](https://github.com/MaksimBlud/football-ai/pull/1233) and [#1239](https://github.com/MaksimBlud/football-ai/pull/1239) were closed as superseded by #1240. Both are closed unmerged; no main update or merge occurred. #1240 consolidates #1233's Node 24 workflow pins and the provider market last_update attestation, and it is the single PR to review for this combined work.

**Final behavior added to #1240:**
- The unchanged aggregate is now tied to each contributing bookmaker's market-level `last_update`.
- Missing, naive, duplicate, future or pre-source provider timestamps fail closed.
- The receipt records only bookmaker keys, update times, min/max/count and a SHA-256 manifest; no odds/prices/probabilities or outcomes.
- The quote collector excludes live/past events before persistence and checks that provider metadata exactly covers the eligible pre-match rows.
- The forward gate requires source-job completion < earliest provider market update <= latest provider market update <= local snapshot < database persistence < receipt artifact creation.
- The provider timestamp is the API's last-observed market clock, not a bookmaker-signed timestamp.

No The Odds API request, workflow dispatch, account/key use, Supabase write/DDL, production artifact mutation, schedule change or protected outcome read was performed. The source-rights/default-deny chain and no-new-pre-match-quotes blocker remain. Frozen candidate, 19 features, weights, `active_lambda=0`, `shadow_lambda=1`, and prospective evaluation gate 0/30 remain unchanged.


## 2026-12-22 — exact V2 quote-date window and StrikerAPI credit plan

- New independent offline-only PR: [#1241](https://github.com/MaksimBlud/football-ai/pull/1241), current HEAD `96792a0b1b028ac36c0d6120585b00b6af13ce63`. Exact-head workflow run [#51183666252](https://github.com/MaksimBlud/football-ai/actions/runs/51183666252) completed SUCCESS: 16/16 offline tests, all four frozen source identities verified, candidate JSON and all production `.pkl` files unchanged. PR is Draft, mergeable, not merged.
- Important feature-window correction: `historical_football_signal_lab.py` has `deque(maxlen=30)`; the V2 as-of manifest `serie_a_v2_asof_feature_manifest.py` uses a strict date-only cutoff and excludes every match on the quote snapshot's UTC calendar date. A faithful plan therefore uses the provider's date-only `date` field, requires `match_date < quote_snapshot_utc_date`, and selects the latest 30 prior league matches per team. It must not include same-day matches merely because their kickoff was earlier than the quote.
- The planner pins four exact source blobs: `historical_football_signal_lab.py` `401b3a0893371bfa4a488ec92a4a54af2678c8f7`; `serie_a_v2_asof_feature_manifest.py` `06393c494e454149e679b2a0826c194de94ed3f5`; `serie_a_runtime_config.py` `305472ca129459bda69a55a1c1c9501b3aea7b51`; `league_runtime_config.py` `2bf99d6f80552021affff3a16c74019e3e78f633`. The planner uses the provider date-only `date` field and canonical V2 team keys after the existing alias mapping for identity/order; provider IDs are retained for detail-call IDs. No aliases or feature definitions changed.
- Official StrikerAPI pages checked 2026-12-22: Serie A coverage lists 160 completed 2026/27 matches and 380 in 2025/26; free plan history is latest two seasons. `get_game` costs 5 credits per match; `list_games` costs 2 credits per page with default 50; `get_events` costs 10 and is not required for the 19 V2 features. Free allowance is 500 credits/month. Full all-team 30-match coverage is a planning upper bound of 300 unique match details + 11 metadata pages = 1,522 credits, requiring four free periods. Exact smaller-cohort ID union is computed offline by #1241.
- Provider rights/completeness remain HOLD: its docs permit storage/research/model training on its plans subject to rights it can grant, but per-fixture completeness and upstream rights for this project remain unproven. No provider account, API key, API call, credit spend, download, or raw data capture occurred.
- Fresh read-only Supabase Serie A aggregate: 620 strictly pre-match snapshots, 63 distinct events, latest snapshot 2026-10-13 14:48:53 UTC, 0 rows created in the last 24h, 0 future-fixture snapshots/events.
- Fresh main SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `serie-a-v2-forward-preview.yml` still schedules the read-only forward workflow daily at 08:08 UTC; its current `serie_a_v2_forward_capture.py` still reads saved quotes before source preflight. The source-first implementation remains in the unmerged stacked #1240 chain; do not treat it as active on main. The paid odds snapshot workflow is manual-dispatch only; no paid API call was made.
- No main changes, merges, Supabase writes/DDL, paid API calls, production `.pkl` changes, candidate/weight/feature changes, protected target-outcome reads, or schedule/other-agent changes.

### Superseding StrikerAPI credit-plan correction — 2026-12-22 22:26 UTC

- Original offline credit-plan PR [#1241](https://github.com/MaksimBlud/football-ai/pull/1241) was corrected at exact HEAD `b95a4144e9d315fba1269646dd679680a1c80560`. This supersedes its earlier 11-page / 22-credit two-season estimate and the 98-detail / 498-credit one-month example.
- Official [list_games documentation](https://strikerapi.com/docs/list-games) exposes a singular `season` filter, default page size 50, and offset pagination. Official [Serie A coverage](https://strikerapi.com/serie-a) lists 160 completed 2026-27 matches and 380 completed 2025-26 matches; the free tier exposes the latest two seasons. Conservative separate-season pagination is therefore `ceil(160/50)=4` plus `ceil(380/50)=8` = **12 pages / 24 credits**, not `ceil(540/50)=11`.
- With 24 metadata credits, 95 detail calls total 499 credits and fit one 500-credit period; 96 total 504 and require a second. 98/99 detail calls cost 514/519 and require at least two periods. Full-league 300 unique match details plus metadata cost **1,524 credits** over four free periods (95/100/100/5 detail calls; first period 499 credits). Team-filtered pagination is not modeled or claimed; upcoming-fixture discovery is also excluded.
- Planner now accepts per-season catalog counts, sums page ceilings independently, and emits `METADATA_COST_NOT_INCLUDED` when metadata counts are omitted. Added regressions for the two-season page calculation, 95/96 and 98/99 credit boundaries, and catalog-count underflow; removed a duplicate date parser.
- Exact current-head CI on #1241 `b95a4144e9d315fba1269646dd679680a1c80560`: offline planner [#51185969362](https://github.com/MaksimBlud/football-ai/actions/runs/51185969362) **18/18 PASS**; push-only [#51185958600](https://github.com/MaksimBlud/football-ai/actions/runs/51185958600) SUCCESS; six repository PR validations SUCCESS — Product [#51185969303](https://github.com/MaksimBlud/football-ai/actions/runs/51185969303), Eredivisie [#51185969250](https://github.com/MaksimBlud/football-ai/actions/runs/51185969250), Bundesliga [#51185969278](https://github.com/MaksimBlud/football-ai/actions/runs/51185969278), Serie A [#51185969301](https://github.com/MaksimBlud/football-ai/actions/runs/51185969301), Research [#51185969317](https://github.com/MaksimBlud/football-ai/actions/runs/51185969317), Ligue 1 [#51185969404](https://github.com/MaksimBlud/football-ai/actions/runs/51185969404). Candidate JSON and production `.pkl` unchanged.
- #1241 remains Draft, open, mergeable, and unmerged. Source rights and per-fixture completeness remain HOLD; no account, key, API request, download, credit spend, Supabase write, model inference, target-outcome read, or live capture occurred.
- Fresh pre-match-only Supabase aggregate remains 625 Serie A rows, 620 strict pre-match rows / 63 event IDs, 0 strict rows in the last 24 hours, 0 future strict snapshots, latest strict snapshot `2026-10-13T14:48:53.042620Z`. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no merge or main change. Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; prospective target-outcome gate 0/30, Brier/LogLoss not available.

HUMAN-MERGE only. No schedule/other-agent change, provider call, paid request, Supabase write/DDL, production artifact mutation, or protected 2026/27 outcome access.


## 2026-12-22 23:10 UTC — original-forward audit and exact feature-detail credit correction

### Fresh main and actual Original Forward run

- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (last main commit 2026-12-06 11:05:01 UTC). No main update or merge occurred in this run.
- Re-read `.github/workflows/serie-a-v2-forward-preview.yml`, `serie_a_v2_forward_capture.py`, and `serie_a_v2_attest_real_source.py` on main. The scheduled Original Forward run [#51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878), 2026-12-22 15:45:51 UTC, completed SUCCESS on this exact main SHA.
- Actual run output: 10 prior-season CSVs and 3,800 historical rows were source-attested; GitHub artifact SHA-256 verified; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. This is a source-integrity proof only, not a model forecast or quality result.
- Main's Original Forward workflow still uses checkout@v4, setup-python@v5 and upload-artifact@v4; the exact run logged the Node 20 deprecation warning. The separate source-attestation step ran before the preview step, but main's `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` in `main()` (the quote reader is not lazy behind its own source preflight).
- Main's Current-Form Forward implementation is ordered source-first: it discovers and verifies the source archive before invoking the saved-quote reader. Its current main run still has zero eligible quotes/shadows and records `target_outcomes_read=false`; the 160 current-season feature-input rows are not the prospective evaluation gate.

### Source-first correction is in the stacked PR chain, not main

- The integrated source-first implementation is present in [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240), HEAD `8b631afc0bb038ce67ae16a4e391d4f1a53713c7`. Its `capture_forward_with_source_preflight` path verifies source archive SHA and authenticated collector receipt before invoking the lazy Supabase quote reader. Tests include `test_main_uses_source_first_helper_and_keeps_supabase_quote_reader_lazy`, `test_source_first_preflight_without_archive_never_reads_quotes`, and `test_source_first_preflight_bad_digest_never_reads_quotes`.
- Exact #1240 CI: [Frozen V2 Shadow Tests #51170824439](https://github.com/MaksimBlud/football-ai/actions/runs/51170824439) passed 404 V2/source/forward/receipt/runtime tests plus 53 source-rights/provider-preflight tests; [H2H validation #51170824588](https://github.com/MaksimBlud/football-ai/actions/runs/51170824588) passed 8 collector/production-guard tests. This is 2/2 checks on #1240's exact HEAD, not the full root-main validation matrix.
- #1240 is stacked on #1232 -> #1222 -> #1221 -> #1220 -> #1209 -> #1200 -> #1198 and earlier source-integrity parents. It is not a direct-main PR and must not be merged independently of its parent chain. PR #1240 remains Draft and unmerged.
- Root hold [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) is direct to main, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, mergeable/open. Exact CI: 8/8 PR validations SUCCESS and 1/1 push validation SUCCESS. No review approvals exist; HUMAN-MERGE remains required. It default-denies live access and removes job-wide Supabase credentials while preserving existing cron expressions. Do not change schedules.

### StrikerAPI feature-window planner — superseding credit calculation

- Offline planner PR [#1241](https://github.com/MaksimBlud/football-ai/pull/1241) now preserves the exact 30-match deque identities from cheap list-games metadata, but requests detailed `get_game` data only for the union of the last 10 overall and last 5 target-venue matches **within** that 30-match deque. This is the exact detail set needed by the frozen 19 inputs; a venue match older than the 30-window is rejected, and a venue match older than the last 10 but still inside the 30-window is retained.
- The planner now preserves and validates the provider `season` field per row, rejects duplicate canonical `(date, home, away)` identities even if provider IDs differ, and uses the OpenAPI-audited `list_games` maximum `limit=200` (the public docs show default 50). Separate season metadata pages for 160 matches in 2026/27 and 380 in 2025/26 are 1 + 2 = 3 pages / 6 credits.
- Synthetic balanced 20-team / 30-round regression: 300 unique full 30-window match identities, 115 unique required feature-detail IDs, 575 detail credits + 6 metadata credits = 581 total, two 500-credit free periods (98 detail calls / 496 credits, then 17 / 85). This is a synthetic regression fixture, not a measured provider ID union. Full 300-detail archival would cost 1,500 detail credits but is not required merely to calculate the frozen 19 features. With 6 metadata credits, 98 detail calls fit one free period (496 credits); 99 require a second (501 credits).
- Code/test HEAD `1550e5158633304fdf654350422fc63a0a93b366`: offline planner [#51193278711](https://github.com/MaksimBlud/football-ai/actions/runs/51193278711) and PR check [#51193290186](https://github.com/MaksimBlud/football-ai/actions/runs/51193290186) both passed 25/25 tests; six repository PR validations also passed on that exact code HEAD. The later documentation-only commit is `6766cbce345bc425fc2a375c3a0f88fb72d36c1a`; its offline check [#51193801406](https://github.com/MaksimBlud/football-ai/actions/runs/51193801406) and push check [#51193793684](https://github.com/MaksimBlud/football-ai/actions/runs/51193793684) succeeded, while six repository validation workflows were still running when this continuity note was prepared. Do not count the earlier intermediate HEAD `6dc0dcff...` (its offline tests failed; the failures were fixed in `1550e515...`).
- This planner performs no StrikerAPI request, download, API-key use or credit spend. Provider rights and per-fixture completeness remain HOLD; no source capture is authorized by this PR. Its previous 12-page / 24-metadata-credit and 1,524-credit full-detail estimate is superseded for the optimized feature-detail plan; the older figures remain a conservative default-50/full-30-detail scenario only.

### Fresh pre-match-only Supabase aggregate

- Read-only aggregate on `public.odds_snapshots` restricted to `snapshot_time_utc < commence_time_utc`; no odds values, outcomes, settlement fields or post-kickoff rows were selected.
- Serie A: 620 strictly pre-match snapshots across 63 distinct events; latest snapshot `2026-10-13 14:48:53.042620+00`. No newer Serie A pre-match snapshot was present. Across all listed leagues the strict pre-match aggregate is 3,915 snapshots / 327 distinct events; the Serie A subset is the relevant count for this V2 path.

### Frozen-model status and safety

- Original frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features, 20x2 weight matrix, 3,799 training rows, training cutoff 2026-06-30, `active_lambda=0` market baseline, `shadow_lambda=1` research only.
- Prospective evaluation gate remains 0/30. No protected 2026/27 target outcomes were read. No independent Brier/LogLoss result exists; no superiority claim is justified.
- No main change, merge, Supabase write/DDL, paid Odds API request, StrikerAPI request, production `.pkl` change, candidate/weight/feature change, auto-promotion, bet, schedule change or other-agent setting change.

## 2026-12-22 23:22 UTC — StrikerAPI rights/timing update (supersedes prior HOLD wording)

- Current official StrikerAPI Usage Rights documentation explicitly permits storing data, deriving values, research, backtesting and training your own models on every plan, including free. Commercial apps may show derived statistics, forecasts and model outputs. Restrictions remain: no raw dataset/feed/file/API redistribution, no raw/bulk odds export, no competing service, and no presenting data as official league data; the provider grants no league rights. An account must remain open while a product continues serving users. Sources: https://strikerapi.com/docs/usage-rights and https://strikerapi.com/docs/timing-and-rights.
- Current Data Timing documentation says match stats refresh hourly/daily; a finished match is refetched for about 1.5 days and its current record is overwritten. There is no per-record revision history for team statistics. `get_game_revisions` records only final score/status changes, began in December 2026, and does not cover stat corrections. Thus a retrospective pull cannot prove what corners/cards/goals data was available before an old quote. A future authorized capture must preserve exact private response bytes and SHA-256 before the quote, record `game.updated_at` and local capture time, and enforce `updated_at <= capture_time < quote_time`.
- Official endpoint costs: `list_games` 2 credits/call, `get_game` 5 credits/call; free plan includes latest two seasons and 500 credits/month. The public `list_games` page documents default limit 50; the official OpenAPI schema sets maximum `limit=200`. Sources: https://strikerapi.com/docs/list-games, https://strikerapi.com/docs/get-game, https://mcp.strikerapi.com/openapi.json.
- `get_game` supplies match-level `team_stats` including goals, corners, yellow and red cards, but also returns an odds array. A V2 adapter must discard that array and never use StrikerAPI odds as the MARKET_ANCHOR market baseline. `get_team_stats` is season-level averages across league and cup matches, not a match-level replacement. Sources: https://strikerapi.com/docs/get-game and https://strikerapi.com/docs/get-team-stats.
- Provider permission for private V2 research/model training is no longer the main StrikerAPI blocker. Capture remains HOLD until the user separately authorizes an account/key and per-fixture completeness/source-before-quote validation. No StrikerAPI request, download, API-key use or credit spend occurred.
- The exact 30-window planner is PR #1241, not the older planner embedded in #1149. Code/test HEAD `1550e5158633304fdf654350422fc63a0a93b366` passed 25/25 offline tests and six repository validations. Documentation HEAD `6766cbce345bc425fc2a375c3a0f88fb72d36c1a` passed the offline/push checks and six repository validations. Latest rights/timing documentation HEAD `70e821bde51439d8d46897fa8c5fccaf799b9c07` has both offline checks SUCCESS; four repository validations were still in progress at the time of this note. Do not count those four as passed until exact-head completion.
- `get_game_revisions` does not repair the missing stat revision history. The 581-credit estimate remains a synthetic feature-detail plan (115 unique detail IDs + 6 metadata credits across two free periods), not an observed provider fixture union. No API request has been made.

### Current continuity-doc PR validation

- This PROJECT_CONTINUITY branch HEAD `1aa470fa1d5ebf2e4de587c894d6a76755149e65` passed 7/7 repository PR validation workflows. One path-filtered La Liga prospective workflow also ran successfully; its artifacts/outcomes were not opened or used for Serie A V2 evidence. The latest addendum commit is not yet validated; wait for its exact-head checks.

## 2026-12-22 23:30 UTC — offline StrikerAPI prequote validator

- New direct-main Draft PR [#1242](https://github.com/MaksimBlud/football-ai/pull/1242), HEAD `ce46c9306d2074c3ae7fff2e4fa268f5921684f2`, adds a pure offline validator for one prior completed StrikerAPI `get_game` response. It has no API client, credentials, network calls, Supabase access, file writes, capture job, schedule or cron.
- Exact-head dedicated workflow [#51195537253](https://github.com/MaksimBlud/football-ai/actions/runs/51195537253) passed **32/32** standard-library unit tests on Python 3.12, verified the checked-out SHA, compiled the module/tests, and confirmed no production `.pkl` diff. The exact-head repository validations also passed 6/6: Product [#51195537106](https://github.com/MaksimBlud/football-ai/actions/runs/51195537106), Serie A [#51195537127](https://github.com/MaksimBlud/football-ai/actions/runs/51195537127), Ligue 1 [#51195537110](https://github.com/MaksimBlud/football-ai/actions/runs/51195537110), Bundesliga [#51195537116](https://github.com/MaksimBlud/football-ai/actions/runs/51195537116), Eredivisie [#51195537160](https://github.com/MaksimBlud/football-ai/actions/runs/51195537160), Research [#51195537188](https://github.com/MaksimBlud/football-ai/actions/runs/51195537188): **7/7 total PR checks SUCCESS**.
- The validator computes SHA-256 over exact raw response bytes before parsing, requires `game.updated_at <= captured_at_utc < quote_time_utc`, rejects same-day/future matches, requires `starts_at < quote`, `status=final`, and exact game ID/season/date/stage/competition/home/away identity against the identity-only `list_games` metadata. It requires exactly two team-stat rows with correct team IDs/home flags and goals/corners/yellow/red keys. Nulls remain null, negative/fractional values fail, and points are derived from the two historical team-stat goal counts rather than the provider result/score fields.
- The sanitized output omits odds, players, key events, result, home/away score, attendance, venue and city. The raw SHA covers the complete private response including excluded fields, so raw artifacts must remain private and must not be attached to a public PR. StrikerAPI odds are never used as the MARKET_ANCHOR market baseline.
- This is validation code only. It does not authorize or perform a StrikerAPI request. Provider terms allow private storage/research/training on the free plan, but no raw redistribution, raw/bulk odds export, competing service or official-league claims; the account must remain open while a product serves users. The provider has no per-record revision history for team stats; `get_game_revisions` covers only score/status changes. Capture remains HOLD until the user separately authorizes an account/key and per-fixture completeness/source-before-quote validation.
- The dedicated workflow initially failed on earlier intermediate commits because of a malformed checkout pin and workflow syntax; both were corrected. The final exact HEAD `ce46c930...` uses a verified immutable Node 24 checkout v5.0.0 pin and setup-python v6.1.0 pin. The earlier failed runs are not counted as current validation.
- No protected target outcomes, model weights, feature contract, production artifacts, Supabase rows, main branch or schedule were changed.

## 2026-12-23 00:01 UTC — exact frozen-input validation and provider-contract recheck

### Fresh main and existing V2 runtime

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; it was not changed by this iteration.
- Re-read the current `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014`. Its `main()` still calls `fetch_saved_upcoming_serie_a_quotes` at line 278 before `discover_archives` at line 279. Main still violates source-before-quote order; the repair is in the stacked, unmerged #1240 chain.
- Original Forward [run #51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878) completed SUCCESS on exact main but logged `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, paid calls 0 and Supabase writes 0. It is not a forecast or quality result.
- Current-Form Forward [run #51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269) completed SUCCESS on exact main with 160 feature-input identities but `quotes_seen=0`; it produced no V2 quote preview or forecast. No target outcomes were read or scored.
- The current main Current-Form Source Capture [run #51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925) created artifact [#17549401069](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925/artifacts/17549401069), 445,433 bytes. The artifact was not downloaded or opened. Static main source blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` reads the full raw CSV with `pd.read_csv(BytesIO(raw))` before date filtering and writes the unfiltered response bytes with `current_path.write_bytes(raw)`. Since the repository is public, treat this still-unexpired artifact as potentially public raw source data. No deletion, retention change or repository-visibility change was performed.

### StrikerAPI planner — exact current PR #1241

- Direct-main Draft PR [#1241](https://github.com/MaksimBlud/football-ai/pull/1241), exact HEAD `c4e77434b6585cb420b9fff3675fd8e96d2c683b`, remains open, mergeable and unmerged.
- Exact-head offline workflow [#51203198743](https://github.com/MaksimBlud/football-ai/actions/runs/51203198743) passed **32/32 tests** and verified the four frozen source Git blobs: feature builder `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, as-of manifest `06393c494e454149e679b2a0826c194de94ed3f5`, Serie A runtime config `305472ca129459bda69a55a1c1c9501b3aea7b51`, league runtime config `2bf99d6f80552021affff3a16c74019e3e78f633`. Exact push workflow [#51203188758](https://github.com/MaksimBlud/football-ai/actions/runs/51203188758) also passed. All six repository PR validations on this exact HEAD passed: Serie A [#51203198862](https://github.com/MaksimBlud/football-ai/actions/runs/51203198862), Ligue 1 [#51203198877](https://github.com/MaksimBlud/football-ai/actions/runs/51203198877), Product [#51203198858](https://github.com/MaksimBlud/football-ai/actions/runs/51203198858), Bundesliga [#51203198907](https://github.com/MaksimBlud/football-ai/actions/runs/51203198907), Research [#51203198978](https://github.com/MaksimBlud/football-ai/actions/runs/51203198978), Eredivisie [#51203198889](https://github.com/MaksimBlud/football-ai/actions/runs/51203198889): **8/8 exact-head PR/push checks SUCCESS**.
- Planner output is schema version 2. `get_game_match_count` is the billable detail-row count; `get_game_calls` is actual HTTP requests. It uses one match per request and emits `get_game_batching_status=HOLD_DOCS_OPENAPI_CONFLICT`.
- Important provider-contract discrepancy: the prose [get_game page](https://strikerapi.com/docs/get-game) says `game_ids` can contain up to 10 matches, but the current [OpenAPI request schema](https://mcp.strikerapi.com/openapi.json) for `/v1/get_game` requires `game_id`, does not define `game_ids`, and sets `additionalProperties=false`. No live request is authorized to resolve this. The earlier 12-request estimate is withdrawn; the conservative executable plan is 115 single-match requests for the synthetic 115-detail fixture. Credit arithmetic remains 581 total (98 detail matches + 6 metadata credits = 496 in period one; 17 detail matches = 85 in period two). This is a synthetic regression fixture, not an observed provider match-ID union.
- The [get_season_file page](https://strikerapi.com/docs/get-season-file) offers a free quote but states the actual file is available on paid plans only; it is not a free bulk-data workaround.
- The planner makes no provider request, key use, download or credit spend.

### StrikerAPI prequote validator — exact current PR #1242

- Direct-main Draft PR [#1242](https://github.com/MaksimBlud/football-ai/pull/1242), exact HEAD `2391e0e90a73900bb372295180b8faafc14ed1ee`, remains open, mergeable and unmerged.
- Exact-head dedicated PR workflow [#51203450148](https://github.com/MaksimBlud/football-ai/actions/runs/51203450148) passed **38/38 tests**; exact push workflow [#51203443856](https://github.com/MaksimBlud/football-ai/actions/runs/51203443856) passed. All six repository PR validations also passed: Research [#51203450105](https://github.com/MaksimBlud/football-ai/actions/runs/51203450105), Ligue 1 [#51203450116](https://github.com/MaksimBlud/football-ai/actions/runs/51203450116), Product [#51203450435](https://github.com/MaksimBlud/football-ai/actions/runs/51203450435), Serie A [#51203450094](https://github.com/MaksimBlud/football-ai/actions/runs/51203450094), Bundesliga [#51203450092](https://github.com/MaksimBlud/football-ai/actions/runs/51203450092), Eredivisie [#51203450165](https://github.com/MaksimBlud/football-ai/actions/runs/51203450165): **8/8 exact-head PR/push checks SUCCESS**.
- Re-audit of the frozen `ALL_FOOTBALL` 19-feature source shows the required historical inputs are `FTHG`, `FTAG`, `FTR`, `HC`, `AC`, `HY`, `AY`, `HR`, `AR`. The source validator now rejects null/missing required goals/corners/yellow/red counts, checks `game.home.score` and `game.away.score` against `team_stats.goals`, checks `game.result` against the same H/D/A outcome, and derives points only after these consistency checks. Result/scores are omitted from the sanitized output; odds, players and key events remain excluded. No original feature, weight, scaler, imputer or candidate artifact was changed.
- Provider field-level semantics for `yellow_cards` and `red_cards` are still not sufficiently documented to prove equivalence with Football-Data `HY/AY` and `HR/AR`. Structural validation is not cross-provider statistical equivalence.
- The validator's private raw-response requirement is not satisfied. This repository is public, and GitHub documents that anyone with repository read access can retrieve Actions artifacts ([REST artifacts](https://docs.github.com/en/rest/actions/artifacts), [artifact download](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts)). The #1242 offline workflow now has a regression guard against artifact upload/download and provider credentials. Do not store raw StrikerAPI responses in Actions artifacts, public commits, PR attachments or releases. No private storage target has been provisioned; Supabase writes remain prohibited. Capture remains HOLD.

### Provider timing/revision and free-plan caveats

- Current [Data Timing and Rights](https://strikerapi.com/docs/timing-and-rights) prose says changes to player/team counting stats after a match ends are recorded for supported leagues. The current [get_game_revisions endpoint page](https://strikerapi.com/docs/get-game-revisions) documents final score/status revisions. Until the provider clarifies the difference and field-level revision coverage, do not rely on this endpoint as a complete team-stat correction history; a future authorized collector must preserve point-in-time bytes/SHA before the quote.
- Provider documentation permits private research/model training on the free plan, but no league rights are granted and raw/bulk data redistribution remains prohibited. No account/key/API call/download was made.

### Pre-match-only Supabase and model state

- Fresh SELECT-only query on `public.odds_snapshots`, filtered strictly by `snapshot_time_utc < commence_time_utc`, returned **620** Serie A pre-match rows across **63** event IDs; latest snapshot `2026-10-13 14:48:53.042620+00`; zero rows created in the last 24 hours and zero future pre-match rows. No odds values, scores, results or settlement columns were selected.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features, 20×2 weights, 3,799 training rows, cutoff 2026-06-30, `active_lambda=0`, `shadow_lambda=1`. Stability gate remains FAILED; prospective target-outcome gate remains **0/30**; independent Brier/LogLoss remain unavailable. No superiority claim.
- Root safety PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains direct-main, open, non-Draft and mergeable at HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; exact CI remains 8/8 PR validations + 1/1 push SUCCESS, with no review submissions. It default-denies live access and removes job-wide Supabase credentials while preserving schedules. HUMAN-MERGE only.
- #1240 remains Draft and stacked on #1232 and earlier source-integrity parents; it is not a direct-main PR and must not be merged independently. #1237 remains stacked on its runtime parent chain.

No main update, merge, Supabase write/DDL, paid API request, StrikerAPI request, credit spend, production `.pkl` change, frozen feature/weight change, protected 2026/27 outcome read, schedule change or other-agent configuration change occurred in this iteration.


## 2026-12-23 00:04 UTC — correction: get_game batching is confirmed by OpenAPI

A previous addendum above incorrectly stated that the OpenAPI schema did not define `game_ids`. That was a misread and is explicitly withdrawn. A fresh direct read of the current [OpenAPI document](https://mcp.strikerapi.com/openapi.json), `/v1/get_game`, confirms:

- request property `game_ids`: array, `minItems=1`, `maxItems=10`;
- `game_id` is the alternative single-match property;
- response data exposes `games[]`, `game_count`, `not_found` and `count`;
- the prose [get_game page](https://strikerapi.com/docs/get-game) says each match is charged at the single-match price (5 credits per match held).

The corrected offline planner is [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241), exact HEAD `f07f2721a0aad5ef370bf4bc0038a5a62db9e2ab`. Exact offline run [#51203988329](https://github.com/MaksimBlud/football-ai/actions/runs/51203988329) passed 32/32 tests and checked the four frozen source Git blobs. Exact push [#51203982309](https://github.com/MaksimBlud/football-ai/actions/runs/51203982309) passed. All six repository PR validations also passed: Serie A [#51203988332](https://github.com/MaksimBlud/football-ai/actions/runs/51203988332), Ligue 1 [#51203988492](https://github.com/MaksimBlud/football-ai/actions/runs/51203988492), Product [#51203988348](https://github.com/MaksimBlud/football-ai/actions/runs/51203988348), Bundesliga [#51203988398](https://github.com/MaksimBlud/football-ai/actions/runs/51203988398), Research [#51203988422](https://github.com/MaksimBlud/football-ai/actions/runs/51203988422), Eredivisie [#51203988385](https://github.com/MaksimBlud/football-ai/actions/runs/51203988385): **8/8 exact-head checks SUCCESS**.

The schema-v2 planner now uses up to 10 IDs per HTTP request. For the synthetic 115-detail fixture this is 12 HTTP requests (10 + 2), with the same 581 credits across two free periods (98 details + 6 metadata credits = 496; 17 details = 85). Batching reduces request count, not per-match credits. The fixture is synthetic; it is not an observed API match-ID union.

The current [Serie A coverage page](https://strikerapi.com/serie-a), updated 22 December 2026, reports 160 matches for 2026-27 and 380 for 2025-26; those are the latest two seasons on the free plan. It reports box scores from 2007-08 and cards in match events from 2011-12. The public coverage counts are useful context, but they do not replace the required actual `list_games` catalog response and `summary.games` verification. [The list_games OpenAPI contract](https://mcp.strikerapi.com/openapi.json) confirms `limit` maximum 200 and 2 credits per page; 540 catalog rows would therefore project to three metadata pages / 6 credits, if the actual catalog matches those counts.

**Capture remains HOLD:** the OpenAPI response has a grouped `games[]` array but types each item generically. PR #1242 still validates a single-match response. Before any batch request can be used, a batch validator must prove that every requested game ID is present exactly once, no unexpected or duplicate IDs exist, `not_found` is empty, every per-game object passes the existing score/result/stat completeness checks, and the full raw batch SHA is bound to the private source receipt. No provider request or credit spend occurred.

The exact current prequote validator is [PR #1242](https://github.com/MaksimBlud/football-ai/pull/1242), HEAD `2391e0e90a73900bb372295180b8faafc14ed1ee`: 38 tests and 8/8 exact-head PR/push checks SUCCESS. It rejects null required feature stats and inconsistent scores/results, but it does not yet validate the grouped response envelope.

The separate privacy gate remains unchanged: this repository is public, GitHub Actions artifacts are readable by anyone with repository read access, and no private immutable storage target is provisioned. Do not upload raw StrikerAPI responses to Actions artifacts. Supabase writes remain prohibited. The main source-first repair #1240 is still stacked and unmerged; the root hold #1119 remains manual-merge only.
## 2026-12-23 01:05 UTC — grouped prequote batch validator and current runtime audit

### PR #1242 — exact-head grouped batch validation

PR #1242 remains Draft and direct-main against 84c9f61e0750e73d052a600b201c04a912edb5ae. Current branch: research/v2-strikerapi-prequote-validator-20261222-run11. Exact HEAD: ebf06e37f5b77e7ea5d2e0e27aa5c2904883fe3f.

The offline validator now supports the documented grouped get_game envelope. It requires 1–10 unique request IDs, explicit request_league="seriea", exact requested/expected/returned identity sets, no duplicates or unexpected IDs, no non-empty not_found, and a matching game_count when present. Every item is revalidated by the existing single-match validator with its own quote and target-kickoff timestamps. The exact raw batch transport SHA is attached to each item receipt; a separately labelled canonical JSON item digest is not misrepresented as a raw transport SHA. Actual response order is preserved in the batch receipt.

Exact dedicated workflow:
- push run #51214315200 — SUCCESS;
- PR run #51214320078 — SUCCESS;
- 60/60 offline tests PASS on exact HEAD ebf06e37f5b77e7ea5d2e0e27aa5c2904883fe3f.

All six repository PR validations also passed on that same HEAD: Serie A #51214320158, Research #51214319934, Product #51214319916, Ligue 1 #51214320034, Eredivisie #51214319985, Bundesliga #51214319970. Total exact-head validation: 7/7 PR runs plus 1/1 push run SUCCESS.

Tests use synthetic grouped fixtures only. No real batch response has been obtained; no StrikerAPI request, key use, download or credit spend occurred. The OpenAPI response types each games[] item generically, so the implementation assumes the documented single-match shape inside each item and fails closed if it differs. Private immutable storage is still not provisioned; raw provider capture remains HOLD.

### Provider documentation corrections and unresolved card semantics

The current get_game prose and OpenAPI confirm game_ids supports 1–10 IDs, response data includes games[], game_count and not_found, and each held match remains 5 credits. Batching reduces HTTP request count, not per-match credits.

A fresh read of the current get_game and get_events pages shows that get_game exposes team_stats yellow_cards/red_cards, but the published schema does not define whether second-yellow dismissals are counted as one yellow plus one red or otherwise. The get_events response enumerates generic event type/team/player/text fields but no typed card-kind field; it costs 10 credits per match. Therefore the StrikerAPI card fields are not yet proven equivalent to Football-Data HY/AY and HR/AR. Do not infer this equivalence or replace missing card values with zero. No get_events calls were made.

The revision-history documentation is also not fully aligned: Data Timing and Rights says post-match player/team counting-stat changes are recorded; the endpoint page still describes final score/status changes; the current OpenAPI response contains stat_changes[] with scope player/team, but the request selectors do not clearly explain how team-scope changes are retrieved. Until clarified, this is supplementary evidence only, not a substitute for raw point-in-time capture. References: https://strikerapi.com/docs/get-game, https://strikerapi.com/docs/get-events, https://strikerapi.com/docs/timing-and-rights, https://strikerapi.com/docs/get-game-revisions, https://mcp.strikerapi.com/openapi.json.

### Fresh main runtime evidence and public-artifact exposure

Fresh main remains 84c9f61e0750e73d052a600b201c04a912edb5ae. Main source code still calls fetch_saved_upcoming_serie_a_quotes at line 278 before discover_archives at line 279. The source-before-quote fix remains in stacked Draft PR #1240, not integrated.

Original Forward run #51099989878 completed successfully on 22 December:
- 71 regression tests passed;
- 3,800 historical results and 10 pre-prospective source files verified;
- source archive SHA verified;
- quotes seen 0, future quotes checked 0, V2 diagnostic previews 0, forecasts 0;
- paid provider calls 0 and Supabase writes 0.
The 1,456-byte run artifact contains the forward source-check report/manifest; it was not opened for target outcomes.

Current-Form Source Capture run #51063630925 reported 160 current-season feature-input identities and 11 source files, with target outcomes not scored. It uploaded public-repository Actions artifact #17549401069, size 445,433 bytes. The main workflow reads raw CSV bytes before filtering and uploads the source directory; the artifact may contain protected 2026/27 result fields. It was not downloaded or opened. Treat this as a public-artifact exposure risk until retention expires or an authorized owner handles it. Do not inspect its contents in this task.

Current-Form Forward run #51101612269 verified its source parent and SHA, but recorded quotes seen 0, shadow previews 0, target_outcome_evaluation_gate_open=false, target_outcomes_read=false, and target_outcomes_scored=false. The 160 feature-input identities are not 30 permitted prospective scored outcomes and do not open the protected outcome gate.

Root safety PR #1119 remains open, non-Draft, direct-main and mergeable at HEAD 2ad94f559a4e43a65379d9857d7c625e6908bf6f; exact checks are 8/8 PR runs plus 1/1 push SUCCESS, with zero review submissions. Its default-deny gate prevents future live source/quote access and artifact publication unless explicitly enabled, while preserving the existing schedules. HUMAN-MERGE only. The already-published artifact is not deleted or modified by this task.

### Fresh pre-match-only Supabase check

A read-only aggregate on public.odds_snapshots used only rows where snapshot_time_utc < commence_time_utc; no price, result, score or settlement fields were selected. It returned 620 Serie A pre-match rows across 63 event IDs, latest snapshot 2026-10-13 14:48:53.042620+00; zero future-event pre-match rows and zero new rows in the last 24 hours. No new usable quote is available for V2.

### Frozen model and safety

Original candidate remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6: 19 features, 20×2 weights, 3,799 training rows, cutoff 2026-06-30, active_lambda=0, shadow_lambda=1. Stability gate remains FAILED, prospective target-outcome gate 0/30, independent Brier/LogLoss unavailable. No superiority claim.

No main update, merge, Supabase write/DDL, paid API request, StrikerAPI request, credit spend, production .pkl change, frozen feature/weight change, protected 2026/27 outcome read, schedule change or other-agent configuration change occurred.
## 2026-12-23 01:10 UTC — superseding exact-head correction for PR #1242

The earlier 01:05 entry recorded PR #1242 HEAD ebf06e37f5b77e7ea5d2e0e27aa5c2904883fe3f. It was subsequently extended with an explicit feature-compatibility hold and the current exact HEAD is now 46c382f2232e930bd6aec40725828dd186b86443 (base main 84c9f61e0750e73d052a600b201c04a912edb5ae).

Every single-match receipt now sets eligible_for_frozen_19_feature_builder=false with status BLOCKED_UNVERIFIED_CARD_SEMANTICS and names the four original card-derived features diff_yellow_5, diff_yellow_10, diff_red_5 and diff_red_10. The batch receipt aggregates this hold. Structural completeness and source-before-quote validation must not be mistaken for proven HY/AY/HR/AR feature parity.

Exact-head CI on 46c382f2232e930bd6aec40725828dd186b86443:
- dedicated push [#51215286981](https://github.com/MaksimBlud/football-ai/actions/runs/51215286981) SUCCESS;
- dedicated PR [#51215298089](https://github.com/MaksimBlud/football-ai/actions/runs/51215298089) SUCCESS, 60/60 offline tests, Python 3.12 compile, exact checkout SHA and production-artifact guard;
- six repository PR validations SUCCESS: Research #51215298039, Product #51215298008, Ligue 1 #51215297998, Eredivisie #51215298054, Serie A #51215298060 and Bundesliga #51215298031.

Total: 7/7 PR runs plus 1/1 push run SUCCESS. PR #1242 remains Draft, direct-main, unmerged and HUMAN-MERGE only. No StrikerAPI request, API key use, download or credit spend occurred; private immutable storage remains unavailable.
## 2026-12-23 01:15 UTC — exact request-body provenance correction for PR #1242

The 01:10 entry recorded PR #1242 HEAD 46c382f2232e930bd6aec40725828dd186b86443 and 60 offline tests. The validator was extended again and the current exact HEAD is 67f68d1b23e9020493c0f7325edb3ecc39aa0049, still based directly on main 84c9f61e0750e73d052a600b201c04a912edb5ae.

A new offline exchange wrapper validates the exact POST /v1/get_game request body bytes and SHA, requires exactly game_ids plus league=seriea, rejects extra fields/secrets and non-string/duplicate/over-limit IDs, validates POST and the exact endpoint path, and records request_started_at_utc and response_received_at_utc. The response-received timestamp is used as captured_at_utc. Request-body SHA and response-body SHA are attached to the batch and per-match receipts. Method, path and timestamps remain caller-supplied and still require binding to the actual HTTP client and private immutable artifact in a future runtime.

The same receipts remain explicitly ineligible for the frozen 19-feature builder until the second-yellow convention is verified. Four card-derived V2 features remain blocked; no original feature or weight changed.

The first 924c169 attempt failed Python compilation due to a test-method indentation error. That defect was corrected on the next commit; exact HEAD 67f68d1 passes:
- push [#51216096349](https://github.com/MaksimBlud/football-ai/actions/runs/51216096349) SUCCESS;
- dedicated PR [#51216104720](https://github.com/MaksimBlud/football-ai/actions/runs/51216104720) SUCCESS, 70/70 offline tests;
- all six repository PR validations SUCCESS: Research #51216104485, Product #51216104601, Ligue 1 #51216104741, Eredivisie #51216104683, Serie A #51216104739 and Bundesliga #51216104488.

Total exact-head validation: 7/7 PR runs plus 1/1 push run SUCCESS. PR #1242 remains Draft, direct-main and HUMAN-MERGE only. No API request, key use, credit spend, private storage write or real batch capture occurred.



## 2026-12-23 03:20 UTC — source identity, free-tier and exact-head audit

### Fresh main and original forward ordering

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Its latest commit only reverts an accidental V2 test-file addition; no model candidate, feature builder, weights or production artifact changed.

Re-read `serie_a_v2_forward_capture.py` on main. The main call order is still unsafe: `fetch_saved_upcoming_serie_a_quotes` at line 278 precedes `discover_archives` at line 279. The stacked #1240 version reverses this: source archive discovery/verification at line 1327 precedes quote fetch at line 1352. #1240 HEAD `8b631afc0bb038ce67ae16a4e391d4f1a53713c7` has 2/2 exact-head checks SUCCESS, but is Draft and stacked on #1232; #1232 is stacked on #1222. Do not merge #1240 alone.

The #1222 stack already contains the current-form identity-set work that a later draft duplicated: the Supabase gate selects only fixture date/home/away metadata, the source capture hashes the canonical fixture set, and the forward verifier rejects equal-count/different-identity or inconsistent archive receipts. It also contains bounded streaming, response-size and Content-Length checks, identity Content-Encoding, redirect rejection, and the default-deny/manual collector chain. Exact #1222 HEAD `521a2ee14100f4272a78adb9f5eae4f9f65a8012` passed its frozen V2 workflow (365 + 53 tests); #1221, #1218 and #1208 are parent dependencies. #1232 and #1240 each have 2/2 exact-head checks SUCCESS. This remains a stacked, non-main chain for HUMAN-MERGE in dependency order.

Draft PR #1243 was closed without merge after discovering the duplicate identity-set implementation in the #1222 stack. Its branch was based on stale main and omitted the newer bounded-streaming chain. No main changes or merge occurred.

### Real runtime and pre-match Supabase

Original Forward run #51099989878 verified the historical source archive SHA but saw 0 saved quotes, 0 future quotes, 0 V2 previews and 0 forecasts. Current-Form Forward #51101612269 verified its source parent and SHA, reported 160 current-season feature-input rows, 0 quotes, 0 shadow previews, and `target_outcomes_read=false` / `target_outcomes_scored=false`. Source Capture #51063630925 reported 160 completed prior-day current-season rows and 11 source files. Its public Actions artifact #17549401069 remains unopened and is a public-artifact exposure risk; #1119 is the default-deny protection, but it does not delete the already-published artifact.

A separate identity-only gate query selected no score/result/settlement fields. It returned 163 unique completed fixture identities; the latest source capture reported 160. Main does not bind the exact membership sets, so counts alone cannot prove parity. The #1222 stack addresses this with exact identity-set equality. The feature-input gate is above its 30-event threshold; this is not the prospective evaluation gate.

The fresh Supabase odds check remains strictly pre-match (`snapshot_time_utc < commence_time_utc`) and selected no prices or outcomes: 620 Serie A snapshots across 63 events, latest 2026-10-13 14:48:53 UTC, zero new rows in the last 24 hours and zero future-event snapshots. No new usable market quote is available.

### StrikerAPI public evidence update — 2026-12-23

The official Serie A page now explicitly says Free-plan history covers the latest season and the one before it. It lists 2026/27 at 160 matches / 14,775 events and 2025/26 at 380 / 29,262; free entitlement for these two Serie A seasons is now confirmed. The free allowance is 500 credits/month with no card. The Usage Rights page explicitly permits storing data, deriving values, internal research, backtesting and training own models on every plan. Raw data dataset/feed/API redistribution and raw/bulk odds export are prohibited; no league marks or official affiliation are granted.

The source remains HOLD for feature use. `get_game` documents goals, corners and yellow_cards, but red_cards appears only in the example and is not enumerated in the formal response fields. `get_events` exposes a generic string type without a documented card enum; second-yellow semantics remain unverified. `get_game_revisions` covers final score/status only, not corners, cards, team stats or event arrays. The four frozen card features therefore remain blocked, and no missing values may be zero-filled. Per-fixture completeness, null rates, provider point-in-time proof and private immutable raw storage remain unproven.

PR #1149 was updated to exact HEAD `51a8dbf2f39aacc462f05738b99c7d6950c7379b`: 12/12 offline tests PASS and V2 Source Candidate Audit SUCCESS. It remains Draft and stacked on #1148. PR #1241 remains an offline synthetic planner (115 detail matches / 581 credits across two free periods; seven-fixture example 468 credits); #1241 exact HEAD `f07f2721a0aad5ef370bf4bc0038a5a62db9e2ab` has 32/32 tests and 7/7 checks SUCCESS. No StrikerAPI account, key, API call, download or credit spend occurred.

### Candidate integrity and exact PR state

Original `MARKET_ANCHOR_1X2_V2` remains unchanged: candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, 3,799 training rows, cutoff 2026-06-30, `active_lambda=0`, `shadow_lambda=1`. Stability gate remains FAILED. Prospective target-outcome evaluation remains 0/30; no independent Brier/LogLoss result exists.

Direct-main, non-Draft manual-review candidates:
- #1119 default-deny root hold: 8/8 PR validations plus 1/1 push SUCCESS; no review submissions.
- #1214 frozen-candidate integrity regression: exact HEAD `bdb7ee0739cbce5e5ba7ad37395b59e0da6fd4dd`, 11 tests and 7/7 PR validations SUCCESS; no target outcomes read.
- #1225 this continuity refresh: exact prior HEAD `6d3376791c44e79da305bb1989d8f6c18f4a1a2b`, 7/7 checks SUCCESS before this addendum.

Draft direct-main PRs:
- #1241 credit planner: 32 tests, 7/7 checks SUCCESS.
- #1242 prequote receipt validator: exact HEAD `6999ec5cdcc2b976e5fc4021244e2b572657bc25`, 71 tests, 7/7 checks SUCCESS. It remains offline-only; actual HTTP-client binding and private immutable storage are not implemented.

No main update, merge, Supabase write/DDL, paid The Odds API request, StrikerAPI request or credit spend, production `.pkl` change, original feature/weight change, target-outcome read, bet, promotion, schedule change or other-agent configuration change occurred. No protected La Liga prospective logs, artifacts or outcomes were opened.


## 2026-12-23 03:57 UTC — exact-head CI and provider correction-log reconciliation

**Fresh-main and frozen-candidate verification.** Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; this continuity branch is not merged. The main candidate file `research/models/market_anchor_v2_serie_a_frozen_candidate.json` was re-read (Git blob `ac1303f6b096664983fbf52443bd0a381b23ba21`). Its declared original artifact SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, 3,799 rows through 2026-06-30, exact 19-feature order and 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate FAILED, research-only and no automatic promotion. The frozen feature-builder Git blob remains `401b3a0893371bfa4a488ec92a4a54af2678c8f7`; the as-of manifest blob remains `06393c494e454149e679b2a0826c194de94ed3f5`.

**Exact PR heads supersede older intermediate hashes above.**
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119): direct to main, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, 8/8 exact-head PR workflows SUCCESS. It remains open and unmerged; HUMAN-MERGE only. Its default-deny gate leaves schedules intact but blocks live source/quote access by default.
- [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241): direct to main, current HEAD `f07f2721a0aad5ef370bf4bc0038a5a62db9e2ab`, 32 offline planner tests and 7/7 exact-head PR workflows SUCCESS. Draft; no provider request or credit spend.
- [PR #1242](https://github.com/MaksimBlud/football-ai/pull/1242): direct to main, current HEAD `039554fc89b6901b7f91f4889df3592375b164ff`, 71 dedicated offline tests and 8/8 exact-head checks SUCCESS (push + PR dedicated checks and repository validations). Draft; no API request, private artifact, inference or production change.
- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240) remains stacked on #1232 at HEAD `8b631afc0bb038ce67ae16a4e391d4f1a53713c7`; its 2 returned exact-head PR checks are SUCCESS. Do not merge it independently of its parent chain.

**StrikerAPI correction-log documentation reconciliation in #1242.** The current Data Timing and Rights page says the current record is overwritten without retaining prior full versions/revision IDs, but also says post-match player/team counting-stat changes are recorded. The public `get_game_revisions` page currently documents only final-score/status revisions, while `get_changes_since` exposes a generic `correction` event without a field-level response schema. These pages do not establish that a correction can be joined to the exact home/away `yellow_cards`, `red_cards`, `corners` or `goals` fields used by V2. The #1242 documentation now records this ambiguity instead of asserting that no counting-stat correction log exists. `game.updated_at` is only an ordering sanity check, not per-field history proof. The four original card features remain blocked as `BLOCKED_UNVERIFIED_CARD_SEMANTICS`; no null/zero substitution or feature-contract change is allowed. No StrikerAPI calls or credits were used.

**Latest actual main-branch V2 runtime checks.**
- Current-Form Source Capture [run 51063630925](https://github.com/MaksimBlud/football-ai/actions/runs/51063630925): SUCCESS, 19 tests, 160 prior-day 2026/27 feature-input fixture identities, 10 old-season CSVs plus one current-season CSV, candidate SHA matched, 0 paid calls and 0 Supabase writes. Artifact #17549401069 metadata: 445,433 bytes, SHA-256 `0de790b61f8668e32d38ccad8fa14558b59daa69a58d769f0da4150152d06221`, expires 2027-03-22. The ZIP was not downloaded or opened.
- Original Forward-Only [run 51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878): SUCCESS, 71 tests, 3,800 historical results and 10 verified pre-prospective source files; `quotes_seen=0`, `future_quotes_checked=0`, forecasts 0, shadow previews 0, paid calls 0, Supabase writes 0.
- Current-Form Forward-Only [run 51101612269](https://github.com/MaksimBlud/football-ai/actions/runs/51101612269): SUCCESS, 53 tests, `quotes_seen=0`, current-form shadow previews 0, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0, writes 0.

**Public artifact exposure remains a live security blocker.** The repository is public. GitHub's artifact REST documentation says anyone with repository read access can retrieve/list artifacts, and the artifact metadata above confirms the raw current-form source archive still exists. Do not download, inspect, re-upload or attach raw source bytes to public PRs. #1119 is the default-deny mitigation for future runs but does not delete the already-existing artifact. No deletion was attempted.

**Fresh Supabase read-only pre-match aggregate (2026-12-23 03:52 UTC).** Query touched only `public.odds_snapshots` timestamps, league/event identity and aggregates; no prices, score/result, settlement or target-outcome columns were selected: 3,915 strict pre-match rows across 327 event IDs; 3,915 rows with valid `snapshot_time_utc <= created_at < commence_time_utc`; 0 persistence-order violations; 0 new strict rows in the prior 24 hours; 0 upcoming strict rows/events; latest strict Serie A snapshot `2026-10-13 14:48:53.042620 UTC`. No Supabase write/DDL.

No main update, merge, production `.pkl` change, candidate/feature/weight/lambda change, schedule/agent-setting change, paid API call, betting, publication, promotion or protected target-outcome read occurred in this run. HUMAN-MERGE remains mandatory.


## 2026-12-23 13:50 UTC — fresh source, quote and provider audit

**Main and frozen candidate remain unchanged.** Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. The original `MARKET_ANCHOR_1X2_V2` candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate FAILED, prospective outcome gate CLOSED (0/30). No candidate, feature, weight, scaler, median, lambda, production `.pkl`, main, Supabase write/DDL or schedule change occurred.

### New main runtime evidence (2026-12-23)

- [Current-Form Source Capture #51335358765](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765), created 12:44:32 UTC, SUCCESS. Exact log: **19 tests passed**; 160 completed primary event identities and 160 prior-day current-season rows; 10 historical CSVs; 11 source files total; frozen candidate SHA matched; 0 paid calls and 0 Supabase writes. Public artifact **17662213856**, 445,431 bytes, SHA-256 `c6ab92782bd53125160f7538491ade2382a75c2cb02f2091ba6b8e28b0ffb029`, expires 2027-03-23. The artifact was not downloaded/opened.
- [Current-Form Forward Preview #51335530149](https://github.com/MaksimBlud/football-ai/actions/runs/51335530149), 12:45:25 UTC, SUCCESS. **53 tests passed**. It verified parent run #51335358765, exact source artifact digest, candidate SHA and source age (46 seconds at verification); history rows 3,960 plus 160 current-season rows. It saw **0 quotes**, captured **0 shadow previews**, read/scored no target outcomes, made 0 paid calls and 0 writes. Public artifact **17663701887**, 446,626 bytes, SHA-256 `f5bd47cee613fd66d6e86b848c08ed1bb482c7af56a5247f87c23039d2a3f8f3`; not opened.
- [Free Real-Quote Diagnostic #51345758394](https://github.com/MaksimBlud/football-ai/actions/runs/51345758394), 13:37:29 UTC, SUCCESS. **53 tests passed**; 10 public HTTP requests to Football-Data; 3,800 historical rows; `quoted_fixtures=0`, `diagnostic_scored=0`, `eligible_for_frozen_prospective_cohort=false`, 0 paid requests and 0 Supabase writes. It uploaded public artifact **17667338322**, 425,066 bytes, SHA-256 `3b2a704976456fafc1aac835c357fa3aeef249394d9cc2bdbb631e37d9191c70`, containing the diagnostic plus source-capture directory (11 files); not opened.

These are workflow successes, not V2 forecast or quality evidence. No quote, shadow preview, prospective forecast, Brier or LogLoss result was produced.

### Football-Data rights and public artifacts — blocker reaffirmed

The current [official fair-use policy](https://football-data.co.uk/contact.php) says free files are for private personal betting/academic research, manual download or light automation no more than twice weekly, and are not intended for commercial or AI data-training projects using automated bots/scrapers. The daily automated V2 fetch/archive workflows therefore are not an admissible source path for this AI project. The 2026-12-23 diagnostic still fetched ten public CSVs and uploaded source bytes to public GitHub Actions artifact storage. Do not use these runs/artifacts as new V2 evidence; do not download or republish their raw source bytes.

The fresh-main [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) is the default-deny mitigation. Exact head `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`; **8/8 PR validation workflows PASS**, plus exact push run [47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) SUCCESS. Its eight-file diff covers recovery, original forward, current-form source/forward, free diagnostic and offline tests. It sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes Supabase credentials from job-wide environments, scopes them only to individually gated steps, gates live source/quote/inference and artifact uploads, pins Actions, and leaves cron expressions unchanged. HUMAN-MERGE only; no merge was performed. After manual merge, scheduled workflows may still run offline tests, but their live access and uploads remain false.

### Strict persisted pre-match odds audit (SELECT only)

Fresh query used only `public.odds_snapshots` identity/timestamp fields and required the strict ordering `snapshot_time_utc < created_at < commence_time_utc`. It returned **3,915** strictly persisted pre-match snapshots across **327** events in nine leagues, **0** upcoming events with such a quote and **0** new rows in the preceding 24 hours. Serie A: 620 snapshots / 63 events; latest valid snapshot `2026-10-13 14:48:53.042620 UTC`. No odds prices, scores, settlements or target outcomes were selected. No writes/DDL.

### Existing source-before-quote PR chain — exact current checks

- [#1222](https://github.com/MaksimBlud/football-ai/pull/1222), head `521a2ee14100f4272a78adb9f5eae4f9f65a8012`, is stacked on #1221 → #1220 → #1218. Its source-capture script blob `1d7b7be439c0fe77f89554abed168190edf63fef` uses bounded streaming and date-prefix-only parsing: same-day/future row tails are not tokenized or archived. Its exact-head V2 workflow passed.
- [#1232](https://github.com/MaksimBlud/football-ai/pull/1232), head `01832c296746897cb731a4270198f997ea05b29e`, has 2/2 exact-head workflows PASS and adds immutable collector-time quote receipts.
- [#1240](https://github.com/MaksimBlud/football-ai/pull/1240), head `8b631afc0bb038ce67ae16a4e391d4f1a53713c7`, has 2/2 exact-head workflows PASS and integrates Node 24 pins plus provider market `last_update` attestation. Its `capture_forward_with_source_preflight` verifies the actual source ZIP digest and archive members with an empty quote list before invoking the lazy quote reader. It is stacked on #1232/#1222 and is not on main. The live forward workflow was not dispatched.
- Main's original forward workflow still has the old quote-before-archive order; do not treat the #1240 branch proof as main proof.

### StrikerAPI current public documentation — candidate remains HOLD

The [official usage-rights page](https://strikerapi.com/docs/usage-rights) permits storing pulled data and using it for internal research, backtesting and training one's own models on the free plan; it prohibits redistributing raw datasets/feeds/APIs and raw/bulk odds exports. The [API docs](https://strikerapi.com/docs) show 500 free credits/month and `get_game` at 5 credits per match. The existing offline planner's 115-match illustration is 575 credits, above one monthly allowance. No key, API call or credit spend occurred.

Current official docs are not fully aligned on corrections: [Data timing and rights](https://strikerapi.com/docs/timing-and-rights) says player/team counting-stat changes are logged after games, but records are overwritten and earlier versions/revision IDs are not retained; [get_game_revisions](https://strikerapi.com/docs/get-game-revisions) documents final score/status revisions and a `player_id` filter, but no team-filter/response example. Team-stat correction retrieval and exact card-field semantics therefore remain unverified. The [corrections log](https://strikerapi.com/corrections) records a Dec-2026 fix for about 1.4 million historical odds rows whose `captured_at` had incorrectly reflected post-game load time; those rows now have null capture time. Any future prospective odds use must require known `captured_at` and `minutes_before_scheduled_start > 0`, never backfill from those historical stamps.

[#1248](https://github.com/MaksimBlud/football-ai/pull/1248) exact head `6d46a1845c4a91c9297690afefcb8b8e8d588c98` and [#1249](https://github.com/MaksimBlud/football-ai/pull/1249) exact head `0fca99624d7e7b820e24138f67dd4ba666fb197a` each have 7/7 exact-head workflows PASS. These are synthetic/offline only: #1248 preserves strict default and explicit diagnostic-only missing-card median imputation; #1249 maps validated goals/corners and leaves all four card features missing. No real provider response has been validated. [#1149](https://github.com/MaksimBlud/football-ai/pull/1149) remains HOLD for per-fixture completeness, team-stat revision retrieval, card semantics and point-in-time proof.

### Binding interpretation

No new admissible future quote exists. The prospective gate remains 0/30; the 160-event feature-input gate is not an outcome-evaluation gate. Original candidate, 19-feature order, medians, weights and lambdas remain frozen. No superiority over market may be claimed without independent Brier/LogLoss after the permitted gate. HUMAN-MERGE only.


## 2026-12-23 — actual StrikerAPI target-quote receipt gap and offline validator

**New provenance finding.** The current StrikerAPI get_game source validator checks a caller-supplied quote_time_utc. That proves only that the historical source capture precedes the supplied timestamp; it does not bind that timestamp to an actual target-market snapshot. Do not treat the source-only receipt as proof of an actual quote.

**New PR #1250.** Draft, stacked on #1245 at exact parent HEAD d8fe9187351b81f83f6b6c20e995452b4ed6a609. Current exact HEAD e7275990a0e4978db132a5f960fcefb131f0ee2a. The offline validator hashes exact POST request and response bytes for get_line_movement, checks target game/team/kickoff identity, and derives quote time only from actual movement[*][*].captured_at values. It admits only complete 1X2 snapshots strictly after the verified source capture and strictly before kickoff.

Exact-head push run [51364068160](https://github.com/MaksimBlud/football-ai/actions/runs/51364068160) and pull-request run [51364079160](https://github.com/MaksimBlud/football-ai/actions/runs/51364079160) are SUCCESS: Python 3.12 compile PASS, **19/19 offline regression tests PASS**, exact checked-out SHA PASS, and no production .pkl changes. The workflow performs no provider request and uploads no artifact. PR #1250 remains Draft/HUMAN-MERGE and must not be merged before #1245 and its parent chain.

**Critical attestation limitation.** PR #1250 is a validator primitive, not a complete live quote-capture system. Its request_started_at_utc and response_received_at_utc are caller-supplied metadata and are not authenticated by this module. The output is explicitly marked CALLER_SUPPLIED_UNVERIFIED, source_bundle_verification_required=true and quote_receipt_eligible_for_evaluation=false. A future private HTTP client must bind the timestamps to the actual network exchange and verify the source bundle before any receipt can become evaluation-eligible. No real StrikerAPI quote response has been validated. Target fixture identity comes from a separately checked schedule record. The four card-derived V2 features remain blocked/unverified. No bookmaker/consensus selection rule has been frozen.

**Provider contract and free-credit planning.** The official [get_line_movement documentation](https://strikerapi.com/docs/get-line-movement) describes pre-kickoff sportsbook snapshots and exposes captured_at per movement row; cost is 10 credits per call, included in the free plan. The [timing policy](https://strikerapi.com/docs/timing-and-rights) requires a strict pre-scheduled-start cut, equivalent to minutes_before_scheduled_start > 0. [Usage rights](https://strikerapi.com/docs/usage-rights) allow private storage, research, backtesting and training own models on every plan, but prohibit raw/bulk odds export and redistribution. A 30-event quote cohort would cost 300 credits at the published rate. Combined with PR #1241's synthetic source-history planner estimate of 581 credits, planning arithmetic is 881 credits, which can fit across two monthly 500-credit free periods if actual fixture completeness and calls match the plan. This is only a cost estimate; no key, StrikerAPI request or credit spend occurred.

No main change, merge, Supabase write/DDL, paid The Odds API request, StrikerAPI request, credit spend, target-outcome read, model inference/training, production .pkl change, original candidate/feature/weight/lambda/gate change, schedule change or other-agent configuration change occurred. Original MARKET_ANCHOR_1X2_V2 remains unchanged; prospective evaluation gate remains 0/30.


## 2026-12-23 — main diagnostic still performs public capture and artifact upload

Freshly re-read the real main run [51345758394](https://github.com/MaksimBlud/football-ai/actions/runs/51345758394), job free-diagnostic. It completed SUCCESS but the log shows:

- public_http_requests=10 against the Football-Data CSV base;
- diagnostic_scored=0 and eligible_for_frozen_prospective_cohort=false;
- quotes_with_source_observed_after_quote=0;
- paid_provider_requests=0 and supabase_writes=0;
- a public GitHub Actions artifact was uploaded: ID 17667338322, 425066 bytes, SHA-256 3b2a704976456fafc1aac835c357fa3aeef249394d9cc2bdbb631e37d9191c70.

The artifact was not downloaded or opened. It contains the source-capture directory and diagnostic JSON according to the upload log. No target outcomes were scored, and no quote was eligible.

This confirms the default-deny protection is still not on main. PR #1119 is open, direct to main, exact HEAD 2ad94f559a4e43a65379d9857d7c625e6908bf6f, mergeable, non-Draft, with 8/8 exact-head CI PASS. It gates live source/quote/inference steps and artifact uploads while preserving existing cron definitions. It is the highest-priority HUMAN-MERGE action; do not merge it automatically. Main branch protection is currently false. The existing public artifact should not be opened or used as V2 research data.

The original forward-only workflow's latest checked run remains [51099989878](https://github.com/MaksimBlud/football-ai/actions/runs/51099989878), 2026-12-22 15:45 UTC: source archive SHA verified, 3,800 historical results and 10 pre-prospective source files, but quotes_seen=0, future_quotes_checked=0, forecasts_created=0, diagnostic previews=0, paid_provider_calls=0 and Supabase writes=0.



## 2026-12-23 — StrikerAPI point-in-time and free-plan limits

Fresh official documentation confirms the free StrikerAPI plan can support a private research path, but only with strict capture discipline:

- get_line_movement is a 10-credit call, included in the 500 free credits/month. It updates hourly for games in the next four days; default output suppresses unchanged captures but keeps the latest.
- For a strict point-in-time quote, require captured_at strictly before scheduled kickoff. is_pregame alone is looser and can remain true shortly after scheduled start. A final line with captured_at=null is a closing line with unknown capture time and is not admissible.
- Free credits refresh monthly and do not roll over. The account must remain open while a product is serving users from stored data.
- Private storage, research, backtesting, training own models and showing individual odds in the project's own app are allowed on the free plan. Raw/bulk odds export or redistribution as a feed/file/dataset/API is prohibited.
- Provider data is best-effort and may be wrong, late, incomplete, duplicated or changed after the fact. Match stats are refreshed after full time; current records can be overwritten. The timing page mentions a post-match change log for team/player counting stats, but exact team-stat revision retrieval and field-level coverage remain unverified. Immutable source capture plus SHA is required and does not guarantee underlying provider data is infallible.

Planning only: 30 target-event get_line_movement calls = 300 credits. PR #1241's synthetic 115-match source-history planner = 581 credits. Combined 881 credits can fit across two monthly free periods if actual fixture completeness and call counts match. No API key, StrikerAPI request or credit spend occurred. The actual quote receipt remains evaluation-ineligible until a private HTTP client binds real exchange timestamps; PR #1250 is currently only an offline validator primitive.

## 2026-12-23 15:52 UTC — fresh Original Forward and Current-Form Forward runtime recheck

Current main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Two later scheduled runs were inspected from their actual job logs:

- [Original Forward-Only #51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116) — SUCCESS. The exact original candidate SHA was verified; 53 regression tests passed; the source attestation verified artifact `17667338322`, its creating run `51345758394`, 10 pre-prospective historical CSVs and 3,800 historical rows. The forward quote reader then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0` and `supabase_writes=0`. It uploaded only a 1,458-byte diagnostic artifact `17679950468` (ZIP SHA-256 `6c45074a575f79251e07597281586e9131e92e78b79904fe21b470c39bfd523a`). This is source-attestation-only, not a forecast.
- [Current-Form Forward-Only #51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394) — SUCCESS. 53 regression tests passed; candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6` was verified; current-form source artifact `17662213856` / SHA-256 `c6ab92782bd53125160f7538491ade2382a75c2cb02f2091ba6b8e28b0ffb029` was verified against parent run `51335358765`. It contained 10 old-season CSVs / 3,800 historical matches plus 160 prior-day current-season rows (3,960 total). At verification the source was 10,995 seconds old. It still had `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0` and `production_or_supabase_writes=0`. It uploaded artifact `17680301615` (446,631 bytes, ZIP SHA-256 `61f6c0bbe5a465a6f1a2ef13c264b435e50b477cd067757da3209988f26dfff0`). The artifact was not opened; because the source-rights manifest still denies automated Football-Data capture for this AI workflow, treat the source archive and derived artifact as quarantined and inadmissible, not as new V2 evidence.

The job logs for both runs still show job-wide `SUPABASE_URL` and `SUPABASE_KEY`. This is the live exposure addressed by [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), which remains open, non-Draft, direct to main, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, and 8/8 exact-head CI PASS. No merge or schedule change occurred. HUMAN-MERGE only.

Fresh SELECT-only pre-match odds audit on Supabase project `besxwboamipygwvrsblz`:
- Serie A strict persisted historical snapshots (`snapshot_time_utc < created_at < commence_time_utc`): 620 across 63 events.
- Latest strict snapshot: 2026-10-13 14:48:53 UTC; latest persistence: 2026-10-13 14:48:53 UTC.
- Future strict snapshots/events: 0/0 for Serie A and 0/0 across every league returned by the grouped query.
- No odds, target outcomes or result fields were selected; no writes/DDL occurred.

## 2026-12-23 — target quote receipt parser hardening

PR [#1250](https://github.com/MaksimBlud/football-ai/pull/1250) was advanced on its existing stacked branch, not merged. Code commit `d25b8af7377117aa87e834773847898cf882231c` adds fail-closed rejection of duplicate JSON keys, non-standard JSON constants (NaN/Infinity), duplicate `(bookmaker, captured_at)` snapshots, and invalid American moneyline values with absolute value below 100. Its exact-head push run [51375105449](https://github.com/MaksimBlud/football-ai/actions/runs/51375105449) completed SUCCESS: Python 3.12 compile, exact SHA, 22 offline quote-receipt tests, and no-production-`.pkl` guard all passed.

A documentation-only follow-up commit `56de53c9c0b15cfe9b49084fdd5551a1390b5db8` was then added to the same PR branch; its exact-head CI must be checked before treating the updated PR as fully validated. The quote receipt remains evaluation-ineligible; no live StrikerAPI call, API key, credit spend, target-outcome read, model inference, Supabase write/DDL or production change occurred.

## 2026-12-23 16:02 UTC — Football-Data public policy header refresh

Both official Football-Data pages were freshly re-opened during this run and now display `Updated: 21/12/26`:
- [Data page](https://football-data.co.uk/data) — intended private-individual use; explicitly excludes commercial or data-training products using automated bots/scrapers/AI.
- [Contact/fair-use page](https://football-data.co.uk/contact.php) — personal betting and/or academic research, manual or light automated access no more than twice weekly; out-of-scope requests may receive no response and no permission should be assumed.

This is a page-header update, not a licence or a per-record observation timestamp. Existing project policy remains fail-closed: source capture=false, frozen inference=false, AI training=false, commercial/public product=false, authorization=null. The twice-weekly maximum does not authorize the project's daily GitHub Actions collector.

The current SHA-pinned paraphrase evidence and manifest refresh is on stacked Draft [PR #1196](https://github.com/MaksimBlud/football-ai/pull/1196), exact HEAD `0b3c65d8e81a46faeab6a01310ca1efb9b769312`. Exact-head push run [51376240817](https://github.com/MaksimBlud/football-ai/actions/runs/51376240817) completed SUCCESS on 2026-12-23: 269 original V2/source/forward regressions and 53 provider-rights/private-artifact regressions passed; the frozen candidate and production `.pkl` files were verified unchanged. This branch is stacked on #1195 and is not a direct-main merge candidate.

No Football-Data CSV was downloaded, no API/provider contact occurred, and no Supabase write/DDL, target-outcome read, feature calculation, inference, training, production change, main mutation or merge occurred.

## 2026-12-23 — Original Forward attestation is not yet bound to the quote reader

Freshly re-read the current-main workflow and both runtime logs. The Original Forward workflow runs `serie_a_v2_attest_real_source.py` before `serie_a_v2_forward_capture.py`, but the second script does not accept or consume the first step's attestation JSON. In its current `main()`, it independently calls `fetch_saved_upcoming_serie_a_quotes(...)` before `discover_archives(...)`. Thus the pre-step's artifact ID/SHA is not passed into the quote reader; the current main workflow does not yet prove that the exact source archive attested before quote access is the same archive used by the forward capture. Run [#51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116) had zero quotes and zero forecasts, so no target result was exposed, but the ordering/handoff defect remains.

The repair is already represented by stacked [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188), exact head `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`, whose PR workflow [#49633246777](https://github.com/MaksimBlud/football-ai/actions/runs/49633246777) completed SUCCESS. Its child #1189 validates complete artifact pagination; #1190 guards direct current-form entrypoints; #1191 filters prior-day rows before parsing/archive; #1194 bridges the guarded quote capability; #1195 pins the frozen Python runtime; #1196 refreshes provider-rights evidence. These are stacked and must not be cherry-picked or merged out of order.

The current-form forward reader's main path does discover/verify the source archive before calling the saved-quote reader, but the current-form source capture still fully parses the raw CSV before filtering and the live workflow still has job-wide Supabase credentials. PR #1191 addresses the filtered-archive path; PR #1119 is the direct-main default-deny workflow hold. Neither has been merged. Do not treat successful scheduled workflow runs as authorization to continue the source.
\n\n## 2026-12-23 16:16 UTC — target identity binding and exact-head follow-up\n\n### Fresh main and runtime recheck\n\n- Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current-main original forward source blob is `5db02cbd1367ed25b994b152acf371421859a014`; its `main()` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`. The current workflow blob `48ce3b0d8e31c4cf293b94500e9c320047311467` still has job-wide Supabase secrets, a daily schedule, an unconditional live preview step and `if: always()` public artifact upload. The default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open/non-Draft at `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, with 8/8 exact-head PR workflows SUCCESS; no merge or schedule change occurred.\n- The latest original forward [#51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116) actually ran 71 tests, verified the earlier diagnostic artifact `17667338322`, then recorded `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, `supabase_writes=0`. It uploaded only diagnostic artifact `17679950468` (1,458 bytes; ZIP SHA-256 `6c45074a575f79251e07597281586e9131e92e78b79904fe21b470c39bfd523a`).\n- The current-form forward [#51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394) passed 53 tests and verified source artifact `17662213856` / SHA-256 `c6ab92782bd53125160f7538491ade2382a75c2cb02f2091ba6b8e28b0ffb029`, but recorded `quotes_seen=0`, `v2_current_form_shadow_captured=0`, and no target-outcome reads/scores. It uploaded artifact `17680301615` (446,631 bytes; ZIP SHA-256 `61f6c0bbe5a465a6f1a2ef13c264b435e50b477cd067757da3209988f26dfff0`). Because the upstream automated Football-Data source use is not authorized, keep both source-derived archives quarantined/inadmissible.\n- Fresh SELECT-only all-league Supabase aggregate for `snapshot_time_utc < created_at < commence_time_utc`: 3,915 persisted strict pre-match snapshots / 327 events; future strict snapshots/events 0/0; strict snapshots created in the last 24 hours 0; latest strict snapshot `2026-10-13 14:48:53.04262+00`. No prices, results or target outcomes were selected; no writes/DDL.\n\n### Exact quote receipt CI and target identity gap\n\n- Current [PR #1250](https://github.com/MaksimBlud/football-ai/pull/1250) HEAD is `56de53c9c0b15cfe9b49084fdd5551a1390b5db8`, base #1245 HEAD `d8fe9187351b81f83f6b6c20e995452b4ed6a609`. Its exact-head PR workflow [#51375263300](https://github.com/MaksimBlud/football-ai/actions/runs/51375263300) completed SUCCESS. The older PR body still names a previous HEAD and must not be used as current SHA evidence.\n- A review of the exact source receipt and quote validator found that the source receipt bound a prior-match source capture to a target kickoff but did not carry the target game ID or target home/away team IDs. The quote validator therefore compared only kickoff across the source and quote records; two fixtures with the same kickoff could reuse a source receipt.\n- New stacked Draft [PR #1251](https://github.com/MaksimBlud/football-ai/pull/1251), base #1250 branch HEAD `56de53c9c0b15cfe9b49084fdd5551a1390b5db8`, current HEAD `baa6c9f27f1162c586c57c502f282a5c1e533b74`. It adds target game/home/away IDs to each source receipt, requires exact identity equality in the quote validator, and adds mismatch regressions. Exact-head push run [#51378654347](https://github.com/MaksimBlud/football-ai/actions/runs/51378654347) completed SUCCESS: Python 3.12 compile; 71 source-validator tests, 29 private-bundle tests and 23 quote-receipt tests passed; exact SHA verified; no production `.pkl` changes. This is offline synthetic CI, not a live quote capture.\n- Important limit: target fixture identity is still supplied by the caller; this change binds source and quote records to the same identity but does not independently authenticate the schedule record. HTTP exchange timestamps remain unverified by the offline validator and receipts remain evaluation-ineligible. PR #1251 is Draft and must remain stacked behind #1250 and its parents.\n\n### Current official StrikerAPI documentation\n\n- [get_line_movement](https://strikerapi.com/docs/get-line-movement) currently documents 10 credits/call, free-plan availability within the 500 monthly credits, and snapshots carrying `captured_at`. Its example historical response also contains a final game status/result/score; the target validator therefore requires a scheduled target and does not copy outcome fields into the quote receipt.\n- [get_game](https://strikerapi.com/docs/get-game) documents 5 credits/match, up to 10 game IDs per call, and team box-score fields. [Usage rights](https://strikerapi.com/docs/usage-rights) say storing, deriving values, research, backtesting and training one's own models are allowed on every plan while the account remains open. No StrikerAPI request or credit was used in this run.\n\nNo original V2 feature/weight/lambda/gate change, production artifact change, paid API request, Supabase write/DDL, target-outcome read, inference, training, promotion, main mutation, PR merge, schedule change or other-agent setting change occurred. HUMAN-MERGE only.\n

## 2026-12-23 17:00 UTC — manual private target-quote HTTP client and fresh runtime audit

### New stacked PR #1252

New Draft [PR #1252](https://github.com/MaksimBlud/football-ai/pull/1252), stacked on #1251, adds a manual-only StrikerAPI get_line_movement HTTP client. Current exact HEAD is `039bbb0d2dede8ce3847a179de9e98f6f5dfb032`; base is #1251 HEAD `baa6c9f27f1162c586c57c502f282a5c1e533b74`.

The client:
- re-verifies the private get_game source bundle and its validated projection SHA before any quote request;
- derives target game/home/away IDs and kickoff from that verified source receipt;
- requires source capture < local HTTP request start < full response receipt < target kickoff;
- checks the actual prepared POST, fixed endpoint, request body, explicit API-key header, HTTP 200, no redirects, JSON content type, identity encoding and bounded raw response bytes;
- re-runs the target quote validator against the exact raw request/response bytes and the source receipt;
- writes raw quote bytes only to a write-once owner-only directory outside the repository and GITHUB_WORKSPACE; the API key is never persisted.

Exact-head push run [#51388345257](https://github.com/MaksimBlud/football-ai/actions/runs/51388345257) and exact PR validation run [#51388360514](https://github.com/MaksimBlud/football-ai/actions/runs/51388360514) both completed SUCCESS on 2026-12-23. The push run verified the exact branch HEAD, compiled the source/quote modules, passed **19 target-capture tests + 23 quote-receipt regressions**, and passed the no-production-.pkl-change guard. The PR run also passed. Earlier intermediate commits failed six negative-test assertions because the client did not normalize the upstream validator exception type; the final exact HEAD wraps those validation failures consistently. No live API call was made.

This is not yet a usable or scientifically eligible quote archive:
- local UTC clock offset is not independently authenticated; monotonic time is only a local ordering diagnostic;
- the source receipt's target fixture schedule metadata is caller-originated and is not independently authenticated;
- all receipts remain `quote_receipt_eligible_for_evaluation=false`;
- the upstream card semantics remain unverified for four card-derived V2 features, so no complete frozen 19-feature vector is admitted;
- the client is not invoked by any workflow, cron, Supabase path, production inference or artifact upload.

PR #1252 is Draft and stacked; do not merge it independently of #1251, #1250 and their parent chain.

### Fresh original V2 state and main runtime

Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current-main frozen candidate JSON blob is `ac1303f6b096664983fbf52443bd0a381b23ba21`; it still declares:
- artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`;
- exactly 19 frozen features and 20x2 weights;
- 3,799 training rows through 2026-06-30;
- `active_lambda=0`, `shadow_residual_lambda=1`;
- `stability_gate_passed=false`, `automatic_promotion=false`, `opened_2026_27_outcomes_used=false`.

Fresh main run logs:
- [Current-Form Source Capture #51335358765](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765) — SUCCESS; source archive reports 160 completed prior-day 2026/27 rows, 11 source files, 0 paid provider calls, 0 Supabase writes and `target_outcomes_scored=false`. These are historical feature-input rows, not the prospective target-outcome gate.
- [Free Real-Quote Diagnostic #51345758394](https://github.com/MaksimBlud/football-ai/actions/runs/51345758394) — SUCCESS, but performed 10 public HTTP requests to the Football-Data CSV source, scored 0 diagnostics, had no eligible frozen prospective cohort, and made 0 paid calls / 0 Supabase writes. Its public artifact was not opened.
- [Original Forward #51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116) — SUCCESS; source SHA verified, but `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`.
- [Current-Form Forward #51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394) — SUCCESS; candidate SHA verified, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and 0 paid calls / 0 production or Supabase writes.

The 160 prior-day rows are not the prospective outcome-evaluation gate. No permitted target outcome has been opened or scored; prospective evaluation remains **0/30** because there are no eligible future quote receipts. The Football-Data-derived source archives remain quarantined and inadmissible for this automated AI workflow pending explicit rights permission.

Direct-main [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; its eight exact-HEAD CI workflows are green (last executed 2026-12-06). It default-denies live source/quote/inference and artifact-upload steps across the affected workflows while retaining their schedule definitions. It is still the priority HUMAN-MERGE safety hold; do not merge automatically. Main was not changed. The GitHub integration denied branch-protection inspection with HTTP 403, so current main protection status is not independently confirmed in this run.

### Fresh Supabase read-only audit and security advisory

A SELECT-only grouped query against `public.odds_snapshots`, filtering strictly to `snapshot_time_utc < created_at < commence_time_utc`, returned:
- Serie A: 620 strict pre-match rows across 63 events;
- latest strict Serie A snapshot: 2026-10-13 14:48:53 UTC;
- future strict rows/events: 0/0 for Serie A and 0/0 across the returned leagues;
- strict rows created in the last 24 hours: 0.

No prices, scores, result fields or protected target outcomes were selected. No Supabase write or DDL occurred.

Supabase's current critical security linter reports RLS disabled on five public tables: `epl_ai_market_pair_ledger`, `league_prediction_ledger`, `match_statistics`, `predictions`, and `teams`. This was not changed because the task forbids DDL. Before any later authorized remediation, inspect the existing policies and application access requirements; blindly enabling RLS can break intended reads. Reference: [Supabase RLS linter](https://supabase.com/docs/guides/database/database-linter?lint=0013_rls_disabled_in_public).

### Current official StrikerAPI rates

Official docs freshly checked on 2026-12-23:
- [get_line_movement](https://strikerapi.com/docs/get-line-movement): 10 credits per call; free plan includes 500 credits/month; latest two seasons; hourly quote captures for matches in the next four days.
- [get_game](https://strikerapi.com/docs/get-game): 5 credits per returned match, up to 10 game IDs per call; free plan includes it.
- [Usage rights](https://strikerapi.com/docs/usage-rights): private storage, deriving values, research, backtesting and training one's own models are allowed on every plan while the account remains open.

The quote endpoint's historical example contains final status, score and result fields. The target client only admits a scheduled fixture and its validator does not copy outcome fields into the quote receipt. No StrikerAPI key, request or credits were used. A 30-target quote-only batch would use 300 credits before any source-stat capture; source capture must be budgeted separately.

No original feature, weight, candidate, lambda, frozen gate, production .pkl, schedule, main branch, Supabase data/schema, other-agent setting or PR merge was changed. No target outcomes were opened, no model inference/training or promotion occurred, and no market-superiority claim is supported. HUMAN-MERGE only.


## 2026-12-23 17:03 UTC — source-bundle isolation in private quote client

The final current HEAD of Draft [PR #1252](https://github.com/MaksimBlud/football-ai/pull/1252) is now `39185f1ce9e0cf0d9ab180e5106398c43adb3030` (base #1251 HEAD `baa6c9f27f1162c586c57c502f282a5c1e533b74`). A follow-up review found that a caller could otherwise point the private quote output directory at the verified source bundle itself or a child directory, mutating the source archive after verification. The client now rejects an output directory equal to or nested inside the source bundle before any network call, and the offline verifier rejects a quote bundle nested inside its source bundle. Two negative tests cover these path-overlap cases.

Exact-head push run [#51389181709](https://github.com/MaksimBlud/football-ai/actions/runs/51389181709) and PR run [#51389190746](https://github.com/MaksimBlud/football-ai/actions/runs/51389190746) completed SUCCESS on 2026-12-23. The push log confirms checked-out HEAD exactly `39185f1ce9e0cf0d9ab180e5106398c43adb3030`, **21 target-capture tests + 23 quote-receipt regressions passed**, and the no-production-.pkl guard passed. No provider request was made. PR #1252 remains Draft/HUMAN-MERGE and stacked on #1251.

Correction to the immediately preceding entry: its reference to PR #1252 HEAD `039bbb0d2dede8ce3847a179de9e98f6f5dfb032` and 19 target-capture tests describes the prior validated revision only; use HEAD `39185f1ce9e0cf0d9ab180e5106398c43adb3030` and 21 tests as current.


## 2026-12-23 17:05 UTC — card-stat semantics remain unverified in official provider docs

A fresh review of the current StrikerAPI reference does not resolve the four frozen card-feature semantics:
- [get_game](https://strikerapi.com/docs/get-game) exposes team/player `yellow_cards` and `red_cards` counts, but its published field descriptions do not state whether a second-yellow dismissal increments both counts, only red, or another convention.
- [get_events](https://strikerapi.com/docs/get-events) exposes an `events[].type` string and a `cards` filter, but the public response schema does not enumerate card event types or define second-yellow treatment.
- [get_injuries](https://strikerapi.com/docs/get-injuries) says yellow-card bans are not modelled; this is not a definition of the match-stat counting convention.

Therefore `diff_yellow_5`, `diff_yellow_10`, `diff_red_5` and `diff_red_10` remain BLOCKED_UNVERIFIED_CARD_SEMANTICS. Do not infer the convention from field names, combine card events heuristically, substitute medians, or run the frozen 19-feature model with an incomplete vector. `get_events` is 10 credits per match; no request was made. A written provider definition or a separately documented, validated source is still required before those four features can be admitted.

The original 19-feature order and 20x2 weights remain unchanged; no inference, training, outcome read, API request, credit spend, Supabase write/DDL, production artifact change or main mutation occurred.


## 2026-12-23 17:06 UTC — re-read original-forward source-order and current-form integrity PR chain

- [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188) remains Draft and stacked on open Draft parent #1186. Its source-first helper verifies the newest source parent and exact ZIP SHA before invoking the saved-quote reader, and rejects fallback to an older archive. The exact head has one successful `Serie A Frozen V2 Shadow Tests` run, not the full required CI set; it is not merge-ready.
- [PR #1222](https://github.com/MaksimBlud/football-ai/pull/1222) remains Draft and stacked on open Draft parent #1221. Its response hardening rejects non-identity content encoding and Content-Length mismatches before CSV parsing; the exact head has one successful `Serie A Frozen V2 Shadow Tests` run, not the full required CI set; it is not merge-ready.
- Main's `serie_a_v2_forward_capture.py` and Original Forward workflow remain unchanged at `84c9f61e0750e73d052a600b201c04a912edb5ae`; the current main reader still fetches saved quotes before archive discovery. #1188 is the future source-first repair, while #1119 is the immediate default-deny safety hold. Do not duplicate either branch's work or merge the Draft stacks out of order.

### Branch-protection evidence correction

Older continuity entries at lines 7300 and 7833 stated that main was unprotected based on a prior metadata response. On 2026-12-23, the GitHub integration returned HTTP 403 for `GET /branches/main/protection`; therefore current protection status is **unknown in this run**, and the older `protected=false` statement is not re-confirmed. No repository setting was changed.


## 2026-12-23 17:51 UTC — exact-head V2 source, adapter, and database recheck

### Main and original-forward runtime

- Fresh default branch is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current-main `PROJECT_CONTINUITY.md` still ends with the 2026-10-10 website block; this PR branch is the up-to-date V2 continuity record. No main mutation was made.
- Current-main `serie_a_v2_forward_capture.py` blob: `5db02cbd1367ed25b994b152acf371421859a014`. Its `main()` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; the preceding source-attestation workflow step is not passed into that quote reader.
- Current-main `.github/workflows/serie-a-v2-forward-preview.yml` blob: `48ce3b0d8e31c4cf293b94500e9c320047311467`. It retains job-wide Supabase secrets, the existing daily read-only schedule, the manual-dispatch-only upstream workflow-run condition, and an `if: always()` public artifact upload. These definitions were not changed.
- Actual Original Forward job log [run 51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116): 71 tests passed; the prior source attestation verified artifact 17667338322, 10 historical source files and 3,800 historical rows. The quote reader then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. It uploaded only diagnostic artifact 17679950468 (1,458 bytes; ZIP SHA-256 `6c45074a575f79251e07597281586e9131e92e78b79904fe21b470c39bfd523a`). The artifact was not opened.
- Actual Current-Form Forward job log [run 51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394): 53 tests passed; source artifact 17662213856 was verified with 160 current-season prior-match rows and 3,960 total historical rows. The manifest reported an internal row-count `feature_input_gate_count=160`; because the Football-Data source is rights-quarantined, this is NOT an admissible V2 feature-input count. `target_outcome_evaluation_gate_open=false`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `quotes_seen=0`, and `v2_current_form_shadow_captured=0`. The artifact was not opened. These source-derived archives remain quarantined/inadmissible because the automated Football-Data AI use is not authorized.

### Frozen original candidate and gates

- Current-main candidate file `research/models/market_anchor_v2_serie_a_frozen_candidate.json` blob SHA: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Its embedded artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 3,799 training rows through 2026-06-30; exactly 19 features and 20×2 weights; `active_lambda=0`; `shadow_residual_lambda=1`; `stability_gate_passed=false`; `automatic_promotion=false`; `opened_2026_27_outcomes_used=false`.
- The frozen protocol blob SHA is `65729e9639720e67624c1481190aa22ae606f151`. Its first outcome-read gate is 30 completed primary Serie A events and is diagnostic-only, not an activation/promotion gate. No permitted target outcome has been read in the current forward runs; there are no eligible prospective quote/forecast rows to score. Keep the outcome gate closed.

### Exact-head PR evidence and source-first chain

- [PR #1252](https://github.com/MaksimBlud/football-ai/pull/1252) remains Draft at exact HEAD `39185f1ce9e0cf0d9ab180e5106398c43adb3030`, stacked on #1251. Push run [51389181709](https://github.com/MaksimBlud/football-ai/actions/runs/51389181709) and PR run [51389190746](https://github.com/MaksimBlud/football-ai/actions/runs/51389190746) both succeeded on this HEAD: 21 target-capture tests + 23 quote-receipt regressions, exact SHA and no-production-`.pkl` guard. No real HTTP request was made. Receipts remain evaluation-ineligible because local clock offset and independent target-schedule authenticity are not established.
- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240) remains Draft at HEAD `8b631afc0bb038ce67ae16a4e391d4f1a53713c7`, based on #1232 -> #1222 -> #1221 -> #1220 -> #1218 -> #1209. Its branch includes the original-forward lazy source-first handoff, provider market `last_update` receipt metadata, Node 24/action pinning and manual-only paid-collector default-deny. Exact-head CI is 2/2: [Frozen V2 Shadow Tests 51170824439](https://github.com/MaksimBlud/football-ai/actions/runs/51170824439) (404 original-V2/source/forward/runtime tests + 53 rights/preflight tests) and [H2H Bookmaker Snapshot 51170824588](https://github.com/MaksimBlud/football-ai/actions/runs/51170824588) (8 tests). This is a stacked research branch, not a direct-main merge candidate; no paid request or database write was made. The narrower [#1188](https://github.com/MaksimBlud/football-ai/pull/1188) remains Draft and has only one successful V2 workflow; do not duplicate or merge it ahead of its parents.
- [PR #1246](https://github.com/MaksimBlud/football-ai/pull/1246) is test-only and passed all 7 exact-head PR workflows on `d5a79d806207f0717323f48829c0c75e1c2a3309`.
- [PR #1248](https://github.com/MaksimBlud/football-ai/pull/1248) passed all 7 exact-head PR workflows on `6d46a1845c4a91c9297690afefcb8b8e8d588c98`. It keeps strict card validation as default; its explicit diagnostic opt-in discards all unverified card fields and leaves the four original card features missing for the unchanged frozen median imputer, while prospective/product eligibility remains false.
- [PR #1249](https://github.com/MaksimBlud/football-ai/pull/1249) passed all 7 exact-head PR workflows on `0fca99624d7e7b820e24138f67dd4ba666fb197a`. Its pure adapter maps validated historical goals/corners and derives H/D/A from goals, ignores provider card totals, and leaves the four card features missing. It requires the separate explicit #1248 diagnostic option. None of these PRs changes the frozen candidate, feature order, weights or lambdas. All remain Draft/HUMAN-MERGE.

### Fresh official StrikerAPI point-in-time rules

- [get_line_movement](https://strikerapi.com/docs/get-line-movement) currently documents 10 credits/call, hourly snapshots for games in the next four days, and inclusion in the free plan.
- [Data timing and rights](https://strikerapi.com/docs/timing-and-rights) states that a strict scheduled-start cut keeps only `minutes_before_scheduled_start > 0`; `is_pregame` alone is looser and can remain true after the scheduled start. `captured_at` is the snapshot capture time; a null capture time is not point-in-time evidence.
- [Usage rights](https://strikerapi.com/docs/usage-rights) permit private storage, research, backtesting and training one's own models on every plan while the account remains open; raw/bulk feed redistribution is not permitted. Free allowance is 500 credits/month; `get_game` costs 5 credits per returned match and `get_line_movement` costs 10 credits per call.
- No StrikerAPI key, request or credit was used. The private quote receipt still requires independent clock and schedule attestation before evaluation eligibility.

### Supabase SELECT-only market check

- Fresh grouped query of `public.odds_snapshots`, restricted to `snapshot_time_utc < commence_time_utc`, returned Serie A 620 strict pre-match rows across 63 events; latest strict snapshot `2026-10-13 14:48:53.04262+00`; future strict pre-match rows/events 0/0. Across the returned leagues there were 3,915 strict pre-match rows / 327 events and 0 future rows/events.
- No prices, scores, result columns or target outcomes were selected. No Supabase writes/DDL occurred.
- The all-schema Supabase linter still flags RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No remediation was applied; policies and application access must be reviewed before any authorized DDL.

No main mutation, PR merge, schedule change, other-agent setting change, paid The Odds API request, StrikerAPI request, credit spend, Supabase write/DDL, target-outcome read, model inference/training, production `.pkl` change, or promotion occurred. HUMAN-MERGE only.


## 2026-12-23 18:03 UTC — target quote response outcome-field embargo hardening

A review of the exact #1252 quote-receipt validator found that its synthetic "valid" response fixture contained `game.result`, `home_score`, `away_score`, and a nested `outcome` object. The parser ignored these fields when building the sanitized receipt, but the private capture client retained the entire raw response after validation. This was fail-open against the frozen protocol's forbidden target-outcome fields even though the receipt said `target_outcome_fields_used=false`.

New commit `e76a38e31fdfd2015fa5c1ccff3ee3723da79762` on Draft [PR #1252](https://github.com/MaksimBlud/football-ai/pull/1252) now recursively rejects any response containing `result`, `outcome`, `home_goals`, `away_goals`, `home_score`, `away_score`, `score`, or `final_score` keys before extracting the game or movement projection. The normal synthetic quote fixture no longer contains outcomes. Seven negative receipt mutations cover nested and alternate locations; a client-level regression proves an outcome-bearing response is rejected and the reserved private bundle is removed before any raw response bytes are persisted.

Exact-head push run [51401208716](https://github.com/MaksimBlud/football-ai/actions/runs/51401208716) completed SUCCESS on checked-out HEAD `e76a38e31fdfd2015fa5c1ccff3ee3723da79762`: Python 3.12 compile, **22 target-capture tests**, **24 quote-receipt tests**, and no-production-`.pkl` guard all passed. PR validation run [51401219630](https://github.com/MaksimBlud/football-ai/actions/runs/51401219630) also completed SUCCESS; use the push run as exact branch-head evidence. No real API call occurred. The PR remains Draft, stacked on #1251, and evaluation-ineligible pending independent clock and schedule attestation.

The synthetic test values are not real match outcomes. No protected 2026/27 outcome was read, no inference/training occurred, and no quote data was persisted or uploaded. HUMAN-MERGE only.


## 2026-12-23 18:04 UTC — final quote-client head and Supabase grant audit

- Draft [PR #1252](https://github.com/MaksimBlud/football-ai/pull/1252) advanced to exact HEAD `bacf98282540d8b07df058022ad1e68c87866de0`. It includes the outcome-key rejection from `e76a38e` and now also adds the quote-receipt module and its regression test to both push/PR workflow path filters. Exact-head push run [51401748876](https://github.com/MaksimBlud/football-ai/actions/runs/51401748876) succeeded: checked-out HEAD exactly `bacf982...`, Python 3.12 compile, 22 target-capture tests, 24 quote-receipt tests, no-production-`.pkl` guard. PR run [51401762809](https://github.com/MaksimBlud/football-ai/actions/runs/51401762809) also succeeded on the PR merge commit. The workflow is offline-only, has `contents: read`, no secrets, and makes no provider request.
- The recursive target-outcome denylist now rejects `result`, `outcome`, `home_goals`, `away_goals`, `home_score`, `away_score`, `score`, and `final_score` anywhere in a target quote response before any raw response file is written. The capture regression proves the private bundle is removed on rejection. This closes the fail-open behavior found in the prior synthetic fixture.
- The continuity PR's previous commit `0ec72f5b60da35f2600a2117f8f7532a7b1c9640` completed all 7 PR workflows successfully and was mergeable at that point. This new documentation commit will require a fresh exact-head 7/7 run; do not reuse the previous checks as proof for the new head.

### Additional Supabase privilege finding (metadata only)

A read-only `pg_policies` and `information_schema.role_table_grants` audit confirmed that the five RLS-disabled public tables listed above have no public-schema policies, while `anon` and `authenticated` hold broad table grants. In particular, `predictions`, `match_statistics`, `league_prediction_ledger`, and `teams` expose INSERT/UPDATE/DELETE/TRUNCATE grants to both roles; `epl_ai_market_pair_ledger` exposes INSERT to both roles. This is a critical default-deny/RLS blocker. `odds_snapshots` is separate: it has one anon SELECT policy restricted to recent/upcoming fixtures; authenticated table grants exist but no authenticated write policy was listed.

The following default-deny RLS statements are a proposed remediation only and were **not executed**. Enabling RLS without explicit replacement policies will block anon/authenticated reads and writes, so application access must be reviewed before any authorized DDL:

```sql
ALTER TABLE public.epl_ai_market_pair_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.league_prediction_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.match_statistics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.teams ENABLE ROW LEVEL SECURITY;
```

No Supabase writes/DDL, target-outcome reads, paid API calls, StrikerAPI requests, merges, main changes, production artifact changes, schedule changes, or other-agent setting changes occurred.


## 2026-12-23 19:07 UTC — strict source/quote transport metadata and exact-head CI

Fresh main was re-read at `84c9f61e0750e73d052a600b201c04a912edb5ae`; it has not changed. The current Original Forward workflow and `serie_a_v2_forward_capture.py` still read saved quote snapshots before discovering/validating source archives. No main mutation or merge was performed.

Draft [PR #1253](https://github.com/MaksimBlud/football-ai/pull/1253), stacked on #1252, now hardens both the historical source-capture and target-quote HTTP clients:

- `response.url` must be a present string exactly equal to the fixed StrikerAPI endpoint; a missing/empty/other URL is rejected.
- `response.history` must be an explicit empty list or tuple; missing/null/non-sequence/non-empty history is rejected.
- Rejections occur before response-body parsing or persistence, and regressions verify response closure plus cleanup of reserved private bundles.
- Both private-source and target-quote workflows now check out and verify `github.event.pull_request.head.sha` for PR events rather than GitHub's synthetic merge ref.
- The child branch is included in the private-source workflow push filter so source-capture regressions run independently on its exact head.

Current PR HEAD: `bc562e0b59e7de6c2cbc20cc10a2b898d29f1260`; base is #1252 HEAD `bacf98282540d8b07df058022ad1e68c87866de0`. It remains Draft, open and mergeable. It must not be merged independently of #1252.

Exact-head validation on `bc562e0...`:
- Private source-capture push [51414689304](https://github.com/MaksimBlud/football-ai/actions/runs/51414689304): SUCCESS; checked-out SHA exact; **33 tests**; no-production-`.pkl` guard PASS.
- Private source-capture PR [51414693482](https://github.com/MaksimBlud/football-ai/actions/runs/51414693482): SUCCESS; checked-out PR source SHA exact; **33 tests**; no-production-`.pkl` guard PASS.
- Target-quote PR [51414693471](https://github.com/MaksimBlud/football-ai/actions/runs/51414693471): SUCCESS; checked-out PR source SHA exact; **33 source-capture + 25 target-capture + 24 quote-receipt tests**; no-production-`.pkl` guard PASS.

The earlier intermediate commit `d6cb8e3...` failed one stale assertion because the error text was intentionally tightened; the assertion was updated in the next test commit. The final exact-head push and PR runs above both pass. No provider HTTP request, API key use, free-credit spend, Supabase write/DDL, model inference, target-outcome read, production artifact change or schedule change occurred.

The source-capture archive run #51335358765 remains a public Football-Data artifact and is still quarantined by the source-rights/privately-retained-archive hold described above; do not treat its 160 feature-source rows as an authorized V2 input and do not repeat that capture. The separate prospective evaluation gate remains **0/30**. The original `MARKET_ANCHOR_1X2_V2` candidate, 19-feature order, frozen 20x2 weights, `active_lambda=0`, `shadow_lambda=1`, and production artifacts are unchanged.

The fresh SELECT-only `public.odds_snapshots` query still shows **3,915** strict pre-match snapshots across **327** events, with **0** future strict pre-match rows/events; Serie A remains **620** snapshots across **63** events, latest strict snapshot `2026-10-13 14:48:53.04262+00`. No price, score, result, settlement or target-outcome fields were selected.


## 2026-12-23 19:10 UTC — correction: PR-event checks are not source-head checks

A fresh read of the actual repository validation workflows found that the generic Serie A, Research, Product, Ligue 1, Bundesliga and Eredivisie PR workflows use the default `actions/checkout` ref on `pull_request`. Their successful PR-event runs therefore validate GitHub's synthetic merge ref, not necessarily the PR source branch HEAD. The run metadata carries the PR head SHA, but that alone does not prove the checked-out SHA. Do not describe those generic PR-event results as exact-source-head CI.

For current Draft/non-Draft [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225), six safe repository PR validations completed SUCCESS on source head `970c3772646cb787413c6f9f895ae7d3af26e345`; they are integration checks on the PR event. The separate La Liga prospective workflow was not inspected because it is outside this original Serie A V2 task and may access outcome data. Therefore this run does not claim 7/7 exact-head validation for #1225.

For [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), the eight PR-event workflows completed SUCCESS, but they likewise are not eight independent exact-source-head proofs. The separate push run [47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) checked the actual branch commit `2ad94f559a4e43a65379d9857d7c625e6908bf6f` in the Frozen V2 Shadow Tests workflow: it ran the restored original V2 weights against strict synthetic fixture inputs and passed the no-production-`.pkl` guard. The other seven PR-event results remain merge-ref integration checks. The PR is still a manual-merge safety hold; do not merge it automatically.

By contrast, the dedicated source-capture and target-quote workflows in [PR #1253](https://github.com/MaksimBlud/football-ai/pull/1253) explicitly check out `github.event.pull_request.head.sha` and compare the actual `git rev-parse HEAD` to it. Their current exact source-head evidence is recorded above.


## 2026-12-23 20:04 UTC — exact 19-feature StrikerAPI integration and scheduled-quote null compatibility

### Fresh main and live forward state

The default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (main commit date 2026-12-06). This documentation update is on the existing continuity PR branch only; main was not changed.

The latest inspected Original Forward and Current-Form Forward runs remain:
- [Original Forward #51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116): 71 tests passed, source SHA verified, but 0 eligible quotes, 0 V2 diagnostic previews, 0 forecasts and 0 Supabase writes.
- [Current-Form Forward #51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394): 53 tests passed; the 160-row current-season history input gate is satisfied, but `target_outcome_evaluation_gate_open=false`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `quotes_seen=0`, and `v2_current_form_shadow_captured=0`.
- [Current-Form Source Capture #51335358765](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765): 160 completed prior-day 2026/27 feature-input rows across 11 source files. This is not the prospective 30-target evaluation cohort. The Football-Data-derived archive remains quarantined/inadmissible for this automated AI workflow pending explicit rights permission; do not use it as V2 input or repeat the capture.

The separate prospective evaluation gate remains **0/30**. No target outcome was opened for evaluation.

### PR #1249 — adapter now reaches the original frozen 19-feature shadow path

Draft [PR #1249](https://github.com/MaksimBlud/football-ai/pull/1249) is now explicitly stacked on the exact head of [PR #1248](https://github.com/MaksimBlud/football-ai/pull/1248):
- #1248 base/head: `6d46a1845c4a91c9297690afefcb8b8e8d588c98`;
- #1249 current HEAD: `d3a45669dbbe1c859ebffa433ab1192fddbd245c`;
- compare #1248 branch → #1249 head contains only the StrikerAPI history adapter, its tests, workflow and research note (no duplicate #1248 files).

The new synthetic offline regression exercises:
`validated StrikerAPI projections → history adapter → original as-of 19-feature manifest → frozen median imputation → V2 shadow preview`.

It proves the strict manifest default rejects missing card statistics; only the explicit #1248 diagnostic option discards provider card fields; 15 core features are observed and exactly four original yellow/red features are filled by the unchanged frozen medians; the frozen candidate SHA and feature order remain unchanged; `active_lambda=0` remains the market; and the output remains `NO_BET`, non-prospective and unpublished.

Exact-head CI on #1249 HEAD `d3a45669dbbe1c859ebffa433ab1192fddbd245c`:
- [PR run #51425756484](https://github.com/MaksimBlud/football-ai/actions/runs/51425756484): SUCCESS, 30 tests.
- [Push run #51425741694](https://github.com/MaksimBlud/football-ai/actions/runs/51425741694): SUCCESS, 30 tests.
- Both logs verify the exact SHA and pass frozen-candidate / production-`.pkl` unchanged guards.

The first integration attempt failed because the offline test environment omitted the existing transitive `requests` import. The workflow now pins `requests==2.32.5`; the two final exact-head runs above pass. No live StrikerAPI request, API key, credit spend, Supabase operation or target outcome was used. #1249 remains Draft and must follow #1248; do not merge out of order.

### PR #1253 — strict transport and null-only scheduled placeholders

Draft [PR #1253](https://github.com/MaksimBlud/football-ai/pull/1253), stacked on #1252, advanced to HEAD `39d5a5b1c3b25272081c99a6d99d9a938f35b771`.

The quote receipt validator now allows only explicit JSON-null values for scheduled-fixture `result`, `home.score` and `away.score` placeholders. Any non-null target outcome value, including numeric zero, empty strings or nested objects, remains rejected before market projection/persistence. This compatibility is grounded in the public [StrikerAPI get_schedule example](https://strikerapi.com/docs/get-schedule), which shows a scheduled fixture with null score/result placeholders. Scheduled status, fixture identity, kickoff, source-before-quote order, per-bookmaker `captured_at` and strict pre-kickoff requirements remain mandatory.

Exact-head CI on #1253 HEAD `39d5a5b1c3b25272081c99a6d99d9a938f35b771`:
- [Private source-capture PR #51425607513](https://github.com/MaksimBlud/football-ai/actions/runs/51425607513): SUCCESS, 33 tests.
- [Target-quote push #51425595843](https://github.com/MaksimBlud/football-ai/actions/runs/51425595843): SUCCESS, 33 source + 26 target-capture + 24 quote-receipt tests.
- [Target-quote PR #51425607567](https://github.com/MaksimBlud/football-ai/actions/runs/51425607567): SUCCESS, 83 tests total.
- All three verify exact source HEAD and pass the no-production-`.pkl` guard.

No actual StrikerAPI request or credit spend occurred. The local HTTP clock and target schedule still lack independent attestation, so every quote receipt remains evaluation-ineligible. #1253 remains Draft and must follow #1252.

### Current pre-match database evidence

A fresh SELECT-only query against `public.odds_snapshots` returned:
- 3,915 strict pre-match snapshots across 327 events;
- 0 future strict pre-match snapshots/events;
- latest strict snapshot: 2026-10-13 14:48:53 UTC.

The query did not select prices, scores, results, settlement or target-outcome fields. Supabase writes/DDL remain zero.

### Merge and frozen-contract controls

The [Safe Engineering Agent Auto-Merge run #51425523167](https://github.com/MaksimBlud/football-ai/actions/runs/51425523167) reported `SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI`; no PR was merged. Fresh main remains the same SHA above.

The original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows through 2026-06-30, exactly 19 features and 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate FAILED. Brier/LogLoss superiority is not established.

No main mutation, PR merge, paid request, StrikerAPI request, credit spend, Supabase write/DDL, target-outcome evaluation read, model inference/training, production `.pkl` change, schedule change or other-agent setting change occurred. HUMAN-MERGE only.


## 2026-12-23 22:52 UTC — fresh runtime, public-artifact exposure, and V2 quote-receipt CI

### Fresh main / exact source state
- Fresh main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main ref was changed.
- Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and ends at 2026-10-18. This update is confined to this existing documentation PR branch.
- Main current-form source code blob: `serie_a_v2_current_form_source_capture.py` = `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`.
- Main current-form source workflow blob: `.github/workflows/serie-a-v2-current-form-source-capture.yml` = `9722416862b42d55ff7181003353c39620f23cf2`.
- Main Original Forward still calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()`; the source-before-quote repair remains in the existing open V2 PR chain, not main.

### Actual current-form source capture — quarantine, do not reopen
- Main run [#51335358765](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765) completed successfully on the exact main SHA. Its offline suite passed **19 tests**.
- Runtime report: feature-input gate count 160; current-season prior-day rows 160; 10 frozen old-season CSVs plus one current-season source file; candidate SHA matched; no target outcomes scored; no Supabase writes; no paid-provider calls.
- GitHub uploaded artifact [#17662213856](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765/artifacts/17662213856): 12 files, 445,431 bytes, ZIP SHA-256 `c6ab92782bd53125160f7538491ade2382a75c2cb02f2091ba6b8e28b0ffb029`.
- **Newly confirmed privacy/rights issue:** the main source script receives the entire current-season CSV in `response.content`, parses it, then writes the original unfiltered bytes with `current_path.write_bytes(raw)`; the workflow uploads the whole output directory. The current main source archive therefore contains the raw current-season response, not only the validated prior-day feature rows. The repository is public, so this Actions artifact must not be described as private storage. The artifact bytes were deliberately not downloaded or opened. Treat this artifact and its descendants as quarantined; do not reuse it as a private source receipt or open its rows.
- The existing filtered-source/privacy chain (#1190/#1191 and prerequisites) and root default-deny hold #1119 remain the intended fixes. Do not create a duplicate patch; do not run another main source capture while the public raw-response path remains active.

### Actual Original Forward and Current-Form Forward runtime
- Main Original Forward [#51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116): **71 tests passed**; authenticated old-season source archive contained 10 pre-prospective files / 3,800 historical matches; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`; no paid calls or Supabase writes. Its small report artifact is #17679950468 (1,458 bytes; ZIP SHA-256 `6c45074a575f79251e07597281586e9131e92e78b79904fe21b470c39bfd523a`). This is source-attestation evidence only, not a forecast.
- Main Current-Form Forward [#51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394): **53 tests passed**; verified the source parent run #51335358765 and source artifact #17662213856 with SHA above; current-form rows 160; historical rows 3,800; `quotes_seen=0`; `v2_current_form_shadow_captured=0`; target outcomes not read or scored; no paid calls or Supabase writes.
- The current-form forward workflow uploaded artifact #17680301615 (446,631 bytes; ZIP SHA-256 `61f6c0bbe5a465a6f1a2ef13c264b435e50b477cd067757da3209988f26dfff0`) from its report plus `--sources-output-dir`. It was not downloaded/opened; because the repository is public, do not assume that copy is private. No quote or forecast evidence is present in the run counters.

### Fresh SELECT-only Supabase evidence (no outcomes)
- `public.odds_snapshots`: 3,966 total rows; **3,915** satisfy both `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`; 327 distinct events; **0** future strict rows/events; latest strict snapshot `2026-10-13 14:48:53.042620 UTC`.
- Feature-input identity metadata for Serie A season label `2026-2027`: **163** unique fixture identities, dates 2026-08-22 through 2026-12-20. The query selected only dates/team identities plus source metadata; it did not select goals, score, result or settlement.
- Of those 163 metadata rows, `source_updated_at_utc` is null for all 163 and `source` is missing/blank for 152. This does not invalidate the identity-only feature-input count by itself, but it is not source-provenance evidence. A separate query using the wrong season literal `2026/27` returned zero; the stored season value is `2026-2027`.
- The 163 identity rows exceed the 30-event **feature-input** threshold only. They do not open the separate prospective evaluation gate, which remains 0/30 eligible completed forecasts.

### PR #1255 exact-head PR-event proof
- [PR #1255](https://github.com/MaksimBlud/football-ai/pull/1255) remains Draft and stacked on #1254. Exact HEAD: `e31a475417e8a2cdb61ac8fdbbf0200ef99dc7ab`.
- Push run [#51448017369](https://github.com/MaksimBlud/football-ai/actions/runs/51448017369) and PR-event run [#51448041311](https://github.com/MaksimBlud/football-ai/actions/runs/51448041311) both succeeded. Both logs explicitly checked out and verified the exact HEAD; quote-receipt regressions and the no-production-`.pkl` guard passed.
- This remains synthetic/offline validation only. It does not prove local-clock accuracy, independent schedule authenticity, a live provider request, or evaluation eligibility.

### Updated provider semantics and credit plan
- The official StrikerAPI [get_game_revisions reference](https://strikerapi.com/docs/get-game-revisions) currently documents score/status revisions and an optional `player_id` filter for `stat_changes`; it does not document a team-id filter or a team-stat response example.
- Its [Data timing and rights page](https://strikerapi.com/docs/timing-and-rights) separately says the correction log also records player and team counting-stat changes after matches. This documentation gap is unresolved; do not assume complete, queryable team-stat revision provenance. Card-derived HY/AY/HR/AR remain blocked unless their exact semantics are verified; preserve original frozen medians for the explicit diagnostic path only.
- The [corrections log](https://strikerapi.com/corrections) records Dec 23 fixes to Nantes–Toulouse 2025/26 and ten Granada 2011/12 scores, confirming that current historical values can change. Preserve source bytes and capture time; do not reconstruct an earlier state from today's corrected response.
- PR #1241's latest plan is **581 credits**, not the earlier 881-credit estimate: 6 metadata credits plus 115 synthetic detail-match calls ×5; 98 details in the first 500-credit period (496 total) and 17 in the second (85). This remains an offline budget scenario, not execution; target fixture IDs are assumed pre-known, independent schedule verification is false, and no credits were spent.

### Frozen V2 / evaluation status
- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 3,799 training rows through 2026-06-30; 19 ordered features; 20×2 weights; `active_lambda=0`; `shadow_residual_lambda=1`; historical stability gate FAILED.
- Prospective evaluation remains **0/30**. No Brier/LogLoss comparison has been computed on an eligible independent prospective sample. No original weight, feature, median, lambda, threshold, candidate, or production artifact changed.
- No main mutation, PR merge, StrikerAPI request, API key use, credit spend, The Odds API call, Supabase write/DDL, target-outcome evaluation read, model inference/training/refit, schedule change or other-agent setting change occurred in this run. HUMAN-MERGE only.


## 2026-12-24 — scheduled V2 recovery run 11: independent server-time witness and fresh main audit

### Fresh main and Original Forward ordering

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This addendum is on the existing documentation PR #1225 branch only.
- Re-read current-main `serie_a_v2_forward_capture.py`, blob `5db02cbd1367ed25b994b152acf371421859a014`: `main()` still calls `fetch_saved_upcoming_serie_a_quotes()` at line 278 before `discover_archives()` at line 279. The functional source-before-quote repair remains in the unmerged stacked PR chain, not main.
- Root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable/clean at HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`. Its current exact-head PR-event set remains 8/8 SUCCESS. It has not been merged. HUMAN-MERGE only.
- The latest scheduled original V2 runs on current main remain Original Forward #51371766116 and Current-Form Forward #51373238394. Their actual logs report 71 and 53 tests respectively, but 0 saved/future quotes and 0 V2 diagnostic/shadow predictions. The separate current-form source run #51335358765 produced public artifact #17662213856; it is quarantined and inadmissible as a V2 source input. Do not download, reuse, or relabel its 160 rows: the official Football-Data policy/rights audit in the preceding entries disqualifies automated bot/scraper AI-training use and the raw archive was publicly exposed.
- No newer original-V2 scheduled run was found on the current main SHA. The later Multi-Market V2 Cycle is outside this original-model scope and was not inspected.

### Fresh Supabase pre-match-only aggregate

A new SELECT against only `public.odds_snapshots` used `snapshot_time_utc < commence_time_utc` and selected no prices, scores, results, settlements, or target outcomes:

- 3,915 strict pre-kickoff snapshots across 327 event IDs.
- First snapshot: 2026-08-15 12:23:35.608011 UTC.
- Latest snapshot: 2026-10-13 14:48:53.042620 UTC.
- Future-kickoff rows/events with a saved strict pre-match snapshot: 0/0.

This aggregate does not establish source-before-quote provenance; the table has no immutable source-bundle/run/SHA reference. No Supabase write or DDL occurred.

### Original frozen candidate boundary

The original `MARKET_ANCHOR_1X2_V2` candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows, cutoff 2026-06-30, 19 exact inputs, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`. Historical stability remains FAILED; the prospective evaluation gate remains CLOSED at 0/30. No weights, features, medians, lambdas, candidate JSON, production .pkl, or outcome data changed.

### New child PR #1256 — GitHub server-time witness primitive

- Draft [PR #1256](https://github.com/MaksimBlud/football-ai/pull/1256) is stacked on #1255; base SHA `e31a475417e8a2cdb61ac8fdbbf0200ef99dc7ab`, current HEAD `3f9cff3b9894a192fb0ffb3d0fbe911d154cd9f7`, Open and mergeable/clean.
- Exact-head push workflow [#51479220365](https://github.com/MaksimBlud/football-ai/actions/runs/51479220365) completed SUCCESS on that HEAD: Python compile passed and 16 offline pytest cases passed. This is synthetic contract validation, not a live timestamp witness.
- The new opt-in helper publishes only a private bundle manifest SHA-256 plus public target fixture identity in a GitHub issue/PR comment, re-reads the comment, rejects edits/wrong owner/issue/hash/fixture, and binds the quote witness to the exact source witness comment ID and payload digest. Its ordering contract is: GitHub source-comment `created_at` < provider `captured_at_utc` <= GitHub quote-comment `created_at` < kickoff.
- No real GitHub witness comment was created, no StrikerAPI request or credit was used, no provider key was used, no Supabase was accessed by this PR, and no target outcome was read. Provider `captured_at_utc` remains provider-asserted; official fixture-schedule authenticity and local HTTP clock authenticity remain separate gaps. Even a passing timestamp witness leaves `quote_receipt_eligible_for_evaluation=false` and does not open the 30-event gate.
- #1256 remains Draft/HUMAN-MERGE and must follow #1255 and its parent chain. It is not a direct-main merge candidate.

No main mutation, PR merge, Supabase write/DDL, paid The Odds API request, StrikerAPI request/credit spend, production .pkl change, frozen V2 contract/weight/lambda/gate change, schedule change, or other-agent configuration change occurred.


### Correction — PR #1256 integrated private-bundle time verifier

- The initial #1256 helper head 3f9cff3b9894a192fb0ffb3d0fbe911d154cd9f7 passed 16 synthetic tests but exposed that the first implementation was only a timestamp primitive. The branch was extended with verify_private_bundle_time_witnesses, which re-runs the existing source and quote private-bundle verifiers, checks the quote manifest's exact source-bundle path and fixture identity, recomputes both manifest SHA-256 values, verifies both owner-authored GitHub comments, and checks every admitted provider snapshot against the independent GitHub timestamps and target kickoff.
- The first CI attempt on integration head 1aa80cebc0f9eac83d14be57197d2265a1a481db failed two new tests because the test file omitted its json import. This was a test-harness defect. It was corrected in final head 8ff6d0ae28dff5602265120618afa37ed3087828.
- Final exact-head push workflow [#51479885401](https://github.com/MaksimBlud/football-ai/actions/runs/51479885401) completed SUCCESS on 8ff6d0ae28dff5602265120618afa37ed3087828: Python 3.12 compile passed and 18 offline pytest cases passed. Use this final run, not the failed intermediate run, as current CI evidence.
- [PR #1256](https://github.com/MaksimBlud/football-ai/pull/1256) remains Draft/Open/mergeable and stacked on #1255. It is not merged. The new bundle-level verifier remains offline-only; no real source/quote bundle, GitHub timestamp comment, provider request or credit was used. It always returns quote_receipt_eligible_for_evaluation=false; provider clock and independent fixture-schedule authentication remain separate limitations.
- The documentation-only update to this #1225 branch has not received a new exact-head CI run after its latest continuity commit. Do not treat the older 7/7 checks on the previous documentation SHA as checks for the current documentation head.


### Credit-plan clarification — #1241 already includes the 30 target quote receipts

- The earlier 581-credit figure is only the synthetic historical-statistics component (115 get_game match details plus three catalog pages). It is not the full 30-primary-event plan.
- Re-read [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241), exact HEAD 8b089a19c51325431df698318fb21e3ec906016d, base main 84c9f61e0750e73d052a600b201c04a912edb5ae. Its existing offline planner already includes 30 target get_line_movement receipts at 10 credits each: 881 credits total, allocated as 496 in the first free period and 385 in the second, leaving 119 credits of the two-period 1,000-credit allowance. No duplicate budget PR is needed.
- Exact-head CI for #1241 remains successful: push run #51439918786 and seven PR-event workflow checks, including the dedicated offline credit-plan check #51439933916. No provider request or credit was spent by this planner.
- Current StrikerAPI docs state get_game is 5 credits per match, get_line_movement is 10 credits per call, and the free tier provides 500 credits per month. For strict pre-game filtering the timing guidance recommends minutes_before_scheduled_start > 0; the current quote receipt validator already requires captured_at before the independently supplied kickoff and exact provider game-start/target-fixture agreement, but does not separately assert that optional minutes field. Do not infer the field is present in every get_line_movement response; the endpoint example does not show it.
- The 115-match historical union is a synthetic planning fixture, not a measured cost for a real 30-event target schedule. Actual event selection and the provider's returned completeness can change the total. No API key/account was used or authorized in this run.

### Official schedule extraction status

The official Lega Serie A fixtures/results page was freshly opened, but its accessible page extraction returned no fixture data. It therefore cannot currently serve as a preserved independent schedule receipt. The earlier web-search listing is not a substitute for raw official schedule bytes plus SHA-256. Do not mark the independent fixture-schedule gate passed on that basis.


### PR #1257 — strict provider pregame metadata guard

- Draft [PR #1257](https://github.com/MaksimBlud/football-ai/pull/1257), stacked on #1255, HEAD 971e85d85ea0c6b9ad81c60d9865a4637b456745.
- It follows the current StrikerAPI timing guidance: when a movement row includes minutes_before_scheduled_start, the value must be finite and strictly positive; explicit null, zero, negative, boolean or string values fail. If is_pregame is present it must be boolean true, but it is never accepted as a substitute for captured_at being strictly before the independently supplied target kickoff and exact game.starts_at matching that kickoff.
- Because the get_line_movement response example currently documents captured_at but omits the optional minutes field, absence is counted and recorded rather than silently treated as provider-attested minutes. The strict timestamp cut remains mandatory.
- Exact-head push workflow [#51480533114](https://github.com/MaksimBlud/football-ai/actions/runs/51480533114) completed SUCCESS on HEAD 971e85d85ea0c6b9ad81c60d9865a4637b456745: Python 3.12 compile passed and 33 unittest cases passed. Tests are synthetic/offline; no StrikerAPI call or credit was used.
- #1257 remains Draft/Open/HUMAN-MERGE and depends on #1255. No model features, weights, medians, lambdas, frozen gates, production artifacts, outcomes, or schedules were changed.


## 2026-12-24 02:06 UTC — bounded official schedule transport, exact-head checks and current V2 blockers

### Fresh main and Original Forward order

- Fresh default-branch base remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this addendum is only on this documentation PR branch.
- Main `serie_a_v2_forward_capture.py` blob is `5db02cbd1367ed25b994b152acf371421859a014`. Its current `main()` still calls `fetch_saved_upcoming_serie_a_quotes()` at line 278 before `discover_archives()` at line 279. The functional source-before-quote repair is not on main.
- Main schedules remain enabled: Original Forward `8 8 * * *`, Current-Form Source Capture `50 5 * * *`, Current-Form Forward `18 8 * * *` (UTC). The main workflow files still expose Supabase credentials at job scope and retain unconditional `if: always()` artifact-upload steps. Root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the required safety hold before any new live capture.
- #1119 is Open/non-Draft, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; the last known checks are 8/8 PR-event workflows plus push shadow-test run #47703292966. No new #1119 CI was run in this iteration. It is not merged; HUMAN-MERGE only.
- On the #1240 branch, exact HEAD `8b631afc0bb038ce67ae16a4e391d4f1a53713c7`, the code now calls `discover_archives()` at line 1329 before the guarded `fetch_saved_upcoming_serie_a_quotes()` at line 1352 and discovers quote-capture run metadata before opening saved quote rows. This is the intended source-first repair, but #1240 is stacked on parent SHA `01832c296746897cb731a4270198f997ea05b29e`, not main; only two PR-event validations were returned and no push run was returned for that head. Do not claim it is deployed or fully validated.
- The latest scheduled Original Forward / Current-Form Forward runs found on the current main SHA remain #51371766116 and #51373238394. Their logs report 71 and 53 passing tests respectively, but both have zero eligible quotes and zero V2 diagnostic/shadow captures. No newer original-V2 scheduled run was returned for the current main SHA.

### Current SELECT-only Supabase state

A fresh query read only `public.odds_snapshots` timestamp/league/event metadata and enforced `snapshot_time_utc < commence_time_utc`; it selected no prices, scores, results, settlements or target outcomes:

- 3,966 total snapshot rows;
- 3,915 strict pre-kickoff rows across 327 event IDs;
- 51 rows at/after kickoff, excluded from the strict pre-match set;
- zero future-kickoff strict snapshots/events;
- latest strict snapshot: `2026-10-13 14:48:53.042620 UTC`.

The Security Advisor currently flags five public-schema tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No Supabase write, policy change or DDL was performed. These findings need a separate owner-approved policy design; enabling RLS without matching policies could break application access.

### Existing source and credit branches — do not duplicate

- [PR #1191](https://github.com/MaksimBlud/football-ai/pull/1191) remains Draft and stacked on #1189, HEAD `dfb15413a07354ec598ddb861789f5f8c2d23f41`. Its exact-head push and PR-event Frozen V2 Shadow Tests runs #50445931827 and #50445934213 succeeded. It is a filtered prior-day source branch, not permission to reuse the previously exposed Football-Data archive. Main artifact #17662213856 remains quarantined and was not downloaded/opened.
- [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) remains Draft/direct-main, HEAD `8b089a19c51325431df698318fb21e3ec906016d`. Exact-head push #51439918786 and seven PR-event checks (including offline planner #51439933916) succeeded. Its complete synthetic 30-target plan is **881 credits**, not 581: 581 historical-source credits plus 300 credits for 30 `get_line_movement` receipts, allocated 496 + 385 across two 500-credit free periods. It is a budget scenario only: zero provider calls, zero credits spent, and target fixture IDs / independent schedule discovery remain assumptions.
- [PR #1248](https://github.com/MaksimBlud/football-ai/pull/1248) and child [PR #1249](https://github.com/MaksimBlud/football-ai/pull/1249) remain Draft. The adapter path is synthetic/offline: 15 core features observed and four original card features left on unchanged frozen medians. It is not a real StrikerAPI feature run. No card-feature semantics or weights were changed.
- [PR #1252](https://github.com/MaksimBlud/football-ai/pull/1252) / #1253 remain manual-only private target-quote capture and transport work. No real StrikerAPI request or credit spend occurred.

### New exact-head V2 receipt chain

- [PR #1255](https://github.com/MaksimBlud/football-ai/pull/1255), HEAD `e31a475417e8a2cdb61ac8fdbbf0200ef99dc7ab`: exact-head push #51448017369 and PR #51448041311 succeeded; 28 quote-receipt regressions passed in each run.
- [PR #1256](https://github.com/MaksimBlud/football-ai/pull/1256), HEAD `eeaf928a401dfe9abd3c7718a88ee66fcacf93db`: exact-head push #51482727338 and PR #51482735449 succeeded; 18 offline timestamp-witness tests passed in each run. The witness stores only manifest hashes and public fixture identity. Provider `captured_at_utc` remains provider-asserted; no real witness comment or provider request was created.
- [PR #1257](https://github.com/MaksimBlud/football-ai/pull/1257), HEAD `eea3176a28cf7800b140704f03ce228dd04fd0b3`: exact-head push #51482731020 and PR #51482737498 succeeded; 33 offline pregame-metadata tests passed in each run. Missing optional `minutes_before_scheduled_start` is recorded, never treated as proof; `captured_at < kickoff` remains mandatory.
- [PR #1258](https://github.com/MaksimBlud/football-ai/pull/1258), HEAD `5daff1a21e623c82c36e85e2ea789a00d3650ef9`: exact-head push #51483247936 and PR #51483250246 succeeded. The GitHub runner downloaded the official Lega Serie A match-program PDF, verified SHA-256 `6d0fbd6722cad9e6f71da74818a4215ec5f2628c934a173fd8f2d1bbdd7a3fd7`, and parsed the ten matchday-17 fixtures. Target Cagliari–Genoa kickoff is `2027-01-02T11:30:00Z`. The receipt still correctly reports `server_time_attested=false` and `schedule_receipt_eligible_for_quote=false`; the PDF SHA is not yet in the private source manifest.
- New child [PR #1259](https://github.com/MaksimBlud/football-ai/pull/1259) is Draft, mergeable, and stacked directly on #1258 (base SHA `5daff1a21e623c82c36e85e2ea789a00d3650ef9`). Current exact HEAD is `3fbd5dcb00489d078b30eedfd7ac3c7c98307214`. It replaces `curl -fL` with a pinned-URL, no-redirect, HTTP-200, PDF-MIME, identity-encoding, 10-MB-bounded streaming downloader; Content-Length is checked when supplied and no PDF artifact is uploaded. The first implementation head `0c3f6298c859bddcad2c1b86497c1ebe182a4313` failed one empty-body regression; zero Content-Length handling and HTTPError closure were corrected before the current head. Final exact-head push #51487998040 and PR #51488005417 both succeeded, each running 20 tests. Both logs confirm exact HEAD, successful PDF download, the same pinned PDF SHA and ten fixtures. The receipt remains evaluation-ineligible and no target outcome was read.
- #1255–#1259 are all Draft/stacked research changes; none is merged. #1259 does not establish a private source-manifest binding, independent provider clock, or quote eligibility.

### Frozen original model and evaluation gate

The main frozen candidate file blob is `ac1303f6b096664983fbf52443bd0a381b23ba21`; its internal artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. It retains 3,799 training rows through 2026-06-30, exactly 19 features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, and `automatic_promotion=false`. The 160 prior-day historical feature-input rows are not the prospective primary evaluation cohort. The separate prospective evaluation gate remains **0/30**; no Brier/LogLoss comparison on an eligible independent sample exists.

No main mutation, PR merge, StrikerAPI request, The Odds API request, credit spend, Supabase write/DDL, target-outcome read, production `.pkl` change, original feature/weight/median/lambda change, threshold tuning, cron change, or other-agent setting change occurred in this iteration. HUMAN-MERGE only.


## 2026-12-24 03:00 UTC — official schedule/source witness sidecar

### New independent provenance PR

- New Draft [PR #1260](https://github.com/MaksimBlud/football-ai/pull/1260), branch research/v2-schedule-source-binding-20261224-run11, exact HEAD 5e13999d89079de608ac65e08ceaeffb4626f19f. It is stacked directly on #1259 HEAD 3fbd5dcb00489d078b30eedfd7ac3c7c98307214; the parent chain still requires #1256, #1258 and #1259 in order. No PR was merged.
- The new sidecar verifies the exact schedule-receipt JSON bytes SHA-256 and exact pinned official PDF bytes SHA-256, binds both to the exact private source-bundle manifest SHA-256 from the already verified SOURCE_BUNDLE witness, and posts a separate owner-authored GitHub witness comment. It does not mutate the immutable source bundle.
- It requires source witness < schedule-binding witness < every provider quote captured_at <= quote witness < target kickoff. Team names, provider game/team IDs and kickoff must agree. Comments must be owner-authored, exact-issue, unedited and re-read from GitHub.
- The module consumes quote timestamps only; it does not read odds/prices, statistics, scores or outcomes. The schedule receipt must continue to declare server_time_attested=false, schedule_receipt_eligible_for_quote=false and target_outcomes_read=false. The combined verifier always returns quote_receipt_eligible_for_evaluation=false; it cannot open the 30-event gate.
- Exact-head push run [#51496161964](https://github.com/MaksimBlud/football-ai/actions/runs/51496161964) and exact-head PR run [#51496177070](https://github.com/MaksimBlud/football-ai/actions/runs/51496177070) both completed SUCCESS on the exact HEAD above. Each compiled the provenance modules and passed all 22 offline tests. CI used synthetic receipt/witness data and a fake HTTP session; no live GitHub comment was created.
- No StrikerAPI or The Odds API request, no credit spend, no Supabase query/write/DDL for this PR, no public artifact, no target-outcome read, no production pickle change, and no V2 feature/weight/median/lambda/gate change occurred. No schedule, cron or other-agent setting changed.

### Current interpretation

The schedule PDF is now cryptographically bindable to an exact source-bundle manifest and can be independently timestamped as a sidecar, but this is still an offline-tested capability. No real private source bundle, real source witness comment, real schedule-binding comment, or real quote bundle exists. The existing public Football-Data-derived source artifact remains quarantined/inadmissible. Main still has the unsafe source/quote ordering and public artifact path described above; #1119 remains the root HUMAN-MERGE hold. Prospective evaluation remains 0/30, with no Brier/LogLoss evidence against the market.



## 2026-12-24 03:15 UTC — exact-head forward revalidation and current gates

### Source-first Original Forward PR

- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240) remains Draft and stacked on #1232. Its branch HEAD is now bf63fa0729755b184f681f1164771f64108913c8. Only .github/workflows/serie-a-frozen-v2-shadow-tests.yml was changed in this iteration: the existing offline push regression now also runs on the exact #1240 branch.
- The current #1240 code still calls require_v2_forward_access, discovers/validates source archives, discovers quote-capture receipts, and only then invokes the saved-upcoming-quote reader. The main workflow still has the old quote-before-source order; this fix is not on main.
- Exact-head push run [#51496782574](https://github.com/MaksimBlud/football-ai/actions/runs/51496782574) passed 404 V2/source/forward regression tests plus 53 rights/preflight tests. Exact-head PR run [#51496789686](https://github.com/MaksimBlud/football-ai/actions/runs/51496789686) passed the same 404 + 53 tests. H2H contract PR validation [#51496789722](https://github.com/MaksimBlud/football-ai/actions/runs/51496789722) passed 8 tests; this was contract validation only, not XGBoost inference or production use.
- No schedule/cron was changed. No provider request, quote read, Supabase write, production artifact change, target-outcome read, or merge occurred.

### Root default-deny HUMAN-MERGE hold

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, direct to main, non-Draft, mergeable=true, exact HEAD 2ad94f559a4e43a65379d9857d7c625e6908bf6f.
- Exact-head check history: all nine known statuses are successful, but this is not a fresh 9/9 revalidation. The shadow-tests PR-event run #47703315294 was rerun as attempt 2 on 2026-12-22 11:58 UTC; the other seven PR-event validations were attempt 1 on 2026-12-06, and the separate shadow-tests push run #47703292966 was attempt 1 on 2026-12-06. Revalidate the complete root-hold matrix before treating it as freshly CI-verified.
- The diff gates live V2 access off by default, scopes Supabase secrets to the required steps, and gates public source-artifact upload. Its regression tests assert the existing schedule remains unchanged. This is the highest-priority manual merge candidate before any further source capture; do not merge automatically.

### Fresh read-only Supabase pregame counts

- Across public.odds_snapshots: 3,966 rows / 327 events total; 3,915 rows / 327 events strictly before kickoff; 51 rows at or after kickoff excluded; zero future-kickoff strict-pregame rows. Latest strict-pregame snapshot: 2026-10-13 14:48:53 UTC.
- Serie A only: 625 rows / 63 events total; 620 strictly pregame rows / 63 events; five at-or-after-kickoff rows excluded; zero future-kickoff strict-pregame rows. No odds values, scores or outcomes were selected.
- Main's latest Original Forward and Current-Form Forward scheduled runs remain #51371766116 and #51373238394. Original Forward passed its 71 tests but saw zero quote rows and captured zero previews. Current-Form Forward passed 53 tests, observed 160 prior completed source events, but saw zero target quote rows and captured zero previews. Its upstream source capture uploaded a public raw-source artifact; that artifact remains quarantined and was not downloaded or opened. No target outcomes were read or scored in these forward runs.

### Evaluation and model integrity

- The main frozen candidate remains research/models/market_anchor_v2_serie_a_frozen_candidate.json with internal artifact SHA-256 a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, 3,799 training rows through 2026-06-30, exactly 19 features, 19 medians and a 20x2 weight matrix. active_lambda=0 and shadow_lambda=1 remain unchanged; historical stability remains failed; prospective evaluation remains 0/30.
- No real StrikerAPI request or credit spend occurred. The new schedule/source sidecar is offline-tested only. No Brier/LogLoss comparison or V2-over-market claim is available.



### 2026-12-24 — fresh runtime, pre-match storage and provider timing recheck

Fresh repository state:
- Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge was made.
- The current-main original workflow is `.github/workflows/serie-a-v2-forward-preview.yml` (blob `48ce3b0d8e31c4cf293b94500e9c320047311467`). Its existing daily schedule is the free read-only forward reader; the paid `Serie A Odds Snapshots` workflow remains a separate manual workflow. No schedule was changed.
- Current-main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` in `main()`. The integrated source-first implementation is only on PR #1240's stacked branch, not main.

Actual current-main Actions:
- Original Forward run [#51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116), 2026-12-23 15:41 UTC: all 71 tests passed; runtime report was `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, `supabase_writes=0`.
- Current-Form Source Capture [#51335358765](https://github.com/MaksimBlud/football-ai/actions/runs/51335358765), 2026-12-23 12:45 UTC: 160 prior-day completed rows admitted only as lagged feature inputs, 3,960 historical rows, 11 source files, candidate SHA unchanged, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and writes. Artifact #17662213856 has ZIP SHA-256 `c6ab92782bd53125160f7538491ade2382a75c2cb02f2091ba6b8e28b0ffb029`; its bytes were not opened.
- Current-Form Forward [#51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394), 2026-12-23 15:48 UTC: 53 tests passed; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, zero writes.

Fresh SELECT-only `public.odds_snapshots` aggregate:
- 3,915 strict pre-match rows across 327 events; 0 future events have any saved snapshot.
- Serie A: 620 strict rows / 63 events; latest strict snapshot remains 2026-10-13 14:48:53 UTC.
- Strict definition remains `snapshot_time_utc < created_at < commence_time_utc`. No odds values or outcome fields were selected.

Supabase security advisory (public schema only):
- RLS is disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`.
- This is a separate access-control risk, not a V2 data result. No DDL, grants, policies, or rows were changed. Enabling RLS without deliberate policies can block existing clients; other schemas were not inspected.
- Supabase's suggested enable-only SQL is recorded for owner review, not execution:
```sql
ALTER TABLE public.teams ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.match_statistics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.league_prediction_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.epl_ai_market_pair_ledger ENABLE ROW LEVEL SECURITY;
```

Provider documentation recheck:
- [StrikerAPI get_line_movement](https://strikerapi.com/docs/get-line-movement) currently documents 10 credits/call and latest-two-season free-plan history; its response field list documents `captured_at` but does not list `minutes_before_scheduled_start` or `is_pregame`.
- [StrikerAPI timing and rights](https://strikerapi.com/docs/timing-and-rights) says strict pregame rows require `minutes_before_scheduled_start > 0`; `is_pregame` alone is insufficient because it can remain true after scheduled kickoff when the sportsbook's actual start is later. It also says older final lines loaded after the match can have `captured_at=null`.
- PR #1257 therefore keeps `captured_at < scheduled kickoff` as the mandatory cut and validates provider timing fields only when present. Exact HEAD `eea3176a28cf7800b140704f03ce228dd04fd0b3`: push #51482731020 and PR #51482737498 both SUCCESS (offline tests only).
- PR #1260 exact HEAD `5e13999d89079de608ac65e08ceaeffb4626f19f`: push #51496161964 and PR #51496177070 SUCCESS; schedule/source witness tests are synthetic and no live schedule or provider request was made.
- PR #1261 exact HEAD `59ba7b4b2e4d80e25ada23a1370e3249fbb87843`: push #51504398798 and PR #51504406105 SUCCESS; only the three documented null placeholders on a scheduled fixture are accepted. It remains Draft on #1252.

The original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows through 2026-06-30, 19 features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability FAILED, and prospective target-outcome gate 0/30. No Brier/LogLoss superiority is established. No StrikerAPI request/key/credit use, paid API call, Supabase write/DDL, model inference/training/refit, production artifact change, target-outcome read, or PR merge occurred in this run.


## 2026-12-24 05:52 UTC — public source-artifact and exact CI chronology recheck

### New main-runtime finding: the daily public Football-Data source artifact is still being uploaded

- Fresh main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main workflow `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml` is blob `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`. It has a daily schedule `13 6 * * *`, reads `https://www.football-data.co.uk/mmz4281`, passes `artifacts/serie_a_v2_source_capture` as the raw-source directory, and unconditionally uploads that directory with the diagnostic JSON under `if: always()`.
- Actual main run [#51345758394](https://github.com/MaksimBlud/football-ai/actions/runs/51345758394), 2026-12-23 13:37 UTC, succeeded. Its log reports `history_rows=3800`, mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`, zero fully observed 19-feature rows, and no prospective/product eligibility. The upload step reports 11 files and created public-repository Actions artifact [#17667338322](https://github.com/MaksimBlud/football-ai/actions/runs/51345758394/artifacts/17667338322), 425,066 bytes, ZIP SHA-256 `3b2a704976456fafc1aac835c357fa3aeef249394d9cc2bdbb631e37d9191c70`, expiring 2027-03-23. The artifact bytes were not downloaded or opened; the workflow path and upload log establish that the raw-source directory was included.
- Main Original Forward run [#51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116), 2026-12-23 15:41 UTC, subsequently attested this exact artifact/run pair: `source_artifact_id=17667338322`, `source_run_id=51345758394`, SHA verified, 3,800 historical results and 10 pre-prospective source files. It still had `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, and `supabase_writes=0`. This is source-archive proof only, not a prospective prediction.
- The provider's current official [fair data usage notice](https://www.football-data.co.uk/contact.php) says the free files are intended for private individuals' personal betting and/or academic research, via manual download or at most light automated download (twice weekly maximum), and are not intended for commercial or AI data-training projects involving automated bots/scrapers. Main's daily automated workflow exceeds that stated automation cadence, and its raw-source directory is uploaded to a public repository artifact. Treat this Football-Data path/artifact as inadmissible for further V2 research; do not download/reuse it. The source-before-quote SHA does not cure source-rights or public-distribution concerns.
- The root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) changes this workflow so the live source fetch is disabled by default, Supabase credentials are step-scoped, and raw artifact upload is gated. It remains open and unmerged. Until HUMAN-MERGE, the existing daily main workflow remains active. Its next scheduled free diagnostic window is 2026-12-24 06:13 UTC; no schedule or repository setting was changed in this run.

### Root-hold CI chronology correction

- PR #1119 exact HEAD remains `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, based directly on current main.
- The nine known statuses are all SUCCESS, but only the frozen-shadow PR event was rerun on 2026-12-22 (run #47703315294, attempt 2). The other seven PR-event validations and the separate push run #47703292966 are still attempt 1 from 2026-12-06. Therefore do not describe the complete 9/9 matrix as freshly revalidated on Dec 22/24. The exact-head historical successes remain real; a complete fresh rerun is still desirable before manual merge.
- PR #1119 changes only the six V2 workflow hold files and two regression files. Its regression protects the existing schedule; no cron change is proposed.

### Source-first Original Forward exact-head confirmation

- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240) remains Draft/stacked on #1232, exact HEAD `bf63fa0729755b184f681f1164771f64108913c8`.
- Exact-head push #51496782574 and PR #51496789686 both completed SUCCESS on 2026-12-24 03:02 UTC. Their job steps ran the original restored V2 synthetic regression, provider-rights/private-artifact preflight, and frozen-candidate/production-model unchanged guard.
- Direct source inspection at this exact branch shows `require_v2_forward_access()` first, then `discover_archives()`, then `discover_quote_capture_runs()`; the Supabase quote reader is held inside a lazy `fetch_quotes()` closure and is invoked only by `capture_forward_with_source_preflight()` after the source/quote receipt preflight. Main still has the old quote-first order. No merge occurred.

### Fresh pre-match-only Supabase aggregate

A SELECT-only query used only `league,event_id,snapshot_time_utc,created_at,commence_time_utc`, requiring `snapshot_time_utc < created_at < commence_time_utc`:

- All leagues: 3,915 strict pre-match rows / 327 events; zero future-kickoff rows/events; latest strict snapshot `2026-10-13 14:48:53.042620 UTC`.
- Serie A: 620 strict pre-match rows / 63 events; zero future-kickoff rows/events; same latest snapshot.
- No odds values, scores, results, settlements, or target outcomes were selected.

### Frozen original candidate remains unchanged

- Candidate internal SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; file blob `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- 3,799 training rows through 2026-06-30; original 19 ordered features, 19 frozen medians, 20×2 weights; `active_lambda=0`, `shadow_residual_lambda=1`; historical stability gate FAILED; prospective outcome gate remains 0/30.
- No eligible independent Brier/LogLoss comparison exists. No model or production artifact changed.

No PR merge, main write, provider request, StrikerAPI credit spend, The Odds API request, Supabase write/DDL, protected target-outcome read, model inference/training/refit, production `.pkl` change, schedule change, or other-agent setting change occurred in this run.


## 2026-12-24 — Original V2 source/quote chain status (research-only)

**Fresh main at this check:** `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current main copy of this file is still `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and contains no 2026-12-23/24 V2 checkpoint; its latest explicit original-V2 recovery notes are from October. This continuity PR is therefore still needed; do not treat this unmerged document branch as main.

### Original candidate and gates

- Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Frozen contract remains 19 inputs and a 20×2 weight matrix; `active_lambda=0` remains the market fallback and `shadow_lambda=1` remains research-only.
- Historical stability gate remains FAILED; prospective primary-completed-event gate remains 0/30. No protected target outcomes were read. No Brier/LogLoss comparison or V2-over-market claim is permitted.
- No weights, medians, scaler, feature order, production .pkl, Supabase rows/schema, or promotion state changed.

### Fresh read-only pre-match data checks

- Supabase Serie A `odds_snapshots`: 625 rows; 620 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 63 unique events; latest qualifying snapshot is `2026-10-13T14:48:53Z`; zero currently-future strict rows.
- Serie A 2026/27 fixture metadata only: 163 rows normalize to 160 unique fixtures after the already-existing Atalanta/Atalanta BC alias rule; 3 rows are alias duplicates. No score, result, goals, settlement or target outcome columns were selected.
- The Current-Form Forward run independently reported 160 current-season feature-input rows, 3,960 historical match rows and a verified source parent, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and zero production/Supabase writes. This is input-provenance evidence, not a model run or quality evaluation.

### Latest original-V2 Actions and the public-artifact blocker

As checked by 2026-12-24 08:20 UTC, the four relevant daily workflows were still enabled but no 2026-12-24 scheduled run was visible:

- Current-Form Source Capture: cron `50 5 * * *`; last run #51335358765, 2026-12-23 12:44:32Z. Artifact #17662213856, 445,431 bytes, expires 2027-03-23.
- Free Real-Quote Diagnostic: cron `13 6 * * *`; last run #51345758394, 2026-12-23 13:37:29Z. Artifact #17667338322, 425,066 bytes, expires 2027-03-23.
- Original Forward-Only Preview: cron `8 8 * * *`; last run #51371766116, 2026-12-23 15:41:10Z. Exact log summary: `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `supabase_writes=0`, `paid_provider_calls=0`.
- Current-Form Forward-Only Preview: cron `18 8 * * *`; last run #51373238394, 2026-12-23 15:48:03Z. Exact log summary: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `production_or_supabase_writes=0`.

The two source/diagnostic artifacts are public GitHub Actions artifacts and were not downloaded in this audit. Their workflow configuration includes raw source files; this is not an acceptable long-term private source store. **PR #1119** remains the default-deny root-hold for all six affected workflows plus regression tests. It is open, non-Draft, mergeable, head `2ad94f559a4e43a65379d9857d7c625e6908bf6f` on this exact main. Its eight current PR-event checks did complete SUCCESS on 2026-12-24 in run #47703315333, but the inspected restore job checked out synthetic merge commit `9523ff7561f9c8e1a3747a326e4263be3279587c` (merge of PR head `2ad94f559a4e43a65379d9857d7c625e6908bf6f` into main `84c9f61e0750e73d052a600b201c04a912edb5ae`), not the source branch HEAD. The separate branch-push run #47703292966 is still dated 2026-12-06. Therefore #1119 does **not** yet have fresh exact-source-HEAD CI; rerun the branch-push workflow on the exact head before treating it as fully revalidated for HUMAN-MERGE. Do not merge automatically and do not alter any schedules.

### StrikerAPI free-plan limits and rights

Official documentation checked 2026-12-24:

- `get_line_movement`: 10 credits per target match; free allowance 500 credits/month (50 calls), latest two seasons; each snapshot supplies a capture timestamp and provider game identity. Strict admissibility remains `captured_at < scheduled_kickoff`, not `is_pregame` alone.
- `get_game`: 5 credits per match; up to 10 match IDs per batch, but each match still costs 5 credits; free allowance therefore covers at most 100 match details/month.
- Provider terms allow internal storage, research, backtesting and training while the account remains open, but do not allow redistribution of raw odds/lines as a bulk feed, export or dataset. The capture path must keep raw bytes owner-only and publish hashes/identity only.
- Thirty prospective quote captures cost 300 credits, leaving 200 credits (40 match-detail records) for historical feature inputs that month. Rebuilding 3,799 match records via `get_game` would cost 18,995 credits, roughly 38 monthly free allowances; do not rebuild the frozen training set from this free plan.
- The `red_cards` field appears in an example payload but is absent from the formal `get_game` response field list. Do not map the four frozen card features from an undocumented or semantically unverified field; retain the original frozen medians until exact field semantics are established.
- No StrikerAPI requests were made in this cycle; credits spent remain zero.

### New CI-confirmed research PR

**PR #1263** is a Draft stacked on **PR #1260** (which itself depends on the earlier private-source and GitHub timestamp witness chain). Current head: `621f8f9247279e6d2344c670dbe06deb27ad4662`.

- Push CI #51543963051: PASS.
- Exact-head PR checks #51543973501 and #51543973408: PASS.
- It restricts scheduled null outcome placeholders to the three exact documented paths, projects actual provider home/away names, and compares actual provider game/team IDs, names and kickoff to the source witness and pinned official schedule.
- Its manual-only wrapper verifies source and schedule comments before any provider request, re-parses the pinned PDF, and publishes only a private quote-bundle SHA after the full time-order check.
- CI uses fake sessions only; no provider credentials, live API calls, cron, Supabase writes or target outcomes. `quote_receipt_eligible_for_evaluation=false` remains binding.

PR #1262 remains open and mergeable on main; its eight exact-head checks pass and it pins the three real Atalanta alias collisions as a regression test. PR #1225 is the continuity-document update containing this section; keep it separate from main until the owner performs HUMAN-MERGE.

### Safety ledger for this cycle

- Main changes/merges: 0.
- Supabase writes/DDL: 0.
- The Odds API calls/paid cron: 0.
- StrikerAPI calls/credits: 0.
- Production .pkl or frozen V2 contract changes: 0.
- Protected 2026/27 target outcomes read: 0.
- Forecasts, bets, promotion: 0.
- Schedules and other agents' settings changed: 0.


## 2026-12-24 08:53 UTC — StrikerAPI schema and point-in-time timing recheck

Official StrikerAPI documentation was re-read on 2026-12-24. This is a documentation/schema audit only; no provider request, key use, or credit spend occurred.

- `get_game` costs 5 credits per match; `game_ids` accepts up to 10 matches per request but each held match is charged at the same per-match rate. The free plan covers the latest two seasons.
- The current formal `get_game` response-field list documents `team_stats[].yellow_cards`, but does **not** list `team_stats[].red_cards`. The example JSON includes both fields. This is a schema discrepancy, not proof that red cards are a supported stable field.
- The provider does not document how a second yellow is counted in the team-level yellow total relative to the original Football-Data `HY/AY` definition. Therefore the current adapter policy remains conservative: do not consume either provider card field yet; keep all four original card inputs missing and use only the unchanged frozen V2 medians. Do not zero-fill or change the 19-feature contract.
- `get_game` responses also contain game score/result, key events and odds. The history adapter must continue emitting only the explicitly allowed historical goals/corners and identity fields; raw response bytes remain private and SHA-verified, and target outcomes/odds/key events must not flow into the feature or quote projection.
- The provider states that records can be corrected in place and generally have no full revision history. Since December 2026, soccer final-score and team-counting-stat changes are exposed through `get_game_revisions`. Preserve the exact raw response bytes, capture time, provider `updated_at` and SHA at capture; do not treat a later response as the same historical snapshot.
- For odds, `captured_at=null` can mean a final pre-game line was imported after kickoff; it is not point-in-time evidence. A strict pre-scheduled-start filter is `minutes_before_scheduled_start > 0`; `is_pregame` alone is too permissive because a book may continue accepting bets after scheduled kickoff. The quote validator must still require exact fixture identity and a captured timestamp strictly before the independently attested scheduled kickoff.
- The provider says each sportsbook's lines are refreshed hourly for games in the next four days. This describes provider freshness, not a guarantee of a quote for a particular target.

Official references checked:
- https://strikerapi.com/docs/get-game
- https://strikerapi.com/docs/get-line-movement
- https://strikerapi.com/docs/timing-and-rights
- https://strikerapi.com/docs/usage-rights
- https://strikerapi.com/corrections

Fresh runtime note at 2026-12-24 08:53 UTC: the four main-branch Original V2 source/forward workflow definitions remain enabled. The latest 100 Actions runs contain no 2026-12-24 run for the Original Forward-Only Preview, Current-Form Source Capture, Current-Form Forward-Only Preview, or Free Real-Quote Diagnostic. The 2026-12-24 06:40 UTC `Multi-Market V2 Cycle` run is a different workflow and is not evidence of an original `MARKET_ANCHOR_1X2_V2` capture or forecast. No workflow was dispatched or rescheduled.

Fresh read-only Supabase pre-match aggregate at 2026-12-24 08:53 UTC:
- 3,966 total `odds_snapshots` rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 327 unique events.
- Zero strict pre-match rows/events have a future kickoff.
- Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- The aggregate selected only event identity, league and timestamp metadata; no prices, scores, results, settlements or target outcomes.

No StrikerAPI calls/credits, paid provider calls, Supabase writes/DDL, model inference, production artifact changes, target-outcome reads, merges, main writes, schedule changes or other-agent setting changes occurred.


---

## 2026-12-24 10:27 UTC — exact-head private-capture CI and fresh runtime audit

### Fresh main and reader-order confirmation

- `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; it is not protected by a GitHub branch-protection rule (`protected=false`). No main update or merge occurred.
- Fresh main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still reads `fetch_saved_upcoming_serie_a_quotes(...)` before `discover_archives(...)`. The reader is still quote-first on main.
- [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240) remains Draft and stacked on #1232; its exact-head source-first implementation remains off main.

### Real main-branch runtime — historical inputs verified, no forecasts

- Original Forward [run #51371766116](https://github.com/MaksimBlud/football-ai/actions/runs/51371766116) completed successfully but reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`. It verified source artifact #17667338322, 3,800 historical rows and 10 pre-prospective source files; it did not create a forecast.
- Current-Form Forward [run #51373238394](https://github.com/MaksimBlud/football-ai/actions/runs/51373238394) completed successfully and verified source artifact #17662213856 from source run #51335358765: 3,960 historical rows, 160 current-season history rows, 10 old-season files and 11 source files total. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `target_outcome_evaluation_gate_open=false`, and `supabase_writes=0`.
- The source-capture workflow on main still uploads the raw source directory as an Actions artifact. The raw artifact was not downloaded or opened in this cycle. Root default-deny PR #1119 remains the required manual safety hold before repeating this public Football-Data path.

### Fresh read-only Supabase metadata

- `public.odds_snapshots`: 3,966 total; 3,915 strict pre-match rows; 327 unique events; zero future strict pre-match events. Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- Strict predicate used only timestamp fields: `snapshot_time_utc < created_at < commence_time_utc`. No odds values or outcomes were selected.
- `public.league_finished_results`, `SERIE_A`, season `2026-2027`: 163 metadata rows and 160 unique fixture identities after the existing V2-only `Atalanta BC → Atalanta` alias. Query selected no score/result/settlement fields. This is the feature-input gate, not the prospective target-outcome gate.
- The separate prospective evaluation gate remains 0/30; no protected target outcomes were read.

### New child PRs #1267 and #1268 — batch identity and exact-head CI

- [PR #1267](https://github.com/MaksimBlud/football-ai/pull/1267) is Draft, stacked on #1247 at exact parent HEAD `8215359a777e13a6696ceae8e2fc67d99cdc9f32`. It adds a regression that grouped `get_game` projections preserve source-bound home/away team names. Exact source-head push #51563694171 passed on `28fb235f8b624bbff2a99a94e38dc5a0cb810590`.
- Its first PR-event run #51564717696 passed but checked out GitHub's synthetic merge SHA `52e230119e178973697624a790223c8330560267`, not the source head. This was recorded explicitly; it is not counted as exact-head PR evidence.
- [PR #1268](https://github.com/MaksimBlud/football-ai/pull/1268) is Draft, stacked on #1267. It changes only the private-capture validation workflow: checkout and assert the exact `pull_request.head.sha`, compare the no-`.pkl` guard to the exact PR base SHA, and disable persisted checkout credentials.
- Exact HEAD `bd9f0ed0af9e276aba19e9db7d87c4813ab6379a`: push [#51565121359](https://github.com/MaksimBlud/football-ai/actions/runs/51565121359) and PR [#51565132871](https://github.com/MaksimBlud/football-ai/actions/runs/51565132871) both SUCCESS. The PR job printed the exact HEAD, passed 30 private-capture tests and 74 prequote-validator tests, and passed the production `.pkl` guard.
- Merge order must respect the stack: #1247 → #1267 → #1268. Do not merge a child independently.

### StrikerAPI documentation and source compatibility

- Current official `get_game` docs: 5 credits per match, up to 10 match IDs per call, free plan covers the latest two seasons; the formal `team_stats` field list documents `yellow_cards` but not `red_cards`, although the example JSON contains a `red_cards` key. Keep all four original card features on frozen median imputation until the provider's red-card and second-yellow semantics are independently reconciled. [get_game](https://strikerapi.com/docs/get-game).
- Official usage rights allow storing pulled data and using derived values for research, backtesting and training while the account remains open; raw dataset/feed/API redistribution is not allowed. [Usage rights](https://strikerapi.com/docs/usage-rights).
- No StrikerAPI connector/key was available in this cycle; no provider request or credit spend occurred.

### Current direct-main PR status

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, direct-main, mergeable, non-Draft; its 8 PR checks are successful but last recorded on 2026-12-06 and need a fresh run before manual merge. Its patch defaults live access off, scopes secrets to gated steps, gates raw artifact uploads, pins Actions, and tests the existing cron strings; it does not change schedules.
- [#1262](https://github.com/MaksimBlud/football-ai/pull/1262) remains open, direct-main, non-Draft; exact-head PR matrix 8/8 PASS.
- This continuity refresh PR #1225 remains open, direct-main, non-Draft; six core project checks PASS on its current head. An unrelated La Liga workflow also passed but is not V2 evidence.

### Safety for this cycle

No provider requests, API-key reads, credit spend, The Odds API calls, Supabase writes/DDL, target-outcome reads, production `.pkl` changes, frozen model/feature/weight/lambda changes, schedule changes, main changes, merges, bets or promotions occurred.

## 2026-12-24 12:51 UTC — scheduled current-form source capture completed; public artifact remains inadmissible

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Scheduled Current-Form Source Capture run [#51588557579](https://github.com/MaksimBlud/football-ai/actions/runs/51588557579) completed SUCCESS at 2026-12-24 12:51:04 UTC on that exact main SHA.
- Exact job log: source-integrity/feature-input tests **19 passed**; capture summary reports frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 10 historical-season CSVs plus one current-season CSV, **160** prior-day 2026/27 completed feature-source rows/identities, feature-source gate passed, `paid_provider_calls=0`, `supabase_writes=0`, and `target_outcomes_scored=false`. This is a real source-capture run, not a quote, forecast, inference, or model-quality evaluation.
- GitHub Actions uploaded public artifact [#17769705489](https://github.com/MaksimBlud/football-ai/actions/runs/51588557579/artifacts/17769705489), 445,433 bytes, ZIP SHA-256 `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605`, created 12:51:00 UTC, expires 2027-03-24. The artifact was **not downloaded or opened**. The workflow path uploads the raw source directory; because this is a public repository artifact and the Football-Data source rights/cadence are not suitable for this AI-training path, do **not** use or redistribute this artifact for V2 research. A source ZIP digest proves artifact bytes, not provider authorization or point-in-time validity.
- The 160-row feature-source gate is distinct from the 30-primary-completed-event prospective outcome gate. No target quote was matched to this source capture, no V2 shadow forecast was created, and no target outcome was evaluated. Do not count this run toward the 30 prospective predictions.
- Root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open/unmerged. The scheduled run demonstrates that the main workflow still executes and uploads a public raw artifact until the owner manually merges the hold. Do not merge automatically, delete artifacts, change schedules, or dispatch another capture.
- Fresh read-only Supabase `odds_snapshots` aggregate at 12:48 UTC still reports 3,966 total rows, 3,915 strict pre-match rows across 327 events, 51 created at/after kickoff, zero future strict pre-match rows, and latest strict snapshot `2026-10-13 14:48:53.042620 UTC`. Query selected timestamps/identity aggregates only; no prices, scores, results, settlements, or target outcomes.
- No StrikerAPI request/key/credit use, The Odds API request, Supabase write/DDL, production artifact change, main write/merge, model inference/refit, schedule change, or other-agent setting change occurred.

## 2026-12-24 12:52 UTC — source artifact verified by current-form forward; no quote or V2 forecast

- Follow-on [Current-Form Forward-Only Preview run #51588729670](https://github.com/MaksimBlud/football-ai/actions/runs/51588729670) completed SUCCESS on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, triggered by the successful scheduled source-capture workflow_run.
- Exact job log: **53 tests passed**. It independently verified the just-created source artifact #17769705489 against parent source run #51588557579, exact main SHA, workflow path, source ZIP digest `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605`, candidate SHA, and capture/parent times. The source was 54 seconds old at verification; `fresh_for_new_quote=true` is a source-freshness statement, not proof that a quote existed.
- The actual preview summary reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `target_outcome_evaluation_gate_open=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Thus no V2 prediction or model-quality observation was generated.
- The workflow uploaded preview artifact #17768553403, 446,634 bytes, ZIP SHA-256 `944db4b665ea9ae18e03fa91868ad9a5a5892a3173c50ba464c9f4cbaea9fcc9`, created 12:51:58 UTC, expires 2027-03-24. It was not downloaded/opened. The artifact includes the preview and source files used; the public Actions-artifact path remains inadmissible for private V2 source storage.
- This successful current-form run does not fix the original `serie_a_v2_forward_capture.py` main call order (still quote-first) and is not an Original Forward prediction. Source-first Original Forward remains off-main in stacked Draft #1240.
- The separate 30-primary-completed-event prospective outcome gate remains 0/30. The 160-row feature-input gate does not authorize outcome evaluation or count as 30 prospective forecasts.


## 2026-12-24 13:43 UTC — latest main diagnostic, public artifact recurrence, and source-rights hold

### Fresh main runtime: public-only diagnostic still has no admissible quote

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no merge or main update occurred.
- Free Real-Quote Diagnostic [run #51597173529](https://github.com/MaksimBlud/football-ai/actions/runs/51597173529) completed SUCCESS on that exact main SHA at 2026-12-24 13:43:32 UTC. Its exact job log reports **53 tests passed**, 10 public HTTP source requests, 3,800 historical rows, 19-feature contract, `quoted_fixtures=0`, `diagnostic_scored=0`, `feature_rows_with_all_19_observed=0`, `mode=RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`, 0 paid-provider requests, and 0 Supabase writes. With no quotes, this run generated no feature row, V2 forecast, or quality observation.
- The workflow uploaded artifact [#17771828272](https://github.com/MaksimBlud/football-ai/actions/runs/51597173529/artifacts/17771828272), 425,066 bytes, SHA-256 `9c762bf47bce04a464f310d5f83451c3bcd54fe0e351062548bfa0be8b0b22ff`, created 13:43:32 UTC, expires 2027-03-24. The workflow path includes `artifacts/serie_a_v2_source_capture/`; the artifact was **not downloaded or opened**. It is a public-repository Actions artifact, so do not treat it as private source storage or reuse/redistribute its raw CSVs.
- GitHub's current artifact documentation says the artifact endpoint is available to anyone with repository read access; this repository is public. See https://docs.github.com/en/rest/actions/artifacts.

### Source-first distinction: current-form path versus original forward path

- Current-Form Source Capture [run #51588557579](https://github.com/MaksimBlud/football-ai/actions/runs/51588557579) succeeded at 12:51 UTC on main: 19 tests passed; ten frozen historical CSVs plus one 2026/27 current-season CSV; 160 completed prior-day current-season rows; candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 0 paid calls, 0 Supabase writes, no target-outcome scoring. Its public source artifact #17769705489 has ZIP SHA-256 `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605`.
- Current-Form Forward-Only [run #51588729670](https://github.com/MaksimBlud/football-ai/actions/runs/51588729670) succeeded at 12:52 UTC with 53 tests passed. It verified the exact source artifact, parent workflow path/run, main SHA, source SHA and timestamps before reading saved quotes. The source was 54 seconds old; `fresh_for_new_quote=true` describes source freshness only. Actual output: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, evaluation gate closed, 0 writes. No forecast was generated.
- This current-form forward reader is source-first on main: it discovers and verifies the source archive before calling `fetch_saved_upcoming_serie_a_quotes`. By contrast, the separate original `serie_a_v2_forward_capture.py` on main remains quote-first (`fetch_saved_upcoming_serie_a_quotes` before `discover_archives`). The source-first original-forward implementation remains off-main in Draft [PR #1240](https://github.com/MaksimBlud/football-ai/pull/1240), stacked on #1232 and #1222.

### Rights and live-access hold

- Football-Data's official fair-use notice, checked 2026-12-24, limits free automated downloads to at most twice per week for private/personal or academic research and says the files are not intended for commercial or AI data-training projects. See https://football-data.co.uk/contact.php and https://football-data.co.uk/data.php.
- The current V2 source/diagnostic workflows are scheduled daily and upload raw CSV bytes into public Actions artifacts. This exceeds the stated automated-download cadence and is not an authorized AI-training source. Do not use these captures to retrain, tune, select, or validate the frozen V2 candidate; do not download or redistribute the public raw artifacts.
- Root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, direct-main, non-Draft and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. Fresh exact-head PR CI on 2026-12-24 10:59–11:00 UTC passed **8/8** workflows; the separate push run also succeeded. Its patch sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, gates external reads and every source/report artifact upload across the original and current-form V2 workflows, scopes Supabase credentials only to gated steps, pins the Actions and disables persisted checkout credentials. It preserves all existing cron strings. This is a temporary safety hold, not a model change. HUMAN-MERGE applies; do not merge automatically.
- The successful 13:43 diagnostic run proves the hold is not yet on main. Until the owner manually merges #1119, the existing main workflow remains capable of making another daily public source request and uploading another raw-source artifact. Do not dispatch or rerun it.

### Fresh read-only Supabase aggregates (2026-12-24)

- Across `public.odds_snapshots`: 3,966 rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 327 unique strict pre-match events; 51 rows were persisted at/after kickoff; latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- Serie A subset: 625 rows; 620 strict pre-match rows; 63 unique strict pre-match events.
- Serie A 2026/27 feature-input metadata: 163 raw unique fixture identities, 160 after the V2-only `Atalanta BC -> Atalanta` normalization; first/last dates 2026-08-22 to 2026-12-20. The query selected only `match_date, home_team, away_team`; no score, result, settlement, or target-outcome columns were read.
- These metadata and feature-source counts are not prospective forecast counts. The separate target-outcome evaluation gate remains **0/30**. No target outcomes were read.

### StrikerAPI revision-schema correction

- Current official [get_game_revisions](https://strikerapi.com/docs/get-game-revisions) page documents score/status `revisions[]` and a `player_id` parameter for player `stat_changes`; its page-level response-field list does not enumerate `stat_changes[]`. The current official [OpenAPI schema](https://mcp.strikerapi.com/openapi.json) **does** explicitly define `stat_changes[]` items with `game_id`, `league`, `scope` (`player` or `team`), `player_id`, `player_name`, `team`, `stat`, `old_value`, `new_value`, `seen_at`, `changed_between_loads=true`, and `note`. This confirms schema-level team scope; it is not merely a hypothesized shape.
- The current [timing-and-rights](https://strikerapi.com/docs/timing-and-rights) page says that, since December 2026, the soccer revision log also records team/player counting-stat changes. Treat the generic `field` values as provider-defined until a real authorized response is inspected; do not code against an undocumented nested schema.
- `get_game_revisions` costs 2 credits and `get_changes_since` costs 1 credit. No StrikerAPI key/connector was available in this cycle; no provider request or credits were used.

### Safety and interpretation

No target-outcome reads, paid-provider calls, StrikerAPI calls, Supabase writes/DDL, production `.pkl` changes, frozen feature/weight/lambda changes, merges, main writes, schedule changes, bets, or promotions occurred. The current-form source/forward runs prove source archive integrity and source-before-quote readiness only; they do not prove an admissible quote or a V2 forecast. The original candidate's superiority over market remains untested and unproven.


## 2026-12-24 14:02 UTC — free-source compatibility audit for the frozen 19-feature contract

### OpenFootball CC0: permissive licence, insufficient point-in-time identity coverage

- Public repository: https://github.com/openfootball/football.json, branch `master`, current file `2026-27/it.1.json`, blob `6b8e10596db7df51f98cd81bb4ea03304e784a1f`. Its `LICENSE.md` is CC0 1.0, blob `670154e3538863b2d9891fd5483160fbdfc89164`; this permits reuse, including derivative research.
- The repository README says the latest-season JSON is refreshed daily from upstream Football.TXT, but the upstream Football.TXT sources are not themselves automatically updated: https://github.com/openfootball/football.json/blob/master/README.md.
- Metadata-only comparison against the 160 existing Serie A 2026/27 feature-input identities used dates and home/away team names only; no score or result fields were read. After a temporary comparison-only 20-team name mapping and the existing V2 `Atalanta BC -> Atalanta` normalization, only **136/160** fixture identities matched exactly. The other **24/160** home/away pairs existed in OpenFootball but their dates differed by 1–2 days. No mapping was committed and no date was silently corrected.
- Therefore this CC0 source is a possible source of historical points only after a separately verified date/identity map; it is **not** a safe drop-in source for the current 2026/27 rolling features. Its 24 date mismatches could reorder last-5/last-10 histories and cause leakage. Do not use it for V2 features until an authoritative point-in-time fixture identity resolves each mismatch.

### StrikerAPI free endpoints: useful, but not a full replacement without missing-feature disclosure

- Current official [get_team_stats](https://strikerapi.com/docs/get-team-stats) costs 5 credits/call, supports `league`, `season`, `last`, and `venue`, and returns per-match averages including goals for/against, corners, yellow cards and red_cards_total. The response schema does not expose `corners_against` or per-match game IDs; its method description says averages cover final matches across league and cup stages. Do not assume it exactly reproduces the original league-only per-match builder without a real response and sample-count/competition audit.
- Current official [get_game](https://strikerapi.com/docs/get-game) costs 5 credits per match, accepts up to 10 `game_ids` in one request, and returns match-level goals/corners and a documented `yellow_cards` field. The example contains `red_cards`, but the formal `team_stats[]` field list does not document it. The existing private validator correctly keeps yellow/red card fields unused until their second-yellow and cross-source HY/AY/HR/AR semantics are verified.
- A full last-10 window for 20 Serie A clubs represents about 100 unique matches. At 5 credits each, `get_game` consumes 500 credits; a `list_games` lookup costs another 2 credits. The current 500-credit monthly free allowance therefore does not cover that entire one-month capture plus discovery. This is a planning calculation only; no call was made.
- The free `get_team_stats` endpoint could reduce the call budget, but it does not supply all 19 original inputs (notably corners against), and its aggregation semantics must be checked before using it. Frozen median imputation may only be applied by the original V2 pipeline; no new imputation or feature definition is authorized.
- StrikerAPI's current usage-rights page explicitly permits storing pulled data and using derived values for research/backtesting/model training on the free plan while the account is open, but prohibits redistributing raw datasets/feeds/odds. See https://strikerapi.com/docs/usage-rights. No key/connector or authorized real response was available here; no credits were spent.

### Alternative ruled out: football-data.org free tier

- The official pricing page lists the free tier as delayed scores, fixtures, schedules and tables. Corners/cards and other deep match statistics are a paid Statistic Add-On (€15/month) on top of a paid regular plan; the free tier therefore cannot supply the frozen 19-feature source. See https://www.football-data.org/pricing.
- No provider request was made and no model/source contract was changed.

### Binding source decision

For the frozen V2 candidate, keep the current result:
- Football-Data CSV: do not use for automated daily collection or AI training under its current fair-use notice.
- OpenFootball CC0: results-only fallback; current 2026/27 date identity coverage is insufficient for the feature builder.
- StrikerAPI: best documented research-rights candidate, but a real authorized response and exact 19-feature compatibility proof are still missing.
- Until an admissible source is available, no V2 feature row, quote-linked forecast, or prospective quality observation may be claimed.


## 2026-12-24 14:53 UTC — exact-main V2 runtime, private-source hold and provider-schema recheck

### Main and frozen candidate
- Fresh main branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main write or merge occurred.
- The main `PROJECT_CONTINUITY.md` still ends at the 2026-10-10 WEBSITE_MOBILE_MATCH_CARDS_V1 checkpoint (main file blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`, 6,152 lines); this open documentation PR is the current evidence refresh.
- Re-read `research/models/market_anchor_v2_serie_a_frozen_candidate.json` on main: blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, embedded artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows through 2026-06-30, exact 19 feature names, 19 medians, 19 scaler means/scales, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability false, automatic promotion false, protected 2026/27 outcomes unused. No candidate/model file changed.

### Exact main-branch V2 Actions evidence
- Current-Form Source Capture [run 51588557579](https://github.com/MaksimBlud/football-ai/actions/runs/51588557579), 2026-12-24 12:50:04–12:51:04 UTC: **19 tests passed**; 160 prior-day current-season fixture rows, 10 old-season CSVs plus one current-season CSV, candidate SHA matched, zero paid calls and zero Supabase writes. It uploaded 12 files to public artifact **17769705489**, 445,433 bytes, ZIP SHA-256 `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605`. Artifact bytes were not downloaded or opened.
- Current-Form Forward Preview [run 51588729670](https://github.com/MaksimBlud/football-ai/actions/runs/51588729670), 12:51:07–12:52:02 UTC: **53 tests passed**; source parent run and exact archive SHA verified, source age 54 seconds at verification. Actual output: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes read/scored false, zero paid calls and zero production/Supabase writes. It uploaded two files to public artifact **17768553403**, 446,634 bytes, ZIP SHA-256 `944db4b665ea9ae18e03fa91868ad9a5a5892a3173c50ba464c9f4cbaea9fcc9`. Artifact bytes were not downloaded or opened.
- Free Real-Quote Diagnostic [run 51597173529](https://github.com/MaksimBlud/football-ai/actions/runs/51597173529), 13:42:51–13:43:33 UTC: **53 tests passed**; `diagnostic_scored=0`, `feature_count=19`, `history_rows=3800`, `no_bet=true`. The workflow uploaded 11 files to public artifact **17771828272**, 425,066 bytes, ZIP SHA-256 `9c762bf47bce04a464f310d5f83451c3bcd54fe0e351062548bfa0be8b0b22ff`. Artifact bytes were not downloaded or opened.
- These are real successful jobs, but not a new admissible quote or forecast. Public raw-source artifacts remain a rights/privacy blocker; do not treat these public ZIPs as private source storage.

### Root default-deny PR #1119
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, mergeable, directly based on main. Exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; base `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Its eight PR-event checks were freshly re-run on 2026-12-24 10:58:54–11:00:16 UTC and all completed SUCCESS on that exact HEAD, including the frozen V2 suite and recovery validation. The separate push run is still the original 2026-12-06 run; do not call the push matrix fresh.
- Diff scope is six V2 workflows plus two hold regression files. The branch sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` and conditionally blocks data capture and artifact upload in the free diagnostic, original forward, current-form source capture, current-form forward preview, and recovery workflow. Existing cron expressions are preserved. It is not merged; HUMAN-MERGE only.
- Main still runs the scheduled public source path until this root hold is manually merged. No schedule was changed in this run.

### Read-only Supabase pre-match timing audit
A new SELECT queried only `league`, `event_id`, `snapshot_time_utc`, `created_at`, and `commence_time_utc` from `public.odds_snapshots`; it did not select prices, scores, results, probabilities or settlement fields.

- All leagues: **3,966** rows; **3,915** satisfy `snapshot_time_utc < created_at < commence_time_utc`; **327** distinct strict pre-match events.
- `snapshot_time_utc >= created_at`: **0** rows.
- `created_at >= commence_time_utc`: **51** rows (not strict pre-match).
- Serie A: 625 total / 620 strict rows / 63 strict events; latest strict pre-match snapshot `2026-10-13 14:48:53.042620 UTC`.
- No newer strict Serie A quote exists in this table. No target result table was queried.

### StrikerAPI official-schema correction — supersedes older notes above
- Current [get_game_revisions](https://strikerapi.com/docs/get-game-revisions) page describes score/status `revisions[]` and a `player_id` selector for player `stat_changes`, but its page-level response-field list does not enumerate that array. The current official [OpenAPI schema](https://mcp.strikerapi.com/openapi.json) explicitly defines `stat_changes[]` with `scope=player|team`, `team`, `stat`, `old_value`, `new_value`, `seen_at`, and `changed_between_loads=true` (plus game/player identity and note fields). This confirms a team-scope response schema.
- The endpoint request schema has no `team_id` selector, while the [Data Timing and Rights](https://strikerapi.com/docs/timing-and-rights) prose says player and team counting-stat changes are logged. The [Usage Rights](https://strikerapi.com/docs/usage-rights) page explicitly answers **No** to “Do you keep a revision history?” The documented `stat_changes[]` therefore must be treated as a limited between-load change signal, not a complete revision history or guaranteed provider-first-seen history. Team-scope retrieval behavior for `game_id`/`since`, live response completeness, and exact field semantics remain unverified. Do not substitute this feed for preserving original raw bytes and SHA.
- Current [get_game](https://strikerapi.com/docs/get-game) formally lists `team_stats[].yellow_cards`; the example JSON also contains `red_cards`, but the formal `team_stats[]` field list does not enumerate it.
- Current [get_team_stats](https://strikerapi.com/docs/get-team-stats) formally lists `yellow_cards` and `red_cards_total`, but exposes only `corners` (not `corners_against`) and its method states averages cover all final league **and cup** matches. It is not a drop-in replacement for the frozen 19-feature league-only match-history builder.
- Official Serie A coverage updated 2026-12-24 reports 160 matches in 2026/27 and 380 in 2025/26; the free tier covers the latest two seasons, 500 credits/month, and `get_game` costs 5 credits per match (up to 10 IDs per HTTP call, still charged per match). No API key/connector was available; zero StrikerAPI calls and zero credits were used.

### Safety and interpretation
No merge, main write, Supabase write/DDL, The Odds API request, StrikerAPI request, credit spend, target-outcome read, model inference/refit, production `.pkl` change, feature/weight/lambda change, bet, promotion, schedule change or other-agent setting change occurred. Prospective evaluation remains **0/30**; Brier/LogLoss superiority over the market is not established.


### 2026-12-24 15:02 UTC — Football-Data fair-use recheck
- The official [data page](https://football-data.co.uk/data) currently displays `Updated: 21/12/26` and says the free files are intended for private individuals, not commercial or AI data-training products using automated bots/scrapers.
- The official [fair data usage policy](https://football-data.co.uk/contact.php) says personal betting/academic research only, via manual download or at most light automated download **twice per week maximum**; it explicitly excludes commercial or AI data-training projects.
- The current main V2 workflows still include daily schedules for the Football-Data source paths (for example `13 6 * * *` in free diagnostic and `50 5 * * *` in current-form source capture). The successful 2026-12-24 runs are therefore not evidence of permission to continue daily automated AI-training-source collection. The exact default-deny #1119 branch blocks the capture/upload steps while preserving the cron expressions; it remains open for HUMAN-MERGE and is not merged.
- No further Football-Data request was made in this audit. Treat the source as quarantined; do not use its downloaded files for model training or prospective V2 features absent an explicit, applicable permission.


## 2026-12-24 15:49 UTC — fresh-main scheduled V2 runtime and private-source chain audit

Fresh GitHub read confirms default branch **main** is still exactly `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main is still the older 2026-10-18 record. No main mutation or merge was performed. The frozen candidate JSON is unchanged: file blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, embedded candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows through 2026-06-30, exact 19-feature order, 20x2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate false.

### Fresh scheduled main runs — actual job logs, not inferred from run titles

- [Original V2 Forward-Only #51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761), main SHA above, completed 2026-12-24 15:37:38 UTC. Exact job log: **71 tests passed**; actual real GitHub source ZIP attestation verified source artifact `17771828272`, source run `51597173529`, ZIP SHA-256 `9c762bf47bce04a464f310d5f83451c3bcd54fe0e351062548bfa0be8b0b22ff`, ten old-season CSVs / 3,800 historical results. Forward output was `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`; paid provider calls 0; Supabase writes 0. Its output artifact `17780781395` is only 1,457 bytes (two diagnostic files), ZIP SHA-256 `808449cb15049d33cbf7ece9314efd286573d247b1c856743de6f7f5c6afabaf`.
- [Current-Form Forward-Only #51617232512](https://github.com/MaksimBlud/football-ai/actions/runs/51617232512), main SHA above, completed 2026-12-24 15:43:18 UTC. Exact job log: **53 tests passed**. It verified source artifact `17769705489`, SHA-256 `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605`, source run `51588557579`, eleven source files, 3,960 historical rows (3,800 old-season + 160 lagged current-season rows), metadata feature-input gate count 160, source age 10,330 seconds at verification. Actual forward counters: `quotes_seen=0`, `v2_current_form_shadow_captured=0`; no target outcomes read/scored, paid calls 0, production/Supabase writes 0. It uploaded artifact `17780069046`, 446,639 bytes, ZIP SHA-256 `b388555c9c607c3426368fad0598de771cd5e70231122a7a9b9345ac8f202d67`. The workflow explicitly includes the exact source ZIP directory in this artifact. Because the repository is public, this is a public raw-source exposure; the artifact was **not** downloaded or opened.
- These two SUCCESS runs are runtime/regression evidence only. Neither created a new V2 quote, shadow forecast, or evaluation observation. The current-form raw-source artifact remains inadmissible for private retention and for Football-Data AI training rights; keep it quarantined.

### Read-only Supabase pre-match audit — 2026-12-24

Only timestamp/identity aggregates were queried from `public.odds_snapshots`; no prices, probabilities, scores, outcomes, or settlement fields were selected.

- All rows: 3,966; strict persisted pre-match rows satisfying `snapshot_time_utc < created_at < commence_time_utc`: **3,915**; distinct strict events: **327**.
- Latest strict snapshot: `2026-10-13 14:48:53.042620 UTC`.
- Future strict pre-match rows/events with `commence_time_utc > now()`: **0 / 0**.
- The separate Serie A 2026/27 feature-input metadata aggregate selected only fixture date and home/away names (no score/result fields): **163 raw rows / 160 normalized unique fixtures**, 2026-08-22 through 2026-12-20. This is the lagged-feature input gate only, not the protected target-outcome evaluation gate.

### Latest V2-only private source/quote engineering chain

All PRs below remain open; the stack is **HUMAN-MERGE only**. CI runs are offline/synthetic and do not prove a live provider response:

- [#1247](https://github.com/MaksimBlud/football-ai/pull/1247), HEAD `8215359a777e13a6696ceae8e2fc67d99cdc9f32`: allows missing/null unverified card fields to remain missing while preserving goals/corners and raw SHA/time checks. [Exact-head validation #51563450043](https://github.com/MaksimBlud/football-ai/actions/runs/51563450043) succeeded, 30 private-capture + 73 validator tests. The PR-event workflow checked a synthetic merge SHA; do not treat that run alone as exact source-head proof.
- [#1267](https://github.com/MaksimBlud/football-ai/pull/1267), HEAD `28fb235f8b624bbff2a99a94e38dc5a0cb810590`: grouped get_game projection preserves source-bound home/away team names. Its earlier PR run also checked the synthetic merge SHA.
- [#1268](https://github.com/MaksimBlud/football-ai/pull/1268), HEAD `bd9f0ed0af9e276aba19e9db7d87c4813ab6379a`: fixes that CI gap by checking out and asserting the exact PR head and comparing the no-production-`.pkl` guard to the exact PR base. [Exact-head PR run #51565132871](https://github.com/MaksimBlud/football-ai/actions/runs/51565132871) succeeded on the exact source SHA: **30 private-capture + 74 prequote-validator tests**, production `.pkl` guard PASS. It is stacked on #1267 → #1247.
- [#1248](https://github.com/MaksimBlud/football-ai/pull/1248) explicitly allows diagnostic-only frozen-median imputation for four unverified card-derived features while keeping strict mode default. [#1249](https://github.com/MaksimBlud/football-ai/pull/1249), exact HEAD `9add1585eb572f93df3c1e12614ff30447f79ac8`, maps sanitized validated goals/corners into original historical rows and leaves HY/AY/HR/AR missing. [Exact-head PR run #51562728699](https://github.com/MaksimBlud/football-ai/actions/runs/51562728699) succeeded: **34 tests**, frozen candidate and production `.pkl` unchanged. All fixtures are synthetic; no live StrikerAPI response has been captured.
- [#1252](https://github.com/MaksimBlud/football-ai/pull/1252) adds a manual-only private target quote client; [#1253](https://github.com/MaksimBlud/football-ai/pull/1253), [#1254](https://github.com/MaksimBlud/football-ai/pull/1254), [#1255](https://github.com/MaksimBlud/football-ai/pull/1255), [#1256](https://github.com/MaksimBlud/football-ai/pull/1256), [#1257](https://github.com/MaksimBlud/football-ai/pull/1257), [#1261](https://github.com/MaksimBlud/football-ai/pull/1261) harden transport, JSON, clock and scheduled-null handling. Their latest surfaced PR checks are SUCCESS, but no real provider request or quote receipt was created.
- [#1258](https://github.com/MaksimBlud/football-ai/pull/1258) pins the official Serie A matchday-17 PDF; [#1259](https://github.com/MaksimBlud/football-ai/pull/1259) bounds the PDF downloader; [#1260](https://github.com/MaksimBlud/football-ai/pull/1260) binds schedule SHA to source; [#1263](https://github.com/MaksimBlud/football-ai/pull/1263) binds target fixture identity; [#1265](https://github.com/MaksimBlud/football-ai/pull/1265) re-fetches and re-verifies the exact source witness before schedule binding. Their exact-head PR workflow runs (#51483250246, #51488005417, #51496177070, #51543973501/#51543973408, #51546069354) are SUCCESS. These remain synthetic/offline; no real source comment, official schedule witness, or StrikerAPI quote was published.
- [#1241](https://github.com/MaksimBlud/football-ai/pull/1241), exact HEAD `8b089a19c51325431df698318fb21e3ec906016d`, has **43/43 offline tests** on both exact-head push [#51439918786](https://github.com/MaksimBlud/football-ai/actions/runs/51439918786) and PR [#51439933916](https://github.com/MaksimBlud/football-ai/actions/runs/51439933916). Its 581-credit history plan (115 detail matches + metadata, synthetic fixture) and separate 300-credit 30-quote scenario total **881 credits**, with 30 target IDs assumed pre-known and target discovery excluded; it is a two-free-period budget plan, not an executed capture. No API key, request or credit was used.
- [#1240](https://github.com/MaksimBlud/football-ai/pull/1240), exact HEAD `bf63fa0729755b184f681f1164771f64108913c8`, fixes Original Forward to discover and authenticate source/collector receipts before lazy quote reading and binds provider market `last_update`; it remains Draft on #1232 and is not on main. Its documented 404 + 53 tests are offline/synthetic only.

### Rights and scientific status

- Current official [Football-Data fair-use policy](https://football-data.co.uk/contact.php) says private betting/academic use only, manual or at most twice-weekly light automation, and excludes AI data-training projects; the [data page](https://football-data.co.uk/data) repeats that the free files are not for commercial or AI data-training products. The current daily automated source path remains blocked by rights. No further Football-Data request was made in this audit.
- Current official [StrikerAPI pricing/docs](https://strikerapi.com/) still show 500 free credits/month; `get_game` costs 5 credits and `get_line_movement` 10. Its [Usage Rights](https://strikerapi.com/docs/usage-rights) allow private storage, derived research/backtesting/model training while the account is open, but prohibit raw odds/bulk-feed redistribution. No API key or connected provider tool was available in this run; zero StrikerAPI calls and zero credits were used.
- Evaluation remains **0/30** eligible completed primary forecasts. Historical stability remains false. No Brier/LogLoss superiority over the market is established; active lambda remains 0 and shadow lambda 1 is research-only.

No merge, main write, Supabase write/DDL, The Odds API call, StrikerAPI request, credit spend, target-outcome read, production `.pkl` change, feature/weight/lambda change, bet, promotion, schedule change or other-agent setting change occurred in this run.


### 2026-12-24 16:02 UTC — scheduled fixture discovery credit gap closed in offline planner

- New stacked Draft [PR #1269](https://github.com/MaksimBlud/football-ai/pull/1269), base #1241 HEAD `8b089a19c51325431df698318fb21e3ec906016d`, exact HEAD `a21c14ae74f62e2829c205746760e99d0c12beee`.
- It adds an explicit `target_fixture_discovery_calls` input to the offline planner and charges each scheduled-only `list_games` page at 2 credits. Discovery is allocated after all source batches and before quote calls. The planner still does not execute provider calls and does not claim that a fixture schedule or provider ID was actually verified.
- Official [list_games docs](https://strikerapi.com/docs/list-games) confirm 2 credits, `status=scheduled`, `stage`, date/from/to filters and pagination. The response includes aggregate `summary` data for completed matches; the existing identity projection only copies fixture ID, season, stage, date/time, status and team IDs/names. It does not use score/result/summary/odds/probabilities. [get_schedule](https://strikerapi.com/docs/get-schedule) is deliberately not used for this identity step because its response includes sportsbook lines and a third-party `win_prob` model.
- The earlier 883-credit aggregate (581 source history + 2 discovery + 300 quote receipts) is not an executable single-batch schedule: the 24-hour source-freshness contract forbids carrying one source archive across monthly resets. The synthetic 30-event cohort therefore uses five independent fresh batches of 7, 7, 7, 7 and 2 events, totaling 2,075 credits across five free periods [478, 478, 478, 478, 163]. This remains offline planning only; no provider calls or credits were used. The separate five-discovery / 42-quote test is [496, 495, 20].
- [Exact-head offline CI #51620373628](https://github.com/MaksimBlud/football-ai/actions/runs/51620373628) completed SUCCESS on `a21c14ae74f62e2829c205746760e99d0c12beee`: exact SHA assertion passed, frozen feature-builder/config blob SHAs verified, **47 tests passed**, and frozen candidate / production `.pkl` guard passed. The first run #51620200200 exposed a test-boundary mistake (the test value 11 did not exceed the 500-credit allowance); the test was corrected to 501 and the exact-head rerun passed.
- PR #1269 remains Draft and mergeable, stacked on #1241; it is not merged. No StrikerAPI key/request/credit, odds quote, target outcome, Supabase write, model inference, production artifact change or frozen V2 contract change occurred.


## 2026-12-24 16:24 UTC — exact-head correction and zero-quote planner repair

### PR #1119 validation identity
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, direct-main based, source HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; no merge was performed.
- Its eight PR-event checks did complete SUCCESS on 2026-12-24 around 10:59 UTC. However, the inspected restore job log for [run #47703315333](https://github.com/MaksimBlud/football-ai/actions/runs/47703315333) shows checkout at synthetic merge commit `9523ff75` (merge of the PR head into main), not the source branch HEAD. These are fresh merge-ref validations, not eight exact-source-HEAD runs.
- The separate branch-push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) is dated 2026-12-06 21:20 UTC and is stale for a fresh exact-head claim. Keep the distinction explicit; require a fresh exact-head push check before treating #1119 as fully revalidated. HUMAN-MERGE only.
- Existing cron expressions remain unchanged in the #1119 diff. Main continues to execute the unguarded scheduled source path until the root hold is manually merged.

### Fresh main runtime recheck
- [Original V2 Forward-Only #51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761), 2026-12-24 15:37 UTC: 71 tests passed; source attestation succeeded, but `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`; no target outcomes read, no paid calls, no Supabase writes. Output artifact #17780781395 is 1,457 bytes.
- [Current-Form Forward-Only #51617232512](https://github.com/MaksimBlud/football-ai/actions/runs/51617232512), 2026-12-24 15:43 UTC: 53 tests passed; it verified source artifact #17769705489 and candidate SHA, with 160 lagged current-season feature rows and source age 10,330 seconds. Actual counters: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes read/scored false, paid calls 0, production/Supabase writes 0. It uploaded public artifact #17780069046, 446,639 bytes, ZIP SHA-256 `b388555c9c607c3426368fad0598de771cd5e70231122a7a9b9345ac8f202d67`; the workflow includes the source ZIP directory. Artifact bytes were not downloaded or opened.
- Main's Original Forward source blob `5db02cbd1367ed25b994b152acf371421859a014` still calls the Supabase quote reader at line 278 before source archive discovery at line 279. The source-first lazy-reader correction remains on the stacked #1240 branch, not main.
- Main's current-form source parser blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still fully parses the raw CSV at lines 123 and 211 before filtering/counting. The date-prefix-only filtered-archive correction remains in Draft #1191 and is not on main.

### PR #1269 zero-quote planner correction
- Initial exact-branch push [#51622499226](https://github.com/MaksimBlud/football-ai/actions/runs/51622499226) exposed one real failure in `test_zero_quote_calls_do_not_create_a_capture_period`: a zero-target synthetic source plan still charged six metadata credits.
- Updated the existing Draft child PR #1269 with commit `1db9ba61581cb3291114498b9685604eced46144`. When there are zero target quotes and zero scheduled-discovery calls, the planner now returns a zero-credit/no-period no-op; requesting discovery without a quote cohort still fails closed.
- Exact-source-HEAD push [#51623415854](https://github.com/MaksimBlud/football-ai/actions/runs/51623415854) completed SUCCESS: exact SHA assertion passed, original frozen feature-builder/config blob SHAs verified, all **50 offline tests passed**, and frozen candidate / production `.pkl` guard passed. No provider request, key use or credit spend occurred. PR #1269 remains Draft and stacked on #1241; it is not merged.

### Supabase public-schema security observation
- Read-only all-schema inventory returned 61 tables. The Supabase advisory identifies five **public** tables with RLS disabled: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. `public.odds_snapshots` and `public.league_finished_results` have RLS enabled.
- No DDL or policy change was made. Do not enable RLS blindly without defining the required policies; the exact proposed ALTER statements are provided to the owner separately for review.

### Current StrikerAPI timestamp/revision requirements
- Current official [Data Timing and Rights](https://strikerapi.com/docs/timing-and-rights) says to use `minutes_before_scheduled_start > 0` for a strict pre-kickoff quote; exclude null `captured_at` because the price time is unknown. A `source=final` row's `captured_at` is when it was fetched, not when the price was set.
- [get_line_movement](https://strikerapi.com/docs/get-line-movement) is 10 credits/call and holds hourly pre-match snapshots for upcoming games; [get_game](https://strikerapi.com/docs/get-game) is 5 credits per match (up to 10 IDs per HTTP request, still charged per match) and the free tier covers the latest two seasons.
- [get_changes_since](https://strikerapi.com/docs/get-changes-since) is 1 credit, supports correction events and an ETag/cursor; empty/unchanged results are refunded. [get_game_revisions](https://strikerapi.com/docs/get-game-revisions) is 2 credits and documents final-score/status changes plus a player selector for player-stat changes. The broader timing page says player/team counting-stat changes are logged, but a full per-record revision history is not retained. Do not treat this as a complete historical version archive.
- No StrikerAPI key or connector was available; zero calls and zero credits were used.

No main mutation, merge, Supabase write/DDL, The Odds API request, StrikerAPI request, target-outcome read, production `.pkl` change, feature/weight/lambda change, bet, promotion, schedule change or other-agent setting change occurred in this update.


## 2026-12-24 17:05 UTC — get_team_stats is not a drop-in source for frozen V2

- Re-read the current official [StrikerAPI get_team_stats documentation](https://strikerapi.com/docs/get-team-stats). It costs 5 credits/call and supports `last=N` and `venue=home|away`, but its method is per-match averages over every final match in the season, explicitly including league and cup stages alike.
- Its documented response has goals for/against, one `corners` field, `yellow_cards`, and `red_cards_total`; it does not expose the original contract's points-per-match or corners-against series. It therefore cannot reconstruct all 19 frozen features or preserve the league-only match universe. Do not substitute it for exact match-level `get_game` rows or use its aggregates as V2 inputs.
- This rules out the apparent 5-credit-per-team shortcut as a valid replacement for the existing match-level source plan. The synthetic five-period 30-event budget remains 2,075 credits; no live request or credit was used.
- No model feature, weight, median, lambda, threshold, source archive, production artifact, or evaluation gate changed. No StrikerAPI key/request, paid API call, Supabase write/DDL, or target-outcome read occurred.


## 2026-12-24 17:08 UTC — exact-source-head rerun completed for PR #1119

- Re-ran the existing branch-push job [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966), attempt 2, on the exact source branch `research/v2-root-hold-restack-main-20261206-run11`, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` (base main `84c9f61e0750e73d052a600b201c04a912edb5ae`). The run completed SUCCESS at 17:08:18 UTC.
- The branch-push job checked out the branch ref (not `refs/pull/1119/merge`), passed **118 offline tests**, including `tests/test_serie_a_v2_workflow_external_access_hold.py`, and passed the no-production-`.pkl` guard.
- This is the fresh exact-source-HEAD regression proof. The eight PR-event checks from #47703315333 remain useful merge-ref integration checks, but they are not described as source-head checkouts.
- PR #1119 remains Open, non-Draft, mergeable and unmerged. Its default-deny gate and artifact-upload hold are ready for owner review; HUMAN-MERGE only. No live source/quote step or artifact upload ran in the rerun.
- No main mutation, PR merge, schedule change, provider request/credit spend, Supabase write/DDL, target-outcome read, model/production artifact change or other-agent setting change occurred.


## 2026-12-24 23:52 UTC — StrikerAPI correction-log and point-in-time audit

- Rechecked the official [StrikerAPI Usage Rights](https://strikerapi.com/docs/usage-rights), [Data timing and rights](https://strikerapi.com/docs/timing-and-rights), and [corrections log](https://strikerapi.com/corrections) on 2026-12-24. Published terms allow storing pulled data, internal research, backtesting and training on the Free plan; raw dataset/feed/API redistribution remains prohibited. This rights permission does not establish feature completeness, point-in-time provenance or model quality.
- The corrections log says the provider serves the current version of each record, not a complete revision history. It lists 2026-12-23 corrections to Nantes–Toulouse (Ligue 1 2025/26) and ten Granada matches (La Liga 2011/12); neither is a correction to Serie A 2026/27. The 2026-12-03 odds correction states that about 1.4 million historical lines first read after matches now have `captured_at=null` and a note. Strict historical quote admission must require non-null `captured_at` and `minutes_before_scheduled_start > 0`; `is_pregame` alone is not sufficient.
- Existing [PR #1149](https://github.com/MaksimBlud/football-ai/pull/1149) was updated on its existing stacked source-audit branch, not main. Exact final HEAD `b18301026295915dac0cde87cee1d8aae66944a4`. Exact push [#51689317742](https://github.com/MaksimBlud/football-ai/actions/runs/51689317742) and exact PR [#51689323772](https://github.com/MaksimBlud/football-ai/actions/runs/51689323772) both SUCCESS: 14 offline audit tests, exact checkout SHA, non-authorizing HOLD assertions and no-production-`.pkl` guard passed. No StrikerAPI request, key, download or credit was used; capture/inference/training remain disabled pending completeness, card semantics and point-in-time proof.
- No frozen V2 candidate, 19-feature order, medians, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, prospective gate or production artifact changed. No target outcomes were read. Main, Supabase and workflow schedules were not changed.


## 2026-12-25 01:02 UTC — corrected StrikerAPI batch order in PR #1269

- Re-audited the private source-capture contract in [PR #1252](https://github.com/MaksimBlud/football-ai/pull/1252). Its `expected_games` receipt binds each historical source batch to the target provider `game_id` and target home/away team IDs. Those IDs must first be obtained from the scheduled-only `list_games` identity response.
- Found that the schema-v3 credit planner in [PR #1269](https://github.com/MaksimBlud/football-ai/pull/1269) incorrectly described `source capture → fixture discovery → quote`. That order cannot satisfy the source receipt's target-identity requirements. Updated the existing PR branch to schema v4 and the valid order: **scheduled fixture discovery → historical source capture → target quote capture**. The source must still be strictly earlier than every quote and no more than 24 hours old at quote time. The old false `source_capture_completes_before_fixture_discovery` claim was removed; separate discovery-before-source and source-before-quote planning flags were added.
- Exact updated HEAD: `9042000ed84adc16be458feabe45454fdef2d1b7`. Exact push CI [#51698415295](https://github.com/MaksimBlud/football-ai/actions/runs/51698415295) completed SUCCESS. It checked out the exact HEAD, compiled the planner, ran **63 offline tests**, verified the original frozen feature-builder source, and confirmed the frozen candidate and production `.pkl` files were unchanged.
- The synthetic 30-event credit arithmetic remains 2,075 credits across five independent free periods [478, 478, 478, 478, 163]. This is planning only: `source_before_quote_runtime_verified=false`, schedule identity is not independently verified, and no provider calls, API-key use, credit spend, quote capture, model inference, target-outcome reads or Supabase writes occurred.
- PR #1269 remains Draft, stacked on the existing feature-window planner branch, mergeable and unmerged. HUMAN-MERGE remains in force. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- No model features, medians, weights, lambda values, thresholds, production artifacts, schedules, Supabase schema/data or other-agent settings were changed.


## 2026-12-25 01:05 UTC — change-feed endpoints are not a safe source shortcut

- Re-read the current official [get_changes_since](https://strikerapi.com/docs/get-changes-since) and [get_game_revisions](https://strikerapi.com/docs/get-game-revisions) documentation. The 1-credit change feed can return `final` and `correction` events with final scores and does not provide the complete per-match `team_stats` required by the frozen V2 history builder. A league-wide poll could expose protected target outcomes, so it is not used in the prospective cohort.
- `get_game_revisions` costs 2 credits, returns final-score/status revisions, and its log began in December 2026; it cannot certify that all historical goals/corners/card statistics remained unchanged. Neither endpoint replaces the exact `get_game` source rows or reduces the current synthetic credit plan. No such endpoint was called.
- The corrected [PR #1269](https://github.com/MaksimBlud/football-ai/pull/1269) is now at exact HEAD `66235cec9b21bfce04709c5bf4ed7cd6a1afeb9d`; exact push CI [#51698788761](https://github.com/MaksimBlud/football-ai/actions/runs/51698788761) completed SUCCESS with 63 offline tests and frozen-candidate/production-`.pkl` guards passing. It remains Draft and stacked on #1241.
- The read-only `public.odds_snapshots` aggregate remains 3,966 total rows, 3,915 strict pre-kickoff rows across 327 events, and **0 future strict pre-kickoff rows**; latest strict snapshot remains 2026-10-13 14:48:53 UTC.
- No provider request, API key, credit spend, quote, target-outcome read, Supabase write/DDL, model inference, production artifact change or main mutation occurred.


## 2026-12-25 01:06 UTC — public raw Football-Data artifact requires owner review

- Rechecked the actual main Original Forward run [#51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761), exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, completed 2026-12-24 15:36:50 UTC. It passed 71 tests, verified the parent source archive SHA, 10 source files and 3,800 historical rows, but reported `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `supabase_writes=0`, and `paid_provider_calls=0`. It created no prediction.
- The parent free diagnostic [#51597173529](https://github.com/MaksimBlud/football-ai/actions/runs/51597173529) uploaded artifact ID `17771828272`, name `serie-a-v2-free-real-quote-diagnostic`, size 425,066 bytes, SHA-256 `9c762bf47bce04a464f310d5f83451c3bcd54fe0e351062548bfa0be8b0b22ff`. Its workflow log explicitly names the step “Archive diagnostic and exact public CSV bytes for provenance.” The repository is public. I inspected only run logs and artifact metadata; I did not download or open the artifact bytes and did not delete it.
- The current official [Football-Data Fair Use page](https://www.football-data.co.uk/contact.php), marked “Updated: 24/12/26”, says free CSV/Excel use is for private personal betting or academic research via manual download or at most light automated download twice weekly; it excludes commercial or AI data-training projects involving automated bots/scrapers. The page exposes only a date, not the exact update time, so it is not possible to prove whether the 13:43:32 UTC artifact upload preceded or followed that day's wording change. Regardless, future daily automated AI collection/public raw-byte uploads must remain held under the current terms.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) contains a default-deny gate for the existing V2 live fetches and raw artifact upload while preserving the existing cron strings. It remains open, direct-main, non-Draft and mergeable. Its recorded 118-test push run and 8 PR checks are from 2026-12-06, so they are not fresh exact-head CI for this 2026-12-25 review; obtain fresh exact-head validation before manual merge. Do not change schedules.
- Owner action: review and, if appropriate, delete/restrict artifact `17771828272` in GitHub Actions. No deletion or access change was made here. The small 1,457-byte report artifact `17780781395` from the subsequent Original Forward run is separate and does not contain the source CSV bundle according to its logged size/path.
- No new quote, forecast, target outcome, API request, credit spend, Supabase write/DDL, model inference, production artifact change, main mutation or merge occurred.


## 2026-12-25 01:09 UTC — current-form raw artifact and daily source schedule

- The main Current-Form Source Capture run [#51588557579](https://github.com/MaksimBlud/football-ai/actions/runs/51588557579) uploaded public GitHub Actions artifact [#17769705489](https://github.com/MaksimBlud/football-ai/actions/runs/51588557579/artifacts/17769705489), 445,433 bytes, SHA-256 `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605`. The log reports 12 uploaded files; the source manifest reports 11 source files and 160 completed prior-day 2026/27 rows after the separate feature-input gate. No artifact bytes were downloaded or opened.
- The subsequent Current-Form Forward run [#51617232512](https://github.com/MaksimBlud/football-ai/actions/runs/51617232512) verified the source SHA and reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and `production_or_supabase_writes=0`. The 160 rows are lagged feature inputs, not 160 forecasts or evaluation-gate events; the 30-primary-completed-event evaluation gate remains closed.
- The main source workflow `.github/workflows/serie-a-v2-current-form-source-capture.yml` still schedules daily at `50 5 * * *`; the free real-quote diagnostic schedules daily at `13 6 * * *`. Both fetch public Football-Data CSV and upload raw source bytes in the current main version. [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) gates both source fetches and raw artifact uploads while preserving those cron expressions. It remains unmerged; its recorded exact-head CI is from 2026-12-06 and needs fresh validation before manual merge.
- Owner should review artifacts `17771828272` and `17769705489` and delete/restrict them if appropriate. No artifact deletion or access change was made. No provider request, quote, target-outcome read, Supabase write/DDL, model inference, production artifact change, main mutation or merge occurred.


## 2026-12-25 05:26 UTC — exact fixture identity added to manual at-time quote capture

- Created [PR #1276](https://github.com/MaksimBlud/football-ai/pull/1276), Draft and HUMAN-MERGE only, stacked directly on PR #1275 at base HEAD `760650ae27ece71903d9853b8537f651d860fbbd`. New exact head: `5ca9a05a7cecce5deeabd71c750659819d971c4a`.
- The original V2 at-time 1X2 quote validator now requires the preregistered home and away abbreviations, rejects swapped/mismatched teams and identical expected teams, and persists the exact home/away identity in the validated projection and private manifest. Capture rejects invalid expected team identity before making a provider request. No feature, weight, median, scaler, lambda or production model change.
- Exact-head push [#51731414751](https://github.com/MaksimBlud/football-ai/actions/runs/51731414751) and PR [#51731422349](https://github.com/MaksimBlud/football-ai/actions/runs/51731422349) both completed SUCCESS on the same SHA. Each run checked out and asserted the exact HEAD, passed **199 offline tests** (30 private-capture + 74 prequote-validator + 60 adapter/frozen-manifest/shadow + 35 at-time-quote tests), and passed the frozen-candidate / production `.pkl` guard.
- This is fixture-identity hardening only. PR #1275's at-time capture still requires the caller to authenticate the source archive's parent run/manifest before supplying bytes and timestamp; its validator re-hashes the supplied bytes but does not independently authenticate that parent. No actual source or quote API call was made, and no StrikerAPI credits were spent.
- Current official StrikerAPI docs (checked 2026-12-25) list `get_game` at 5 credits per match (up to 10 IDs per request, still charged per match), free history for the latest two seasons, and `get_line_at_time` at 5 credits per quote. The at-time response also carries a later closing line; the validator admits only `at_time` and discards closing and closing-derived fields. No key/request/credit was used.
- Re-read the latest main scheduled runtime: Current-Form Source Capture [#51588557579](https://github.com/MaksimBlud/football-ai/actions/runs/51588557579) (2026-12-24 12:50 UTC) uploaded artifact #17769705489, 445,433 bytes, ZIP SHA-256 `c4e7bb3c2f618906691a67eab5f6b1a262ebe764924f181c6b5c9c008d26a605`. Its log reports 160 completed prior-day 2026/27 rows after the separate feature-input gate; these are lagged feature inputs, not forecasts or evaluation-gate events. Artifact bytes were not downloaded or opened.
- Free Real-Quote Diagnostic [#51597173529](https://github.com/MaksimBlud/football-ai/actions/runs/51597173529) reports 3,800 history rows, `quoted_fixtures=0`, `diagnostic_scored=0`, `eligible_for_frozen_prospective_cohort=false`, and `paid_provider_requests=0`; its mode is `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`. It uploaded public artifact #17771828272 (425,066 bytes); artifact bytes were not downloaded or opened.
- Original Forward [#51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761) reports 3,800 historical rows, source SHA verified, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Current-Form Forward [#51617232512](https://github.com/MaksimBlud/football-ai/actions/runs/51617232512) verifies the 160-row source archive but reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and `production_or_supabase_writes=0`. No new prospective forecast exists.
- A fresh SELECT-only query restricted to `snapshot_time_utc < commence_time_utc` returned 3,915 strict pre-kickoff rows across 327 events, zero future events/rows, zero strict rows in the last seven days, and latest strict snapshot 2026-10-13 14:48:53 UTC.
- The all-schema Supabase inventory covered 61 tables across auth, vault, storage, realtime, public and supabase_migrations. The critical advisory still identifies five public application tables with RLS disabled: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No policy/DDL change was made; see the owner-facing security note. `public.odds_snapshots` has RLS enabled.
- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. The 19-feature / 20×2 frozen contract, `active_lambda=0`, `shadow_lambda=1`, and 30-primary-completed-event evaluation gate are unchanged; gate remains 0/30 and Brier/LogLoss remain uncomputed.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the manual root hold for the existing daily Football-Data source/diagnostic/forward workflows; it preserves the cron expressions while default-denying live fetches and raw artifact uploads. Its fresh exact-source-head rerun was started on the existing branch (attempt 3) and was still in progress at 05:26 UTC; do not treat it as passed until the run completes. No merge or schedule change was made.
- The current official [Football-Data Fair Use page](https://www.football-data.co.uk/contact.php), marked “Updated: 24/12/26”, says free CSV use is for private personal betting or academic research via manual download or at most twice-weekly light automation, and excludes commercial or AI data-training projects involving automated bots/scrapers. Keep the existing daily automated source path held pending owner review; no new Football-Data request was made in this update.
- No main mutation, PR merge, Supabase write/DDL, provider request/credit spend, paid The Odds API call, target-outcome read, production `.pkl` change, frozen feature/weight/lambda change, bet, promotion, cron change or other-agent setting change occurred.


## 2026-12-25 05:27 UTC — fresh exact-source-head root-hold CI completed

- Re-ran the existing exact branch-push job for [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), workflow run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966), attempt 3, on source branch `research/v2-root-hold-restack-main-20261206-run11`, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` (base main `84c9f61e0750e73d052a600b201c04a912edb5ae`). Completed SUCCESS at 2026-12-25 05:27 UTC.
- The job log explicitly checked out `refs/remotes/origin/research/v2-root-hold-restack-main-20261206-run11` at that exact SHA, passed **118 offline tests**, and passed the no-production-`.pkl` guard. This is a fresh exact-source-branch push run, not the old PR synthetic merge-ref checks.
- PR #1119 remains Open, non-Draft, direct-main, mergeable and unmerged. It preserves all existing cron strings and default-denies live V2 fetches, Supabase credentials in job-wide scope, and raw artifact uploads. HUMAN-MERGE only.
- Next existing main schedules remain 05:50 UTC (Current-Form Source Capture) and 06:13 UTC (Free Real-Quote Diagnostic) on 2026-12-25. If #1119 is not manually merged before those times, main's existing live steps remain active. No schedule was changed and no merge was performed.


## 2026-12-25 — verified-source at-time integration and fresh runtime audit

### Frozen original V2 re-check

Fresh main remains \`84c9f61e0750e73d052a600b201c04a912edb5ae\`. The original frozen candidate is unchanged:

- Candidate artifact SHA-256: \`a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6\`
- Training fingerprint: \`f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098\`
- Training rows: 3,799, through 2026-06-30 23:59:59 UTC.
- Frozen features: 19; imputer medians, scaler means and scales each contain 19 values; weight matrix 20×2.
- \`active_lambda=0\`; \`shadow_residual_lambda=1\`; \`stability_gate_passed=false\`; \`automatic_promotion=false\`; \`opened_2026_27_outcomes_used=false\`.
- Protocol first-outcome gate: 30 completed primary Serie A events; current gate remains 0/30. No Brier or LogLoss evaluation has been performed.

### New verified-source at-time integration

[PR #1277](https://github.com/MaksimBlud/football-ai/pull/1277) is an open Draft child of #1252, based on exact parent SHA \`bacf98282540d8b07df058022ad1e68c87866de0\`. Its exact tested HEAD is \`f7193c5e17e0c42a7fec07e6fb977619bc15a355\`.

The new supported wrapper re-verifies the private \`get_game\` source bundle, derives target game/team IDs, quote time and kickoff from the verified receipt, checks every source row for the same target identity and timing, uses the latest source capture time, archives the exact four source-bundle members in a deterministic ZIP, hashes that ZIP, and re-verifies the source bundle immediately before the at-time quote client is called.

Exact-head CI on that SHA:
- [Push exact-head run #51737062702](https://github.com/MaksimBlud/football-ai/actions/runs/51737062702) — SUCCESS.
- [PR exact-head run #51737067211](https://github.com/MaksimBlud/football-ai/actions/runs/51737067211) — SUCCESS.
- [Existing source/target-quote regressions #51737067237](https://github.com/MaksimBlud/football-ai/actions/runs/51737067237) — SUCCESS.
- [At-time/source-bundle regressions #51737067250](https://github.com/MaksimBlud/football-ai/actions/runs/51737067250) — SUCCESS.

The dedicated integration job ran 88 offline tests (22 + 24 + 35 + 7), with exact SHA checkout, compilation, source/quote regressions, frozen-candidate guard and production-\`.pkl\` guard all passing. No live StrikerAPI request or credit spend occurred.

Limitations remain explicit: expected home/away abbreviations and the independent schedule witness are caller-supplied; provider/local clock authenticity is not established; four card-derived features remain blocked; every receipt remains research-only and ineligible for the frozen prospective cohort. The separate outcome-blind fixture schema chain is [#1272](https://github.com/MaksimBlud/football-ai/pull/1272) (exact push #51705438521 and PR #51705444638 SUCCESS) and [#1271](https://github.com/MaksimBlud/football-ai/pull/1271) (exact push #51673924972 and PR #51673930622 SUCCESS); schedule identity has not yet been wired into #1277.

[PR #1276](https://github.com/MaksimBlud/football-ai/pull/1276) independently passes exact push #51731414751 and PR #51731422349 on SHA \`5ca9a05a7cecce5deeabd71c750659819d971c4a\`. Its fixture-team validator is reused by the #1277 low-level at-time client.

### Original Forward source-order blocker and manual root hold

Main's \`serie_a_v2_forward_capture.py\` still reads saved quotes before discovering/verifying the source archive. The existing source-first repair is [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188), exact push #49633229970 and PR #49633246777 SUCCESS on \`f2d3c8904b6684aa5705648f0a69cbcd8e3956ef\`. It remains Draft, stacked on #1186 → #1120 → #1119; it is not in main.

[PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the open, non-Draft, mergeable HUMAN-MERGE root hold. Exact-source-head run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966), attempt 3, passed 118 offline tests on \`2ad94f559a4e43a65379d9857d7c625e6908bf6f\`. It default-denies live V2 source/quote/inference steps, job-wide Supabase credentials and raw artifact uploads while preserving the existing cron expressions. It must not be merged automatically.

As of the 2026-12-25 runtime audit, the latest observed main V2 runs remain 2026-12-24: source capture #51588557579 (12:50 UTC), free diagnostic #51597173529 (13:42 UTC), Original Forward #51616318761 (15:36 UTC), Current-Form Forward #51617232512 (15:42 UTC). No newer V2 run was present in the inspected schedule-run list. Main cron definitions remain 05:50 UTC (source capture), 06:13 UTC (free diagnostic), 08:08 UTC (Original Forward), and 08:18 UTC (Current-Form Forward). No cron or other-agent setting was changed.

### Supabase pre-match-only and security audit

A fresh SELECT restricted to \`snapshot_time_utc < commence_time_utc\` returned 3,915 strict pre-kickoff rows across 327 events, zero future strict rows/events, zero strict rows in the last seven days, and latest strict snapshot 2026-10-13 14:48:53 UTC. No score, settlement or target-outcome columns were queried.

The all-schema metadata inventory found a critical public-schema RLS advisory for five tables: \`public.teams\`, \`public.predictions\`, \`public.match_statistics\`, \`public.league_prediction_ledger\`, and \`public.epl_ai_market_pair_ledger\`. The advisory states these public tables are exposed to anon/authenticated client roles. \`public.odds_snapshots\` has RLS enabled. Additional internal-schema tables also report RLS disabled; their exposure depends on schema grants and API exposure settings and was not inferred from RLS status alone.

Owner review SQL (NOT executed):

\`\`\`sql
ALTER TABLE "public"."teams" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."predictions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."match_statistics" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."league_prediction_ledger" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."epl_ai_market_pair_ledger" ENABLE ROW LEVEL SECURITY;
\`\`\`

Enabling RLS without appropriate policies will block existing client access; decide the required policies before running this SQL. No Supabase write or DDL was performed.

### Current source-rights status

The official [StrikerAPI usage-rights page](https://strikerapi.com/docs/usage-rights), checked 2026-12-25, says storing source data, research/model training, derived commercial predictions and showing individual data points/odds in the user's own app are allowed on any plan while the account remains open; raw/bulk dataset/feed/API redistribution is prohibited. The official site lists 500 free credits per month. No request or credit was used in this run.

The official [Football-Data Fair Use page](https://football-data.co.uk/contact.php), updated 2026-12-24, limits free automated use to light personal/academic research (at most twice weekly) and excludes commercial or AI data-training projects using automated bots/scrapers. Keep the existing daily Football-Data path held pending owner review; no new request was made.

No main mutation, PR merge, Supabase write/DDL, provider request/credit spend, paid The Odds API call, target-outcome read, production \`.pkl\` change, frozen feature/weight/lambda/gate change, bet, promotion, cron change or other-agent setting change occurred.


## 2026-12-25 13:03 UTC — current-form source and at-time budget refresh

Fresh main remained `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main mutation or merge occurred.

### Actual current-form source and forward runs

- Source capture [run #51786640649](https://github.com/MaksimBlud/football-ai/actions/runs/51786640649) completed successfully on the exact main SHA and uploaded artifact #17848199336, GitHub digest `sha256:ac57f23454315524a8ca03a347b41415c7fc38b4e12a81d64bbfdf3ef3b00961`.
- Its manifest records 10 historical Serie A seasons (3,800 rows) plus 160 prior-day 2026/27 rows, 19 features, and a feature-input metadata gate count of 160 at 2026-12-25 12:41:36 UTC. The separate prospective evaluation gate remains closed; target outcomes were not read/scored.
- The source ZIP's SHA-256 matched the GitHub artifact digest. All 11 internal CSV byte hashes matched the manifest, without parsing 2026/27 score/result columns.
- Current-Form Forward [run #51786749916](https://github.com/MaksimBlud/football-ai/actions/runs/51786749916) completed successfully and uploaded artifact #17849461234, digest `sha256:60e03b1a4366b9e6d5989eb7fae50c9db286f7b7c2f39b713f76758ee7851bc0`. It re-verified the source artifact (45 seconds old at verification), but found **0 saved quotes and captured 0 shadow forecasts**. The nested source ZIP hash matched the source-capture artifact.
- A separate read-only Supabase metadata query at 12:55 UTC returned 163 distinct 2026/27 date/home/away fixture identities, versus the 160 metadata identities observed by the source run at 12:41 UTC. Only `match_date, home_team, away_team` were selected; no score/result columns were queried. The 160-row source archive remains a point-in-time capture, not a claim that the later 163-row metadata set was included.
- A strict pre-match-only `public.odds_snapshots` query returned 3,915 rows with `snapshot_time_utc < commence_time_utc`, zero such rows in the last seven days, zero future strict-pre-match rows, and latest strict snapshot 2026-10-13 14:48:53 UTC. The Original Forward scheduled run remains #51616318761 from 2026-12-24; no newer Original Forward run was present.

### At-time endpoint credit correction

Official StrikerAPI docs currently list `list_games` at 2 credits/call, `get_game` at 5 credits per match (up to 10 IDs per HTTP request, but batching does not reduce per-match credits), and `get_line_at_time` at 5 credits/call. The free allowance is 500 credits/month. See [list_games](https://strikerapi.com/docs/list-games), [get_game](https://strikerapi.com/docs/get-game), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), and [usage rights](https://strikerapi.com/docs/usage-rights).

New Draft child [PR #1283](https://github.com/MaksimBlud/football-ai/pull/1283), based on #1282, fixes the at-time budget planner to use the 5-credit `get_line_at_time` endpoint rather than the separate 10-credit `get_line_movement` endpoint. Synthetic examples only: seven fixtures = 406 source + 2 discovery + 35 at-time quotes = 443 credits (57 remaining); eight fixtures = 498 (2 remaining). These are deterministic plans, not live API usage or an entitlement check.

Exact final HEAD `0b4792b62540bdf5fa8db6fe7153782573474416` passed:
- Push validation [#51789211718](https://github.com/MaksimBlud/football-ai/actions/runs/51789211718).
- PR exact-head [#51789269962](https://github.com/MaksimBlud/football-ai/actions/runs/51789269962).
- PR source-bundle validation [#51789269888](https://github.com/MaksimBlud/football-ai/actions/runs/51789269888).

All three exact-head checks succeeded; the frozen candidate and production artifact immutability guard passed. No provider request, key use or credits were spent. The PR remains Draft/HUMAN-MERGE and must not be merged separately from #1282 and its parents.

### Rights and merge gate

[PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the non-Draft, mergeable HUMAN-MERGE root hold, with 9/9 checks successful on exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` against current main. It default-denies live V2 source/quote/inference access and removes workflow-scoped Supabase credentials while preserving existing cron expressions. It has not been merged.

Football-Data's current [data page](https://football-data.co.uk/data) and [fair-use page](https://football-data.co.uk/contact.php) still limit free use to private/personal or academic research and light automated access (at most twice weekly), excluding commercial/AI training projects using bots/scrapers. The daily main-branch source-capture workflow remains a rights blocker until the owner applies the existing default-deny root hold or obtains appropriate permission. No schedule was changed. StrikerAPI usage rights permit storage, research, training and derived commercial apps on any plan while the account remains open, but raw/bulk odds-feed redistribution remains prohibited.

No Supabase write/DDL, paid The Odds API call, StrikerAPI request/credit spend, target-outcome read, production `.pkl` change, frozen feature/weight/lambda change, bet, promotion, cron change, main mutation, merge or other-agent setting change occurred in this run.


## 2026-12-25 15:00 UTC — schedule-witness clock honesty and fresh read-only audit

Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main mutation or merge occurred.

### New schedule-witness evidence correction

[PR #1285](https://github.com/MaksimBlud/football-ai/pull/1285) is a Draft child of #1284, base SHA `3cc485ccfdd2d6b3054a3322e0b0105fd2cf6262`, final exact HEAD `a84ae11072837efff72d8c284ac1c2b68b130bdd`.

Review of #1284 found that `response_received_at_utc` was supplied by the caller but described as part of a server-time ordering claim. That timestamp is not independently authenticated. #1285 labels it `client_observed_at_utc`, explicitly sets `client_observation_is_server_attested=false`, and uses the owner-authored, unedited GitHub comment `created_at` as the trusted server-time bound. The scheduled fixture is re-projected at that GitHub timestamp; a client-supplied earlier clock cannot keep an already-started fixture eligible. The evidence now states the narrower claim accurately: source witness server time < schedule witness server time < provider quote capture < quote witness server time < kickoff. It does not claim that the original HTTP response was first fetched after the source witness.

Final exact-head CI on `a84ae11072837efff72d8c284ac1c2b68b130bdd`:
- Push offline validation [#51803244288](https://github.com/MaksimBlud/football-ai/actions/runs/51803244288) — SUCCESS.
- Push exact-head [#51803244423](https://github.com/MaksimBlud/football-ai/actions/runs/51803244423) — SUCCESS.
- PR exact-head [#51803250891](https://github.com/MaksimBlud/football-ai/actions/runs/51803250891) — SUCCESS.
- PR offline validation [#51803250902](https://github.com/MaksimBlud/football-ai/actions/runs/51803250902) — SUCCESS.

Each job checked the exact SHA and ran the same 313 offline tests (22 + 24 + 71 + 29 + 41 + 11 + 100 + 15); frozen candidate and production artifact immutability guards passed. An initial run exposed two test expectation mismatches; those were corrected before the final exact-head runs. No live StrikerAPI request or credit spend occurred. #1285 remains Draft and must not be merged independently from #1284/#1283 and their parents.

### Fresh main workflow and source-order audit

The current main file `serie_a_v2_forward_capture.py` still reads saved quotes before discovering and authenticating the source archive. The source-first repair remains [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188), Draft and stacked on #1120 → #1119; it is not in main. The last confirmed Original Forward main run remains [#51616318761](https://github.com/MaksimBlud/football-ai/actions/runs/51616318761), 2026-12-24 15:36 UTC; no newer Original Forward run appeared in the inspected main workflow-run list. Current-Form source capture [#51786640649](https://github.com/MaksimBlud/football-ai/actions/runs/51786640649) produced 160 prior-day 2026/27 rows, 3,800 historical rows, 11 CSVs and artifact digest `ac57f23454315524a8ca03a347b41415c7fc38b4e12a81d64bbfdf3ef3b00961`. Current-Form Forward [#51786749916](https://github.com/MaksimBlud/football-ai/actions/runs/51786749916) re-verified the source archive but saw 0 saved quotes and captured 0 shadow forecasts. No target outcomes were read.

### Fresh Supabase pre-match-only audit

A read-only `public.odds_snapshots` aggregate at the current run's fixed UTC audit clock returned 3,966 total rows; 3,915 strict source-before-quote rows across 327 events; latest strict snapshot 2026-10-13 14:48:53 UTC; zero strict rows in the last seven days; zero future strict rows/events. The query selected no score, result, settlement or target-outcome fields.

A separate metadata-only grouping of `public.matches` returned 3,960 EPL rows from 2016-08-13 through 2026-12-21 and no Serie A rows in that table. No outcome columns were queried.

The all-schema inventory found a critical public-schema RLS advisory for `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. Owner review SQL (NOT executed):

```sql
ALTER TABLE "public"."teams" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."predictions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."match_statistics" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."league_prediction_ledger" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."epl_ai_market_pair_ledger" ENABLE ROW LEVEL SECURITY;
```

Enabling RLS without appropriate policies will block existing client access; determine the required policies before any DDL. No Supabase write or DDL was performed.

### Frozen V2 and rights status

The original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 frozen features, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate FAILED, automatic promotion disabled. The prospective 30-primary-completed-event outcome-read gate remains CLOSED; no Brier/LogLoss evaluation or 2026/27 target-outcome read occurred.

Official StrikerAPI docs checked 2026-12-25 list 500 free credits/month, `list_games` at 2 credits and `get_line_at_time` at 5 credits; no request or credit was used. Football-Data's fair-use page still limits free automated use to light personal/academic research (at most twice weekly) and excludes automated commercial/AI training projects; the existing daily source workflow remains a rights blocker pending owner review. No cron, paid provider, other agent, production artifact, frozen contract, main branch or Supabase setting was changed.

PR #1119 remains open, non-Draft, mergeable, and has eight successful PR workflows plus one successful push workflow on exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; HUMAN-MERGE only. PRs #657, #659 and #660 remain merged and were not duplicated.


## 2026-12-25 — current V2 source/quote evidence and post-capture witness

### New child PR
- [PR #1286](https://github.com/MaksimBlud/football-ai/pull/1286), Draft, stacked on #1285.
- Base SHA: a84ae11072837efff72d8c284ac1c2b68b130bdd.
- Exact head SHA: e7ad10e397aa8f062a756ee8274963027af24406.
- Exact-head push workflow #51847324121: SUCCESS.
- Offline verified-source workflow #51847324065: SUCCESS.
- Both workflows verified the exact head SHA and passed 321 tests across 8 unittest suites.
- New bridge re-verifies the private at-time quote bundle, binds its manifest and source-archive SHA to source and schedule witnesses, publishes a hash-only QUOTE_BUNDLE comment, re-reads all three comments after publication, and proves source server time < schedule server time < every provider at_time capture <= quote witness server time < kickoff.
- Quote receipts remain explicitly evaluation-ineligible. CI used synthetic comments/bundles only; no provider calls, credits, Supabase operations, target-outcome reads or real GitHub comments.

### Fresh read-only odds snapshot audit
Query used only league, event ID, snapshot timestamp and scheduled kickoff timestamp; no prices, scores or outcomes were selected. Strict pre-match condition: snapshot_time_utc < commence_time_utc.

| League | Strict pre-match rows | Events | Latest strict snapshot UTC |
|---|---:|---:|---|
| Bundesliga | 394 | 35 | 2026-09-11 15:49:52 |
| EPL | 1,135 | 70 | 2026-10-09 15:25:57 |
| Eredivisie | 410 | 39 | 2026-09-11 15:50:20 |
| La Liga | 798 | 52 | 2026-09-11 15:45:28 |
| Ligue 1 | 387 | 35 | 2026-09-11 15:49:24 |
| Primeira Liga | 9 | 9 | 2026-09-11 16:06:24 |
| RPL | 153 | 15 | 2026-09-05 15:07:55 |
| Serie A | 620 | 63 | 2026-10-13 14:48:53 |
| Turkey Super Lig | 9 | 9 | 2026-09-11 16:06:26 |

No league had a strict pre-match snapshot in the last 7 days; no future event had a saved strict pre-match snapshot. Thus the current Supabase market anchor cannot supply new prospective 1X2 quotes.

### Supabase security observation
Schema metadata reports RLS disabled on public tables teams, predictions, match_statistics, league_prediction_ledger, and epl_ai_market_pair_ledger. This was surfaced as a security warning only. No policies, grants, schema, or data were changed; remediation remains outside this research-only run.

### Existing root hold
PR #1119 remains open, not Draft, mergeable, and unmerged at head 2ad94f559a4e43a65379d9857d7c625e6908bf6f. Its 8 pull_request checks plus 1 push check are SUCCESS. It remains the manual root hold for public source/archive and live quote access; previously published artifacts are not retroactively removed.

## 2026-12-26 01:54 UTC — StrikerAPI at-time response schema conflict

- Rechecked the current [get_line_at_time page](https://strikerapi.com/docs/get-line-at-time) and its linked [OpenAPI 3.1 schema](https://mcp.strikerapi.com/openapi.json). The endpoint page lists books[].at_time.prices as a string (response-fields section and example), while the OpenAPI response schema for /v1/get_line_at_time declares the same field as an object with numeric values. These wire shapes conflict.
- Draft #1275 now contains an explicit regression that rejects the OpenAPI object-shaped response until the provider confirms the canonical shape; the current validator accepts only a non-empty string and preserves it as prices_raw. New branch commit: 93d7b61b00aff09c1d6cc30e1bb358f35b70a53f. Exact-head CI had not yet appeared at the time of this update; do not treat this commit as CI-passed.
- No price parser or permissive dual-shape fallback was added. Do not infer decimal/American encoding from examples; do not use at_time.prices as a frozen market input until both the canonical shape and price convention are confirmed. Bet365 → Pinnacle → compatible Avg source priority remains separately required.
- No live StrikerAPI request, API key use, credit spend, Supabase write/DDL, target-outcome read, model inference, feature/weight change, production .pkl change, merge or main mutation occurred.


## 2026-12-26 12:00 UTC — server-witness chronology correction and fresh main runtime

### New exact-head correction in PR #1288

- Review of `serie_a_v2_strikerapi_attested_feature_manifest.py` found it treated caller-supplied `schedule_response_received_at_utc` as part of server-time chronology, requiring source-witness server time < client response time < schedule-witness server time. The schedule-witness contract explicitly says the client observation is not server-attested; the exact response bytes are independently re-projected at the GitHub comment's server-created time.
- PR #1288 now uses only trusted GitHub server timestamps for the attested order: source-witness created_at < schedule-witness created_at < feature as-of < scheduled kickoff. Client-reported source capture and schedule response times remain diagnostics and are explicitly marked `server_attested=false`. A regression sets the client observation before the source witness while retaining the later server witness for the exact response bytes.
- Exact PR #1288 HEAD: `11468d9474a2a5705e477d4e32680b5f98addd28`, Draft child of #1286. All five exact-head workflows passed: push exact-head #51944501041, push source-bundle #51944501043, PR exact-head #51944506836, PR source-bundle #51944506760, PR private-capture #51944506860. Both exact-head/source-bundle logs printed the expected SHA, passed 77 tests, and confirmed frozen-candidate / production-artifact immutability. Synthetic/offline only; no live provider call, credits, Supabase operation, outcome read, inference, promotion, merge or main change.
- Sibling #1287 still has a competing implementation of the frozen feature manifest; #1288 binds the full target fixture identity and remains the stricter candidate. Do not merge the siblings independently.

### Fresh main runtime — 2026-12-26

Current main remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (last commit 2026-12-06). The main `PROJECT_CONTINUITY.md` still ends with its 2026-10-10 entry; this continuity-refresh PR remains the unmerged working update.

- [Current-Form Source Capture #51944383189](https://github.com/MaksimBlud/football-ai/actions/runs/51944383189) — scheduled on main, completed 2026-12-26 11:59:19 UTC, SUCCESS. The log reports 160 completed prior-day 2026/27 feature-source rows, 10 old-season files, 11 total source files, original candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid calls, zero Supabase writes and `target_outcomes_scored=false`. It uploaded public artifact #17911081126 (445,438 bytes, SHA-256 `a4c2b98fb88ff740579a1360b990e791283ec9ac04d24974e557454106c2cfe5`, expires 2027-03-26 11:58:19 UTC). Artifact bytes were not downloaded or opened.
- [Current-Form Forward-Only #51944486751](https://github.com/MaksimBlud/football-ai/actions/runs/51944486751) — workflow_run triggered by that source capture, completed 2026-12-26 12:00:08 UTC, SUCCESS. It verified artifact #17911081126 / SHA above, age 46 seconds, 3,960 historical rows including 160 current-season rows, 11 source files, and the original candidate SHA. It still reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero production/Supabase writes. It uploaded public artifact #17910409114 (446,633 bytes, SHA-256 `ed63af6a449bc0ce8e9cc8a9f5c4041e70907b815c97c3c3e0d1bb3d5a3e31a1`, expires 2027-03-26 11:59:21 UTC). Artifact bytes were not downloaded or opened.
- [Original Forward-Only #51808276703](https://github.com/MaksimBlud/football-ai/actions/runs/51808276703), last found on main, completed 2026-12-25 15:38 UTC, SUCCESS. It verified the 3,800-row / 10-file historical source ZIP and SHA, but `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, zero paid calls and zero writes. No newer Original Forward scheduled run appeared in the current main schedule-run list as of 2026-12-26 12:00 UTC.
- Both 2026-12-26 current-form workflows ran on main while root hold #1119 remained unmerged. The source artifact is public because the repository is public; metadata only was inspected. The root hold gates future source capture and artifact uploads but does not remove existing artifacts. Owner review of artifacts #17911081126 and #17910409114 is separate; no deletion was performed.

### Fresh pre-match-only Supabase aggregate

A read-only aggregate queried only `public.odds_snapshots`; no prices, score/result tables or protected outcomes were selected. It returned 3,966 rows across 327 events, 3,915 rows with `snapshot_time_utc < commence_time_utc`, zero future events with strict pre-match rows, zero strict rows in the last seven days, and latest strict capture 2026-10-13 14:48:53 UTC. The table still lacks per-bookmaker source identity and source SHA, so it cannot reconstruct Bet365 → Pinnacle → Avg.

Supabase security advisor still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. `public.odds_snapshots` has RLS enabled. No DDL or policy changes were made; do not enable RLS without designing the intended policies.

### Root hold and provider constraints

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main above. Its eight PR checks and one push check are still the 2026-12-06 runs; they are exact to that unchanged head but not fresh. Its own description requires a fresh exact-head push/PR validation before manual merge. HUMAN-MERGE only; no merge or schedule change.
- Current StrikerAPI usage-rights documentation says free-plan storage, research, backtesting, own-model training and derived commercial outputs are allowed; raw/bulk feed, file, dataset or API redistribution is prohibited. It says it does not publish a source list per dataset and does not keep per-record revision history. The strict odds cut remains `minutes_before_scheduled_start > 0`; `is_pregame` alone is not sufficient. The endpoint page and OpenAPI schema still disagree on the `at_time.prices` container; the canonical wire shape and price convention remain unconfirmed. No StrikerAPI request or credit spend occurred.

### Safety state

- Original candidate SHA and 19-feature/weight contract unchanged; `active_lambda=0`, `shadow_lambda=1` research-only.
- No production `.pkl` changes, no Supabase writes/DDL, no paid The Odds API calls, no target-outcome reads/scoring, no model inference, no betting, no promotion, no main change, no cron or other-agent changes.
- The 160 current-season source rows are lagged feature inputs, not 160 eligible prospective forecasts and not evaluation-gate events. The 30-primary-completed-forecast gate remains closed.


## 2026-12-26 22:54 UTC — fresh original V2 runtime, pre-match-only database and exact-head PR recheck

**Main:** `84c9f61e0750e73d052a600b201c04a912edb5ae` (unchanged; last main commit 2026-12-06). This update records only workflow logs, candidate metadata, fixture identity/date metadata and strictly pre-kickoff quote timestamps. No raw 2026/27 CSV, odds payload, prices, scores, result or outcome fields were opened in this audit.

### Fresh main V2 workflows — 2026-12-26

- [Current-Form Source Capture #51944383189](https://github.com/MaksimBlud/football-ai/actions/runs/51944383189), scheduled on main, SUCCESS; completed 2026-12-26 11:59:19 UTC. Exact main SHA above. Job log: `feature_source_gate_passed=true`, `completed_primary_events=160`, `current_season_completed_prior_day_rows=160`, 10 old-season files / 11 total source files, frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 0 paid calls, 0 Supabase writes, `target_outcomes_scored=false`. Artifact #17911081126, 445,438 bytes; uploaded ZIP SHA-256 `a4c2b98fb88ff740579a1360b990e791283ec9ac04d24974e557454106c2cfe5`. Artifact was not downloaded/opened.
- [Original Forward-Only #51963701775](https://github.com/MaksimBlud/football-ai/actions/runs/51963701775), scheduled on main, SUCCESS; completed 2026-12-26 14:50:37 UTC. It verified the historical source archive SHA and 3,800 historical results across 10 source files, but reports `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, 0 paid calls and 0 writes. Artifact #17916914905, ZIP SHA-256 `8c2053d5d5e1832975fabc00b3c4f3e62b43e670a1e7705315c1901ffbd35a2f`.
- [Current-Form Forward-Only #51964213702](https://github.com/MaksimBlud/football-ai/actions/runs/51964213702), scheduled on main, SUCCESS; completed 2026-12-26 14:55:26 UTC. It verified parent source artifact #17911081126 and ZIP SHA above; reports 3,960 historical rows including 160 current-season rows, 11 source files, candidate SHA above, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, evaluation gate closed, 0 paid calls and 0 production/Supabase writes. Artifact #17918052769, ZIP SHA-256 `2f0a97a37f4194952a14d821f39288ff0dc842535474ad1f05c2076cef25ba4c`.
- [Free Real-Quote Diagnostic #51950476876](https://github.com/MaksimBlud/football-ai/actions/runs/51950476876), SUCCESS; mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`, 53 offline tests passed, 0 paid-provider requests and 0 Supabase writes. No real quote became eligible.

### Feature-source gate versus evaluation gate

The current-main source-capture implementation first queries only `match_date,home_team,away_team` from `public.league_finished_results` for SERIE_A 2026-2027. It selects no score/result/settlement columns for this gate. The 2026-12-26 job log reports 160 canonical completed primary-event identities, above the preregistered minimum of 30.

After that feature-input gate passed, the workflow fetched the current public CSV. The current-main `validate_current_season_csv` still calls `pd.read_csv(BytesIO(raw))` on the complete CSV before filtering to completed prior-day rows, and the complete raw CSV is included in the source artifact. The returned feature frame contains only completed prior-day rows; same-day/incomplete/future rows are excluded from feature construction. This is not proof that non-eligible CSV rows were never parsed. The 30-event feature-input gate was already open, but the stricter filtered-byte parser in [PR #1191](https://github.com/MaksimBlud/football-ai/pull/1191) remains unmerged and must be integrated before treating the source reader as fully outcome-isolated.

The separate prospective evaluation gate still requires 30 completed eligible prospective forecasts. Current-form Forward reports 0 captured forecasts and `outcome_gate_open=false`; therefore no prospective target outcomes were read or scored. The 160 lagged feature-source rows are not forecasts and do not count toward the evaluation gate.

### Fresh read-only Supabase checks

Queries selected only fixture identity/date and quote snapshot/kickoff metadata; no prices, score/result columns or outcome tables were selected.

- Strict pre-kickoff `public.odds_snapshots`: 3,915 rows / 327 distinct events across the inspected leagues.
- SERIE_A: 620 strict rows / 63 distinct events; latest strict snapshot 2026-10-13 14:48:53 UTC.
- Every inspected league had 0 strict pre-kickoff rows in the last seven days and 0 future events with a saved strict pre-kickoff snapshot.
- `public.league_finished_results` metadata for SERIE_A 2026-2027: 163 rows / 163 raw fixture identities, 2026-08-22 through 2026-12-20. The source-capture gate canonicalizes team aliases and reports 160 identities; these counts are not interchangeable without the canonicalization step.
- No Supabase write or DDL was performed.

### Exact-head PR state

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119): open, non-Draft, mergeable, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, exact HEAD `ae3e16a06533bfdfceb64a0edd0a71df7301dd20`; all 8 PR validation workflows completed SUCCESS on that exact head. It is the preferred manual root hold for the live/source workflows; no merge was performed.
- [PR #1290](https://github.com/MaksimBlud/football-ai/pull/1290): Draft, base main, exact HEAD `ab5b1e78b8c38cb94caf40bb38efd5898beb405d`; 6/6 PR validation workflows SUCCESS. It adds the same-day training/serving parity audit and synthetic regression. The audit reports exact original 3,799-row training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098` and no same-day mismatch in the pinned historical source.
- [PR #1291](https://github.com/MaksimBlud/football-ai/pull/1291): Draft, base main, exact HEAD `4982d5c59549e36f1a2c43fd9e9addc1000bb192`; 7/7 PR validation workflows SUCCESS, including 43 offline parser regression tests. It remains a parser only: no API request, private bundle capture, inference or market-anchor compatibility claim.
- [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225) remains the unmerged continuity refresh. Main's continuity file remains stale; this branch is the working record and must still be reviewed/merged manually.

### Provider and safety boundary

The current StrikerAPI `get_odds` page documents a one-to-seven-day date range and 40 matches per page, but its same page is internally inconsistent on cost: the endpoint summary says match=5 credits / day=10, while the REST instructions say each call costs 5. The parser accepts only `status=scheduled`, requires non-null per-book `captured_at` strictly before kickoff, and rejects same-day batch ranges; the official timing page says older `source=final` rows loaded after kickoff can have `captured_at=null`, which is not point-in-time evidence. No API key, StrikerAPI credit or provider request was used.

Football-Data's policy page (updated 2026-12-24) limits permitted personal/academic research automation to at most twice weekly and excludes automated AI-training projects. The current-main source-capture workflow remains daily and still uploads its raw source artifact. This is why the #1119 default-deny root hold remains the preferred manual action; its proposed change preserves existing cron expressions but disables live access and artifact upload by default.

Supabase Security Advisor continues to report five critical public tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No RLS, policy, schema or data changes were made. Do not enable RLS without designing and reviewing the intended access policies.

### Frozen model and evaluation state

The original candidate remains unchanged: artifact SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, 3,799 training rows, exactly 19 features and original frozen weights/scaler/imputer. `active_lambda=0` remains the market; `shadow_residual_lambda=1` remains research-only; stability gate remains failed; automatic promotion remains false. No prospective Brier/LogLoss comparison exists because the eligible forecast cohort is 0/30.

No main change, merge, production `.pkl` change, weight/contract change, paid The Odds API request, StrikerAPI request/credit, Supabase write/DDL, model promotion, bet or target-outcome evaluation read occurred in this update.


---

## 2026-12-27 — fresh V2 runtime, source-order audit, and get_odds target-outcome guard

### Fresh main and continuity state

- Fresh default branch is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` still begins with the 2026-10-18 entry; the current evidence remains on this existing direct-main documentation PR #1225, not on main.
- Main original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, original 19 features / 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, stability gate FAILED, no promotion.
- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014`: `main()` still calls `fetch_saved_upcoming_serie_a_quotes` at line 278 before `discover_archives` at line 279. The workflow has a separate source-attestation step before the command, but it does not pass one immutable verified archive receipt into the quote reader; the function re-discovers the archive after the quote read. Draft #1188 remains the source-first code repair and is not on main.
- Main `serie_a_v2_current_form_forward_capture.py` blob `326ac1921ce901a31aa6d73e6cbddb0782071964` discovers source archives at line 561 before reading saved quotes at line 580. This is a different, current-form path and does not repair Original Forward.

### Exact main runtime logs — 2026-12-26

- Original Forward [run #51963701775](https://github.com/MaksimBlud/football-ai/actions/runs/51963701775), job #160662543014: **71 tests passed**; real source attestation SUCCESS for artifact #17912414078 from source run #51950476876, 3,800 historical rows / 10 pre-prospective CSVs / archive SHA verified. Actual forward counters: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. A successful source attestation with zero quotes is not a prospective prediction.
- Current-Form Source Capture [run #51944383189](https://github.com/MaksimBlud/football-ai/actions/runs/51944383189), job #160601958532: **19 tests passed**; 160 prior-day current-season fixture inputs, 10 old-season files plus one current-season file, feature-input metadata gate passed, `paid_provider_calls=0`, `supabase_writes=0`, no target outcomes scored.
- Current-Form Forward [run #51964213702](https://github.com/MaksimBlud/football-ai/actions/runs/51964213702), job #160664131000: **53 tests passed**; verified source artifact #17911081126, SHA-256 `a4c2b98fb88ff740579a1360b990e791283ec9ac04d24974e557454106c2cfe5`, 3,960 historical rows / 160 current-season inputs / 11 files, source age 10,563 seconds at verification. Actual counters: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes unread/unscored, zero provider calls and zero writes.
- Free Real-Quote Diagnostic [run #51950476876](https://github.com/MaksimBlud/football-ai/actions/runs/51950476876): 53 tests passed; `quoted_fixtures=0`, `FUTURE_QUOTE=0`, `paid_provider_requests=0`, `supabase_writes=0`. Its source-order statistic is vacuous with no quote and must not be described as positive quote/source evidence.

### Read-only Supabase pre-match aggregates

- `public.odds_snapshots`, timestamps/event identity only: 3,966 total rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`, across 327 event IDs; zero strict rows in the last seven days; zero future events with a strict quote; latest strict snapshot 2026-10-13 14:48:53 UTC. No prices, scores or outcomes selected. The timestamp predicate is a chronology filter, not an immutable receipt: `created_at` is mutable by privileged writers.
- `public.league_finished_results`, Serie A season `2026-2027`, metadata projection only: 163 raw fixture identities; 160 after the frozen V2-local `Atalanta BC → Atalanta` canonicalization; latest match date 2026-12-20. The preregistered feature-input count threshold (30) is passed, but this count alone is not source attestation. The same metadata query found 152/163 rows with missing source and 163/163 with missing `source_updated_at_utc`. No score/result fields were selected.
- Separate target-outcome evaluation gate remains **0/30 eligible completed prospective forecasts**. No target outcomes were read or scored; no Brier/LogLoss comparison is admissible.

### StrikerAPI get_odds parser — exact-head regression update

- Existing [PR #1291](https://github.com/MaksimBlud/football-ai/pull/1291) received one additional outcome-blind regression: a guarded target row and nested home/away objects include `result`, `outcome` and score fields; any read raises. This closes a test-coverage gap in the previous non-target-only guard.
- Exact HEAD `a83c244e05ff75892a1a735505999108429da035`: [push run #52066068994](https://github.com/MaksimBlud/football-ai/actions/runs/52066068994) **49/49 PASS**, [PR parser run #52066073625](https://github.com/MaksimBlud/football-ai/actions/runs/52066073625) **49/49 PASS**, and **7/7** exact-PR repository validations SUCCESS (Research #52066073364, Serie A #52066073624, Bundesliga #52066073342, Ligue 1 #52066073312, Eredivisie #52066073360, Product #52066073299, plus the parser check).
- The parser remains offline-only and not wired to live collection or inference. It accepts only scheduled Serie A fixtures, strict `minutes_before_scheduled_start > 0`, exact fixture identity and source/schedule/quote witness/SHA binding; batch responses require `next_offset=null`, integer `game_count == len(games)`, first page only and at most 40 rows. Bet365 then Pinnacle are selected; Avg is deliberately not substituted. `market_anchor_available=false`, `source_compatibility_status=UNVERIFIED`, no probabilities or forecasts.
- Current official [get_odds documentation](https://strikerapi.com/docs/get-odds) shows completed-match responses may contain scores, result and outcome fields, so the parser's scheduled-only / outcome-blind contract is necessary. [Timing and rights](https://strikerapi.com/docs/timing-and-rights) requires a strict scheduled-start cut using positive `minutes_before_scheduled_start`, says no complete revision history is retained, and does not publish a source list per dataset. The exact-byte SHA chain proves what this project received and witness order, not upstream lineage or provider immutability.
- Official pricing wording remains inconsistent across the endpoint summary and cost table; the existing planner conservatively treats a UTC day batch as 10 credits and a single-game request as 5, with no claimed pagination savings. Free allowance is 500 credits per month; no API key or credits were used.

### Remaining holds and safety

- Draft source-first [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188) remains stacked and is not on main. The direct-main default-deny root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open/non-Draft and exact-head CI is 8/8 SUCCESS; HUMAN-MERGE only. Direct-main continuity [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225) remains Open/non-Draft and exact-head CI is 7/7 SUCCESS; no merge performed.
- Current-form StrikerAPI source integration [PR #1287](https://github.com/MaksimBlud/football-ai/pull/1287) and witnessed frozen-feature integration [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) remain Draft/stacked; no live StrikerAPI request or real 19-feature inference has been executed.
- Supabase Security Advisor continues to report RLS disabled on five public tables (`teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`). This run did not change policies or schema. Do not enable RLS without a separately reviewed policy plan.
- No Supabase writes/DDL, paid The Odds API calls, StrikerAPI requests/credits, cron/schedule changes, production `.pkl` changes, target-outcome reads, model refit, threshold tuning, bets, promotion, main update or merge occurred.


## 2026-12-27 12:15 UTC — get_odds row-count contract correction and fresh V2 provenance

### Frozen candidate and gates

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The main candidate file `research/models/market_anchor_v2_serie_a_frozen_candidate.json` still has Git blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, frozen artifact SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, 3,799 training rows, the original 19-feature order and 20×2 weights. `active_lambda=0`, `shadow_residual_lambda=1`, stability gate FAILED, automatic promotion false, opened 2026/27 outcomes unused.
- Read-only metadata query for Serie A 2026/27: 163 raw fixture identities / 160 after the frozen V2-local Atalanta alias; 152/163 rows have missing `source`; 163/163 have missing `source_updated_at_utc`. Date span 2026-08-22 through 2026-12-20; latest persisted timestamp 2026-12-22 06:31:35 UTC. The 160 count passes only the lagged feature-input gate; it is not source provenance and does not open the target-outcome evaluation gate.
- Read-only Serie A `odds_snapshots` aggregate: 625 rows; 620 satisfy `snapshot_time_utc < commence_time_utc`, across 63 event IDs; zero future-event rows and zero strict rows in the last seven days; latest strict snapshot 2026-10-13 14:48:53 UTC. The additional `snapshot_time_utc < created_at < commence_time_utc` predicate is only quote-before-persistence-before-kickoff chronology; it is not an immutable source-archive witness and does not prove source-before-quote.
- Evaluation remains **0/30 eligible prospective forecasts**. No protected target outcomes were read or scored; no Brier/LogLoss comparison is admissible.

### Original Forward source order and root hold

- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still reads saved quotes at line 278 before discovering source archives at line 279. Current-Form Forward is a separate path and is source-first (archive discovery/verification before saved quotes); it does not repair Original Forward.
- Fresh main Current-Form Source Capture [run #52106400419](https://github.com/MaksimBlud/football-ai/actions/runs/52106400419) completed 2026-12-27 12:11 UTC: 160 prior-day current-season fixture inputs, 3,960 historical match rows, 11 source files, candidate SHA verified, artifact #17974981661 with SHA-256 `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`; `paid_provider_calls=0`, `supabase_writes=0`, no target outcomes scored. Current-Form Forward [run #52106516608](https://github.com/MaksimBlud/football-ai/actions/runs/52106516608) verified that exact parent artifact at 52 seconds old, with source verification SUCCESS, but found `quotes_seen=0`, `v2_current_form_shadow_captured=0`, and `target_outcomes_read=false` / `target_outcomes_scored=false`. These are Current-Form runs, not Original Forward, and do not constitute a prospective prediction.
- The current-form source archive still comes from Football-Data CSV, not StrikerAPI. The provider's current fair-data policy limits free-file use to personal/academic research via manual download or light automation no more than twice weekly, and says it is not intended for commercial or AI data-training projects using automated bots/scrapers. The daily scheduled capture therefore must not be treated as cleared for ongoing automated V2 data use without rights confirmation or migration to an allowed source; see [official fair data usage policy](https://football-data.co.uk/contact.php). Root hold #1119 includes this current-form source-capture workflow and preserves its schedule while default-denying live access/artifact uploads.
- Direct-main [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `ae3e16a06533bfdfceb64a0edd0a71df7301dd20`, remains Open/non-Draft, based directly on fresh main, with 8/8 exact-head CI SUCCESS (including [frozen candidate recovery](https://github.com/MaksimBlud/football-ai/actions/runs/52004343508) and [frozen shadow tests](https://github.com/MaksimBlud/football-ai/actions/runs/52004343464)). It is the root default-deny hold; HUMAN-MERGE only.
- Source-first repair [PR #1188](https://github.com/MaksimBlud/football-ai/pull/1188), HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`, remains Draft/stacked on a non-main base; its one exact-head shadow workflow passes, but the fix is not on main. Do not duplicate or merge it independently of its root chain.

### StrikerAPI evidence and new parser regression

- Official `get_odds` OpenAPI says `count` is sportsbook line rows across returned matches, `book_rows` is the same count, and `game_count` is the match count. Its own example reports `count=16` and `book_rows=16` while the rendered example displays only two `books[]` objects. Therefore the parser must not assume `count == sum(len(games[].books))`; that unsupported assertion was removed from the initial Draft #1293 before any merge. The final [PR #1293](https://github.com/MaksimBlud/football-ai/pull/1293) only requires present, non-negative integer-valued `count`/`book_rows` and equality between them; existing `game_count == len(games)` and `next_offset is null` remain the page guards. It explicitly does **not** claim independent proof that every bookmaker row is present.
- Final #1293 exact HEAD `32f1264a5f2e2ef0ab92c2102237824ba0d23946`: [push exact-head run #52106695513](https://github.com/MaksimBlud/football-ai/actions/runs/52106695513) SUCCESS, **58 offline tests passed**, and the log confirms expected SHA equals checked-out SHA. Draft child of #1291; do not merge independently.
- Parent [PR #1291](https://github.com/MaksimBlud/football-ai/pull/1291), HEAD `ce6336e14359024717cf4b9fda14ee4be4fe20f1`, has 7/7 exact-head PR checks SUCCESS plus a successful push run. It remains Draft and offline-only. [PR #1292](https://github.com/MaksimBlud/football-ai/pull/1292), HEAD `77d7c399528f8c15347e7d5c0b54cb7de6fbbe9a`, has 2/2 exact-head PR workflows and 2/2 push workflows SUCCESS; it is stacked on #1286. [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288), HEAD `91f20407b641ac413827af0a8d24c4832e998e62`, has 3/3 exact-head PR workflows SUCCESS; it is stacked on #1286. None of these runs made a live provider request.
- The 19-feature StrikerAPI bridge still reports 15 observed / four original card-derived features left on frozen imputer medians (`diff_yellow_5`, `diff_yellow_10`, `diff_red_5`, `diff_red_10`). Provider sample fields are not yet proven semantically equivalent to the original training source. No weights, feature order, medians or candidate artifact changed.
- The #1288 capture entrypoints are manual-only and write raw source/quote bundles to an owner-only local directory outside the repository and GitHub workspace; they do not upload raw bundles or write Supabase. GitHub Actions runners are ephemeral, so this is not yet a durable automated prospective archive. No live StrikerAPI request, API key use or credits were spent.

### Free-provider budget and safety

- Current StrikerAPI docs permit storage, research, backtesting and training on the free plan; the free allowance is 500 credits/month. `get_game` costs 5 credits per match (up to 10 IDs per HTTP request but still charged per match); the 115-match source-history estimate is 575 credits before quote days. `get_odds` date batches cost 10 credits/day, up to 40 matches/page. This requires a multi-month free-credit plan; no provider request was made.
- No Supabase write/DDL, paid The Odds API call, provider request/credit spend, target-outcome read, inference, training/refit, threshold tuning, production `.pkl` change, promotion, bet, main update, merge, cron/schedule change or other-agent change occurred in this iteration.

## 2026-12-27 12:24 UTC — exact-head follow-up for get_odds row-count parser

- Fresh PR metadata confirms [PR #1293](https://github.com/MaksimBlud/football-ai/pull/1293) remains Draft and stacked on [PR #1291](https://github.com/MaksimBlud/football-ai/pull/1291), with exact current HEAD `94ebe015e0d6a68c19912eddc97f59056426005e` and base SHA `ce6336e14359024717cf4b9fda14ee4be4fe20f1`. Its branch-only exact-head workflow [run #52107229999](https://github.com/MaksimBlud/football-ai/actions/runs/52107229999) completed SUCCESS on that SHA; the job log records **59 offline tests passed** and confirms expected SHA equals checked-out SHA. No PR-event run was returned for this stacked base; do not describe this as a PR-specific check or as multi-workflow CI.
- The final parser requires date-batch `count` and `book_rows` to be present, non-negative integer-valued JSON numbers and equal; `game_count` accepts integer-valued numeric JSON and must equal the returned `games` page length; `next_offset` must be null. It deliberately does not equate aggregate book-row totals with the visible `books[]` array length because the official rendered example reports 16 rows while showing two example objects. This is metadata-consistency validation, not independent proof that every bookmaker row was returned. No live StrikerAPI request or credit spend occurred.
- No model inference, target-outcome access, Supabase write/DDL, production artifact change, main update or merge occurred.


## 2026-12-27 12:53 UTC — fresh Supabase, source-artifact and provider-rights verification

- Fresh main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main remains the older 2026-10-18 baseline. This entry is appended only to the existing documentation PR #1225 branch; no main update or merge.
- Real scheduled Current-Form Source Capture [run #52106400419](https://github.com/MaksimBlud/football-ai/actions/runs/52106400419) completed SUCCESS on main SHA above. Its artifact [#17974981661](https://github.com/MaksimBlud/football-ai/actions/runs/52106400419) contains ten old-season CSVs (3,800 rows) plus one current-season CSV (160 strictly prior-day rows). The source is still Football-Data, not StrikerAPI. Manifest: 160 metadata-only primary identities passed the feature-input gate; only `match_date,home_team,away_team` were selected from Supabase for that gate; `target_outcomes_read=false`, `paid_provider_calls=0`, `supabase_writes=0`. Current CSV SHA-256 `87c891ce0421128c0a4d456c317d9c4050f04f6a742c3e95a065311b2f5518d0`. The outer source artifact ZIP SHA-256 was independently recomputed from the downloaded Actions artifact and equals `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`.
- Real Current-Form Forward [run #52106516608](https://github.com/MaksimBlud/football-ai/actions/runs/52106516608) completed SUCCESS on the same main SHA. Its report artifact #17974752551 verifies source artifact #17974981661, exact outer ZIP SHA, parent run completion before quote preview, and source age 52 seconds. It contains `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `active_lambda=0`, `shadow_residual_lambda=1`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and `evaluation_gate_open=false`. This is real source-transfer attestation, not a prediction or quality evaluation.
- Read-only Supabase metadata refresh: `league_finished_results` for Serie A 2026-2027 has 163 raw fixture identities, 11 rows with a non-empty source, 0 with `source_updated_at_utc`, and latest `persisted_at_utc=2026-12-22 06:31:35.723006+00`. Original V2 alias canonicalization maps the known Atalanta name variant to 160 unique primary identities; this passes the 30-event feature-input gate only, not the prospective evaluation gate. `odds_snapshots` has 625 Serie A rows / 63 events; 620 rows / 63 events satisfy `snapshot_time_utc < created_at < commence_time_utc`; zero strictly pregame snapshots are for future events; latest strict snapshot is 2026-10-13 14:48:53 UTC. No prices or result columns were selected.
- Current official StrikerAPI rights documentation explicitly permits storing data, deriving values, research, backtesting and training one's own models on every plan, including free, while the account remains open. It prohibits redistributing raw/bulk odds or data as a dataset/feed/file/API. The provider also states its data is best-effort and may be incomplete, late, duplicated or corrected; it does not retain a general revision history. See [usage rights](https://strikerapi.com/docs/usage-rights) and [data timing and rights](https://strikerapi.com/docs/timing-and-rights). This makes StrikerAPI a viable rights-cleared research candidate, subject to strict endpoint-specific point-in-time checks and source compatibility validation.
- Current `get_odds` docs: game lookup costs 5 credits; date/day batch is 10 credits per day, up to 7 days and 40 games/page; free plan is 500 credits/month. Finished-game responses can include scores/results/outcomes, so only scheduled fixtures and outcome-blind allowlisted fields may be consumed. For strict pre-kickoff, `minutes_before_scheduled_start > 0` is required. A `source=final` row's `captured_at` is the provider's last-fetch time, not necessarily when the price was set; null capture time is not point-in-time evidence. [get_odds contract](https://strikerapi.com/docs/get-odds).
- PR #1293 exact current HEAD `94ebe015e0d6a68c19912eddc97f59056426005e` has only its branch push workflow [#52107229999](https://github.com/MaksimBlud/football-ai/actions/runs/52107229999) SUCCESS with 59 offline tests; it is Draft/stacked on #1291. It validates metadata consistency but does not independently prove every sportsbook row is present, and no provider request or credit spend occurred. The get_odds source-compatibility flag remains UNVERIFIED; do not feed it into frozen V2 inference yet.
- Main's Original Forward reader remains unsafe in operation order: `serie_a_v2_forward_capture.py::main()` calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`. Existing source-first repair #1188 remains Draft/stacked and not on main. Root default-deny PR #1119 remains open/non-Draft, direct on main, HUMAN-MERGE only. The just-completed daily Football-Data source capture demonstrates why the root hold matters: no more automated Football-Data AI-training capture should be treated as cleared while rights remain unresolved. Do not change schedules or other agents; no merge was performed.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 frozen features, weights, medians and scaler unchanged; `active_lambda=0`, `shadow_lambda=1), stability gate FAILED. Four card-derived features remain on original medians pending semantic parity proof. Prospective evaluation remains 0/30; Brier/LogLoss not available.
- Security metadata inspection also surfaced a separate critical Supabase RLS finding: five public tables have RLS disabled (`teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`). No DDL was run. Enabling RLS without deliberate policies can block the application; handle separately with owner review.
- No provider request, StrikerAPI credit spend, The Odds API call, Supabase write/DDL, target-outcome read, inference, training/refit, threshold tuning, production `.pkl` change, promotion, bet, main update, merge, workflow schedule change or other-agent change occurred in this run.


---

## 2026-12-27 — latest Original V2 runtime, read-only Supabase and parser hardening

### Fresh main and frozen candidate

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main still contains the older 2026-10-18 baseline. This refresh is on the existing direct-main documentation PR #1225 only.
- Original frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`; 3,799 training rows; exactly 19 features and 20×2 weights. `active_lambda=0`, `shadow_lambda=1` research-only, stability gate FAILED, automatic promotion false. No candidate, medians, scaler, weights, feature order or production `.pkl` changed.

### New actual main run — Free Real-Quote Diagnostic

- [Run #52112692644](https://github.com/MaksimBlud/football-ai/actions/runs/52112692644), job #161139134333, completed SUCCESS on main SHA above. The job log confirms **53 offline tests passed**, then 10 public HTTP requests to the configured Football-Data historical CSV URLs and 3,800 historical rows across ten source files.
- Actual diagnostic report fields: `feature_count=19`, `quoted_fixtures=0`, `diagnostic_scored=0`, `feature_rows_with_all_19_observed=0`, `feature_rows_all_median_imputed=0`, `eligible_for_frozen_prospective_cohort=false`, `eligible_for_product_publication=false`, `mode=RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`, `paid_provider_requests=0`, `public_http_requests=10`, `supabase_writes=0`, `no_bet=true`.
- Artifact [#17977486910](https://github.com/MaksimBlud/football-ai/actions/runs/52112692644) was uploaded at 2026-12-27 13:04:44 UTC, 425,065 bytes. GitHub's uploaded artifact ZIP SHA-256 from the job log: `93854d4b48b6c1eaeaf3ad55b73f36ca28b3e61f3d104d5d46f77b98c4110f4c`. This is the outer GitHub artifact ZIP digest, not a claim about each inner CSV; the artifact bytes were not downloaded/opened in this check.
- The workflow job had `SUPABASE_URL` / `SUPABASE_KEY` in its job environment and its diagnostic code reads existing saved upcoming quotes. The resulting report has zero quoted fixtures and zero scored diagnostics. It did not create a V2 prospective forecast, did not prove source-before-quote, and is explicitly marked unverified provenance. No paid provider request or Supabase write occurred.
- This is not the Original Forward workflow. The latest main schedule/workflow-run lists did not contain a new `Serie A V2 Original Forward-Only Preview` run after the previously recorded [#51963701775](https://github.com/MaksimBlud/football-ai/actions/runs/51963701775). The main Original Forward code blob remains `5db02cbd1367ed25b994b152acf371421859a014`; its `main()` still reads saved quotes before discovering source archives. Draft/stacked #1188 remains the source-first code repair and is not on main.

### Read-only Supabase pre-match metadata — current refresh

Only aggregate identity/date/source and quote-time/kickoff columns were selected. No price, score, result, settlement or target-outcome columns were selected.

- `public.odds_snapshots`, SERIE_A: 625 rows / 63 distinct events; 620 rows / 63 events satisfy `snapshot_time_utc < commence_time_utc`; zero strict pre-match rows for future events; zero strict rows in the last seven days; latest strict snapshot remains 2026-10-13 14:48:53 UTC.
- Across every league returned by the same aggregate, strict future pre-match rows and strict captures in the last seven days were both zero.
- `public.league_finished_results`, SERIE_A 2026-2027: 163 rows / 163 raw fixture identities; 11 rows have non-empty `source`; zero have `source_updated_at_utc`; match dates run 2026-08-22 through 2026-12-20; latest persisted timestamp is 2026-12-22 06:31:35 UTC. The original V2-local Atalanta alias canonicalization yields 160 identities; this passes only the lagged feature-input threshold of 30, not the prospective evaluation gate.
- No Supabase write or DDL occurred. Security metadata again reports RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. Keep this as a separate owner-reviewed security issue; do not enable RLS without deliberate policies.

### Root hold and current exact-head PRs

- Direct-main [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable, base `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`, exact HEAD `ae3e16a06533bfdfceb64a0edd0a71df7301dd20`. Its eight PR validations are SUCCESS on synthetic merge ref `7d882dd70d1682a0ae9adda77e3d394ae7475d68` (PR head `ae3e16a06533bfdfceb64a0edd0a71df7301dd20` merged into base `84c9f61e0750e73d052a600b201c04a912edb5ae`); no push run exists for this current head. Patch review confirms it sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes Supabase credentials from job-wide environments, gates live source/quote access and artifact upload in the Original Forward, Current-Form and Free Diagnostic workflows, and pins the referenced GitHub Actions. Existing cron expressions are unchanged. This is the preferred manual root hold; HUMAN-MERGE only.
- [PR #1291](https://github.com/MaksimBlud/football-ai/pull/1291) remains Draft on main, exact HEAD `ce6336e14359024717cf4b9fda14ee4be4fe20f1`, with custom exact-head parser PR run #52084180223 (54 offline tests; expected SHA equals checked-out SHA) plus six repository PR validations SUCCESS, and an exact-head push run #52084173868. It is an offline outcome-blind `get_odds` parser only; no provider call or credit spend.
- [PR #1292](https://github.com/MaksimBlud/football-ai/pull/1292) remains Draft/stacked on #1286, exact HEAD `77d7c399528f8c15347e7d5c0b54cb7de6fbbe9a`, with custom exact-head PR run #52098552362 (expected SHA equals checked-out SHA; nine offline suites) plus one additional PR workflow SUCCESS, and 2/2 push workflows SUCCESS. Its owner-token identity preflight prevents a non-owner Actions token from spending a provider credit before the final witness would be rejected.
- [PR #1293](https://github.com/MaksimBlud/football-ai/pull/1293) remains Draft/stacked on #1291. Its new exact HEAD is `19fc0e6aff1980e5d5174dd73ffa3feea1d2ab1d`; push run [#52119430490](https://github.com/MaksimBlud/football-ai/actions/runs/52119430490) completed SUCCESS with **60 offline tests passed**, and the job log confirms expected SHA equals checked-out SHA. This is push-only exact-head CI; no PR-event run was returned for the stacked base.
- The #1293 follow-up adds a necessary lower-bound consistency check: aggregate `count` / `book_rows` cannot be smaller than the visible target fixture's `books[]` rows. It does not equate aggregate count with the rendered books array and does not claim that every bookmaker row is present. No live StrikerAPI request or credit spend occurred.

### Provider and scientific boundary

- Current official [StrikerAPI get_odds OpenAPI](https://mcp.strikerapi.com/openapi.json) defines `count` as total sportsbook line rows across returned matches, `book_rows` as the same count, and `game_count` as the number of matches. A book's `captured_at` is when its closing line was captured; `minutes_before_scheduled_start` is negative if captured after kickoff and null when no scheduled start exists. Finished-game responses can include scores, result and outcome, so only scheduled fixtures and allowlisted outcome-blind fields may be consumed. A `source=final` row with null capture time is not point-in-time evidence.
- Official [StrikerAPI usage rights](https://strikerapi.com/docs/usage-rights) permit storage, research, backtesting and own-model training on the free plan while the account remains open; raw/bulk odds or dataset/feed/file/API redistribution is prohibited. Current docs show 500 free credits/month; `get_odds` costs 5 credits for a single game or 10 credits per UTC day batch (up to seven days, 40 matches/page); `get_line_at_time` costs 5 credits per call. No API key, StrikerAPI request or credit was used.
- The current [Football-Data fair-data policy](https://football-data.co.uk/contact.php) excludes automated AI-training projects and limits permitted free research automation to no more than twice weekly. The main free diagnostic still runs on a daily schedule and fetched ten Football-Data CSVs in this run; that run must not be treated as rights-cleared ongoing V2 data collection. Root hold #1119 is the safe manual control; no schedule was changed here.
- Feature-input identities (160) are not prospective forecasts. The independent target-outcome evaluation gate remains **0/30 eligible completed prospective forecasts**. No protected 2026/27 outcome was read or scored; no Brier/LogLoss comparison is admissible.

### Safety state

No main change, merge, production `.pkl` change, weight/contract change, paid The Odds API request, StrikerAPI request/credit spend, Supabase write/DDL, target-outcome read, model inference, training/refit, threshold tuning, bet, promotion, cron change or other-agent setting change occurred in this update.


---

## 2026-12-27 — CI checkout provenance correction

This note supersedes any earlier wording in this document that described the current #1119 or #1225 PR-event validation sets as direct source-branch exact-head runs.

- **PR #1119:** all eight PR-event workflows completed SUCCESS, but the inspected Research, Recovery and Frozen V2 Shadow jobs checked out GitHub's synthetic merge ref `7d882dd70d1682a0ae9adda77e3d394ae7475d68`, which merges source head `ae3e16a06533bfdfceb64a0edd0a71df7301dd20` into main `84c9f61e0750e73d052a600b201c04a912edb5ae`. `fetch_commit_workflow_runs(event="push")` returned no run for the current source head. The PR branch already contains a push trigger for `Serie A Frozen V2 Shadow Tests`, but no current-head push run is available. The old push run on `2ad94f559a4e43a65379d9857d7c625e6908bf6f` is not evidence for the current head. Thus #1119 has **8/8 successful merge-ref PR validations, but no fresh exact-source-HEAD push validation**. It remains a manual review candidate, not an exact-head-complete candidate; an owner-side push or equivalent exact-head run is still required before describing it as fully revalidated.
- **PR #1225:** the seven PR-event workflows completed SUCCESS. The inspected Research job checked out synthetic merge ref `9dc26020670404fffb2292849dd262d61939cf94`, merging source head `9b64382dd08473c37b5f121e5735dc310079d043` into main `84c9f61e0750e73d052a600b201c04a912edb5ae`. No branch-push run was returned for the documentation head. Record this as **7/7 successful PR merge-ref validations**, not direct source-head CI.
- **PR #1291:** its custom parser PR run [#52084180223](https://github.com/MaksimBlud/football-ai/actions/runs/52084180223) explicitly checked out and asserted `ce6336e14359024717cf4b9fda14ee4be4fe20f1`, passing 54 offline tests. Its exact-head push run [#52084173868](https://github.com/MaksimBlud/football-ai/actions/runs/52084173868) also succeeded. The six other repository PR validations are separate PR-event checks.
- **PR #1292:** custom exact-head run [#52098552362](https://github.com/MaksimBlud/football-ai/actions/runs/52098552362) explicitly confirmed expected SHA equals checked-out SHA `77d7c399528f8c15347e7d5c0b54cb7de6fbbe9a`; nine offline suites passed. Its other PR workflow and two push workflows also succeeded.
- **PR #1288:** custom exact-head run [#51986282176](https://github.com/MaksimBlud/football-ai/actions/runs/51986282176) explicitly confirmed expected SHA equals checked-out SHA `91f20407b641ac413827af0a8d24c4832e998e62`; 78 offline tests passed. This remains a Draft child of #1286.
- **PR #1293:** branch push [#52119430490](https://github.com/MaksimBlud/football-ai/actions/runs/52119430490) explicitly checked out exact HEAD `19fc0e6aff1980e5d5174dd73ffa3feea1d2ab1d`; 60 offline tests passed. No PR-event run was returned for its stacked base.

No workflow dispatch, provider request, credit spend, Supabase write/DDL, model inference, merge, or main update was used to produce these CI checks.


---

## 2026-12-27 — exact-source validation completed for root hold; final PR state

### Root hold #1119 — updated source HEAD

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable, directly based on main `84c9f61e0750e73d052a600b201c04a912edb5ae`. Updated exact source HEAD: `8473282a7d35c2058c526e2fce02b54a19c39ffe`.
- The V2-specific PR workflows now explicitly checkout `github.event.pull_request.head.sha` and assert it equals `git rev-parse HEAD`:
  - [Frozen V2 Shadow Tests #52120959431](https://github.com/MaksimBlud/football-ai/actions/runs/52120959431): SUCCESS, exact source SHA confirmed, **118 tests passed**, and no production `.pkl` changes relative to main.
  - [Frozen Candidate Recovery #52120959452](https://github.com/MaksimBlud/football-ai/actions/runs/52120959452): SUCCESS, exact source SHA confirmed, **64 tests passed**, frozen candidate recovery checks and production `.pkl` guard passed.
- All eight PR-event workflows on the new head completed SUCCESS. The two V2-specific checks above test the exact source head; the general repository PR validation workflows still use GitHub's synthetic merge ref. No branch-push run was returned, but the critical V2 shadow/recovery checks are now exact-source validated during the PR event.
- This remains HUMAN-MERGE only. The root hold gates live source/quote access and source/report artifact uploads while preserving existing cron expressions. No main change or merge occurred.

### Documentation PR #1225 — latest CI provenance

- Updated documentation HEAD: `324101736cec4e35aa6b29744e7e1d67eec0028f`.
- All seven PR validations completed SUCCESS. The inspected Research validation [#52120547106](https://github.com/MaksimBlud/football-ai/actions/runs/52120547106) checked out synthetic merge ref `eaef74aa6078a39d478514bc1e691145f6ac0631`, merging the documentation HEAD into main `84c9f61e0750e73d052a600b201c04a912edb5ae`. Record this as **7/7 merge-ref PR validations**, not a direct branch-push exact-head run.

### Credit plan and remaining 30-event cost gap

- Draft [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) remains offline-only at HEAD `f15d180b6437859b8179af77a5a3fff84c5da758`. Its dedicated workflow [push #52055304147](https://github.com/MaksimBlud/football-ai/actions/runs/52055304147) and [PR #52055308183](https://github.com/MaksimBlud/football-ai/actions/runs/52055308183) both checked out and asserted that exact source SHA; **56 tests passed** in each.
- Its current conservative `get_odds` planner uses at most four days per quote batch (provider refresh horizon), at most 40 scheduled matches per page, 5 credits per single-game request and 10 credits per UTC date in a batch. A synthetic 12-target/4-day example costs 40 quote credits plus 2 schedule-discovery credits; together with the 581-credit historical source plan this is 623 credits across two free periods.
- A full 30-primary-event cohort spread across multiple rolling windows is still **not fully budgeted**: later windows need refreshed schedule/history metadata and incremental completed-game detail captures before their own quotes. The current combined planner explicitly does not claim that its one-window 623-credit example is the full 30-event cohort cost. No live request or credit spend occurred.

### Evaluation status

The candidate remains frozen and unchanged. The feature-input identity count remains 160 after original alias canonicalization; this is not 160 forecasts. The preregistered prospective evaluation gate remains **0/30 eligible completed forecasts**. No protected target outcome was read or scored, so no Brier/LogLoss comparison or superiority claim is available.


## 2026-12-27 15:00 UTC — fresh runtime, exact-head planner hardening, and remaining V2 blockers

Fresh main was re-read at `84c9f61e0750e73d052a600b201c04a912edb5ae`. The main copy of this document remains older than the open continuity-refresh PR; do not treat that PR as merged.

### Main runtime evidence (read-only)

- [Serie A V2 Free Real-Quote Diagnostic #52112692644](https://github.com/MaksimBlud/football-ai/actions/runs/52112692644), main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, completed successfully on 2026-12-27 13:03 UTC.
- Artifact #17977486910, GitHub digest `sha256:93854d4b48b6c1eaeaf3ad55b73f36ca28b3e61f3d104d5d46f77b98c4110f4c`; downloaded bytes were independently SHA-256 checked in this run and matched exactly.
- The artifact contains ten Football-Data CSVs for 2016/17–2025/26, 3,800 historical rows, and the diagnostic JSON. It explicitly reports `2026_27_public_results_downloaded=false`, `quoted_fixtures=0`, `diagnostic_scored=0`, `paid_provider_requests=0`, `supabase_writes=0`, and `eligible_for_frozen_prospective_cohort=false`. The run's offline regression suite reported 53 passed.
- [Current-Form Forward-Only Preview #52106516608](https://github.com/MaksimBlud/football-ai/actions/runs/52106516608), completed successfully at 12:11 UTC. Its log attests the exact preceding Current-Form Source Capture #52106400419: 3,960 historical rows, 160 current-season feature-input identities, source parent completed before the quote-check clock, source ZIP SHA `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`, and 52-second age at verification. The forward output still had `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. The raw current-season source artifact was not opened in this run.
- Supabase read-only query on 2026-12-27 14:50 UTC selected only pre-match odds metadata from `public.odds_snapshots`: future snapshot rows=0, future events=0, strictly pre-kickoff future rows=0. No prices or result fields were selected.

### New offline rolling quote-plan validation

Existing [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) was extended in its own branch after comparing the rolling 30-event budget combiner with the underlying `plan_get_odds_quote_requests` output. The combiner previously reconciled target IDs and aggregate credits but did not prove that the declared single-game UTC date or date-batch range actually contained each target kickoff, nor that the quote planner request clock equalled the window quote clock.

New exact HEAD: `4ab4af12bc6352f547c09282b512bc480f1ee224` (base main SHA unchanged). It now checks exact request timestamp, single-game date/body, date-batch inclusive range and target kickoff coverage, four-day horizon, exact request body, caller-supplied-but-unattested schedule counts, and summary/call/credit reconciliation. Regression coverage includes mismatched single-game date, quote-clock mismatch, out-of-range batch, malformed batch body, and a valid one-day batch.

- Dedicated exact-head offline workflow: [#52126598140](https://github.com/MaksimBlud/football-ai/actions/runs/52126598140) SUCCESS; 56 tests PASS; frozen feature-source Git blobs verified; frozen candidate and production `.pkl` unchanged.
- Repository PR validation on this exact HEAD: 7/7 SUCCESS, including [Research #52126598136](https://github.com/MaksimBlud/football-ai/actions/runs/52126598136).
- PR #1241 remains Draft, open, based directly on main. No provider request, free credit spend, Supabase operation, outcome read, model inference, production artifact change, main update or merge.

### Open PR dependency / overlap status

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): current HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe`, base main, 8/8 exact-head PR workflows SUCCESS. Default-deny root hold remains unmerged.
- [#1130](https://github.com/MaksimBlud/football-ai/pull/1130): current HEAD `ba572ac97708513fd0aadd67d379635975206520`, same base main, 8/8 exact-head PR workflows SUCCESS. It overlaps the same live-access hold but adds a dedicated validation workflow; do not merge both without reconciling overlapping workflow edits. HUMAN-MERGE remains mandatory.
- [#1188](https://github.com/MaksimBlud/football-ai/pull/1188): source-before-quote fix remains Draft/stacked; exact HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`.
- [#1191](https://github.com/MaksimBlud/football-ai/pull/1191): outcome-blind prior-day current-form parser remains Draft/stacked; exact HEAD `dfb15413a07354ec598ddb861789f5f8c2d23f41`.
- [#1291](https://github.com/MaksimBlud/football-ai/pull/1291): outcome-blind StrikerAPI `get_odds` parser is Draft but based directly on main; exact HEAD `ce6336e14359024717cf4b9fda14ee4be4fe20f1`, 7/7 exact-head PR workflows SUCCESS. Its parser deliberately leaves `market_anchor_available=false` and `source_compatibility_status=UNVERIFIED`.
- [#1293](https://github.com/MaksimBlud/football-ai/pull/1293): date-batch row-count metadata extension is stacked on #1291; exact HEAD `19fc0e6aff1980e5d5174dd73ffa3feea1d2ab1d`. Its exact-head push check succeeded, but no pull_request-event validation exists while it is stacked. Do not call it fully PR-validated; first resolve #1291 through HUMAN-MERGE, then restack/revalidate #1293 on fresh main.

### Provider and evaluation limits

The current StrikerAPI public `get_odds` page (checked 2026-12-27) documents 500 free credits/month, date batches up to 40 matches/page, and outcome/result fields in the response. The timing guide warns that `captured_at=null` means the final pre-game line was first loaded after start and has no point-in-time capture; such rows are not admissible. Strict source capture must use a known `captured_at` and positive `minutes_before_scheduled_start`, while the parser must not touch score/result/outcome fields. No StrikerAPI request or credit spend was made in this run.
Football-Data's policy page checked 2026-12-27 still limits free CSV use to personal/academic research with manual or light (at most twice weekly) automation and excludes automated AI-training projects. The daily automated main workflow remains a rights blocker; the default-deny PRs above are still unmerged.

### Frozen model / scientific status

Original `MARKET_ANCHOR_1X2_V2` candidate remains unchanged: artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 frozen features, original weights, `active_lambda=0`, `shadow_lambda=1`, stability gate failed, automatic promotion false. No new prospective quote or shadow inference exists. The independent 30-primary-event evaluation cohort remains 0/30; Brier/LogLoss versus the market are not available. Do not claim V2 superiority.

No main change, merge, production `.pkl` modification, frozen contract/weight/lambda change, Supabase write/DDL, paid Odds API call, StrikerAPI call/credit spend, cron change, training/refit, promotion, bet, or protected prospective outcome read occurred in this run.


## 2026-12-27 15:07 UTC — follow-up on free-credit cap and original-forward scheduling

### Exact-head update to PR #1241

[PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) now has exact HEAD `a41e0fd3758a845d72cf747122eed67101f5de19`, still Draft/open and based on main `84c9f61e0750e73d052a600b201c04a912edb5ae`.

Beyond the target-date/request-clock binding recorded above, the offline planners now fail closed if any source or quote budget entrypoint is asked to use a monthly allowance above the documented 500-credit Free plan. Lower caps remain supported. Output explicitly marks remaining credits as nominal only, prior account-wide usage as not included, actual balance as unverified, provider-dashboard preflight as required, and provider calls as unauthorized. This prevents a caller from raising the planner allowance to a paid tier or treating nominal headroom as an actual available balance.

- [Exact-head offline workflow #52127444729](https://github.com/MaksimBlud/football-ai/actions/runs/52127444729): SUCCESS, 59 tests PASS, exact checkout SHA verified, frozen source Git blobs verified, frozen candidate and production `.pkl` unchanged.
- Exact-head repository PR validation: 7/7 SUCCESS on `a41e0fd3758a845d72cf747122eed67101f5de19`.
- No StrikerAPI call, credit spend, Supabase operation, outcome read, model inference, training, promotion, or main change.

### Original Forward and Current-Form workflow audit

Fresh main workflow files were read directly:

- `.github/workflows/serie-a-v2-forward-preview.yml` is active and contains schedule `8 8 * * *`, plus `workflow_dispatch` and a `workflow_run` trigger restricted to a successful main `Serie A Odds Snapshots` workflow_dispatch. The workflow has job-level `SUPABASE_URL` and `SUPABASE_KEY` secrets. It does not subscribe to the Current-Form Source Capture workflow.
- No Original Forward scheduled run for 2026-12-27 appears in the latest 100 main scheduled Actions runs. The latest previously identified Original Forward run remains #51963701775 from 2026-12-26 14:50 UTC; it produced zero quotes and zero V2 diagnostic previews. Do not infer a 2026-12-27 Original Forward run from Current-Form success.
- The main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`, so source-before-quote is still violated in main. #1188 remains the unmerged stacked fix.
- Main `serie_a_v2_current_form_source_capture.py` still parses the full current-season CSV with `pd.read_csv` before filtering by date and result. The outcome-blind prior-day parser exists in #1191, but that PR remains Draft/stacked. The current-form source artifact was not opened in this run.
- Current-Form Source Capture #52106400419 and Forward Preview #52106516608 succeeded on 2026-12-27, but the forward output still had zero quotes and zero shadow captures. Its `target_outcomes_read=false` and `target_outcomes_scored=false` attest only that target evaluation outcomes were not read/scored; they do not prove the main CSV parser is outcome-blind.

### Root-hold reconciliation and manual action

#1119 (HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe`) and #1130 (HEAD `ba572ac97708513fd0aadd67d379635975206520`) both target the same main SHA and each has 8/8 exact-head PR workflows SUCCESS. They overlap on the Original Forward and Current-Form live-access workflows. #1119 includes additional recovery/frozen-shadow workflow protection; #1130 adds a dedicated access-hold validation workflow. They must not both be merged blindly; reconcile overlapping edits first. HUMAN-MERGE remains mandatory. Neither was merged.

### Supabase pre-match check

The latest read-only scalar query (2026-12-27 14:50 UTC) over only future rows in `public.odds_snapshots` returned:
- future snapshot rows: 0;
- unique future events: 0;
- strictly pre-kickoff future rows: 0;
- newest future snapshot and earliest future kickoff: null.

No odds prices, result fields, target outcomes, or non-pre-match records were selected. A real V2 quote/inference run remains blocked by absence of future pre-match market rows.


## 2026-12-27 17:02 UTC — fresh main, source-order, rights and free-provider recheck

### Fresh repository state

- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- This update is confined to the existing documentation branch for PR #1225. No main mutation or merge occurred.
- PRs #657, #659 and #660 remain already merged; no repeat work was performed.

### Exact scheduled runtime evidence from main

- Original Forward [run #52128571598](https://github.com/MaksimBlud/football-ai/actions/runs/52128571598) completed successfully. Artifact #17984240317, ZIP SHA-256 `d6d6365003d491fb962ad8c51bdd2a2051d262da65121c6394a1218d2039eec0`. The real job log reports `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. This is a source-attestation run, not a forecast.
- Current-Form Forward [run #52129340670](https://github.com/MaksimBlud/football-ai/actions/runs/52129340670) completed successfully. Artifact #17983084981, ZIP SHA-256 `78004c1a8b5b80c0adfcf72dde993abbfae8a5c363acf7d51324dcd26d03865c`. It verified parent source artifact #17974981661, whose ZIP SHA-256 is `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`. The source manifest records 3,960 historical rows, 160 current-season completed prior-day rows, source observation at `2026-12-27T12:10:58.176888Z`, and age 11,441 seconds at forward verification. The forward log reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and zero writes. No current-season result values were opened in this audit.

### Read-only Supabase pre-match/identity metadata only

- `public.league_finished_results`, Serie A 2026/27, selected only `match_date, home_team, away_team, source, source_updated_at_utc, persisted_at_utc` and aggregates: 163 rows, 163 distinct raw fixture identities, first date 2026-08-22, latest date 2026-12-20, 152 rows missing `source`, all 163 missing `source_updated_at_utc`, latest `persisted_at_utc=2026-12-22T06:31:35.723006Z`. No scores or result fields were selected.
- `public.odds_snapshots`, Serie A future events only, selected only event identity and timestamps with strict `snapshot_time_utc < commence_time_utc`: **0 rows / 0 events**. No prices, probabilities, scores or outcomes were selected.
- These identity counts do not constitute 30 prospective forecasts or open the evaluation gate.

### Main code-order and data-minimization blockers remain

- Main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes()` at line 278 before `discover_archives()` at line 279. The source-before-quote fix remains in stacked Draft #1188, not main.
- Main `serie_a_v2_current_form_source_capture.py` still fully materializes the CSV with `pandas.read_csv(BytesIO(raw))` before date filtering and writes the full upstream bytes with `current_path.write_bytes(raw)`. The date-prefix parser and filtered-archive work remain in stacked Drafts #1143/#1144, not main. The complete raw CSV artifact can therefore retain same-day/future result/stat tails even though the feature frame filters them.
- Root-hold PR #1119 remains open, non-Draft, based directly on main, exact HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe`, with 8/8 exact-head CI success. It default-denies external access without changing cron definitions. Overlapping PR #1130 is also open and 8/8; do not merge both without reconciling shared workflow edits. Manual merge only.

### Provider rights and free-plan facts checked 2026-12-27

- Football-Data's official fair-use page states that automated downloads for personal/academic research are limited to light use no more than twice weekly and that its free files are not intended for AI-training projects. The main current-form workflow is daily and is not an acceptable automated V2 source absent separate permission: https://football-data.co.uk/contact.php .
- StrikerAPI's current official docs show 500 free credits/month; `list_games` costs 2 credits/call; `get_game` costs 5 credits per returned match and accepts up to 10 game IDs per HTTP call; `get_odds` costs 5 credits per match or 10 credits for a date batch. Batch requests reduce HTTP calls, not per-match credit charges: https://strikerapi.com/docs/list-games ; https://strikerapi.com/docs/get-game ; https://strikerapi.com/docs/get-odds .
- StrikerAPI permits storing, deriving, research, backtesting and model training on its data under its usage rights, but prohibits redistributing raw datasets/feed/API: https://strikerapi.com/docs/usage-rights . Its timing guide requires `minutes_before_scheduled_start > 0`; `captured_at=null` is not a point-in-time price: https://strikerapi.com/docs/timing-and-rights .
- No StrikerAPI request, API key use or credit spend occurred. The account's actual remaining credits and anniversary top-up were not checked. Any future call still requires explicit owner authorization and a provider quota preflight; monthly allowance is not actual remaining balance.

### New exact-head offline PR handoffs

- PR #1241 is now Ready for review (HUMAN-MERGE only), exact HEAD `a0eb451cb414ee613cb358b4aca019254f1b8ee5`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, 7/7 exact-head validations. Dedicated log #52135659220 confirms 59 primary planner tests + 16 rolling-cohort tests = **75/75**. It is offline planning only; no provider call, credit spend, quote read, Supabase operation or inference.
- PR #1290 is now Ready for review (HUMAN-MERGE only), exact HEAD `ab5b1e78b8c38cb94caf40bb38efd5898beb405d`, base main unchanged, 6/6 exact-head validations. The Research PR log #52014824413 confirms the new same-day parity audit test command ran, 2/2 tests passed. The existing frozen-source audit reproduced 3,799 training rows and the exact fingerprint; 72,200 feature cells matched under sequential/date-batched replay. This is historical input parity, not prospective forecast-quality evidence.
- PR #1225 documentation branch itself remains a separate manual-merge candidate. This update adds current run IDs and read-only metadata; it does not change model code.

### Frozen model and evaluation boundary

- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`; 3,799 frozen training rows; original 19-feature order and weights unchanged.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. The original candidate's stability gate remains FAILED.
- Prospective evaluation gate remains **0/30** eligible completed forecasts. No Brier/LogLoss comparison, superiority claim, promotion or betting is admissible.
- No target outcomes, scores, result fields, production `.pkl`, Supabase writes/DDL, paid The Odds API calls, cron changes, main update or merge occurred in this update.


---

## 2026-12-27 17:53 UTC — exact artifact audit and Serie A feature-gate reconciliation

Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. This is a documentation-branch update for [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225) only; no main update or merge.

### Actual scheduled artifacts inspected

- Original Forward scheduled run [#52128571598](https://github.com/MaksimBlud/football-ai/actions/runs/52128571598), created 2026-12-27 15:15:06 UTC, exact main SHA. Artifact #17984240317 ZIP SHA-256: `d6d6365003d491fb962ad8c51bdd2a2051d262da65121c6394a1218d2039eec0`. The downloaded ZIP was independently hashed and its JSON inspected: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `eligible_for_frozen_prospective_cohort=false`. Workflow SUCCESS is archive/guard success, not a forecast.
- Current-Form Forward scheduled run [#52129340670](https://github.com/MaksimBlud/football-ai/actions/runs/52129340670), created 2026-12-27 15:21:07 UTC, exact main SHA. Artifact #17983084981 ZIP SHA-256: `78004c1a8b5b80c0adfcf72dde993abbfae8a5c363acf7d51324dcd26d03865c`. Its JSON reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `rows=[]`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and the target-outcome evaluation gate remains closed.
- The nested parent source archive #17974981661 was independently extracted and hashed: `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`. Its manifest records 160 completed prior-day 2026/27 rows, 160 total CSV rows, zero excluded incomplete/same-day rows, and a passing 30-event feature-input gate. This is source-archive verification only; the forward artifact has no quote-backed source rows and no shadow inference.

### Read-only identity reconciliation — no scores/results selected

A fresh Supabase SELECT of only `match_date, home_team, away_team` found 163 raw Serie A 2026/27 rows. Applying the exact V2-only alias rule `Atalanta BC -> Atalanta` yields **160 canonical unique fixtures**, matching the source-capture manifest's feature-input count. The three alias duplicate pairs are:

- 2026-08-23: Atalanta vs Sassuolo / Atalanta BC vs Sassuolo;
- 2026-08-31: Atalanta vs Bologna / Atalanta BC vs Bologna;
- 2026-09-05: AS Roma vs Atalanta / AS Roma vs Atalanta BC.

The canonicalization is already implemented in main's `_canonical_team` and `count_unique_completed_primary_events`; existing tests already cover alias collapse. No code change is needed for this observed discrepancy. The current table still has only 11/163 nonblank `source` values and 0/163 `source_updated_at_utc` values; these provenance fields are not used to open the feature-input gate.

A separate read-only `public.odds_snapshots` aggregate found 625 rows / 63 events, 620 rows strictly before kickoff, and **0 future events with a strict pre-match snapshot**; latest stored snapshot is 2026-10-13 14:48:53 UTC. No prices, probabilities, scores or outcomes were selected.

### Current official StrikerAPI contract recheck

Official Serie A data page, updated 2026-12-27, reports 160 matches in 2026/27 and 380 in 2025/26; this count alignment is not identity-level proof of provider catalog completeness. `get_game` costs 5 credits per match, accepts up to 10 IDs per HTTP request, and the free plan covers the latest two seasons. `get_odds` supports date/range queries up to seven days and 40 matches per page; a date batch costs 10 credits per UTC day. Strict pre-match admission still requires `minutes_before_scheduled_start > 0` and known `captured_at`; null capture times are not point-in-time quotes. See https://strikerapi.com/serie-a, https://strikerapi.com/docs/get-game, https://strikerapi.com/docs/get-odds and https://strikerapi.com/docs/timing-and-rights.
- The official `get_events` response schema exposes `events[].type` only as a string and does not enumerate second-yellow/red-card semantics. The adapter therefore continues to ignore card totals and the four original card-derived features remain on the frozen medians; no attempt was made to infer equivalence. See https://strikerapi.com/docs/get-events.
- No StrikerAPI key, account balance or live response was available/verified in this run. No provider request or credit spend occurred. The 500-credit nominal monthly allowance is not the account's verified remaining balance.

### Exact-head PR state rechecked

- #1119: 9/9 exact-head checks pass; non-Draft, direct main base.
- #1130: 8/8 exact-head checks pass; non-Draft, direct main base; overlaps #1119.
- #1241: 8/8 exact-head checks pass; 59 + 16 offline planner tests.
- #1290: 6/6 exact-head checks pass.
- #1291: 8/8 exact-head checks pass; parser only, `market_anchor_available=false`, source compatibility UNVERIFIED.
- #1293: stacked on #1291; push-only validation, not a main-based PR-event validation.
- #1225 documentation branch: 7/7 exact-head checks pass before this append; new commit must be revalidated.

Main still has the source-before-quote order defect and the current-form raw-CSV archive behavior documented above. Root-hold #1119/#1130 remain unmerged; the stacked fixes #1188/#1191 and #1143/#1144 are not on main. Manual merge only.

The frozen candidate SHA, 19-feature order, imputer, scaler, weights, `active_lambda=0`, and `shadow_lambda=1` are unchanged. No target outcomes were read or scored, no inference/training/promotion occurred, and no production `.pkl`, Supabase write/DDL, paid request, cron, schedule, main ref, or other agent was changed.


---

## 2026-12-27 19:00 UTC — durable original candidate contract guard and fresh runtime audit

### PR #1294 — exact persisted candidate regression

- Open PR: https://github.com/MaksimBlud/football-ai/pull/1294
- Base: `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`
- Exact head: `2e380b5be503896b29f2f9dbc3efc776645b4f69`
- Change is test-only in `tests/test_market_anchor_1x2_v2_shadow.py`.
- The new test loads the durable candidate JSON and calls `validate_candidate_artifact`; it pins the candidate SHA256, training fingerprint, 3,799 rows, exact ordered 19-feature list, `active_lambda=0`, `shadow_residual_lambda=1`, and `stability_gate_passed=false`.
- Exact PR-event checks: 7/7 SUCCESS, including `Market Anchor 1X2 V2 Shadow Validation`; its job reports 11 tests passed and the production-pickle diff guard passed.
- PR remains open; HUMAN-MERGE only. No model or candidate bytes changed.

### Fresh main runtime evidence (read-only)

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Original Forward run `52128571598`, artifact `17984240317`, SHA256 `d6d6365003d491fb962ad8c51bdd2a2051d262da65121c6394a1218d2039eec0`: 71 tests passed; source attestation verified 3,800 historical rows and 10 old-season files; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `supabase_writes=0`.
- Current-Form Source run `52106400419`, artifact `17974981661`, SHA256 `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`: 19 tests passed; manifest records 160 prior-day feature-input rows, 19 features, 10 historical files, and no outcome reads/writes.
- Current-Form Forward run `52129340670`, artifact `17983084981`, SHA256 `78004c1a8b5b80c0adfcf72dde993abbfae8a5c363acf7d51324dcd26d03865c`: 53 tests passed; source archive verified and fresh, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, evaluation gate closed.
- The nested source archive SHA256 is `ae58910903f5891f3bf79ab6fab464e9f9b9ef4ed4539435551619689d2a5b75`. Its manifest reports 160 total current-season rows, 160 prior-day completed rows, and 0 excluded rows. The raw CSV bytes were not opened during this audit.
- Read-only Supabase query of future `odds_snapshots` returned no rows. No protected outcome columns were selected.
- Main still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` in `serie_a_v2_forward_capture.main()`; source-first correction remains in stacked PR #1188, not main.
- Main current-form source capture still writes the fetched raw CSV bytes to the public Actions artifact after filtering for feature use. This run's manifest had no same-day/incomplete rows, but the code-level raw-archive exposure remains a separate unresolved risk; filtered/private handling is in the open #1191 chain.
- No StrikerAPI request or credit spend, The Odds API request, Supabase write/DDL, target-outcome read, inference, training, production artifact change, cron change, merge, or main update occurred.

### Supabase security advisory (separate from V2 data gate)

The schema audit reports RLS disabled on five public application tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. The Supabase tool warns these are exposed to anon/authenticated client roles. No DDL was executed; remediation requires deliberate policy design before enabling RLS.


## 2026-12-28 07:52 UTC — isolated limiter-test fixtures, exact-head CI and fresh pre-match audit

### Fresh main and open V2 work

- Re-read GitHub `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`. `PROJECT_CONTINUITY.md` on main still begins with the 2026-10-18 record. This update is only on this existing documentation PR #1225 branch; no main write or merge.
- Re-read the current open V2 stack. PR #657, #659 and #660 remain merged. The current rate-limit chain is #1298 → #1299 → #1300 → #1301; #1301 is a Draft child of #1300 and must not be merged directly to main.
- Root default-deny PR #1119 remains open on main, non-Draft, with its exact-head PR validation still 8/8 SUCCESS. The separate default-deny entrypoint PR #1130 is also open and its exact-head checks are 8/8 SUCCESS. HUMAN-MERGE only.

### PR #1301 — isolate test fixtures from the production rate-limit singleton

- New Draft PR: https://github.com/MaksimBlud/football-ai/pull/1301
- Base: `research/v2-rate-limiter-regression-tests-20261228-run11`, exact parent HEAD `b477d01a32807b24bb356adce9a9bff17d89b04f`.
- Exact child HEAD: `b0195ccd3b2512a1e41e7e699bb33f0425bf6c98`.
- Finding: three offline test modules had set `DEFAULT_STRIKERAPI_RATE_LIMITER.minimum_interval_seconds = 0.0` at import time. This mutated the shared production singleton during test collection and could mask the production 6.1-second pacing policy in a shared interpreter.
- Fix: tests now inject a test-only no-op limiter object; they no longer mutate the production singleton. A regression explicitly asserts that the shared default remains 6.1 seconds.
- Exact-head push run [#52251362681](https://github.com/MaksimBlud/football-ai/actions/runs/52251362681) and PR run [#52251364598](https://github.com/MaksimBlud/football-ai/actions/runs/52251364598) both SUCCESS. The separate private-capture validation [#52251364428](https://github.com/MaksimBlud/football-ai/actions/runs/52251364428) also SUCCESS: exact SHA checked, 38 unittest passed, no production `.pkl` changes. The source-bundle workflow's nine offline suites all passed (22 + 24 + 75 + 38 + 50 + 14 + 100 + 23 + 4 test executions; suites overlap, so this is not a unique-test count). Frozen candidate and production artifact immutability check passed.
- The first test attempt failed because the rate-limiter constructor correctly rejects an invalid zero interval. It was corrected to a test-only no-op stub; all final exact-head runs above passed.
- No live API request, key use, credit spend, Supabase operation, outcome read, model inference/training, candidate/feature/weight/lambda change, production artifact change, main update or merge occurred.

### Fresh main runtime and pre-match-only Supabase evidence

- Current-Form Source Capture [run #52106400419](https://github.com/MaksimBlud/football-ai/actions/runs/52106400419) completed 2026-12-27 12:10 UTC. Its manifest reports 160 completed prior-day 2026/27 rows used as lagged feature inputs after the feature-input gate, 3,960 historical rows, 11 source files, candidate SHA verified, zero paid-provider calls and zero Supabase writes. This is feature-input history, not the independent prospective evaluation cohort.
- Current-Form Forward Preview [run #52129340670](https://github.com/MaksimBlud/football-ai/actions/runs/52129340670) completed 2026-12-27 15:21 UTC. It verified the parent source archive but reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and zero writes.
- Original Forward Preview [run #52128571598](https://github.com/MaksimBlud/football-ai/actions/runs/52128571598) completed 2026-12-27 15:15 UTC. It verified the historical source SHA and 3,800 historical rows, but `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, and `eligible_for_frozen_prospective_cohort=false`.
- Two read-only Supabase queries selected only `public.odds_snapshots` pre-kickoff metadata. Strictly future pre-match rows/events: 0. All strictly pre-kickoff snapshots recorded in the last seven days: 0. No result or score columns/table were queried; no Supabase write/DDL occurred.
- The 160 current-season rows above are lagged feature inputs after the feature-input gate; they are not 160 prospective forecasts. The independent 30-primary-completed-event evaluation gate remains closed at 0/30 admissible prospective observations. No Brier/LogLoss comparison is available.

### Provider and rights facts rechecked 2026-12-28

- StrikerAPI `get_game` currently documents up to 10 `game_ids` in one HTTP call, but charges 5 credits for every returned match. Batching reduces HTTP calls/rate-limit pressure, not per-match credit consumption; a 30-match source window is 150 credits before schedule and quote calls. Free allowance is 500 credits/month, with latest-two-season history. See https://strikerapi.com/docs/get-game and https://strikerapi.com/docs.
- Rate limits are 60 requests/minute at 100+ credits and 10 requests/minute below 100 credits. The existing 6.1-second limiter is conservative for the lower tier. No account balance or anniversary top-up was verified; no StrikerAPI request or credit was used.
- `get_odds` costs 5 credits for a single-game request; the official OpenAPI description prices a date/range batch at 10 credits per UTC day (up to 40 matches per page). The endpoint returns result/outcome fields for completed fixtures. Its example shows a `captured_at=null` final line loaded after start; this is not point-in-time evidence. The offline parser PR #1291 and row-count follow-up #1293 remain separate from any live collector. A safe quote must be a scheduled fixture with a known `captured_at` and positive `minutes_before_scheduled_start`; no live quote was captured. See https://strikerapi.com/docs/get-odds and https://mcp.strikerapi.com/openapi.json.
- The freshly updated `get_game` response table now explicitly lists team-level `yellow_cards` and `red_cards`. This does not document second-yellow counting semantics or prove equivalence to the original Football-Data HY/AY/HR/AR columns. The history adapter still intentionally ignores provider card totals; the four original card-derived V2 inputs remain on the frozen imputer. No feature or imputation change is justified by field presence alone. See https://strikerapi.com/docs/get-game.
- StrikerAPI's current usage-rights page permits storage, derived research/backtesting and training one's own models on every plan while the account remains open, but prohibits redistributing raw/bulk odds or data as a dataset/feed/file/API. It also says upstream sources are not published per dataset and values may be late, incomplete, duplicated or changed after the fact. This is rights permission, not source equivalence or point-in-time proof: https://strikerapi.com/docs/usage-rights.
- Football-Data's official fair-use page is marked Updated 24/12/26 and limits free-file use to personal betting/academic research with manual or at most twice-weekly light automation; it explicitly excludes commercial or AI data-training projects involving automated bots/scrapers. The current main source-capture script still uses `PUBLIC_BASE=https://www.football-data.co.uk/mmz4281`; its last successful scheduled source capture was 2026-12-27, after that policy update. The daily automated main path must remain treated as a rights blocker. PR #1119 is the current manual default-deny root hold; do not merge it automatically or alter cron. See https://football-data.co.uk/contact.php.

### Frozen model status

- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows through 2026-06-30, exactly 19 ordered features, 20x2 original weights, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED.
- No new real 19-feature inference or prospective market quote was produced. The four card-derived features remain imputed; no weights, medians, thresholds, feature order, lambda or candidate bytes changed.
- No Brier/LogLoss result, superiority claim, bet or promotion. Production `.pkl` unchanged.

No main mutation, merge, Supabase write/DDL, paid The Odds API request, StrikerAPI request/credit spend, target-outcome evaluation read, model inference/refit, production artifact change, cron/schedule change or other-agent setting change occurred in this update.

## 2026-12-28 18:53 UTC — Fresh Original Forward runtime rechecked (run #52362515288)

- Fresh main was re-read immediately before this audit: `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Original V2 Forward workflow [run #52362515288](https://github.com/MaksimBlud/football-ai/actions/runs/52362515288) completed SUCCESS at 18:53:41 UTC on that exact SHA. Its job had all steps SUCCESS, including the original V2 regression suite, real source attestation, forward source check and artifact upload.
- The job log is decisive: source attestation verified artifact `18066717804` from Free Real-Quote Diagnostic run `52336548919`, SHA-256 `83cf859502933c88926f3b362a2fc6c240820c0c9251dd026d653ec24837b984`; it confirms 3,800 historical results, 10 pre-prospective historical source files, exact frozen candidate `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, old-season-only, and `protected_2026_27_results_read=false`.
- The forward report is `RESTORED_ORIGINAL_V2_RESEARCH_ONLY_NO_BET`: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `uses_2026_27_results=false`, `paid_provider_calls=0`, `supabase_writes=0`. Thus the workflow completed a source-verified empty forward scan; despite the step label, it did not perform a new V2 inference or create a forecast.
- Output artifact `18078206737` (`serie-a-v2-original-forward-source-checked`) is 1,459 bytes; the downloaded ZIP digest was independently recomputed as `280d0b29d4183afee34a638ba191666df41f2c7732a0a1142a2feb0871e92f3b`, matching the job log. It contains only `serie_a_v2_forward_source_checked.json` and `serie_a_v2_real_source_attestation.json`; no CSV or target-outcome rows were present. The historical source bytes remain in the separately attested source artifact `18066717804`, not re-embedded in this 1,459-byte output artifact.
- Fresh read-only Supabase aggregates from `public.odds_snapshots` selected only league, event identity and pre-match timestamps. Across nine leagues: 3,915 rows satisfy `snapshot_time_utc < commence_time_utc`; Serie A has 620 strict rows across 63 events, latest strict capture 2026-10-13 14:48:53 UTC. Every league has 0 strict rows in the last seven days and 0 future events with a strict saved quote. No prices, scores, results, settlement, or outcome columns were selected.
- Fresh exact-head checks: root-hold PR #1119 HEAD `8473282a7d35c2058c526e2fce02b54a19c39ffe` has 9/9 checks SUCCESS; source-first PR #1304 HEAD `858ad9240681164f804482b1c9adb431a16e71d4` has one exact-head shadow-test check SUCCESS (not a full matrix); artifact-catalog PR #1305 HEAD `5227290260d8470ab6f7fbeec2a7491c2edf9574` has 9/9 checks SUCCESS and remains stacked on #1304 → #1119. Continuity PR #1225 prior HEAD `b1c1f1b42f893e0b4341612548fc7987b924f130` has 7/7 checks SUCCESS; this evidence refresh creates a new HEAD and requires fresh exact-head CI.
- No main update, merge, model inference, target-outcome read, provider request/credit spend, Supabase write/DDL, production `.pkl` change, candidate/19-feature/weight/lambda change, schedule change, bet or promotion occurred.

## 2026-12-28 19:03 UTC — Original Forward artifact transport hardening restacked on current source-first chain

- Fresh repository metadata confirms `MaksimBlud/football-ai` is currently `private=false`, `visibility=public`. GitHub documents that workflow artifacts can be downloaded by anyone with repository read access; on a public repository this does not provide private storage. See https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts and https://docs.github.com/en/rest/actions/artifacts.
- Main's `serie_a_v2_forward_capture.py` still used `requests.get` with automatic redirects and read `response.content` before checking `MAX_ZIP_BYTES`. The main source gate also used `ZipFile.read` after checking only declared member sizes. Therefore the older bounded ZIP fix in #1175/#1176 had not reached the current #1304/#1305 source-first chain.
- Created Draft PR [#1306](https://github.com/MaksimBlud/football-ai/pull/1306), stacked on #1305 → #1304 → #1119. HEAD `a34b154b2130d93b4637e05dea41dcb10d95e0fd`; base #1305 SHA `5227290260d8470ab6f7fbeec2a7491c2edf9574`; GitHub reports `mergeable=true`, `mergeable_state=clean`. It ports the already-reviewed bounded ZIP safeguards without copying unrelated quote-capture changes.
- #1306 verifies the exact repository is actually private before source ZIP download (the current public repository will fail closed), requires one exact API 302, validates the signed Azure storage URL, does not forward the GitHub token to storage, disables redirects, streams under the 12 MB ZIP cap, validates Content-Length/encoding, rejects duplicate/directory/encrypted/unsupported ZIP members, and bounds per-member plus aggregate decompression. Both the source gate and forward second pass now use incremental bounded member reads.
- Exact-head Push [run #52364135245](https://github.com/MaksimBlud/football-ai/actions/runs/52364135245) completed SUCCESS on `a34b154b2130d93b4637e05dea41dcb10d95e0fd`: 144 tests passed, exact source HEAD verified, no production `.pkl` changes. An earlier intermediate push failed only because newly added test fixtures had a missing `BytesIO` import and a mismatched test expectation; both were corrected before the final exact-head run. The PR remains Draft and must not be merged independently of its parents.
- This establishes a hard operational blocker: no live source archive may be downloaded from GitHub Actions while the repository is public, even if the manual environment flags are set. Repository privacy and provider-use rights must be explicitly resolved before any live capture. No repository visibility setting was changed.
- Fresh read-only pre-match Supabase aggregate remains unchanged: 3,915 strictly pre-kickoff rows across nine leagues; Serie A 620 rows / 63 events; zero strictly pre-match rows in the last seven days and zero future events with a saved strict pre-match quote. Query selected only league, event identity and snapshot/commence timestamps.
- No live provider request, credit spend, target-outcome read, Supabase write/DDL, schedule change, main mutation, PR merge, candidate/19-feature/weight/lambda change, production `.pkl` change, bet or promotion occurred.

## 2026-12-28 19:02 UTC — New Current-Form Forward runtime (run #52364022451)

- Main Original V2 current-form forward [run #52364022451](https://github.com/MaksimBlud/football-ai/actions/runs/52364022451) completed SUCCESS on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`; 53 regression tests passed.
- It re-verified the prior Current-Form source artifact `18061200957`, SHA-256 `09b3931c30d4cf41cd6bed5c95ff2bbeb0ddce5fc8f0cd5a51a7d386f9e75587`, parent run `52319717146`, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, and 160 lagged feature-input rows. Source age at verification was 14,879 seconds (about 4h 8m); its workflow freshness check passed.
- The actual forward output is `READ_ONLY_PREKICKOFF_SHADOW_NO_BET`: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`. No new forecast or inference was created. Artifact `18078462301` has SHA-256 `5a9cecbb03ad3f60b83197c56b6afc063e1b95f1cb91f835dc78f35d88cae889` and size 446,627 bytes.
- Important limitation: this run still consumes the earlier source artifact from the unfiltered main source-capture implementation. Its `VERIFIED` status authenticates artifact metadata/SHA and parent timing; it does not repair the raw-CSV filtering defect or establish that future outcome columns were never present in the archive. Keep this artifact out of model evaluation and do not treat it as a valid outcome-blind source capture until the #1222 source-response/filtered-archive fix is integrated and rerun.
- The separate Prospective Availability Activation Monitor [run #52363596540](https://github.com/MaksimBlud/football-ai/actions/runs/52363596540) completed SUCCESS but reported `SCHEMA_READY=false` and `PROVIDER_READY=false`; it did not authorize a live capture or open the protected target-outcome gate.
- Continuity PR #1225 prior HEAD `46e86dfcc03773d315567f7f2a177e0c5386232f` has 7/7 exact-head checks SUCCESS. This new runtime evidence refresh creates another documentation HEAD and therefore requires a new exact-head CI pass.


## 2026-12-28 19:58 UTC — Team/date-scoped StrikerAPI schedule request (PR #1307)

- Re-read current GitHub `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`; it remains unchanged. This note is on the existing documentation PR #1225 branch only.
- Fresh StrikerAPI `list_games` documentation says the endpoint costs 2 credits, accepts `team` (club ID, abbreviation or name) and `date` (one UTC date), and its `summary` covers every finished match matching the request filters, not only the returned page. The current #1302 season-wide request (`season=2026`, `stage=league`, `status=scheduled`) therefore remains exposed to a season-wide completed-match summary; the existing outcome-blind validator correctly rejects any non-zero completed-game count or non-zero outcome metric. Sources: https://strikerapi.com/docs/list-games and https://strikerapi.com/updates.
- Created Draft PR [#1307](https://github.com/MaksimBlud/football-ai/pull/1307), stacked on #1303 → #1302 → #1301. Exact parent #1303 HEAD: `16f62f9441fd48f3535c5a883bbf5a3e568a93fc`. Final exact child HEAD: `145f238f26596ebb24fe341b5cffd4484fb40d6b`. The manual-only request is now built only after the private source receipt and owner-authored source witness are reverified; it adds `team=<source home_team_id>` and `date=<target kickoff UTC date>`. The schedule witness and private-bundle verifier bind both filters to the exact target fixture. The completed-match summary must still be zero games with zero/null outcome metrics; any mismatch/non-zero summary fails closed before persistence.
- Added regressions for target team/date binding, rejection of a broad season-only request, invalid team/date, and downstream attested-feature fixtures. The exact-head push run [#52373797129](https://github.com/MaksimBlud/football-ai/actions/runs/52373797129) and PR run [#52373806500](https://github.com/MaksimBlud/football-ai/actions/runs/52373806500) both completed SUCCESS on the exact final HEAD. The workflow verified the checkout SHA, compiled modules, passed the exact PR test command (76 passed in 1.67s), and passed the frozen-candidate/production-artifact immutability check. An earlier intermediate head failed 9 downstream tests because attested-feature fixtures still used the old broad request; those fixtures were updated before the final successful exact-head runs.
- Live provider behavior for the combined `team` + `date` filter has not been tested. No StrikerAPI request/credit was used; no The Odds API request, cron, Supabase write/DDL, quote capture, model inference, target-outcome read, Brier/LogLoss evaluation, candidate/feature/weight/lambda change, production `.pkl` change, main update or merge occurred. PR #1307 remains Draft and must remain stacked; HUMAN-MERGE only.
- The frozen original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 ordered features, `active_lambda=0`, `shadow_lambda=1`; the independent prospective evaluation gate remains 0/30. No scientific superiority claim is supported.


## 2026-12-28 21:02 UTC — source-preflight stacked PR validation restored

- Re-read fresh main and this continuity file. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main changes were made.
- Found that PR #1304 targeted the root-hold branch, while the base branch's frozen-shadow workflow filtered `pull_request` only to `main`. The child therefore had exact push CI but no PR-event validation. Added the root-hold base to the PR filter and a regression test on both #1119 and #1304 branches.
- Root-hold PR #1119 exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`: push run #52384459946 SUCCESS (119 passed); PR run #52384466967 SUCCESS (119 passed); all 8 PR validation workflows SUCCESS. Non-Draft, mergeable, HUMAN-MERGE only.
- Source-before-quote PR #1304 exact HEAD `ec120ab593cb9849b51f3cb152c7b8909f08e5f1`: push run #52384467003 SUCCESS (127 passed); PR run #52384475207 SUCCESS (127 passed). It remains Draft and stacked on #1119; do not merge before its parent.
- Correction to the previous #1307 note: exact PR run #52373806500 logged `76 passed in 1.67s`. The earlier 443 figure was not the exact run's test count and should not be used.
- Latest main Original Forward run #52362515288: 71 passed, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`. Current-Form Forward #52364022451: 53 passed, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, feature-input metadata count 160, `target_outcomes_read=false`, `target_outcomes_scored=false`, evaluation gate closed.
- Read-only Supabase pre-match audit: 3,915 strict pre-kickoff rows across 327 events; Serie A 620 rows across 63 events; zero rows in the last seven days and zero future-kickoff events. No score, settlement or target-outcome columns were read. `odds_snapshots` has RLS enabled; `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger` still have RLS disabled. No writes or DDL.
- The current-form forward artifact #18078462301 is 446,627 bytes and contains source files used by the run. The repository is public; GitHub's artifact API docs state public resources can be accessed without authentication. Keep this raw source artifact out of evaluation and require genuinely private storage before future raw-source capture. No artifact was deleted.
- The The Odds API collector workflow remains `workflow_dispatch` only, with no schedule; no dispatch or paid request was made. Existing research workflow schedules were not changed.
- Fresh StrikerAPI docs: `list_games` 2 credits; `get_line_at_time` 5 credits; free plan 500 monthly credits and latest two seasons. Storage and model research are allowed, but raw odds/data redistribution as a feed or dataset is not. No API request or credit use occurred. Sources: https://strikerapi.com/docs/list-games, https://strikerapi.com/docs/get-line-at-time, https://strikerapi.com/docs/usage-rights.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows, 19 ordered features, 20x2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, `opened_2026_27_outcomes_used=false`, research-only, no auto-promotion. Prospective evaluation remains 0/30; no Brier/LogLoss comparison is available.


## 2026-12-28 22:48 UTC — fresh exact-head, source-rights and pre-match audit

- Fresh GitHub `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` is blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (281,459 UTF-8 bytes); its last entry is 2026-10-10. This update is confined to the existing documentation PR #1225 branch; no main update or merge.
- Root-hold PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains non-Draft and mergeable at `e443383c517fcde8176b9d2bf033c47bf646aa07`; exact PR validation [#52384466967](https://github.com/MaksimBlud/football-ai/actions/runs/52384466967) passed all 8 required workflows (119 tests in the V2 job). Its branch sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` and gates source/quote/inference/artifact steps in the four existing V2 workflows while preserving their existing cron expressions. Main still lacks those gates. The daily Free Real-Quote workflow fetches Football-Data CSV and uploads raw files on `always()`; Football-Data's page updated 2026-12-24 now limits free use to manual or light (max twice-weekly) personal/academic research and excludes AI data-training projects using automated bots/scrapers. Keep that collector blocked pending HUMAN-MERGE of #1119. Sources: https://football-data.co.uk/contact.php and https://football-data.co.uk/data.
- Final exact-head push **and** PR checks are green for the current stacked security chain: #1304 `9df223826177f6f8976f8cda03b8eb06c0c5e2f1` (127 passed; runs [#52395436278](https://github.com/MaksimBlud/football-ai/actions/runs/52395436278), [#52395445803](https://github.com/MaksimBlud/football-ai/actions/runs/52395445803)); #1305 `0aca02a39b4cffcc039f1c9de833d7f286e62149` (132 passed; [#52395691953](https://github.com/MaksimBlud/football-ai/actions/runs/52395691953), [#52395702371](https://github.com/MaksimBlud/football-ai/actions/runs/52395702371)); #1306 `9c39fc8c4ea503dcbe4331f3ff73ff1ceb57534d` (147 passed; [#52395914486](https://github.com/MaksimBlud/football-ai/actions/runs/52395914486), [#52395921890](https://github.com/MaksimBlud/football-ai/actions/runs/52395921890)). All exact-head jobs also verified no production `.pkl` changes. #1304/#1305/#1306 remain Draft and stacked; do not merge out of order.
- Schedule-witness PR #1307 remains Draft at `145f238f26596ebb24fe341b5cffd4484fb40d6b`; exact push [#52373797129](https://github.com/MaksimBlud/football-ai/actions/runs/52373797129) and PR [#52373806500](https://github.com/MaksimBlud/football-ai/actions/runs/52373806500) both passed (76 tests). The combined `team` + UTC `date` filter has not been tested against a live provider response; no StrikerAPI request or credit spend.
- Offline at-time rolling-credit planner chain #1296/#1297/#1298 passed exact push runs with 82 tests each; #1299/#1300/#1301 have exact PR validation (the #1300 and #1301 source-bundle checks each passed 76 tests). These are planning/regression results only: no live account balance, real 30-event schedule union, source capture or quote receipt is verified. The #1296 dedicated workflow is push-only, so it has no PR-event run; do not describe that as a PR check.
- Main Original Forward [run #52362515288](https://github.com/MaksimBlud/football-ai/actions/runs/52362515288) logged 3,800 historical results / 10 files, 0 quotes, 0 future quotes, 0 diagnostic previews and 0 forecasts; its final JSON artifact is 1,459 bytes. Current-Form Source Capture [run #52319717146](https://github.com/MaksimBlud/football-ai/actions/runs/52319717146) logged 160 prior-day 2026/27 feature-input rows and 11 source files in artifact #18061200957 (445,436 bytes), with target outcomes not scored. Current-Form Forward [run #52364022451](https://github.com/MaksimBlud/football-ai/actions/runs/52364022451) saw 0 quotes and 0 shadow captures; artifact #18078462301 is 446,627 bytes. The repository is public, and GitHub documents that public artifacts can be listed/downloaded without authentication. These raw-source artifacts are not private storage; none was deleted. Source: https://docs.github.com/en/rest/actions/artifacts.
- Read-only Supabase query used only `public.odds_snapshots` with `snapshot_time_utc < commence_time_utc`: 3,915 strict pre-kickoff rows across 327 events; Serie A 620 rows across 63 events; 0 strict rows in the last seven days and 0 future-kickoff rows. No scores, settlements or target outcomes were selected. No writes or DDL.
- Current StrikerAPI documentation (checked 2026-12-28) confirms 500 free credits/month, `list_games` 2 credits, `get_line_at_time` 5 credits; storage/research/model training are allowed while the account remains open, but raw odds/data redistribution is not. Strict scheduled-time filtering requires `minutes_before_scheduled_start > 0`; `is_pregame` alone is looser. The `get_line_at_time` prose/example still disagrees with the OpenAPI response schema on `at_time.prices` type (string vs object); no permissive parser or live request is authorized until the provider contract is confirmed. Sources: https://strikerapi.com/docs/usage-rights, https://strikerapi.com/docs/timing-and-rights, https://strikerapi.com/docs/get-line-at-time.
- Original frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 3,799 training rows, 19 ordered features, 20x2 weights, `active_lambda=0`, `shadow_lambda=1`. Historical stability gate remains FAILED; prospective evaluation remains 0/30; no independent prospective Brier/LogLoss exists. No weights, feature order, scaler, imputer, production `.pkl`, main, schedules, other agents, Supabase rows or target outcomes were changed/read. No The Odds API call, paid cron, StrikerAPI request, inference, bet or promotion.
