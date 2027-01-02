## 2027-01-02 13:03 UTC — clean restacks for Original Forward and byte-prefix current-form source

### Original Forward source-before-quote restack
- Draft [#1330](https://github.com/MaksimBlud/football-ai/pull/1330) is a clean restack of #1304 directly on current #1119 HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`; compare is 4 ahead / 0 behind.
- Exact HEAD `ab1e8298890fccbbe5b41633d12ea33cf8655f4c`: push run [#53300550320](https://github.com/MaksimBlud/football-ai/actions/runs/53300550320) SUCCESS, 128 tests; stacked PR run [#53300576718](https://github.com/MaksimBlud/football-ai/actions/runs/53300576718) SUCCESS, 128 tests. Both verified exact HEAD and no production `.pkl` changes.
- The old #1304 PR is closed as superseded by #1330. #1330 remains Draft, based on #1119; it is not merged.

### Byte-prefix current-form source restack
- Draft [#1331](https://github.com/MaksimBlud/football-ai/pull/1331) restacks #1308 + #1312 directly on #1328 HEAD `2f2ec53b609628c472b22ea8f1d7272d32fdeaaf`; compare is 6 ahead / 0 behind.
- Exact source workflow blob pin is `415c16fd699ec3d5ad8be51f37f3ade9cc20d070`; exact source script blob pin is `f3d30f3711091710340f866f23b6d20befc76aa7`.
- Exact HEAD `44a8853197772cc742f2c566d90f5382791b9c6e`: push run [#53300852540](https://github.com/MaksimBlud/football-ai/actions/runs/53300852540) SUCCESS, 148 tests; stacked PR run [#53300909042](https://github.com/MaksimBlud/football-ai/actions/runs/53300909042) SUCCESS, 148 tests. Both verified exact HEAD and no production `.pkl` changes.
- The byte-prefix parser decodes only header/date/identity prefixes for same-day/future rows, archives only validated prior-day rows, and reconciles exact canonical fixture identity sets. The inherited #1328 root hold remains false; this PR does not enable source capture.
- Old #1308 and #1312 PRs are closed as superseded by #1331. #1331 remains Draft, based on #1328; it is not merged.

### Merge order and remaining constraints
- Human review/merge order for these stacks is #1119 first; then #1328; then #1331. #1330 is a sibling of #1328 under #1119 and must be reviewed separately.
- #1305/#1306 are still separate Draft artifact-streaming/private-storage work on the older Original Forward chain; they have not been copied into #1330 and still require restack. #1306 intentionally fails closed while the repository is public.
- No PR was merged, main was not changed, and no source/quote API calls or Supabase writes occurred.


## 2027-01-02 12:45 UTC — real current-form source witness and zero-quote forward run

### Fresh main and actual scheduled source capture

- Re-read main at `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current-form source workflow remains active and its main job still has job-wide Supabase credentials plus checkout `persist-credentials: true`; root-hold PRs have not been merged.
- Actual scheduled run [#53298701174](https://github.com/MaksimBlud/football-ai/actions/runs/53298701174) ran on that exact main SHA from 2027-01-02 12:40:21 UTC to 12:41:19 UTC and completed SUCCESS. Its offline suite passed **19 tests**.
- The read-only feature-input gate selected only `match_date,home_team,away_team`, counted **160** completed 2026/27 Serie A primary events, and passed the separate 30-event *feature-input* gate. This is not the 30-event prospective outcome-evaluation gate.
- Source report: 10 frozen historical CSVs plus current 2026/27 I1 CSV (11 files total), frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 160 prior-day current-season rows, target outcome evaluation gate closed, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `supabase_writes=0`.
- Artifact #18466356756: ZIP SHA-256 `554af7f480fc1aae5e745d391a3cde3f114a65e95a4382d2f147d5226715cc65`; manifest SHA-256 `bcc40097d7ce35517d7b4ce38a05b9381401eb18b24f422b3c0fd3a7f0520d87`; current-season raw CSV SHA-256 `87c891ce0421128c0a4d456c317d9c4050f04f6a742c3e95a065311b2f5518d0`. Source observed at 12:41:14.274 UTC; artifact uploaded at 12:41:15 UTC. The downloaded ZIP hash was independently recomputed and matched the GitHub artifact digest. Only the manifest and ZIP entry names were inspected; no CSV body, score, result, or target outcome was opened in this audit.
- Important parser caveat: main's `validate_current_season_csv` still calls full-file `pandas.read_csv` before filtering same-day/future rows. The 160 prior-day rows were intended as lagged features, but the main parser does not meet the stronger byte-level rule that same-day/future outcome tails remain opaque and un-tokenized. Do not treat the manifest's `target_outcomes_read=false` flag as proof of byte-level outcome blindness. Draft [#1308](https://github.com/MaksimBlud/football-ai/pull/1308) contains the byte-prefix parser and filtered-only archive fix; it passed 135 offline tests on its own HEAD, but compare against current #1119 shows it is **diverged, 20 ahead / 2 behind**, so it must be restacked and revalidated before merge consideration. [#1312](https://github.com/MaksimBlud/football-ai/pull/1312) is stacked on #1308.

### Actual current-form forward run — source verified, no quote

- The source-capture completion triggered [Current-Form Forward run #53298811064](https://github.com/MaksimBlud/football-ai/actions/runs/53298811064), which completed SUCCESS on main at 12:41:54 UTC. Its offline suite passed **53 tests**.
- It verified source artifact #18466356756 and exact ZIP SHA, authenticated parent run #53298701174 (completed 12:41:19 UTC), checked the source timestamp (12:41:14.274 UTC), and verified the source before invoking the saved-quote reader. Source age at verification was 36 seconds.
- Actual result: `quotes_seen=0`, `v2_current_form_shadow_captured=0`; all seven block counters were zero. No forecast or preview was created. `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0, production/Supabase writes 0. This is the first observed successful source-before-quote runtime proof for the **current-form** path, not for Original Forward and not a prediction-quality result.
- Original Forward remains unresolved on main: its current script still reads saved quotes before discovering/verifying source archives, and no Jan 2 Original Forward run was returned. Draft [#1330](https://github.com/MaksimBlud/football-ai/pull/1330) is a clean restack of the existing #1304 source-first fix directly on #1119 HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29` (4 ahead / 0 behind). Exact push [#53300550320](https://github.com/MaksimBlud/football-ai/actions/runs/53300550320) and stacked PR [#53300576718](https://github.com/MaksimBlud/football-ai/actions/runs/53300576718) each passed 128 tests on HEAD `ab1e8298890fccbbe5b41633d12ea33cf8655f4c`, with no production `.pkl` changes. Old #1304 is closed as superseded; #1330 is not merged and remains stacked on #1119.

### New exact-head CI guard — PR #1329

- Draft [#1329](https://github.com/MaksimBlud/football-ai/pull/1329), HEAD `a1201e34500e3e8dffbefe8f7d73ea31b7c03c45`, is stacked on #1326 HEAD `4147361fecb6040e8f4a198929444ecfd7e07138`.
- It fixes the production-`.pkl` guard regex from an over-escaped pattern to `[.]pkl$` and adds positive `.pkl`, negative `.pkl.backup`, and workflow-contract regressions.
- Exact PR run [#53293525039](https://github.com/MaksimBlud/football-ai/actions/runs/53293525039) and push run [#53293520483](https://github.com/MaksimBlud/football-ai/actions/runs/53293520483) both completed SUCCESS. The exact PR job passed 49 existing witness-chain tests plus 17 receipt/guard tests, checked out the exact PR head, and passed the production artifact guard. #1329 remains Draft and must not be separated from its parent stack.

### Current root-hold and data state

- #1119 remains open, non-Draft, clean, HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, with **9/9** exact-head PR validation workflows SUCCESS. #1328 remains stacked on that exact HEAD; its dedicated exact-head shadow run #53275048726 passed 122 tests. HUMAN-MERGE only.
- #1328 adds the shared root-hold to the current-form source workflow. Until #1119/#1328 are manually integrated, the main daily source-capture workflow remains live and continues to upload raw current-season CSV bytes. The separate Football-Data rights/cadence hold #1324 is Draft and overlaps this workflow; no rights clearance is inferred.
- Rechecked the official [Football-Data fair-use policy](https://football-data.co.uk/contact.php) on 2027-01-02: free CSVs are intended for private personal betting or academic research, via manual download or at most light automated download twice per week; commercial or AI-data-training use is explicitly excluded. The main current-form source workflow is scheduled daily and did run on Jan 2, so recurring capture is not cleared under that policy. No schedule was changed here; #1119/#1328 default-deny is the safe control awaiting HUMAN-MERGE.
- Read-only all-league Supabase aggregate: 3,966 odds snapshots / 327 event IDs / 3,915 rows with `snapshot_time_utc < created_at < commence_time_utc` / **0 future strict events**. Latest snapshot 2026-10-13 14:48:53 UTC; latest `created_at` 14:48:53.157 UTC. No prices, scores, results, or target outcomes were selected. The existing table still has no source-archive SHA and parent-workflow completion witness.
- Original candidate, 19-feature order, 20×2 weights, imputer/scaler and training fingerprint remain unchanged. `active_lambda=0`; `shadow_lambda=1` research-only; prospective evaluation remains 0/30 and closed.

### Fresh provider documentation

- Official StrikerAPI pages were refreshed 2027-01-02. Serie A odds history lists 160 finished 2026/27 matches, 100% coverage, and 2,080 rows; this is provider coverage metadata, not a local capture or an outcome evaluation. [Serie A odds coverage](https://strikerapi.com/data/serie-a-odds-history).
- `get_line_at_time` documentation distinguishes `at_time` from closing; use only the as-of quote and require a non-null capture timestamp strictly before scheduled kickoff. `get_odds` includes results and closing-oriented data and is not a substitute for an as-of quote. [Timing and rights](https://strikerapi.com/docs/timing-and-rights) · [get_odds](https://strikerapi.com/docs/get-odds).
- The provider says it keeps the current version of each record and generally does not retain per-record revision history (with limited final-score/stat correction logs). A locally captured response SHA can prove the exact bytes received, but cannot establish an upstream revision history that the provider does not expose. No provider call or credit spend occurred.
- The existing [#1313](https://github.com/MaksimBlud/football-ai/pull/1313) at-time adapter already accepts both the currently rendered docs' string `at_time.prices` and the previously recorded OpenAPI object shape, records the raw payload type, validates capture/request/kickoff chronology, and discards `closing` and closing-derived fields. Its exact-head runs [#52536314595](https://github.com/MaksimBlud/football-ai/actions/runs/52536314595) and [#52536314619](https://github.com/MaksimBlud/football-ai/actions/runs/52536314619) both passed. This removes a parser-shape limitation, not the live-response or rights HOLD: the SHA-pinned manifest blob `e501d4169d171a5054206998f2c7d3cbab36e43e` exists on Draft #1149 but is absent from #1313's current HEAD; the manifest still says `decision=HOLD`, `source_capture_allowed=false`, `frozen_inference_allowed=false`, project-specific upstream rights false, per-fixture completeness false, and live response unverified. No provider request is authorized.

### Safety

No main update, PR merge, production `.pkl` change, Supabase write/DDL, paid request, model refit, threshold change, bet, promotion, schedule/cron change, or other-agent setting change occurred. Protected target-outcome evaluation remains closed.


## 2027-01-02 08:56 UTC — exact Original Forward log audit and shared source-hold integration

### Fresh main and actual Original Forward run

- Re-read main at `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main remains older than this research branch.
- Original Forward workflow is still active. The latest scheduled Original Forward run returned by the main-commit schedule inventory is [#53166492011](https://github.com/MaksimBlud/football-ai/actions/runs/53166492011), created **2027-01-01 16:32:17 UTC** (not 2026-10-17). No newer Jan 2 Original Forward scheduled run was returned as of 08:56 UTC; this is an inventory observation, not a workflow-failure claim.
- Exact run log: **71 tests passed**. Source attestation reports `source_archive_sha256_verified=true`, source artifact ID `18407533902`, parent source run `53154586055`, 10 pre-prospective source files and 3,800 historical results.
- Forward capture reports `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Output artifact `18412846736` has uploaded ZIP SHA-256 `624def941c3539bbb7c2d01e1780b89d21ef7fe2db81b50e330980e51b8a4197`. This is source/runtime evidence, not a forecast or quality result.

### Runtime security finding and root hold

- The actual Original Forward job log shows `actions/checkout@v4` with `persist-credentials: true`, and `SUPABASE_URL`, `SUPABASE_KEY`, and `GITHUB_TOKEN` inherited at job scope (values masked by GitHub). This unnecessarily exposes credentials to offline dependency/test steps.
- The original main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes(...)` before `discover_archives(...)`. The preceding workflow source-attestation step is not consumed by the forward script and does not change this in-process ordering. Source-before-quote remains unintegrated on main.
- Root-hold PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, is clean and has **10/10 exact-head checks SUCCESS**. It moves credentials into gated steps, disables persisted checkout credentials, and keeps live V2 access and artifact upload default-deny without changing schedules. HUMAN-MERGE only.

### Current-form source workflow integration

- Standalone [#1327](https://github.com/MaksimBlud/football-ai/pull/1327), HEAD `6b721cc9980e34b78e567b76c395cf65fbec210c`, had 8/8 checks SUCCESS and correctly skipped the live source capture with `MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED=false`. However, its separate flag conflicts with the root-hold test inventory's single shared `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED` flag. It was converted to Draft and marked superseded; do not merge independently.
- Compatible child [#1328](https://github.com/MaksimBlud/football-ai/pull/1328) is based on #1119 and reuses the shared root-hold flag. Current HEAD `2f2ec53b609628c472b22ea8f1d7272d32fdeaaf`; base is #1119 HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`. Dedicated exact-head shadow run [#53275048726](https://github.com/MaksimBlud/football-ai/actions/runs/53275048726) is SUCCESS: exact checkout verified, **122 tests passed**, production `.pkl` diff guard passed. This is a dedicated stacked shadow check, not the full main-target PR matrix. Review only; do not merge before the parent root hold.

### Fresh pre-match data audit

- Read-only `public.odds_snapshots` aggregation across all leagues: **3,966** snapshots, **327** unique event IDs, **3,915** rows satisfy the simple chronology `snapshot_time_utc < created_at < commence_time_utc`, and **0** rows satisfy the strict predicate for a currently future kickoff. Serie A: 625 snapshots / 63 event IDs / 620 chronology-valid rows; latest Serie A snapshot `2026-10-13 14:48:53 UTC`.
- The table has no verified source archive SHA or source-workflow completion witness. These timestamps are not source-before-quote proof. No odds prices, scores, results or target outcomes were selected.
- Original frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1` research-only. Prospective primary completed events remain 0/30; the outcome-read gate remains closed.

### Rights and safety

- Football-Data's policy updated 2026-12-31 limits the free feed to personal/academic research and excludes commercial or AI-training projects; the daily capture remains disabled pending rights clearance.
- OpenPlay remains unqualified: the public README declares CC-BY 4.0 and describes a historical snapshot through 2025/26, not a 2026/27 feed; the documented reader's `nlbair/openplay` data repository/release is still not resolvable by the GitHub API, while `lmmaster/openplay` has no discoverable release. No assets were downloaded.
- No provider calls, credit spend, target-outcome reads, inference, training/refit, production artifact changes, Supabase writes/DDL, cron changes, main update or merge occurred.

---

## 2027-01-02 05:00 UTC — source-independent schedule-first receipt builder and fresh exact-head checks

### New safe engineering result — Draft PR #1326

- Added PR #1326: https://github.com/MaksimBlud/football-ai/pull/1326
- Exact HEAD: 4147361fecb6040e8f4a198929444ecfd7e07138; base is the exact #1320 HEAD 53089c7a874fcf09840f4640e744f5c80126d9c9. PR is Draft, open, unmerged, and currently clean/mergeable against that stacked base.
- New offline module: serie_a_v2_strikerapi_schedule_first_receipt.py. It builds the exact team/date-scoped 2026/27 Serie A list_games request and, from already-captured exact request/response bytes, builds the existing SCHEDULE_RESPONSE witness payload without requiring a prior source bundle. This removes the source-bundle/game-ID bootstrap circularity at the offline receipt-building layer.
- It reuses project_scheduled_fixture_response and rejects non-zero completed-match summaries, non-null result/score, market-tainted or undocumented fields, incomplete pagination, wrong team/date, ambiguous team/date pages, duplicate JSON keys, non-canonical request bytes, and any response not strictly before kickoff.
- The owner-posted comment body contains only request/response SHA-256, fixture identity, and fixed target_outcomes_read=false, evaluation_eligible=false, no_bet=true flags. Raw bytes remain private. Client observation time is explicitly unverified; the existing schedule-first chain must still authenticate the later GitHub server comment timestamp and enforce schedule < source < quote < kickoff.
- Exact-head Actions run #53251093822: SUCCESS on HEAD 4147361fecb6040e8f4a198929444ecfd7e07138. It compiled the frozen projection, ran 49 existing schedule-first witness-chain tests and 16 new receipt tests, verified exact checkout SHA, and passed the production .pkl guard. First attempt #53251052796 failed only because the ambiguity test fixture reused identical team names and was correctly rejected earlier by the existing projector; the test fixture was corrected to distinct opponents and the new exact-head run passed.
- No provider request, GitHub comment POST, Supabase operation, credit spend, target-outcome read, odds read, model inference, production artifact change, cron change, or main mutation occurred. This PR is not a live runtime adapter or source-rights clearance.

### Fresh main / Original Forward / data status

- Main remains 84c9f61e0750e73d052a600b201c04a912edb5ae. Main PROJECT_CONTINUITY.md remains older than the current research branch.
- Re-read main serie_a_v2_forward_capture.py and its workflow. The reader still requests saved upcoming quotes before discovering/verifying source archives; source-before-quote is not integrated on main.
- Main scheduled Actions inventory still has no later Original Forward run after #53166492011 (2027-01-01 16:32 UTC). That run passed 71 tests and verified the historical source ZIP SHA, but recorded quotes_seen=0 and forecasts_created=0. Current-Form run #53167683827 likewise had 53 tests and zero shadow captures. These are infrastructure/source checks, not prospective V2 forecasts.
- Read-only Supabase pre-match aggregates: public.odds_snapshots has 625 Serie A rows / 63 event IDs; 620 satisfy snapshot_time_utc < commence_time_utc; zero rows/events have a future kickoff under that strict predicate. Latest Serie A snapshot remains 2026-10-13 14:48:53 UTC. public.league_structural_v2_observations also has no future-kickoff pre-match event rows. No odds prices, scores, results, or target outcomes were selected.
- Existing odds snapshots do not carry a verified source archive SHA or source-workflow completion witness; chronology alone is not source-before-quote proof.

### Current PR and exact-head state

- #1119 root default-deny hold: open, non-Draft, clean against main, HEAD 3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29; 10/10 check runs SUCCESS. It gates live V2 source/quote/inference and artifact-upload steps while preserving existing cron expressions. It touches original and related V2 workflows; review scope before manual merge.
- #1324 daily Football-Data rights hold: Draft, HEAD d0ee7199b2171412695fd800e0109c9f2827b301; 14 check runs SUCCESS. It overlaps the free-diagnostic workflow changed by #1119; do not merge #1324 independently. Restack/reconcile it after #1119.
- #1225 Continuity: open, non-Draft, clean against main, current HEAD dd5fe9fac26cbecbd8208735c9ba6dca816965db; all 9 exact-head/PR check runs SUCCESS. This entry is being added on this existing documentation branch, not main.
- #1241 credit planner: open, non-Draft, clean against main, HEAD c008ef0767e644d8d277f92b2dd7ffc887f2a4e7; 8/8 check runs SUCCESS. It remains a scenario planner only; actual free-account balance and anniversary date are unverified, and no credits were spent.
- #1321 OpenPlay historical audit: open, non-Draft, HEAD 99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1; 8/8 checks SUCCESS. Decision remains HOLD: canonical release path/tag is unresolved, upstream WhoScored/Opta rights chain is not independently established, card semantics are not proven equivalent to Football-Data, and the archive has no 2026/27 feed. No asset was downloaded.
- #1320 schedule-first semantic verifier: Draft, HEAD 53089c7a874fcf09840f4640e744f5c80126d9c9; its dedicated semantic check passed. #1326 is stacked on #1320 and adds the source-independent schedule receipt builder.
- #1304 source-before-quote: Draft, HEAD 2d807b3b134f4ad8d8b4e9bd1cdc2f2fd5eeaf29, base is the root-hold restack branch. Its exact-head shadow-tests checks passed, but it is a stacked PR with dedicated shadow tests rather than a full main-target PR matrix; restack and rerun full validation after the root hold is manually integrated.
- #657, #659 and #660 remain previously merged; no PR was merged in this run.

### Provider and rights recheck

- Current official StrikerAPI get_line_at_time docs (fresh page read 2027-01-02) show at_time.prices as a string, a separate closing object with a later captured_at, 5 credits per call, and 500 credits/month on the free plan. Closing data and implied_probability_change are not eligible substitutes for a prospective at-time quote. No endpoint was called and no credits were used. The public OpenAPI endpoint was not accessible in this web pass, so no new claim is made about an OpenAPI/schema mismatch.
- get_odds remains unsuitable for live capture without the rights gate and outcome-blind parser; its documented response can expose completed-game score/result/outcome fields. #1291 remains offline parser research only.
- Football-Data policy updated 2026-12-31 restricts the free service to personal/academic research and excludes commercial or AI data-training projects. Do not run its scheduled fetch path pending rights clearance. Root hold #1119 remains unmerged; the daily schedule itself has not been changed.
- OpenPlay remains a historical candidate only and is not qualified for ingestion or current-season coverage.

### Frozen V2 invariants

- Original candidate SHA-256 remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6.
- Original 19 ordered features, 20×2 weights, imputer/scaler and feature builder remain unchanged.
- active_lambda=0 remains the market; shadow_lambda=1 remains research-only.
- Historical stability gate remains FAILED. Prospective primary completed events remain 0/30; protected 2026/27 outcomes remain unopened.
- No Brier/LogLoss superiority claim is allowed without the preregistered independent sample and completed frozen gate.

### Security advisory (no remediation performed)

- Supabase table metadata still reports RLS disabled on public.teams, public.predictions, public.match_statistics, public.league_prediction_ledger, and public.epl_ai_market_pair_ledger. This is a separate security concern, not part of V2 restoration. No DDL or policy changes were made because they require an explicit policy design and approval.

---

## 2027-01-01 23:51 UTC — current-main run inventory and StrikerAPI OpenAPI field confirmation

- Re-read current default branch at `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current-main scheduled Actions inventory still shows only Original Forward #53166492011, Current-Form Forward #53167683827, Free Real-Quote Diagnostic #53154586055 and Current-Form Source Capture #53148475763; no later V2 scheduled run was returned for this main SHA. This is an inventory observation, not a workflow-failure claim. The Original Forward ordering defect remains unchanged on main.
- Fresh read-only Supabase pre-match metadata query: `public.odds_snapshots` has 3,966 rows across 327 events; 3,915 satisfy only the quote-row chronology `snapshot_time_utc < created_at < commence_time_utc`; zero rows/events have a future kickoff under that predicate. Latest snapshot timestamp is `2026-10-13 14:48:53.04262+00`. A separate query of `public.matches` for `match_date >= CURRENT_DATE` returned no fixture metadata. The queries selected no odds, scores, results or target outcomes. These counts do not establish source-before-quote because the table has no verified source archive SHA or source-workflow completion witness.
- Re-read current StrikerAPI `get_odds` docs and OpenAPI on 2027-01-01. The OpenAPI description explicitly documents per-book `captured_at` and `minutes_before_scheduled_start`; the latter is negative after the scheduled start and null when start/capture time is unknown. The endpoint example for completed fixtures includes score, result and outcome fields, so requests used for prospective capture must remain future-only and the parser must reject any non-scheduled row before accessing protected fields. Current #1291 parser HEAD remains `a76503f79c8d25b964bb1a529a16f9bb74088b9d`; exact-head parser CI #53161984266 passed its offline regression job, and the PR matrix has 7/7 SUCCESS. The parser remains outcome-blind, private-only, and `market_anchor_available=false`; no provider request or credit spend occurred.
- Current `get_game` docs show `team_stats[].red_cards` in the example, but the formal response-field list ends at `team_stats[].yellow_cards`; `get_events[].type` remains a free string without a documented card-subtype enum. Therefore the original `diff_red_5/10` and exact yellow/red semantics remain unverified. `get_team_stats` still states that its averages combine league and cup stages, so it is not an exact league-only replacement for the frozen history.
- Existing documentation PR #1225 remains OPEN, non-Draft, unmerged, and mergeable at exact HEAD `39b810d6f8d62b2f2c6657a8a9884b5a4126004e`. Its dedicated exact-head push workflow #53212061805 completed SUCCESS; all eight PR-event workflows #53212067832 (Ligue 1), #53212067839 (Bundesliga), #53212067856 (La Liga), #53212067857 (Serie A), #53212067862 (Research), #53212067900 (Market Anchor V2 Shadow Validation), #53212067906 (Eredivisie) and #53212068097 (Product) completed SUCCESS. No merge or main mutation occurred.
- **Schedule/source/quote integration remains blocked, but the schedule-first verifier already exists and must be reused:** #1297's rolling planner defines `scheduled fixture discovery → historical source capture → target quote capture`. #1302's current `serie_a_v2_strikerapi_list_games_capture.py` instead verifies an existing `get_game` source bundle and source witness before sending `POST /v1/list_games`; that source bundle itself needs the provider game ID that `list_games` is supposed to discover. This is a circular bootstrap prerequisite. The separate schedule-first witness-chain validator is already implemented in #1320 (current HEAD `53089c7a874fcf09840f4640e744f5c80126d9c9`, exact-head PR run #52787012453 SUCCESS, 49 tests plus 5 subtests); it verifies exact schedule/source/quote bytes and the server-time order `schedule < source < quote < kickoff`. #1320 remains Draft, based on #1307, and is an offline verifier only; it is not integrated with sibling runtime-rights PR #1313. Earlier #1316 is closed and unmerged, so do not recreate its witness-chain module.
- **Quote endpoint and rights gate are not interchangeable:** #1313's `serie_a_v2_strikerapi_rights_gate.py` permits only `POST /v1/get_line_at_time` as a quote endpoint. The #1291 `get_odds` parser is therefore offline research-only and cannot authorize runtime quote capture. The gate expects `research/source_rights/strikerapi_v2_candidate.json` pinned to Git blob SHA-1 `e501d4169d171a5054206998f2c7d3cbab36e43e`, but that path is absent from both current main and #1313 HEAD; its runtime reader consequently fails closed. No provider call can be authorized until a complete project-specific rights manifest is added, independently reviewed and SHA-pinned.
- Next safe engineering unit: reuse #1320's schedule-first verifier, add a separate manual-only outcome-blind schedule-discovery receipt that does not require a prior source bundle, then connect it to SHA-bound historical source capture and the #1313 `get_line_at_time` quote path. Preserve evaluation-ineligible/NO_BET state and do not send provider requests while rights remain unresolved. Source files reviewed: #1297 planner blob `dbff046726a2a9798c6129e67182f950a7945247`; #1302 capture blob `2bf36401a0ad823564294f48950f8924fe02e9e4`; #1302 schedule witness blob `e97a54ecbe7c867263e160295d83bd3641e7022a`; #1291 parser blob `ec7cfda6c82b23df489b62d33b30a6aa4be74754`; #1313 rights-gate blob `5a15bd315adda3fd8d7283dfbd812b4190b9eccb`; #1320 schedule-first verifier blob `984286a297c02ee6ea079ee3c2608aeaeebf7095`.
- No new source bundle, quote receipt, real 19-feature vector, shadow inference or independent Brier/LogLoss result was produced. Frozen candidate, original 19-feature order/weights, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate and prospective 0/30 gate remain unchanged. No API key access, provider request, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, production `.pkl` change, schedule change or merge occurred.

Official references reviewed: https://strikerapi.com/docs/get-odds ; https://mcp.strikerapi.com/openapi.json ; https://strikerapi.com/docs/get-game ; https://strikerapi.com/docs/get-events ; https://strikerapi.com/docs/get-team-stats .

---

## 2027-01-01 22:48 UTC — strict pre-match ledger and StrikerAPI feature-source recheck

### Fresh main and actual V2 runtime

- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` still begins with the 2026-10-18 entry; this checkpoint is on the existing documentation PR branch only.
- Main Original Forward workflow blob remains `48ce3b0d8e31c4cf293b94500e9c320047311467`. The current `serie_a_v2_forward_capture.py::main` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; this is the source-before-quote ordering defect. No quote was read by the latest run, but the code path remains unsafe until the source-first chain is integrated.
- Original Forward [run #53166492011](https://github.com/MaksimBlud/football-ai/actions/runs/53166492011) completed SUCCESS on main: 71 tests passed; the real source ZIP attestation verified artifact `18407533902`, parent run `53154586055`, 10 historical CSVs / 3,800 rows, and ZIP SHA-256 `e5e563507ca10f315247cab06efa0afc2162ec548d6a0997cea332bf87d241b5`. It reported `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Output artifact `18412846736` SHA-256: `624def941c3539bbb7c2d01e1780b89d21ef7fe2db81b50e330980e51b8a4197`.
- Current-Form Forward [run #53167683827](https://github.com/MaksimBlud/football-ai/actions/runs/53167683827) completed SUCCESS with 53 tests. It verified source artifact `18404144745`, SHA-256 `bcd32248a9ce53e81672df9d3694c4595c7763309a44fb68a57cb91aa9cb4d79`, containing 10 historical files / 3,960 rows and one current-season feature-input file / 160 rows. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, and `target_outcomes_scored=false`.
- Free Real-Quote Diagnostic [run #53154586055](https://github.com/MaksimBlud/football-ai/actions/runs/53154586055) completed SUCCESS with 53 tests and made 10 public Football-Data HTTP requests for the historical CSVs; it scored zero diagnostics and made no paid provider calls or Supabase writes. The official Football-Data policy/AI-use clearance remains unresolved; do not continue this scheduled fetch path without clearance and the root hold.

### Supabase — metadata only

A fresh read-only aggregate selected only `league`, `event_id`, `snapshot_time_utc`, `created_at`, and `commence_time_utc` from `public.odds_snapshots`; a separate query selected only future fixture metadata from `public.matches`.

- Total saved odds snapshots: **3,966**.
- Rows satisfying quote-row chronology `snapshot_time_utc < created_at < commence_time_utc`: **3,915**.
- Distinct event IDs in those rows: **327**.
- Future rows/events satisfying that quote-row chronology: **0 / 0**.
- Latest strict Serie A snapshot: **2026-10-13 14:48:53.042620 UTC**.
- Future fixture metadata in `public.matches` from `CURRENT_DATE`: **0 rows**.

This aggregate does **not** prove source-before-quote: the table has no verified source archive SHA or source-workflow completion timestamp. Do not call the 3,915 rows source-attested.

### StrikerAPI documentation recheck — no API request or credit spend

Official docs were re-read on 2027-01-01:

- `get_game` costs 5 credits per held match and now explicitly documents `game_ids` batching up to 10 matches per HTTP request; each match remains billable. Its response includes historical scores/results, team statistics and bookmaker odds. Only prior league matches can enter the original V2 history, and the adapter must discard the returned odds object. See [get_game](https://strikerapi.com/docs/get-game).
- `get_team_stats` costs 5 credits and documents `last` and `venue` parameters, but its response method says averages are over final matches in the season, **league and cup stages alike**. Its parameter list has no stage selector. It is therefore not a qualified substitute for the original league-only 30-match V2 state window, even though several field names resemble V2 inputs. See [get_team_stats](https://strikerapi.com/docs/get-team-stats).
- `get_events` costs 10 credits; `events[].type` is only documented as a string, without an enumerated second-yellow/direct-red distinction. Original yellow/red feature parity remains unverified. See [get_events](https://strikerapi.com/docs/get-events).
- `get_odds` costs 5 credits and its documented response includes scores, results and outcome fields, so any parser must remain outcome-blind. It does not establish equivalence to the original B365/PS/Avg market triplet and must not replace the frozen market anchor. See [get_odds](https://strikerapi.com/docs/get-odds).
- StrikerAPI's current usage-rights page permits storage, derived values, research and training on every plan, while the free plan history covers the latest two seasons. This is provider-side permission only, not proof of exact field parity or a successful source receipt. See [usage rights](https://strikerapi.com/docs/usage-rights) and [data timing](https://strikerapi.com/docs/timing-and-rights).

The existing #1288 credit planner already uses `list_games(stage=league)` plus grouped `get_game` details and estimates a synthetic 115-detail cohort at 581 credits across two free periods. It is a deterministic offline estimate, not a measured live fixture union or verified entitlement. No provider request, key access, estimate-only call or credit spend occurred.

### Open PR / exact-head status

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): exact HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, **9/9** exact-head PR workflows SUCCESS; open, non-Draft, HUMAN-MERGE only.
- [#1304](https://github.com/MaksimBlud/football-ai/pull/1304): exact HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, dedicated Frozen V2 Shadow workflow **127 tests PASS**. Its base is an older root-hold commit; it must be restacked after #1119. This one dedicated check is not a full 7/7 PR matrix.
- [#1325](https://github.com/MaksimBlud/football-ai/pull/1325): exact HEAD `4d82e7fb8f446eb04071c6efe79c00e92a9c4608`, dedicated Frozen V2 Shadow workflow **163 tests PASS**. It is stacked on #1323 and is not independently mergeable to main.
- [#1291](https://github.com/MaksimBlud/football-ai/pull/1291): exact HEAD `a76503f79c8d25b964bb1a529a16f9bb74088b9d`, **7/7** PR workflows SUCCESS; offline get_odds parser only, not provider authorization or market-anchor compatibility.
- [#1321](https://github.com/MaksimBlud/football-ai/pull/1321): exact HEAD `99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1`, **7/7** PR workflows SUCCESS; OpenPlay remains HOLD because canonical release/rights chain, release bytes and exact card parity are unverified.
- Existing #1225 exact HEAD before this update was `f2ebb8ffe068b5ac1a5714df8e2791345269e226`, with one exact-head push validation and **8/8** PR workflow runs SUCCESS. This update is on the same documentation branch and requires fresh exact-head CI.

### Frozen V2 invariants

Candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate FAILED, prospective target-outcome gate CLOSED at 0/30, automatic promotion false. No admissible independent Brier/LogLoss comparison exists.

Supabase metadata audit still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS DDL was run; table-specific policies must be designed and reviewed before any owner-authorized remediation.

No API calls, credit spend, target-outcome reads, feature inference, training, production `.pkl` changes, Supabase writes/DDL, merge, main update, schedule changes or other-agent setting changes occurred in this checkpoint.

---

## 2027-01-01 21:58 UTC — source-witness predicate and Football-Data rights correction

- **Source-witness correction:** the Supabase aggregate `snapshot_time_utc < created_at < commence_time_utc` proves only quote-row chronology. It is not a full source-before-quote count: `public.odds_snapshots` does not itself carry the verified source archive SHA or the source workflow's completion timestamp. Full Original V2 quote eligibility requires a SHA-verified source archive and its authenticated parent completion, with `source_run_completed_at_utc < snapshot_time_utc < created_at < commence_time_utc`. The current-main Original Forward still queries saved quotes before discovering/verifying the source archive, so its 3,915 historical quote rows must not be described as fully source-attested. The current scheduled Original Forward had `quotes_seen=0`; no actual quote was read, but the ordering defect remains in main. The #1304 source-first chain and the later strict cutoff changes remain unmerged.
- **Football-Data rights/cadence blocker:** the current official [Football-Data fair data usage policy](https://football-data.co.uk/contact.php) limits automated downloads to light use, at most twice per week, and says the free files are not intended for commercial or AI data-training projects. Main Free Real-Quote Diagnostic [run #53154586055](https://github.com/MaksimBlud/football-ai/actions/runs/53154586055) nevertheless performed 10 public HTTP requests for the 10 historical CSVs during its daily scheduled run; it found no quoted fixtures and scored no diagnostics. This is not an acceptable continuing source path for the original AI project without explicit rights clearance. PR #1324 adds a default-false source-access gate and its exact-head PR workflow passed 55 offline tests while explicitly skipping source fetch and artifact upload; it remains Draft and overlaps the Free Diagnostic workflow changed by root-hold #1119. Reconcile/restack after #1119; do not merge #1324 independently.
- No additional Football-Data download, StrikerAPI request, API key access, credit spend, quote read, target-outcome read, Supabase write/DDL, inference, training, production artifact change, main update or merge occurred during this correction.

## 2027-01-01 21:50 UTC — StrikerAPI point-in-time market contract recheck

- Re-read the current official StrikerAPI `get_line_at_time`, `get_events`, data-timing and usage-rights documentation. `get_line_at_time` costs 5 credits and the Free plan is 500 credits/month with history limited to the latest two seasons. Its response contains `books[].at_time.captured_at` and `books[].at_time.prices` (documented as a string), but also a separate `books[].closing` object and `implied_probability_change`. The latter are later-than-requested information and must not enter any point-in-time V2 input; only the `at_time` branch is eligible for a separately validated receipt.
- `minutes_before_time` is measured against the requested `at` time, not scheduled kickoff. For a strict pre-match cutoff, compare the timezone-aware `at_time.captured_at` directly with `game.scheduled_start` and require `captured_at < scheduled_start`; `is_pregame` alone is looser because the provider can retain a pre-game line after scheduled time when the sportsbook's actual start is later.
- Original frozen V2 market construction remains different: `historical_football_signal_lab.py` selects the first complete source triplet among `B365H/D/A`, `PSH/D/A`, and `AvgH/D/A`, then removes the margin by normalizing reciprocals. StrikerAPI's per-book `at_time` prices do not establish the exact historical `Avg` triplet or source parity. Therefore no StrikerAPI response is accepted as the original market anchor; `market_anchor_available=false` remains mandatory until exact triplet equivalence is proven.
- The current `get_events` response schema exposes `events[].type` only as a free string, with no documented card-subtype enum or second-yellow/direct-red distinction. The original frozen `diff_yellow_5/10` and `diff_red_5/10` inputs remain unverified from this source. The usage-rights page permits storage, derived values, research and model training on every plan, but this does not prove upstream field lineage or exact semantic parity.
- No StrikerAPI request, estimate-only call, key access or credit spend occurred. No Supabase operation, feature calculation, inference, protected-outcome read, production artifact change, main update or merge occurred. Frozen candidate, original 19-feature order/weights, `active_lambda=0`, `shadow_lambda=1` and all evaluation gates remain unchanged.

Official references: https://strikerapi.com/docs/get-line-at-time ; https://strikerapi.com/docs/get-events ; https://strikerapi.com/docs/timing-and-rights ; https://strikerapi.com/docs/usage-rights.

## 2027-01-01 20:50 UTC — fresh-main V2 runtime, pre-match ledger and provider-contract recheck

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main commit or merge occurred.
- Original Forward [run #53166492011](https://github.com/MaksimBlud/football-ai/actions/runs/53166492011) completed SUCCESS on main: 71 regression tests passed; the exact historical source ZIP SHA was verified; report fields were `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Output artifact #18412846736 SHA-256: `624def941c3539bbb7c2d01e1780b89d21ef7fe2db81b50e330980e51b8a4197`. The source receipt was artifact #18407533902 from run #53154586055, SHA-256 `e5e563507ca10f315247cab06efa0afc2162ec548d6a0997cea332bf87d241b5`, with 3,800 historical rows across 10 files.
- Current-Form Source Capture [run #53148475763](https://github.com/MaksimBlud/football-ai/actions/runs/53148475763) completed SUCCESS: 19 tests passed, 10 historical files / 3,960 rows, 160 current-season prior-day feature-input rows, frozen candidate SHA matched, no paid calls or Supabase writes. Source artifact #18404144745 SHA-256: `bcd32248a9ce53e81672df9d3694c4595c7763309a44fb68a57cb91aa9cb4d79`.
- Current-Form Forward [run #53167683827](https://github.com/MaksimBlud/football-ai/actions/runs/53167683827) completed SUCCESS: 53 tests passed; verified the source artifact and parent completion timestamp; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, no paid calls and no writes. Output artifact #18413400495 SHA-256: `727793e9eeadeba82a7bb614fbacde3e945232c53538e78291614075795d3370`.
- Free Real-Quote Diagnostic [run #53154586055](https://github.com/MaksimBlud/football-ai/actions/runs/53154586055) completed SUCCESS with 53 tests and 10 public Football-Data HTTP requests for the 10 pre-freeze seasons (3,800 rows); it produced no quoted fixtures or scored diagnostics and made no paid provider calls or Supabase writes. This is the still-ungated daily source-fetch path on main while rights/cadence clearance is unresolved; the root/source holds remain unmerged.
- Fresh Supabase SELECT aggregate used only `public.odds_snapshots` timestamp metadata and league counts. Quote-row chronology condition only: `snapshot_time_utc < created_at < commence_time_utc`; this aggregate does not by itself prove source-before-quote because it contains no source archive SHA or source-run completion timestamp. Total strict rows remain 3,915 across the inspected leagues, future strict rows remain 0, and the latest strict Serie A snapshot remains 2026-10-13 14:48:53.042620 UTC. The aggregate selected only league and timestamp metadata. No odds values, scores, outcomes or settlement fields were selected.
- Open PR checks re-read: #1119 exact HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, 9/9 SUCCESS; its Free Diagnostic PR job passed 56 offline tests and explicitly skipped source fetch and artifact upload. #1225 was at exact HEAD `3c6c3af4c154520eda8b009d7f5daaa75395f565`, 8/8 SUCCESS before this continuity update. #1291 exact HEAD `a76503f79c8d25b964bb1a529a16f9bb74088b9d`, 7/7 SUCCESS with 55 offline parser tests; no provider call or credit spend. #1310 exact HEAD `2e940d47f70173c31e2cbbeae19dbbcf7cd98bb8`, 7/7 SUCCESS; diagnostic card audit still returns `source_parity_status=UNVERIFIED` and keeps HY/AY/HR/AR ineligible. #1313 exact HEAD `36baead62cf0e60b7e7fca24c5f22460764a84e3`, 2/2 SUCCESS; its SHA-pinned runtime rights gate denies all provider POSTs while the manifest remains HOLD.
- Corrected PR relationship: #1119 and #1324 both change the Free Diagnostic workflow but have distinct flags. #1119 defaults `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`; #1324 separately defaults `MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED=false` pending source-rights/cadence clearance. #1324's separate source flag is not present in #1119; reconcile/restack the overlapping changes rather than claiming one fully contains the other or merging them independently.
- Fresh official StrikerAPI docs (2027-01-01): `get_game` costs 5 credits per match and accepts up to 10 game IDs per HTTP request, but the charge remains per match; the free plan is 500 credits/month with history limited to the latest two seasons. Its response includes score/result and an odds object as well as team statistics; the source adapter must use only eligible prior-match feature fields and discard odds. The example shows `red_cards`, but the formal response-field list still omits it; `get_events[].type` remains an un-enumerated string, so direct-red/second-yellow parity is unresolved. Provider usage rights permit storage and private research/model training on every plan, but upstream source lineage is undisclosed and raw/bulk odds redistribution is prohibited. Official docs: https://strikerapi.com/docs/get-game, https://strikerapi.com/docs/get-events, https://strikerapi.com/docs/usage-rights.
- No StrikerAPI request, estimate-only call, API-key access, credit spend, Supabase write/DDL, inference, training, target-outcome read, production artifact change, schedule change or merge occurred. Frozen candidate, 19-feature order and weights remain unchanged; `active_lambda=0` remains market and `shadow_lambda=1` remains research-only.

## 2027-01-01 15:05 UTC — root-hold exact-head integration and full PR CI

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) is still OPEN, non-Draft and mergeable at updated exact HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`. Its broad six-workflow default-deny root hold now includes the Free Real-Quote Diagnostic exact-head checkout and a dedicated offline workflow-contract test. The existing `13 6 * * *` schedule is unchanged; `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED` remains workflow-level `false`; Supabase secrets remain scoped only to the gated fetch step; source fetch and artifact upload remain fail-closed.
- The #1119 PR-event matrix completed **9/9 SUCCESS**. Free Diagnostic run [#53155808972](https://github.com/MaksimBlud/football-ai/actions/runs/53155808972) checked out exact HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, passed **56 offline tests**, and explicitly SKIPPED both the public source-fetch and artifact-upload steps. No source was fetched by this PR validation.
- [Serie A Frozen V2 Shadow Tests #53155809125](https://github.com/MaksimBlud/football-ai/actions/runs/53155809125) verified the same exact HEAD, ran the restored original V2 weights against strict synthetic fixture inputs, and confirmed production model hashes unchanged.
- [Recover Frozen Market Anchor V2 Candidate #53155809128](https://github.com/MaksimBlud/football-ai/actions/runs/53155809128) verified exact HEAD and passed offline frozen-candidate regressions; candidate rebuild, proof/archive and candidate upload steps were SKIPPED. No production `.pkl` changed and no model refit occurred.
- Research PR Validation [#53155808924](https://github.com/MaksimBlud/football-ai/actions/runs/53155808924) also completed SUCCESS. All nine PR-event checks are now green.
- [PR #1324](https://github.com/MaksimBlud/football-ai/pull/1324) remains a Draft hold on the same Free Diagnostic workflow, but its guard is not identical to #1119: #1119 sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` and scopes credentials; #1324 adds a separate `MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED=false` source-rights guard. The two changes overlap and must be reconciled/restacked after the #1119 root hold; do not merge either as an independent conflicting change.
- This continuity PR is now at exact HEAD `257c3aeef6db58fdc666c4bddea57ae31591f8d3`; its dedicated [exact-head validation #53155989043](https://github.com/MaksimBlud/football-ai/actions/runs/53155989043) checked out that exact SHA, ran 10 documentation contract tests successfully and confirmed no production `.pkl` changes. All eight PR-event checks for this exact HEAD completed SUCCESS. The large continuity/archive diff still requires human review; no merge occurred.

No main, schedule, Supabase, production artifact, model weight or other agent setting was changed.

## 2027-01-01 14:56 UTC — fresh scheduled V2 runs, source chronology and provider-doc recheck

This checkpoint re-read current main, the current-main V2 workflow files and Python entrypoints, open V2 PRs and exact GitHub Actions run/job/artifact metadata. It queried only timestamp aggregates from Supabase. It downloaded two public GitHub Actions artifacts but extracted only their JSON reports; no raw CSV or source ZIP was opened, and no score, result, odds value or settlement field was inspected.

### Current main and actual scheduled runtime

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Scheduled Current-Form Source Capture [run #53148475763](https://github.com/MaksimBlud/football-ai/actions/runs/53148475763) ran on main from 2027-01-01 13:59:05 to 13:59:59 UTC and succeeded. Its artifact is `18404144745`, created 13:59:56 UTC, SHA-256 `bcd32248a9ce53e81672df9d3694c4595c7763309a44fb68a57cb91aa9cb4d79`. The downstream report attests 10 frozen historical files, 3,960 historical rows and 160 current-season prior-day feature-input rows; the feature-input metadata gate count is 160. No Supabase writes or paid calls were reported.
- Current-Form Forward [run #53148570579](https://github.com/MaksimBlud/football-ai/actions/runs/53148570579) was triggered by that source run, 14:00:00–14:00:42 UTC. Its report verifies the parent completion time (13:59:59 UTC) and source artifact, but records `quotes_seen=0`, `v2_current_form_shadow_captured=0`, no target outcomes read/scored, no paid calls and no writes. The report was read from artifact `18404129850` (SHA-256 `0719fb91cd8713324c03d12f5acc6a29672161b3f90b5f5469909fc0d88a74e4`); the nested source ZIP was not opened.
- The source artifact was created at 13:59:56 UTC, three seconds before its parent workflow completed. There were no quote rows in this run, so no actual quote was read from that three-second interval. Main's current-form reader still needs the #1325 change to pass the verified parent-completion timestamp into the Supabase quote query; the current-main code fetches quotes before applying the per-quote parent-completion rejection. [PR #1325](https://github.com/MaksimBlud/football-ai/pull/1325), exact HEAD `4d82e7fb8f446eb04071c6efe79c00e92a9c4608`, adds that strict SQL cutoff and passed its 163-test exact-head workflow. It remains stacked on #1323 and is not in main.
- Scheduled Free Real-Quote Diagnostic [run #53154586055](https://github.com/MaksimBlud/football-ai/actions/runs/53154586055) ran 14:52:15–14:53:11 UTC on main and succeeded. Its JSON report was read from artifact `18407533902` (SHA-256 `e5e563507ca10f315247cab06efa0afc2162ec548d6a0997cea332bf87d241b5`). It made 10 public HTTP requests to Football-Data for the 10 pre-freeze seasons 2016/17–2025/26 (3,800 rows); `2026_27_public_results_downloaded=false`, `quoted_fixtures=0`, `diagnostic_scored=0`, no paid provider requests and no Supabase writes. Only the JSON report was extracted; the ten raw CSV files were not opened.
- This proves the unguarded main Free Diagnostic still performs its daily public-source fetch while rights/cadence clearance is unresolved. [PR #1324](https://github.com/MaksimBlud/football-ai/pull/1324), exact HEAD `d0ee7199b2171412695fd800e0109c9f2827b301`, has an exact-head checkout, 55 offline tests, and its source-fetch and artifact-upload steps were explicitly SKIPPED. All 14 PR-event workflow checks succeeded. It overlaps the same workflow changed by the broader [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, which gates six V2 workflows and passed 8/8 PR checks plus its exact-head push validation. Do not merge #1324 independently or alongside #1119 without reconciling the overlapping workflow; #1119 is the broader root hold. Neither PR is merged.
- Main's current-form source parser still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering the full frame and its `FTR` column. The forward report's `target_outcomes_read=false` describes the forward stage and is not byte-level proof about source capture. The #1308/#1312 byte-prefix parser and strict identity join remain outside main; current-main source capture must not be described as byte-level outcome-blind.

### Supabase pre-match-only refresh

A SELECT-only aggregate on `public.odds_snapshots` selected only counts, `event_id` and timestamp columns; no odds values or outcomes were selected. Strict pre-match condition remains `snapshot_time_utc < created_at < commence_time_utc`.

- Total snapshots: 3,966.
- Strict pre-match snapshots: 3,915.
- Distinct events with strict pre-match snapshots: 327.
- Future strict pre-match snapshots: 0.
- Latest strict snapshot: 2026-10-13 14:48:53.042620 UTC.

No Supabase write or DDL occurred.

### StrikerAPI official documentation recheck (2027-01-01)

- [Usage rights](https://strikerapi.com/docs/usage-rights), updated/served 2027-01-01, explicitly permits storing data, research, backtesting, training one's own models, betting research and commercial apps showing derived forecasts on every plan. Raw/bulk feed redistribution is prohibited; StrikerAPI does not publish a source list per dataset and grants no league rights. This clears the provider's general model-research use restriction, but does not establish upstream lineage or per-fixture completeness for the project's fields.
- [get_game](https://strikerapi.com/docs/get-game) costs 5 credits per match, accepts up to 10 IDs per call without reducing per-match credit cost; the free allowance is 500 credits/month and free history is limited to the latest two seasons. Its response includes scores/results, box-score statistics, yellow-card totals and an example red-card field, so it must only be requested for prior completed fixtures used as lagged features, never for a protected target fixture.
- [get_events](https://strikerapi.com/docs/get-events) costs 10 credits per match and exposes cards, but the public schema does not define second-yellow/red-card event taxonomy. The four frozen card inputs therefore remain unverified; do not substitute zeros or infer second-yellow semantics.
- [get_odds](https://strikerapi.com/docs/get-odds) costs 5 credits and its response includes result/outcome fields for completed matches. [Data timing](https://strikerapi.com/docs/timing-and-rights) requires a non-null `captured_at` and `minutes_before_scheduled_start > 0` for a strict scheduled-kickoff pre-match cut; `is_pregame` alone is looser. No provider API call, key access or credit spend occurred.

### Frozen V2 state

Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order, 20×2 weights, scaler and imputer remain unchanged. `active_lambda=0` remains the market and `shadow_lambda=1` remains research-only. Stability gate remains FAILED; the separate prospective target-outcome evaluation gate remains 0/30. No independent prospective Brier/LogLoss or superiority claim exists.

No PR was merged; main, production `.pkl`, Supabase, schedules and other agents' settings were not changed. No target-outcome field was inspected, no provider request was made, and no inference, refit, promotion or bet occurred.

## 2027-01-01 08:49 UTC — exact-main, V2 runtime and pre-match ledger refresh

This checkpoint re-read the current public repository main, the current-main V2 workflow/code paths, open V2 PR metadata and exact-head GitHub Actions associations. The Supabase query selected only league, event identity and quote/persistence/kickoff timestamps. No odds values, scores, result fields, target outcomes or settlement rows were selected. No artifacts were downloaded or opened.

### Current main and actual scheduled V2 runtime

- Default branch remains `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae` (latest main commit metadata: 2026-12-06 11:05:01 UTC). Main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`, the older 2026-10-18 snapshot. This update is only on the open continuity PR branch.
- Main Free Real-Quote Diagnostic workflow blob `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb` still schedules at `13 6 * * *`, exposes Supabase secrets at job scope and has an ungated source-fetch/archive path.
- Main Original Forward workflow blob `48ce3b0d8e31c4cf293b94500e9c320047311467` still schedules at `8 8 * * *`, exposes Supabase secrets at job scope and uploads with `if: always()`. Main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes()` at line 278 before `discover_archives()` at line 279. The entrypoint is not source-before-quote even though a later per-quote verifier exists.
- Main Current-Form Source Capture workflow blob `9722416862b42d55ff7181003353c39620f23cf2` still schedules at `50 5 * * *` with job-scope Supabase secrets and unconditional artifact upload. Main `serie_a_v2_current_form_source_capture.py` still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering and evaluates the full-frame `FTR` column; it parses the full raw CSV again for row counting. Its self-reported outcome-free flag is not byte-level proof that later result-bearing rows were never parsed.
- Main Current-Form Forward workflow blob `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35` still schedules at `18 8 * * *` with job-scope Supabase secrets and `if: always()` artifact upload. No schedule expression was changed by this checkpoint.
- Latest V2 scheduled main runs returned for the exact main SHA remain the 2026-12-31 runs:
  - [Current-Form Source Capture #52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752): actual job SUCCESS, 19 tests passed, 10 historical files plus one current-season source file, 160 prior-day current-season feature-input rows, frozen candidate SHA matched, no Supabase writes or paid calls. This is source-capture evidence, not proof of byte-level outcome blindness.
  - [Free Real-Quote Diagnostic #52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867): actual job SUCCESS, 53 tests passed, `quoted_fixtures=0`, `diagnostic_scored=0`.
  - [Original Forward #52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879): actual job SUCCESS, 71 tests passed, source ZIP SHA verified, 3,800 historical fixtures and 10 pre-prospective files, but `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`.
  - [Current-Form Forward #52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567): actual job SUCCESS, 53 tests passed, source artifact SHA verified, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored.
- The latest main-SHA Actions run list contained no later scheduled Original Forward, Current-Form Source Capture, Free Diagnostic or Current-Form Forward run. The newer unrelated engineering checkpoint is not V2 runtime evidence. A successful workflow status must not be reported as a forecast or quality result.

### Root live-access hold and overlapping direct-main hold

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains OPEN, non-Draft, mergeable and based directly on main. Exact HEAD: `e443383c517fcde8176b9d2bf033c47bf646aa07`. All eight PR-event workflows succeeded; exact-head Push run [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) also succeeded. The inspected patch sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes job-wide Supabase credentials, scopes credentials only to gated steps, gates live source/quote/inference and artifact-upload steps across six V2 workflows, pins Actions, and preserves existing schedules. This is the broad fresh-main root hold; HUMAN-MERGE only.
- [PR #1324](https://github.com/MaksimBlud/football-ai/pull/1324) remains Draft/direct-main at exact HEAD `d0ee7199b2171412695fd800e0109c9f2827b301`. Its exact diagnostic run [#53030203927](https://github.com/MaksimBlud/football-ai/actions/runs/53030203927) checked out that SHA, passed 55 tests, and explicitly SKIPPED both public CSV fetch and artifact upload under the default-false source-access flag. It changes the same Free Real-Quote Diagnostic workflow already covered by #1119. Do not merge #1324 independently or alongside #1119 without reconciling the overlapping workflow changes; #1119 is the broader six-workflow root hold.
- The root hold does not grant provider rights and cannot revoke older public GitHub Actions artifacts. Existing public artifact exposure remains separately documented above.

### Original Forward source-before-quote stack

- [PR #1323](https://github.com/MaksimBlud/football-ai/pull/1323) is still Draft and stacked on #1322 → #1306 → #1305 → #1304 → #1119. Current exact HEAD is `cb8adbd0b1518bce035340e04475183a1f0c0984`; exact Push [#53065810877](https://github.com/MaksimBlud/football-ai/actions/runs/53065810877) and PR [#53065813996](https://github.com/MaksimBlud/football-ai/actions/runs/53065813996) both succeeded. The branch now discovers/authenticates source archives before it constructs and invokes the saved-quote reader; it passes the exact source-artifact creation time into the quote query and validates `snapshot_time_utc < created_at < kickoff` before inference. The standalone unattested quote-reading CLI is disabled. These are offline/exact-head checks, not a live forecast.
- Main still has the reverse entrypoint order described above. Do not merge #1323 without its root/parent chain and a fresh exact-head combined validation.
- [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, and [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`, remain Draft children of #1119. Their exact Push/PR validations succeeded; the byte-prefix parser and strict fixture-identity join are not in main. Do not use the current-main source archive as byte-level outcome-blind evidence until this chain is integrated and revalidated.

### StrikerAPI rights gate in the frozen-feature branch

- [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) remains Draft, stacked on #1286, exact HEAD `1cf40803644c9d4adc7567725e9fb850a2e6499d`. Exact Push runs [#53110544924](https://github.com/MaksimBlud/football-ai/actions/runs/53110544924) and [#53110544933](https://github.com/MaksimBlud/football-ai/actions/runs/53110544933), and PR runs [#53110550659](https://github.com/MaksimBlud/football-ai/actions/runs/53110550659), [#53110550674](https://github.com/MaksimBlud/football-ai/actions/runs/53110550674) and [#53110550694](https://github.com/MaksimBlud/football-ai/actions/runs/53110550694) all succeeded.
- Direct code inspection confirms the three provider POST clients invoke the SHA-pinned rights gate before API-key validation and before `session.post()`. The rights module blob is `5a15bd315adda3fd8d7283dfbd812b4190b9eccb`; the manifest blob is `e501d4169d171a5054206998f2c7d3cbab36e43e`. Manifest decision remains `HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED`; source capture, frozen inference and project training remain false. The gate is a denial mechanism, not permission to call the provider.
- The legacy `get_line_movement` path remains rejected; no API key/account was accessed, no StrikerAPI request was made and no credits were spent.

### Direct-main quote chronology candidates

- [PR #1094](https://github.com/MaksimBlud/football-ai/pull/1094) is OPEN/non-Draft/mergeable on main at exact HEAD `2329a3d1846b5283029702c3379805d57f2e635b`; seven PR workflows and its exact Push validation succeeded.
- [PR #678](https://github.com/MaksimBlud/football-ai/pull/678) is OPEN/non-Draft/mergeable on main at exact HEAD `73955aa6544755f8c4656c80263fa526efb8297e`; seven PR workflows and its exact Push validation succeeded.
- Both touch overlapping original V2 frozen/forward modules. Their independent green checks do not prove combined compatibility. Review/restack sequentially and rerun exact-head CI after integration; do not treat them as independent merge-ready changes.

### Fresh Supabase pre-match-only aggregate

A SELECT-only query at 2027-01-01 08:49 UTC selected only `league`, `event_id`, `snapshot_time_utc`, `created_at` and `commence_time_utc` from `public.odds_snapshots`. Strict validity is `snapshot_time_utc < created_at < commence_time_utc`. No odds values, scores, results or settlement columns were selected.

| League | Rows | Strict pre-match rows | Events |
|---|---:|---:|---:|
| Bundesliga | 404 | 394 | 35 |
| EPL | 1,151 | 1,135 | 70 |
| Eredivisie | 412 | 410 | 39 |
| La Liga | 806 | 798 | 52 |
| Ligue 1 | 394 | 387 | 35 |
| Primeira Liga | 9 | 9 | 9 |
| RPL | 156 | 153 | 15 |
| Serie A | 625 | 620 | 63 |
| Turkey Super Lig | 9 | 9 | 9 |
| **Total** | **3,966** | **3,915** | **327** |

- Strict future rows/events: **0 / 0** across all leagues.
- Latest strict Serie A snapshot: `2026-10-13 14:48:53.042620 UTC`; latest persisted timestamp: `2026-10-13 14:48:53.157404 UTC`.
- There is no new strict future quote evidence. No Supabase write or DDL occurred.

### Binding frozen-model state

Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 feature order, original 20×2 weights, scaler and imputer remain unchanged. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. Stability gate remains FAILED. Prospective target-outcome evaluation gate remains **0/30**; no independent prospective Brier/LogLoss exists and no superiority claim is supported.

No PR was merged; main, production `.pkl`, Supabase, schedules and other agents' settings were not changed. No provider request, paid request, protected target-outcome read, inference, training/refit, promotion or bet occurred in this checkpoint.

---

## 2026-12-31 21:54 UTC — public source-artifact exposure and exact preregistered gate definitions

### Existing Actions artifact exposure (metadata only)

- Repository API confirms `MaksimBlud/football-ai` is public.
- The scheduled main Current-Form Source Capture run #52973537752 uploaded artifact `18333427450` (`serie-a-v2-current-form-source-capture`), 445,436 bytes, created 2026-12-31 13:32:01 UTC, not expired, scheduled expiry 2027-03-31 13:31:09 UTC. The workflow step uploads `artifacts/serie_a_v2_current_form_source_capture/`, described in YAML as source bytes plus the gate manifest.
- GitHub's official artifact documentation says signed-in users with repository read access can download workflow artifacts; because this repository is public, this artifact is not a private source archive. See [GitHub artifact access rules](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts) and [REST artifact access](https://docs.github.com/en/rest/actions/artifacts).
- No artifact contents were downloaded or inspected and no artifact was deleted. The existing artifact remains until expiry unless its owner removes it. [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) changes future source capture and artifact upload to default-deny and removes job-wide Supabase secrets, but it is not merged; it cannot retroactively make this artifact private.

### Exact distinction between the two preregistered gates

- Main `experiments/market_anchor_1x2_v2_current_form_policy.json` blob is `394a426c7ced81e27e12de61087a349bb972b612`, status `PREREGISTERED_RESEARCH_ONLY`, and pins the original candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Its **feature-input gate** requires at least 30 completed primary Serie A events and permits their results only as lagged inputs for future quotes. The gate query is restricted to `match_date,home_team,away_team`; it does not select score or result fields.
- Its separate **target-outcome evaluation gate** requires at least 30 completed eligible prospective forecasts. Target outcomes must remain unread before that gate; after it, review is diagnostic only and cannot fit, select, tune thresholds or promote the model.
- Therefore the 160 current-season feature-input rows reported by source capture are not 160 eligible prospective forecasts and do not advance the 0/30 target-outcome gate. The target-outcome evaluation gate remains **0/30**.
- This checkpoint did not inspect any protected 2026/27 target-outcome field or archive content. The separate main-parser outcome-read risk documented above remains: the byte-prefix-only #1308/#1312 implementation must reach main before outcome-blind source capture can be claimed.

No artifact was downloaded/deleted, no provider API was called, and no Supabase write/DDL, PR merge, main change, production model change or schedule/agent-setting change occurred.

## 2026-12-31 21:47 UTC — exact-head refresh and source-parser outcome-blindness correction

This checkpoint was verified against current main, exact GitHub Actions run/job logs, current open PR heads and CI, official StrikerAPI endpoint documentation, and a read-only timestamp-only Supabase aggregate. No quote values, target outcomes, score fields or settlement rows were selected or inspected.

### Current main and actual source capture

- Current main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Current-main `serie_a_v2_current_form_source_capture.py` blob is `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. It still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering and evaluates `frame["FTR"]` across the full frame, including rows after the capture-date cutoff. Therefore the main source parser is **not outcome-blind at byte/field level**. The `target_outcomes_read=false` flag in the later forward-only report covers the forward stage, not this source-parser behavior.
- Scheduled on-main [Current-Form Source Capture run #52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752) ran on exact main SHA at 2026-12-31 13:31:09–13:32:04 UTC and completed SUCCESS. Its downstream verified source manifest reports 3,960 historical match rows and 160 current-season feature-input rows; source artifact `18333427450`, SHA-256 `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b`.
- This checkpoint did not open that archive or inspect any 2026/27 outcome values. The 160 feature-input count is not the 30-primary-event evaluation gate. Because the main parser reads the full CSV and inspects `FTR` before filtering, the workflow's claim of never opening protected future outcome fields is not established; the exact future-row contents remain deliberately uninspected.
- [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, replaces the full-file pandas parse with byte-prefix date parsing. Same-day/future row tails are not passed to `csv.reader`; its regression test injects a `FUTURE_OUTCOME_SENTINEL` and fails if that tail reaches the parser. Exact PR and Push runs passed; 135 tests passed.
- [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), exact HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`, adds strict fixture-identity metadata joins on top of #1308. Exact PR and Push runs passed; 144 tests passed. Both remain Draft children of the #1119 root-hold chain. Neither has changed main.

### Actual forward-only runs

- [Original Forward #52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879), exact main SHA, completed SUCCESS with 71 tests. It verified source artifact `18335524034` from source run `52981000867`, 3,800 historical fixtures and 10 pre-prospective historical CSVs. Runtime summary: `forecasts_created=0`, `paid_provider_calls=0`, source SHA verification true. This is source/test evidence, not a forecast.
- [Current-Form Forward #52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567), exact main SHA, completed SUCCESS with 53 tests. It verified source artifact `18333427450` (age 10,433 seconds at verification), but reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Again, no prediction was produced.
- The current-main Original Forward YAML still places masked `SUPABASE_URL` and `SUPABASE_KEY` at job scope. The actual #52997862879 log shows them in the job environment from checkout onward. Root hold [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; all 8 exact-head PR checks and the exact-head Push run [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) succeeded. HUMAN-MERGE only; main is unchanged.

### Strict pre-match Supabase refresh

A fresh SELECT-only aggregate read only `league`, `event_id` and timestamp columns from `public.odds_snapshots`, applying `snapshot_time_utc < created_at < commence_time_utc`:

- 3,966 total rows;
- 3,915 strict pre-match snapshots;
- 327 distinct events;
- 0 strict future rows and 0 strict future events;
- latest strict snapshot timestamp: 2026-10-13 14:48:53.042620 UTC.

No odds, scores, target outcomes or settlement data were selected. No Supabase write or DDL occurred.

### Persisted quote chronology and current PR heads

- [PR #1094](https://github.com/MaksimBlud/football-ai/pull/1094) is a direct-main strict persisted-quote chronology fix, exact HEAD `bf9a7308bf85a7074246c60c0b523b9e68eec107`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, open/non-Draft/mergeable. It enforces `snapshot_time_utc < created_at < commence_time_utc` and `created_at <= capture_clock` in the frozen reader and forward helpers. All 14 workflow runs returned for this exact commit succeeded (two batches of the seven distinct PR workflows); the V2 shadow test job passed 102 tests. This is chronology validation, not proof that a privileged database writer cannot alter `created_at`; the database column is not immutable against privileged writes.
- [PR #1322](https://github.com/MaksimBlud/football-ai/pull/1322) exact HEAD `c835de65e5bacd1d90edea8f0ad5abc88b6c606a` and child [PR #1323](https://github.com/MaksimBlud/football-ai/pull/1323) exact HEAD `da2bfe130d5b20d77b50956930d67df78389f448` both remain Draft and stacked under #1119. #1323's exact PR and Push runs passed; 155 tests passed. It requires the verified source-artifact cutoff before the quote read and disables the standalone unattested CLI. Its quote-reader helper still needs the strict `snapshot_time_utc < created_at` persisted-row check from #1094 integrated into this chain before the combined reader can be called fully strict.
- [PR #1324](https://github.com/MaksimBlud/football-ai/pull/1324), exact HEAD `d0ee7199b2171412695fd800e0109c9f2827b301`, remains Draft/direct-main and unmerged. Its exact-head diagnostic passed 55 tests and logged the source-fetch and artifact-upload steps as SKIPPED. It does not stop the current-main scheduled source fetch until manually merged.
- [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294) exact HEAD `3529d645d066575e141bd3695301b8894405c7f0`: all seven exact-head PR workflows succeeded; frozen contract only.
- [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) exact HEAD `5167bf9f25778fbbfee7e02b9e3fa44d015cebdf`: seven PR workflows and its exact Push planner run succeeded. It is offline-only. The 581-credit figure is a synthetic single-window arithmetic plan, not a real 30-event cohort budget. The rolling 30-event example (254/302/202 credits in three different months) is also synthetic; the real cohort cost remains unknown until eligible fixture windows exist.
- [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) and [PR #1313](https://github.com/MaksimBlud/football-ai/pull/1313) remain Draft/stacked. #1313's SHA-pinned StrikerAPI rights gate still denies all provider requests while project-specific upstream rights, complete 19-feature/card semantics and quote-response contract remain unverified. [PR #1321](https://github.com/MaksimBlud/football-ai/pull/1321) remains an OpenPlay audit HOLD; its exact-head checks succeeded, but source rights and 2026/27 coverage are not established.

### StrikerAPI documentation refresh — no API request

Official documentation updated 2026-12-31 confirms that `get_game` costs 5 credits per match (up to 10 IDs per HTTP request, still billed per match), `list_games` costs 2 credits per paginated call, `get_team_stats` costs 5 credits and returns per-match averages with `last`/venue filters, and `get_events` costs 10 credits with a generic string event type. The current Serie A page lists 160 finished 2026/27 matches and 380 in 2025/26; Free history is the latest two seasons. The `get_game` example shows `team_stats[].red_cards`, but the formal response-field list does not enumerate that field; `get_events` does not publish a card-type enum. Direct-red/second-yellow parity for the frozen card inputs therefore remains unproven. No account, key, API request, estimate-only call, download or credit spend occurred.

### Frozen model and evaluation gate

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 feature order, 20×2 weights, scaler and imputer are unchanged. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. Stability gate remains FAILED. The primary prospective evaluation gate remains **0/30**; no protected target outcomes were inspected in this checkpoint, Brier/LogLoss remain unavailable, and no superiority claim is supported.

No PR was merged; main, production `.pkl`, Supabase, schedules and other agents' settings were not changed.

## 2026-12-31 18:52 UTC — fresh Original Forward, strict quote ledger and Supabase security recheck

This checkpoint was produced from current main, exact workflow YAML/logs, current open PR metadata, official StrikerAPI documentation, and read-only timestamp-only Supabase queries. It does not read quote prices, match scores, target outcomes or settlement rows.

### Current main and actual Original Forward run

- Current main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main remains the older 2026-10-18 snapshot.
- Current main Original Forward workflow blob is `48ce3b0d8e31c4cf293b94500e9c320047311467`. Its current YAML still places `SUPABASE_URL` and `SUPABASE_KEY` at job scope.
- Actual on-main [Original Forward run #52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879), 2026-12-31 16:16:23–16:16:57 UTC, completed SUCCESS on exact main SHA. The log reports **71 tests passed**.
- Its source attestation verified real GitHub source artifact `18335524034`, created by successful source run `52981000867`, with SHA-256 verification, 10 pre-prospective historical CSVs and 3,800 historical fixtures.
- The forward step then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `paid_provider_calls=0`, and `supabase_writes=0`. This is a successful source-attestation/test run, not a live forecast.
- Output artifact `18342984246` was created at 16:16:53 UTC; ZIP SHA-256 `ae0d511c4f504232022d12d883441fb7e88abaacad35096144ef63fa797a1d89`; size 1,459 bytes.

### Root-hold handoff

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable against current main at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`.
- Its eight exact-head PR workflow checks succeeded; the separate exact-head push check [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) also succeeded.
- The inspected Original Forward workflow patch removes job-wide Supabase credentials, scopes GitHub/Supabase credentials to explicitly gated steps, sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, pins Actions and gates the live steps and artifact upload. Existing schedules are preserved.
- The actual #52997862879 log confirms the current-main exposure: masked Supabase secrets appear at job setup, checkout/setup, dependency install, test, source-attestation and artifact-upload steps. #1119 is the fresh-main root-hold fix; it is still HUMAN-MERGE only and has not changed main.
- #1304 → #1305 → #1306 → #1322 remain Draft children stacked on #1119; do not merge them ahead of their root or rebase them onto the divergent #781 line.

### Strict pre-match-only Supabase refresh

A read-only aggregate selected only `league`, `event_id` and timestamps from `public.odds_snapshots`, with the exact strict predicate `snapshot_time_utc < created_at < commence_time_utc`:

- **3,915** strict pre-match snapshots across nine leagues;
- **327** distinct events;
- **0** rows and **0** events with future kickoffs;
- latest strict quote timestamp: **2026-10-13 14:48:53.042620 UTC**;
- latest corresponding persisted timestamp: **2026-10-13 14:48:53.157404 UTC**.

No quote values, scores, results or settlement data were selected. No Supabase write or DDL occurred.

### Supabase security advisory — separate from V2 data work

The current Supabase security check reports **CRITICAL: RLS disabled** on five public tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger` and `public.epl_ai_market_pair_ledger`. The advisor says these tables are exposed to anon/authenticated PostgREST roles. No RLS change or SQL remediation was applied because this task forbids Supabase DDL. The suggested enable-RLS statements are recorded in the run report for owner review only; policies must be designed before enabling RLS because doing so without policies can block legitimate access. Other non-public schemas were inspected for metadata; the five-table critical finding is the public-schema advisor result.

### StrikerAPI official-docs refresh

- Current official docs say the Free plan covers the latest **two seasons**, not unrestricted historical seasons.
- `get_game` costs 5 credits per match; `game_ids` can batch up to 10 IDs in one request but each held match is still billed at 5 credits.
- `get_line_at_time` costs 5 credits. A strict point-in-time quote must have non-null `captured_at` and satisfy `captured_at < scheduled_start`; `is_pregame` alone is not a sufficient strict scheduled-time test. Historical final lines with null capture time are not admissible as point-in-time observations.
- The current usage-rights page permits storage, derived research and model training on the Free plan, but prohibits redistributing raw/bulk odds feeds. Underlying source lineage is not published per dataset and the provider states data can be late, incomplete, duplicated or corrected after collection. No account/key/API call, estimate-only call, download or credit spend occurred.

### Open PRs re-read

- #1225 remains a direct-main documentation PR, open and unmerged. Its previous HEAD `23969a9f10196d4ecc12f673e9a00f1efa8576a0` had eight successful PR workflow runs; this new continuity commit requires fresh exact-head CI.
- #1288 remains Draft and stacked on #1286, exact HEAD `5f4d5e86d28133c677a8591a4a6a971fbbbaf269`; all three associated exact-head workflow runs succeeded. It remains manual-only, does not call StrikerAPI in CI, and does not establish a fully observed 19-feature vector: four card inputs remain unverified/ineligible.
- #1321 remains open, direct-main, exact HEAD `99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1`; its seven PR checks succeeded, but OpenPlay remains HOLD for release-repository/upstream-rights and 2026/27 coverage.
- No PR was merged and main was not changed.

### Frozen V2 and scientific gate

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 feature order, weights, imputer/scaler and protocol remain unchanged. `active_lambda=0` remains market; `shadow_lambda=1` remains research-only. The evaluation gate remains **0/30 eligible prospective completed events**; no Brier/LogLoss comparison is available and no superiority claim is supported.

No paid The Odds API request, provider API request, target-outcome read, inference, training/refit, production `.pkl` change, Supabase write/DDL, main update, merge, cron/schedule change or other-agent setting change occurred.

---

## 2026-12-31 — StrikerAPI official coverage and strict at-time contract recheck

Fresh public documentation and the official Terms were checked on 2026-12-31. This is documentation-only evidence; no account, key, API call, estimate-only call, download or credit spend occurred.

### Rights and free-credit conditions

- Terms effective 2026-10-17, last updated 2026-12-07.
- A new account starts with 500 free credits and no card. A monthly top-up to 500 is conditional: verified email, no active or past-due paid subscription, and current total balance below 500; it occurs within about three days after the signup anniversary. Credits do not stack or roll over.
- Terms section 7 permits storage, derived values, research and model training, but prohibits redistribution of raw/bulk odds feeds. Section 9 says StrikerAPI is not the original producer or an official league data provider and that upstream sources may impose additional restrictions. Internal research use is therefore permitted by the provider's terms, but underlying upstream rights and exact source lineage remain unverified.

### Current Serie A coverage — odds positive, feature completeness still unproven

- The public Serie A data page, updated 2026-12-30, reports 9,441 matches and 493,257 match events across 26 seasons, with team box scores from 2007-08 onward. It shows 16 matches played per team in 2026-27, but does not publish per-field completeness for the current season's team box scores.
- The public Serie A historical-odds page, updated 2026-12-31, reports 160 finished 2026-27 matches, 100% odds coverage and 2,080 rows. It explicitly says those lines are pre-match only, with no in-play prices and no corners/cards markets.
- This is a promising 1X2 market-data coverage signal, not proof of complete current-season source statistics or compatibility with the original V2 market-input source/time convention.

### Endpoint and chronology constraints

- `get_line_at_time` costs 5 credits per call and is included in the free plan's latest-two-season history. Its response supplies `game.scheduled_start`, `requested_time`, and per-book `at_time.captured_at`. Strict eligibility must be derived from `captured_at < scheduled_start`; `is_pregame` alone is not sufficient. The source archive witness must precede every accepted bookmaker capture, and every accepted capture must precede kickoff.
- The docs page declares `at_time.prices` as a string, while the current OpenAPI response schema declares it as an object. The #1288 adapter preserves either raw shape and records the payload type without interpreting prices; closing and closing-derived fields are discarded.
- `get_game` costs 5 credits per match (up to 10 IDs per HTTP request, still billed per match); `get_events` costs 10 credits. `get_season_file` is explicitly paid-plan only, so no free bulk season-file route is available.
- The `get_game` example contains `team_stats[].red_cards`, but the formal response-field list still omits it. `get_events[].type` is an un-enumerated string. The `get_game_revisions` page documents score/status revisions and player-specific stat changes, while OpenAPI also describes team/player `stat_changes[]`; the log began in December 2026 and is not a complete first-seen team-card history.

### V2 impact — no contract relaxation

- The four frozen card-derived inputs remain blocked. [PR #1310](https://github.com/MaksimBlud/football-ai/pull/1310) still reports `source_parity_status=UNVERIFIED`; no HY/AY/HR/AR values are written.
- [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288), exact HEAD `602a623c5b8d26580363e9ba2ad4477279203c29`, has 339 offline tests across its nine exact-head test groups and 29 private-capture tests. It verifies source-before-quote, captured-at-before-kickoff, target identity, raw SHA witnesses, and both prices payload shapes; it deliberately leaves all four card inputs ineligible and does not perform a real API request or inference.
- [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294), exact HEAD `3529d645d066575e141bd3695301b8894405c7f0`, is a direct-main, test-only frozen candidate/market contract PR. Its exact-head V2 workflow verifies the source SHA, passes 16 regression tests and the production-`.pkl` guard; all 7 PR checks are SUCCESS. It remains HUMAN-MERGE only.
- [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) is an offline credit planner with passing exact-head CI, but its older quote branch uses `get_odds`; do not treat it as the canonical strict at-time quote plan. The at-time path is the #1275/#1280/#1282/#1283/#1286/#1288 stack.
- No primary outcome gate was opened: 0/30. No Brier or LogLoss is available. `active_lambda=0` remains the market; `shadow_residual_lambda=1` remains research-only.

No model weights, feature order, imputer, scaler, thresholds, lambda, production artifacts, Supabase rows, schedules, cron or other-agent settings changed.

---

## 2026-12-31 11:48 UTC — fresh exact-head V2, root-hold topology and pre-match-only audit

This checkpoint follows a fresh read of main, this continuity PR branch, the open Original V2 PR chain, exact-head Actions runs/logs, current public OpenPlay repository metadata, and read-only Supabase pre-match timestamps. It does not open target outcomes or quote prices and does not authorize provider access.

### Frozen original model identity — rechecked from current main

- Main: `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Frozen candidate JSON blob: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Original feature builder blob: `401b3a0893371bfa4a488ec92a4a54af2678c8f7`.
- Protocol blob: `65729e9639720e67624c1481190aa22ae606f151`.
- Parsed `FEATURE_SETS["ALL_FOOTBALL"]` and candidate `features` match exactly, including order: 19/19.
- Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; weights remain 20×2; 3,799 training rows through 2026-06-30; `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`.
- No candidate, feature, imputer, scaler, weight, protocol or production artifact changed.

### Root-hold PR topology — use #1119, do not merge both root-hold variants

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) is based directly on current main, exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, 14 commits ahead and 0 behind main. Its exact-head Push [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) passed 119 V2 tests and the production-`.pkl` diff guard; its exact-head PR run [#52384466967](https://github.com/MaksimBlud/football-ai/actions/runs/52384466967) and all seven other required PR validations completed SUCCESS (8/8 total). It remains open and unmerged; HUMAN-MERGE only.
- [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) is a separate, divergent root-hold branch at `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`: comparison against current main reports 63 ahead and 2 behind. It is not a clean replacement for #1119. Do not merge both variants or restack the source chain onto #781 without a deliberate diff reconciliation.
- #1304, #1308 and #1312 are deliberately stacked on #1119. #1119 is therefore the current manual root-hold handoff; the stacked PRs remain unmerged until the root base is resolved.

### Source-before-quote and outcome-blind chain — exact code and CI re-read

- [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304), HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`: the Original Forward reader discovers the source artifact, verifies the successful parent run, artifact SHA, ten frozen CSVs and frozen candidate identity, and only then invokes the saved-quote callback. A source-parent, source-SHA or missing-prior-source failure stops before the quote callback. Exact-head Push/PR checks succeeded; the Push log reports 127 tests and no production-`.pkl` changes.
- [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`: current-season rows are scanned as raw bytes; only the header and bounded date prefix are decoded for same-day/future rows; full CSV parsing is restricted to prior-day rows. The archive stores only completed prior-day rows, while retaining the raw response SHA and byte count; raw same-day/future result tails are neither tokenized nor archived. Exact-head Push/PR checks succeeded; the Push log reports 135 tests and no production-`.pkl` changes.
- [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`: verifies the current-form fixture identity-set hashes/counts and source/quote chronology. Its exact-head Push/PR checks succeeded; the Push log reports 144 tests and no production-`.pkl` changes.
- These are synthetic/offline regression proofs, not evidence that a real permitted provider capture or quote has occurred. Provider-rights and root-hold gates remain closed. The corresponding current-main reader/parser is still unsafe until these changes are integrated through the HUMAN-MERGE chain.

### Fresh main workflow logs — no new V2 runtime evidence

The current-main scheduled-run list still contains the 2026-12-30 V2 sequence and no later run of these four V2 workflows:

- [Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420): 19 tests passed; reported 160 current-season prior-day rows, 10 historical files and 11 files total; artifact ZIP SHA-256 `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`. Main still parses the whole current-season CSV before filtering, so this artifact is not accepted as outcome-blind proof.
- [Free Diagnostic #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625): 53 tests passed; 3,800 historical rows; `quoted_fixtures=0`; no feature row with all 19 observed; no forecast/evaluation evidence.
- [Original Forward #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615): 71 tests passed; source archive SHA attestation succeeded; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`.
- [Current-Form Forward #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417): 53 tests passed; source artifact #18244211061 and its SHA were verified; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, and target outcomes were not read/scored.
- The latest unrelated no-API engineering checkpoint [#52951527370](https://github.com/MaksimBlud/football-ai/actions/runs/52951527370) passed its checkpoint job; it did not create V2 forecasts or change main.

### Strict pre-match-only Supabase refresh

A fresh read-only aggregate selected only event IDs and timestamps from `public.odds_snapshots`; no prices, scores, results or settlement were selected:

- 3,966 total rows;
- 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`;
- 327 distinct events with strict pre-match rows;
- 0 future strict pre-match rows;
- latest strict snapshot: 2026-10-13 14:48:53.042620 UTC;
- latest strict saved timestamp: 2026-10-13 14:48:53.157404 UTC.

The current `public.matches` future-fixture metadata query returned no rows. No Supabase write or DDL occurred.

### OpenPlay identity recheck

The current public GitHub API recheck confirms the existing HOLD in [PR #1321](https://github.com/MaksimBlud/football-ai/pull/1321): `lmmaster/openplay` exists and its README links the release to `nlbair/openplay/releases`, but the linked `nlbair/openplay` repository currently returns 404 and the inspected repository has no discoverable release. No dataset asset was downloaded. The audit's canonical-release-repository and upstream-rights checks remain unresolved; no integration is allowed.

### Safety boundary

No new provider request, paid request, quote-price read, target-outcome read, inference, training/refit, production `.pkl` change, Supabase write/DDL, main update, merge, cron change or other-agent setting change occurred. No outcome gate was opened. Existing PRs #657, #659 and #660 remain merged and were not duplicated.

---

## 2026-12-31 08:54 UTC — Football-Data rights recheck and actual V2 workflow audit

This checkpoint records a fresh public-policy recheck, the real 2026-12-30 V2 workflow logs, the current root-hold PR and a timestamp-only Supabase refresh. It does not authorize another provider request or accept the existing main-branch source artifact as outcome-blind evidence.

### Current main and live-workflow exposure

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main continuity file remains the 2026-10-18 snapshot, blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- The four current main V2 workflows remain unguarded and retain job-level Supabase credentials and mutable `@v4/@v5` action references:
  - Free Real-Quote Diagnostic: `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`, daily `13 6 * * *`.
  - Original Forward: `48ce3b0d8e31c4cf293b94500e9c320047311467`, daily `8 8 * * *`.
  - Current-Form Source Capture: `9722416862b42d55ff7181003353c39620f23cf2`, daily `50 5 * * *`.
  - Current-Form Forward: `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35`, daily `18 8 * * *`.
- Root-hold PR #1119 remains open and unmerged at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`. Its eight PR workflow checks and exact-head Push check passed. The diff applies a workflow-level `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes job-wide credentials, scopes credentials only to gated steps, pins the Actions and gates every live step and artifact upload across these four workflows plus candidate recovery. Its tests assert the existing daily schedules are preserved. This is a manual HUMAN-MERGE handoff, not a main-branch change.

### Fresh official Football-Data policy recheck — 2026-12-31

- The official data page still displays `Updated: 28/12/26` and says the free files are intended for private individuals, not commercial or AI data-training projects involving automated bots/scrapers: https://football-data.co.uk/data
- The official contact/fair-use page still states personal betting and/or academic research only, manual download or at most light automated download no more than twice per week, and excludes commercial or AI data-training projects involving bots/scrapers: https://football-data.co.uk/contact.php
- The twice-weekly ceiling is not permission for the four daily automated V2 workflows. The current recheck did not reveal a newer policy date or any provider-issued project authorization.
- PR #1289 remains a draft child in the Football-Data rights chain at HEAD `e8d9943307af5caee803226ee35bc0fb250240e2`. Its manifest and evidence keep automated source capture, frozen inference, AI training and commercial/public-product use fail-closed; `authorization=null`. This is the project's conservative rights control, not a legal conclusion about every possible manual personal or academic use.
- Consequently, the existing daily Football-Data downloads are not accepted as authorized evidence for continued automated V2 capture. Do not repeat them until the relevant permission is established and the root hold is resolved.

### Real main-branch workflow results — 2026-12-30

- [Current-Form Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), 13:12–13:13 UTC, was a scheduled run on main. Its log reports 19 tests passed, 160 current-season prior-day rows, 10 old-season files and 11 source files; candidate SHA matched `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. Artifact #18244211061 has ZIP SHA-256 `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`. The current main parser reads the full CSV with `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering, so the self-reported outcome-blind flag is not accepted as proof that protected columns were not parsed. The artifact was not downloaded or opened in this audit.
- [Free Real-Quote Diagnostic #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625), 14:09–14:10 UTC: 53 tests passed; the log reports 3,800 historical rows, `feature_count=19`, `quoted_fixtures=0`, and no scored quotes or paid calls.
- [Original Forward-Only #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615), 15:57–15:58 UTC: 71 tests passed; the source archive attestation verified artifact #18247832452, 10 historical files and 3,800 historical rows. The actual forward result is `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`; no paid calls or Supabase writes.
- [Current-Form Forward-Only #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417), 16:06–16:07 UTC: 53 tests passed; it verified source artifact #18244211061 and its ZIP SHA above, with 160 current-season history rows and 3,960 combined historical/current rows. The actual result is `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `evaluation_gate_open=false`. No prospective forecast or evaluation evidence was created.
- No later run of these four V2 workflows was present in the current main-SHA schedule-run list at the time of this audit. This does not mean the workflows are disabled.

### Strict pre-match-only Supabase refresh

A read-only query selected only event IDs and timestamps from `public.odds_snapshots`; it selected no prices, scores, results or settlement:

- 3,966 total snapshots;
- 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`;
- 327 distinct events with strict pre-match rows;
- 0 future snapshots;
- latest strict snapshot time: 2026-10-13 14:48:53.042620 UTC;
- latest strict saved `created_at`: 2026-10-13 14:48:53.157404 UTC;
- latest kickoff among strict rows: 2026-10-25 19:45:00 UTC.

A separate calendar-only query of `public.matches` for `match_date >= CURRENT_DATE` returned no rows. No Supabase write or DDL occurred.

### Safety boundary

No new Football-Data or StrikerAPI request, paid request, quote read, target-outcome read, feature calculation, inference, training/refit, production artifact change, Supabase write/DDL, main update, merge or schedule change occurred in this checkpoint. The original candidate, 19-feature order/weights, `active_lambda=0` and `shadow_lambda=1` remain unchanged.

---

## 2026-12-31 07:52 UTC — fresh main, pre-match database, exact CI and StrikerAPI documentation

This checkpoint was added after re-reading the current main SHA, main continuity file, active V2 PRs, exact-head workflow runs, their job logs, the current pre-match-only Supabase aggregates, and the provider's current public docs/OpenAPI. It supersedes earlier figures only where explicitly stated.

### Main and the real Original Forward / Current-Form workflows

- Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` is still the older 2026-10-18 snapshot (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`); the current replacement is this open documentation PR, not main.
- Re-read main `.github/workflows/serie-a-v2-forward-preview.yml` and `.github/workflows/serie-a-v2-current-form-source-capture.yml`. Main still has the 08:08 UTC Original Forward and 05:50 UTC Current-Form Source Capture schedules; the free diagnostic remains 06:13 UTC. No schedule was changed.
- Main Original Forward has a separate source-only attestation step before its quote-preview step, but `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` in `main()`. The reader-level source-first correction remains in #1304.
- Main Current-Form Source Capture still calls whole-file `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering and parses the full raw CSV again for row counts. The workflow's `target_outcomes_read=false` field is self-reported, not proof that protected columns were not parsed. The 2026-12-30 artifact was not downloaded or opened and is not accepted as outcome-blind evidence. The byte-prefix correction remains in #1308.

Actual main scheduled workflow logs re-read:

- [Current-Form Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), 2026-12-30 13:12–13:13 UTC: 19 tests passed; reported 160 current-season prior-day rows, 10 old-season files and 11 total source files; candidate SHA matched the frozen V2 candidate; uploaded artifact #18244211061 with ZIP SHA-256 `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`. It reported zero paid calls and zero Supabase writes. Because main parsed the full CSV, this is not admitted as outcome-blind proof.
- [Free Real-Quote Diagnostic #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625), 2026-12-30 14:09–14:10 UTC: 53 tests passed; 3,800 historical rows; zero diagnostic forecasts/quotes scored; zero paid-provider requests and Supabase writes.
- [Original Forward-Only #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615), 2026-12-30 15:57–15:58 UTC: 71 tests passed; source archive SHA verified from parent artifact #18247832452; 10 historical source files / 3,800 historical rows; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`; zero paid calls and Supabase writes. Its own uploaded diagnostic artifact was #18256010898 (ZIP SHA-256 `9af8ab4513f04999ae7203b8f417c493367680cae2f4c1d9f819972a8e2c5a85`).
- [Current-Form Forward-Only #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417), 2026-12-30 16:06 UTC: 53 tests passed; verified source artifact #18244211061 / SHA `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`; 160 current-season rows and 3,960 combined historical/current rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`; target outcomes not read/scored.
- The current main commit's schedule-run list contains no later Original Forward, Current-Form Source Capture, Free Diagnostic or Current-Form Forward run after this 2026-12-30 sequence. This is the observed run-list window, not a claim that the workflows are disabled.

### Strict pre-match-only Supabase aggregate

A fresh read-only query of `public.odds_snapshots` selected only event IDs and timestamps; it did not select prices, scores, results or settlement:

- 3,966 total snapshots;
- 3,915 rows satisfying `snapshot_time_utc < created_at < commence_time_utc`;
- 327 distinct events with strict pre-match rows;
- 0 future strict pre-match rows and 0 future strict pre-match events;
- latest strict pre-match `created_at`: 2026-10-13 14:48:53.157404 UTC.

A separate calendar-only query of `public.matches` for `match_date >= CURRENT_DATE` returned no rows. No target-outcome fields were selected; no Supabase write or DDL occurred.

### Current StrikerAPI docs/OpenAPI snapshot — 2026-12-31

The official endpoint pages were re-read on this date; several pages reported updates within the preceding hour. No account/key was used, no provider request or estimate-only request was made, and no credits were spent.

- [`get_game`](https://strikerapi.com/docs/get-game) costs 5 credits per held match and accepts up to 10 `game_ids` in one HTTP request; billing remains per match. The example response includes team-level `yellow_cards` and `red_cards`, but the rendered formal field list enumerates `yellow_cards` and omits `red_cards`. Neither field is admitted to original V2 card features until a paired historical semantic/parity audit is completed.
- [`get_events`](https://strikerapi.com/docs/get-events) costs 10 credits per single-game call and is included within the free allowance for the latest two seasons. Its public response documents `events[].type` as a string, without an enum or second-yellow counting rule. This does not resolve the original `HY/AY/HR/AR` mapping.
- [`get_line_at_time`](https://strikerapi.com/docs/get-line-at-time) costs 5 credits per call and returns both `at_time` and `closing`. Only the requested-time `at_time` capture may be retained; `closing` is later information and must be discarded. The rendered page represents `at_time.prices` as a string, while the current [OpenAPI 3.1 schema](https://mcp.strikerapi.com/openapi.json) declares an object of numeric-or-null values. The existing validator must continue to fail closed on unknown shapes and must not infer the frozen market from this provider response.
- [`get_line_movement`](https://strikerapi.com/docs/get-line-movement) costs 10 credits per call and is a separate endpoint; do not apply its price to the at-time planner.
- [Usage Rights](https://strikerapi.com/docs/usage-rights) explicitly permits private storage, deriving values, research, backtesting and training one's own models on every plan, including free, while the account remains open. It prohibits redistributing raw datasets/feeds/APIs and raw/bulk odds exports; it grants no league rights and does not publish an upstream source list per dataset.
- [Data timing and rights](https://strikerapi.com/docs/timing-and-rights) says match details are refreshed hourly and daily, a finished match is refetched for about a day and a half, and current records are overwritten. It does not provide a complete immutable per-field first-seen history or a per-dataset upstream source list. A provider `updated_at` value alone is not a project receipt. Any future capture still needs exact raw response bytes/SHA, local receipt time, source-run/owner witness, and strict source-capture < quote-capture < scheduled kickoff chronology.

### Credit-plan reconciliation — do not combine incompatible scenarios

- Direct-main [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241), current exact HEAD `5167bf9f25778fbbfee7e02b9e3fa44d015cebdf`, is the direct-main offline planner. Its exact-head Push #52820189019 and dedicated PR check #52820202794 both passed 59 primary planner tests plus 16 rolling-cohort tests (75 total); all seven PR-event checks for this exact HEAD completed SUCCESS (#52820202842, #52820202962, #52820202816, #52820202854, #52820202794, #52820202879, #52820203018). The 623-credit figure is a separate synthetic 12-target / 96-hour single-window example (581 source estimate + 2 schedule discovery + 40 quote), not the full cohort. Its rolling-cohort test also uses a synthetic 30-target / three-window 10/10/10 example with monthly totals 254 / 302 / 202 = 758 credits. Those caller-supplied test fixtures are not a measured real Serie A schedule or history union.
- Stacked Draft [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) is at exact HEAD `602a623c5b8d26580363e9ba2ad4477279203c29`, based on #1286 rather than main. Its exact-head Push #52912097142 and source-bundle Push #52912097165, plus exact-head PR #52912103078, source-bundle PR #52912103044 and private-capture PR #52912103039, all completed SUCCESS. The exact-head and source-bundle logs each report 78 passed tests; the private-capture log reports 29 passed tests; frozen candidate and production `.pkl` guards pass.
  The 758-credit #1241 fixture and the 1,882-credit #1288 fixture are **not directly comparable**: #1241's synthetic quote plan uses the `get_odds` path and three caller-supplied windows; #1288's synthetic plan uses `get_line_at_time` and an 8/8/8/6 four-period split with different source-detail allocations. Neither is based on a witnessed real target-fixture set or measured per-window source-ID union. The actual 30-event free-credit budget remains unknown; do not select either total as a live estimate.\n- #1288's synthetic 8/8/8/6 plan is 498 / 498 / 498 / 388 = 1,882 credits across four nominal 500-credit monthly periods. This is not a measured live fixture-ID union, a verified account balance, or a guarantee of entitlement. It is not yet integrated with direct-main #1241 and does not authorize provider calls. The earlier 881-credit arithmetic is explicitly superseded for the full 30-event cohort because it reused one source bundle across a freshness boundary. Do not present 623 or 1,882 as a measured actual cohort cost.

### Open PR reconciliation and frozen invariants

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the direct-main root default-deny hold at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`: eight exact-commit PR checks and the dedicated Push check succeeded; the Push log reports 119 tests. The branch removes job-wide Supabase secrets, pins actions, and gates live capture/attestation behind `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`. It is still open; HUMAN-MERGE only.
- #709 changes the same Current-Form workflow file as #1119. Do not merge them independently; review #1119 first, then restack and revalidate #709 if still required.
- #1304, #1308 and #1312 remain stacked source-first/outcome-blind/identity-clock corrections outside main. Their latest dedicated exact-head PR runs remain successful; no live source or quote admission is claimed.
- [#1321](https://github.com/MaksimBlud/football-ai/pull/1321) is the newer OpenPlay historical-source audit, exact HEAD `f85e4944fc7a60f4735cef6437420e1783043463`: dedicated Push and PR audit checks plus six repository PR validations succeeded; its dedicated log reports 11 tests. OpenPlay remains HOLD: canonical release identity/assets, upstream rights, exact card parity and 2026/27 coverage are unverified. No dataset was downloaded. Do not create another OpenPlay audit duplicating #1321/#789.
- PRs #657, #659 and #660 are confirmed merged; no work was duplicated.
- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order and original weights remain unchanged; `active_lambda=0` remains market and `shadow_lambda=1` remains research-only. Historical stability remains FAILED, eligible prospective primary events remain 0/30, and Brier/LogLoss remain unavailable. No provider request, paid The Odds API call, protected outcome read, inference, training/refit, production `.pkl` change, Supabase write/DDL, main update, merge, schedule change or other-agent setting change occurred.


## 2026-12-31 01:50 UTC — fresh Original V2 runtime, CI, and source-rights checkpoint

This checkpoint supersedes earlier run summaries only where explicitly stated. Fresh main and the active documentation branch were read before recording it.

### Main and current source/forward runtime

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and its top entry is still 2026-10-18. The current continuity snapshot is on this PR branch, not main.
- Re-read the main workflow `.github/workflows/serie-a-v2-forward-preview.yml`, the free diagnostic workflow, and current-form source-capture workflow. The existing schedules remain 08:08, 06:13 and 05:50 UTC respectively. No schedule was changed.
- The Original Forward workflow has a separate source-only attestation step before the quote-preview step. The Python reader itself still calls `fetch_saved_upcoming_serie_a_quotes` before local `discover_archives`; PR #1304 makes the reader internally source-first. The most recent Original Forward run had zero quotes, so no real quote-level source-before-quote admission was demonstrated.
- Main's current-form source parser still uses whole-file `pd.read_csv(BytesIO(raw))` and archives the raw current-season CSV. PR #1308 is the byte-prefix, prior-day-only correction; it remains outside main.

### Actual main workflow logs re-read

- [Current-Form Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), 2026-12-30 13:12–13:13 UTC: SUCCESS; 19 tests; feature-input gate 160; 160 current-season prior-day rows; 10 frozen old-season files; 11 files total; artifact SHA-256 `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`; zero paid calls and Supabase writes; target outcomes not scored.
- [Free Real-Quote Diagnostic #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625), 2026-12-30 14:09–14:10 UTC: SUCCESS; 53 tests; 3,800 historical rows; 19 frozen features; `diagnostic_scored=0`; no paid requests or Supabase writes.
- [Original Forward-Only #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615), 2026-12-30 15:57–15:58 UTC: SUCCESS; 71 tests; real source attestation verified artifact `18247832452`, parent source run `52766785625`, 10 pre-prospective source files and 3,800 historical fixtures; source ZIP SHA-256 `9af8ab4513f04999ae7203b8f417c493367680cae2f4c1d9f819972a8e2c5a85`; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`.
- [Current-Form Forward-Only #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417), 2026-12-30 16:06 UTC: SUCCESS; 53 tests; verified source artifact `18244211061`, SHA-256 `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`; source parent completed 13:13:45 UTC; 160 current-season rows; 3,960 historical + current rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, evaluation gate closed.
- The latest 100 schedule-triggered main runs inspected contained no newer Original Forward, current-form source-capture, free diagnostic or current-form forward run after the above Dec 30 sequence. This is an observed run-list window, not a claim that workflows are disabled.

### Strict pre-match Supabase aggregate

Read-only query of `public.odds_snapshots` selected only timestamps and event IDs:

- 3,966 total rows;
- 3,915 strict pre-match rows under `snapshot_time_utc < created_at < commence_time_utc`;
- 327 unique events with strict rows;
- 0 future rows with strict pre-match quotes;
- latest strict snapshot: 2026-10-13 14:48:53.042620 UTC.

No odds prices, scores, results, settlement or target-outcome fields were selected. No Supabase write/DDL occurred.

### Current PR dependency and CI reconciliation

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the selected root default-deny hold, direct base `main`, exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, Ready for review and mergeable. Its eight exact-commit PR workflows all completed SUCCESS; dedicated push [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) also completed SUCCESS. The exact V2 shadow job reports 119 tests and verifies the exact source SHA plus no production `.pkl` changes. HUMAN-MERGE only.
- [#709](https://github.com/MaksimBlud/football-ai/pull/709) is a direct-main, non-Draft offline-push-validation guard, HEAD `268f3fdc82036fca0e44dc0aef20d39423cfda2d`. Its seven PR validation workflows completed SUCCESS; the dedicated V2 shadow job reports 86 tests and the production `.pkl` diff guard passed. It changes the same `.github/workflows/serie-a-v2-current-form-source-capture.yml` file as #1119. Do not merge the two independently or assume both changes are integrated: review #1119 first, then restack/revalidate #709 on the resulting root-hold base if its offline push job is still desired.
- [#1304](https://github.com/MaksimBlud/football-ai/pull/1304) is stacked on #1119 and has dedicated exact-head PR + Push tests successful (127 tests per run). [#1305](https://github.com/MaksimBlud/football-ai/pull/1305) and [#1306](https://github.com/MaksimBlud/football-ai/pull/1306) are its artifact-catalog and bounded-transport children.
- [#1308](https://github.com/MaksimBlud/football-ai/pull/1308) is stacked on #1119; dedicated exact-head PR + Push tests both succeeded (135 tests per run). [#1312](https://github.com/MaksimBlud/football-ai/pull/1312) is stacked on #1308; exact-head PR [#52858291903](https://github.com/MaksimBlud/football-ai/actions/runs/52858291903) and Push [#52858282606](https://github.com/MaksimBlud/football-ai/actions/runs/52858282606) both succeeded with 142 tests each. The 163-vs-160 live identity sets are still not proven equal; the tests prove fail-closed behavior on a synthetic mismatch.
- [#1310](https://github.com/MaksimBlud/football-ai/pull/1310) is a separate direct-main diagnostic-only StrikerAPI card-semantics audit; exact-head PR and Push runs passed 32 tests each. It does not admit HY/AY/HR/AR into the frozen 19-feature vector.
- Existing provider audits already cover the newly rechecked free-source candidates: [#1141 SportStatsAPI](https://github.com/MaksimBlud/football-ai/pull/1141) remains Draft/HOLD with 7/7 PR + 1/1 Push checks; [#1229 BALLDONTLIE](https://github.com/MaksimBlud/football-ai/pull/1229) remains Ready for review but GitHub reports mergeable=false, with 7/7 PR checks and seven offline audit tests. Do not create duplicate audits. SportStatsAPI Free still excludes match statistics; BALLDONTLIE Free still excludes match/team match statistics. No account, key, API call, trial or data download was used.
- [#1225](https://github.com/MaksimBlud/football-ai/pull/1225) remains the documentation branch; the previous exact HEAD `5513c9cd4062e9c8bab5aac587c85a5d3014b96d` had 7/7 exact-commit PR validations SUCCESS. This checkpoint is added only on that documentation branch.

### Frozen model and safety

Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with the original 19-feature order and weights unchanged. `active_lambda=0` remains market; `shadow_lambda=1` remains research-only. Historical stability remains FAILED; eligible prospective forecasts remain 0/30; Brier/LogLoss comparison remains unavailable. No provider request, paid The Odds API call, protected-outcome evaluation read, inference, training/refit, production `.pkl` change, Supabase write/DDL, main update, merge, schedule change or other-agent setting change occurred in this cycle.

## 2026-12-30 23:56 UTC — exact-head CI and pre-match runtime reconciliation

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main's own `PROJECT_CONTINUITY.md` is still the older 2026-10-18 snapshot; this documentation PR is the current replacement and remains HUMAN-MERGE only.
- [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312) now has exact HEAD `372fe8c065b9464dec7944295d939971a96f2300`. Both [PR run #52858291903](https://github.com/MaksimBlud/football-ai/actions/runs/52858291903) and [push run #52858282606](https://github.com/MaksimBlud/football-ai/actions/runs/52858282606) completed SUCCESS on that exact SHA. Their job logs show **142/142 tests passed each**, exact-source-HEAD assertions passed, and no production `.pkl` changes. The tests use synthetic fixture identities and actual restored frozen V2 weights; they prove the metadata/CSV identity mismatch fails closed, not that the live 163-vs-160 sets match. #1312 is Draft and stacked on #1308, which is stacked on root hold #1119.
- [PR #1310](https://github.com/MaksimBlud/football-ai/pull/1310), exact HEAD `2e940d47f70173c31e2cbbeae19dbbcf7cd98bb8`, has [PR run #52848938971](https://github.com/MaksimBlud/football-ai/actions/runs/52848938971) and [push run #52848926729](https://github.com/MaksimBlud/football-ai/actions/runs/52848926729) SUCCESS. Both exact-head logs show **32/32 tests passed** and no production `.pkl` changes. This remains diagnostic-only: no card field is admitted to the original 19-feature vector.
- Before this update, documentation PR #1225 HEAD was `fce229e45c3c9868517d826841ad7d0104d27f1f`; all seven applicable PR validation workflows completed SUCCESS on that exact SHA: Research #52858295180, Serie A #52858295191, Bundesliga #52858295199, Eredivisie #52858295204, La Liga Market Anchor #52858295233, Ligue 1 #52858295257 and Product #52858295319. This update creates a new documentation HEAD and therefore requires its own fresh exact-head validation.

### Main-branch workflow evidence (metadata/logs only; no source archive downloaded)

- Current-Form Source Capture [run #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), 2026-12-30 13:12 UTC: 19 tests passed; reported 160 current-season prior-day rows and 10 old-season files; artifact #18244211061, SHA-256 `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`. Main's `validate_current_season_csv` still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering and parses the full raw CSV again for total-row count. Therefore this main artifact is **not accepted as outcome-blind evidence**; it was not downloaded/opened. #1308 is the byte-prefix correction.
- Free Real-Quote Diagnostic [run #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625): 53 tests passed; public-only source/no paid-provider key; artifact #18247832452, SHA-256 `a50d4d2daa44938313a36c9b59faf028ae41c6c68b23167e1a3c8612d6b9a90d`.
- Original Forward [run #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615): 71 tests passed; source archive SHA verified, 3,800 historical rows / 10 pre-prospective source files; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, paid calls 0 and Supabase writes 0. Main's `main()` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; #1304 is the source-before-quote fix.
- Current-Form Forward [run #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417): 53 tests passed; it verified artifact #18244211061 and reported 160 current-season rows / 3,960 combined historical rows, but `quotes_seen=0` and `v2_current_form_shadow_captured=0`. Target outcomes were not read/scored. Because the source artifact came from the pre-fix full-file parser, this is not accepted as outcome-blind current-form runtime proof.

### Fresh read-only pre-match Supabase aggregate

Query selected only `league`, `event_id` and timestamps from `public.odds_snapshots`; no prices, score, results or settlement fields were selected.

- Total rows: **3,966**.
- `snapshot_time_utc < created_at`: **3,966**.
- `created_at < commence_time_utc`: **3,915**.
- Strict `snapshot_time_utc < created_at < commence_time_utc`: **3,915 rows / 327 events**.
- **51** rows have `created_at >= commence_time_utc` and are excluded from strict pre-match evidence; zero rows have null timing fields or `snapshot_time_utc >= created_at`.
- Serie A: **620 strict rows / 63 events**; latest strict snapshot **2026-10-13 14:48:53 UTC**. Every league has zero future events with a strict saved quote.
- This is a timestamp-only audit. It does not create forecasts or open any target outcome.

### Independent free-source recheck

The current Big Balls terms (effective 2026-08-10) allow private storage and internal model training/evaluation/backtesting while prohibiting raw-feed resale/redistribution ([terms](https://bigballsdata.com/legal/terms)). The current Serie A page is still internally inconsistent: its capability matrix says advanced match statistics `/v1/matches/{id}/statistics` starts at Edge, while the FAQ says the route is Free but `expected_goals` is Solo+ ([capability matrix and FAQ](https://bigballsdata.com/serie-a-api)). The route's Free entitlement and current per-fixture/per-field coverage remain unverified; PR #952 stays HOLD_NO_INTEGRATION. No account, key, API request, download or credit spend occurred.

### Binding V2 status

- Original frozen candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order and 20×2 weights remain frozen.
- `active_lambda=0` remains market; `shadow_lambda=1` remains research-only. Historical stability gate remains FAILED. Eligible prospective completed forecasts remain **0/30**; no admissible independent Brier/LogLoss comparison exists.
- Five public tables remain RLS-disabled per Supabase schema advisory; no RLS/DDL change was made under the no-write/no-DDL constraint.
- No main update, merge, production `.pkl` change, provider call, paid API call, Supabase write/DDL, target-outcome read, inference, training/refit, bet or promotion occurred. HUMAN-MERGE remains mandatory.


## 2026-12-30 22:59 UTC — metadata/source identity count discrepancy

- Re-read fresh main at `84c9f61e0750e73d052a600b201c04a912edb5ae` and inspected the exact main Current-Form Source Capture run [#52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420). Its safe log summary reports 160 current-season prior-day CSV rows and `feature_source_gate_passed=true`; artifact #18244211061 remains uninspected because main archived the unfiltered CSV.
- A new read-only Supabase query selected only `match_date, home_team, away_team` metadata from `public.league_finished_results` for `league='SERIE_A'`, `season='2026-2027'`. It returned **163 unique fixture identities**, from 2026-08-22 through 2026-12-20. `source_updated_at_utc` is NULL for all 163; `persisted_at_utc` is populated for all 163. No score, result, odds, settlement or target-outcome columns were selected.
- The fresh Supabase metadata count (163) and the earlier source-capture counts (160 metadata-gate identities and 160 prior-day CSV rows at 13:12 UTC) are from different observation times. This is a three-identity temporal delta, not proof of a same-time identity-set mismatch; no row-level identity comparison was performed and the raw source artifact was not opened. Main's current source-capture code does not compare exact Supabase and CSV identity sets, so exact parity remains unverified.
- Added a synthetic regression to existing [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312): 163 metadata identities versus 160 CSV identities must fail closed before historical downloads or output-directory creation. No real fixture rows, protected outcomes, scores, results or odds were used in the test. New commit `91a8a50c57204b6377afca93a2ee5576e2d22a21`; exact-head PR run [#52857837170](https://github.com/MaksimBlud/football-ai/actions/runs/52857837170) and push run [#52857831897](https://github.com/MaksimBlud/football-ai/actions/runs/52857831897) both completed SUCCESS on that exact SHA. Each ran 142 tests, verified the checkout SHA and confirmed no production `.pkl` changes.
- The 30-event feature-input gate is numerically exceeded, but exact identity parity remains blocked. This does not open the separate target-outcome evaluation gate, which remains 0/30. No protected target outcomes were read.
- No main update or merge, provider request/credit spend, raw artifact download, Supabase write/DDL, production `.pkl` change, schedule change, inference, training/refit, betting or promotion occurred. HUMAN-MERGE remains mandatory.

---

## 2026-12-30 16:48 UTC — later Original Forward and Current-Form Forward recheck; pre-match database refresh


## 2026-12-30 22:00 UTC — dependency-chain clarification

- [PR #1305](https://github.com/MaksimBlud/football-ai/pull/1305) is a separate required child of #1304: exact HEAD `0aca02a39b4cffcc039f1c9de833d7f286e62149`, two exact-head checks SUCCESS, 132 dedicated tests. It adds fail-closed GitHub artifact-catalog pagination: exact page cardinality, stable `total_count`, duplicate IDs, bounded pages and valid SHA metadata. #1304 alone does not yet include this complete-catalog guard.
- [PR #1306](https://github.com/MaksimBlud/football-ai/pull/1306), exact HEAD `9c39fc8c4ea503dcbe4331f3ff73ff1ceb57534d`, two checks SUCCESS, adds bounded artifact transport/ZIP expansion and rejects source-artifact download while the repository is public. Repository metadata still says `private=false`; do not fetch or inspect current raw source artifacts. #1306 is Draft and stacked on #1305.
- [PR #1309](https://github.com/MaksimBlud/football-ai/pull/1309) is closed/merged into the #1308 working branch, not main; exact HEAD `c0b443283d868968a96a444312b0fe2d06231bb7`, 134 tests passed, exact-head CI SUCCESS. #1312 remains the separate identity-restack PR on the #1308 branch.
- The rights/schedule witness chain remains separate: #1298 is still `mergeable=false` on stale base `f781c775` while main is `84c9f61e`; #1299/#1300/#1302/#1303/#1307 and dependent #1313/#1314/#1320 must not be treated as main-integrated. #1313 has 3/3 checks SUCCESS, #1314 2/2, #1320 1/1, but their branch dependency chain is not resolved.
- [PR #1310](https://github.com/MaksimBlud/football-ai/pull/1310) final exact HEAD is now `2e940d47f70173c31e2cbbeae19dbbcf7cd98bb8`; all 8 exact-head checks SUCCESS, including 32 dedicated card-audit tests on both PR and push. It remains Draft/HUMAN-MERGE; the offline-only helper does not inspect or interpret correction summary/detail, does not claim outcome-blind live parsing, and does not enable any frozen card input.
- No branch in this dependency chain was merged into main during this update. No live provider request, raw artifact download, Supabase write/DDL, production artifact change, protected target-outcome read, schedule edit or automatic promotion occurred.



## 2026-12-30 21:50 UTC — fresh runtime, correction-feed audit and exact-head CI recheck

- Re-read public `main` and this file before work. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (commit 2026-12-06 11:05:01 UTC); main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This entry is committed only to this existing continuity PR branch. No main update or merge.
- Fresh scheduled Original-V2-family runs on the exact main SHA:
  - [Current-Form Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), 2026-12-30 13:12:52–13:13:45 UTC, SUCCESS; 19 tests passed. Compact run log: 160 current-season prior-day CSV rows, ten frozen old-season CSVs, 11 files total; it does not print the Supabase metadata-gate count. A separate read-only Supabase query in this run returned 163 unique fixture identities (see the 22:59 UTC discrepancy note). Candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. Artifact #18244211061, 445,431 bytes, ZIP digest `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`.
  - [Free Real-Quote Diagnostic #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625), 14:09:34–14:10:29 UTC, SUCCESS; 53 tests passed; zero quoted fixtures and zero paid provider calls.
  - [Original Forward-Only Preview #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615), 15:57:38–15:58:19 UTC, SUCCESS; 71 tests passed; source attestation succeeded, but zero saved quotes and zero forecasts.
  - [Current-Form Forward-Only Preview #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417), 16:06:15–16:07:00 UTC, SUCCESS; 53 tests passed; verified source artifact #18244211061 and digest above, 160 current-season history rows, zero quotes and zero shadow captures. The separate prospective outcome-evaluation gate remains closed; no target evaluation outcomes were read or scored.
- The successful source-capture run is **not accepted as outcome-blind proof**. Main source-capture module blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still performs two full-file `pd.read_csv(BytesIO(raw))` parses and writes the unfiltered raw current-season CSV into its archive. Do not download or inspect that artifact's CSV. It is not evidence that same-day/future result tails were excluded from parsing or archival. Existing [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, replaces this with date-prefix-only parsing, archives only completed prior-day rows, and stores the full source-response SHA separately; exact-head PR and push checks both succeeded, with 135 dedicated tests passed. [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), HEAD `3406368dee9151cf2cce1bea8605c152029070ec`, adds exact fixture-identity reconciliation and has two successful exact-head checks, 141 tests. [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304), HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, enforces source-parent/SHA/time verification before the first saved-quote read and has two successful exact-head checks, 127 tests. All three are still Draft/stacked on root hold #1119; none is in main.
- Root safety PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, Ready and mergeable against exact main SHA. HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; all 9 exact-head PR checks are SUCCESS, including 119 dedicated V2 tests and no production `.pkl` changes. It sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` for the live V2 workflows and gates source/quote access and artifact upload while preserving the existing schedule declarations. This is the root prerequisite for the #1304/#1308/#1312 safety chain. HUMAN-MERGE remains mandatory.
- Fresh same-day training/serving parity audit [PR #1290](https://github.com/MaksimBlud/football-ai/pull/1290), exact HEAD `ab5b1e78b8c38cb94caf40bb38efd5898beb405d`, is Ready/mergeable with all 6 applicable PR checks SUCCESS. On the exact ten frozen historical CSV byte streams (3,800 rows), it found zero duplicate fixture identities and zero same-team same-date reuse; sequential original-builder and date-batched no-same-day-update replay matched across all 72,200 feature cells, and the original 3,799-row training fingerprint was reproduced exactly without fitting/refitting. The synthetic duplicate-team test documents a defensive hazard only; it is not evidence of leakage in the frozen training inputs.
- [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294), exact HEAD `3529d645d066575e141bd3695301b8894405c7f0`, remains Ready/mergeable with 7/7 checks SUCCESS; it pins the candidate SHA, ordered 19-feature contract, 20×2 weights, market source priority and `active_lambda=0` / `shadow_lambda=1`. [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241), exact HEAD `5167bf9f25778fbbfee7e02b9e3fa44d015cebdf`, has 8/8 checks SUCCESS and remains an offline credit planner only; it does not authorize a provider request or assume a second monthly credit grant.
- New official StrikerAPI documentation rechecked 2026-12-30: [get_changes_since](https://strikerapi.com/docs/get-changes-since) costs 1 credit, supports league scope and correction-only filtering, and the Dec 28 update says counted player/team-stat corrections are logged from Dec 23. Its OpenAPI still leaves `events[].detail` as an arbitrary object and does not specify the corrected team-stat field/value schema or a per-field first-seen source timestamp. It is a possible correction signal, not proof of original HY/AY/HR/AR parity or source-before-quote. No API call, estimate-only call, key operation or credit spend occurred.
- Updated existing [PR #1310](https://github.com/MaksimBlud/football-ai/pull/1310) with an offline SHA-bound `get_changes_since` correction-metadata audit. Exact HEAD `7c1943c113593acb1ef8cdcde60ed2a1f05794e2`; dedicated V2 PR and push runs #52847784100/#52847781695 both succeeded with 32 tests each, and all 7 applicable PR validation workflows completed SUCCESS. The helper does not inspect correction summary/detail, does not claim per-field revision provenance, and always leaves card parity and all four card-feature eligibility flags UNVERIFIED/false. PR remains Draft.
- Fresh read-only Supabase aggregate selected only `public.odds_snapshots` timestamp/league/event metadata. Total 3,966; strict pre-match rows 3,915 across 327 events under `snapshot_time_utc < created_at < commence_time_utc`; future strict rows 0. Serie A: 625 total, 620 strict, 63 events; latest strict snapshot `2026-10-13T14:48:53.04262Z`. No odds values, scores, results, settlement fields or target outcomes selected. Security Advisor still reports five public tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`; no DDL/policies changed.
- Current public Football-Data pages display Updated 28/12/26. The [data page](https://football-data.co.uk/data) says the free files are intended for private individuals and not commercial or AI data-training projects using automated bots/scrapers; the [fair-use page](https://football-data.co.uk/contact.php) limits use to personal betting/academic research via manual or light automated access no more than twice weekly. The main daily collector is not cleared by that wording. The existing fail-closed #1119 is therefore the safe root change; no provider contact or download occurred.
- Frozen original V2 remains unchanged: 19 features, candidate SHA above, original weights/scaler/imputer unchanged, 3,799 training observations through 2026-06-30, `active_lambda=0`, `shadow_lambda=1` research-only, historical stability gate FAILED, prospective evaluation 0/30, Brier/LogLoss unavailable. No inference, refit, threshold tuning, promotion, bet, paid The Odds API call, StrikerAPI request, Supabase write/DDL, production `.pkl` change, schedule change, main mutation or protected target-outcome read occurred.


- Re-read default `main` and the current original V2 workflows. Main remains exactly `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This update is confined to this existing documentation PR branch. No main update or merge.
- New scheduled [Current-Form Forward run #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417), 2026-12-30 16:06:15–16:07:00 UTC, completed SUCCESS on main SHA above. The exact job log records **53 tests passed**. It independently verified source artifact #18244211061 from Source Capture run #52757254420, with artifact digest `sha256:4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`, 160 current-season prior-day rows, ten old-season CSVs, 3,960 historical+current rows, source age 10,393 seconds at verification, and `fresh_for_new_quote=true`. The output still has `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `target_outcome_evaluation_gate_open=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Output artifact #18256881314 is 446,620 bytes, digest `sha256:aa5afea316fef8410bd837214b0399586b8b72d3294e9b1d782a5a29b4bdfa4d`. This is a verified source-artifact handoff, not a quote or forecast.
- Rechecked [Original Forward run #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615), 15:57:38–15:58:19 UTC, SUCCESS with **71 tests passed**. Its source-attestation step verified artifact #18247832452 from Free Real-Quote Diagnostic #52766785625, covering 3,800 historical results and ten pre-prospective files. The forward output remains `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `paid_provider_calls=0`, and `supabase_writes=0`. Output artifact #18256010898 is 1,458 bytes, digest `sha256:9af8ab4513f04999ae7203b8f417c493367680cae2f4c1d9f819972a8e2c5a85`. Since no quote exists, this is not an end-to-end source-before-quote observation.
- Fresh main code inspection confirms the current-form raw-response issue remains: `serie_a_v2_current_form_source_capture.py` blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` calls full-file `pd.read_csv(BytesIO(raw))` before date filtering, calls `pd.read_csv` again to count all rows, and archives the unfiltered upstream `raw` response. Therefore the 160 prior-day row count in today's run is not accepted as outcome-blind byte-level source proof. Do not download or inspect that source CSV. Existing [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, and [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), exact HEAD `3406368dee9151cf2cce1bea8605c152029070ec`, remain the non-duplicate prefix-first/filtered-archive and exact-identity fixes. Both exact-head PR and push checks are successful; both remain Draft/stacked on root hold #1119, not in main.
- Fresh read-only Supabase aggregate selected only `public.odds_snapshots` league, event ID and timestamps. Total **3,966** snapshots; **3,915** strict pre-match rows across **327** events under `snapshot_time_utc < created_at < commence_time_utc`. Serie A: **625** total, **620** strict pre-match, **63** events; latest strict snapshot `2026-10-13T14:48:53.042620Z`. No odds values, scores, results, settlements or target outcomes were selected. No new pre-match quote evidence exists.
- Refreshed official StrikerAPI documentation on 2026-12-30. The current `get_game` example still shows `team_stats[].red_cards`, but its formal response-field list reaches `team_stats[].yellow_cards` and does not document `red_cards`; `get_events.events[].type` remains an un-enumerated string, so second-yellow/red-card semantics remain unverified. The current `get_line_at_time` response still documents `at_time.prices` as a string and also returns a later `closing` block; only a validated `at_time` projection could be retained. `get_data_status` is dataset-level freshness, not a per-match event revision timestamp. Sources: [get_game](https://strikerapi.com/docs/get-game), [get_events](https://strikerapi.com/docs/get-events), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), [get_data_status](https://strikerapi.com/docs/get-data-status), [usage rights](https://strikerapi.com/docs/usage-rights). The terms permit storage, research and training one's own models but do not grant league rights or publish per-dataset upstream source lists. This does not resolve the project-specific upstream-rights, card-semantics or quote-schema HOLD. No provider request, estimate-only call, API-key operation or credit spend occurred.
- Exact current-head CI recheck: [#1320](https://github.com/MaksimBlud/football-ai/pull/1320) HEAD `53089c7a874fcf09840f4640e744f5c80126d9c9` has successful schedule-first witness validation run [#52787012453](https://github.com/MaksimBlud/football-ai/actions/runs/52787012453); it remains Draft and offline-only. [#1225](https://github.com/MaksimBlud/football-ai/pull/1225) current HEAD before this update `f409a86ac96d8932d24bb436313fd68064b10c22` had all **7/7** PR validation workflows successful (runs #52787492611, #52787492572, #52787492532, #52787492529, #52787492597, #52787492514, #52787492594). [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, direct to main, mergeable, exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, with 8/8 PR validations successful. [#1294](https://github.com/MaksimBlud/football-ai/pull/1294) remains open, non-Draft, direct to main, mergeable, exact HEAD `3529d645d066575e141bd3695301b8894405c7f0`, with 7/7 PR validations successful. No PR was merged.
- Safe Engineering Agent Auto-Merge run [#52787742296](https://github.com/MaksimBlud/football-ai/actions/runs/52787742296) completed SUCCESS but its actual job log says `SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI`; it did not merge a V2 PR. PRs #657, #659 and #660 remain confirmed merged. Temporary #1316, #1318 and #1319 are closed unmerged; their work is consolidated in #1320.
- Frozen original V2 remains unchanged: candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, exact 19-feature order and original weights/scaler/imputer unchanged, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED, prospective evaluation gate **0/30**, Brier/LogLoss unavailable. No inference, refit, threshold tuning, bet, promotion, paid The Odds API call, provider credit spend, Supabase write/DDL, production `.pkl` change, schedule change, main mutation or protected target-outcome read occurred.

---


## 2026-12-30 18:55 UTC — fresh workflow, Supabase and provider-schema recheck

This entry records only the new checks from this run. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge was performed.

### Exact scheduled V2 runs on main

- Current-Form Source Capture #52757254420: 2026-12-30 13:12:52Z, SUCCESS, 19/19 tests; 160 current-season prior-day rows were reported. The current main parser still parses the full raw CSV before filtering, so this artifact is **not** accepted as outcome-blind proof.
- Free Real-Quote Diagnostic #52766785625: 2026-12-30 14:09:34Z, SUCCESS, 53/53 tests; zero quotes, so source-before-quote chronology was not exercised.
- Original Forward-Only Preview #52786161615: 2026-12-30 15:57:38Z, SUCCESS, 71/71 tests; source artifact SHA verified, but zero quotes, zero forecasts and zero V2 previews.
- Current-Form Forward-Only Preview #52787742417: 2026-12-30 16:06:15Z, SUCCESS, 53/53 tests; source SHA verified, zero quotes and zero shadow forecasts, target outcomes not read.

No later V2 scheduled run was present in the main schedule-run inventory at 18:55Z. These are successful integrity/regression runs, not successful live predictions. The main `serie-a-v2-forward-preview.yml` still schedules at 08:08 UTC and its current entrypoint calls the saved-quote reader before source-archive discovery; #1304 is the unmerged source-preflight fix. The current-form forward workflow remains separate at 08:18 UTC; no cron was changed.

### Fresh read-only Supabase pre-match snapshot

Only `public.odds_snapshots` rows satisfying `snapshot_time_utc < created_at < commence_time_utc` were aggregated. Result: 3,915 strict pre-match snapshots, 327 distinct events, zero events with future strict quotes, and the latest strict Serie A persisted snapshot remains 2026-10-13 14:48:53.157404Z. No odds values, scores, result fields, settlement fields or other tables were selected. No writes or DDL occurred.

### Provider documentation recheck — no API calls

Official StrikerAPI docs and the current OpenAPI spec were read on 2026-12-30; no account, key, API request, estimate-only call, download or credit spend occurred.

- `get_team_stats` now documents `last=1..20` and `venue=home|away`, at 5 credits/call. It returns per-match averages and includes goals for/against, corners, yellow cards and `red_cards_total`, but no `corners_against`, points or exact match-level identities/timestamps. It cannot replace the frozen 19-feature detail history; the existing 115-match synthetic detail union / 581-credit two-period plan remains unchanged.
- `get_game` still shows `team_stats[].red_cards` in an example, but the formal endpoint response-field list does not enumerate that field. `get_events[].type` is an un-enumerated string. Direct-red versus second-yellow semantics therefore remain unverified for the four card-derived frozen inputs.
- The current OpenAPI for `get_game_revisions` includes `stat_changes[]` with `scope=team|player`, but no team-ID request filter. The endpoint page documents score/status revisions and omits that response block; the timing page says team counting-stat changes are logged. The log began in December 2026 and is not a complete historical version store. Treat it as a correction signal only, not a first-seen source timestamp.
- `get_line_at_time` remains on HOLD: the docs page types `at_time.prices` as a string while OpenAPI types it as an object, and the response also includes a later `closing` block. Only a strictly pre-scheduled `at_time` projection may be retained after the schema is reconciled; never use closing data for point-in-time inference.
- Usage rights allow private storage, research, backtesting and model training on every plan while the account remains open, but prohibit raw dataset/feed and raw/bulk odds redistribution, grant no league rights and publish no per-dataset upstream source list. The docs advertise 500 free credits/month with no card. Rights language does not prove upstream lineage, field completeness or live entitlement.

### PR updates and exact-head state

- #1241 received a documentation-only endpoint-schema refresh at new HEAD `6ab1822c5bc47b703a2bfbfd45ed52a55771cb09`. Its push credit-plan check and dedicated PR credit-plan check passed; six repository PR validations were started, with Research PR Validation still in progress at the last poll. Do not mark the full 7/7 gate complete until that exact check finishes.
- #1320 remains Draft at `53089c7a874fcf09840f4640e744f5c80126d9c9`; its exact semantic witness run reported 49 tests and 5 subtests PASS. It is an offline verifier, not an integrated live capture.
- #1119 remains open and unmerged at `e443383c517fcde8176b9d2bf033c47bf646aa07`; its 8/8 exact-head CI remains the first manual-review priority because it supplies the default-deny root hold.
- #1304, #1308 and #1312 remain stacked on #1119; each exact-head PR and Push CI passed. They are not active on main.

No original V2 feature, candidate weight, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, production `.pkl`, Supabase object, cron or agent setting changed. No target outcome was opened, no model inference was performed, no paid provider request or bet occurred, and no PR was merged.

## 2026-12-30 13:49 UTC — first same-day current-form source/forward execution and raw-response audit

- Re-read default `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`; it is unchanged. The main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This entry is committed only to this existing documentation PR branch; no main update or merge.
- New scheduled main run [Current-Form Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), 2026-12-30 13:12:52–13:13:45 UTC, SUCCESS on main SHA above. Exact run log: **19 tests passed**. Its compact log reported 160 completed prior-day current-season CSV rows, 10 frozen old-season CSVs, 11 source files total; the log did not expose the Supabase metadata-gate count. The separate current read-only Supabase query returned 163 metadata fixture identities, frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 0 paid provider calls, 0 Supabase writes and 0 target-outcome scoring. GitHub artifact #18244211061: 445,431 bytes, digest `sha256:4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`.
- **This run is not accepted as outcome-blind source proof.** Main source-capture script blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still calls full-file `pd.read_csv(BytesIO(raw))` in `validate_current_season_csv` before date filtering, calls `pd.read_csv` again to count all rows, and writes the unfiltered upstream `raw` response into the current-season archive. The feature-input gate had already passed (160 > 30), so this is not evidence that the gate was bypassed; however, the gate only authorizes lagged prior-day features. Same-day/future row tails are still tokenized and raw response bytes are archived. Do not download or inspect this artifact's CSV. The existing [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, implements date-prefix-only parsing and archives only completed prior-day rows while retaining separate source-response and filtered-CSV hashes; exact PR and push workflows both succeeded. [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), HEAD `3406368dee9151cf2cce1bea8605c152029070ec`, restacks exact identity reconciliation on #1308 and also has successful PR/push checks. Both remain Draft/stacked on root hold #1119; neither fix is in main.
- Follow-on [Current-Form Forward-Only Preview #52757411345](https://github.com/MaksimBlud/football-ai/actions/runs/52757411345), 13:13:47–13:14:35 UTC, SUCCESS on the same main SHA. Exact run log: **53 tests passed**. It independently verified source artifact #18244211061 and GitHub digest, reported source age 46 seconds, 160 current-season history rows, 160 feature-input gate count, 3,960 historical+current rows and source status VERIFIED. But it read **0 quotes**, captured **0** current-form V2 shadows, and reported the separate target-outcome evaluation gate closed, with no target evaluation outcomes read/scored, no paid calls and no writes. Forward artifact #18244376244: 446,616 bytes, digest `sha256:4a63ba160dfcb784678510143ffb8eaa6a93ae71b08369084b2674de95a04767`. This is a real source-artifact verification, not a forecast or model-quality result.
- Rechecked scheduled runs on main SHA: Current-Form Source Capture #52757254420 is the only new 2026-12-30 Original-V2-family schedule run. Original Forward remains last observed at #52563304234 (2026-12-29); Free Real-Quote Diagnostic #52546275892 and old Current-Form Forward #52564639821 are also 2026-12-29. No 2026-12-30 scheduled Original Forward run is present in the current schedule-event listing. Do not label this alone a proven scheduler failure.
- Fresh read-only Supabase aggregate queried only `public.odds_snapshots` timestamp/league/event metadata. Total 3,966; strict pre-match 3,915 across 327 events under `snapshot_time_utc < created_at < commence_time_utc`. Serie A: 625 total, 620 strict, 63 events; latest strict snapshot `2026-10-13T14:48:53.04262Z`. No new pre-match quote evidence. No score, result, settlement or target-outcome tables/columns were queried.
- Fresh official StrikerAPI docs checked 2026-12-30: `list_games` costs 2 credits; `get_game` costs 5 credits per held match, accepts up to 10 game IDs per request, and the free plan covers the latest two seasons; the docs advertise 500 free credits/month. `get_game` example includes `team_stats[].red_cards`, but its formal response-field list documents `yellow_cards` and omits `red_cards`; `get_team_stats.red_cards_total` is a league+cup season average, not a per-match replacement. Existing [PR #1310](https://github.com/MaksimBlud/football-ai/pull/1310) correctly keeps HY/AY/HR/AR card semantics unverified and all four original card features ineligible. No StrikerAPI request or credit spend occurred. The official usage-rights page says storage, derived values, research and training one's own models are allowed on every plan, but raw/bulk dataset/feed redistribution is not; the provider grants no league rights and data is best-effort. The official timing page requires `minutes_before_scheduled_start > 0` for a strict pre-kickoff cut; `is_pregame` alone may include captures after scheduled start. The at-time quote endpoint costs 5 credits and returns both `at_time` and later `closing`/change fields; only the validated `at_time` projection may be retained. No endpoint was called.
- The previous exact-head #1225 commit `58b5d047d2be06d128a05a1f5dc917fbd89380ea` completed all **7/7** PR validation workflows (runs #52755335333, #52755335335, #52755335339, #52755335370, #52755335375, #52755335393, #52755335397). This new documentation commit will require its own exact-head CI. HUMAN-MERGE remains mandatory; no PR was merged.
- Frozen original V2 remains unchanged: candidate SHA above, exact 19-feature order and original weights/scaler/imputer unchanged, `active_lambda=0`, `shadow_lambda=1` research-only, 3,799 training rows through 2026-06-30, prospective evaluation gate **0/30**, Brier/LogLoss unavailable. No inference, refit, threshold tuning, bet, promotion, paid The Odds API call, provider credit spend, Supabase write/DDL, production `.pkl` change, schedule change, main mutation or protected target-outcome evaluation occurred.

---

## 2026-12-30 13:01 UTC — exact-head witness hardening and current runtime audit

- Re-read default `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` is still blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; all edits below remain on this existing documentation PR branch. No main update or merge.
- Updated existing Draft [PR #1320](https://github.com/MaksimBlud/football-ai/pull/1320), exact HEAD `1da37276f5783caa6be9d289711639716b28fe90`, to close two further witness-chain integrity gaps found by code inspection: (1) schedule/source/quote witnesses must have pairwise-distinct GitHub comment IDs; (2) the normalized quote snapshot projection must contain exactly `target_fixture` and `captured_at_utc`, rejecting extra market or outcome fields. The prior test explicitly passed `result` alongside odds fields; that permissive case is now rejected. Exact PR CI [#52755096015](https://github.com/MaksimBlud/football-ai/actions/runs/52755096015) completed SUCCESS and logged 36 tests plus 5 subtests passed, exact PR checkout, and no production `.pkl` changes. This is still an offline verifier over already owner-authenticated witnesses, not a live schedule/source/quote runtime integration; PR #1320 remains Draft, based on #1307.
- Rechecked exact current-head CI for the source-first/root-hold chain: #1304 `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, #1305 `0aca02a39b4cffcc039f1c9de833d7f286e62149`, #1306 `9c39fc8c4ea503dcbe4331f3ff73ff1ceb57534d`, #1308 `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, and #1312 `3406368dee9151cf2cce1bea8605c152029070ec` each have one successful exact-head PR run and one successful exact-head push run. These remain Draft/stacked; the parent root hold #1119 remains unmerged. #1304 fixes direct-entrypoint source preflight before saved-quote read; #1305 hardens artifact-catalog completeness; #1306 bounds ZIP transport/expansion and requires the repository itself to be private; #1308 prevents decoding or archiving same-day/future current-form CSV tails; #1312 adds exact fixture-identity-set reconciliation.
- Important storage blocker: repository `MaksimBlud/football-ai` is currently public. PR #1306 intentionally refuses raw source ZIP download until the repository/private source store is private and verified. Do not bypass this with public raw artifacts or relax the check. A separately authorized private source store is still missing; no repository visibility or Supabase Storage setting was changed.
- Fresh main Original Forward code inspection: `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` in `main()`; its workflow blob is `48ce3b0d8e31c4cf293b94500e9c320047311467`, with the existing `8 8 * * *` schedule and job-wide Supabase secrets. #1304 is the exact-head source-preflight correction, but it is not in main. Main current-form parser blob remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`; it calls full-file `pd.read_csv` before date filtering and archives the raw CSV. #1308/#1312 fix this in the stacked research chain, not in main.
- Actual scheduled-run inventory for the four original-V2 workflows still ends on 2026-12-29: source capture #52536462542, free diagnostic #52546275892, Original Forward #52563304234, Current-Form Forward #52564639821. No 2026-12-30 run for those four workflows was returned by the schedule-event lookup as of 12:56 UTC; this is recorded as no observed run, not as a proven workflow failure. Original Forward log: 71 tests passed, artifact #18156000497, SHA-256 `9db7095f4450352a1ccc7cc653951f9d84345925a66bd2c6548a3248f58b2ce8`, `quotes_seen=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, no paid calls/writes. Current-Form Forward: 53 tests passed, source artifact #18151271549 SHA-256 `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`, 160 current-season prior-day source rows reported, but the main parser's full-file read means this is not accepted as outcome-blind source proof; `quotes_seen=0`, shadow captures 0.
- Fresh read-only Supabase query used only `public.odds_snapshots` timestamp/league/event metadata. Total 3,966; strict pre-match 3,915 across 327 events under `snapshot_time_utc < created_at < commence_time_utc`; zero future strict rows. Serie A: 625 total, 620 strict, 63 events; latest strict snapshot `2026-10-13T14:48:53.04262Z`. No odds values, scores, results, settlement fields or target outcomes were selected. Schema/security metadata also reports five public tables with RLS disabled: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, `public.epl_ai_market_pair_ledger`. No DDL or policy change was made.
- Existing direct-main PR checks reverified: #1119 exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07` has 8/8 PR validations plus a successful push validation; #1294 exact HEAD `3529d645d066575e141bd3695301b8894405c7f0` has 7/7 PR validations. Existing documentation PR #1225 previous HEAD `bd66c0de5c14d8103a44c96383270b6990c355e3` had 7/7 PR validations; this new documentation commit needs its own exact-head CI. HUMAN-MERGE remains mandatory; no PR was merged.
- Frozen original V2 remains unchanged: candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 3,799 training rows through 2026-06-30, original weights/scaler/imputer unchanged, `active_lambda=0`, `shadow_lambda=1`, historical stability gate false, prospective evaluation 0/30, Brier/LogLoss unavailable. No provider request, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, inference, training/refit, production `.pkl` change, schedule change, main mutation, bet or promotion occurred.

---

## 2026-12-30 09:00 UTC — artifact-byte verification, latest runtime and witness hardening

- Re-read fresh default `main`: commit `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This update is only on this existing documentation PR branch; no main update or merge.
- Downloaded and inspected only the ZIP container and manifest of source artifact #18151271549 from Source Capture run #52536462542. Did not read any CSV rows or match scores/results. The exact ZIP SHA-256 recomputed from downloaded bytes is `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`, matching the value previously recorded in the Original Forward verification log. Manifest SHA-256 is `b1a3c54e2eb7bad84b7f55b2e2ee06f1d14fa24e5064bc09f6fe5395528e787c`.
- Manifest records 11 source files: ten historical Serie A seasons with 380 rows each (3,800 historical rows), plus 160 current-season 2026/27 prior-day rows; zero incomplete/same-day rows; source-observed time `2026-12-29T14:01:52.181663+00:00`; current-season raw CSV SHA `87c891ce0421128c0a4d456c317d9c4050f04f6a742c3e95a065311b2f5518d0`; candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; feature count 19. The manifest's 160-event source-input gate is not the prospective evaluation gate; the latter remains 0/30. No protected target-outcome fields were read.
- Re-read the free real-quote diagnostic run #52546275892: 53 tests PASS; `quoted_fixtures=0`; `quotes_with_source_observed_after_quote=0`; `paid_provider_requests=0`; `supabase_writes=0`; mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`. Original Forward #52563304234 had 71 tests PASS, verified the source artifact and logged 0 quotes/0 forecasts. Current-Form Forward #52564639821 had 53 tests PASS and 0 current-form shadow captures. No new 2026-12-30 scheduled run for the four original-V2 workflows was visible as of 09:00 UTC; last observed runs remain those dated 2026-12-29. Workflows report active; this is not labelled a workflow failure.
- Fresh read-only Supabase pre-match aggregate: 3,966 odds snapshots; 3,915 strict rows across 327 events under `snapshot_time_utc < created_at < commence_time_utc`; zero future strict rows/events. Metadata-only exact counts: `public.matches=3,973`, `public.match_statistics=0`, `public.match_stats=0`, `public.league_finished_results=1,090`. No odds, scores, results or target outcomes were selected.
- Full non-system-schema Security Advisor recheck still reports five public tables with RLS disabled: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, `public.epl_ai_market_pair_ledger`. Four additional public tables have RLS enabled but no policies (INFO). No DDL/policy change was made. Remediation SQL must be reviewed with policies before execution; enabling RLS alone can block application access.
- New official StrikerAPI docs reviewed on 2026-12-30: `list_games` now documents team/date filters, 2 credits/call, latest two seasons on the free plan; `get_game` supports up to 10 game IDs per call but still charges 5 credits per match; `get_line_at_time` costs 5 credits and documents `at_time.prices` as a string. `get_game` example contains `team_stats[].red_cards`, but its formal response-field list still documents `yellow_cards` without `red_cards`; `get_team_stats` exposes season averages including red_cards_total across league and cup matches. Therefore original HR/AR compatibility remains unverified and season averages are not substitutes. No StrikerAPI request or credit spend occurred. Sources: [list_games](https://strikerapi.com/docs/list-games), [get_game](https://strikerapi.com/docs/get-game), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), [get_team_stats](https://strikerapi.com/docs/get-team-stats), [usage rights](https://strikerapi.com/docs/usage-rights).
- Updated [PR #1316](https://github.com/MaksimBlud/football-ai/pull/1316) with a fail-closed non-empty byte guard for schedule request/response and source/quote archives. Final exact HEAD `ac404c8e04b774cee2d4838fefb48f7a2f41d346`; the Research PR workflow #52716584813 completed SUCCESS and logged 26 tests PASS. All six applicable PR validation workflows on this exact HEAD completed SUCCESS (runs #52716584769, #52716584793, #52716584723, #52716584898, #52716584709, #52716584813). The first attempt at the preceding SHA `c5b8fb81...` caught only four assertion-message mismatches; error wording was corrected and the final exact-head CI is green. #1316 remains Draft/HUMAN-MERGE and is an offline verifier only, not runtime integration. Temporary child #1317 was closed unmerged after its guard was moved into #1316; no main change.
- The schedule-first runtime incompatibility remains: #1297's planner requires schedule discovery → source capture → quote capture, but #1302/#1313 list_games capture and the older schedule-witness builder still require source bundle/witness before schedule discovery. No provider call or credit spend is authorized; the runtime refactor remains HOLD pending upstream-rights evidence.
- Frozen V2 invariants remain unchanged: 19 features; original candidate SHA above; 3,799 training observations through 2026-06-30; original weights/scaler/imputer unchanged; `active_lambda=0`, `shadow_lambda=1` research-only; historical stability gate FAILED; prospective evaluation 0/30; Brier/LogLoss unavailable. No inference, refit, promotion, bet, paid The Odds API call, provider request, Supabase write/DDL, target-outcome read, production `.pkl` change, schedule change or main mutation occurred.


## 2026-12-30 08:14 UTC — planner chronology correction

- Follow-up to the schedule/source-order audit above: the #1297 PR description already stated `scheduled-fixture discovery → historical source capture → target quote capture`, but its actual validator still enforced source-before-schedule. Corrected the code and tests on exact HEAD `c2637a29cdda549a0bd83d00276dbb7fae1025c7`.
- The planner now requires strict order `schedule request start ≤ schedule response receipt < schedule server witness < source capture start ≤ latest source capture ≤ source capture completion < source server witness < quote_as_of ≤ quote request start ≤ quote request completion < kickoff`. The 24-hour source freshness rule remains unchanged. UTC month-boundary accounting now allocates schedule-discovery credits to the schedule month and source/quote credits to their actual request months.
- Added explicit flags `schedule_before_source_order_planned=true`, `schedule_before_source_runtime_verified=false`, and `runtime_capture_order_compatible=false`. This is deliberate: the current #1302/#1313 list_games runtime still requires a source bundle/witness before its request, and the schedule-witness builder still requires a source witness. The planner is now internally correct but not executable until that separate runtime path is refactored. PR #1297 remains Draft.
- Exact push workflow [#52709507563](https://github.com/MaksimBlud/football-ai/actions/runs/52709507563) completed SUCCESS on `c2637a29cdda549a0bd83d00276dbb7fae1025c7`; its offline test suite reported `82 passed`. No API call, credit spend, quote capture, target-outcome read, inference, or production mutation occurred.
- The prior #1225 documentation commit `e3d97b510d495cc3d98d5169e1745a24af23aa1d` completed all 7 PR validation workflows successfully (runs #52708706150, #52708706344, #52708706180, #52708706177, #52708706064, #52708706081, #52708706140). This new documentation commit will require its own exact-head CI.

## 2026-12-30 07:53 UTC — schedule/source ordering conflict and refreshed get_odds contract

- Re-read default `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This entry is confined to the existing documentation PR #1225 branch; no main update or merge.
- Fresh public StrikerAPI docs review at 2026-12-30 07:53 UTC: `get_odds` page reported an update about 20 minutes before the check; `list_games` about 52 minutes before. `get_odds` documents 5 credits for one game and 10 credits per UTC day for date/date-range batches, up to 7 days and 40 matches per page with `next_offset`; the free plan covers only the latest two seasons. The endpoint response also contains `status`, score and result fields for completed fixtures. The existing offline parser PR #1291 correctly restricts target fixtures to `status=scheduled`, never reads score/result/outcome fields, requires a complete one-page date batch (`next_offset=null`, exact `game_count`), and keeps `market_anchor_available=false` / `source_compatibility_status=UNVERIFIED`. Exact parser HEAD `31aba68f157c1bc7b6f3ae222c49b860412c87b8`; dedicated parser run #52191763902 and all 7 PR validation workflows completed SUCCESS. No provider request or credit spend occurred.
- `list_games` remains a 2-credit endpoint and its completed-fixture responses can contain score/result data; scheduled-only projection must remain outcome-blind. Existing manual capture #1302 and rights-gate child #1313 have successful exact-head workflows, but no live capture was run. Provider terms remain effective 2026-10-17 / last updated 2026-12-07: conditional top-up to a total balance of 500 after the signup anniversary (verified email, no active/past-due paid subscription, only if total balance is below 500); the exact account balance/reset boundary is unknown. No calendar-month credit reset is assumed.
- **New integration conflict found:** Draft #1297's rolling cohort planner defines the required execution order as `scheduled fixture discovery → historical source capture → target quote capture`, because provider `game_id` and team IDs are needed before source receipts can be bound. However the current #1302/#1313 `serie_a_v2_strikerapi_list_games_capture.py` still requires `source_bundle_path`, `source_game_id` and an owner-authored source witness before the `POST /v1/list_games`; it checks `source_witness_time < request_started` and source capture before the list_games request. The companion `serie_a_v2_strikerapi_schedule_witness.py` `build_schedule_witness_payload` also requires a verified source witness and binds that witness before publishing the schedule witness. PR #1307 narrows the request to team/date but retains this source-first precondition. Thus the planner's schedule-first order is not executable through the current capture client; it is not enough that the offline planner passes.
- Required next safe engineering step: introduce a manual-only, outcome-blind schedule-discovery receipt/witness that obtains the scheduled provider fixture identity first; then capture and SHA-bind historical `get_game` source data; then capture the pre-kickoff quote. The chronology must be `schedule witness < source capture/witness < quote capture/witness < kickoff`. Preserve source-before-quote, exact raw request/response SHA, private owner-only storage, the rights gate and `evaluation_eligible=false`. Do not send a provider request or spend credits while the project-specific upstream-rights decision remains HOLD. No duplicate PR was opened in this run.
- Exact source references reviewed: #1297 HEAD `f781c77567682143079b86ae69059fbd846b435d`; #1302 HEAD `5e0ef0e86d1d2e649387bf93c5d717ca6c8ec08e`; #1313 HEAD `36baead62cf0e60b7e7fca24c5f22460764a84e3`; #1307 HEAD `145f238f26596ebb24fe341b5cffd4484fb40d6b`. The #1297 push workflow #52213858643 passed; #1302 exact PR workflow #52261623568 passed; #1313 exact PR workflows #52536314595 and #52536314619 passed. These are offline checks only, not evidence of a live provider response.
- Current main V2 scheduled run inventory has no new 2026-12-30 run after the expected 05:50 UTC source-capture time. Latest visible source capture remains #52536462542; Original Forward #52563304234; Current-Form Forward #52564639821. No new quote or shadow forecast was produced. Do not label the missing scheduled run as a workflow failure.
- Read-only Supabase pre-match aggregate remains 3,966 `odds_snapshots` rows, 3,915 strict rows across 327 events under `snapshot_time_utc < created_at < commence_time_utc`, and zero future strict rows/events. No odds, scores, results or target outcomes were selected.
- Frozen V2 state unchanged: candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features; 3,799 training rows through 2026-06-30; original weights/imputer/scaler unchanged; `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED; prospective gate 0/30; Brier/LogLoss not available. No provider request, key use, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, inference, training/refit, production `.pkl` change, schedule change, main mutation or merge.

## 2026-12-30 07:00 UTC — exact-head candidate/market tests and Supabase provenance gap

- Consolidated original candidate integrity and market-anchor fallback regression coverage in direct-main [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294). Final exact HEAD: `3529d645d066575e141bd3695301b8894405c7f0`; base main `84c9f61e0750e73d052a600b201c04a912edb5ae`. The V2 workflow now checks out `github.event.pull_request.head.sha`, verifies `git rev-parse HEAD` against it, and pins the checkout/setup-python action SHAs. Exact-head run [#52698987995](https://github.com/MaksimBlud/football-ai/actions/runs/52698987995) logged the exact HEAD and **16 tests PASS**; the production `.pkl` diff guard passed. All 7/7 PR workflows on this final HEAD completed SUCCESS. #1294 now covers the unique persisted-candidate assertions from #1214 and market-source fallback assertions from #1295. Do not merge #1214 or #1295 separately if #1294 is accepted; both remain open/overlapping pending human disposition.
- New read-only Supabase provenance audit (no score/result/odds values selected):
  - `public.league_finished_results` has 163 Serie A 2026/27 rows: 152 with `source=NULL`, 11 tagged `the-odds-api`; `source_updated_at_utc` is NULL for all 163. Only `persisted_at_utc` is populated (2026-09-08 through 2026-12-22). The table has goals/result fields in its schema but none were selected. It cannot prove source-before-quote or raw-source SHA and contains no corners/card inputs.
  - `public.odds_snapshots` schema has event/team IDs, snapshot/created/kickoff timestamps, bookmaker count and aggregated H/D/A odds/probabilities, but no bookmaker identities, source-response identifier or raw-response SHA. Its strict timestamp predicate remains necessary but is insufficient to reconstruct the original Bet365 → Pinnacle → Average market-source fallback or prove source-byte integrity. Strict aggregate remains 3,966 rows total, 3,915 strict pre-match rows across 327 events, zero future strict pre-match rows/events.
  - `public.matches` contains 3,970 rows, all EPL seasons 2016/17–2026/27; `public.match_statistics` and `public.match_stats` each contain 0 rows. The Supabase match-statistics tables therefore cannot provide Serie A's 19-feature history.
  - The earlier metadata-only Serie A fixture count (163 unique match identities) is not a feature archive. No 2026/27 target score/result fields were queried or opened.
- Security Advisor still reports five ERROR-level `rls_disabled_in_public` findings: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. Four other public tables have RLS enabled but no policies (INFO). No DDL/policy change was made; this is a separate owner security issue, not permission to modify Supabase.
- The previous #1225 HEAD `0c27c7ae4913baf4301b0379d5c29f399529f4c4` passed 7/7 PR workflows. This note creates a new docs HEAD and requires a fresh exact-head CI result.
- No main mutation, PR merge, provider request, key use, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, inference, training/refit, production artifact change, original feature/weight/lambda change or schedule change occurred.

## 2026-12-30 06:58 UTC — frozen-candidate regression consolidation and Supabase source inventory

- Rechecked direct-main candidate-integrity PRs #1214 and #1294. They overlapped in the same V2 test file. Updated existing non-Draft PR #1294 on its own branch to consolidate the unique #1214 assertions into one persisted-candidate regression: exact candidate SHA and training fingerprint, 3,799 rows and 2026-06-30 cutoff, ordered 19 features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, failed stability gate, research-only/no-auto-promotion state, and explicit absence of 2026/27 target-outcome fields. No candidate/model artifact or production `.pkl` changed.
- New #1294 exact HEAD: `9981cf6a61445fb90be002d430e80d7323e113f1`, directly based on main `84c9f61e0750e73d052a600b201c04a912edb5ae`. All 7/7 PR workflows completed SUCCESS; dedicated [Market Anchor 1X2 V2 Shadow Validation #52698667090](https://github.com/MaksimBlud/football-ai/actions/runs/52698667090) compiled the frozen V2 module, ran **11 tests PASS**, and passed the production-pickle diff guard. No push event was returned for this API-created commit; the exact PR workflow set is the confirmed evidence. #1214 remains open and overlapping; do not merge #1214 separately if #1294 is accepted.
- Fresh read-only Supabase schema/count inventory: `public.matches` contains 3,970 rows, but its season/league metadata shows only EPL seasons 2016/17 through 2026/27. `public.match_statistics` contains **0 rows** and `public.match_stats` contains **0 rows**. No Serie A match-statistics source is available from these tables. The inventory query selected only table names, league/season, match dates and row counts; it did not select scores, results, odds or any 2026/27 target outcomes. The 163 Serie A 2026/27 completed-fixture metadata identities in `league_finished_results` remain metadata-only and do not supply the missing corners/cards/goal feature history.
- The existing `public.odds_snapshots` read-only audit remains 3,966 total rows, 3,915 strict pre-match rows across 327 events, and zero future strict pre-match rows/events. No odds or result values were selected.
- Main remains unchanged at `84c9f61e0750e73d052a600b201c04a912edb5ae`; #1119 remains the direct-main root default-deny PR and HUMAN-MERGE only. No PR was merged.
- This note is on the existing documentation PR #1225 branch only. Its immediately prior HEAD `55778b5eac6a654a22de6f1aa1ffecb1bb13a6ce` had 7/7 exact-head PR workflows SUCCESS; this new documentation commit needs a new exact-head CI run before any handoff.
- No provider request, key use, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, inference, training/refit, production artifact change, original feature/weight/lambda change, schedule change, main mutation or merge occurred.

## 2026-12-30 06:51 UTC — refreshed provider schema and exact pre-match gate

- Re-read current main at `84c9f61e0750e73d052a600b201c04a912edb5ae`; main continuity blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This update is confined to this existing documentation PR branch.
- Rechecked the latest original-V2 workflow runs on main: source capture `#52536462542`, original forward `#52563304234`, current-form forward `#52564639821`. Their jobs are successful, but there is still no newer original-V2 scheduled run visible. These runs are safety/test executions, not new forecasts; the forward jobs had zero saved quotes and zero shadow predictions. The 05:50 UTC source-capture workflow has not produced a newer visible run; no schedule was changed and this is not labelled a workflow failure.
- Fresh read-only Supabase metadata-only feature-input query returned **163 unique Serie A 2026/27 completed fixture identities**, from 2026-08-22 through 2026-12-20, selecting only `match_date, home_team, away_team`. This is lagged feature history only; no scores, results or target outcomes were selected. The separate prospective evaluation gate remains **0/30**. The odds snapshot audit remains 3,966 total rows, 3,915 strict pre-match rows across 327 events, and zero future strict pre-match rows/events; strict predicate is `snapshot_time_utc < created_at < commence_time_utc`.
- Fresh official StrikerAPI docs/OpenAPI review (pages reported updated about 27 minutes before this check) confirms:
  - The rendered `get_line_at_time` example and response-field table still show `books[].at_time.prices` as a string, while the linked OpenAPI response schema declares an object of numeric/null values; the OpenAPI example itself serializes a string. No live wire response was obtained. Keep the quote-contract and live-response flags false and the rights gate closed.
  - The current OpenAPI `at_time` schema includes `captured_at`, `minutes_before_time`, optional `is_pregame`, optional `minutes_before_start`, `line` and `prices`. `minutes_before_time` is relative to the requested `at` time, not to scheduled kickoff. The #1313 parser correctly derives `minutes_before_scheduled_start` from the independently witnessed `scheduled_start - captured_at`, requires `captured_at < scheduled_start`, `captured_at <= requested_time < scheduled_start`, and source-archive capture before each quote capture. Its offline tests cover the OpenAPI object form, optional timing fields, strict kickoff boundary and source-before-quote order. This does not resolve the live schema mismatch or grant capture permission.
  - `get_game` formally lists team-level `yellow_cards` but not `red_cards` (which appears only in its example); `get_events` keeps `events[].type` as an un-enumerated string; `get_game_revisions` documents final score/status changes and optional player-specific stat changes, not team-level card-total revisions. Original `HY/AY/HR/AR` semantics therefore remain unverified.
- Exact-head CI rechecked: #1310 `c072953fd3f918e69ff0b2d0d6ffd243b1844c30` has 7/7 PR workflows SUCCESS and exact push run #52690489968 SUCCESS (26 offline tests, exact checkout SHA and production-artifact guard). #1225's prior HEAD `fbf41efb6398bb87d387ca08157aabd29a1e3777` had 7/7 PR workflows SUCCESS before this documentation update; the new commit requires its own exact-head CI.
- Root hold #1119 remains open/non-Draft/mergeable on main at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, with 8/8 PR checks plus exact push PASS. HUMAN-MERGE only; no merge was performed.
- Supabase Security Advisor still reports RLS disabled on five public tables (`teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`). No DDL or policy changes were made.
- No provider request, API key use, credit spend, The Odds API call, Supabase write/DDL, target-outcome read, inference, training/refit, production `.pkl` change, original feature/weight/lambda change, schedule change, main mutation or merge occurred.

## 2026-12-30 05:56 UTC — StrikerAPI card-field contract correction and exact audit CI

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This entry is on the existing continuity PR branch only; main was not changed.
- Rechecked current official StrikerAPI endpoint docs:
  - [get_game](https://strikerapi.com/docs/get-game) example includes `team_stats[].red_cards`, but its formal response-field list documents `team_stats[].yellow_cards` and omits `red_cards`. The card audit now reads only the documented yellow-card field and no longer requires or reads the example-only red-card field.
  - [get_team_stats](https://strikerapi.com/docs/get-team-stats) exposes `red_cards_total`, but documents the response as per-match averages over final league and cup matches; it is not the exact per-match league-only history required to reconstruct original rolling inputs, and it cannot supply the original points history.
  - [get_game_revisions](https://strikerapi.com/docs/get-game-revisions) records finished-game score/status revisions and optional player-specific stat changes, not team-level card-total revisions. [get_events](https://strikerapi.com/docs/get-events) exposes `events[].type` as a string without a documented enum or second-yellow mapping.
  - Result: the original four `HY/AY/HR/AR` features remain unverified and ineligible. No feature or frozen contract was changed.
- Updated existing Draft [PR #1310](https://github.com/MaksimBlud/football-ai/pull/1310), exact HEAD `c072953fd3f918e69ff0b2d0d6ffd243b1844c30`. The parser no longer reads undocumented `red_cards`; two offline regressions prove the field is not required/read and that a season aggregate `get_team_stats` payload cannot replace match-level `get_game`.
- Exact-head push run [#52690489968](https://github.com/MaksimBlud/football-ai/actions/runs/52690489968) SUCCESS: 26 tests PASS, exact source HEAD verified, no production `.pkl` changes. Dedicated PR audit run [#52690495003](https://github.com/MaksimBlud/football-ai/actions/runs/52690495003) SUCCESS. At the time of this note, six of seven broader PR validation workflows had completed successfully; the remaining Research PR Validation #52690494904 subsequently completed SUCCESS. Exact-head status for PR #1310 is now 7/7 PASS (including the dedicated card audit) plus push run #52690489968 SUCCESS.
- Fresh read-only Supabase `public.odds_snapshots` aggregate remains 3,966 rows, 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`, 327 strict events, zero future strict pre-match rows/events; latest strict snapshot remains `2026-10-13 14:48:53.04262+00`. No price, score or outcome columns were selected.
- No new main V2 scheduled run was visible as of this check: latest source capture #52536462542, original forward #52563304234, current-form forward #52564639821. These runs had zero admissible quotes and zero new prospective V2 forecasts. The 05:50 UTC source-capture schedule had not produced a newer visible run; this is not labelled a workflow failure.
- No StrikerAPI or The Odds API request, key use, credit spend, Supabase write/DDL, target-outcome read, inference, training/refit, production artifact change, original feature/weight/lambda change, main update or merge. HUMAN-MERGE remains required.

## 2026-12-30 04:55 UTC — fresh main, exact V2 runs, revision semantics and live-source hold

- Fresh default-branch SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This open documentation PR is separate: exact HEAD before this note `22153a5d11f283f44043481558935bd0fc3ab7af`, with 7/7 PR validation workflows successful.
- Current main V2 workflow blobs remain:
  - original forward `48ce3b0d8e31c4cf293b94500e9c320047311467`, scheduled 08:08 UTC;
  - current-form source capture `9722416862b42d55ff7181003353c39620f23cf2`, scheduled 05:50 UTC;
  - current-form forward `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35`, scheduled 08:18 UTC.
  Main still has job-wide Supabase secrets and ungated live capture/forward steps. The next source-capture schedule is 05:50 UTC; no schedule was changed in this audit.
- Root hold PR #1119 is still open, non-Draft and mergeable. Exact head `e443383c517fcde8176b9d2bf033c47bf646aa07`, base main above; exact-head Actions: 8/8 PR workflows PASS plus the separate Serie A Frozen V2 Shadow Tests push run PASS. It defaults `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, scopes credentials to guarded steps, gates live access and artifact upload, and preserves existing schedules. HUMAN-MERGE only; no merge was performed.
- Fresh main V2 run logs:
  - Source Capture #52536462542: 19 tests PASS; 160 completed prior-day 2026/27 feature-input rows; 3,960 total history rows (3,800 old-season + 160 current-season); candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 0 paid calls and 0 Supabase writes. Artifact #18151271549 SHA-256 `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`.
  - Original Forward #52563304234: 71 tests PASS, but `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`.
  - Current-Form Forward #52564639821: 53 tests PASS, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored.
  These are successful safety/test executions, not new forecasts or quality evidence.
- Read-only `public.odds_snapshots` aggregate: 3,966 total rows; 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`; 327 distinct events; 0 future strict pre-match rows / 0 future events with such rows; latest strict snapshot `2026-10-13 14:48:53.04262+00`. No price or result fields were selected.
- Current StrikerAPI documentation (checked 2026-12-30):
  - `get_game` costs 5 credits per match (up to 10 IDs per call, still charged per match). Its example contains `team_stats[].red_cards`, but the formal response-field list documents `team_stats[].yellow_cards` and omits `red_cards`; therefore the original HR/AR feature inputs remain unverified.
  - `get_game_revisions` costs 2 credits; its log began in December 2026 and records changes to finished-game score/status, with timing/rights docs also describing post-final team-counting-stat changes. It is a supplementary correction monitor, not a complete historical revision history or a substitute for pre-quote byte capture.
  - `get_line_at_time` costs 5 credits; `at_time.prices` is documented as a string. Strict scheduled-time eligibility requires a known capture timestamp before scheduled kickoff (and `minutes_before_scheduled_start > 0`).
  - Provider terms permit internal storage, derived values, research, backtesting and training own models on the free plan; they prohibit redistributing raw datasets/feeds/odds exports and grant no league rights. Free allowance is 500 credits/month with no rollover. No API request or credit spend occurred.
- PR #1302 is a manual-only, one-page `list_games` capture (2 credits) requiring an already verified private source bundle and owner-authored server-time witness; no retries/pagination, quote, inference, upload or Supabase write. Exact PR and push validation runs both PASS. PR #1303's publisher is dry-run by default; only explicit `publish=True` creates one hash-only GitHub comment; its two PR and two push checks PASS. Neither PR was executed against the provider.
- Exact-head check correction: #1304 head `9df223826177f6f897f8cda03b8eb06c0c5e2f1` on #1119 has branch-scoped exact-head PR run #52395445803 and push run #52395436278; both `Serie A Frozen V2 Shadow Tests` runs completed SUCCESS. The commit-SHA workflow lookup returned no rows, so use the branch-scoped run records rather than interpreting that endpoint result as missing CI. #1308 head `0db9f442267a41d12e29e4ef4dab8283c4e259aa` also has its exact PR and push workflow runs PASS.
- Supabase Security Advisor still reports five critical public tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`. No DDL or policy changes were made.

Binding V2 state unchanged: original candidate SHA above; 19 frozen features/weights; `active_lambda=0`, `shadow_lambda=1`; 0/30 eligible completed prospective events; no Brier/LogLoss claim. No protected target outcomes were read.

## 2026-12-30 03:49 UTC — exact-head feature-manifest bridge and free-credit terms recheck

- Re-read the current main SHA: `84c9f61e0750e73d052a600b201c04a912edb5ae`. No newer original-forward/current-form/source-capture run exists on this main SHA than #52563304234, #52564639821 and #52536462542. The fresh read-only `public.odds_snapshots` aggregate remains 3,966 rows total, 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`, 327 strict events, and zero future events/rows with a strict saved quote. No prices, scores or outcomes were selected.
- New branch review: [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) is Draft and stacked on #1286 (not main), exact HEAD `b5a3eaf954b6b62bac30b5c6763d60ba9c8a5ca5`. Its source/feature bridge uses the original frozen feature builder and returns a 19-field manifest from a verified private source bundle. The history adapter maps prior match goals, corners and derived points; it explicitly never reads provider card totals and sets `HY/AY/HR/AR=None`. The feature manifest keeps exactly four card-derived frozen fields missing, uses only the original frozen imputer path, and explicitly reports `market_anchor_available=false`, `shadow_inference_executed=false`, `evaluation_gate_open=false`, and `eligible_for_frozen_prospective_cohort=false`. This is a code-tested feature-manifest bridge, not an eligible 19-observed-feature calculation or a forecast.
- Exact CI on #1288: dedicated PR runs #52192394123, #52192393998 and #52192393991 all succeeded; exact push runs #52192388679 and #52192388670 succeeded. The exact-head source-bundle job verified checkout SHA, compiled source/quote modules, ran the private-source and integration regressions, and confirmed frozen candidate/production artifact immutability; its log reports 78 tests passed. These checks used offline synthetic bytes/fake sessions/comments; no live provider call, account key, credit spend, quote, inference, Supabase write or target-outcome read occurred.
- Corrected free-credit interpretation from the controlling [StrikerAPI Terms, effective 2026-10-17 and last updated 2026-12-07](https://strikerapi.com/terms): a new account starts with 500 free credits; later monthly top-up is conditional on verified email, no active/past-due paid subscription, and total balance below 500, and happens within about three days after the signup anniversary. It is a top-up to 500, not a guaranteed fresh 500-credit grant each month; credits do not stack or roll over. No account balance or entitlement was inspected. The get_game endpoint still prices each held match at 5 credits even when up to 10 IDs are batched in one request.
- Provider rights and card semantics remain HOLD: the provider says data may be corrected/changed and does not keep a complete per-record revision history; its formal get_game response-field list does not enumerate team_stats[].red_cards even though the example includes it. Second-yellow and exact Football-Data HY/AY/HR/AR parity remain unverified. No card field was promoted or inferred from free text.
- No StrikerAPI/The Odds API request, key use, paid top-up, source download, Supabase write/DDL, target-outcome read, inference/training/refit, production artifact change, feature/weight/lambda change, main update or merge. HUMAN-MERGE remains required.

## 2026-12-30 02:49 UTC — original 19-feature / free StrikerAPI source feasibility recheck

- Re-read the original feature builder on main (blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`) and frozen as-of manifest (blob `06393c494e454149e679b2a0826c194de94ed3f5`). The 19 inputs are the unchanged home-away differences for points (last 5, last 10, venue-specific last 5); goals for/against (last 5, last 10, venue-specific last 5); corners for/against (last 5, last 10, venue-specific last 5); and yellow/red cards (last 5, last 10). The history deque is capped at 30 prior matches per team. No feature or window was changed.
- Current official [StrikerAPI get_game docs](https://strikerapi.com/docs/get-game) say one match costs 5 credits, `game_ids` batches up to 10 matches but each returned match still costs 5 credits, the Free plan covers the latest two seasons, and 500 monthly credits buy at most 100 match details. The current [get_season_file docs](https://strikerapi.com/docs/get-season-file) say whole-season files are for paid plans only.
- The get_game example exposes `game.result`, home/away scores, and team stats including corners, yellow cards and an example `red_cards` field. The formal response-field list currently enumerates team stats only through `yellow_cards`; it does not enumerate `red_cards`. Red-card field semantics and second-yellow treatment therefore remain unverified. A live response was not requested.
- [get_team_stats](https://strikerapi.com/docs/get-team-stats) now documents `last` and `venue` filters, but its response has no points/win-draw-loss field and its method description says the averages cover league and cup stages alike. It is not a drop-in exact league-only source for the frozen 19-feature history.
- A rough full-club 30-match window is about 300 unique match records (20 clubs × 30 team-match appearances ÷ 2); at 5 credits each this is about 1,500 credits, or three nominal 500-credit monthly allowances. This is a planning estimate, not an account-balance check or an exact fixture count. No credits were spent.
- Market-anchor compatibility remains separate and unresolved: get_game's sample opening prices have no capture timestamp; [get_line_at_time](https://strikerapi.com/docs/get-line-at-time) has a timestamped at-time price but its docs show `at_time.prices` as a string while the current OpenAPI contract recorded in #1313 declares an object. The #1291 parser uses closing values and must not be substituted for the original opening-market input. Keep `market_anchor_available=false` and source compatibility UNVERIFIED.
- No StrikerAPI/The Odds API request, key use or credit spend; no Supabase write/DDL; no target-outcome read; no inference/training/refit; no production artifact, candidate, weight, feature, lambda or schedule change; no main update or merge. HUMAN-MERGE remains required.

## 2026-12-29 23:54 UTC — fresh-main, runtime, PR and pre-match quote recheck

- Re-read current `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` is still the 279,733-character historical file (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`); its newest operational headings remain 2026-10-10. This compact document branch is still separate from main.
- Reconfirmed PRs #657, #659 and #660 are closed/merged (merge commits `75c8f08d...`, `d196967b...`, `67002282...`). No duplicate work was opened for them.
- Latest actual main V2 runs remain:
  - Source capture [#52536462542](https://github.com/MaksimBlud/football-ai/actions/runs/52536462542): 19 tests passed; the metadata-only feature-input gate counted 160 completed primary fixtures and the run archived 10 historical files plus the current-season file. Candidate SHA remained `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; no paid calls or Supabase writes; no target scoring. These completed rows are lagged feature history, not 160 prospective forecasts.
  - Original Forward [#52563304234](https://github.com/MaksimBlud/football-ai/actions/runs/52563304234): 71 tests passed; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, paid calls 0, Supabase writes 0. Source artifact #18156000497 SHA-256 `9db7095f4450352a1ccc7cc653951f9d84345925a66bd2c6548a3248f58b2ce8`.
  - Current-Form Forward [#52564639821](https://github.com/MaksimBlud/football-ai/actions/runs/52564639821): 53 tests passed; 160 lagged current-season feature-input rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0 and production/Supabase writes 0. Source artifact #18151271549 SHA-256 `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`; forward output artifact #18163452566 SHA-256 `91e9c42536f50a3bfc83e193975c2485f259f446b330dba621af87375beb88dd`.
- The source-capture log shows the current-season feature-input gate passed at 160 completed primary events. This does not open the separate target-outcome evaluation gate, which remains 0/30. The current main parser still materializes the full CSV before date filtering and archives the unfiltered response; its self-reported no-outcome flag is not sufficient proof of byte-level outcome blindness. Draft #1308 contains the byte-prefix fix and remains stacked on #1119.
- Read-only Supabase quote audit used only league, event ID and timestamps with strict predicate `snapshot_time_utc < created_at < commence_time_utc`: 3,915 strict rows across 327 events; zero future events with a strict saved quote. Serie A's latest strict snapshot remains 2026-10-13 14:48:53 UTC. No odds, scores or outcomes were selected.
- Fresh PR exact-head audit:
  - [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): direct-main root default-deny hold, open/non-Draft/mergeable, exact head `e443383c517fcde8176b9d2bf033c47bf646aa07`; 8/8 PR workflows plus exact push workflow PASS. Its diff preserves existing schedules while moving secrets into gated steps and preventing raw-source uploads when the live-access flag is false. HUMAN-MERGE only.
  - [#1290](https://github.com/MaksimBlud/football-ai/pull/1290): direct-main, non-Draft/mergeable, exact head `ab5b1e78b8c38cb94caf40bb38efd5898beb405d`; 6/6 PR workflows PASS. The historical-source audit found no same-day leakage in the exact 3,800-row source set; the new test only reproduces an order-dependent hazard with synthetic invalid duplicate-team/same-day fixtures.
  - [#1214](https://github.com/MaksimBlud/football-ai/pull/1214): direct-main, non-Draft/mergeable, exact head `bdb7ee0739cbce5e5ba7ad37395b59e0da6fd4dd`; 7/7 PR workflows PASS. It validates the persisted candidate SHA, training fingerprint, 19-feature order, 20×2 weights, original lambdas, research-only status and absence of target-outcome fields. #1294 overlaps this candidate-integrity test; do not merge both without deduplication.
  - [#1225](https://github.com/MaksimBlud/football-ai/pull/1225): documentation-only, exact head before this update `a798786df3c476d57f52be43aebbafd0068d177d`; its prior exact-head PR validation passed 7/7.
  - [#1234](https://github.com/MaksimBlud/football-ai/pull/1234): direct-main Python 3.12 dependency lock, Draft, exact PR and push checks PASS. #1235 and #1236 also pass exact PR/push checks but are stacked. The lock is a version lock (not wheel-hash lock) based on a successful later runtime; it does not prove the original candidate's training environment.
  - #1304, #1305 and #1306 each passed exact PR and push checks; all remain Draft and form a dependency chain on #1119 for source-before-quote, complete artifact catalog and bounded ZIP transport. #1308 passed exact PR and push checks (135 tests) and also depends on #1119.
  - #1313 passed its two dedicated PR checks and exact push check; #1314 passed its PR and push checks. They are stacked on #1302, not main. The expected StrikerAPI rights manifest blob `e501d4169d171a5054206998f2c7d3cbab36e43e` is absent from both main and the #1313 branch. On the separate #1149 audit branch it still records `source_capture_allowed=false`, `frozen_inference_allowed=false`, `project_model_training_allowed=false`, and `project_specific_upstream_rights_clearance=false`; the runtime gate must deny all provider POSTs.
  - #1248 passed 7/7 PR workflows but remains Draft. Its optional card-ignore path discards unverified card values and uses the original frozen imputer medians; it explicitly leaves prospective-cohort and product eligibility false.
- Current public source-rights recheck: Football-Data's official policy says free files are for private personal/academic research, not commercial or AI data-training projects using automated bots/scrapers ([policy](https://football-data.co.uk/contact.php)). StrikerAPI's current terms allow storage/research/training on the free plan, but do not disclose the upstream source list or grant league rights; the provider also says it has no ordinary per-record revision history. Strict quote use requires non-null `captured_at < scheduled_start`; `get_line_at_time` costs 5 credits ([endpoint](https://strikerapi.com/docs/get-line-at-time), [usage rights](https://strikerapi.com/docs/usage-rights), [timing](https://strikerapi.com/docs/timing-and-rights)). No provider call or credit spend occurred.
- No main mutation, PR merge, Supabase write/DDL, paid request, production artifact change, model inference, candidate/weight/feature/lambda change, protected target-outcome read, bet or promotion occurred. Original V2 remains 19 features, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, and evaluation gate 0/30.


## 2026-12-29 19:53 UTC — main current-form source archive still exposes raw future-row tails; byte-level fix verified on PR head

- Re-read main source capture file `serie_a_v2_current_form_source_capture.py`, blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. Its `validate_current_season_csv` calls `pandas.read_csv(BytesIO(raw))` before date filtering, and `capture_source_archive` then writes the unchanged full response with `current_path.write_bytes(raw)`; it also parses the full response again for the total-row count. Thus the main code path materializes same-day/future row fields before filtering and places the unfiltered current-season CSV in the GitHub Actions artifact. This is a code-path finding; this audit did not download or inspect the artifact's protected row contents.
- The successful main Current-Form Forward run `#52564639821` still reports `target_outcomes_read=false`, but that self-reported flag cannot override the source-code behavior above. Do not treat it as proof of outcome blindness and do not use that artifact as a clean prospective source.
- Draft [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, changes the current-season parser to read the header/date prefix first, never pass same-day/future row tails to the CSV parser, and archive only the serialized completed-prior-day rows. Its source-capture module blob is `71f1f0f612e76372c712f382dbfa39fc45abf813`. Exact-head run [#52453545349](https://github.com/MaksimBlud/football-ai/actions/runs/52453545349) completed successfully: **135 tests passed**, exact checkout SHA verified, and no production `.pkl` changes detected.
- #1308 is still Draft and stacked on #1119. Safe integration order remains manual #1119 first, then #1308, then dependent #1312; do not merge automatically. Until that happens, the main current-form source archive path remains blocked for trustworthy prospective use.
- No current-season artifact was downloaded, no protected outcomes were opened by this audit, and no source/provider request, paid credit, Supabase write/DDL, model inference, weight change or production change was performed.

## 2026-12-29 18:51 UTC — StrikerAPI at-time quote contract and data-revision caveat rechecked

- Rechecked the current official [get_line_at_time contract](https://strikerapi.com/docs/get-line-at-time), [data timing and rights](https://strikerapi.com/docs/timing-and-rights), and [usage rights](https://strikerapi.com/docs/usage-rights) on 2026-12-29. `get_line_at_time` costs 5 credits and returns distinct `at_time` and `closing` sections. Original V2 may consume only a validated `at_time` capture; closing fields and all close-derived deltas remain excluded from the prediction input.
- Strict scheduled-kickoff eligibility requires non-null `captured_at` and `captured_at < scheduled_start` (equivalently `minutes_before_scheduled_start > 0`). Provider `is_pregame=true` alone is insufficient because it can remain true for a capture after scheduled kickoff when a bookmaker's own start is later. Unknown capture/start timestamps must fail closed. Existing at-time tests already cover post-schedule rejection, null/invalid timestamps, and closing-field exclusion.
- The provider states it has no revision history and that data can be wrong, late, incomplete, duplicated, or changed after serving. A SHA proves integrity of the bytes actually captured, not historical correctness or upstream immutability. Keep raw request/response bytes and local receipt times private, preserve their exact hashes, and do not substitute later corrected values for a point-in-time source.
- PR #1313 adds a SHA-pinned rights gate to the manual StrikerAPI clients and passed its two dedicated exact-head checks. Its expected manifest `research/source_rights/strikerapi_v2_candidate.json` is absent from both main and the PR #1313 head, so the new branch's provider entry points fail closed until a reviewed manifest is added. This gate is not yet present on main; no provider call was made in this run. PR #1313 is stacked on open PR #1302 and is not merged.
- No StrikerAPI request was made and no credits were spent. No odds, scores, target outcomes, Supabase writes, DDL, inference, or production changes occurred.



## 2026-12-29 17:51 UTC — exact runtime and database re-verification

This is an incremental evidence update on the documentation branch, not a main-branch change.

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; repository visibility is still public. The main continuity file is still the older 279,733-character append-only file; this compact snapshot remains in open PR #1225.
- Re-read main workflow `.github/workflows/serie-a-v2-forward-preview.yml`, blob SHA-1 `48ce3b0d8e31c4cf293b94500e9c320047311467`. It still has the daily `8 8 * * *` schedule and job-wide masked `SUPABASE_URL` / `SUPABASE_KEY` environment entries. The latest Original Forward job log confirms those secrets are injected into the job environment (values remained masked). Root-hold PR #1119 is still open, not merged; exact head `e443383c517fcde8176b9d2bf033c47bf646aa07`, 8/8 pull-request workflows successful. HUMAN-MERGE remains required.
- Original Forward run [#52563304234](https://github.com/MaksimBlud/football-ai/actions/runs/52563304234) completed successfully: 71 tests passed; the independently verified parent source artifact was #18156000497, SHA-256 `9db7095f4450352a1ccc7cc653951f9d84345925a66bd2c6548a3248f58b2ce8`; 3,800 historical results across 10 pre-prospective CSVs. The forward reader reported `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Its output artifact #18163006927 has ZIP SHA-256 `f096167d0ebdc0162e4e5231422c60a00bb6caa549b1bdd31efee77d2b8357a3`.
- Current-Form Forward run [#52564639821](https://github.com/MaksimBlud/football-ai/actions/runs/52564639821) completed successfully: 53 tests passed. It authenticated parent run #52536462542 and source artifact #18151271549, SHA-256 `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`; 3,960 historical rows and 160 lagged current-season feature-input rows. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, no paid provider calls and no production/Supabase writes. Its output artifact #18163452566 has ZIP SHA-256 `91e9c42536f50a3bfc83e193975c2485f259f446b330dba621af87375beb88dd`.
- A fresh read-only Supabase aggregate of `public.odds_snapshots` used only league, event ID and timestamps, with strict predicate `snapshot_time_utc < created_at < commence_time_utc`. It returned 3,915 rows and 327 unique events across the listed leagues, with **zero** strict rows/events whose kickoff is after 2026-12-29 17:51:19 UTC. Latest strict Serie A snapshot remains 2026-10-13 14:48:53 UTC. No prices, scores or outcomes were selected.
- Security Advisor still reports five critical `rls_disabled_in_public` findings on `teams`, `predictions`, `match_statistics`, `league_prediction_ledger` and `epl_ai_market_pair_ledger`. No RLS change or SQL write was performed.

These results confirm technical execution and source SHA checks only. They do not constitute a new quote, V2 forecast, opened outcome, prospective event, or model-quality result. The original candidate, 19-feature order, weights, `active_lambda=0`, `shadow_lambda=1`, and 0/30 gate remain unchanged.

# MARKET_ANCHOR_1X2_V2 — current project continuity

**Snapshot verified:** 2026-12-29 UTC  
**Repository:** [MaksimBlud/football-ai](https://github.com/MaksimBlud/football-ai)  
**Main SHA:** `84c9f61e0750e73d052a600b201c04a912edb5ae`

This file is the current operational snapshot. The previous append-only audit trail is preserved verbatim, split at a Markdown heading, in [history part 1](docs/archive/PROJECT_CONTINUITY_HISTORY_2026-12-29_run11_part1.md) and [history part 2](docs/archive/PROJECT_CONTINUITY_HISTORY_2026-12-29_run11_part2.md). Older entries in those archives are historical evidence, not current status.

## Frozen original candidate

- Model: `MARKET_ANCHOR_1X2_V2` only.
- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 3,799 training rows; 20×2 weight matrix.
- `active_lambda=0` remains the market; `shadow_lambda=1` is research only.
- Historical stability gate: FAILED.
- Prospective primary evaluation: **0/30**.
- No changes to candidate, feature order, weights, imputer/scaler, lambdas or production `.pkl`.

## Latest real main-branch runs

- Source parent [#52536462542](https://github.com/MaksimBlud/football-ai/actions/runs/52536462542): 19 tests PASS; 10 historical CSVs / 3,800 rows plus 160 prior-day 2026/27 feature-input rows; 11 files. Source artifact #18151271549 SHA-256 `540334bb541c14e60a908532e6236267b0c5641c1948a87026435f695d4dd3ec`.
- Original Forward [#52563304234](https://github.com/MaksimBlud/football-ai/actions/runs/52563304234): 71 tests PASS; source artifact #18156000497 SHA-256 `9db7095f4450352a1ccc7cc653951f9d84345925a66bd2c6548a3248f58b2ce8`; 3,800 historical rows / 10 files; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, no paid calls or Supabase writes.
- Current-Form Forward [#52564639821](https://github.com/MaksimBlud/football-ai/actions/runs/52564639821): 53 tests PASS; parent source age 9,069 seconds at verification; 160 current-season feature-input rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, no paid calls or writes.
- These are successful technical runs, **not V2 predictions**. The parent source collector on main used the full-file pandas parser before date filtering; its outcome flags do not prove future row tails were never decoded. Draft #1308 contains the byte-level prefix-filter fix.
- Source archives currently live as GitHub Actions artifacts in a **public** repository. They are not private storage and must not be treated as a cleared private source archive.

## Supabase — read-only pre-match metadata

Strict predicate: `snapshot_time_utc < created_at < commence_time_utc`.

- 3,915 strict pre-match rows across 327 events in the stored leagues.
- 0 future events with a strict saved pre-match quote.
- Serie A: 620 rows / 63 events; latest strict snapshot `2026-10-13 14:48:53 UTC`.
- Only league and timestamp metadata were queried; no odds, scores or outcomes were selected. No writes or DDL.

Security Advisor also reported RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger` and `public.epl_ai_market_pair_ledger`. No DDL was run. Owner review should design policies before enabling RLS; enabling it without policies can block the application.

## Source rights and free-provider feasibility

- [Football-Data policy](https://football-data.co.uk/data), updated 2026-12-28, says its free files are for private individuals and not commercial or data-training products using automated bots/scrapers/AI. Do not continue treating its automated CSV collector as a permissible V2 training source.
- [StrikerAPI usage rights](https://strikerapi.com/docs/usage-rights) allow storage, research and training one's own models on every plan, including free; derived probabilities/model outputs may be shown in one's own app. Raw/bulk dataset, feed or odds-export redistribution is prohibited; no league rights are granted.
- Free plan: nominal 500 credits/month, non-rollover, latest two seasons. `get_game` costs 5 credits per match, batches up to 10 IDs per request, and returns match stage, update time, scores and team stats. `get_team_stats` aggregates league and cup matches alike and is not an exact league-only replacement.
- Four card-derived V2 inputs remain semantically unverified. Provider card values are not accepted; only the unchanged frozen imputer path in Draft #1248 can handle missing card inputs. No original feature, median, weight or lambda is changed.
- No StrikerAPI request or credit spend occurred in this run.

## Credit plan — research only

Draft #1297's exact push run [#52213858643](https://github.com/MaksimBlud/football-ai/actions/runs/52213858643) passed 82 tests. A **synthetic** full 30-match state-window / 30-primary-event plan uses four nominal monthly windows of 8/8/8/6 events: source credits 456/456/456/356, schedule credits 8 total, quote credits 150, **1,882 total**, with monthly totals 498/498/498/388. No provider calls, quotes, inference or target-outcome reads were performed. This is not actual provider coverage or account balance; exact credit reset boundaries remain unverified.

## PR handoff — HUMAN-MERGE only

| PR | Exact head | Evidence | State |
|---|---|---|---|
| [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) | `e443383c517fcde8176b9d2bf033c47bf646aa07` | 8/8 CI PASS | Open, mergeable; root default-deny hold; highest priority |
| [#1290](https://github.com/MaksimBlud/football-ai/pull/1290) | `ab5b1e78b8c38cb94caf40bb38efd5898beb405d` | 6/6 PR checks PASS | Open, non-Draft; same-day training/serving parity audit |
| [#1294](https://github.com/MaksimBlud/football-ai/pull/1294) | `2e380b5be503896b29f2f9dbc3efc776645b4f69` | 7/7 PR checks PASS | Open, non-Draft; frozen candidate / ordered 19-feature contract test |
| [#1225](https://github.com/MaksimBlud/football-ai/pull/1225) | current docs branch | Exact-head CI must be checked after this compaction | Open, docs only |
| [#1297](https://github.com/MaksimBlud/football-ai/pull/1297) | `f781c77567682143079b86ae69059fbd846b435d` | 82 tests PASS on exact push run | Draft, stacked on #1296 |
| [#1308](https://github.com/MaksimBlud/football-ai/pull/1308) | `0db9f442267a41d12e29e4ef4dab8283c4e259aa` | 135 tests PASS | Draft, stacked on #1119 |
| [#1312](https://github.com/MaksimBlud/football-ai/pull/1312) | `3406368dee9151cf2cce1bea8605c152029070ec` | Dedicated shadow-test workflow SUCCESS | Draft, stacked on #1308 |
| [#1313](https://github.com/MaksimBlud/football-ai/pull/1313) | `36baead62cf0e60b7e7fca24c5f22460764a84e3` | 130 tests PASS | Open, stacked on #1302; not directly based on main |
| [#1310](https://github.com/MaksimBlud/football-ai/pull/1310) | `0707e38fe8befbd5e6c7dcfd731d89a89ce0181d` | 24 tests PASS | Draft; card semantics audit |

PRs #657, #659 and #660 are already merged. #1130 is an older overlapping root-hold; do not merge both #1119 and #1130. Review exact base/head and CI before any manual merge.

## Next safe sequence

1. Manual merge of #1119 to stop unapproved live source/forward steps; do not auto-merge.
2. Resolve private source archive storage without changing this public repository's visibility or writing to Supabase.
3. Complete per-fixture source provenance, exact feature parity and card missing-value policy before any provider capture.
4. Only after explicit source/quote gates, calculate the frozen 19 features and run `shadow_lambda=1` without changing the candidate.
5. Keep the primary evaluation gate closed until 30 preregistered primary events are complete; then independently compare Brier and LogLoss with the market.

## Non-negotiable guardrails

No old XGBoost production model; no paid The Odds API calls or cron; no production `.pkl` changes; no Supabase writes/DDL; no auto-promotion, bets or fabricated forecasts; no protected 2026/27 target-outcome reads before the preregistered gate; no threshold tuning or changes to original V2 weights/contract; no merge by automation; no schedule or other-agent setting changes.

## 2026-12-29 run 11 — point-in-time quote evidence regression

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main mutation.
- New Draft child PR [#1314](https://github.com/MaksimBlud/football-ai/pull/1314) pins all four point-in-time quote authorization flags independently: non-null `captured_at`, `minutes_before_scheduled_start > 0`, consistent `get_line_at_time` prices schema, and verified live response.
- Exact HEAD: `0a5f943ff0af783a69b8922129b0e85ea988200d`, based on #1313 HEAD `36baead62cf0e60b7e7fca24c5f22460764a84e3`.
- Exact-head push run [#52611561191](https://github.com/MaksimBlud/football-ai/actions/runs/52611561191) and PR run [#52611571020](https://github.com/MaksimBlud/football-ai/actions/runs/52611571020): both SUCCESS. The rights-gate suite passed 16 tests; the four existing client suites ran 37 + 22 + 50 + 6 tests: 131 offline tests total. Exact checkout SHA and frozen-candidate / production-artifact immutability checks passed.
- The current public `get_line_at_time` page documents `books[].at_time.prices` as a string, while the linked OpenAPI response schema declares an object. No live response has been verified; the rights gate must remain fail-closed. Strict point-in-time use also requires non-null `captured_at` and `minutes_before_scheduled_start > 0`; `is_pregame` alone is not sufficient. The provider states it does not retain per-record revision history for ordinary corrected stats/plays.
- Current main's original forward reader still calls the saved-quote reader before archive discovery. Draft #1188 contains the source-first lazy-reader repair, but it is stacked on #1186 -> #1120 -> #1119 and is not in main. Current scheduled forward runs had zero quotes, so they did not exercise a positive source-before-quote case.
- No StrikerAPI request, credit spend, quote read, target-outcome read, inference, training/refit, Supabase write/DDL, model candidate/weight/lambda/feature-contract change, production `.pkl` change, schedule change, merge, or promotion occurred. #1314 remains Draft / HUMAN-MERGE only.


## 2026-12-30 00:51 UTC — fresh metadata-only feature gate and exact-head recheck

- Re-read current `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` remains the historical 279,733-character file, blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this entry is being added only to this documentation PR branch.
- Reconfirmed previously completed PRs #657, #659 and #660 are closed/merged with merge commits `75c8f08d...`, `d196967b...`, and `67002282...`; no duplicate implementation was opened.
- Fresh read-only Supabase feature-input gate query selected only `match_date, home_team, away_team` from `public.league_finished_results`, filtered to `SERIE_A`, season `2026-2027`, dates from 2026-07-01 and strictly before database `current_date`. It returned **163 unique completed fixture identities**. No goals, scores, result, settlement or target-outcome fields were selected. This is only the lagged-feature-input gate; it does not open the separate prospective evaluation gate, which remains **0/30 eligible completed forecasts**.
- Fresh read-only `public.odds_snapshots` aggregate used only `league,event_id,snapshot_time_utc,created_at,commence_time_utc` and strict predicate `snapshot_time_utc < created_at < commence_time_utc`: **3,915 strict pre-match rows across 327 events; zero rows with future commence time; zero future events with a strict saved quote**. Latest strict Serie A snapshot remains `2026-10-13 14:48:53.04262 UTC`. A separate metadata-only count of `public.matches` returned **0 rows with match_date >= current_date**; this is a table-specific fact, not a claim that no fixtures exist at every provider.
- Re-read main original forward script `serie_a_v2_forward_capture.py`, blob `5db02cbd1367ed25b994b152acf371421859a014`. Its `main()` still calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()`, so main violates source-before-quote. Draft #1304 contains the ordered source preflight and passed exact PR/push checks on `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`; it is stacked on #1119 and not in main.
- Re-read main current-form parser `serie_a_v2_current_form_source_capture.py`, blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. It still calls full-file `pandas.read_csv(BytesIO(raw))` before date filtering and writes the unfiltered raw response to the archive. Do not use the main artifact as outcome-blind proof. Draft #1308 has the byte-prefix parser and filtered archive, passed exact PR/push CI with 135 tests on `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, and remains stacked on #1119.
- Latest real main V2 Original Forward run #52563304234 (2026-12-29 16:25 UTC) logged 71 tests passed, source ZIP SHA verification true, 3,800 historical results / 10 pre-prospective source files, then `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, paid calls 0 and Supabase writes 0. Latest Current-Form Forward #52564639821 (16:32 UTC) logged 53 tests passed, 160 current-season lagged rows at that run, source archive parent verification true, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes unread/unscored, paid calls 0 and writes 0. The fresh 163 metadata count is later than that run; no new forward capture has been run.
- Direct-main PR #1119 remains open/non-Draft/mergeable at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; all 8 PR checks and the exact push check passed. It moves Supabase secrets out of job-wide env and defaults live access to false. HUMAN-MERGE only.
- This documentation PR #1225 is still open/non-Draft/mergeable at HEAD `72ea8dd178ec88c816c8861cc54c45e68c1bbe07`; all **7/7** exact-head checks completed SUCCESS by 2026-12-29 23:59:54 UTC (the targeted-research run #52641474672 was the last to finish). This new documentation commit will require a fresh exact-head CI run before handoff.
- PR #1313 is non-Draft but stacked on the #1307/#1303/#1302 schedule-capture chain, not main; exact-head PR and push CI passed. Draft child #1314 adds independent negative tests for all four point-in-time quote evidence flags; 131 offline tests passed on exact HEAD `0a5f943ff0af783a69b8922129b0e85ea988200d` in both PR and push runs. Neither branch authorizes a provider call.
- Rechecked current StrikerAPI public terms and endpoint docs. Terms effective 2026-10-17 / last updated 2026-12-07 allow storage, research and training one's own models, but section 9 says StrikerAPI combines public sources, open datasets and paid providers, does not own underlying facts and does not publish per-dataset source lists. It grants no league rights. The project-specific upstream-source and completeness evidence remains unresolved, so the #1149 manifest HOLD and #1313 runtime deny remain in force. The endpoint costs 5 credits; current endpoint docs show `at_time.prices` as a string while the OpenAPI response schema declares an object, so the live contract mismatch remains. No request or credit spend occurred.
- Supabase Security Advisor still reports 5 critical public RLS-disabled tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No RLS change was made; enabling RLS without reviewed policies would break access.
- No main mutation, PR merge, Supabase write/DDL, provider call, paid The Odds API call, production `.pkl` change, model inference, training, promotion, bet, target-outcome read or model-contract/weight change occurred. Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features, `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED.

## 2026-12-30 follow-up — exact pre-match inventory, provider schema and PR ancestry

Fresh main was re-read at `84c9f61e0750e73d052a600b201c04a912edb5ae`; main continuity blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. No main mutation or merge occurred.

### Supabase — read-only pre-match metadata only

Exact aggregate queries selected no scores, results, goals, settlement or target-outcome fields:

- `public.odds_snapshots`: 3,966 total rows; **3,915** satisfy the strict chronology `snapshot_time_utc < created_at < commence_time_utc`; 327 unique event IDs. Latest strict snapshot remains `2026-10-13 14:48:53.04262+00`.
- Future-event query (`commence_time_utc > now()`): **0** rows and 0 unique events.
- Strict future pre-match query: **0** rows and 0 unique events.
- `public.matches` metadata query (`match_date >= current_date`): **0** rows. This is specific to this table, not a claim that no fixture exists at an external provider.
- The query did not select or inspect any protected 2026/27 outcome.

The absence of future quotes remains the immediate blocker for any new prospective forward capture.

### Corrected PR ancestry / HUMAN-MERGE order

A direct changed-file/patch review of #1119 and #1130 corrected the earlier handoff interpretation:

- **#1119 is the broad direct-main root hold**. It already gates all four active original-V2 source/forward entrypoints and additionally covers recovery-candidate and frozen-shadow workflows. Exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`: all 8 PR checks SUCCESS plus exact push run #52384459946 SUCCESS.
- **#1130 is supplemental, not a second root**. Its own description confirms overlap with #1119's four workflow patches. Do not merge #1130 as a competing root; carry its unique offline validation assertions onto a child after #1119 is integrated.
- #1304/#1305/#1306/#1308 and #1312 remain stacked on the #1119/#1308 line. They must not be merged before their parent chain.
- #1313/#1314 remain on the separate #1302 schedule-capture ancestry and do not target main.
- #1241 is an independent direct-main offline credit planner. Exact HEAD `a0eb451cb414ee613cb358b4aca019254f1b8ee5`: dedicated planner push SUCCESS and all 7 PR checks SUCCESS. It makes no provider request, spends no credits and performs no feature calculation or inference. Its 581-credit estimate is explicitly a synthetic feature-window plan spread over two nominal free-credit periods, not a measured live account balance or authorization to call the provider.

### StrikerAPI schema re-check — card inputs remain ineligible

Official endpoint pages were re-read on 2026-12-30:

- `get_game` costs 5 credits per match, accepts up to 10 game IDs per call, and its example response contains team-level `yellow_cards` and `red_cards`. However, the formal response-field list documents `team_stats[].yellow_cards` but does not enumerate `team_stats[].red_cards`.
- `get_events` costs 10 credits. Its formal schema exposes `events[].type` as an unconstrained string and `events[].text`; it does not define a card-type enum or a second-yellow mapping.
- Therefore the public schema still does not establish exact HY/AY/HR/AR parity with the original Football-Data fields. Do not map the four frozen card features from this source, infer second-yellow semantics from free text, or substitute season aggregates.
- Diagnostic-only PR #1310 remains Draft and explicitly refuses to emit card features. No API key, account, endpoint or credit was used in this audit.

### Frozen V2 invariants

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features and original weights remain unchanged; `active_lambda=0`, `shadow_lambda=1` research-only; historical stability gate FAILED; prospective outcome evaluation remains 0/30. No production `.pkl`, Supabase data/schema, schedules, model weights, feature order, thresholds or other-agent settings changed.

No provider request, paid The Odds API call, inference, training/refit, promotion, bet, target-outcome read, main update or PR merge occurred in this follow-up.


## 2026-12-30 follow-up — schedule-first witness proof and refreshed runtime audit

### New independent offline PR

- Opened [PR #1316](https://github.com/MaksimBlud/football-ai/pull/1316), direct on main and intentionally Draft, exact HEAD `cf0d7db0f5ba14c5919c1e0d09bd676009f19011`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Added `serie_a_v2_strikerapi_schedule_first_witness_chain.py` and `tests/test_serie_a_v2_strikerapi_schedule_first_witness_chain.py`. The offline verifier binds exact canonical source/quote manifest bytes and SHA-256, rejects duplicate JSON keys, checks schedule/source/quote witness cross-references, and enforces server chronology `schedule < source < quote < kickoff` plus quote-capture bounds.
- It explicitly returns `target_outcomes_read=false`, `model_inference_performed=false`, `quote_receipt_eligible_for_evaluation=false`, `no_bet=true`. It performs no network, provider, Supabase or model call and does not change any original V2 weight or feature.
- Added the new module compile and test command to `.github/workflows/research-pr-validation.yml` (workflow blob `15d79acc2e95d45cfd3a6cd9cff31cc4de0e1037`). Local pytest: 16 passed. Exact PR Research CI run [#52712553496](https://github.com/MaksimBlud/football-ai/actions/runs/52712553496) completed SUCCESS and its job step `Run V2 schedule-first witness-chain tests` completed SUCCESS. All six applicable PR validation runs on the same HEAD completed SUCCESS (Product, Research, Bundesliga, Ligue 1, Serie A, Eredivisie). The PR remains Draft/HUMAN-MERGE; it is a proof primitive only, not a live schedule-first runtime integration. The initial stacked duplicate #1315 was closed unmerged.
- This PR does not resolve the runtime incompatibility in #1297. Re-read #1302/#1303/#1307/#1313: their current `list_games` capture path still requires a source bundle/source witness before schedule discovery, while #1297's planner specifies schedule-first. Existing `verify_source_schedule_quote_order` still enforces source-before-schedule. A separate runtime refactor and exact tests are still required; provider rights remain HOLD/deny.

### Exact checks re-read

- [#1294](https://github.com/MaksimBlud/football-ai/pull/1294) exact HEAD `3529d645d066575e141bd3695301b8894405c7f0`: all seven applicable PR checks SUCCESS. Dedicated [Market Anchor 1X2 V2 Shadow Validation #52698987995](https://github.com/MaksimBlud/football-ai/actions/runs/52698987995) checked exact HEAD and reported 16 passed; no production `.pkl` changes.
- [#1310](https://github.com/MaksimBlud/football-ai/pull/1310) exact HEAD `c072953fd3f918e69ff0b2d0d6ffd243b1844c30`: all seven applicable PR checks SUCCESS. Dedicated push [card audit #52690489968](https://github.com/MaksimBlud/football-ai/actions/runs/52690489968) checked exact HEAD and reported 26 tests passed; the card audit remains diagnostic-only and does not emit HY/AY/HR/AR.
- [#1225](https://github.com/MaksimBlud/football-ai/pull/1225) documentation HEAD `7e29ecd260d625d7f1de285bb0994421fcca0404) had all seven applicable checks SUCCESS. This follow-up adds a new commit and therefore needs a fresh exact-head CI run before handoff.
- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the direct-main root hold, open/non-Draft/mergeable at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; all eight PR checks and the exact push check passed. It remains manual-merge only. No PR was merged.

### Main runtime and current data

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This document is still only in PR #1225.
- The four active original V2 workflows were re-read on main. Latest observed successful scheduled runs remain: source capture #52536462542 (2026-12-29 14:01:02 UTC), free diagnostic #52546275892 (14:54:52 UTC), Original Forward #52563304234 (16:25:11 UTC), Current-Form Forward #52564639821 (16:32:22 UTC). No newer scheduled run for these four workflows was present by 2026-12-30 08:33 UTC; workflows report state active. The source run's 160 current-season rows are lagged feature inputs, not target evaluation outcomes. Original Forward logged 0 quotes / 0 forecasts; Current-Form Forward logged 0 quotes / 0 shadow forecasts. Free diagnostic reports `eligible_for_frozen_prospective_cohort=false` and `paid_provider_requests=0`.
- Read-only Supabase pre-match aggregate unchanged: 3,966 odds snapshots; 3,915 strict `snapshot_time_utc < created_at < commence_time_utc`; 327 unique events; 0 future strict snapshots/events; latest strict snapshot `2026-10-13 14:48:53 UTC`. No outcome/settlement columns were selected.
- No provider requests or credit spend occurred. The 30-primary-completed-event prospective gate remains 0/30; historical stability gate remains FAILED; no Brier/LogLoss comparison is authorized.

### Refreshed public StrikerAPI documentation (2026-12-30)

- Current terms allow storing provider data for research and training one's own models, but the provider says it combines public sources, open datasets and paid providers, does not own underlying facts, and does not publish per-dataset source lists. This does not resolve upstream provenance/league-rights evidence; project HOLD remains.
- `get_game` formal response fields enumerate team `yellow_cards`, but the example also contains `red_cards`, which is still absent from the formal field list.
- The data timing/rights page says team counting stats can be corrected after a game, while `get_game_revisions` endpoint documentation describes score/status revisions and optional player-specific stat changes, without a documented team-stat/card revision payload. Treat this as an unresolved documentation mismatch; do not infer HR/AR or second-yellow semantics.
- `get_line_at_time` documentation/example serializes `at_time.prices` as a string, while the OpenAPI response schema declares an object. Keep the endpoint/parser unapproved until the wire contract is verified without spending credits.
- No endpoint call, account lookup or credit use was made.

No main mutation, PR merge, Supabase write/DDL, provider call, paid The Odds API call, production `.pkl` change, target-outcome read, training, inference, promotion, bet, schedule change or other-agent setting change occurred.


## 2026-12-30 rights and exact-byte follow-up — final PR #1316 head

### Final schedule-first proof PR

- Updated [PR #1316](https://github.com/MaksimBlud/football-ai/pull/1316) to final HEAD `955ae25bdc7636eeeec2955f8f2796306be23ebe`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- The validator now recomputes SHA-256 from exact schedule request/response bytes, source archive bytes, source manifest bytes, quote archive bytes and quote manifest bytes. It also binds a canonical quote-snapshot projection to the exact target fixture and capture timestamps. It never reads odds/outcome fields from the projection.
- Local pytest: 22 passed. All six applicable PR validations on the exact final HEAD completed SUCCESS. Research run [#52713397116](https://github.com/MaksimBlud/football-ai/actions/runs/52713397116) explicitly passed module compilation, the V2 schedule-first witness-chain test step and the no-production-artifact check.
- PR #1316 remains Draft/HUMAN-MERGE. It is an offline proof primitive only; the live #1302/#1303/#1307/#1313 capture runtime is still source-first and is not yet compatible with the schedule-first plan in #1297. No provider rights gate was opened.

### Fresh source-rights audit (official pages checked 2026-12-30)

- **Football-Data.co.uk:** its contact page says free CSV/Excel data is for private personal betting and/or academic research only, with manual download or at most twice-weekly light automation. It explicitly excludes commercial or AI data-training projects and says users should assume no permission is granted for those uses. The page shows `Updated: 28/12/26`. This is a direct blocker for using the current daily Football-Data CSV source-capture workflow as a commercial/AI training source. Keep #1119 default-deny root hold in place until a separately licensed source is established. Source: https://football-data.co.uk/contact.php
- **API-Football:** current free plan lists 100 requests/day and all endpoints, but free data is season-limited. Its statistics endpoint lists shots, fouls, corners, yellow and red cards. However its terms state data comes from partners, resale is prohibited, no license is provided for use/publication in user apps/websites/products, and some competition data may require third-party authorization; it grants no commercial rights on competitions. Treat it as not cleared for a commercial prediction site. No account or API request was made. Sources: https://www.api-football.com/pricing ; https://www.api-football.com/documentation-v3 ; https://www.api-football.com/terms
- **OpenLigaDB:** its data is explicitly under ODbL 1.0, allowing commercial use with attribution and share-alike if a modified database is redistributed. The API terms recommend only a few requests/day outside live play and central caching. But data is user-entered, unreviewed, selectively covered, and has no public change history or immutable snapshots. Its match schema provides fixtures/results/goals, not the detailed shots/corners/cards required to reproduce all original 19 V2 features. It may be a lawful schedule/identity candidate, not a full feature-source replacement. Sources: https://openligadb.de/en/license ; https://openligadb.de/en/terms-of-use ; https://api.openligadb.de/
- **StrikerAPI:** provider terms allow research/model training, but its upstream source list and league rights remain unresolved. The card-field and revision-schema contradictions and `get_line_at_time` prices string-vs-object mismatch remain open. No API call or credit spend occurred.

### Unchanged scientific/runtime status

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no merge occurred.
- Read-only Supabase pre-match aggregate remains 3,966 total snapshots, 3,915 strict pre-match rows, 327 events, 0 future strict rows/events, latest strict snapshot `2026-10-13 14:48:53 UTC`.
- Latest successful original V2 source/diagnostic/forward/current-form runs remain Dec 29; no newer run was observed by 08:38 UTC on Dec 30. Original Forward and Current-Form Forward still had 0 eligible quote inputs and 0 shadow forecasts.
- Prospective gate remains 0/30; historical stability gate FAILED; Brier/LogLoss not available; no V2 superiority claim.
- No provider requests, credit use, Supabase writes/DDL, target-outcome reads, model inference, production `.pkl` changes, weight/feature-contract changes, schedule changes, merge or other-agent setting changes.


## 2026-12-30 feature-source compatibility audit — original 19-feature semantics

### Frozen feature semantics re-read from main

The original V2 feature builder uses rolling **means**, not sums, over the last 5 matches, last 10 matches, and last 5 matches at the relevant venue; its history buffer is capped at 30 matches. The 19-field order remains unchanged:

`diff_points_5, diff_points_10, diff_points_venue5, diff_goals_for_5, diff_goals_for_10, diff_goals_against_5, diff_goals_against_10, diff_corners_for_5, diff_corners_for_10, diff_corners_against_5, diff_corners_against_10, diff_yellow_5, diff_yellow_10, diff_red_5, diff_red_10, diff_goals_for_venue5, diff_goals_against_venue5, diff_corners_for_venue5, diff_corners_against_venue5`.

### StrikerAPI endpoint mapping — documentation only, no calls

- `get_game` formally documents per-match result and team statistics including goals, corners and yellow cards. Its example also shows `red_cards`, but that field is absent from the formal response-field list. It can provide a basis for deriving points and for/against goals/corners from complete, league-filtered match rows; red-card semantics are not formally verified. Its response example also contains bookmaker odds, which must be discarded from the stats archive and never substituted for the original market anchor.
- `get_team_stats` documents `last` and `venue` filters and per-match averages for goals for/against, corners, yellow cards and red-card totals. It does **not** document points or corners-against. Its method note says averages include all final matches in the season, including league and cup stages alike. That is not proven equivalent to the original league-only 5/10/venue5 rolling means.
- Therefore the provider documentation does not currently prove an exact 19/19 feature mapping. Do not silently fill points/corners-against or accept cup-contaminated averages. The existing [#1249 adapter](https://github.com/MaksimBlud/football-ai/pull/1249) is a partial, offline-only path: 15 observed features plus four original-imputer values; it remains Draft/stacked and is not a full 19-observed feature proof.
- [#1241 credit planner](https://github.com/MaksimBlud/football-ai/pull/1241) is direct-main, offline-only and estimates 115 unique match-detail lookups / 581 credits for the exact 30-match history window, requiring two 500-credit free periods. Its dedicated run [#52135659220](https://github.com/MaksimBlud/football-ai/actions/runs/52135659220) passed 8 tests and its push run [#52135653655](https://github.com/MaksimBlud/football-ai/actions/runs/52135653655) passed 10 tests. No provider request was made.
- [#1291 pre-match odds parser](https://github.com/MaksimBlud/football-ai/pull/1291) is direct-main and offline-only. Exact PR run [#52191763902](https://github.com/MaksimBlud/football-ai/actions/runs/52191763902) and push run [#52191755441](https://github.com/MaksimBlud/football-ai/actions/runs/52191755441) both passed 43 tests. It parses Bet365/Pinnacle closing triples and enforces source-before-quote witnesses, but does not implement the original Avg fallback or prove an opening line; it explicitly keeps `market_anchor_available=false` and `source_compatibility_status=UNVERIFIED`. It is not a replacement market anchor.
- [#1294](https://github.com/MaksimBlud/football-ai/pull/1294) remains the single canonical direct-main test PR for the original frozen candidate and exact Bet365 → Pinnacle → Avg fallback. Narrower duplicate PRs #1214 and #1295 were closed without merge after confirming their assertions are included in #1294.

No live endpoint call, credit spend, quote retrieval, inference, training, promotion or target-outcome access was performed for this mapping audit.


## 2026-12-30 09:57 UTC — exact-head, current-main and rights recheck

This addendum supersedes the earlier #1316 entry that recorded head `955ae25bdc7636eeeec2955f8f2796306be23ebe` and 22 tests. The current #1316 head is `ac404c8e04b774cee2d4838fefb48f7a2f41d346`.

### Fresh exact V2 PR state

- [PR #1316](https://github.com/MaksimBlud/football-ai/pull/1316) is Draft/HUMAN-MERGE at exact head `ac404c8e04b774cee2d4838fefb48f7a2f41d346`. The offline schedule-first witness verifier now rejects empty schedule request, schedule response, source archive and quote archive bytes even when hashes are internally consistent. Exact Research PR Validation [#52716584813](https://github.com/MaksimBlud/football-ai/actions/runs/52716584813) completed SUCCESS and logged 26 passing schedule-first witness tests plus the production-`.pkl` diff guard. The six applicable PR workflow checks on this head are SUCCESS. It remains a proof primitive only; the #1297 planner is not integrated with the source-first #1302/#1313 runtime.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the direct-main default-deny root hold at exact head `e443383c517fcde8176b9d2bf033c47bf646aa07`: 8/8 PR checks plus the exact push check PASS. It preserves all existing cron expressions and sets live V2 access to false, gating source/quote/inference steps and artifact uploads. HUMAN-MERGE only.
- [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225) is this documentation branch; this addendum creates a new commit and requires fresh exact-head CI before handoff.
- [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294) remains the canonical direct-main frozen-candidate/market-anchor contract test at exact head `3529d645d066575e141bd3695301b8894405c7f0`; all seven applicable PR checks PASS.
- [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304) remains Draft and stacked on #1119. Its exact head `9df223826177f6f8976f8cda03b8eb06c0c5e2f1` has the applicable Serie A Frozen V2 Shadow Tests PASS on both PR and push events; it is not in main and is not represented as a full seven-workflow CI pass.

### Fresh main runtime evidence

- Default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains unchanged and this refreshed continuity file is not yet in main.
- Main source/forward workflow blobs remain:
  - current-form source capture `9722416862b42d55ff7181003353c39620f23cf2`, cron `50 5 * * *`;
  - free diagnostic `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`, cron `13 6 * * *`;
  - original forward `48ce3b0d8e31c4cf293b94500e9c320047311467`, cron `8 8 * * *`.
- Latest successful scheduled runs for these workflows remain on 2026-12-29: Source Capture #52536462542 (14:01:02 UTC), Free Diagnostic #52546275892 (14:54:52 UTC), Original Forward #52563304234 (16:25:11 UTC), Current-Form Forward #52564639821 (16:32:22 UTC). No newer scheduled run for these four workflows was found by 2026-12-30 09:57 UTC; this is not labelled a workflow failure.
- Original Forward logged `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`. Current-Form Forward logged `quotes_seen=0`, `v2_current_form_shadow_captured=0`, and `target_outcomes_read=false` for that forward process. Neither produced a forecast.
- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes()` at line 278 before `discover_archives()` at line 279. The workflow has a separate source-attestation step, but the direct Python entrypoint remains incorrectly ordered; #1304 contains the code-level fix.
- Main `serie_a_v2_current_form_source_capture.py` blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still parses the entire current-season CSV with `pandas.read_csv(BytesIO(raw))` before date filtering and writes the unfiltered raw response. Therefore the existing main artifact SHA proves byte integrity only, not outcome-blind parsing. Do not treat it as protected-tail-safe evidence. The filtered prefix-first parser is in Draft #1191, stacked on #1190 and its rights/source chain; it is not in main. No protected CSV rows were opened in this audit.
- The current main source-capture and free-diagnostic workflows remain capable of daily automated Football-Data access. The default-deny workflow hold is still not in main.

### Fresh Supabase and security read-only evidence

- Exact read-only `public.odds_snapshots` aggregate remains 3,966 total rows, 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`, 327 unique events, and zero future strict pre-match rows/events. Latest saved snapshot remains 2026-10-13 14:48:53 UTC.
- Supabase Security Advisor observed at 2026-12-30 09:57:43 UTC reports five ERROR findings for public tables with RLS disabled: `league_prediction_ledger`, `teams`, `predictions`, `match_statistics`, and `epl_ai_market_pair_ledger`. It also reports four INFO findings for RLS enabled without policies: `competitions`, `match_stats`, `matches`, and `standings`. No schema or policy changes were made. Remediation references: https://supabase.com/docs/guides/database/database-linter?lint=0013_rls_disabled_in_public and https://supabase.com/docs/guides/database/database-linter?lint=0008_rls_enabled_no_policy.

### Rights boundary and scientific status

- The official Football-Data data and contact pages both display `Updated: 28/12/26`. Their stated free-use scope remains private personal/academic research with manual or light automated access no more than twice weekly; commercial or AI data-training projects involving automated bots/scrapers are excluded. This does not authorize the project's daily source collector. No provider-issued project authorization is recorded; keep source capture and inference fail-closed. Sources: https://football-data.co.uk/data and https://football-data.co.uk/contact.php.
- No StrikerAPI or The Odds API request, account/key use, credit spend, target-outcome read, feature calculation, inference, training/refit, production artifact change, Supabase write/DDL, schedule change, main update or merge occurred.
- Original candidate, 19-feature order, weights, medians/scaler, `active_lambda=0`, and `shadow_lambda=1` remain unchanged. Prospective evaluation gate remains 0/30; Brier/LogLoss are unavailable and no superiority claim is made.

## 2026-12-30 10:55 UTC — fresh main, pre-match Supabase and workflow recheck

- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge occurred.
- Re-read the four V2 workflow files and queried GitHub Actions scheduled runs. The Current-Form Source Capture workflow is still `active` with cron `50 5 * * *`; its latest scheduled run remains #52536462542 on 2026-12-29 14:01:02Z. No 2026-12-30 run was returned as of 10:52Z. Original Forward latest scheduled run remains #52563304234 (2026-12-29 16:25:11Z); Free Real-Quote Diagnostic #52546275892 (14:54:52Z); Current-Form Forward #52564639821 (16:32:22Z). Absence of a new run is recorded as NOT OBSERVED, not as a proven scheduler failure.
- The main workflow still has no default-deny gate. Root hold #1119 remains open, non-Draft, mergeable, exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, with 8/8 PR checks and exact push verification previously recorded. HUMAN-MERGE only; no merge performed.
- Read-only Supabase query touched only `public.odds_snapshots` metadata and pre-kickoff timestamps; no results, scores, settlements or protected outcomes were selected. Exact SQL counts: 3,966 total rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 327 distinct events; 9 leagues; zero rows with kickoff still in the future; latest strict pre-match snapshot 2026-10-13 14:48:53.04262Z. Serie A specifically: 625 total rows, 620 strict pre-match rows, 63 distinct events, latest 2026-10-13 14:48:53.04262Z. No fresh Serie A market snapshot exists after that timestamp.
- Security Advisor at 2026-12-30 10:52:51Z still reports 5 ERROR RLS-disabled public tables (`teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`) and 4 INFO tables with RLS enabled but no policies (`competitions`, `match_stats`, `matches`, `standings`). No DDL or policy changes were made.
- Current main source-capture blob `serie_a_v2_current_form_source_capture.py` remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`: `validate_current_season_csv` still calls full-file `pd.read_csv(BytesIO(raw))` before date/result filtering and repeats a full read for total-row counting. This is not accepted as byte-level outcome-blind proof. Safe parser PR #1191 remains Draft on its rights chain; it was not merged.
- Current main original-forward blob remains `5db02cbd1367ed25b994b152acf371421859a014`; direct entrypoint still invokes the saved-quote reader before source archive discovery. Source-before-quote fix #1304 remains Draft on #1119. Schedule-first planner #1297 remains planning-only and explicitly reports runtime incompatibility; offline witness validator #1316 does not integrate a live runtime.
- Rechecked the official StrikerAPI `get_game` documentation on 2026-12-30: 5 credits per match, `game_ids` batches up to 10 matches but charges per match, Free plan history is latest two seasons. The example contains team-stat fields goals, corners, yellow_cards and red_cards; the formal response-field list reaches yellow_cards but does not enumerate red_cards, and no second-yellow semantics or per-fixture null-rate guarantee is published. `get_game` also returns score/result, key events and odds, so any future source parser must project only the permitted historical input fields and never inspect target outcomes. No provider request or credit spend occurred. The provider's public rights permit research/model training within its terms, but third-party-source limits still apply and no per-dataset upstream source list is published; the project rights/coverage HOLD remains unchanged.
- Original frozen V2 contract remains untouched: 19 features, original weights, `active_lambda=0`, `shadow_lambda=1`; no inference, no prospective evaluation, no Brier/LogLoss claim. The 30-primary-completed-event target-outcome gate remains closed.



## 2026-12-30 12:00 UTC — Original V2 schedule-response semantic verification

- Re-read current `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`, the main `PROJECT_CONTINUITY.md`, the Original Forward workflow, and the relevant open V2 PR chain. Main's `Serie A V2 Original Forward-Only Preview` workflow (`.github/workflows/serie-a-v2-forward-preview.yml`, blob `48ce3b0d8e31c4cf293b94500e9c320047311467`) is active. Its 08:08 UTC schedule is a no-cost read-only V2 reader; the `workflow_run` trigger is guarded to run only after a successful owner-manual `Serie A Odds Snapshots` workflow on main. No paid collector or paid schedule was added. Latest scheduled Original Forward run still `52563304234` (29 Dec 16:25 UTC); no newer scheduled Original Forward run was present at this check.
- Re-read main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014`: `main()` still calls the saved quote reader before source archive discovery. The source-preflight ordering fix is in [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304), HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, child of root safety PR #1119. PR #1304 discovers and authenticates the source archive before constructing/invoking the quote-reader callback. It remains Draft; no main change or merge occurred.
- New safety gap found in the schedule-first offline witness verifier: it checked exact schedule request/response SHA and witness chronology, but did not parse the SHA-bound schedule response. A response containing non-zero completed-match summary, non-null result/score, or market/model fields could therefore be accepted while the witness claimed `target_outcomes_read=false`.
- [PR #1320](https://github.com/MaksimBlud/football-ai/pull/1320) adds the semantic check, reusing the existing frozen V2 `project_scheduled_fixture_response` from the #1307 parent chain. It requires the exact canonical 2026/27 Serie A `list_games` request, UTC date equal to witnessed kickoff, bounded limit/offset and optional target-team consistency; it parses the exact SHA-bound response and requires the target fixture exactly once with matching game/team/kickoff identity. The existing projector rejects non-zero completed-match summary, non-null score/result, market/model fields and undocumented fields. Exact PR HEAD `7964b65c4eb5cd05e315177dadd0bc655b3e69f0`; [CI run #52745399258](https://github.com/MaksimBlud/football-ai/actions/runs/52745399258) SUCCESS, **35 tests PASS**, compilation PASS and no production `.pkl` changes. Draft child PR; HUMAN-MERGE only. Intermediate duplicate PRs #1316, #1318 and #1319 were closed unmerged as superseded by #1320.
- Official StrikerAPI docs rechecked on 30 Dec 2026: `get_schedule` returns `win_prob`, goal-model fields and a three-way `line`, so it must not be used as a schedule-only endpoint. `list_games` is the schedule/result endpoint and its `summary` covers every final match matching the filters, not only the current page; a schedule-only response must therefore prove zero completed matches and null/zero outcome placeholders. `get_line_at_time` returns both `at_time` and `closing`; closing can be captured much later than the requested timestamp and must not enter a point-in-time forecast. The existing at-time quote parser PR #1275 projects only the `at_time` capture. [StrikerAPI get_schedule](https://strikerapi.com/docs/get-schedule), [list_games](https://strikerapi.com/docs/list-games), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), [data timing and rights](https://strikerapi.com/docs/timing-and-rights). No StrikerAPI request or credit spend occurred.
- Fresh read-only Supabase aggregate over `public.odds_snapshots` only: 3,966 total snapshots; 3,915 strict pre-match rows; 327 unique events across 9 leagues; 0 future strict pre-match snapshots/events; latest strict snapshot `2026-10-13 14:48:53.04262+00`. Strict condition remains `snapshot_time_utc < created_at < commence_time_utc`. No match outcomes, scores, settlement fields or results tables were read.
- Runtime integration is still incomplete: #1297 schedule-first planner and #1316 offline chain validator were not integrated with the source-first #1302/#1303/#1307 manual capture runtime. #1320 strengthens semantic verification only; it does not claim a working schedule-first provider runtime or V2 forecast.
- Original frozen V2 remains unchanged: 19 features and original weights, `active_lambda=0`, `shadow_lambda=1`; no inference, no prospective evaluation, no Brier/LogLoss claim. The 30-primary-completed-event outcome gate remains closed.


## 2026-12-30 14:57 UTC — fresh scheduled runtime, source-rights and pre-match recheck

### Main and real Actions evidence

- Fresh default branch is still `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current-main `PROJECT_CONTINUITY.md` is unchanged; this addendum is on this documentation PR branch only.
- [Current-Form Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420) ran on main at 13:12:52 UTC and completed SUCCESS at 13:13:45 UTC. Its log reports 19/19 tests PASS, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 160 current-season prior-day metadata rows, 10 old-season CSVs / 11 total source files, zero paid calls, zero Supabase writes and no target-outcome scoring. Artifact #18244211061 is 445,431 bytes with GitHub digest `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`. Artifact bytes were not downloaded or opened.
- [Current-Form Forward-Only #52757411345](https://github.com/MaksimBlud/football-ai/actions/runs/52757411345) ran on main at 13:13:47 UTC and completed SUCCESS at 13:14:35 UTC. Its log verifies the exact source artifact and successful parent run, source age 46 seconds, 3,960 historical rows and 160 current-form rows. It nevertheless reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, zero paid calls and zero writes. Artifact #18244376244 is 446,616 bytes with GitHub digest `4a63ba160dfcb784678510143ffb8eaa6a93ae71b08369084b2674de95a04767`. This is source-integrity/runtime evidence only, not a forecast.
- [Free Real-Quote Diagnostic #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625) ran on main at 14:09:34 UTC and completed SUCCESS at 14:10:29 UTC. **53 tests passed**. The report says `quoted_fixtures=0`, `FUTURE_QUOTE=0`, `quotes_with_source_observed_after_quote=0`, `paid_provider_requests=0`. The last source-order counter is vacuous with zero quotes; this run is not positive source-before-quote evidence and generated no forecast. Artifact #18247832452 is 425,066 bytes, digest `a50d4d2daa44938313a36c9b59faf028ae41c6c68b23167e1a3c8612d6b9a90d`. Artifact bytes were not downloaded or opened.
- The current-main Original Forward entrypoint remains incorrectly ordered: `main()` calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()`. The code-level source-preflight fix remains Draft [#1304](https://github.com/MaksimBlud/football-ai/pull/1304), stacked on #1119. No 30-Dec Original Forward run was present in the latest Actions run list at this check; absence is recorded as NOT OBSERVED, not as a scheduler failure.

### Current-main outcome-blindness and provider-rights blocker

- Current main `serie_a_v2_current_form_source_capture.py` blob remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. `validate_current_season_csv` still calls full-file `pd.read_csv(BytesIO(raw))` before date filtering (and repeats a full-file read for total-row counting). The main capture stores the unfiltered raw response. Therefore the successful SHA and 160-row metadata gate do **not** prove byte-level outcome-blind capture. Do not open or treat the 2026/27 artifact as admissible; the prefix-only, filtered-archive correction is Draft [#1308](https://github.com/MaksimBlud/football-ai/pull/1308), with identity restack #1312. No protected CSV tail was opened in this check.
- Official Football-Data policy was rechecked on 30-Dec. It limits free use to private personal betting / academic research, manual download or light automation no more than twice per week, and excludes commercial or AI data-training projects involving automated bots/scrapers. The main daily source-capture and free-diagnostic schedules (`05:50 UTC` and `06:13 UTC`) are not cleared by those terms. Sources: [Football-Data fair-use policy](https://football-data.co.uk/contact.php) and [data page](https://football-data.co.uk/data).
- The direct-main [#1119 default-deny root hold](https://github.com/MaksimBlud/football-ai/pull/1119) is still open, non-Draft and mergeable at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`. Fresh GitHub lookup returns eight successful PR workflows and one successful exact-head push check. It sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes job-wide Supabase credentials, gates live source/quote/inference steps and gates raw artifact uploads while preserving existing cron expressions. HUMAN-MERGE only; no merge or schedule change was performed. Until this hold is on main and source rights are resolved, do not treat daily automated Football-Data capture as an authorized V2 source.
- The StrikerAPI docs were refreshed on 30-Dec: Free has a conditional 500-credit monthly balance, `get_line_at_time` costs 5 credits and exposes `at_time.captured_at` plus later closing/derived fields. Strict pre-scheduled-start eligibility must compare the exact capture timestamp to the independently witnessed scheduled kickoff; `is_pregame` alone is too loose. The existing parser branch does this comparison and excludes closing fields. But source rights remain HOLD: no per-dataset upstream source list or project-specific upstream clearance is published, and #1313 gates the capture clients on the SHA-pinned candidate in Draft #1149. No StrikerAPI request or credit spend occurred. Sources: [usage rights](https://strikerapi.com/docs/usage-rights), [timing and rights](https://strikerapi.com/docs/timing-and-rights), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time).

### Read-only Supabase pre-match aggregate

- Query read only `public.odds_snapshots` timestamp/identity columns; no odds values, scores, results, settlement fields or results tables were selected.
- Total 3,966 snapshots / 327 events across 9 leagues; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; zero strict snapshots remain for future kickoffs.
- Serie A: 625 total, 620 strict pre-match, 63 events. Latest strict `created_at` is `2026-10-13 14:48:53.157404+00`. No fresh saved pre-match market exists.

### Binding V2 status

- Frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features and original weights unchanged.
- `active_lambda=0` remains the market fallback; `shadow_lambda=1` remains research-only.
- Prospective outcome gate remains 0/30; original stability gate remains FAILED; Brier and LogLoss are not available. No superiority claim, inference, promotion, bet, provider request, Supabase write/DDL, production `.pkl` change, main update or merge occurred.


## 2026-12-30 16:02 UTC — exact-head owner-authenticated witness recheck and source-rights audit

### Schedule-first witness verifier — new exact-head result

- Extended existing Draft [PR #1320](https://github.com/MaksimBlud/football-ai/pull/1320), without changing its base or creating a duplicate PR. The verifier now accepts raw GitHub issue-comment objects only after offline authentication of the exact repository owner, exact issue URL, positive comment ID, timezone-aware server creation timestamp, unchanged edit timestamp, dedicated witness marker, canonical strict JSON, exact witness schema and outcome-blind / NO_BET / evaluation-ineligible flags. A wrapper authenticates schedule, source and quote comments before calling the existing SHA/chronology verifier. No GitHub network call is performed by the module.
- Latest exact HEAD: `53089c7a874fcf09840f4640e744f5c80126d9c9`. [PR CI #52787012453](https://github.com/MaksimBlud/football-ai/actions/runs/52787012453) completed SUCCESS: **49 tests passed, 5 subtests passed**, Python compilation passed, and the production-model-artifact diff guard passed. Earlier intermediate heads had failing assertion-order tests; those were corrected before this exact-head PASS.
- #1320 remains Draft and stacked on #1307. It is still an offline proof primitive, not an integrated schedule → source → quote runtime and not a V2 inference. No provider request, quote read, target-outcome read, Supabase write, production artifact change or merge occurred.

### Fresh original frozen candidate verification

- Re-read main `market_anchor_1x2_v2_shadow.py`, `historical_football_signal_lab.py`, `experiments/market_anchor_1x2_v2_protocol.json`, `experiments/market_anchor_1x2_v2_current_form_policy.json`, and `research/models/market_anchor_v2_serie_a_frozen_candidate.json`.
- Frozen candidate path is `research/models/market_anchor_v2_serie_a_frozen_candidate.json`; its Git blob SHA-1 is `ac1303f6b096664983fbf52443bd0a381b23ba21`, and its embedded artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Candidate still has 3,799 training rows, exactly 19 features in the original order, 19 imputer medians, 19 scaler means, 19 scaler scales, and a 20×2 residual-weight matrix. Refit seasons remain 2016/17 through 2025/26, cutoff 2026-06-30 23:59:59 UTC. `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`. No artifact bytes, weights or model files were changed.
- The 19-feature builder requires lagged points, goals for/against, corners for/against, yellow cards and red cards. Missing red-card semantics cannot be filled with zero or a season aggregate.

### Current Free Real-Quote Diagnostic details

- [Run #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625) exact log reports 53 tests PASS, 3,800 historical source rows, 19 declared features, 10 public HTTP requests to Football-Data, 0 quoted fixtures, 0 diagnostic-scored rows, 0 paid-provider requests and 0 Supabase writes. It reports 0 feature rows with all 19 observed; because there were no quote rows, this is **not** a feature-completeness result. The source-order counter is also vacuous with zero quotes. No forecast was produced.

### New free-provider candidates — rights and feature-fit rejection

- PitchAPI publishes a free plan with 15,000 requests/day and current/previous season coverage, including Serie A finished-match endpoints. However its Terms, last updated 2026-12-28, expressly prohibit use of the Service or Output directly or indirectly in connection with gambling, betting, wagering or prediction-market products, including betting models and betting-related analytics. The Terms also state they grant no underlying competition-data rights. This project is a betting-related market-anchored prediction model, so PitchAPI is **not an admissible source** for this V2 work despite the free quota. No key was created and no request was made. Sources: https://pitchapi.dev/pricing and https://pitchapi.dev/terms (sections 4–6).
- StrikerAPI's current Usage Rights page says the same terms apply on Free and paid plans and permits storage, model training, backtesting and betting research. It also says upstream sources are not disclosed and the provider does not grant league/competition rights; the user remains responsible for any third-party permissions. Its current `get_game` example contains `team_stats[].red_cards`, but the formal response-field list still documents `yellow_cards` and omits `red_cards`; `get_events` documents `events[].type` only as a string and publishes no red-card / second-yellow enum. The existing diagnostic-only [#1310 card semantics audit](https://github.com/MaksimBlud/football-ai/pull/1310) therefore correctly remains fail-closed and does not make the original card features eligible. No StrikerAPI call or credit spend occurred. Sources: https://strikerapi.com/docs/usage-rights, https://strikerapi.com/docs/get-game, https://strikerapi.com/docs/get-events.
- The DataHub Serie A mirror labels its dataset ODC-PDDL but names Football-Data.co.uk as its source and was last updated 2026-05-12. It is not a fresh 2026/27 source and does not resolve the upstream Football-Data automation restriction. No mirrored dataset was downloaded or used. Source: https://datahub.io/football/italian-serie-a.

### Current handoff and scientific boundary

- Direct-main [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable, exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, with 8/8 applicable PR checks PASS. It is still the first HUMAN-MERGE safety action because current main's daily Football-Data workflows remain live until the default-deny hold reaches main.
- Direct-main [#1294](https://github.com/MaksimBlud/football-ai/pull/1294) remains Open, non-Draft, mergeable, exact HEAD `3529d645d066575e141bd3695301b8894405c7f0`, with 7/7 applicable PR checks PASS. Documentation PR #1225 remains Open, non-Draft, mergeable, and must be rechecked at its new exact head after this addendum.
- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no PR was merged. The original 19-feature candidate, weights, feature order and lambda values remain unchanged. The feature-input gate has prior completed-event metadata, but the separate prospective target-outcome evaluation gate remains 0/30. No Brier/LogLoss comparison or V2-over-market claim is available.
- No paid The Odds API request, paid provider request, StrikerAPI/PitchAPI request, API key use, credit spend, target-outcome read, inference, training/refit, betting, production `.pkl` change, Supabase write/DDL, cron change, main update or merge occurred.


## 2026-12-30 16:05 UTC — later scheduled Original Forward result

- A later scheduled [Original Forward run #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615) on unchanged main `84c9f61e0750e73d052a600b201c04a912edb5ae` started at 15:57:38 UTC and completed SUCCESS at 15:58:17 UTC. The exact V2 regression suite logged **71 tests passed**.
- Its source-attestation step verified the SHA-bound source artifact `18247832452` from Free Real-Quote Diagnostic run `52766785625`: 3,800 historical results and 10 pre-prospective source files; `source_archive_sha256_verified=true`. No source artifact bytes were downloaded or opened in this check.
- The forward report still logged `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `paid_provider_calls=0` and `supabase_writes=0`. The output artifact #18256010898 is 1,458 bytes with digest `9af8ab4513f04999ae7203b8f417c493367680cae2f4c1d9f819972a8e2c5a85`. No prediction or prospective observation was created.
- This is not a positive end-to-end source-before-quote proof: there were no quote records to test. The workflow-level source attestation ran before the preview step, but main's `serie_a_v2_forward_capture.py` entrypoint still invokes the saved-quote reader before source archive discovery. The direct code-order fix remains Draft #1304. The 14:57 UTC statement above that no 30-Dec Original Forward run had yet been observed remains correct for that earlier observation time; this 15:57 UTC run supersedes it.
- No protected 2026/27 target outcomes were read, no model inference was produced, and no main/production/Supabase changes were made.


## 2026-12-30 — fresh main, forward runtime, source rights and security checkpoint

### Main and current continuity

- Fresh main SHA: `84c9f61e0750e73d052a600b201c04a912edb5ae` (2026-12-06, "revert accidental V2 test-file addition from research automation").
- Main `PROJECT_CONTINUITY.md` blob SHA: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; the current main document does not contain the 2026-12-30 runtime/Supabase evidence below. This branch is the documentation-only continuity refresh; no main update or merge is performed.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`; historical stability remains FAILED and prospective outcome gate remains CLOSED 0/30.

### Fresh actual main workflow runs

- Current-Form Source Capture [#52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420): SUCCESS, 19 tests. The source log records 160 current-season prior-day rows and 10 historical source CSVs / 3,800 historical rows. This is source-input evidence only; it is not an outcome-evaluation gate.
- Free Real-Quote Diagnostic [#52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625): SUCCESS, 53 tests; 0 quoted fixtures, 0 future quotes and 0 scored observations.
- Original Forward-Only [#52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615): SUCCESS, 71 tests; source archive SHA verified, but 0 quotes, 0 forecasts and 0 V2 previews.
- Current-Form Forward-Only [#52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417): SUCCESS, 53 tests; parent source artifact #18244211061 and SHA verified, 160 prior-day rows, but 0 quotes and 0 current-form shadow captures. Target outcomes were not read.
- These successful jobs establish regression/source-artifact integrity only. They do not establish a live pre-match V2 prediction or model quality.

### Current main runtime defects and existing fixes

- Fresh main read of `.github/workflows/serie-a-v2-forward-preview.yml` and `serie_a_v2_forward_capture.py` confirms the current entrypoint invokes the saved-quote reader before source-archive discovery. Existing fix: [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304), stacked on #1119; current exact head `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, exact push workflow [#52395445803](https://github.com/MaksimBlud/football-ai/actions/runs/52395445803), **127 tests passed**, no production `.pkl` changes. It remains Draft and must not be merged before its #1119 base.
- Fresh main read of `serie_a_v2_current_form_source_capture.py` confirms the current code parses the full raw CSV before filtering and archives the raw response bytes. Existing outcome-blind byte-level fix: [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), exact head `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, exact PR workflow [#52453545349](https://github.com/MaksimBlud/football-ai/actions/runs/52453545349) SUCCESS. Exact identity follow-up [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), head `3406368dee9151cf2cce1bea8605c152029070ec`, exact PR workflow [#52470460414](https://github.com/MaksimBlud/football-ai/actions/runs/52470460414) SUCCESS. Both remain Draft/stacked; no duplicate parser or identity implementation was created.
- [PR #1094](https://github.com/MaksimBlud/football-ai/pull/1094) is a separate direct-main persisted-quote chronology fix: exact head `bf9a7308bf85a7074246c60c0b523b9e68eec107`, **7/7 exact-head workflows SUCCESS**, **102 frozen-V2 tests passed**. It requires `snapshot_time_utc < created_at < commence_time_utc` and `created_at <= capture_clock`; this does not by itself establish source-before-quote or make the database timestamp tamper-proof against privileged writes.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the direct-main default-deny root hold: exact head `e443383c517fcde8176b9d2bf033c47bf646aa07`, **8/8 exact-head workflows SUCCESS**. It preserves current schedule expressions while disabling live source/quote/inference access by default, scopes credentials and blocks raw artifact uploads. It is not merged. HUMAN-MERGE only.
- [PR #1320](https://github.com/MaksimBlud/football-ai/pull/1320) exact head `53089c7a874fcf09840f4640e744f5c80126d9c9`, dedicated run [#52787012453](https://github.com/MaksimBlud/football-ai/actions/runs/52787012453): **49 passed and 5 subtests passed**, no production `.pkl` changes. It validates schedule-response witness semantics offline and remains Draft; this is not integrated runtime.

### Read-only Supabase pre-match snapshot

A new SELECT-only aggregate against `public.odds_snapshots` selected only identifiers and timestamps, no prices, score or settlement fields:

- total rows: **3,966**;
- strict pre-match rows satisfying `snapshot_time_utc < created_at < commence_time_utc`: **3,915**;
- unique strict pre-match events: **327**;
- future strict pre-match rows: **0**;
- latest strict pre-match `created_at`: **2026-10-13 14:48:53.157404 UTC**.

The aggregate confirms there is no fresh future quote cohort available for V2. No Supabase write or DDL was executed.

### Supabase critical security finding — no mutation

The current Supabase Security Advisor reports **5 critical RLS-disabled public tables**: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This was surfaced as a read-only finding only. No RLS, policy, grant, schema or data changes were made because this V2 task forbids Supabase DDL/writes.

### Big Balls provider audit — new official-source recheck

- Existing [PR #952](https://github.com/MaksimBlud/football-ai/pull/952) was updated, not duplicated. Exact head `7bbfe113eaf0e3bb5d9374d1525a9a41b32084e8`; exact PR validation **7/7 SUCCESS**; dedicated Big Balls audit [#52807251501](https://github.com/MaksimBlud/football-ai/actions/runs/52807251501) passed **58 tests on Python 3.11 and 58 on Python 3.12**, with production `.pkl` diff guards passing. Push audit [#52807242553](https://github.com/MaksimBlud/football-ai/actions/runs/52807242553) also passed the same 58-test matrix.
- The current official OpenAPI/registry/FAQ still call `GET /v1/matches/{id}/statistics` Free, but the Serie A capability matrix labels the broader advanced-statistics capability Edge. Free season scope also conflicts: the dedicated Serie A page says current season only, while global pricing says current plus most-recent. No authenticated Free response or provider clarification was obtained.
- Coverage still labels soccer team statistics Partial; current per-fixture/per-field completeness after the 2026-11-29 110-match snapshot is unknown. The endpoint is stored-only/post-match, persisted hourly; `stats_as_of` is per-team last-written, not first-observed or per-field correction history. Upstream field-level rights/sublicensing remain unverified. No account/key, API call, download, provider integration, or feature/inference run occurred.
- PR #952 remains Draft and must not be merged: its branch compares 92 commits ahead and 2 behind current main. It is a provider audit only, not a source authorization or live-data proof.

### Access-control incident

During the public documentation recheck, a search-result snippet surfaced text containing 2026/27 completed-match scores. No score value was transcribed, saved, calculated or used for features, inference or evaluation, and no project outcome table was queried. The exposure is recorded in PR #952 as an access-control incident. Do not open public team-result pages or any protected outcome source before the preregistered 30-primary-completed-event gate.

### Binding interpretation

- Prospective outcome gate remains **CLOSED 0/30**.
- Brier and LogLoss remain unavailable; no V2-versus-market quality claim is supported.
- `active_lambda=0` remains the market fallback; `shadow_residual_lambda=1` remains research-only.
- No old XGBoost production model, production `.pkl`, original weights, feature order, scaler, imputer or thresholds were changed.
- No paid The Odds API request, new cron, Supabase write/DDL, inference, bet, automatic promotion, main update or PR merge occurred.

This checkpoint is documentation-only and preserves the existing frozen V2 contract and HUMAN-MERGE boundary.


## Superseding correction — Big Balls recheck and source-capture admissibility (2026-12-30 18:03 UTC)

- [PR #952](https://github.com/MaksimBlud/football-ai/pull/952) advanced beyond the earlier `7bbfe...` checkpoint. Current exact HEAD is `6ce85a416d9ce21f7d10c86dde9cfe43820a84fc`; current official recheck JSON Git blob SHA-1 is `0328c76f51723a8f80b59302a9222c43b7bd86e3`.
- On that exact head, **7/7 PR workflows SUCCESS**; the dedicated Original V2 Big Balls audit passed **59 tests on Python 3.11 and 59 on Python 3.12**, and both push/PR matrix jobs passed the no-production-`.pkl` guard. An intermediate superseded head failed a documentation-string assertion; the assertion and documentation were corrected, and the final exact head passed.
- PR #952 remains Draft, compares **101 commits ahead / 2 behind** current main, and remains HOLD because upstream field rights, Free/Edge entitlement, season scope and current per-fixture completeness are unresolved. Do not merge or treat it as provider authorization.
- The current-main Current-Form Source Capture run [#52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420) used the pre-fix parser that loads the full raw CSV before filtering and archives the raw response bytes. Therefore its reported 160 prior-day rows are **not admissible proof of outcome-blind capture**; the workflow may have parsed same-day/future result columns before filtering. The run's `target_outcomes_read=false` flag is not sufficient to prove otherwise. Do not use its raw archive for the frozen prospective cohort. [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308) is the existing byte-level outcome-blind fix; it remains Draft/stacked and must pass fresh-main exact-head CI before use.
- The current-main Original Forward entrypoint still invokes quote reading before source-archive discovery; [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304) is the existing source-first fix, still Draft/stacked.
- No current-main source artifact is admitted to the prospective cohort. The 30-primary-completed-event outcome gate remains CLOSED 0/30.


## Superseding Big Balls provider checkpoint — 2026-12-30 18:07 UTC

- [PR #952](https://github.com/MaksimBlud/football-ai/pull/952) current exact HEAD: `d87f9f470ff23389361cbdc25fa4e5f9f625424b`; current official recheck JSON blob SHA-1: `74eedd4eb53a29d4723afe1dff7a916109531d5d`, pinned by the fail-closed archive gate.
- Exact-head PR validation: **7/7 SUCCESS**. Dedicated Original V2 Big Balls audit passed **59 tests on Python 3.11 and 59 on Python 3.12**; dedicated push audit passed the same 59/59 matrix. All four Python jobs passed the no-production-`.pkl` guard.
- New official-doc detail: the Big Balls global pricing page itself conflicts—its summary says Free covers the current season, while its Free-tier bullet says current plus most-recent season. The dedicated Serie A page says current season only. Separately, OpenAPI/registry/FAQ say the match-statistics route is Free, while the Serie A capability matrix lists advanced match statistics under Edge. No entitlement or wider season access is assumed.
- Coverage remains Partial; the endpoint-serving census last refreshed 2026-12-10, and per-fixture/per-field completeness after the 2026-11-29 snapshot is unknown. Upstream field-level rights remain unverified. No account/key/API call/download, provider integration, Supabase write/DDL, feature calculation, inference or model change occurred.
- PR #952 remains Draft and compares 102 commits ahead / 2 behind current main. It is not a merge candidate; no merge or main update was performed.


## 2026-12-30 19:05 UTC — final exact-head CI completion and access blockers

The pending checks from the 18:55Z refresh completed. Exact PR heads now verified:

- #1241 HEAD `6ab1822c5bc47b703a2bfbfd45ed52a55771cb09`: **7/7 PR workflows SUCCESS**, dedicated offline credit planner ran 59 and 16 unit tests, exact-head assertion and frozen candidate / production `.pkl` guard passed; exact-head Push workflow also SUCCESS.
- #1310 HEAD `6e3be017ee0f1cdd1c63250b5b9bd7886bb4b960`: **7/7 PR workflows SUCCESS**, dedicated card audit ran 26 tests, exact-head assertion and production `.pkl` guard passed. The report-path filter now triggers this offline audit when the card-semantics report changes.
- #1225 HEAD `481c786f316ad1bc8ba564587727fda0758dab15`: **7/7 PR workflows SUCCESS** on the updated continuity document.
- #1119 remains open, READY, mergeable/clean at `e443383c517fcde8176b9d2bf033c47bf646aa07`; its 8/8 exact-head CI is green. No merge was performed.
- #1094 remains open, READY, mergeable/clean at `bf9a7308bf85a7074246c60c0b523b9e68eec107`; its 14/14 exact-head PR+Push checks are green. It enforces persisted quote time strictly after snapshot time and before kickoff. No merge was performed.

### Public repository artifact constraint

GitHub confirms the repository is public (`private=false`). The current #1306 bounded source-artifact transport guard deliberately requires the exact repository to be private before it downloads source ZIP bytes; it therefore fails closed on the current public repository. #1306 is Draft and stacked on #1305 → #1304 → #1119. Do not weaken the private-repository check or download source artifacts from the public repository. No repository visibility change or external storage write was made.

### Paid provider and security status

All six odds-snapshot workflows (Serie A, EPL, Bundesliga, Eredivisie, Ligue 1, RPL) are `workflow_dispatch` only; none has a cron trigger. No The Odds API workflow was dispatched and no paid request occurred. The separate free Football-Data source-capture workflow remains scheduled on main, and its root default-deny hold #1119 is still unmerged; do not treat its current daily runs as authorized source evidence.

Supabase `list_tables` continues to warn that five public tables have RLS disabled. No policy, grant, DDL or data mutation was performed. Strict pre-match quote counts remain 3,915 snapshots / 327 events, with zero future events and no new Serie A quote after 2026-10-13 14:48:53.157404Z.

The original frozen V2 contract remains unchanged: 19 features, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, `active_lambda=0`, `shadow_lambda=1`, first outcome-read gate 30 primary completed events. No prospective quote, forecast or eligible outcome sample exists. No production `.pkl`, Supabase write, cron, model inference, training/refit, bet, promotion, main update or merge occurred.


## Superseding StrikerAPI credit-plan HEAD — 2026-12-30 19:08 UTC

- Existing [PR #1241](https://github.com/MaksimBlud/football-ai/pull/1241) advanced to exact HEAD `5167bf9f25778fbbfee7e02b9e3fa44d015cebdf` (commit: `docs(v2): distinguish nominal credit buckets from provider reset periods`). It remains open, non-Draft, based directly on main `84c9f61e0750e73d052a600b201c04a912edb5ae`; no merge was performed.
- Exact-head PR checks: **7/7 SUCCESS** — Ligue 1 [#52820202842](https://github.com/MaksimBlud/football-ai/actions/runs/52820202842), Bundesliga [#52820202962](https://github.com/MaksimBlud/football-ai/actions/runs/52820202962), Serie A [#52820202816](https://github.com/MaksimBlud/football-ai/actions/runs/52820202816), Product [#52820202854](https://github.com/MaksimBlud/football-ai/actions/runs/52820202854), dedicated offline planner [#52820202794](https://github.com/MaksimBlud/football-ai/actions/runs/52820202794), Eredivisie [#52820202879](https://github.com/MaksimBlud/football-ai/actions/runs/52820202879), and Research [#52820203018](https://github.com/MaksimBlud/football-ai/actions/runs/52820203018). All seven report this exact source HEAD.
- The latest commit corrects the credit-budget interpretation: the synthetic 115-match-detail union remains, but **581 credits is only a two-bucket arithmetic estimate**, not verified provider-period feasibility. Account signup anniversary, eligibility and remaining balance are unknown; the plan cannot assume two 500-credit periods or calendar-month resets.
- Official public docs were rechecked on 2026-12-30. `get_game` costs 5 credits per held match (up to 10 IDs per HTTP request, still per-match billing); its response includes score/result and an odds array, which must be excluded from V2 market anchoring. The sample includes `team_stats[].red_cards`, but the formal response-field list does not enumerate it. `get_events` costs 10 credits and documents `events[].type` only as a string, without a card-event enum. `get_line_at_time` costs 5 credits and exposes an `at_time` block plus a separate `closing` block; strict V2 projection must retain only a timestamped at-time price with positive minutes before scheduled kickoff and discard closing/derived fields. See [get_game](https://strikerapi.com/docs/get-game), [get_events](https://strikerapi.com/docs/get-events), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), and [data timing and rights](https://strikerapi.com/docs/timing-and-rights).
- Usage terms allow internal storage, derived statistics, research, backtesting and training on every plan while the account remains open, but prohibit raw/bulk odds or dataset/feed/API redistribution and do not grant league rights. No account/key, API call, estimate-only call, download or credit spend occurred. The separate runtime rights gate remains fail-closed pending explicit owner clearance and verified per-field/source contracts.
- Frozen candidate SHA, original 19-feature order/weights, imputer/scaler, `active_lambda=0`, `shadow_lambda=1`, production `.pkl`, Supabase, workflows, and evaluation gates remain unchanged. No target outcomes were read, no inference or promotion occurred, and HUMAN-MERGE remains mandatory.


## 2026-12-31 00:51 UTC — free-source rights and coverage screen

- Re-screened free sources against the frozen original Serie A V2 needs: rolling prior-match points, goals for/against, corners for/against, yellow cards and red cards. No source was downloaded, no API key was created, no endpoint or estimate-only request was made, and no credit was spent.
- **11footy** is a technically relevant but currently ineligible candidate. Its schema has match results and team statistics (including corners, yellow and red cards), a release-level `built_at`, `SHA256SUMS`, and a signed checksum file in the release assets. The release page shows only `11footy-2026-11-10`, published 2026-11-11 00:13:37 UTC; no later release was listed at this audit. Its licence is CC BY-NC 4.0, and the repository's VDF says it does not expose provider names per row. It is therefore stale for 2026-12-31 current-form capture, non-commercial only, and lacks upstream per-field provenance. It may be considered only for a separately authorised historical parity study, never silently substituted into the frozen training source. Sources: https://github.com/fm-devlab/11footy-dataset and https://github.com/fm-devlab/11footy-dataset/releases/tag/11footy-2026-11-10.
- **Big Balls Sports Data** terms (effective 2026-08-10) permit storing responses and using them for internal model training/evaluation/backtesting, but the current Serie A plan matrix says `/v1/matches/{id}/statistics` starts at Edge, while the FAQ still says the route is Free and only `expected_goals` is Solo+. The current page therefore remains internally contradictory for the exact cards/corners fields needed by V2. The current changelog says stale route/plan claims were corrected, which makes the remaining FAQ contradiction a reason to hold, not to assume free access. No key/request was used. Sources: https://bigballsdata.com/legal/terms, https://bigballsdata.com/serie-a-api, https://bigballsdata.com/whats-new.
- **PitchAPI** advertises a free 15,000-request/day tier across 77 leagues and finished-match endpoints, but its terms expressly prohibit use in connection with gambling, betting, sportsbook, wagering, prediction-market products, betting models or betting-related analytics. It is disqualified for this project despite its broad technical coverage. Sources: https://pitchapi.dev/free-football-api and https://pitchapi.dev/terms.
- **open-matchday** advertises daily CSVs for 75 competitions, but its disclaimer limits use to informational, non-commercial use and says upstream provider terms continue to apply; listed upstreams include Football-Data.co.uk and ESPN. Football-Data's current fair-use page expressly excludes AI data-training projects and heavy automated bots/scrapers. No row-level rights or source-time proof was established. Sources: https://github.com/oladeeayo/open-matchday/blob/master/README.md, https://github.com/oladeeayo/open-matchday/blob/master/DISCLAIMER.md, https://football-data.co.uk/contact.php.
- **Football API**'s complimentary match-statistics key is documented for the current Premier League season only (50 calls/day), not Serie A; it cannot supply the primary V2 league. Source: https://footballapi.org/documentation/match-stats.
- Decision: no replacement source is cleared for original V2 prospective feature capture. Keep the existing source-rights manifest fail-closed. A future candidate must prove (1) permission for this model use, (2) Serie A field/season coverage, (3) a source release timestamp strictly before each quote, (4) immutable SHA/signature provenance, and (5) parity of the exact 19-feature inputs against the frozen source semantics. No feature, weight, preprocessing, threshold, model contract, workflow schedule or production artifact changed.


## 2026-12-31 02:54 UTC — Original V2 current-form source clock monotonicity guard

- Updated the existing stacked [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), child of #1308 and ultimately dependent on the HUMAN-MERGE root hold #1119. Exact current HEAD: `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`.
- The current-form source capture now requires a real UTC offset on the gate-check clock, rejects a source observation timestamp earlier than the metadata-gate check, and rejects an archive-creation timestamp earlier than the source observation. The final current-season CSV write occurs only after the archive-clock order check.
- Added two synthetic fail-closed regressions: source observation before the gate check, and archive creation before source observation. No real fixtures, provider responses, quotes, or outcomes are used by these tests.
- Exact source-head GitHub Actions: push run [#52889691468](https://github.com/MaksimBlud/football-ai/actions/runs/52889691468) SUCCESS and PR run [#52889696176](https://github.com/MaksimBlud/football-ai/actions/runs/52889696176) SUCCESS. Both logs verify exact HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`, **144 tests passed**, and **no production `.pkl` changes relative to main**.
- This is offline synthetic regression evidence only. It is not a live source-before-quote observation, does not authorize Football-Data automated capture, and does not create a V2 forecast. No API call/credit spend, Supabase access/write/DDL, target-outcome read, production artifact change, main update, merge, or schedule change occurred.
- PR #1312 remains Draft / HUMAN-MERGE only. Its base and dependency chain must be reviewed in order: #1119 → #1308 → #1312. The current main SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.


## 2026-12-31 04:05 UTC — exact-head, dependency and pre-match recheck

### Exact-head audit correction

- The seven general PR workflows for this documentation PR are green, but the Research run [#52889804913](https://github.com/MaksimBlud/football-ai/actions/runs/52889804913) checked out `refs/remotes/pull/1225/merge` at synthetic merge commit `3acdb0db`, not the source branch head. Therefore the general 7/7 result must not be described as seven exact-head checks.
- Added a branch-scoped, push-only exact-head validation workflow and a standard-library documentation contract test. The first run [#52897653557](https://github.com/MaksimBlud/football-ai/actions/runs/52897653557) checked out exact SHA `0914c31caa80289db7a3d98baf5e9aff82677386`, passed all 3 contract tests and the production-artifact guard. A review of that workflow log then found the shell regex for `.pkl` was over-escaped. The guard was corrected in the next commit; that corrected HEAD requires its own run before this checkpoint is called final exact-head CI evidence.

### Current V2 PR dependency facts

- Direct-main [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294) is non-Draft and mergeable. Its exact source HEAD is `3529d645d066575e141bd3695301b8894405c7f0`. Dedicated V2 PR run [#52698987995](https://github.com/MaksimBlud/football-ai/actions/runs/52698987995) checked out that exact SHA, passed 16 tests and passed the no-production-`.pkl` guard. The seven repository PR workflows are green; no separate Push run was returned for this SHA. This is a test-only pin of the frozen candidate and original Bet365 → Pinnacle → Avg fallback contract; it does not claim StrikerAPI market equivalence.
- [PR #1313](https://github.com/MaksimBlud/football-ai/pull/1313) is non-Draft, but stacked on #1302 (which is itself stacked on #1300). Exact HEAD `36baead62cf0e60b7e7fca24c5f22460764a84e3`; its Push and PR rights-gate workflows succeeded. The exact PR log ran the rights gate and the existing get_game, list_games and at-time quote client regressions, with 130 total tests across the gate/client suites. The manifest is still HOLD, so every provider POST is denied before network access. No provider request or credit spend occurred.
- [PR #1320](https://github.com/MaksimBlud/football-ai/pull/1320) exact HEAD `53089c7a874fcf09840f4640e744f5c80126d9c9` passed its dedicated PR CI [#52787012453](https://github.com/MaksimBlud/football-ai/actions/runs/52787012453): 49 tests and 5 subtests, compile and production-artifact guard PASS. It is an offline schedule-response / witness-semantic verifier, not a live schedule → source → quote runtime.
- A fresh compare of #1313 and #1320 shows they are divergent siblings from #1302: common ancestor `5e0ef0e86d1d2e649387bf93c5d717ca6c8ec08e`, #1320 is 29 commits ahead and 22 behind #1313. #1320 does **not** contain #1313's SHA-pinned runtime rights gate and stricter HTTP response URL/redirect-history checks. Do not use or merge #1320 as if it authorizes provider access; it needs a reviewed restack/integration after the shared parent chain.

### Fresh read-only pre-match Supabase check

A SELECT-only query against `public.odds_snapshots` read league, event identity and timestamps only; it did not select prices, scores or outcomes:

- 3,966 total rows;
- 3,915 strict pre-match rows satisfying `snapshot_time_utc < created_at < commence_time_utc`;
- 327 distinct strict pre-match events;
- 0 future strict pre-match quote rows or events.
- A separate future-calendar-only query against `public.matches` returned no rows. It selected only league, season, date, time and team names.

The latest Serie A snapshot remains 2026-10-13 14:48:53 UTC. This is a current database check, not a new quote capture.

### Current provider-docs clarification

The official StrikerAPI docs refreshed on 2026-12-31 list `get_game` at 5 credits per match (up to 10 IDs per HTTP request, but each match is billed), `list_games` at 2 credits, `get_team_stats` at 5 credits, `get_data_status` at 1 credit, and `get_line_at_time` at 5 credits. `get_team_stats` is a season-wide average over final league and cup matches, not a target-time snapshot. The Usage Rights page permits private storage, research, backtesting and training one's own models on every plan, but StrikerAPI still does not publish per-dataset upstream source lineage or grant league rights. The project-specific source candidate therefore remains HOLD. No key, API call, estimate-only call, download or credit spend occurred.

The original candidate SHA, 19-feature order, preprocessing, weights, `active_lambda=0`, `shadow_lambda=1`, target-outcome gate 0/30 and HUMAN-MERGE boundary remain unchanged. No main update, merge, production `.pkl` change, Supabase write/DDL, paid request, inference, training, promotion or bet occurred.


### Final corrected exact-head CI — 2026-12-31 03:59 UTC

- Final continuity branch HEAD: `9c8f674609f0b3f8d393f38d7167911c3ba5dcc0`.
- Exact-head push workflow [#52897807642](https://github.com/MaksimBlud/football-ai/actions/runs/52897807642) completed SUCCESS. It checked out the literal SHA above, passed 3 documentation-contract tests and passed the corrected `\.pkl$` production-artifact guard.
- The earlier run on `0914c31c` is superseded; its over-escaped guard was corrected before this final successful run.
- The seven general PR checks remain merge-ref validation, not seven independent exact-head checks. This exact push job is the explicit exact-source-head evidence for the continuity branch.


### 2026-12-31 provider feature-fit clarification

- The current official `get_team_stats` documentation says its returned averages cover every final match in the season, including league and cup stages. The endpoint exposes no `stage` filter; it costs 5 credits per call and is included only within the account's available Free-plan balance. It is therefore **not a drop-in source** for the original V2 league-only rolling features.
- A future research adapter would need to reconstruct the frozen inputs from exact `list_games(stage=league)` fixture identities and per-match `get_game` details, then prove the original 19-feature semantics, card treatment, as-of cut and source-before-quote order. This remains blocked by the project-specific upstream-rights/feature-completeness HOLD; no endpoint was called and no credit was spent.
- Current public references: https://strikerapi.com/docs/get-team-stats and https://strikerapi.com/docs/list-games.


### 2026-12-31 — get_game payload and frozen 19-feature coverage boundary

- The official [StrikerAPI get_game reference](https://strikerapi.com/docs/get-game) was rechecked on 2026-12-31. One response contains match metadata including score/result, both teams' box-score statistics, player lines, key events and an odds array. The endpoint costs 5 credits per held match; `game_ids` can batch up to 10 IDs in one HTTP request, but every held match is billed separately. No call or credit spend was performed.
- In the Draft [#1288](https://github.com/MaksimBlud/football-ai/pull/1288) branch, `serie_a_v2_strikerapi_history_adapter.py` consumes only the already-validated match identity/metadata and home/away `team_stats` projection. It derives historical `FTR` from the two team-goal totals rather than copying the provider's `game.result`, and maps corners. It does not pass provider odds, player rows or key-event rows into the original V2 history frame.
- The adapter deliberately sets the original `HY`, `AY`, `HR`, `AR` columns to `None`. Its tests explicitly verify that provider card totals are not consumed and that the source currently supplies **15 core features plus four missing card features**. The frozen feature manifest then uses the original frozen imputer medians and labels the result `PARTIAL_MEDIAN_IMPUTATION`. This is a 19-column manifest, **not** evidence that all 19 inputs were independently observed from the source.
- The public `get_game` example contains `team_stats[].red_cards`, but the formal response-field list does not enumerate that field. More importantly, second-yellow versus direct-red semantics and equivalence to the original Football-Data `HY/AY/HR/AR` columns are not established. Do not map card fields, substitute zero, or change the frozen imputer without cross-source semantic and coverage evidence.

- The official [StrikerAPI get_events reference](https://strikerapi.com/docs/get-events) was also checked on 2026-12-31. `get_events(kind=cards)` costs 10 credits per match, but its public response schema exposes only a generic `events[].type` string; it does not enumerate yellow-card, direct-red or second-yellow event semantics. The documentation contains no yellow-card taxonomy to validate against the original `HY/AY/HR/AR` columns. Therefore `get_events` is not currently a proven free or semantically equivalent workaround for the four missing card inputs. No request or credit spend was performed.
- The `get_game` response also contains historical score/result and odds fields. Only the validated prior-date team-stat projection may feed the frozen history builder; the raw response must remain owner-only and private. StrikerAPI odds are not the original market anchor and must never replace the project's saved/de-vigged market (`active_lambda=0`).
- Exact current #1288 HEAD `03d31b67a61ea75985fdf4b54014142b0cb340f6` has three successful PR workflows and two successful push workflows: [exact-head PR #52905063348](https://github.com/MaksimBlud/football-ai/actions/runs/52905063348), [verified source-bundle PR #52905063376](https://github.com/MaksimBlud/football-ai/actions/runs/52905063376), [private-capture PR #52905063330](https://github.com/MaksimBlud/football-ai/actions/runs/52905063330), [exact-head Push #52905057602](https://github.com/MaksimBlud/football-ai/actions/runs/52905057602), and [source-bundle Push #52905057637](https://github.com/MaksimBlud/football-ai/actions/runs/52905057637). Exact-head and source-bundle jobs each passed **78 tests**; private-capture passed **29 tests**. All exact-head logs verified the current SHA and passed the no-production-`.pkl` guard. These are synthetic/offline validations only. #1288 remains Draft and stacked on #1286; it is not main and has not run a live provider request. The research plan now explicitly supersedes its earlier 881-credit/two-period scenario with the 1,882-credit/four-free-period 8/8/8/6 batch plan required by independent 24-hour source freshness.
- No source, card mapping, feature order, imputer, scaler, weight, lambda, production artifact, evaluation gate or main state was changed. The 30-primary-completed-event evaluation gate remains closed.


## 2026-12-31 05:57 UTC — diagnostic-only card evidence and fresh runtime check

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The `PROJECT_CONTINUITY.md` file on main is still the older 2026-10-18 snapshot (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`); the newer continuity is only on this open PR #1225 branch. No main update or merge was performed.
- Updated the stacked Draft [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288), current exact HEAD `602a623c5b8d26580363e9ba2ad4477279203c29`. The offline prequote validator now preserves provider home/away yellow/red totals in a separate `provider_card_diagnostics` projection, with `semantics_equivalent_to_football_data=false` and `feature_input_used=false`. The model-facing `team_stats.yellow_cards/red_cards` remain null, so the original `HY/AY/HR/AR` inputs remain unobserved and the frozen imputer is unchanged.
- Exact-head push [#52912097142](https://github.com/MaksimBlud/football-ai/actions/runs/52912097142) and source-bundle [#52912097165](https://github.com/MaksimBlud/football-ai/actions/runs/52912097165) both completed SUCCESS. Each checked out and verified the literal HEAD above, passed **339 tests across 9 suites**, and passed frozen-candidate / production-artifact immutability guards. This is synthetic/offline validation only; no provider request, key use or credit spend occurred.
- Public semantic boundary: Football-Data's official [notes.txt](https://www.football-data.co.uk/notes.txt) defines `HY/AY/HR/AR` and says English/Scottish yellow totals omit the first yellow on a second-yellow dismissal, while European games count that yellow plus the red. StrikerAPI's [get_game](https://strikerapi.com/docs/get-game) example exposes yellow/red totals, but its formal field list does not document `red_cards` or second-yellow counting; [get_events](https://strikerapi.com/docs/get-events) exposes a generic `events[].type` without a card taxonomy. Provider card totals therefore remain diagnostic-only until a paired historical-fixture parity audit is possible. No card field was mapped to V2.
- The 1,882-credit / four-period scenario in #1288 remains a synthetic planner case, not a verified account entitlement or complete live 30-event budget. The direct-main #1241 continuity correction remains authoritative: account anniversary, eligibility and remaining balance are unknown, and no free-period reset can be assumed. No live call or credit spend occurred.
- Fresh main schedule-run recheck found no V2 schedule run newer than the 2026-12-30 runs: Source Capture [#52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), Free Diagnostic [#52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625), Original Forward [#52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615), and Current-Form Forward [#52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417). The source run reported 10 historical CSVs plus 160 prior-day current-season rows, but it used the main parser that reads the full CSV before filtering and archives raw bytes; those rows are not admissible proof of outcome-blind capture. The diagnostic and both forward runs reported zero saved quotes / zero new previews or forecasts. No target outcomes were read or scored by this audit; the scheduled source-capture parser itself reads the full CSV before filtering, so that run is not certified outcome-blind. No paid calls or Supabase writes occurred.
- Fresh read-only Supabase pre-match timestamp query: 3,966 odds snapshots, 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`, 327 distinct strict events, and zero future strict snapshots/events. The separate schedule-only query on `public.matches` returned zero today-or-future fixture rows. No price, score, result or settlement columns were selected.
- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open with 8/8 PR validations; it has not been merged, so the current-main scheduled live-workflow risk remains. #1313 remains an open rights-gate chain with manifest HOLD; #1320 remains a separate Draft offline witness branch and does not inherit #1313's runtime gate. No PR was merged.
- Original candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19-feature order, preprocessing, weights, `active_lambda=0`, `shadow_lambda=1`, production artifacts and the 30-primary-completed-event evaluation gate remain unchanged. No V2 inference, training, Brier/LogLoss comparison, promotion or betting claim is made; prospective evaluation remains 0/30.


## 2026-12-31 06:56 UTC — OpenPlay historical candidate audit and current-state recheck

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` is still the older 2026-10-18 snapshot; this updated continuity remains on open PR #1225 only. No main update or merge occurred.
- Added [PR #1321](https://github.com/MaksimBlud/football-ai/pull/1321), now Ready for Review and mergeable, exact HEAD `a6b31ced81d875c2a4c5709ec64094b61c4d83a6`. It is a read-only OpenPlay historical-source qualification audit, not an integration.
- OpenPlay's publisher README declares CC-BY 4.0 and documents Serie A coverage through 2025/26: 4,561 matches played, 4,549 with event data (99.74%). The snapshot is not a live feed and excludes 2026/27. The data dictionary lists team-match goals, corners, yellow cards, second yellows and straight reds, but says event-derived stats can differ from other published sources. The publisher does not name upstream source rights; the inspected README is under `lmmaster/openplay`, while the Python reader defaults to `nlbair/openplay`. Canonical release identity and upstream rights remain unverified. Published SHA-256 files were not downloaded or verified. Exact mapping to original `HY/AY/HR/AR` remains unproven. No source was integrated.
- PR #1321 exact-head dedicated offline Push [#52919414273](https://github.com/MaksimBlud/football-ai/actions/runs/52919414273) and PR [#52919421346](https://github.com/MaksimBlud/football-ai/actions/runs/52919421346) both SUCCESS; each checked out exact HEAD `a6b31ced81d875c2a4c5709ec64094b61c4d83a6`, passed 8 offline tests, and passed frozen candidate/protocol and production `.pkl` guards. All 8 exact-HEAD PR check runs completed SUCCESS, including targeted research, Serie A, Bundesliga, Ligue 1, Eredivisie and Product validations. PR remains unmerged; HUMAN-MERGE only.
- Fresh read-only Supabase pre-match timestamp recheck used `event_id` (not `match_id`): 3,966 total odds snapshots; 3,915 strict rows satisfying `snapshot_time_utc < created_at < commence_time_utc`; 327 distinct events; latest strict snapshot `2026-10-13 14:48:53.04262 UTC`; latest strict kickoff `2026-10-25 19:45:00 UTC`; zero future strict rows/events. A separate calendar-only query on `public.matches` returned 3,973 rows, latest `match_date=2026-12-29`, and zero rows dated 2026-12-31 or later. No odds prices, scores, results or settlement columns were selected.
- Main's latest V2 scheduled run remains Current-Form Forward [#52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417), 2026-12-30 16:06 UTC; no newer V2 scheduled run was found. The four latest V2 main runs remain #52757254420, #52766785625, #52786161615 and #52787742417. The current main source-capture parser still parses the full CSV before filtering and archives raw bytes; therefore its scheduled run cannot be certified outcome-blind from code. I did not inspect that artifact or any 2026/27 target outcomes. Treat the current-main path as a safety blocker until the root hold and outcome-blind parser chain are manually merged and exact-head verified.
- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, with 8 PR checks plus 1 push check all SUCCESS; it is mergeable but has not been merged. #1304/#1308/#1312 remain stacked source-first/outcome-blind/clock-guard work, not main.
- The Dec-30 Source Capture log self-reports `target_outcomes_read=false`, but this is not accepted as proof: main code calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering. The artifact was not opened and no outcome values were inspected here; outcome-blindness of that main run is unverified. The exact #1308 branch instead parses the date prefix and skips same-day/future row tails before full-row parsing; its current exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa` has 135/135 tests in PR and Push CI, but is not on main.

- Schedule-preservation audit of all six files changed by #1119: existing cron trigger blocks are unchanged in the five workflows that already had schedules; the shadow-test workflow had no schedule and only gains push/PR validation triggers. No schedule, cron cadence or other agent setting is changed by the root-hold PR.
- No OpenPlay dataset download, no StrikerAPI or other provider call, no Supabase write/DDL, no target-outcome inspection, no model inference/training/refit, no candidate/protocol/weight/imputer/threshold or production artifact change. Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, ordered 19 features unchanged, `active_lambda=0`, `shadow_lambda=1`; prospective outcome gate remains 0/30. No Brier/LogLoss comparison or superiority claim.


## 2026-12-31 07:04 UTC — OpenPlay release endpoint and coverage reconciliation (supersedes earlier #1321 checkpoint)

- Updated [PR #1321](https://github.com/MaksimBlud/football-ai/pull/1321) exact HEAD is now `06c44b5efa417b8ef9c36300ed2fcfc499b658b2`. Dedicated offline audit Push [#52920341122](https://github.com/MaksimBlud/football-ai/actions/runs/52920341122) and exact-head PR [#52920347611](https://github.com/MaksimBlud/football-ai/actions/runs/52920347611) both SUCCESS; each ran 11 offline tests and frozen candidate/protocol plus production `.pkl` guards. All 8 check runs on this exact HEAD completed SUCCESS; both dedicated offline Push and PR runs passed 11 tests, and all general PR validations passed. PR remains Ready for Review, mergeable, unmerged.
- New release availability blocker: the OpenPlay Python reader defaults to `nlbair/openplay`, whose GitHub repository lookup returns 404. The inspected `lmmaster/openplay` repository exists, but its GitHub releases list is empty and release tag `data-v0.1.0` lookup returns 404. Its repository metadata reports SPDX `NOASSERTION` while the README declares CC-BY 4.0. No `OPENPLAY_REPO` override, release asset request or dataset download was made. The documented reader path is not currently usable; maintainer must supply the canonical release location/tag and clarify upstream rights.
- New coverage reconciliation blocker: OpenPlay README reports 26,575 total matches played / 26,536 with event data; the file list reports 26,547 rows in `matches.parquet` and 53,094 in `team_match_stats.parquet`. The 11-row match-table/event-coverage difference and 28-row played/match-table difference require reconciliation before feature ingestion. The data dictionary says `known_gaps.csv` includes home/away scores; it was not downloaded or opened.
- The Serie A-specific README coverage remains 4,561 played / 4,549 with event data (99.74%), through 2025/26 only. Exact card mapping to frozen `HY/AY/HR/AR` remains unverified. OpenPlay remains HOLD and is not integrated.


## 2026-12-31 09:50 UTC — fresh main, actual V2 run logs, pre-match-only Supabase and source-candidate recheck

This checkpoint supersedes earlier runtime counts only where explicitly stated. All database reads below are metadata/timestamp-only; no odds prices, score/result columns, settlements or protected 2026/27 target outcomes were selected.

### Fresh main and current V2 workflow state

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains the 2026-10-18 snapshot, blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This continuity update is still only on open PR #1225.
- The four main V2 workflows are reported `active` by GitHub: Current-Form Source Capture, Current-Form Forward-Only Preview, Original Forward-Only Preview and Free Real-Quote Diagnostic. Their current main workflow files retain the daily schedules. The source-capture workflow blob is `9722416862b42d55ff7181003353c39620f23cf2`.
- The current main source-capture implementation still parses the whole current-season CSV with `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering. The `target_outcomes_read=false` field in its run manifest is therefore not accepted as proof of byte-level outcome blindness. The artifact was not downloaded or opened. The correction remains in #1308, not main.
- The current main branch metadata reports `protected=false`. HUMAN-MERGE remains a procedural constraint and is not enforced by branch protection. No branch protection or repository setting was changed.
- No later run of these four V2 workflows was present in the fetched main-SHA scheduled-run window after the 2026-12-30 sequence below. Workflow metadata still reports them active; no manual dispatch was made.

### Actual main V2 scheduled run logs — 2026-12-30

- [Current-Form Source Capture #52757254420](https://github.com/MaksimBlud/football-ai/actions/runs/52757254420), 13:12–13:13 UTC: successful. Log reports 19 tests passed, 10 historical files plus 160 prior-day current-season rows (11 source files total), frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, artifact #18244211061 and ZIP SHA-256 `4c673756a693963e041400d1068a45a26efdd94b7ecda82bdfc8910d4854409f`. Because the main parser reads the full CSV before filtering, the run is not certified outcome-blind. The artifact was not opened.
- [Free Real-Quote Diagnostic #52766785625](https://github.com/MaksimBlud/football-ai/actions/runs/52766785625), 14:09–14:10 UTC: successful, 53 tests, 3,800 historical rows, zero quoted fixtures and zero paid-provider requests.
- [Original Forward-Only #52786161615](https://github.com/MaksimBlud/football-ai/actions/runs/52786161615), 15:57–15:58 UTC: successful, 71 tests, verified the earlier source archive attestation (10 historical files / 3,800 rows), but `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`.
- [Current-Form Forward-Only #52787742417](https://github.com/MaksimBlud/football-ai/actions/runs/52787742417), 16:06–16:07 UTC: successful, 53 tests, verified source artifact #18244211061 and its ZIP SHA; 160 current-season rows and 3,960 combined historical/current rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read or scored.
- The source-capture log field `completed_primary_events=160` is the current-form feature-input metadata count. It is **not** the separate preregistered primary outcome-evaluation gate, which remains 0/30. No Brier/LogLoss was calculated.

### Fresh read-only Supabase evidence

- Global `public.odds_snapshots`: 3,966 rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 327 distinct events; 0 future strict pre-match rows. Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- Serie A only: 625 snapshot rows, 620 strict pre-match rows, 63 distinct events with strict rows, 0 future strict rows; latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- Correction to the first metadata query: filtering only the literal season string `2026/2027` missed leagues whose season is stored as `2026-2027`. A follow-up metadata-only query using `season ILIKE '2026%'` found 163 Serie A fixture identities (2026-08-22 through 2026-12-20), 186 EPL, 136 Bundesliga, 158 Eredivisie, 177 La Liga, 131 Ligue 1, 138 Primeira Liga and 8 RPL. Only league, season, match date and team identities were selected; no score/result columns were read.
- The 160 prior-day current-season rows reported by Source Capture #52757254420 differ by three from the 163 Serie A identities in `public.league_finished_results`. No raw identity reconciliation was performed, so no claim is made about which fixtures differ. The separate `public.matches` table's 2026/27 season summary contains EPL metadata only (180 rows); it is not the source of the 163 Serie A identities.
- No Supabase write or DDL occurred.

### Fresh Football Charts official-documentation recheck — 2026-12-31

The official pages were re-read; no account, key, API call, dataset download or estimate-only request was made.

- The free key gives current and previous seasons, results, fixtures, tables and third-party model probabilities (200 requests/day after email confirmation; 25/day without a key). It is described for personal projects/research with attribution. The free tier does not include per-match statistics or market odds. See https://www.football-charts.com/developers and https://www.football-charts.com/football-api-pricing.
- The paid match-statistics page lists 17 per-team statistics, but the Italy Serie A row shows coverage only from 2015/16 through 2022/23 (3,959 of 3,960 matches). This is not current 2025/26 or 2026/27 Serie A coverage. The same page says red cards are present in only 46,309 of 178,378 matches from 2020 onward (26%); null must not be treated as zero. See https://www.football-charts.com/match-statistics.
- The separate CC-BY 4.0 open snapshot is a results/goal-minute dataset through 2026-07, not a current-season per-match corners/cards feed. The provider's free probabilities are its own model output, not the saved/de-vigged bookmaker market required by the original V2 comparator. They must not be substituted for the market anchor.
- Existing Draft [PR #1147](https://github.com/MaksimBlud/football-ai/pull/1147) already audits the Football Charts free-tier 9/19-vs-10/19 mapping, so no duplicate source-audit PR was created. Its base is an older branch, GitHub reports it non-mergeable, and it remains outside main. The new 2026-12-31 coverage details above do not clear the source.
- Decision remains `HOLD_INSUFFICIENT_FREE_FEATURE_COVERAGE`; no source integration, inference or feature calculation is authorized.

### Current exact-head PR and dependency status

- [PR #1321](https://github.com/MaksimBlud/football-ai/pull/1321) is open, non-Draft and mergeable at HEAD `f85e4944fc7a60f4735cef6437420e1783043463`. Dedicated offline audit Push [#52921034838](https://github.com/MaksimBlud/football-ai/actions/runs/52921034838) and PR [#52921037268](https://github.com/MaksimBlud/football-ai/actions/runs/52921037268) both checked this exact SHA, ran 11 offline tests and passed frozen candidate/protocol and production `.pkl` guards. Six other repository PR validations also passed on this exact PR head. This is an OpenPlay source qualification audit only; no dataset download or integration.
- Root hold [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at `e443383c517fcde8176b9d2bf033c47bf646aa07`; eight PR validations and its exact-head Push check passed. It is still not in main.
- Source/forward chain: #1304 (base #1119) exact-head PR and Push checks succeeded; #1308 (base #1119) exact-head PR and Push checks succeeded; #1312 (child of #1308) exact-head PR and Push checks succeeded. None is in main. #1313 remains a separate StrikerAPI runtime-rights gate with manifest HOLD; #1320 is a separate offline schedule-witness branch and does not inherit #1313's runtime gate. Do not treat either as live authorization.
- #1147 remains Draft and non-mergeable on its older parent branch; it is not a direct-main integration candidate. #657, #659 and #660 remain already merged and were not duplicated.

### Supabase security observation — no remediation applied

The current public-schema table inspection reports RLS disabled on five tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger` and `public.epl_ai_market_pair_ledger`. Supabase classifies this as critical exposure to `anon` and `authenticated` roles. No DDL or policy change was made because enabling RLS without designed policies can block legitimate access. This is a separate project-security issue, not a V2 model change.

### Frozen invariants and safety

Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, original scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED and the 30-primary-completed-event outcome-read gate 0/30 remain unchanged. No target outcomes, scores, settlement, odds prices, source artifact bytes or protected 2026/27 result fields were opened. No paid/free provider request, inference, training/refit, production `.pkl` change, Supabase write/DDL, main update, merge or schedule/other-agent setting change occurred.


## 2026-12-31 10:00 UTC — source-rights corrections, exact-head CI and runtime chronology

This follow-up supersedes earlier source-rights wording only where stated. No source account/key, API request, dataset download or protected result access occurred.

### Soccer Data — existing PR #979 refreshed, no duplicate PR created

- [PR #979](https://github.com/MaksimBlud/football-ai/pull/979) remains Draft, open, direct-main and mergeable. Updated exact HEAD: `6410cb904ba15dfbc30fa016d1bead6ea0eae2e2`.
- Exact-head check-runs: **10/10 SUCCESS** (6 general repository PR validations plus 2 Python-version source-audit checks on Push and 2 on PR). The dedicated offline audit ran **7 tests** on Python 3.11 and **7 tests** on Python 3.12 for both Push and PR events. No provider API call, key, account or data download.
- Official Terms last updated 2026-12-14 now permit storing data in the user's own systems and publishing derived analysis/model outputs while the account is open. After a paid plan ends, previously received data may continue to be used while the account remains open; account closure or end of Terms ends the licence. Raw-data redistribution remains prohibited.
- The official 2026-12-14 research guide explicitly discusses machine-learning analysis and retention after subscription cancellation. This supersedes the older #979 wording that model use and post-subscription retention were not addressed. It does **not** establish upstream provider rights or retention after account closure.
- The Terms say a Free plan exists, but current public pricing/rate-limit tables list only Pro/Growth/Business. The earlier **50 requests/day** and **current-season-only** Free-plan claims are not corroborated by the current public tables. The pricing page says all plans have the same statistics endpoints, while the exact Free quota/entitlement remains ambiguous. The 5-minute Free cache is documented.
- Match-stats schema includes corner kicks, yellow cards and red cards; null is not zero. Coverage is competition/season-specific and the public coverage page does not authenticate exact Serie A 2026/27 field coverage. No source-observation or per-field correction timestamp is documented.
- Decision remains `HOLD_NO_INTEGRATION`: no API request or feature calculation until Free-plan limits, exact Serie A 2026/27 field coverage and upstream rights/provenance are established and an owner-authorized minimal response test is permitted.

### Football Charts — existing PR #1147 refreshed

- [PR #1147](https://github.com/MaksimBlud/football-ai/pull/1147) remains Draft and open on older base `5dfffb2336a2215762268e174ef78bf6397f7ebf`; GitHub reports it non-mergeable. It is not a direct-main integration candidate.
- Updated exact HEAD: `b7b0ffee4d6e5cbb3263b88b7e5c234526cec8d2`; dedicated offline Push [#52943649610](https://github.com/MaksimBlud/football-ai/actions/runs/52943649610) checked this exact SHA and passed **9 tests**.
- The official Terms of Sale were updated 2026-12-29 and explicitly allow free private research, local response storage with no time limit, private-model training and combining with other data. Raw API responses/substantial extracts cannot be redistributed; upstream third-party restrictions are not guaranteed. This supersedes earlier #1147 wording that private retention and model training were not explicit.
- The source still does not meet the V2 input requirement: the free API has no per-match team statistics or bookmaker odds; the official Serie A match-statistics coverage table currently lists 2015/16–2022/23 only (3,959/3,960 matches), not 2025/26 or 2026/27. The provider's probabilities are not the bookmaker-market anchor. Global red-card field coverage is only 46,309/178,378 matches from 2020 onward (~26%); null is not zero.
- Decision remains HOLD; no account, key, API call or data download.

### Exact main source-before-quote code review

- Main Source Capture still parses the full current-season CSV before filtering; it is not certified outcome-blind. #1308 remains the candidate byte-prefix parser fix, not main.
- #1304's branch now selects and verifies the earlier source archive before quote retrieval. In the quote loop it requires both archive creation and parent source-workflow completion to be strictly earlier than the saved quote snapshot, and the quote snapshot to be strictly before kickoff. The archive's exact bytes are checked against the GitHub artifact SHA before any diagnostic feature construction.
- #1308's current-season reader validates the date prefix before decoding/tokenizing the rest of a same-day/future row; only prior-day rows are fully parsed into the filtered archive. #1312 adds fixture identity and clock guards and the current-form forward reader verifies the filtered source manifest before use.
- #1304, #1308 and #1312 all remain outside main and in the dependency chain under #1119. Their exact-head PR and Push checks were re-read and are successful; this is not main runtime proof.

### Fresh pre-match-only Supabase correction

- The metadata-only `public.league_finished_results` query must use `season ILIKE '2026%'`: league season strings are not uniform. It returns **163 Serie A** fixture identities (2026-08-22 through 2026-12-20), plus other league rows. An earlier exact `2026/2027` filter matched only EPL and was insufficient.
- Main Source Capture #52757254420 reported 160 prior-day current-season rows. Difference from the 163 Supabase Serie A identities is three; no raw identity reconciliation was performed and no score/result columns were selected.
- Serie A `public.odds_snapshots`: 625 rows, 620 strict `snapshot_time_utc < created_at < commence_time_utc`, 63 distinct events, zero future strict rows. Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- No odds values, score/result fields, settlement or target outcomes were read. No Supabase write/DDL.

### Documentation PR #1225 exact-head result

- [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225) current exact HEAD: `f9a99fde68dd26ece6bc40b46453cb62edabf254`, open/non-Draft/mergeable.
- Exact-head Push [#52943460488](https://github.com/MaksimBlud/football-ai/actions/runs/52943460488) passed **5 documentation tests**, verified the exact SHA and passed the production `.pkl` diff guard.
- All **8/8** exact-head PR validations passed on the same SHA.
- The checkpoint includes the season-key correction above, current source-rights findings and the RLS warning. This is documentation only; main remains unchanged.

### Other current exact-head state

- Root hold [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119): HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; 8/8 PR checks and exact-head Push validation successful; still open, not merged. Main branch metadata still reports `protected=false`.
- OpenPlay audit [PR #1321](https://github.com/MaksimBlud/football-ai/pull/1321): HEAD `f85e4944fc7a60f4735cef6437420e1783043463`; 11 offline tests, dedicated Push and PR checks successful, plus six repository PR validations. Open, non-Draft, mergeable.
- Football Charts #1147 is not merged; Soccer Data #979 is Draft; no source is integrated.
- The original frozen candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with exactly 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability FAILED. The separate prospective primary outcome-read gate remains 0/30; no Brier/LogLoss or superiority claim is available.

### Public-table RLS observation — no remediation applied

Public-schema inspection still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger` and `public.epl_ai_market_pair_ledger`. No DDL or policy change was made; enabling RLS without designed policies can block legitimate access. This remains a separate project-security issue.

No main update, merge, production model change, paid provider call, API request, Supabase write/DDL, target-outcome read, schedule change or other-agent setting change occurred.


## 2026-12-31 10:05 UTC — Soccer Data free-tier scope corrected from current official pages

This correction supersedes the earlier 10:00 checkpoint's wording that the Free statistics entitlement/quota was ambiguous.

- Current official Soccer Data Terms (updated 2026-12-14) and developer page state: Free key = **200 requests/day after email confirmation, 100 before**, current and previous seasons, results, fixtures, tables, public model probabilities/projections. Paid keys add per-match statistics and closing odds. Free therefore does **not** provide per-match corners/cards/statistics or bookmaker odds. The older 50/day/current-season-only description was stale.
- At most **9/19** frozen V2 inputs are potentially derivable from Free results (points/goals); **10/19** corner/card inputs are unavailable. Free provider probabilities are not the saved/de-vigged bookmaker-market anchor. This source is not a complete free V2 input source.
- The official 2026-12-14 research guide explicitly permits machine-learning analysis of data received during a paid subscription and retention after subscription cancellation while the account remains open. The Terms permit derived model outputs and local storage while the account is open; account closure ends the licence and raw data cannot be redistributed. Upstream provider identity/field-level rights and exact Serie A 2026/27 statistics coverage remain unverified.
- Existing [PR #979](https://github.com/MaksimBlud/football-ai/pull/979) was corrected; current HEAD `ddd0e51fd490f7b83225b8fae3b5ca67764ffc6b`, **10/10 exact-head checks SUCCESS**, including both Python 3.11 and 3.12 offline source-rights tests (7 tests each), six general PR validations, and exact-head Push. PR remains Draft, open and mergeable. No API call, account/key or download.
- No new source-audit PR was created; #979 was updated in place. Decision remains HOLD_NO_INTEGRATION for original V2 because the Free tier lacks 10 required features and no paid source is authorized.

No main update, merge, production model change, Supabase write/DDL, paid request or protected outcome read occurred.


## 2026-12-31 10:06 UTC — latest continuity PR head status

- [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225) current HEAD is `080918f41eb6ac6c44bfe5dc10471417e3497c52`; main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Exact-head continuity Push [#52944937933](https://github.com/MaksimBlud/football-ai/actions/runs/52944937933) passed 5 documentation tests, verified the exact SHA and passed the production `.pkl` diff guard.
- The full PR validation matrix on this new HEAD has 3/8 SUCCESS and 5/8 still in progress at the time of this checkpoint; no failures reported. Earlier 8/8 success was on prior HEAD `0319a4c` and is not substituted for this new SHA.
- PR remains open, non-Draft and mergeable. HUMAN-MERGE only; no main update or merge.


## 2026-12-31 10:08 UTC — Soccer Data Free statistics entitlement nuance corrected

This correction supersedes the 10:05 checkpoint's claim that Free definitely lacks per-match statistics and therefore can only supply 9/19 V2 inputs.

- The current Soccer Data Terms confirm that a Free plan exists. The current pricing page says every plan has the same team/player statistics endpoints. Read together, this **implies** Free-key access to match-statistics endpoints, but no actual Free response has been tested. The match-stats schema documents corners, yellow cards and red cards; the coverage endpoint reports competition/season coverage.
- The current public pricing/rate-limit tables omit the Free daily quota and history range. The earlier 50 requests/day and current-season-only claims are not corroborated. Do not budget against them.
- Odds endpoints require Pro, Growth or Business, so Free cannot supply the bookmaker-market anchor. If Free match-stat access works and Serie A 2026/27 coverage plus card semantics/missingness are complete, the source could potentially supply all 19 frozen V2 inputs. This is a promising candidate, not an approved source.
- Existing [PR #979](https://github.com/MaksimBlud/football-ai/pull/979) was corrected again in place. New HEAD `3c57131bb978c7a522d4058778ba6e28e486af39`; its two exact-head offline Python 3.11/3.12 checks are queued at this checkpoint. Earlier HEAD `ddd0e51` passed 10/10, but that result does not certify the new SHA. PR remains Draft/open/mergeable. No API key, account or provider request was made.
- Required next proof is an owner-authorized minimal Free-key response plus coverage response, with exact bytes, `X-Cache`/`X-Cache-Age`, quota headers, local UTC receipt time, SHA-256, source-before-quote chronology, and field-level checks for corners/yellow/red (including second-yellow semantics). No paid plan or odds request.

No main update, merge, production model change, Supabase write/DDL or protected outcome read occurred.


## 2026-12-31 10:10 UTC — latest exact-head CI progress

- [PR #979](https://github.com/MaksimBlud/football-ai/pull/979), HEAD `3c57131bb978c7a522d4058778ba6e28e486af39`: the dedicated offline source-rights tests passed on Python 3.11 and 3.12 for both Push and PR (**7 tests per run**). Five of six general PR validations passed; the targeted research suite remains in progress. No failures reported. Draft/HOLD.
- [PR #1225](https://github.com/MaksimBlud/football-ai/pull/1225), HEAD `827c2c79c76708700e356d401fcf6d813ef1fd55`: exact-head continuity Push passed 5 documentation tests and the production `.pkl` diff guard. The PR validation matrix is 4/8 SUCCESS and 4/8 in progress, with no failures reported. This SHA is not yet fully PR-CI certified.
- Both branches remain separate from main. No merge or main change.


## 2026-12-31 10:53 UTC — source-rights contradiction and cross-provider contamination corrected

The latest Soccer Data audit supersedes the 10:08 and 10:10 notes above:

- `soccer-data.co` Terms say a new account starts on Free and Free costs $0; however its current pricing page lists only Pro, Growth and Business, and its About FAQ explicitly says “No” to a free plan. The listed-plan statement that all plans include statistics does not establish Free endpoint entitlement. Free match-stat access, quota and history are **not established**. Keep source HOLD_NO_INTEGRATION.
- The separate `soccerdataapi.com` service identifies Sports API LLC / Soccerdata API under its own 2023-09-01 Terms. Its current site says it moved to StatPal and existing customers may use the old API only until 2027-01-01. Its 75 requests/day and seven-year historical-data claims are not evidence about `soccer-data.co` and do not transfer.
- The #979 machine-readable manifest contained fields matching the separate Football Charts audit #1147 (100/200 requests/day, current-and-previous seasons, public model probabilities and paid match-stat add-ons). This was cross-provider contamination. The fields were removed and tests now assert the Free-plan contradiction, legacy-domain separation and absence of Football Charts fields.
- [PR #979](https://github.com/MaksimBlud/football-ai/pull/979) is at HEAD `923b811f8f46bbc1b762d24d47f2ebbf42f8c618`. Exact branch Push [#52951452335](https://github.com/MaksimBlud/football-ai/actions/runs/52951452335) passed the exact checkout, 9 tests on Python 3.11 and 3.12, and the production `.pkl` diff guard. Dedicated source-audit PR run [#52951459353](https://github.com/MaksimBlud/football-ai/actions/runs/52951459353) and all seven general PR validations [Research #52951459320](https://github.com/MaksimBlud/football-ai/actions/runs/52951459320), [Serie A #52951459322](https://github.com/MaksimBlud/football-ai/actions/runs/52951459322), [Product #52951459345](https://github.com/MaksimBlud/football-ai/actions/runs/52951459345), [Ligue 1 #52951459354](https://github.com/MaksimBlud/football-ai/actions/runs/52951459354), [Bundesliga #52951459359](https://github.com/MaksimBlud/football-ai/actions/runs/52951459359), and [Eredivisie #52951459382](https://github.com/MaksimBlud/football-ai/actions/runs/52951459382) all completed SUCCESS. The PR remains Draft/HOLD and unmerged.
- No account/key, API request, data download, feature calculation, inference, protected outcome read, Supabase access/write/DDL, paid request or production model change occurred.



## 2026-12-31 10:58 UTC — final provider audit, current V2 chain and pre-match recheck

### Soccer Data source audit supersession

- [PR #979](https://github.com/MaksimBlud/football-ai/pull/979) final HEAD is `100f2cb51cba0b020e1e574dd3110288320eb9e7`; this supersedes `923b811f`.
- The `soccer-data.co` Terms say Free exists, but pricing lists only paid Pro/Growth/Business and the About FAQ says “No” to a free plan. Free match-stat access, quota and history remain unestablished. The manifest now sets Free stats entitlement and the stale generic `all_stats_endpoints_claimed` flag to false, and keeps unknown fields null.
- The separate `soccerdataapi.com` / Sports API LLC service says it moved to StatPal and old-account access ends 2027-01-01. Its 75/day and seven-year claims are not transferred to `soccer-data.co`.
- The #979 manifest previously carried Football Charts-specific 100/200 daily requests, current-and-previous seasons and public model probabilities. Those cross-provider fields were removed and pinned by regressions.
- Exact branch Push [#52952041322](https://github.com/MaksimBlud/football-ai/actions/runs/52952041322) — SUCCESS, 9 tests on Python 3.11 and 3.12, exact checkout and production `.pkl` guard. Dedicated source-audit PR [#52952044639](https://github.com/MaksimBlud/football-ai/actions/runs/52952044639) and all seven general PR validations [#52952044653](https://github.com/MaksimBlud/football-ai/actions/runs/52952044653), [#52952044620](https://github.com/MaksimBlud/football-ai/actions/runs/52952044620), [#52952044660](https://github.com/MaksimBlud/football-ai/actions/runs/52952044660), [#52952044663](https://github.com/MaksimBlud/football-ai/actions/runs/52952044663), [#52952044760](https://github.com/MaksimBlud/football-ai/actions/runs/52952044760), [#52952044740](https://github.com/MaksimBlud/football-ai/actions/runs/52952044740) all SUCCESS. #979 remains Draft/HOLD.

### Latest source-bundle and forward-runtime status

- [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) is now at HEAD `602a623c5b8d26580363e9ba2ad4477279203c29`, not the earlier `03d31b67`. Exact-head source-bundle Push [#52912097142](https://github.com/MaksimBlud/football-ai/actions/runs/52912097142) and verified source-bundle Push [#52912097165](https://github.com/MaksimBlud/football-ai/actions/runs/52912097165) passed nine offline test groups (**339 tests total**) and frozen-candidate/production-artifact guards. Private-capture PR [#52912103039](https://github.com/MaksimBlud/football-ai/actions/runs/52912103039) passed 29 tests; the other two dedicated PR checks [#52912103078](https://github.com/MaksimBlud/football-ai/actions/runs/52912103078) and [#52912103044](https://github.com/MaksimBlud/football-ai/actions/runs/52912103044) passed. This remains synthetic/offline; the four card inputs are still unverified/missing and no full 19-feature inference was run. PR is Draft/stacked.
- Fresh main still has the unsafe Original Forward order in `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014`: the saved-quote read is line 278 and archive discovery is line 279. Main therefore still fetches quotes before source archive discovery.
- [PR #1304](https://github.com/MaksimBlud/football-ai/pull/1304), HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, has exact Push and PR dedicated runs SUCCESS with 127 tests each; it moves quote retrieval behind source archive verification but is stacked on root hold #1119.
- [PR #1308](https://github.com/MaksimBlud/football-ai/pull/1308), HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, and [PR #1312](https://github.com/MaksimBlud/football-ai/pull/1312), HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`, retain their successful dedicated exact-head checks (135 and 144 tests respectively). Both are stacked on #1119; none is in main.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, Ready for Review, mergeable, and HUMAN-MERGE only. Its exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07` has 8/8 PR checks plus exact Push SUCCESS. It adds default-deny gating while preserving cron expressions; it has not been merged.

### Read-only pre-match Supabase check

A fresh aggregate selected only rows satisfying `snapshot_time_utc < created_at < commence_time_utc`:

- 3,915 strict pre-match snapshots;
- 327 distinct events;
- latest strict snapshot 2026-10-13 14:48:53 UTC;
- zero strict snapshots/events with future kickoff.

No odds values, scores or outcomes were selected. No Supabase write or DDL occurred.

No main update, merge, production model change, provider API call, paid request, target-outcome read, inference, training/refit or schedule/other-agent setting change occurred. Frozen candidate, original 19-feature order and weights remain unchanged; active lambda remains 0 and shadow lambda 1. The prospective primary outcome-read gate remains 0/30.



## 2026-12-31 11:00 UTC — final continuity PR matrix completion

The 10:59 checkpoint's remaining Research PR Validation has completed SUCCESS. On HEAD `3f0c85420de4fb8fe004441f0429c06dbe1c96bb`, all seven PR validation workflows plus exact-head Push are SUCCESS. Exact-head Push ran five continuity contract tests, verified the exact checkout SHA, and passed the production `.pkl` diff guard. PR #1225 remains open, non-Draft, mergeable and HUMAN-MERGE only; no merge or main update.



## 2026-12-31 12:49 UTC — scheduled-run gap and current pre-match evidence

### Fresh main and continuity state

- Fresh default-branch HEAD remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; its commit timestamp is 2026-12-06 11:05:01 UTC. The main-branch `PROJECT_CONTINUITY.md` still ends with the 2026-10-10 checkpoint. The current continuity and evidence history remains in this open PR branch and its archive parts; this does not update main.
- The four relevant main workflows are reported `active`: Current-Form Source Capture, Free Real-Quote Diagnostic, Original Forward-Only Preview, and Current-Form Forward-Only Preview.
- Their declared UTC schedules are 05:50, 06:13, 08:08, and 08:18 respectively. Fresh Actions run-list queries for 2026-12-31 05:45–05:55, 06:08–06:20, and 08:00–08:20 UTC returned no V2 scheduled run. Therefore no new source artifact, quote receipt, Original Forward result, or Current-Form shadow result is available from today's expected windows. This records absence of a run only; it does not infer a workflow failure or a reason for the missing schedule event.
- The latest known main V2 runtime sequence remains the 2026-12-30 runs #52757254420 (Source Capture), #52766785625 (Free Diagnostic), #52786161615 (Original Forward), and #52787742417 (Current-Form Forward). Their previously recorded zero-quote/zero-forecast results remain unchanged. No artifact from the 2026-12-30 source capture was downloaded or opened.

### Fresh Supabase read-only pre-match metadata

- `public.league_finished_results`, restricted to `league='SERIE_A'`, `season='2026-2027'`, and dates before the database current date, returned **163 unique fixture identities** from 2026-08-22 through 2026-12-20. The query selected only `match_date, home_team, away_team`; it did not select score, result, odds, settlement, or target-outcome fields. `source_updated_at_utc` is null for these rows; `persisted_at_utc` is populated.
- `public.odds_snapshots`, timestamp/league/event metadata only, returned **625 Serie A snapshots**, **620 strict pre-match** snapshots across **63 events**, under `snapshot_time_utc < created_at < commence_time_utc`. The latest strict Serie A snapshot remains `2026-10-13T14:48:53.042620Z`; the latest kickoff among those rows is `2026-10-25T19:45:00Z`; future strict Serie A snapshots: **0**.
- A calendar-only query of `public.matches` for `match_date >= CURRENT_DATE` returned zero fixture metadata rows. No odds values or outcome columns were selected. No Supabase write or DDL occurred.

### Fresh StrikerAPI public documentation recheck

Official pages were re-read on 2026-12-31: [Serie A coverage](https://strikerapi.com/serie-a), [get_game](https://strikerapi.com/docs/get-game), [list_games](https://strikerapi.com/docs/list-games), [get_team_stats](https://strikerapi.com/docs/get-team-stats), [get_events](https://strikerapi.com/docs/get-events), and [get_line_at_time](https://strikerapi.com/docs/get-line-at-time).

- The Serie A page reports 160 matches and 14,775 match events for 2026-27; the free plan is 500 credits/month and covers the latest two seasons. This is provider-published coverage metadata, not a local authenticated response or per-fixture completeness proof.
- Published endpoint prices remain: `list_games` 2 credits/call; `get_game` 5 credits per held match (up to 10 IDs in one HTTP request, still billed per match); `get_team_stats` 5; `get_events` 10; `get_line_at_time` 5.
- `get_team_stats` now documents `last` and `venue` filters, but it returns per-match aggregates, its method includes league and cup stages, it has no documented `stage=league` filter, and its response does not provide the exact points history or corners-against history needed by the original rolling feature builder. It is not a replacement for the existing match-level history adapter.
- The `get_game` example contains team-level `red_cards`, but the formal response-field list still does not document `team_stats[].red_cards`. `get_events[].type` remains an un-enumerated string and no second-yellow counting rule is published. The original Serie A `HY/AY/HR/AR` mapping therefore remains unverified.
- The existing #1288 adapter uses match-level goals/corners for the 15 non-card features and keeps `HY/AY/HR/AR` missing; the original frozen imputer is not changed. The source bundle is not eligible as a complete observed 19-feature cohort until the four card inputs have proven parity. It is offline/private/manual-only; no provider request or credit spend occurred.
- StrikerAPI's `get_game` response can include scores, result, and odds. Any later source parser must read only permitted historical source fields after the applicable feature-input gate and must never inspect target outcomes. The at-time quote receipt remains separate from the original project-saved/de-vigged market: `active_lambda=0` is still the market and `shadow_lambda=1` is research-only. The stale Supabase snapshot history cannot currently supply a fresh market baseline.

### Exact-head PR checks re-read

The following open PR heads were checked directly through their commit check-runs; all listed checks were completed successfully at the exact HEAD shown by the current PR:

- #1119 `e443383c517fcde8176b9d2bf033c47bf646aa07`: 9/9 checks.
- #1225 previous HEAD `422dab5a4543931a591bfa4b7dbc7ccfee1ed494`: 9/9 checks before this documentation update.
- #1294 `3529d645d066575e141bd3695301b8894405c7f0`: 7/7 checks.
- #1304 `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, #1308 `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, and #1312 `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`: 2/2 checks each.
- #1288 `602a623c5b8d26580363e9ba2ad4477279203c29`: 5/5 checks.
- #1310 `2e940d47f70173c31e2cbbeae19dbbcf7cd98bb8`: 8/8 checks.
- #1313 `36baead62cf0e60b7e7fca24c5f22460764a84e3`: 3/3 checks.
- #1320 `53089c7a874fcf09840f4640e744f5c80126d9c9`: 1/1 check.
- #1321 `f85e4944fc7a60f4735cef6437420e1783043463`: 8/8 checks.

All remain open and unmerged. #1288, #1313 and #1320 are stacked on non-main parent branches; their green checks do not make them independently mergeable into main. HUMAN-MERGE remains mandatory. No PR was merged and no main ref was changed.

### Frozen-model and safety state

The original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; the ordered 19-feature contract, original weights, imputer, scaler and production artifacts are unchanged. `active_lambda=0`, `shadow_lambda=1`, historical stability remains FAILED, and the preregistered prospective target-outcome gate remains **0/30**. No target outcomes were read or scored, no V2 inference or training/refit occurred, and no Brier/LogLoss comparison or superiority claim is available.

No provider request, API key operation, credit spend, paid The Odds API call, Supabase write/DDL, production `.pkl` change, main update, merge, cron/schedule edit, or other-agent setting change occurred.


## 2026-12-31 13:02 UTC — Original Forward quote cutoff is now fail-closed in a child PR

### Newly found gap

A fresh read of #1306 showed that its source ZIP and parent run are SHA-verified before the saved-quote reader is invoked, but the saved-quote query only filtered `commence_time_utc > now`. It did not filter `snapshot_time_utc > source_artifact_created_at`. Consequently, an older saved quote could still be returned after source preflight and only be rejected later by the per-quote archive check. That was not a strict source-before-quote read boundary.

### New child PR #1322

[PR #1322 — require saved quote snapshots strictly after verified source](https://github.com/MaksimBlud/football-ai/pull/1322) is a Draft child of #1306, itself stacked on #1305 → #1304 → #1119. Exact HEAD: `c835de65e5bacd1d90edea8f0ad5abc88b6c606a`.

- The exact SHA-verified source artifact creation time is passed to the saved-quote reader.
- The Supabase query applies `snapshot_time_utc > source_artifact_created_at` before returning odds values.
- The query also selects database `created_at`; the forward capture requires `snapshot_time_utc < created_at < commence_time_utc` before diagnostic calculation.
- A callback that returns any quote at or before the preflighted source fails closed.
- Only the single preflight-verified source archive is used; there is no fallback to a different archive after the quote query.
- The workflow path allowlist adds only this child branch and its parent as CI triggers; no cron or schedule changed.

### Exact-head evidence

- [Push exact-head run #52969222431](https://github.com/MaksimBlud/football-ai/actions/runs/52969222431) — SUCCESS.
- [PR exact-head run #52969214632](https://github.com/MaksimBlud/football-ai/actions/runs/52969214632) — SUCCESS.
- Each run compiled the relevant modules, ran **150 tests successfully**, and passed the production `.pkl` unchanged guard. One existing ZIP duplicate-name warning is emitted by a negative test; it is not a failure.
- An earlier attempt at HEAD `af37b9e5` exposed one regression expectation mismatch: the future-quote test expected the old `invalid stored quote timing` message after the new strict timestamp check. The code was corrected to keep future-clock rejection separate from the new database `created_at` check; the final HEAD above passes both exact-head runs.

#1322 remains Draft and stacked on #1306. It is not a main-branch fix and is not independently ready to merge to main. The main helper still lacks this lower-bound filter until the entire parent chain is manually integrated. No provider request, quote read, Supabase write/DDL, model inference, target-outcome read, production artifact change, main update, or merge occurred.


## 2026-12-31 13:50 UTC — fresh main current-form source and quote-read recheck

### Exact-main workflow evidence

Fresh default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main ref was changed.

- [Serie A V2 Current-Form Source Capture run #52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752) completed SUCCESS on that exact main SHA, event `schedule`. The job log confirms **19 tests passed**. Its machine report records 160 completed prior-day current-season rows, feature-input gate count 160, ten old-season CSVs plus one current-season source file (11 total), frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid provider calls, zero Supabase writes, and no target-outcome scoring. Source artifact ID **18333427450**, ZIP SHA-256 `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2`.
- [Serie A V2 Current-Form Forward-Only Preview run #52973675138](https://github.com/MaksimBlud/football-ai/actions/runs/52973675138) completed SUCCESS on the same main SHA as a `workflow_run` child. Its job log confirms **53 tests passed**, verifies the exact source artifact SHA and successful parent run, and reports 160 current-season history rows, 3,960 historical match rows, 10 old-season files plus one current-season file. It read **0 saved quotes** and captured **0 current-form V2 shadows**. It read/scored no target outcomes, performed no provider calls and made no production or Supabase writes. Output artifact ID **18333930866**, ZIP SHA-256 `81004d66338d184837fbddd489577fa3606b0d23eb854a7de7cc5904820f842e`.
- The 160-row feature-input gate is not the separate preregistered primary evaluation gate. The prospective target-outcome gate remains **0/30**; no protected outcomes were read.

### Original Forward schedule check

The main workflow `.github/workflows/serie-a-v2-forward-preview.yml` is active and retains its existing 08:08 UTC schedule plus the owner-manual odds-workflow completion trigger. The exact-main scheduled and `workflow_run` run lists contain no 2026-12-31 Original Forward execution. The successful current-form source/forward runs above do not substitute for an Original Forward run or establish a new original V2 prediction.

### Supabase — metadata-only, pre-match scope

Read-only aggregate queries selected no odds values, scores, results or settlement:

- `public.odds_snapshots`: Serie A **625** rows / **63** unique events; **620** satisfy `snapshot_time_utc < created_at < commence_time_utc`. Latest strict snapshot remains **2026-10-13 14:48:53 UTC**; future-kickoff strict rows: **0**.
- `public.league_finished_results`: Serie A season `2026-2027` metadata only, **163** unique `(match_date, home_team, away_team)` identities, 2026-08-22 through 2026-12-20. Only those identity/date fields were selected; this is not an outcome-read gate count.

The Supabase schema advisory again reports RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No RLS change or DDL was attempted; remediation requires separate policy design and owner approval.

### Frozen V2 state

Candidate SHA, original 19-feature order, weights, imputer/scaler and production artifacts remain unchanged. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. No Brier/LogLoss comparison or V2-over-market claim is possible with zero new quotes and a closed 0/30 target-outcome gate. No main update, merge, paid request, API key operation, production artifact change, cron/schedule edit, or other-agent setting change occurred.


## 2026-12-31 13:57 UTC — OpenPlay rights and card-semantics correction

A fresh primary-source read corrected one statement in the earlier OpenPlay audit:

- The OpenPlay repository's [LICENSE](https://github.com/lmmaster/openplay/blob/main/LICENSE) (Git blob SHA `142fa4ff0698664de7f81c37d8587f7e34d5f8a5`) explicitly says the data is CC-BY 4.0, may be reused/adapted including commercially with attribution, and identifies the underlying match-event source as public WhoScored.com match pages showing the Opta feed (Stats Perform). It also states that OpenPlay is not affiliated with or endorsed by them and invites rights holders to request removal.
- Therefore the upstream source is **named**, contrary to the earlier wording that it was unnamed. The remaining HOLD is about the unverified rights chain/authority to relicense the underlying third-party feed, not unknown source identity. The repository metadata still says SPDX `NOASSERTION`; the license text itself is explicit.
- The package reader `nlbair/openplay-py` still defaults to `nlbair/openplay` and tag `data-v0.1.0`; that repository lookup is 404. The inspected `lmmaster/openplay` repository has zero discoverable releases and the expected tag lookup returns 404. No release asset was downloaded or SHA-verified.
- The official [Football-Data notes.txt](https://football-data.co.uk/notes.txt), updated 31 December 2026, states that for European games the initial yellow in a second-yellow dismissal is included as a yellow (plus red). OpenPlay documents separate `yellow_cards`, `second_yellows`, and `red_cards`, but does not state their exact mapping to the original `HY/AY/HR/AR` convention. Candidate mappings (`yellow_cards`; `red_cards + second_yellows`) remain unverified and are not used.
- OpenPlay's team-match schema has candidate inputs for goals, corners and cards, but the release is a static 2025/26 snapshot with no 2026/27 feed. No source was integrated and no model features were calculated from it.

The correction is in [PR #1321](https://github.com/MaksimBlud/football-ai/pull/1321), current HEAD `99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1`. Its dedicated offline audit has **13/13 tests PASS**; the full PR matrix is still running at this checkpoint. The PR remains open, unmerged and on main as base. This audit remains HOLD and is not an ingestion authorization.


---

## 2026-12-31 13:32 UTC — exact main current-form source/forward run and rights hold

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. This checkpoint records the new 2026-12-31 scheduled Current-Form Source Capture and its automatic read-only forward run. It does not treat the source artifact as accepted outcome-blind or rights-cleared evidence.

### New exact main runtime

- [Current-Form Source Capture #52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752), scheduled on main, created 2026-12-31 13:31:09 UTC and completed 13:32:04 UTC. Exact job log: **19 tests passed**. It reports `completed_primary_events=160`, `current_season_completed_prior_day_rows=160`, ten old-season CSVs, eleven files total, `feature_source_gate_passed=true`, and the unchanged candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. Uploaded artifact #18333427450 (445,436 bytes); GitHub's uploaded ZIP SHA-256 is `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b`.
- [Current-Form Forward-Only Preview #52973675138](https://github.com/MaksimBlud/football-ai/actions/runs/52973675138), created 13:32:06 UTC and completed 13:32:58 UTC. Exact job log: **53 tests passed**. It verified the successful main parent run #52973537752, artifact #18333427450, the ZIP SHA above, ten old-season files plus 160 current-season history rows, and 3,960 combined historical/current rows. The source artifact was 50 seconds old at verification. Actual forward result: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `target_outcome_evaluation_gate_open=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Output artifact #18333930866 has ZIP SHA-256 `81004d66338d184837fbddd489577fa3606b0d23eb854a7de7cc5904820f842e`.
- This proves the workflow-to-workflow artifact handoff and source ZIP digest verification, but **not** a quote, forecast, source-rights clearance, or accepted outcome-blind source capture. No raw source artifact was downloaded or opened in this checkpoint.

### Why the source artifact is not accepted

- Current main source script blob remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. Its `validate_current_season_csv` still calls full-file `pd.read_csv(BytesIO(raw), low_memory=False)` before date filtering, and the capture manifest hashes/archives the raw upstream current-season response. This does not prove same-day/future result tails were not parsed or archived. Do not download or inspect this main artifact's CSV.
- Current main Original Forward script blob remains `5db02cbd1367ed25b994b152acf371421859a014`; its `main()` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`. The reader-level source-preflight fix remains in stacked PR #1304, not main.
- The feature-input gate is distinct from the evaluation gate. The observed 160 metadata/source count is not 160 eligible forecasts and does not open target-outcome evaluation. The evaluation gate remains **0/30 eligible prospective completed forecasts**.
- A fresh public recheck on 2026-12-31 confirms the Football-Data data page still says its free files are intended for private individuals and not commercial or AI data-training projects involving automated bots/scrapers ([data page](https://football-data.co.uk/data)); its fair-use page limits use to personal betting/academic research by manual download or at most light automated download twice per week ([contact/fair-use](https://football-data.co.uk/contact.php)). The daily automated V2 source workflow is not cleared by those published terms. The source run occurred on main, but it is not treated as authorized evidence. No provider request was made by this research run.
- The existing default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) is still the direct-main manual root hold; it preserves schedule declarations while setting live access false and removing job-wide credentials. HUMAN-MERGE only.

### Pre-match-only Supabase refresh

A read-only aggregate of `public.odds_snapshots` selected only counts and timestamps (no prices, scores, results or settlement):

- 3,966 total rows;
- 3,915 rows satisfying `snapshot_time_utc < created_at < commence_time_utc`;
- 327 distinct events with strict pre-match rows;
- zero future strict pre-match rows;
- latest strict snapshot `2026-10-13 14:48:53.042620 UTC`;
- latest strict persisted `created_at` `2026-10-13 14:48:53.157404 UTC`.

No new pre-match quote evidence is present.

### Current V2 dependency and exact-head state

- #1119 remains open, non-Draft, direct to main, HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; its dedicated Push run #52384459946 and all eight PR workflows completed SUCCESS. The exact V2 push job is the root-hold test proof; no merge occurred.
- #1304 (source-before-quote), #1305 (artifact-catalog completeness), and #1306 (bounded artifact transport) remain stacked on #1119. #1322 is stacked on #1306 at HEAD `c835de65e5bacd1d90edea8f0ad5abc88b6c606a`; exact Push #52969214632 and PR #52969222431 both completed SUCCESS. Its dedicated V2 suite reports **150 tests passed**. It adds a strict server-side quote cutoff requiring saved quote snapshot time to be after the verified source archive; it is not integrated into main.
- #1308 remains the byte-prefix-only current-form parser correction at HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`; exact Push #52453537945 and PR #52453545349 succeeded. #1312 remains the identity/time restack at HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`; exact Push #52889691468 and PR #52889696176 succeeded. These fixes remain outside main.
- #1321 OpenPlay audit remains open at HEAD `99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1`; its dedicated Push #52976928660 and seven PR validation workflows completed SUCCESS. OpenPlay remains HOLD for canonical release identity/assets, upstream rights, card semantics and 2026/27 coverage. No dataset was downloaded.
- Existing PRs #657, #659 and #660 remain merged; no duplicate work was created.

### Frozen model and safety

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order, original 20×2 weights, scaler and imputer are unchanged. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. Historical stability remains FAILED; prospective evaluation remains **0/30**; Brier and LogLoss are unavailable. No protected target outcomes were read or scored, no inference/refit/threshold tuning/bet/promotion occurred, and no production `.pkl`, Supabase row/schema, main branch, schedule, cron or other-agent setting was changed.


---

## 2026-12-31 14:23 UTC — new scheduled free diagnostic and source-rights disposition

- [Free Real-Quote Diagnostic #52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867) is a new scheduled run on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, created 2026-12-31 14:22:56 UTC and completed successfully. Its exact job log reports **53 tests passed** and `PUBLIC_BASE=https://www.football-data.co.uk/mmz4281`; the workflow asserts `PAID_PROVIDER_REQUESTS=0`.
- Actual diagnostic output: `history_rows=3800`, `quoted_fixtures=0`, `diagnostic_scored=0`, `feature_rows_with_all_19_observed=0`, `feature_rows_all_median_imputed=0`, `eligible_for_frozen_prospective_cohort=false`, `paid_provider_requests=0`, and `supabase_writes=0`. It is not a forecast or model-quality result. Artifact #18335524034 (425,065 bytes) has uploaded ZIP SHA-256 `39962564293994708eae94f4214ac69b54d32264f9de88c5d83ca28f672faf85`; artifact contents were not downloaded or opened.
- The scheduled-run inventory for the exact main SHA now shows the new Free Diagnostic #52981000867 and Source Capture #52973537752; the Current-Form Forward #52973675138 was triggered by the successful source run. The latest observed scheduled Original Forward remains #52786161615 (2026-12-30); no later scheduled Original Forward run appears in the 100-run schedule inventory. This is an observed run inventory, not proof the workflow is disabled.
- The free diagnostic still automatically downloads Football-Data historical CSVs. The current official [data page](https://football-data.co.uk/data) and [fair-use policy](https://football-data.co.uk/contact.php) do not clear daily automated bot/scraper use for an AI data-training project. Therefore this successful run is not accepted as rights-cleared source evidence, even though it made no paid provider request, produced no quote/forecast and wrote nothing to Supabase. Keep the default-deny root hold #1119 as the manual priority; do not treat a green workflow as permission to continue the source.
- No raw source artifact was opened, no provider request was initiated by this research run, and no target-outcome evaluation values were read. No main update, merge, model or production artifact change, Supabase write/DDL, schedule change or other-agent setting change occurred.


---

## 2026-12-31 16:02 UTC — free-credit entitlement guard and exact-head V2 planner validation

- Fresh main ref remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The Original Forward scheduled-run inventory still has no run newer than `#52786161615` (2026-12-30); the workflow file still declares its schedule, so this is an observed missing run, not proof that the workflow is disabled.
- A new read-only Supabase aggregate was restricted to strict pre-match rows only: `snapshot_time_utc < commence_time_utc AND created_at < commence_time_utc`. It selected counts and timestamps only, no odds, scores, results or settlement. Serie A returned **620 strict pre-match snapshots across 63 events**; latest snapshot is `2026-10-13 14:48:53.042620 UTC`, latest persistence timestamp `2026-10-13 14:48:53.157404 UTC`. No newer strict pre-match market baseline was found.
- The current official StrikerAPI [Terms of Service, section 4](https://strikerapi.com/terms) clarifies that 500 free credits is a nominal cap: a new account starts with 500; monthly top-up to 500 is conditional on verified email, no active or past-due paid subscription, and balance below 500 at the signup anniversary; top-ups do not stack or roll over. The account's balance and eligibility were not accessed or verified.
- Existing draft [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) was updated at exact HEAD `ad7b50dee232c1923bdcce485001dc1895d15d16`. Its offline credit planner now labels the 500-credit assumption as `DOCUMENTED_NOMINAL_FREE_TIER_CAP` and explicitly emits `free_plan_account_entitlement_verified=false` and `free_plan_top_up_conditions_verified=false`. A regression test covers source-plan, full-batch, at-time and cohort-plan outputs. This does not change the original V2 candidate, 19-feature order, weights, imputer, scaler, lambdas or evaluation gate.
- Exact-head GitHub Actions for PR #1288 completed **5/5 SUCCESS**: Push #52995579619 and #52995579707; PR #52995589417, #52995589442 and #52995589454. The offline credit-planner suite reports **101 tests passed**, with additional source-bundle suites **23 + 4** and **78 pytest tests passed**. The new entitlement regression appears in the 101-test suite. PR #1288 remains Draft and stacked on `research/v2-at-time-quote-bundle-server-witness-20261225-run11`; it is not a direct-main merge candidate.
- No StrikerAPI key/account access, provider call, estimate-only call, download or credit spend occurred. No target outcomes were read, no Supabase write/DDL occurred, and no main merge or schedule/other-agent change was made. Original `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only; prospective evaluation remains **0/30**.


---

## 2026-12-31 16:06 UTC — opaque card-event audit without feature mapping

- The current official [StrikerAPI `get_game` reference](https://strikerapi.com/docs/get-game) documents a `key_events` example with opaque `type`, `team_id`, `minute` and `added_minute` fields, including a `yellow-card` example. It does not document a complete event-type taxonomy or second-yellow/red counting convention. No provider API response was requested.
- Existing draft [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) now has HEAD `5f4d5e86d28133c677a8591a4a6a971fbbbaf269`. The offline prequote validator retains only card-like event type strings and minute metadata in a separate diagnostic projection. It drops player, text and outcome fields, marks `semantics_equivalent_to_football_data=false` and `feature_input_used=false`, and treats missing `key_events` as missing rather than zero cards. The model-facing yellow/red fields remain null; all four frozen card-derived V2 inputs remain blocked and are supplied only by the original frozen imputer in the research path.
- Synthetic regression coverage now includes opaque yellow/second-yellow/red type strings, rejection of a card event with an unknown team, and the missing-events case. The new test suite confirms the diagnostics never enter model-facing stats. Exact-head Push #52996271078 and #52996271060 and PR #52996278633, #52996278697 and #52996278584 completed **5/5 SUCCESS**. The prequote validator run reports **78 tests passed**; the private-capture suite reports **29 tests passed**; the broader source-bundle validation reports **101 + 23 + 4 tests and 78 pytest tests passed**.
- This is diagnostic-only and uses the same captured `get_game` bytes; it does not add a `get_events` call or claim any credit saving. No card mapping, feature substitution, or 19-feature compatibility approval is made. PR #1288 remains Draft and stacked on `research/v2-at-time-quote-bundle-server-witness-20261225-run11`; it is not a direct-main merge candidate.
- No provider API key/account access, provider request, credit spend, target-outcome read, Supabase write/DDL, model refit, threshold change, production artifact change, main merge, schedule change or other-agent setting change occurred.


---

## 2026-12-31 19:54 UTC — fresh-main, Original Forward, quote cutoff and Supabase recheck

- Fresh GitHub default branch remains `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae` (latest main commit metadata: 2026-12-06 11:05:01 UTC). The main `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its current top section is dated 2026-10-18. This remains stale relative to the open continuity refresh PR #1225.
- Main Original Forward workflow `.github/workflows/serie-a-v2-forward-preview.yml` blob is `48ce3b0d8e31c4cf293b94500e9c320047311467`. It retains cron `8 8 * * *`, a `workflow_run` trigger from `Serie A Odds Snapshots` with a manual-dispatch-only guard, and job-wide `SUPABASE_URL` / `SUPABASE_KEY` environment variables. Root-hold PR #1119 remains open, non-Draft and mergeable against this exact main SHA; its eight PR validation workflows all completed SUCCESS. No merge was performed.
- Scheduled Original Forward run [#52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879) completed SUCCESS on 2026-12-31. Exact job log: 71 tests passed; source attestation verified artifact #18335524034 from parent run #52981000867, 10 historical CSVs and 3,800 historical matches. The forward stage reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Uploaded output artifact #18342984246 is 1,459 bytes with ZIP SHA-256 `ae0d511c4f504232022d12d883441fb7e88abaacad35096144ef63fa797a1d89`. This is source-attestation/runtime proof only, not a forecast or quality result.
- New child PR #1322 [strict saved-quote/source cutoff](https://github.com/MaksimBlud/football-ai/pull/1322) has exact HEAD `c835de65e5bacd1d90edea8f0ad5abc88b6c606a`, remains Draft, and is stacked on #1306 → #1305 → #1304 → #1119. Its dedicated PR workflow [#52969222431](https://github.com/MaksimBlud/football-ai/actions/runs/52969222431) checked out that exact SHA, passed 150 tests, and passed the production `.pkl` diff guard. The change applies `snapshot_time_utc > source_artifact_created_at` server-side before odds values are returned, then requires `snapshot_time_utc < created_at < commence_time_utc` before diagnostic calculation. Only the dedicated V2 shadow test workflow was observed for this exact PR head; this is not full cross-league matrix certification. Keep Draft and do not merge independently of its parent chain.
- Read-only Supabase aggregate over `public.odds_snapshots` used only league, event identity, snapshot, created and kickoff timestamps. Across nine leagues: 3,966 rows total; 3,915 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 327 unique events have such rows; 0 strict future rows and 0 strict future events. Latest strict snapshot by league: Bundesliga 2026-09-11 15:49:52 UTC; EPL 2026-10-09 15:25:57 UTC; Eredivisie 2026-09-11 15:50:20 UTC; La Liga 2026-09-11 15:45:28 UTC; Ligue 1 2026-09-11 15:49:24 UTC; Primeira Liga 2026-09-11 16:06:24 UTC; RPL 2026-09-05 15:07:55 UTC; Serie A 2026-10-13 14:48:53 UTC; Turkey Super Lig 2026-09-11 16:06:26 UTC. No odds values, scores, results or settlement fields were selected.
- Supabase Security Advisor again reports CRITICAL RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No DDL was run. Do not enable RLS without first designing and reviewing policies, because enabling it without policies can block legitimate application access. This is a separate owner-controlled security blocker, not permission to change the database from this research workflow.
- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; original 19-feature order and weights remain frozen; `active_lambda=0`, `shadow_lambda=1`; prospective outcome gate remains 0/30. No protected 2026/27 target outcomes were read; no model inference, training/refit, promotion, production artifact change, paid API call, Supabase write/DDL, main update, merge, schedule change or other-agent setting change occurred.

 
---

## 2026-12-31 20:05 UTC — daily public-source rights hold and unattested CLI closure

- Rechecked the official Football-Data fair-use policy on 2026-12-31. It limits automated downloads to at most twice per week for private/personal or academic research and says the free files are not intended for commercial or AI data-training projects. The current main Free Real-Quote Diagnostic workflow .github/workflows/serie-a-v2-free-real-quote-diagnostic.yml (blob 60bd304153e5c731ff6246c76fe2f3ace1bc0dcb) runs daily at 13 6 * * * and downloads ten historical CSVs per run. Do not treat this as an approved daily source-capture cadence. Source: https://football-data.co.uk/contact.php and https://football-data.co.uk/data.php.
- Actual scheduled run [#52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867) on 2026-12-31 completed SUCCESS and uploaded public artifact #18335524034 (425,065 bytes; ZIP SHA-256 39962564293994708eae94f4214ac69b54d32264f9de88c5d83ca28f672faf85). The diagnostic used FOOTBALL_DATA_CSV, reported 3,800 historical rows and 19 frozen features, but quoted_fixtures=0, feature_rows_with_all_19_observed=0, diagnostic_scored=0, paid_provider_requests=0, and supabase_writes=0. It exposed job-wide Supabase secrets in the main workflow. The artifact is public because the repository is public; do not treat it as private source storage.
- New direct-main Draft PR #1324 [daily source-access hold](https://github.com/MaksimBlud/football-ai/pull/1324), exact HEAD d0ee7199b2171412695fd800e0109c9f2827b301, preserves the existing 13 6 * * * schedule but defaults MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED=false, scopes Supabase secrets to the gated fetch step, and skips both CSV fetch and artifact upload until rights/cadence are reviewed. Exact-head workflow [#53030203927](https://github.com/MaksimBlud/football-ai/actions/runs/53030203927) checked out that SHA, passed 55 tests, and recorded the source-fetch and artifact-upload steps as SKIPPED. No source download or Supabase access occurred in that PR run. Keep Draft/HUMAN-MERGE; main is not changed.
- New child PR #1323 [unattested standalone quote-read closure](https://github.com/MaksimBlud/football-ai/pull/1323), exact HEAD ce01c02b04911574237119675bb4f0e4fc380d67, passed two dedicated exact-head runs [#53029454120](https://github.com/MaksimBlud/football-ai/actions/runs/53029454120) and [#53029495393](https://github.com/MaksimBlud/football-ai/actions/runs/53029495393), each with 152 tests and the production .pkl guard PASS. It makes a verified source-artifact cutoff mandatory, adds server-side snapshot/created-time upper bounds, and disables the standalone CLI's unattested Supabase quote read. It remains Draft and stacked on #1322.
- StrikerAPI remains separately HOLD: PR #1313 is stacked on #1302 and its pinned rights manifest denies source and quote capture while project-specific upstream rights, complete 19-feature/card semantics and the get_line_at_time response contract remain unresolved. No API key, provider call or credit was used. The current public docs still show at_time.prices as a string while the linked OpenAPI schema types it as an object; no live response was obtained.
- The original candidate remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, 19 frozen features, active_lambda=0, shadow_residual_lambda=1, research-only, stability gate false, no automatic promotion, and no protected 2026/27 outcomes used. Prospective outcome gate remains 0/30. No main update, merge, production .pkl change, Supabase write/DDL, paid request, inference, training/refit, promotion, bet, schedule change or other-agent setting change occurred.

## 2026-12-31 20:58 UTC — current-form runtime and source-cutoff integration

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` is still the older 2026-10-18 snapshot. This update is on the existing documentation PR branch only.
- Re-read the actual main current-form source workflow and source script. Main still runs `.github/workflows/serie-a-v2-current-form-source-capture.yml` daily at `50 5 * * *`, passes Supabase credentials job-wide, parses the full raw current-season CSV with `pandas.read_csv` before filtering, and writes the unfiltered raw response into the uploaded source artifact. The 2026-12-31 scheduled run [#52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752) completed SUCCESS on main SHA `84c9f61e`; its source artifact was #18333427450, SHA-256 `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b`. The forward log attests 160 prior-day current-season feature rows and 3,960 combined historical/current rows. The raw artifact was not opened and no protected target-outcome values were inspected.
- Current-Form Forward [#52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567) completed SUCCESS on the same main SHA. It verified source artifact #18333427450, then reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. This is a no-data pre-match runtime result, not a forecast.
- Root-hold PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`. Its exact Push [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) checked out the literal SHA, passed 119 tests and the production `.pkl` guard; all 8 PR workflows are SUCCESS. It default-denies the live current-form source/forward, original forward and free-diagnostic steps while preserving their existing schedule expressions. It is not merged, so main's current-form source workflow remains active until HUMAN-MERGE.
- The safe current-form source parser remains outside main: [#1308](https://github.com/MaksimBlud/football-ai/pull/1308) exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa` passed exact Push and PR runs with 135 tests each; it reads only the bounded date prefix for same-day/future rows, leaves their tails opaque, and archives only validated prior-day rows. [#1312](https://github.com/MaksimBlud/football-ai/pull/1312) exact HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb` passed exact Push and PR runs with 144 tests each; it adds exact fixture-identity-set SHA/count reconciliation and monotonic source clocks. Both remain Draft/stacked under #1119.
- The original quote chain remains stacked: #1322 exact HEAD `c835de65e5bacd1d90edea8f0ad5abc88b6c606a` passed 150 tests; child #1323 has been advanced to `da2bfe130d5b20d77b50956930d67df78389f448`. #1323 now also requires the current-form forward caller to verify a fresh source archive and pass its exact `source_archive_created_at_utc` into the shared quote reader before any quote query. Exact Push [#53037140282](https://github.com/MaksimBlud/football-ai/actions/runs/53037140282) and PR [#53037142437](https://github.com/MaksimBlud/football-ai/actions/runs/53037142437) both completed SUCCESS on that literal HEAD, each with 155 tests and the production `.pkl` guard PASS. #1323 remains Draft and stacked; no merge.
- No current-form source artifact bytes, same-day/future result tails, quote prices, settlement fields or protected prospective outcomes were opened in this audit. No provider request, credit spend, Supabase write/DDL, production `.pkl` change, model-weight/contract change, main update, merge, schedule change or other-agent setting change occurred.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 frozen features, original 20×2 weights, `active_lambda=0`, `shadow_lambda=1`; prospective evaluation remains 0/30, with no Brier/LogLoss evidence.

HUMAN-MERGE only. The root hold and stacked source/quote fixes remain unmerged; the exact-head CI above is research-code validation, not live runtime or model-quality evidence.

---

## 2026-12-31 22:47 UTC — exact-main workflow inventory, root-hold overlap, and fresh provider-contract audit

### Fresh main and workflow inventory

- Re-read the live main ref and the four relevant workflow files. Main remains 84c9f61e0750e73d052a600b201c04a912edb5ae; no main ref was changed.
- Current main schedules remain: Current-Form Source Capture 50 5 * * *; Free Real-Quote Diagnostic 13 6 * * *; Original Forward 8 8 * * *; Current-Form Forward 18 8 * * *. No schedule was edited.
- The latest scheduled V2 runs on main still include Source Capture #52973537752, Original Forward #52997862879 and Current-Form Forward #52999199567. All three jobs completed SUCCESS, but the prior exact reports remain: zero saved quotes/zero shadow previews/zero forecasts. No later V2 scheduled run appeared in the current 100-run schedule inventory.
- Main workflows still expose job-wide Supabase secrets and run their live source/forward steps because the root-hold is not merged. Green workflow status does not mean the data source is rights-cleared or the workflow is safe.

### Root-hold overlap and direct-main PRs

- Re-read the exact PR #1119 branch workflow files. #1119 already gates all four V2 workflows above with MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false, scopes credentials to gated steps, and gates source/artifact upload. It preserves all existing cron expressions.
- Draft PR #1324 separately modifies the same Free Real-Quote Diagnostic workflow with a second default-deny variable, MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED=false. Its intent is safe, but it overlaps the free-diagnostic hold already present in #1119. Do not merge #1324 independently ahead of #1119; after #1119 is integrated, re-evaluate whether #1324 has any non-duplicate change left.
- PR #1119 remains direct-to-main, non-Draft, mergeable at e443383c517fcde8176b9d2bf033c47bf646aa07; exact Push #52384459946 and all eight PR workflows completed SUCCESS.
- PR #1094 remains direct-to-main, non-Draft, mergeable at bf9a7308bf85a7074246c60c0b523b9e68eec107; its two seven-workflow PR validation batches completed SUCCESS. It enforces persisted quote chronology snapshot_time_utc < created_at < commence_time_utc and rejects missing/unproven persistence timestamps before source I/O.
- PR #1294 is also direct-to-main, non-Draft and mergeable at 3529d645d066575e141bd3695301b8894405c7f0; all seven PR workflows, including the dedicated Market Anchor 1X2 V2 Shadow Validation and production-artifact guard, completed SUCCESS. It pins the frozen candidate/protocol contract; it does not change model weights or production artifacts.
- PR #1321 is direct-to-main, non-Draft and mergeable at 99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1; its dedicated offline audit and all seven PR workflows completed SUCCESS. It remains a HOLD on OpenPlay's upstream rights chain and 2026/27 coverage, not an ingestion authorization.
- PR #1313 is non-Draft but stacked on base 5e0ef0e86d1d2e649387bf93c5d717ca6c8ec08e, not current main. Its exact-head Push and two PR workflows succeeded; it remains a rights gate, not permission to call StrikerAPI.
- PR #1288 is Draft and stacked on base 46cd0822095b54d9b01e18a520486295be76b9d6, not current main. Its exact-head Push/PR validations completed 5/5 SUCCESS. The history adapter uses goals/corners and deliberately leaves all four card-derived V2 inputs missing; no provider call, account access or credit spend occurred.

### Fresh official StrikerAPI contract recheck

- The current official get_game page says up to 10 game IDs may be sent in one request, but the 5-credit cost is charged per held match. Its rendered example includes team-level red_cards, while the formal response-field list documents yellow_cards but does not enumerate red_cards. This remains insufficient to certify all four original HY/AY/HR/AR inputs.
- The current get_events endpoint costs 10 credits per match, accepts one game_id (not a batch of IDs), and exposes events[].type as a generic string without an event-type enum or a documented second-yellow/red counting convention. No card mapping is approved.
- get_line_at_time costs 5 credits. The rendered example/field table shows at_time.prices as a string, while the linked OpenAPI response schema declares an object of numeric/null values. PR #1288 safely preserves either shape as raw evidence and does not parse it into probabilities. A real authorized response and stable contract are still required before market-probability calculation.
- Current Terms of Service (effective 17 October 2026, last updated 7 December 2026) say free accounts start with 500 credits and monthly top-up to 500 is conditional on verified email, no active/past-due paid subscription, and balance below 500 at the signup anniversary. Account entitlement remains unverified. No key/account access, estimate-only call, API request or credit spend occurred.

### Pre-match-only Supabase refresh and frozen candidate

- Read-only Serie A aggregate selected only event IDs and time fields: 625 total rows; 620 satisfy snapshot_time_utc < created_at < commence_time_utc; 63 unique events; zero future strict pre-match rows/events. Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC; latest strict created_at is 2026-10-13 14:48:53.157404 UTC. No odds values, scores, results or settlement were selected.
- Main candidate Git blob remains ac1303f6b096664983fbf52443bd0a381b23ba21, with frozen artifact SHA-256 a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, 19 features and 20×2 weights. Protocol blob remains 65729e9639720e67624c1481190aa22ae606f151; current-form policy blob remains 394a426c7ced81e27e12de61087a349bb972b612.
- Prospective target-outcome gate remains 0/30. No protected target outcomes, Brier or LogLoss values were read/calculated. No provider request, credit spend, Supabase write/DDL, model refit, threshold change, production artifact change, main merge, schedule edit or other-agent setting change occurred.

HUMAN-MERGE only. The new checks above are evidence for review, not permission to merge automatically or to enable any live data path.

---

## 2026-12-31 22:56 UTC — artifact exposure and Original Forward integration-order audit

### Unexpired Actions artifacts on the public repository

- Rechecked artifact metadata for the exact main runs. The repository is public, and all four listed artifacts still report expired=false with 2027-03-31 expiry:
  - Current-Form Source Capture artifact 18333427450, 445,436 bytes, SHA-256 87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b.
  - Free Real-Quote Diagnostic artifact 18335524034, 425,065 bytes, SHA-256 39962564293994708eae94f4214ac69b54d32264f9de88c5d83ca28f672faf85.
  - Original Forward artifact 18342984246, 1,459 bytes, SHA-256 ae0d511c4f504232022d12d883441fb7e88abaacad35096144ef63fa797a1d89.
  - Current-Form Forward artifact 18343279790, 446,618 bytes, SHA-256 85c15b662e70d481aa6aa7895ec20057360bad923e5dfc64f91f3f1c66758144.
- The current-form source/forward workflows configure source-capture directories in their artifact upload paths. Artifact contents were not downloaded or opened in this audit. GitHub documents that signed-in users with repository read access can download workflow artifacts; on this public repository, that does not provide private source storage.
- PR #1119 only blocks future live steps/uploads after manual merge; it does not remove previously uploaded artifacts. No artifact was downloaded or deleted. Existing artifact retention/removal requires owner review.

### Original Forward source-before-quote and integration ordering

- Re-read main's actual main() in serie_a_v2_forward_capture.py (blob 5db02cbd1367ed25b994b152acf371421859a014): it calls fetch_saved_upcoming_serie_a_quotes before discover_archives. Main therefore still violates source-before-quote ordering.
- PR #1304 exact HEAD 9df223826177f6f8976f8cda03b8eb06c0c5e2f1 reverses the order: discover and authenticate the source archive, verify its parent run and SHA, then invoke the quote-reader callback. Its dedicated Serie A Frozen V2 Shadow Tests run #52395445803 completed SUCCESS. It remains stacked on #1119.
- PR #1094 independently adds created_at validation to serie_a_v2_forward_capture.py and the shared frozen preview/quote reader. PR #1304 also changes serie_a_v2_forward_capture.py but its current branch does not include #1094's created_at checks; its quote test fixture lacks created_at. The current exact-head #1304 pass therefore does not validate the combined #1094+#1304 state. After #1094 is integrated, #1304 and its descendants must be restacked/revalidated so the persisted-quote chronology guard and its test fixtures are preserved. Do not merge the current green #1304 chain on the assumption that its existing CI covers #1094.
- The safe integration sequence remains: manual root hold #1119 first; then direct-main strict quote chronology #1094; then restack #1304 → #1305 → #1306 → #1322 → #1323 onto fresh main and rerun exact-head CI. #1308 → #1312 is the separate current-form outcome-blind parser/identity chain.
- No PR was merged and no main file, schedule, Supabase data/schema, production artifact, model weight or contract was changed by this audit.

HUMAN-MERGE only. Existing public artifacts remain present until their owner-controlled retention/removal decision; no raw artifact bytes were inspected.


## 2026-12-31 StrikerAPI market-anchor equivalence re-check

- Re-read the current official StrikerAPI `get_game_probabilities` documentation on 2026-12-31. It returns average implied and fair probabilities across books. Its published method says `avg_implied_prob` averages each book's implied probability with margin included; `fair_prob` removes margin within each book and then averages; only identical lines are combined and identical quotes are counted once. The endpoint supports `opening` or `closing`, not an arbitrary caller-selected capture time. Documentation: https://strikerapi.com/docs/get-game-probabilities
- Re-read the exact original V2 feature/market builder on main, `historical_football_signal_lab.py`, Git blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`. Its `MARKET_TRIPLETS` priority is `B365H/B365D/B365A`, then `PSH/PSD/PSA`, then `AvgH/AvgD/AvgA`; `_market_probabilities` takes the first complete valid triplet, reciprocates the three decimal odds, and normalizes those reciprocals. The provider's average-per-book probability is therefore not a mathematical drop-in for the original first-available-triplet market anchor. Do not substitute `get_game_probabilities`, its `fair_prob`, or a new bookmaker average into V2.
- The current `get_line_at_time` endpoint remains the only reviewed StrikerAPI path that supplies a chosen-time bookmaker quote, but the rendered endpoint page and OpenAPI response schema still disagree on the `books[].at_time.prices` container. Individual book lines also do not establish the original `Avg` fallback. Keep `market_anchor_available=false` until the exact payload and original market mapping are independently proven.
- The current `get_game` example documents team-level `yellow_cards` and `red_cards`, but does not define whether second-yellow dismissals are counted in those aggregates. The `get_events` response schema leaves event `type` as a generic string and does not enumerate second-yellow semantics. The original frozen inputs `HY/AY/HR/AR` therefore remain unverified and must stay missing rather than being mapped or zero-filled. Docs: https://strikerapi.com/docs/get-game and https://strikerapi.com/docs/get-events
- No StrikerAPI request, account/key use, credit spend, quote capture, feature calculation, inference, target-outcome read, or Supabase operation was performed during this documentation re-check. This is a source-contract finding only; it does not change the original candidate, feature order, weights, imputer/scaler, lambda values, or any gate.


## 2027-01-01 exact-head CI and integration order

- PR #1094 now has a dedicated offline exact-head workflow. Exact HEAD `2329a3d1846b5283029702c3379805d57f2e635b`; [exact-head run #53058881736](https://github.com/MaksimBlud/football-ai/actions/runs/53058881736) passed **79 tests** and the before/after production `.pkl` hash comparison. All **8/8** PR validation workflows completed SUCCESS.
- PR #678 now has a dedicated offline exact-head workflow. Exact HEAD `73955aa6544755f8c4656c80263fa526efb8297e`; [exact-head run #53058917673](https://github.com/MaksimBlud/football-ai/actions/runs/53058917673) passed **100 tests** and the production `.pkl` hash comparison. All **7/7** PR validation workflows completed SUCCESS. Its recursive outcome-alias guard and offset-aware clock checks are distinct from the root workflow hold.
- PR #1119 remains the root default-deny hold, exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, with its existing exact-head and PR validation evidence. It does not change the frozen candidate or weights.
- Integration constraint: #678 and #1094 both modify `serie_a_v2_frozen_shadow_preview.py`; they must not be independently merged in an arbitrary order. Review/merge the root hold #1119 first, then integrate the two overlapping code changes together or restack the second PR on the first and rerun exact-head plus full PR CI. Do not treat either PR's individual green CI as proof that the combined diff is tested.
- PR #337 is explicitly classified in its own report as `POST_OUTCOME_DIAGNOSTIC_REPLAY`. It is not untouched OOT or prospective evidence and is excluded from all current V2 quality claims; do not use its replay outputs to satisfy the prospective gate.
- No main merge, provider request, target-outcome read, Supabase write/DDL, model promotion, or production artifact change occurred during this update.

---

## 2027-01-01 01:00 UTC — current-form persisted-quote chronology guard and fresh runtime audit

- Fresh main remains 84c9f61e0750e73d052a600b201c04a912edb5ae. Original candidate file blob remains ac1303f6b096664983fbf52443bd0a381b23ba21, frozen candidate SHA-256 a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, 19 features and 20×2 weights. Original protocol blob remains 65729e9639720e67624c1481190aa22ae606f151; current-form policy blob remains 394a426c7ced81e27e12de61087a349bb972b612. active_lambda=0, shadow_lambda=1; no model contract or weight change.
- Re-read the actual main Original Forward workflow and serie_a_v2_forward_capture.py. Main workflow blob 48ce3b0d8e31c4cf293b94500e9c320047311467 still has the daily 08:08 UTC schedule, job-wide Supabase secrets and live source/quote steps. Main main() still calls fetch_saved_upcoming_serie_a_quotes before discover_archives. Root-hold #1119 remains unmerged; no main change was made.
- Actual main Original Forward run #52997862879 completed SUCCESS on 2026-12-31: 71 tests passed, source ZIP SHA verified, 3,800 historical matches attested, but quotes_seen=0, future_quotes_checked=0, v2_diagnostic_previews_captured=0, forecasts_created=0, paid_provider_calls=0, supabase_writes=0. It is source-attestation evidence only, not a forecast or quality result. https://github.com/MaksimBlud/football-ai/actions/runs/52997862879
- Read-only Serie A Supabase aggregate selected only event_id and timestamp columns: 625 total rows; 620 satisfy snapshot_time_utc < created_at < commence_time_utc; 63 unique strict-pre-match events; 0 strict future rows/events. Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC. No odds, scores, results or settlement fields were selected.
- New persisted-quote gap found in the current-form child chain: the shared query selected created_at and bounded it before the capture clock, but _latest_quotes did not independently enforce snapshot_time_utc < created_at < commence_time_utc. Updated existing Draft PR #1323 (child of #1322) at exact HEAD cb8adbd0b1518bce035340e04475183a1f0c0984: current-form quote validation now requires created_at, enforces strict snapshot/persistence/kickoff ordering, and rejects persistence at or after the capture clock. Six regression cases cover missing, early/equal, post-kickoff and future/equal-to-now persistence timestamps.
- Exact-head push #53065810877 checked out literal HEAD cb8adbd0b1518bce035340e04475183a1f0c0984 and completed SUCCESS: 161 tests passed, production .pkl diff guard PASS. Exact-head PR #53065813996 also completed SUCCESS on the same SHA: 161 tests passed, production .pkl diff guard PASS. These are offline synthetic tests; no Supabase quote query, provider request, target-outcome read, or real fixture inference occurred. PR #1323 remains Draft and stacked on #1322 → #1306 → #1305 → #1304 → #1119.
- OpenPlay's current public README and LICENSE claim CC-BY 4.0 for the release data and say the underlying event data was collected from public WhoScored pages showing Opta feed data. Its documented release still covers 2014/15–2025/26 only, not 2026/27, and points to a separate nlbair/openplay release repository. This is not a 2026/27 source or proof of original upstream rights clearance; no data was downloaded or ingested. Sources: https://github.com/lmmaster/openplay/blob/main/README.md and https://github.com/lmmaster/openplay/blob/main/LICENSE.
- Prospective target-outcome gate remains 0/30. No protected 2026/27 outcomes, Brier or LogLoss values were read/calculated. No provider API call, credit spend, Supabase write/DDL, production .pkl change, model refit, threshold change, main update, merge, schedule change or other-agent setting change occurred.

HUMAN-MERGE only. The new exact-head tests validate code safety, not live inference or model superiority. Keep the candidate frozen and do not merge the stacked chain independently.


## 2026-12-31 20:50 ET / 2027-01-01 01:50 UTC — fresh-main source-rights and quote-availability recheck

**Fresh main:** `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current-main `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its first/latest dated section is still 2026-10-18. This documentation branch is separate from main and remains unmerged.

### Main runtime and current data

- Main `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml` blob: `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`. It retains schedule `13 6 * * *`, job-wide `SUPABASE_URL` / `SUPABASE_KEY`, and an unconditional source fetch/archive path.
- Main free diagnostic [run #52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867), 2026-12-31 14:22:48–14:23:42 UTC: SUCCESS, but `quoted_fixtures=0`, `diagnostic_scored=0`, `feature_rows_with_all_19_observed=0`, `paid_provider_requests=0`, `supabase_writes=0`. It did execute the public CSV fetch/archive path; artifact ZIP SHA-256 `39962564293994708eae94f4214ac69b54d32264f9de88c5d83ca28f672faf85`.
- Main current-form source capture [run #52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752), 2026-12-31 13:31:09–13:32:04 UTC: SUCCESS, 10 historical CSVs plus current-season `2627/I1.csv`, 160 prior-day current-season rows, feature-input metadata gate count 160, candidate SHA unchanged, 0 paid calls, 0 Supabase writes, and `target_outcomes_scored=false`. Artifact ID `18333427450`, SHA-256 `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b`. **Do not treat this artifact as outcome-blind evidence:** the current-main parser reads the full CSV before date filtering; the byte-prefix fix remains in Draft #1308.
- Main Original Forward [run #52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879), 2026-12-31 16:16:23–16:16:57 UTC: SUCCESS; verified source-only artifact #18335524034, SHA-256 `ae0d511c4f504232022d12d883441fb7e88abaacad35096144ef63fa797a1d89`, 10 old-season CSVs / 3,800 historical rows; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, paid calls 0, Supabase writes 0. This is source attestation only, not a forecast.
- Main Current-Form Forward [run #52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567), 2026-12-31 16:25:21–16:26:01 UTC: verified source artifact #18333427450 / SHA above, 3,960 combined historical rows, 160 current-season lagged rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0, production/Supabase writes 0.
- Read-only Supabase aggregate selected only `league`, `event_id`, `snapshot_time_utc`, `created_at`, and `commence_time_utc` from `public.odds_snapshots`: 3,966 total rows; 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`; 327 unique strict pre-match events; **0 future strict rows / 0 future strict events**; latest strict snapshot 2026-10-13 14:48:53.042620 UTC. No odds values, scores or outcomes were selected. No writes/DDL.

### Source rights and fail-closed workflow PRs

- Current official Football-Data policy says automated use is at most twice weekly for private/personal or academic research and explicitly excludes AI data-training projects; the data page says the free files are intended for private individuals, not commercial or AI data-training projects. The main daily automated download is therefore not an acceptable default without provider clearance. Sources: https://football-data.co.uk/contact.php and https://football-data.co.uk/data.php.
- Draft [PR #1324](https://github.com/MaksimBlud/football-ai/pull/1324), exact HEAD `d0ee7199b2171412695fd800e0109c9f2827b301`, adds a separate default-false `MARKET_ANCHOR_V2_SOURCE_ACCESS_ALLOWED` gate to the free diagnostic, scopes Supabase secrets to the gated fetch step, and gates artifact upload. It preserves the existing `13 6 * * *` schedule. Exact PR run [#53030203927](https://github.com/MaksimBlud/football-ai/actions/runs/53030203927) checked out that exact SHA and passed **55 tests**; source fetch and artifact upload were both **skipped**. The six other repository PR validation runs on this SHA also succeeded. No CSV download or Supabase access occurred in that run.
- Ready-for-review root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, passed all **8/8** exact-head PR workflows. It sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes job-wide Supabase credentials, and gates source/quote/inference and uploads across the six original V2 recovery/source/forward workflows while preserving their schedules.
- **Integration dependency:** #1119 and #1324 both change `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml`. #1119 already gates that source fetch and scopes credentials; #1324 adds a narrower source-rights flag and its own workflow-level PR trigger. Do not merge #1324 independently or treat its green CI as proof of integration with #1119. Review #1119 first; then either restack the narrower #1324 changes on the merged root hold or retire the redundant child after verifying the on-main hold. No merge was performed.

### Original forward source-before-quote chain

- Draft [PR #1323](https://github.com/MaksimBlud/football-ai/pull/1323), exact HEAD `cb8adbd0b1518bce035340e04475183a1f0c0984`, is stacked on #1322 → #1306 → #1305 → #1304 → #1119. It makes the exact verified source-artifact creation time mandatory in the shared saved-quote reader; the Supabase query filters `snapshot_time_utc > source_artifact_created_at`, `snapshot_time_utc < now`, `created_at < now`, and `commence_time_utc > now` before returning odds values. The Original Forward callback passes the exact source-created timestamp; the row validator then requires `snapshot_time_utc < created_at < commence_time_utc`. The standalone unattested CLI is disabled.
- Exact-head push [#53065810877](https://github.com/MaksimBlud/football-ai/actions/runs/53065810877) and PR [#53065813996](https://github.com/MaksimBlud/football-ai/actions/runs/53065813996) both checked out literal HEAD #1323 and passed **161 tests** plus the production `.pkl` diff guard. Offline/synthetic CI only; no Supabase quote query, provider request, real fixture inference, or outcome read occurred.
- Draft #1308 remains the byte-prefix current-form source parser fix (exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, 135 tests PASS); Draft #1312 is its identity/clock follow-up (exact HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`, 144 tests PASS). Both are stacked on #1119 and not in main.

### Provider and frozen-model status

- Fresh public StrikerAPI docs still describe `get_line_at_time` as 5 credits/call, with a 500-credit free-plan allowance; the endpoint response documents `at_time.captured_at` but exposes `prices` as a string. The provider's rights page allows storage, derived research and model training on its plans, but says upstream sources are not published per dataset and grants no league rights. No provider request or credit spend was made. Sources: https://strikerapi.com/docs/get-line-at-time, https://strikerapi.com/docs/timing-and-rights, https://strikerapi.com/docs/usage-rights.
- Frozen original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate FAILED, prospective target-outcome gate 0/30. No Brier/LogLoss or superiority claim is supported.
- No main update, merge, production `.pkl` change, Supabase write/DDL, paid request, bet, promotion, schedule change or other-agent setting change occurred. No protected target-outcome fields were selected from Supabase or opened from source artifacts.

HUMAN-MERGE only. Exact-head offline CI proves code behavior on synthetic fixtures, not a live forecast or model superiority.


### Additional exact main-reader observation — 2027-01-01 01:55 UTC

The current-main `serie_a_v2_frozen_shadow_preview.py` blob is `799d2e2f8e6f5733e2d2310c7d02546b00714268`. Its `fetch_saved_upcoming_serie_a_quotes(client, *, now)` selects only the market keys and filters by league and future kickoff; it does not select `created_at` or apply a lower `snapshot_time_utc > verified_source_created_at` bound before returning odds values. This is not sufficient source-before-quote enforcement. Draft #1323's exact branch changes the helper to require the verified source cutoff, selects `created_at`, applies the source/current/kickoff bounds in the database query, and then validates `snapshot_time_utc < created_at < commence_time_utc` before inference. That correction is not on main.

### 2027-01-01 02:48 UTC — fresh main, forward logs and metadata-only Supabase recheck

- Fresh GitHub read confirms `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no merge or main update was performed.
- Original Forward main run [#52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879) completed successfully on that SHA. Its actual job log reports **71 tests passed**; source attestation verified artifact `18335524034`, SHA-256 `ae0d511c4f504232022d12d883441fb7e88abaacad35096144ef63fa797a1d89`, 10 historical CSVs and 3,800 historical matches. The quote reader then returned `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, with 0 paid provider calls and 0 Supabase writes. This is source/runtime proof only, not a forecast.
- Current-Form Forward main run [#52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567) completed successfully. Its actual job log reports **53 tests passed** and verifies source artifact `18333427450`, SHA-256 `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b`, parent source run `52973537752`, 10 historical CSVs / 3,960 historical rows, 160 current-season prior-day rows and a 160-event feature-input gate count. It then returned `quotes_seen=0` and `v2_current_form_shadow_captured=0`; `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0 and writes 0. Artifact `18343279790` has SHA-256 `85c15b662e70d481aa6aa7895ec20057360bad923e5dfc64f91f3f1c66758144`.
- Fresh Supabase queries were strictly read-only and selected no odds values or outcome columns. For `public.odds_snapshots` filtered to `SERIE_A`: 625 rows, 63 distinct event IDs, 620 rows meeting `snapshot_time_utc < created_at < commence_time_utc`, 63 distinct events represented by those strict rows, 5 persisted at/after kickoff, and 0 with snapshot time at/after persistence. Latest strict persisted pre-match row: 2026-10-13 14:48:53.157404 UTC.
- For `public.league_finished_results`, the query selected only `season, match_date, home_team, away_team`. Season `2026-2027` returned 163 metadata rows / 163 distinct fixture identities, date range 2026-08-22 through 2026-12-20. This is feature-input metadata only, not the target-outcome evaluation gate. The source run's earlier 160 count and this later 163 count are from different observation times; without a new rights-cleared source capture and exact identity comparison, do not claim parity or mismatch. PR [#1312](https://github.com/MaksimBlud/football-ai/pull/1312) adds exact canonical identity-set equality to the byte-level source chain.
- The target-outcome gate remains **0/30**. No protected outcome field was selected, downloaded, opened or scored. No production artifact, frozen weight, feature contract, Supabase data/schema, schedule or other-agent setting changed.
- Root source/live hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) and free-diagnostic source-rights hold [#1324](https://github.com/MaksimBlud/football-ai/pull/1324) remain open; the current main workflows are not yet protected by those PRs. HUMAN-MERGE remains mandatory.

### 2027-01-01 02:53 UTC — root live-access hold review and free-source candidate screen

- Re-read the exact #1119 diff against main. Its explicit fail-closed inventory covers the free diagnostic, original forward, current-form source capture, current-form forward and frozen-candidate recovery workflows. Each defaults `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`; credential bindings are removed from job-level environments and scoped only to guarded live steps; every artifact upload is gated on successful preceding steps. The workflow-contract tests pin the existing schedules (`13 6 * * *`, `8 8 * * *`, `50 5 * * *`, `18 8 * * *`) and reject unlisted external-I/O entrypoints. No schedule change is part of #1119.
- #1119 remains direct-main, open, non-Draft and mergeable at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`. Dedicated exact-head push run [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) checked out that SHA, passed 119 tests and passed the no-production-`.pkl` guard. All eight PR-event workflows on the same SHA completed SUCCESS. It is the first manual integration candidate; no merge was performed.
- #1324 overlaps the free-diagnostic portion of #1119: the root hold already gates that workflow's fetch and artifact-upload steps, scopes its Supabase credentials to the gated step, and includes it in the external-I/O inventory. Do not merge #1324 independently or stack both without a fresh overlap review; #1119 already supplies the broad default-deny hold.
- A fresh official-docs screen found SoccersAPI as a technically plausible but **not approved** free-source candidate. Its current docs list a Free plan with three selectable leagues and 100 requests/day; its match-stat endpoint is available on Free and exposes per-team goals, corners, yellow/red cards and shot fields. Sources: https://docs.soccersapi.com/guides/plans-and-data-access/ and https://docs.soccersapi.com/stats/match/ . However, its published Terms of Service (last updated 2025-02-22) say the data remains SoccersAPI intellectual property and prohibit modifying or using the material for any public or commercial purpose absent authorization. They do not clearly grant long-term research storage or machine-learning training rights. Source: https://soccersapi.com/terms . Free-plan Serie A coverage and full original-19-feature completeness are also not verified. Therefore no account, key, API request, data capture or credit spend was made; SoccersAPI is HOLD pending written permission and coverage confirmation.
- No change to the original 19-feature contract, frozen candidate SHA, weights, `active_lambda=0`, `shadow_residual_lambda=1`, production artifacts, Supabase data/schema, schedules or other agents. The target-outcome evaluation gate remains **0/30**.


## 2027-01-01 03:55 UTC — fresh main, pre-match quote inventory, StrikerAPI contract recheck

### Main and current workflow state

- Fresh GitHub API read still reports main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`; no V2 change has reached main.
- Main `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its opening snapshot is still dated 2026-10-18. The newer continuity is on this PR branch, not main.
- Main `.github/workflows/serie-a-v2-forward-preview.yml` blob `48ce3b0d8e31c4cf293b94500e9c320047311467` still schedules the original reader at 08:08 UTC and keeps a manual-only paid-workflow subscriber. The main Python entry point still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; a separate earlier workflow step does not make the reader itself source-first.
- Main `serie_a_v2_current_form_source_capture.py` still uses a full `pd.read_csv(BytesIO(raw), low_memory=False)` before date filtering. It is not byte-level outcome-blind. #1308/#1312 remain the required parser/identity fixes.
- Root hold [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, Ready for Review, mergeable, and HUMAN-MERGE only at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`. Exact Push [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) and all 8 PR checks are SUCCESS. Its changed files include all six relevant V2 workflows, including current-form source capture; it removes job-wide Supabase secrets, places them only on gated steps, and gates source/quote/inference and artifact-upload steps behind default-false `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED`. Existing cron expressions are unchanged. Do not merge automatically.

### Fresh actual GitHub Actions evidence

- Current-form source [run #52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752) on main completed SUCCESS. Its real job summary reports candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 10 old-season CSVs, one current-season CSV, 160 completed prior-day 2026/27 feature-input rows, feature-input gate passed, 0 paid calls and 0 Supabase writes. Artifact `18333427450` is 445,436 bytes, SHA-256 `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b`, public-repository artifact, not expired (listed expiry 2027-03-31). No archive contents or target outcome values were opened in this check.
- Free diagnostic [run #52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867) completed SUCCESS and published source artifact `18335524034`, SHA-256 `39962564293994708eae94f4214ac69b54d32264f9de88c5d83ca28f672faf85`.
- Original Forward [run #52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879) completed SUCCESS, 71 tests. Actual log: source artifact `18335524034` and parent run `52981000867` verified; 3,800 historical fixtures and 10 pre-prospective CSVs; `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, 0 paid calls and 0 Supabase writes. Output artifact `18342984246`, SHA-256 `ae0d511c4f504232022d12d883441fb7e88abaacad35096144ef63fa797a1d89`.
- Current-Form Forward [run #52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567) completed SUCCESS, 53 tests. It verified current-form source artifact `18333427450` and its SHA, 3,960 historical rows and 160 feature-input rows; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, 0 paid calls and 0 production/Supabase writes. Output artifact `18343279790`, SHA-256 `85c15b662e70d481aa6aa7895ec20057360bad923e5dfc64f91f3f1c66758144`.
- These runs prove source/test/runtime plumbing only. None produced a real V2 forecast or a prospective comparison.

### Fresh read-only pre-match Supabase aggregate

Only `public.odds_snapshots` timestamp and event metadata were selected; no odds prices, scores, result fields, settlements or target outcomes:

| Serie A metric | Result |
|---|---:|
| Rows | 625 |
| Strict rows where snapshot < created_at < kickoff | 620 |
| Unique strict events | 63 |
| Future strict rows | 0 |
| Latest strict snapshot | 2026-10-13 14:48:53.042620 UTC |
| Latest strict created_at | 2026-10-13 14:48:53.157404 UTC |

The all-league aggregate remains 3,966 total rows, 3,915 strict rows, 327 strict events and 0 future strict rows. No new prospective Serie A quotes are present.

### Current StrikerAPI documentation and the original 19-feature contract

Fresh official documentation recheck:

- [get_game](https://strikerapi.com/docs/get-game) says 5 credits per held match, `game_ids` batches up to 10 matches per HTTP call, and the free plan covers the latest two seasons within 500 credits/month. Its example includes `red_cards`, but the formal response-field list currently enumerates `yellow_cards` and does not enumerate `red_cards`.
- [get_team_stats](https://strikerapi.com/docs/get-team-stats) supports `last` and venue splits, but its documented method aggregates every final match in the season, including league and cup stages. It is not an exact substitute for the original league-only rolling 30-match history builder.
- [get_events](https://strikerapi.com/docs/get-events) costs 10 credits and describes cards, but its formal `events[].type` is only a generic string; it does not define the exact yellow/red/second-yellow counting semantics needed to match Football-Data `HY/AY/HR/AR`.
- [Usage rights](https://strikerapi.com/docs/usage-rights) explicitly allow storage, derived values, research, backtesting and training own models on every plan while the account remains open; raw data/odds may not be redistributed as a dataset/feed/API, and no league rights are granted.

Therefore the current #1288 StrikerAPI bridge remains a promising *free-plan* route, not a proven full-feature source: its adapter can construct the 15 non-card original V2 inputs from exact prior match details, but the four frozen card inputs remain null and use the original frozen imputer. It must not claim 19/19 observed features. No provider key, API call, credit, account access or real response was used in this recheck.

[PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) is still Draft and stacked on #1286; exact HEAD `5f4d5e86d28133c677a8591a4a6a971fbbbaf269` has 3/3 dedicated PR workflows and 2/2 push workflows SUCCESS. Its 25-file / 3,900-addition branch is synthetic/offline only; no live source response or inference is proven. Its ancestors #1242/#1244 are also Draft/offline-only.

### PR dependency and CI refresh

- #1304 exact HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`: 127 tests on exact push and PR runs; Draft child of #1119.
- #1305 exact HEAD `0aca02a39b4cffcc039f1c9de833d7f286e62149`: artifact-catalog hardening; stacked on #1304.
- #1306 exact HEAD `9c39fc8c4ea503dcbe4331f3ff73ff1ceb57534d`: bounded artifact transport/ZIP expansion; stacked on #1305 and fails closed while repository is public.
- #1322 exact HEAD `c835de65e5bacd1d90edea8f0ad5abc88b6c606a`: 150-test dedicated PR validation; stacked on #1306.
- #1323 exact HEAD `cb8adbd0b1518bce035340e04475183a1f0c0984`: 161-test exact push and PR validation; stacked on #1322.
- #1308 exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa`: 135 tests; #1312 exact HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`: 144 tests. Both are Draft children of #1119 and do not change main.
- #678 and #1094 are separate non-Draft direct-main candidates that both touch `serie_a_v2_frozen_shadow_preview.py`; #1094 also touches both forward capture files. Their successful exact-head checks do not prove the branches are conflict-free together. Review/restack sequentially and rerun exact-head CI after integration.
- #1225 current exact HEAD is `7190786fc34d86f60ad64935644ad9ff2dc5d8be`; exact-head Push #53078534139 and all 8 PR validation workflows (including dedicated V2 Shadow Validation #53078540693) are SUCCESS. PR remains open/mergeable, with 6 files, 11,988 additions and 5,585 deletions; full human diff review is still required.

### Source-rights and security holds

- Official [Football-Data fair-use notice](https://football-data.co.uk/contact.php) says automated CSV use for private/academic research is limited to light downloads, at most twice weekly, and excludes AI data-training/commercial bot use. Main current-form capture is daily. Do not continue daily automated collection until rights and the root hold are resolved. #1119 gates this source workflow without changing its cron.
- Supabase project remains ACTIVE_HEALTHY. Public-schema advisor still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS change was made; enabling RLS without policies may break clients.

### Binding model and safety state

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 frozen features and weights unchanged; `active_lambda=0` remains the market, `shadow_lambda=1` research only; stability gate remains FAILED; target-outcome prospective evaluation gate remains 0/30. No Brier/LogLoss comparison exists.

No main update, merge, production `.pkl` change, Supabase write/DDL, paid API request, StrikerAPI call/credit spend, target-outcome read, inference, training, promotion, bet, cron change or other-agent setting change occurred. HUMAN-MERGE remains mandatory.


## 2027-01-01 — existing public V2 source artifacts remain exposed

A fresh GitHub artifact metadata read and the current-main Current-Form Forward workflow confirm three non-expired artifacts in this public repository:

| Artifact | Run | Size | SHA-256 |
|---|---:|---:|---|
| `18333427450` current-form source capture | `52973537752` | 445,436 bytes | `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b` |
| `18335524034` free diagnostic source archive | `52981000867` | 425,065 bytes | `39962564293994708eae94f4214ac69b54d32264f9de88c5d83ca28f672faf85` |
| `18343279790` current-form forward preview | `52999199567` | 446,618 bytes | `85c15b662e70d481aa6aa7895ec20057360bad923e5dfc64f91f3f1c66758144` |

All three were reported not expired, with expiry dates on 2027-03-31. The current-main `.github/workflows/serie-a-v2-current-form-forward-preview.yml` explicitly uploads both `artifacts/serie_a_v2_current_form_forward_preview.json` and `artifacts/serie_a_v2_current_form_sources_used/`; the run log shows that directory is populated from verified source ZIPs. Thus artifact `18343279790` also contains the exact source ZIPs used by the forward preview, not just the small report.

Because the repository is public, these workflow artifacts are not private storage. No artifact bytes were downloaded or inspected and no artifact was deleted. Root hold #1119 prevents future uploads after a human merge but does not retroactively revoke existing artifact access. Treat this as a separate exposure requiring owner review; do not assume the source archives are private.


## 2027-01-01 — StrikerAPI at-time credit plan exact-head refresh

The existing #1288 Draft branch was updated only in `research/MARKET_ANCHOR_V2_STRIKERAPI_CREDIT_PLAN.md` to align its documentation with the endpoint actually used by `serie_a_v2_strikerapi_at_time_quote_capture.py`:

- Current #1288 HEAD: `4c6ff505efa41a4c0e743bee413e93b20e263faa`.
- Exact push runs [#53085746682](https://github.com/MaksimBlud/football-ai/actions/runs/53085746682) and [#53085746997](https://github.com/MaksimBlud/football-ai/actions/runs/53085746997): SUCCESS.
- All 3 PR runs [#53085748399](https://github.com/MaksimBlud/football-ai/actions/runs/53085748399), [#53085748413](https://github.com/MaksimBlud/football-ai/actions/runs/53085748413), and [#53085748433](https://github.com/MaksimBlud/football-ai/actions/runs/53085748433): SUCCESS.
- The exact-head bundle run checked the exact SHA, compiled all source/quote modules, ran nine offline suites (343 tests total), and passed frozen-candidate / production-`.pkl` immutability checks.

The 5-credit `get_line_at_time` endpoint price was already represented by `GET_LINE_AT_TIME_CREDITS=5` and `plan_at_time_cohort_capture_budget`. The documentation now matches the tested **1,882-credit / four-independent-source-batch** 30-event scenario (8/8/8/6, one fresh source bundle per batch, 24-hour source freshness). The 731-credit two-period arithmetic appended in an intermediate draft was withdrawn because it reused stale source data; the historical 881-credit single-source scenario is also not a valid complete cohort budget.

This is still synthetic planning only. No account/key access, estimate-only call, StrikerAPI request, credit spend, target-outcome read, Supabase operation, model inference, training, promotion, or production artifact change occurred. #1288 remains Draft and HUMAN-MERGE only.


## 2027-01-01 04:50 UTC — fresh rights, provider coverage, exact-head and strict pre-match recheck

### GitHub and current-main safety

- Fresh GitHub API read confirms main remains 84c9f61e0750e73d052a600b201c04a912edb5ae. Main PROJECT_CONTINUITY.md blob remains 2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b, opening snapshot dated 2026-10-18; this newer continuity is still on PR #1225, not main.
- Main Current-Form Source Capture workflow is still active. Main source code still fully parses the current-season CSV before date filtering; main Original Forward still calls its saved-quote reader before archive discovery. #1308/#1312 and #1322/#1323 remain unmerged, so neither the byte-level outcome-blind parser nor the source-before-quote reader is yet in main.
- Root hold PR #1119 remains open, non-Draft, direct-main and mergeable at exact HEAD e443383c517fcde8176b9d2bf033c47bf646aa07. Exact push #52384459946 passed 119 tests; all 8 PR workflows on that SHA are SUCCESS. It gates current-form source, original forward, current-form forward, free diagnostic, frozen tests and candidate recovery behind default-false live access without changing existing cron expressions. HUMAN-MERGE only; no merge was performed.
- #1324 overlaps #1119's free-diagnostic workflow hold and must not be independently integrated without a fresh overlap review.

### Corrected characterization of the StrikerAPI integration PR

- PR #1288 is not merely a credit-plan documentation change: it now contains the 25-file integration of exact prior-match StrikerAPI history, a SHA-bound private source bundle, a server-witnessed at-time quote path, and the unchanged original frozen 19-feature manifest.
- Current exact HEAD is 4c6ff505efa41a4c0e743bee413e93b20e263faa; it is still Draft and stacked on #1286 (which is itself Draft and stacked on #1285). It is not a direct-main merge candidate.
- Exact-head push runs #53085746682 and #53085746997, plus PR runs #53085748399, #53085748413 and #53085748433, all completed SUCCESS. The exact-head bundle log ran nine offline suites: 22 + 24 + 78 + 29 + 48 + 14 + 101 + 23 + 4 = 343 tests; frozen candidate and production .pkl immutability guards passed. No live StrikerAPI request or real inference occurred.
- The adapter can build 15/19 observed original source features from exact prior Serie A match details. The four card-derived inputs diff_yellow_5, diff_yellow_10, diff_red_5, diff_red_10 remain null and use only the original frozen imputer. Provider card values are retained only as diagnostics and explicitly not mapped to model features. Do not claim 19/19 observed parity.
- The at-time quote validator uses only books[].at_time and excludes closing/change fields from the model-facing projection. The raw provider response is retained only in the owner-private local capture bundle, not uploaded; this private/raw separation must remain intact.

### Fresh public provider and rights check

- Current StrikerAPI Serie A page, data updated 2026-12-31, lists 160 matches and 14,775 match events for 2026-27 and 380 matches for 2025-26. The free plan covers the latest two seasons. get_game and get_line_at_time are 5 credits per call; get_events(kind=cards) is 10 credits and its documented event type remains a generic string. This is public coverage evidence, not a live authenticated payload or exact fixture-ID comparison.
- StrikerAPI usage rights explicitly allow storage, derived values, research, backtesting and training one's own models on every plan while the account remains open, but prohibit redistribution of raw/bulk odds or data as a standalone feed/dataset. Its terms state that 500 monthly free credits are conditional on account status and do not roll over. No account or API key was accessed; no API call or credit was spent.
- The current tested 30-event at-time plan remains a synthetic 1,882-credit / four independent source batches (8/8/8/6; 498/498/498/388 nominal credits), with a fresh SHA-attested source bundle before each batch and a 24-hour source freshness limit. Account-specific free-credit entitlement is unverified; this is not a guaranteed executable budget.
- The card-field parity hold remains: StrikerAPI's public get_game example and formal field list do not establish the original Football-Data second-yellow accounting for Serie A. Football-Data notes say European games count the initial yellow plus red for a second-yellow dismissal. No authenticated same-match reconciliation exists. Keep all four card inputs frozen-imputed until parity is proven.

### Fresh Football-Data restriction

- The official Football-Data data page, updated 2026-12-31, says the free files are intended for private individuals and academic research, not commercial or AI data-training projects. The current fair data usage notice limits automated downloads to light use, at most twice weekly, and excludes AI data-training projects. The main Current-Form Source Capture is daily and remains active until #1119 is manually integrated. Do not continue automated Football-Data collection or use it for additional model training absent rights clearance. No download was performed in this recheck.

### Fresh Supabase metadata-only recheck

- Strict predicate was explicitly snapshot_time_utc < created_at < commence_time_utc; no equality was counted. All leagues: 3,915 strict rows across 327 events, 0 future strict rows. Serie A: 620 strict rows across 63 events out of 625 total rows; 5 rows are at/after kickoff. Latest strict snapshot is 2026-10-13 14:48:53.042620 UTC, persisted 14:48:53.157404 UTC.
- Serie A 2026-27 league_finished_results query selected only season, match_date, home_team, away_team: 163 metadata rows / 163 unique fixture identities, 2026-08-22 through 2026-12-20. No score, result, goals, odds or settlement fields were selected. The public StrikerAPI season count of 160 and Supabase metadata count of 163 are not directly comparable; do not infer a mismatch without exact identity-set evidence.
- Existing source artifacts remain in the public repository and not expired: 18333427450 (source capture), 18335524034 (free diagnostic) and 18343279790 (current-form forward, including used source ZIPs), all listed with 2027-03-31 expiry. No artifact bytes were downloaded or inspected and none was deleted.

### Binding original V2 state

- Frozen candidate remains MARKET_ANCHOR_1X2_V2, artifact SHA-256 a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, 19 exact ALL_FOOTBALL features, 20×2 weights, 3,799 training rows through 2026-06-30. Candidate blob SHA is ac1303f6b096664983fbf52443bd0a381b23ba21; original feature-builder blob SHA is 401b3a0893371bfa4a488ec92a4a54af2678c8f7.
- active_lambda=0 remains exact de-vigged market; shadow_residual_lambda=1 remains research-only. The original stability gate remains FAILED (prior-season dual-metric wins 2/6; bootstrap probability better than market 0.6831 for Brier and 0.6317 for LogLoss, below the 0.95 requirement). Prospective target-outcome gate remains 0/30; no Brier/LogLoss prospective comparison exists and no superiority claim is permitted.
- No main update, merge, production .pkl change, weight/feature/imputer change, Supabase write/DDL, paid request, StrikerAPI request, target-outcome read, inference, training, promotion, bet, schedule change or other-agent setting change occurred.

## 2027-01-01 05:50 UTC — fresh main, scheduled V2 runtime, provider docs and strict pre-match recheck

### GitHub main and scheduled workflows

- Fresh GitHub branch API confirms main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main remains the older 2026-10-18 snapshot. This update is confined to this documentation PR branch.
- Re-read the four current-main V2 workflow definitions. Current-Form Source Capture is active with cron `50 5 * * *`; Free Real-Quote Diagnostic is active with `13 6 * * *`; Original Forward is active with `8 8 * * *`; Current-Form Forward is active with `18 8 * * *`. No cron was edited.
- The latest scheduled V2 runs visible on main remain Source Capture [#52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752), Free Real-Quote Diagnostic [#52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867), Original Forward [#52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879), and Current-Form Forward [#52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567). All completed SUCCESS on main, but the two forward runs report zero saved quotes and zero V2 previews. The source run is not a new permitted source-rights grant.
- At 2027-01-01 05:50:20 UTC, GitHub's scheduled-run query did not yet show a new 05:50 Current-Form Source Capture run. This is recorded as "not yet visible", not as a workflow failure; scheduled-run dispatch may be delayed. The current-main source workflow remains active until the root hold is manually integrated.

### Exact current PR and workflow safety state

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the direct-main, non-Draft default-deny root hold at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`, based on current main. Its eight PR validations and exact-head push check [#52384459946](https://github.com/MaksimBlud/football-ai/actions/runs/52384459946) are SUCCESS; the push run reports 119 V2 tests and passes the production-`.pkl` guard. It gates the four scheduled V2 workflows and recovery/shadow paths behind default-false live access, scopes credentials to guarded steps, and preserves cron expressions. HUMAN-MERGE only.
- [PR #1324](https://github.com/MaksimBlud/football-ai/pull/1324) is a Draft direct-main hold on the same free-diagnostic workflow already gated in #1119. Its exact HEAD `d0ee7199b2171412695fd800e0109c9f2827b301` has 55 passing tests and its source-fetch/artifact-upload steps were skipped. It overlaps #1119 and must not be merged independently ahead of the root hold.
- [PR #1322](https://github.com/MaksimBlud/football-ai/pull/1322) and [PR #1323](https://github.com/MaksimBlud/football-ai/pull/1323) remain Draft children in the source-before-quote chain. #1323 closes the standalone quote-read bypass; its exact-head dedicated shadow test runs passed 152 tests. Preserve the dependency order and do not merge children before their parent chain.
- [PR #1288](https://github.com/MaksimBlud/football-ai/pull/1288) remains Draft and stacked on #1286. Its exact HEAD `4c6ff505efa41a4c0e743bee413e93b20e263faa` has two push and three PR workflow runs SUCCESS; the exact-head source-bundle validation reports 343 offline tests. No live StrikerAPI request or real inference occurred.
- This continuity PR #1225 is still open, non-Draft, direct-main and mergeable. Its previous exact HEAD `1948b8797ca6b28a7aac9d56e4c3fd3e01274b38` had the exact-head push plus all seven applicable PR validations SUCCESS. The present checkpoint requires a new exact-head run after this documentation commit.

### Safe auto-merge workflow check

- Main's Safe Engineering Agent Auto-Merge run [#53091313399](https://github.com/MaksimBlud/football-ai/actions/runs/53091313399) completed SUCCESS but its job log explicitly reports `SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI`. It did not merge a V2 PR; main SHA remains unchanged. This does not override the V2 HUMAN-MERGE requirement.

### Read-only Supabase pre-match inventory

- A fresh aggregate selected only `league`, `event_id`, `snapshot_time_utc`, `created_at` and `commence_time_utc` from `public.odds_snapshots`; no prices, scores, result fields or settlement rows were selected.
- Strict chronology predicate: `snapshot_time_utc < created_at < commence_time_utc`.
- Result: **3,915** strict pre-match rows across **327** events, **0** future strict pre-match rows. Serie A remains **620** strict rows across **63** events out of 625 total rows; five rows fail the strict persisted-before-kickoff predicate. Latest strict Serie A snapshot remains **2026-10-13 14:48:53.042620 UTC**.
- Supabase security check still reports CRITICAL RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL or write was performed. Enabling RLS without designed policies can block legitimate access; owner review is required.

### Fresh public provider documentation recheck

- Football-Data's current fair-use page still limits automated downloads to manual use or light automation (at most twice weekly) for personal/academic research and explicitly excludes AI data-training projects. The current-main daily automated source fetch is not cleared by this policy. No Football-Data download was performed in this check. Sources: [fair-use policy](https://football-data.co.uk/contact.php) and [data page](https://football-data.co.uk/data).
- StrikerAPI's current `get_events` documentation (last updated within the current day) lists `kind=cards` and a generic `events[].type` string, but does not publish an enumerated card-type schema or the exact second-yellow accounting rule. `get_team_stats` publishes `yellow_cards` and `red_cards_total` as per-match averages over final matches, not a match-specific event record. `get_line_at_time` remains 5 credits per call; no provider call or estimate-only request was made. Sources: [get_events](https://strikerapi.com/docs/get-events), [get_team_stats](https://strikerapi.com/docs/get-team-stats), [get_line_at_time](https://strikerapi.com/docs/get-line-at-time), [usage rights](https://strikerapi.com/docs/usage-rights).
- Therefore the original four card-derived inputs remain unverified and are not mapped from aggregate or ambiguous provider fields. The #1288 path continues to expose only 15 observed original source features and uses the frozen imputer for the four card inputs. No feature, imputer, weight or candidate change is permitted.

### Frozen original model state

- Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order and 20×2 weights remain frozen; training rows remain 3,799 through 2026-06-30.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. The original stability gate remains FAILED and the prospective primary outcome gate remains **0/30**. No Brier/LogLoss prospective comparison or superiority claim exists.
- No main update, merge, production `.pkl` change, model refit, feature/weight/imputer change, Supabase write/DDL, paid request, StrikerAPI request, target-outcome read, inference, training, promotion, bet, cron change or other-agent setting change occurred.


## 2027-01-01 06:51 UTC — run 11 fresh main and runtime recheck

### Fresh main identity and accidental test-file revert

- A fresh GitHub repository read confirms the default branch remains `main`, public, at `84c9f61e0750e73d052a600b201c04a912edb5ae`. Its current commit is dated 2026-12-06 11:05:01 UTC and is explicitly titled `revert accidental V2 test-file addition from research automation`.
- The commit removes only `tests/test_market_anchor_1x2_v2_prospective_runner.py` (862 lines); it does not change model code, the frozen candidate JSON or production artifacts. The current main tree still contains `market_anchor_1x2_v2_shadow.py`, `research/models/market_anchor_v2_serie_a_frozen_candidate.json`, the V2 protocol and `tests/test_market_anchor_1x2_v2_shadow.py`. Do not reintroduce the reverted test file without an explicit owner decision.
- Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; the newer evidence in this PR is still not in main.

### Exact main source-order findings

- Main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes(...)` before `discover_archives(...)` in `main()`. The lower-level per-quote verifier checks a selected source before loading its ZIP, but that does not make the entrypoint source-before-quote: the quote table has already been read. The #1304 → #1305 → #1306 → #1322 → #1323 stack remains necessary and unmerged.
- Main `serie_a_v2_current_form_source_capture.py` still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering by date and later parses the complete raw CSV again to count rows. This is not a byte-level outcome-blind parser. #1308 and #1312 remain unmerged; their exact-head synthetic tests include sentinels proving same-day/future result tails are not decoded by the proposed parser.
- Main `serie_a_v2_current_form_forward_capture.py` does discover and verify a source archive before reading saved quotes. This is a separate, better entrypoint ordering and does not fix the two main-code issues above.

### Fresh scheduled-runtime check at 2027-01-01 06:51 UTC

- The latest scheduled runs returned for the exact main SHA are still the 2026-12-31 runs: Current-Form Source #52973537752 (13:31:09 UTC), Free Real-Quote Diagnostic #52981000867 (14:22:48 UTC), Original Forward #52997862879 (16:16:23 UTC), and Current-Form Forward #52999199567 (16:25:21 UTC). All four completed SUCCESS, but the original/current-form forward runs had zero saved quotes and zero V2 previews.
- No newer scheduled V2 source/diagnostic/forward run appeared in the latest main schedule-run listing by 2027-01-01 06:51 UTC. The V2 workflow metadata still reports the workflows as active; do not infer they were disabled. The newer main run #53101014902 at 06:31:35 UTC is `Serie A Results Sync`, not a V2 source or quote run.
- The four older run artifacts remain non-expired: #18333427450 (445,436 bytes; SHA-256 `87c8ea76a4e8cbdee5f5a4a4617114c7ee53af64f0935d3bfc4a3807b60afe2b`), #18335524034 (425,065 bytes; SHA-256 `39962564293994708eae94f4214ac69b54d32264f9de88c5d83ca28f672faf85`), #18342984246 (1,459 bytes; SHA-256 `ae0d511c4f504232022d12d883441fb7e88abaacad35096144ef63fa797a1d89`), and #18343279790 (446,618 bytes; SHA-256 `85c15b662e70d481aa6aa7895ec20057360bad923e5dfc64f91f3f1c66758144`). Metadata shows 2027-03-31 expiry. No artifact bytes were downloaded, inspected or deleted.

### Fresh pre-match Supabase aggregate

- Read-only SQL selected only league, event identity, snapshot timestamp, persistence timestamp and kickoff timestamp from `public.odds_snapshots`; no prices, score, result, goals or settlement fields.
- Strict predicate remained `snapshot_time_utc < created_at < commence_time_utc`. All leagues: 3,915 strict rows across 327 events, zero future strict rows. Serie A: 620 strict rows across 63 events, 625 total rows; five rows fail the strict chronology condition. Latest strict Serie A persistence time remains 2026-10-13 14:48:53.157404 UTC. No new future Serie A quote evidence exists.

### Exact-head PR state refresh

- #1119 remains open, non-Draft, direct-main and HUMAN-MERGE only at `e443383c517fcde8176b9d2bf033c47bf646aa07`; exact push #52384459946 and all eight PR workflows passed. It remains the root default-deny candidate; no merge was performed.
- #1304 exact HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1`, #1305 `0aca02a39b4cffcc039f1c9de833d7f286e62149`, #1306 `9c39fc8c4ea503dcbe4331f3ff73ff1ceb57534d`, #1308 `0db9f442267a41d12e29e4ef4dab8283c4e259aa`, #1312 `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb`, #1322 `c835de65e5bacd1d90edea8f0ad5abc88b6c606a`, and #1323 `cb8adbd0b1518bce035340e04475183a1f0c0984` all have successful exact push and/or PR validation runs recorded for their respective HEADs. Their branch dependencies must be respected; none is in main.
- #1324 exact HEAD `d0ee7199b2171412695fd800e0109c9f2827b301` has successful PR validations, but no push run was returned for that SHA. It overlaps the free-diagnostic hold already covered by #1119 and must not be independently integrated without another overlap review.
- #1288 remains Draft and stacked on #1286; its 343 tests are offline/synthetic only. No live StrikerAPI response, credit spend or real inference is proven.

### Current provider-doc recheck

- Official StrikerAPI `get_line_at_time` documentation was freshly crawled on 2027-01-01 and still prices the endpoint at 5 credits per call; its response exposes both `at_time` and `closing`. The V2 adapter must continue to consume only the requested `at_time` projection and exclude closing/change fields from model inputs.
- Official `get_events` documentation was freshly crawled on 2027-01-01 and exposes `kind=cards` for 10 credits, but `events[].type` remains a generic string. It still does not establish exact Football-Data second-yellow/red counting semantics. The four frozen card-derived features remain unverified and must use the original frozen imputer.
- No StrikerAPI key/account was accessed, no API or estimate-only request was made, and no credits were spent. The 15-observed / 4-imputed status remains unchanged.

### Binding original V2 state

- Frozen candidate artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; the candidate JSON blob SHA is `ac1303f6b096664983fbf52443bd0a381b23ba21`. The 19-feature order and 20×2 weights remain unchanged; training rows remain 3,799 through 2026-06-30.
- Stability gate remains FAILED; prospective primary outcome gate remains 0/30. No Brier/LogLoss prospective comparison or superiority claim exists. `active_lambda=0` remains the exact de-vigged market; `shadow_lambda=1` remains research-only.
- No main update, merge, production `.pkl` change, model refit, feature/weight/imputer change, Supabase write/DDL, paid request, StrikerAPI request, target-outcome read, inference, training, promotion, bet, cron change or other-agent setting change occurred.


### 2027-01-01 — independent continuity archive preservation check

- Independently compared the current-main `PROJECT_CONTINUITY.md` at base blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` with the two archive files in this PR.
- Current-main file: 279,733 characters / 6,152 lines / 3,989 nonblank lines. Archive part 1: 433,897 characters; part 2: 608,042 characters. The two files plus the single joining newline total 1,041,940 characters, matching the PR body's stated archived audit-trail length.
- All **3,989 nonblank lines** from current main were found as exact line matches, in original order, in the concatenated archive files. This is an independently verified ordered line-preservation check; it is not a byte-for-byte comparison of the reorganized archive files.
- The continuity PR therefore does not simply discard the current-main nonblank history. The snapshot/archive structure still requires human review, especially because the PR is 191 commits ahead and changes six files. HUMAN-MERGE remains mandatory.


### 2027-01-01 — fresh open-PR dependency and rights-gate audit

- A fresh V2-focused open-PR search shows the active source chain is larger than the previously highlighted #1119/#1304/#1308/#1312/#1323 set. Do not treat any stacked branch as independently mergeable merely because it is marked mergeable. Preserve each exact base/head dependency.
- **#1313 StrikerAPI runtime rights gate** is non-Draft but stacked on #1302 (which is itself stacked on #1299), not on main. Exact HEAD `36baead62cf0e60b7e7fca24c5f22460764a84e3`; exact push #52536305878 and PR #52536314619 SUCCESS. Its job log proves 15 rights-gate tests plus 37 private-capture, 22 target-quote, 50 at-time, and 6 list-games tests (130 total), exact checkout and frozen candidate/production-artifact guards. It invokes a SHA-pinned rights gate before all four direct provider POST clients.
- The manifest PR #1149 is still Draft and not in #1302's base. Its pinned manifest blob `e501d4169d171a5054206998f2f7c3dbab36e43e` records HOLD, `source_capture_allowed=false`, `frozen_inference_allowed=false`, `project_model_training_allowed=false`, and no project-specific upstream-rights clearance. Therefore #1313 deliberately denies all provider POSTs. This is a safe deny-by-default control, not permission to call StrikerAPI.
- Critical integration gap: the #1288 branch's `serie_a_v2_strikerapi_private_capture.py`, `serie_a_v2_strikerapi_target_quote_capture.py`, and `serie_a_v2_strikerapi_at_time_quote_capture.py` have different blob SHAs from the #1313 versions and contain direct `.post()` calls without importing/invoking the rights gate. The history adapter itself makes no POST. No API call was made. Do not use #1288 for live capture until its clients are reconciled with the SHA-pinned rights gate and the project HOLD is separately cleared.
- **#1294 frozen-candidate/market-anchor test guard** is a direct-main, non-Draft PR at exact HEAD `3529d645d066575e141bd3695301b8894405c7f0`. PR validation #52698987995 checked out that exact HEAD, ran 16 tests successfully, and passed the production-artifact guard; all seven repository PR validations succeeded. It pins the original candidate SHA/fingerprint, 19-feature order, 20×2 weights, imputer/scaler, lambdas, failed stability gate and original Bet365 → Pinnacle → Average market-source fallback. It changes tests/workflow only, not the model or candidate. #1214 and #1295 are confirmed closed/unmerged as superseded by #1294. This is a small HUMAN-MERGE candidate.
- **#1241 offline credit planner** is direct-main, non-Draft at HEAD `5167bf9f25778fbbfee7e02b9e3fa44d015cebdf`. Dedicated exact-head push #52820189019 ran 59 primary plus 16 rolling-cohort tests (75 total) and passed frozen candidate/.pkl guards; all seven PR validations passed. Its 581-credit calculation is for one target's 30-match feature window, not a 30-primary-event prospective cohort. Do not substitute that number for the separate synthetic multi-window 30-event estimate in #1288; neither is an account balance or authorization.
- **#1321 OpenPlay audit** is direct-main, non-Draft at HEAD `99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1`; dedicated push #52976928660 and all seven PR validations succeeded. Its actual offline job ran 13 tests. Decision remains HOLD: no 2026/27 feed, upstream WhoScored/Opta rights chain unverified, release bytes/SHA not verified, and card semantics not proven. No release data was downloaded.
- #1310 remains Draft and explicitly keeps all four card-derived V2 features ineligible. #1320 remains Draft and is a schedule-response semantic guard stacked on #1307; it does not authorize provider capture. #1324 remains Draft and overlaps the root default-deny coverage in #1119.
- #1119 remains the root direct-main default-deny handoff; #1304 → #1305 → #1306 → #1322 → #1323 and #1308 → #1312 remain stacked source-order / outcome-blind parser work. No branch was merged and no provider call was made.


## 2027-01-01 07:56 UTC — run 12 fresh-main, exact-head CI, source-rights and Supabase security recheck

### Fresh main and direct source inspection

- Fresh default-branch SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Main `serie_a_v2_current_form_source_capture.py` blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering by capture date and before excluding the result-bearing FTR/FTHG/FTAG columns. A successful scheduled run is therefore not proof of byte-level outcome blindness. Keep the #1308 → #1312 parser/identity chain stacked on #1119; do not duplicate it on main.
- Main `serie_a_v2_forward_capture.py` still reads saved quotes before discovering/attesting source archives. Main workflow blob `.github/workflows/serie-a-v2-forward-preview.yml` is `48ce3b0d8e31c4cf293b94500e9c320047311467`; it still exposes job-wide Supabase credentials and leaves the live source/quote steps unguarded. The corresponding source-before-quote and root default-deny changes remain in #1304 → #1305 → #1306 → #1322 → #1323 and #1119, not main.
- Main free-diagnostic workflow blob is `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`; it still has job-wide Supabase credentials and an unguarded daily public-CSV fetch. The rights HOLD and fail-closed change remain in #1324 and #1119; no schedule was edited.

### Actual main runtime logs (metadata-only review)

- Current-form source run [#52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752) completed successfully on main. Its log reports 160 completed primary events for the feature-input gate, 160 prior-day current-season rows, 10 historical files plus the current-season file, and candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. This 160-row source-input gate is not the independent 30-primary-event target-outcome gate. Because the main parser fully reads the CSV before filtering, this run is not accepted as outcome-blind source evidence.
- Free diagnostic run [#52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867) completed successfully but reported `quoted_fixtures=0`, `feature_rows_with_all_19_observed=0`, `diagnostic_scored=0`, `paid_provider_requests=0`, and `supabase_writes=0`.
- Original Forward run [#52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879) completed successfully in `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET` mode: 10 verified historical source files, source artifact SHA verified, 3,800 historical results, zero forecasts, zero quotes seen, zero future quotes checked, zero paid calls and zero Supabase writes. The quote query still occurs before source discovery in main; the zero-row response does not repair that ordering defect.
- Current-form Forward run [#52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567) completed successfully with a verified source artifact, 160 current-season history rows, zero quotes seen, zero shadow forecasts, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero writes.
- These are technical no-data/no-prediction runs, not real prospective V2 forecasts and not evidence of predictive quality.

### Newly verified direct-main PRs and merge dependency

- **#678** remains open, non-Draft and directly based on main at exact HEAD `73955aa6544755f8c4656c80263fa526efb8297e`. All 7/7 PR validation workflows passed; its exact-head Serie A Frozen V2 Shadow Tests run #53058922608 reports **115 passed**. It adds recursive normalized outcome-alias rejection and rejects timezone objects with no UTC offset before archive, quote or inference access.
- **#1094** remains open, non-Draft and directly based on main at exact HEAD `2329a3d1846b5283029702c3379805d57f2e635b`. All 7/7 PR validation workflows passed; its exact-head shadow test run #53058886005 reports **102 passed**. It requires persisted quote chronology `snapshot_time_utc < created_at < kickoff` and `created_at <= as_of`.
- These PRs overlap in `serie_a_v2_frozen_shadow_preview.py`, `tests/test_serie_a_v2_frozen_shadow_preview.py` and `tests/test_serie_a_v2_live_diagnostic_report.py`. Do not merge them independently as if they were disjoint. Integrate one, restack the other on the resulting main, resolve the shared-file overlap, and rerun the full exact-head matrix before either manual merge.
- #1119 remains the root direct-main default-deny PR, non-Draft at `e443383c517fcde8176b9d2bf033c47bf646aa07`, with 8/8 exact-head PR validations successful. #1304, #1308, #1312, #1322 and #1323 remain stacked; their exact-head shadow runs are successful but none is on main. #1324 remains Draft and overlaps the root free-diagnostic hold.
- #1091 is the existing direct-main Open-Matchday rights-audit PR, non-Draft at `bf4ea27b3a13d029faca3066ecdb88362a840d9b`, with 7/7 PR validations and two dedicated offline source-audit jobs (Python 3.11 and 3.12) successful. It already records non-commercial compilation terms, unresolved upstream rights, incomplete field-level provenance, and HOLD. Do not create a duplicate Open-Matchday audit.
- #657, #659 and #660 remain confirmed merged (2026-10-14); no reimplementation is needed.

### Fresh public source-rights screen

- Football-Data's official contact/fair-use page is marked updated 2026-12-31. It limits automated access to light use at most twice weekly for private personal betting or academic research and expressly excludes commercial or AI data-training projects. The existing daily 05:50/06:13 UTC V2 source-fetch workflows must remain held pending explicit rights; no new fetch was made. See https://football-data.co.uk/contact.php and https://football-data.co.uk/data.
- The current Open-Matchday README advertises 147 competitions and daily 2026/27 data, while the repository About text still says 75 competitions. Its CITATION file declares `license: other` and points to DISCLAIMER.md. The disclaimer limits the compilation to informational, non-commercial use, prohibits sale/paid access, and says upstream provider terms remain binding. The existing #1091 audit already concludes HOLD; no CSV or archive was downloaded.
- Initial metadata-only review of Gamblistics' Hugging Face dataset shows CC-BY-NC-4.0, a 2026-09-21 update, 1,190 match rows and 810 match-stat rows, with coverage described as recent EPL seasons. It is non-commercial and too narrow/stale to replace the original V2 multi-league source path. No dataset file was downloaded.
- Current StrikerAPI docs still price `get_line_at_time` at 5 credits and `get_events` at 10 credits; `get_line_at_time` exposes the requested `at_time` and closing line, so only the requested as-of projection may ever be considered. `get_events` is refreshed after full time and is not an as-of feed for the current fixture. StrikerAPI's rights summary permits storage/derived research and model training while the account remains open, but its timing-and-rights page says it does not publish a source list per dataset and does not grant league rights. Existing #1149/#1313 HOLD remains binding; no key, estimate-only call, API request or credit spend occurred.

### Read-only Supabase pre-match aggregate and security advisory

- `public.odds_snapshots` has RLS enabled. A new aggregate selected only league, event identity and timestamps and applied `snapshot_time_utc < created_at < commence_time_utc`: **3,915 strict timestamp-valid pre-match rows across 327 events**; **0 future strict rows/events**. Serie A remains **620 rows / 63 events**, latest strict snapshot **2026-10-13 14:48:53 UTC**. These counts are unchanged from the prior audit; no odds values, scores or target outcomes were selected.
- Supabase Advisor again reports RLS disabled on five public tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. Advisor classifies this as critical exposure to anon/authenticated roles. No DDL or policy change was executed; enabling RLS without suitable policies may break legitimate application access. The owner must design and review table-specific policies before any remediation.

### Binding model and safety state

- Original frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; exactly 19 original ordered features and the original 20×2 weights remain unchanged.
- Stability gate remains FAILED; prospective primary completed-event target-outcome gate remains CLOSED at 0/30. No independent prospective Brier or LogLoss exists and no superiority over market is claimed. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only.
- No merge, main write, production `.pkl` change, model refit, feature/weight/imputer change, Supabase write/DDL, paid request, StrikerAPI request, target-outcome read, inference, training, promotion, bet, cron change or other-agent setting change occurred.


## 2027-01-01 08:04 UTC — rights gate integrated into the witnessed StrikerAPI feature branch

- Updated the existing Draft PR #1288 branch (not main) with exact HEAD `1cf40803644c9d4adc7567725e9fb850a2e6499d`. Its base remains the #1286 server-witness branch; it is still Draft and must not be merged independently of its parent.
- The previous #1288 HEAD `9c3f1b6cf52c6aeac4b9b0c4d36ed1d13b0ca2ea` exposed an integration-test issue: two synthetic feature-manifest tests exercised the new production rights gate without a test-only fake authorization. They failed 2/78; this was not a provider failure. Added test-scoped monkeypatches only to those two synthetic integration tests. No production gate or manifest permission was weakened.
- At final HEAD, the SHA-pinned runtime gate module is `serie_a_v2_strikerapi_rights_gate.py` (blob `5a15bd315adda3fd8d7283dfbd812b4190b9eccb`) and the exact manifest is `research/source_rights/strikerapi_v2_candidate.json` (Git blob SHA-1 `e501d4169d171a5054206998f2c7d3cbab36e43e`). The manifest decision remains `HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED`; source capture, frozen inference and project model training remain false, and project-specific upstream rights clearance remains unproven.
- The gate is now invoked before API-key validation, source-bundle access or HTTP session use in all three direct provider POST clients: `get_game`, legacy `get_line_movement`, and `get_line_at_time`. The legacy `get_line_movement` endpoint is rejected even under a synthetic otherwise-allowed manifest; only the selected `get_line_at_time` endpoint is eligible after all independent rights and coverage gates pass.
- Four new offline tests verify exact manifest SHA/HOLD, zero HTTP POSTs across all three clients, rejection of legacy `get_line_movement`, and guard-before-POST inventory. Existing synthetic client tests patch only the gate function in their own test fixtures. No live provider request, estimate-only call, API key/account access or credit spend occurred.

Exact final-HEAD validation:
- Push [#53110544924](https://github.com/MaksimBlud/football-ai/actions/runs/53110544924) — SUCCESS; exact checkout, 78 tests passed, fail-closed rights-gate regression passed, frozen candidate and production artifact guards passed.
- Push [#53110544933](https://github.com/MaksimBlud/football-ai/actions/runs/53110544933) — SUCCESS; 78 tests passed, rights-gate regression and immutability guard passed.
- PR [#53110550659](https://github.com/MaksimBlud/football-ai/actions/runs/53110550659) — SUCCESS; exact-head source-bundle validation.
- PR [#53110550674](https://github.com/MaksimBlud/football-ai/actions/runs/53110550674) — SUCCESS; verified source-bundle validation.
- PR [#53110550694](https://github.com/MaksimBlud/football-ai/actions/runs/53110550694) — SUCCESS; private-capture and fail-closed rights-gate validation.

The branch remains Draft and stacked. The successful offline CI proves that the current HOLD is enforced before network access; it does not grant provider rights, prove the 19-feature source contract, authorize live capture or open the prospective target-outcome gate.


## 2027-01-01 08:06 UTC — Open-Matchday latest metadata refresh and blinding hygiene

- Rechecked the public `oladeeayo/open-matchday` default branch at commit `50636d7ac71b48885728c395d62ecc861f0c5164`, `Daily data refresh 2027-01-01`, committed 06:18:38 UTC. Only repository documentation and aggregate build metadata were inspected; no results/fixtures CSV, ZIP, raw match row or provider API was fetched.
- Current README blob `a8767cabcfe8fb6c5e23ab2431cf3ec35dd61ab7` advertises 147 competitions, 2026/27, daily updates, match statistics and pre-match odds. Current DISCLAIMER blob `198a9cc33cfe25534213a38346d7f10e07e6a1a9` says informational, non-commercial use only, prohibits selling/licensing/sub-licensing or charging for access, and leaves each upstream provider's terms binding. CITATION blob `8fb52748380a11b582dc600d8a77a73279ef8ce5` declares `license: other` and points to the disclaimer. Current LEAGUE_INDEX blob `fb1ddee2044309015237e1a393c12f29bf65589c` lists the top-five leagues' mixed sources as fixturedownload, ESPN and fd.co.uk. Current DATA_DICTIONARY blob `640dc58c2de961afbdb9b3960a71216ecb230223` still says its results header is identical for 75 competitions, conflicting with the README's 147. Current aggregate build-summary blob `ef1008d983c9c186e84c5c99be53a15703e198b2` reports generation at 06:10:33 UTC.
- The current documentation is not sufficient to prove per-field upstream rights, stable field definitions, full 2026/27 card coverage, source timestamps, or source-before-quote chronology. The non-commercial compilation restriction and upstream restrictions remain disqualifying for the project's commercial use; do not download or integrate this source. Existing #1091 already contains a non-commercial/upstream-rights HOLD audit, but its pinned build snapshot is 2026-12-04 and is stale for current coverage claims. Do not create another duplicate audit.
- **Blinding hygiene:** separate open Draft PR #1215 explicitly records that a result-bearing 2026/27 CSV was inadvertently opened during its earlier repository-path check; it quarantines those rows and says not to use them for features, forecasts, cohorts or evaluation. Do not use any #1215 result data or claim that branch is outcome-blind. This run did not open a raw CSV or target-cohort outcome. The public DATA_DICTIONARY contains a documentation example row with a past 2026/27 score; that example was not used for any V2 calculation, feature, cohort or evaluation. If the project gate treats any such documentation example as protected, mark this metadata review as exposed and quarantine it too.
- No new source-audit PR was created. #1091 remains the existing rights audit; #1215 remains a separately documented blinding-incident branch. Both conclusions remain HOLD pending source-specific upstream permissions and a field-by-field, timestamped provenance proof.

## Run 11 follow-up — 2027-01-01 10:06 UTC

### Fresh main and live runtime

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge was performed.
- Re-read the active Original Forward workflow. Its last found main run is [#52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879); it completed without a usable quote/preview cohort (0 quotes, 0 future quotes, 0 V2 previews). The latest found Current-Form Forward [#52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567) has 0 quotes and 0 current-form shadows. Free Diagnostic [#52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867) has 0 quoted fixtures and 0 scored diagnostics. Current-Form Source Capture [#52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752) reports 160 feature-input rows; that is not a prospective outcome cohort.
- No newer V2 scheduled run was found in the repository's scheduled-run listing through 2027-01-01 09:57 UTC. Do not infer a live run or a prediction from the absence of a run.
- Main still has the Original Forward source/quote ordering defect and the full-CSV outcome-blind parser defect. Existing fixes remain in the open stacked chains: #1304 → #1305 → #1306 → #1322 → #1323, and #1308 → #1312. Do not duplicate or merge these branches independently.

### Open integration state

- Root default-deny hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; 8/8 exact-head PR workflows passed and the dedicated shadow suite logged 119 tests. HUMAN-MERGE only.
- #678 and #1094 are both open, non-Draft, direct-main PRs but overlap in `serie_a_v2_frozen_shadow_preview.py`, `tests/test_serie_a_v2_frozen_shadow_preview.py`, and `serie_a_v2_live_diagnostic_report.py`. Do not merge either independently; restack/integrate first.
- #1324 overlaps the free-diagnostic workflow already gated by #1119; do not merge it independently.
- #1091 has been refreshed rather than duplicated. Its current HEAD is `b4b2a1b4914e4af886a1ebc5fd24dacfaf5efaa8`; exact Push and PR audit both passed 8 tests on Python 3.11 and 3.12 with the production `.pkl` guard, and all six repository PR validations passed. It remains a source HOLD, not an integration authorization.

### Open-Matchday metadata refresh — no dataset rows opened

- Current upstream main is `50636d7ac71b48885728c395d62ecc861f0c5164`, committed 2027-01-01 06:18:38 UTC. The pinned build summary was generated 2027-01-01 06:10:33 UTC; Serie A aggregate metadata reports 160 results, 220 fixtures, latest result date 2026-12-20, no build errors/warnings. The `corners=0` and `flashscore_stats=8` counters have undocumented semantics and are not row-coverage evidence.
- Current README names FotMob and Flashscore as enrichment sources; the row-level `source` enum and DISCLAIMER provider-terms table omit both. Upstream rights, field-level provenance, exact per-match coverage, and 19-feature parity remain unverified. The source remains non-commercial and HOLD.
- During documentation-only inspection, one result-bearing current-season example embedded in DATA_DICTIONARY was visible. No values were used; no dataset CSV or release row was opened. This is recorded as a potential protected 2026/27 documentation-example exposure and excluded from all model work. It does not count toward the prospective cohort. The 30-primary-completed-forecast outcome gate remains CLOSED at 0/30.

### Supabase pre-match-only audit

- SELECT-only aggregate on `public.odds_snapshots` used league, event identity and timestamps only; no odds prices or result fields were selected.
- Total 3,966 rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 51 are late; 327 unique events have strict pre-match rows; future strict rows/events: 0. Serie A: 625 total / 620 strict / 5 late; latest strict snapshot 2026-10-13 14:48:53 UTC.
- No Supabase write or DDL occurred. The separate public-schema metadata audit still reports RLS disabled on `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`; surface this as a security issue, but do not enable RLS without reviewed policies.

### Frozen V2 state

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, and prospective gate CLOSED 0/30. No weights, feature definitions, scaler, imputer, production `.pkl`, Supabase data/schema, schedules, or other-agent settings changed. No Brier/LogLoss comparison on an admissible independent cohort exists; no superiority claim is made.


## Run 11 follow-up — 2027-01-01 10:48 UTC — exact main workflow and runtime recheck

### Main workflow definitions (read-only)

Fresh default-branch SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The four original V2 workflow definitions are still active in GitHub Actions:

| Workflow | Main file blob | Schedule (UTC) | Current-main access shape |
|---|---|---:|---|
| Free Real-Quote Diagnostic | `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb` | `13 6 * * *` | Public Football-Data fetch is still unconditional; Supabase URL/key are job-wide |
| Original Forward-Only Preview | `48ce3b0d8e31c4cf293b94500e9c320047311467` | `8 8 * * *` | Supabase URL/key and GitHub token are job-wide; quote read precedes source-archive discovery |
| Current-Form Source Capture | `9722416862b42d55ff7181003353c39620f23cf2` | `50 5 * * *` | Supabase URL/key are job-wide; current-season CSV is fetched and fully parsed |
| Current-Form Forward-Only Preview | `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35` | `18 8 * * *` | Supabase URL/key and GitHub token are job-wide |

These are existing schedules; this audit did not edit or dispatch any workflow. The root default-deny PR #1119 already removes job-wide credentials and gates external steps in these workflows. The additional #1324 source-specific gate overlaps the free-diagnostic workflow already changed by #1119; do not merge #1324 independently without restacking/reviewing the combined diff.

### Source/quote call-order and parser recheck

- In main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014`, `main()` still calls `fetch_saved_upcoming_serie_a_quotes(...)` before `discover_archives(...)`. The source-before-quote fix remains in the stacked chain #1304 → #1305 → #1306 → #1322 → #1323.
- In main `serie_a_v2_current_form_forward_capture.py` blob `326ac1921ce901a31aa6d73e6cbddb0782071964`, `main()` verifies the latest source archive before creating the Supabase client, but then calls the quote reader without `source_after_utc`. The server-side source cutoff and strict persisted quote timestamp are still only in open PRs #1322 and #1094; they are not in main.
- In main `serie_a_v2_current_form_source_capture.py` blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`, `validate_current_season_csv()` still calls `pd.read_csv(BytesIO(raw), low_memory=False)` before date filtering and result-field exclusion. The byte-prefix outcome-blind parser remains in #1308, with identity restack #1312.
- Main `serie_a_v2_frozen_shadow_preview.py` blob `799d2e2f8e6f5733e2d2310c7d02546b00714268` still has the smaller top-level forbidden-key guard. The recursive normalized alias guard and timezone-offset checks remain in #678; #678 overlaps #1094 on forward modules/tests and must be integrated rather than independently merged.

### Actual Actions run-list window

- Read-only GitHub Actions run listing for main, `created=2027-01-01T06:00:00Z..2027-01-01T10:48:00Z`, returned 93 runs.
- No run in that returned window used any of the four original V2 workflow names/paths above. The only relevant name matches were the unrelated `Serie A Live Cycle` (#53108126528, failure), `Multi-Market V2 Cycle` (#53107811774, success), and `Serie A Results Sync` (#53101014902, success). None is evidence of an Original MARKET_ANCHOR_1X2_V2 forward capture.
- Do not infer a V2 quote capture or prediction from unrelated workflow success. No new original-V2 source archive, quote cohort, or prospective forecast was established in this window.

### Supabase timestamp-only confirmation

A fresh SELECT-only aggregate on `public.odds_snapshots` used only `event_id`, `league`, `snapshot_time_utc`, `created_at`, and `commence_time_utc`. The strict test remains `snapshot_time_utc < created_at < commence_time_utc`: 3,966 total rows, 3,915 strict pre-match rows, 51 late rows, 327 unique strict events, and 0 strict future rows/events. Serie A remains 625 total / 620 strict / 5 late / 63 strict events; latest strict persisted observation is 2026-10-13 14:48:53 UTC. No odds values, scores, result fields, or settlement data were selected.

### Binding interpretation

The live main workflows remain technically active but do not currently provide a newly evidenced Original V2 prospective cohort. The already-prepared root hold and chronology/parser chains are the correct work items; no duplicate implementation was created. Original candidate SHA, ordered 19 features, 20×2 weights, scaler, imputer, `active_lambda=0`, `shadow_lambda=1`, failed stability gate and 0/30 target-outcome gate remain unchanged. No Brier/LogLoss superiority claim is supported.


## Run 11 follow-up — exact-head CI audit and repair — 2027-01-01 10:56 UTC

### Correction to the previous continuity checkpoint

The 8/8 PR validations on continuity HEAD `9ac723c4e82b261a26acb373a1f1b512df370af5` completed successfully, including the 11-test Market Anchor V2 Shadow Validation. However, that V2 workflow in main uses `actions/checkout@v4` without an explicit `ref` and has no `git rev-parse HEAD` assertion. The PR event is therefore a merge-ref validation, not proof that the exact PR head was checked out. The branch-only `v2-continuity-exact-head-validation.yml` has no corresponding run on this head. Do not describe the 9ac7 checks as exact-head CI.

### Exact-head hardening in the two original V2 shadow workflows

- [PR #1086](https://github.com/MaksimBlud/football-ai/pull/1086) now pins checkout to `github.event.pull_request.head.sha || github.sha` and fails closed unless `git rev-parse HEAD` equals that SHA. Current HEAD: `bb7ab644d0cbc5131e865eee1ecf763620d9c853`. Its Market Anchor 1X2 V2 Shadow Validation run [#53128289459](https://github.com/MaksimBlud/football-ai/actions/runs/53128289459) verified the exact SHA and passed 15 tests; the production `.pkl` guard passed. All 7/7 PR validation workflows completed SUCCESS.
- [PR #1085](https://github.com/MaksimBlud/football-ai/pull/1085) now applies the same exact-head checkout and fail-closed SHA assertion to the Serie A Frozen V2 Shadow Tests matrix on Python 3.11 and 3.12. Current HEAD: `34a41dc1041ec3d8aea5abad6b0af85bcc172a33`. Run [#53128521797](https://github.com/MaksimBlud/football-ai/actions/runs/53128521797) passed on both Python versions: **88 tests on 3.11 and 88 tests on 3.12**, exact-head assertion PASS, production `.pkl` diff guard PASS. All 7/7 PR validation workflows completed SUCCESS.
- The first #1085 exact-head attempt (`eba94242307ee5e1e765586664584e1a8803a617`) passed the 88-test suites on both versions but the artifact guard failed because `git fetch origin main --depth=1` left no merge base for `origin/main...HEAD`. The current head fixes the guard by fetching full main history; the new exact-head run passed. This was a CI guard defect, not evidence of a production `.pkl` change. The PR diff contains only the workflow, runtime lock and test files.
- #1085 and #1086 share the identical locked dependency blob `cfde9b41f29de6e1798d86907139270039adcf32`. Their workflow/test changes are separate, but review the shared lock as one identical addition; no merge has occurred.

Both PRs remain open, non-Draft, direct-main and mergeable. HUMAN-MERGE remains mandatory. This exact-head improvement is CI-only: no provider calls, source reads, Supabase writes, inference on real fixtures, model-weight changes or production artifact changes occurred.

## 2027-01-01 11:59 UTC — source-parent completion cutoff correction

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update was made.
- A source-before-quote audit found a gap in the stacked Original Forward chain (#1304 → #1322 → #1323): the source artifact is created before its parent GitHub Actions run completes, but the saved-quote query used artifact `created_at` as its lower bound. A quote snapshot between artifact creation and successful parent-run completion could be returned by Supabase before the later per-quote check rejected it. This did not admit a V2 preview, but it violated the intended read-order boundary.
- Draft PR [#1325](https://github.com/MaksimBlud/football-ai/pull/1325), stacked on #1323, changes the server-side lower bound to the exact verified parent `run_completed_at_utc`, and requires both `snapshot_time_utc` and database `created_at` to be strictly later. The Current-Form Forward caller now uses its already authenticated parent-run completion timestamp as well.
- Exact HEAD `4d82e7fb8f446eb04071c6efe79c00e92a9c4608`: Push run [#53135242618](https://github.com/MaksimBlud/football-ai/actions/runs/53135242618) and PR run [#53135246532](https://github.com/MaksimBlud/football-ai/actions/runs/53135246532) both SUCCESS; 163 tests passed in each run, exact checkout verified, production `.pkl` guard passed. One expected archive-fixture duplicate-name warning remains. PR is still Draft and mergeable; no merge performed.
- Regression fixture explicitly covers a quote snapshot at 15:00:30 UTC, after artifact creation at 15:00 UTC but before the source workflow completes at 15:01 UTC; the server-side cutoff excludes it before any quote row is returned.
- Real main-run metadata independently confirms the same 3-second artifact/parent-completion gap in both source chains: Free Real-Quote Diagnostic [#52981000867](https://github.com/MaksimBlud/football-ai/actions/runs/52981000867) created artifact #18335524034 at 14:23:39 UTC and completed at 14:23:42 UTC; Current-Form Source Capture [#52973537752](https://github.com/MaksimBlud/football-ai/actions/runs/52973537752) created artifact #18333427450 at 13:32:01 UTC and completed at 13:32:04 UTC. Their downstream Original Forward [#52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879) and Current-Form Forward [#52999199567](https://github.com/MaksimBlud/football-ai/actions/runs/52999199567) each read zero quotes, so no quote was actually exposed in these runs; the 3-second race window was real and the new cutoff closes it.
- Supabase SELECT-only timestamp aggregate at 11:58 UTC still shows 3,966 rows, 3,915 strict pre-match rows, 327 historical events, and zero future strict pre-match events. No prices, scores, outcomes or settlement fields were selected.
- Current StrikerAPI public docs now confirm `get_game(game_ids)` accepts up to 10 IDs per request at 5 credits per match, with a stated 500-credit free monthly allowance. The example response includes `red_cards`, but the formal response-field list still does not enumerate it; the four frozen card inputs therefore remain unverified. No provider request or credit spend was performed. Account entitlement remains unverified.
- Original frozen candidate, 19-feature order, weights, scaler, imputer, active lambda 0, shadow lambda 1, 30-event outcome gate, and production artifacts remain unchanged.

## 2027-01-01 12:48 UTC — fresh free-source screen and runtime recheck

### Free-source candidates screened against the original V2 use

- **PitchAPI** publicly advertises a free plan with 15,000 requests/day, finished-match endpoints for the current and previous seasons, and match statistics. However, its Terms of Use were last updated 2026-12-28 and Section 5 expressly prohibits using the Service or Output in connection with gambling, betting, sportsbook, wagering, daily-fantasy or prediction-market products, including betting models and betting-related analytics. Because this project is the original 1X2 market-anchor model and evaluates forecasts against bookmaker probabilities, PitchAPI is not an acceptable source for this project under the published terms. Do not request a key or call its API.
- **Highlightly** advertises a free Basic plan with match statistics, lineups and events. Its Terms of Use were last updated 2026-11-03; Section 7 prohibits using data obtained through the Service to operate, facilitate or support gambling, betting, wagering, lottery or gaming operations. The exact boundary for this research-only, market-relative forecasting project is not clarified by the provider. Keep Highlightly on HOLD unless the provider gives written clarification that this intended use is permitted. No API call was made.
- **Football Charts** offers a free key for fixtures/results/tables, but its current match-statistics documentation says the per-match statistics object is paid-plan only. The free key therefore cannot supply the frozen 19-feature history (goals, corners and card inputs) without a paid plan. Paid access is not authorized.
- **StrikerAPI** remains the only currently reviewed candidate whose published rights summary permits private research, model training and commercial derived outputs while the account remains active. It remains HOLD: provider-specific upstream rights are not cleared, per-fixture completeness and field null rates are not verified, the formal get_game response-field list does not enumerate red_cards, and get_events leaves card type as a generic string without the original second-yellow accounting convention. The existing adapter therefore keeps the four frozen card inputs missing and uses the original frozen imputer. No provider key, account access, request or credit spend occurred.

Primary documentation reviewed on 2027-01-01:
- PitchAPI [pricing](https://pitchapi.dev/pricing), [Terms of Use](https://pitchapi.dev/terms), and [matches/statistics API](https://pitchapi.dev/docs/matches).
- Highlightly [free plan](https://highlightly.net/football-api/), [match statistics](https://highlightly.net/football-api/documentation/statistics/), [event types](https://highlightly.net/football-api/documentation/events/), and [Terms and Conditions](https://highlightly.net/terms/).
- Football Charts [match statistics](https://www.football-charts.com/match-statistics) and [developer API](https://www.football-charts.com/developers).
- StrikerAPI [Serie A coverage](https://strikerapi.com/serie-a), [get_game](https://strikerapi.com/docs/get-game), [get_events](https://strikerapi.com/docs/get-events), and [timing and rights](https://strikerapi.com/docs/timing-and-rights).

### Fresh main and Actions check

- Fresh main SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main change was made.
- The read-only main Actions window `2027-01-01T10:48:00Z..2027-01-01T12:48:00Z` contains no Original Forward, Current-Form Forward, Current-Form Source Capture or Free Real-Quote Diagnostic run.
- The only scheduled research-orchestrator run in that window is [Research Orchestrator V5 Local #53139986050](https://github.com/MaksimBlud/football-ai/actions/runs/53139986050), created 2027-01-01 12:42:03 UTC. Its sweep job succeeded, but scaffold, worker, contract and preflight jobs were skipped. It is not evidence of an original V2 source capture or inference.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at HEAD `e443383c517fcde8176b9d2bf033c47bf646aa07`; its exact-head Push and all eight PR workflow checks remain SUCCESS. HUMAN-MERGE only.
- [PR #1325](https://github.com/MaksimBlud/football-ai/pull/1325) remains Draft and stacked on #1323 at HEAD `4d82e7fb8f446eb04071c6efe79c00e92a9c4608`. Exact-head Push [#53135242618](https://github.com/MaksimBlud/football-ai/actions/runs/53135242618) and PR [#53135246532](https://github.com/MaksimBlud/football-ai/actions/runs/53135246532) both succeeded with 163 tests and the production `.pkl` guard passing. The server-side quote cutoff is the authenticated parent workflow completion time, not merely artifact creation time.
- The fresh SELECT-only Supabase aggregate still reports 3,966 total odds rows, 3,915 strict pre-match rows, 327 historical events and zero future strict pre-match events. Only identifiers and timestamp columns were used; no prices, scores, results or settlement fields were selected.

No provider request, key use, credit spend, target-outcome read, feature calculation, inference, training, promotion, Supabase write/DDL, production artifact change, main merge, schedule change or other-agent setting change occurred. The original candidate SHA, 19-feature order, weights, medians, scaler, imputer, `active_lambda=0`, `shadow_lambda=1`, failed stability gate and 0/30 prospective outcome gate remain unchanged. No Brier/LogLoss superiority claim is supported.


## Run 11 follow-up — 2027-01-01 13:57 UTC — fresh workflow and archive recheck

### Main and continuity provenance

- Fresh default-branch SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge was performed.
- Current-main `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`, 6,152 lines. Its last dated project entry is still 2026-10-10, so main's continuity document is stale even though the file is large.
- The existing continuity PR #1225 branch document is 2,411 lines. Its two history archives have blobs `5985a3be4cab2844f45a31f23e972d4b5a94d98c` and `94092cc237c89bc87b933ca24902e302ed507d01`; concatenating them preserves the entire current-main continuity file byte-for-byte as an embedded substring. The combined archive text is 1,041,940 characters. The 5,419-line reduction in the new summary document is therefore accompanied by explicit history archives, not an unverified deletion.
- #1225 current HEAD is `626ac08155329f2f631dd654cd1ac891de12f12b`. Exact pushed-commit workflow [#53141230868](https://github.com/MaksimBlud/football-ai/actions/runs/53141230868) completed SUCCESS and explicitly verified the checked-out SHA; the production `.pkl` diff guard passed. Its PR validation [#53141237252](https://github.com/MaksimBlud/football-ai/actions/runs/53141237252) also completed SUCCESS. The exact-head workflow is a continuity/document-contract check; do not describe the ordinary V2 PR check as an exact-head V2 runtime proof.

### Fresh main runtime and pre-match-only Supabase check

- The four original V2 workflows remain active. The latest visible main runs remain the 2026-12-31 runs: Source Capture #52973537752, Free Diagnostic #52981000867, Original Forward #52997862879, and Current-Form Forward #52999199567. No scheduled run for any of these four workflows was present on 2027-01-01 through 13:57 UTC. Do not infer a capture, quote, or forecast from unrelated workflow runs.
- The Original Forward main workflow still has job-wide Supabase credentials and reads saved quotes before discovering the source archive; its source-before-quote fix remains stacked and unmerged. The root default-deny PR #1119 remains the immediate safety blocker to manual integration.
- A fresh SELECT-only aggregate on `public.odds_snapshots` used timestamps and event identity only, with strict chronology `snapshot_time_utc < created_at < commence_time_utc`: **3,966 total rows; 3,915 strict pre-match rows; 327 unique events; 0 future strict pre-match rows/events**. Latest strict snapshot remains `2026-10-13 14:48:53.04262+00`. No prices, scores, target outcomes or settlement fields were selected; no writes or DDL occurred.

### Exact-head source/quote correction

- Draft #1325 remains stacked on #1323 at exact HEAD `4d82e7fb8f446eb04071c6efe79c00e92a9c4608`.
- Push [#53135242618](https://github.com/MaksimBlud/football-ai/actions/runs/53135242618) and PR [#53135246532](https://github.com/MaksimBlud/football-ai/actions/runs/53135246532) both completed SUCCESS. The job log explicitly checked out and asserted this exact SHA, ran **163 tests successfully**, and passed the production `.pkl` diff guard. One expected duplicate-name ZIP fixture warning remains; it did not fail the suite.
- The correction moves the server-side quote lower bound from artifact creation to authenticated successful parent-workflow completion, and requires both snapshot and database persistence timestamps to be strictly later. Keep the chain #1119 → #1304 → #1305 → #1306 → #1322 → #1323 → #1325 in dependency order; no independent merge.

### Open V2 PR state and overlap

- #1119 remains open, non-Draft, direct-main and mergeable at `e443383c517fcde8176b9d2bf033c47bf646aa07`; all 8/8 PR workflows are SUCCESS. HUMAN-MERGE only.
- #678 at `73955aa6544755f8c4656c80263fa526efb8297e` and #1094 at `2329a3d1846b5283029702c3379805d57f2e635b` each have 7/7 successful PR workflows. They overlap in the frozen preview and shared tests; restack and rerun after one is integrated rather than merging independently.
- #1321 OpenPlay source audit is open, non-Draft at `99d703b1ca4dee00215cd8465d6a8db1f0e3f2c1`; its dedicated push audit and seven PR checks completed SUCCESS. Its decision remains HOLD: 2026/27 is absent, upstream rights are not independently cleared, release/repository lookup inconsistencies remain, and exact 19-feature mapping is not approved. No dataset or archive was downloaded.
- #1324's exact-head source-access-hold run [#53030203927](https://github.com/MaksimBlud/football-ai/actions/runs/53030203927) checked out `d0ee7199b2171412695fd800e0109c9f2827b301`, passed 55 tests, and skipped both source-fetch and artifact-upload steps under its default-false flag. It overlaps the root hold in #1119; do not merge it independently.

### Fresh StrikerAPI public documentation recheck

- Current Terms of Service are effective 2026-10-17 and last updated 2026-12-07. New accounts start with 500 free credits; a monthly top-up is conditional on verified email, no active/past-due paid subscription, the signup anniversary window, and total balance below 500. It is not a guaranteed fresh 500-credit grant every month. See https://strikerapi.com/terms.
- Current `get_game` docs confirm 5 credits per match and up to 10 game IDs per call. `team_stats[].yellow_cards` is listed in the formal response fields; `red_cards` appears in the example payload but is absent from the formal field list. `get_events` documents `events[].type` as a generic string and does not define a second-yellow enum or counting convention.
- The existing #1288 manifest already captures this distinction and keeps all four frozen rolling card features unverified/ignored until semantic parity and per-fixture completeness are proved. The public rights summary allows research, backtesting, model training and derived commercial outputs, but upstream third-party rights remain constrained and raw odds bulk redistribution is prohibited. No account, key, API call, estimate-only call or credit spend occurred. No manifest update or source approval is justified by this recheck.

### Frozen model and evaluation gate

- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with exactly 19 ordered features and the original 20×2 weights. `active_lambda=0`; `shadow_lambda=1`; historical stability gate FAILED; prospective primary completed-event outcome gate CLOSED at 0/30.
- No prospective independent Brier or LogLoss is available and no superiority over market is claimed. No protected 2026/27 target outcome was opened, no model inference/training/refit was performed, and no production artifact, model parameter, Supabase data/schema, schedule, or other-agent setting changed.


## Run 11 follow-up — 2027-01-01 15:56 UTC

### Fresh main and current workflow execution

- Default `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (committer date 2026-12-06 11:05:01 UTC). The main `PROJECT_CONTINUITY.md` blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` still ends with the 2026-10-10 entry; this PR branch is the continuity refresh and retains the old history in two archive files.
- Main Original Forward workflow blob `48ce3b0d8e31c4cf293b94500e9c320047311467` remains scheduled at 08:08 UTC and still has job-wide Supabase/GitHub credentials and mutable action tags. The latest found Original Forward main run remains [#52997862879](https://github.com/MaksimBlud/football-ai/actions/runs/52997862879) from 2026-12-31; it read 0 quotes and created 0 V2 previews. No Jan-1 scheduled Original Forward run was found.
- Current-Form Source Capture [#53148475763](https://github.com/MaksimBlud/football-ai/actions/runs/53148475763) completed 2027-01-01 13:59:59 UTC. Its report says 10 historical files / 3,960 rows and 160 prior-day 2026/27 feature-input rows. The source archive was created at 13:59:56 UTC, three seconds before the parent run completed, with archive SHA-256 `bcd32248a9ce53e81672df9d3694c4595c7763309a44fb68a57cb91aa9cb4d79`. The main parser still uses `pd.read_csv(BytesIO(raw))` before date filtering; do not treat this run as outcome-blind parser proof. The byte-prefix parser remains in Draft #1308 and exact-identity restack #1312.
- Current-Form Forward [#53148570579](https://github.com/MaksimBlud/football-ai/actions/runs/53148570579) completed at 14:00 UTC. It verified the parent run completion and source artifact SHA, then reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and no writes. The three-second artifact/parent-completion gap is real; Draft #1325 moves the server-side quote cutoff to the exact parent `run_completed_at_utc` and requires both snapshot and database-created timestamps to be strictly later.
- Free Real-Quote Diagnostic [#53154586055](https://github.com/MaksimBlud/football-ai/actions/runs/53154586055) completed successfully but produced no quotes or forecasts. Its public Football-Data source fetch is still not authorized for this betting-related model use; the root default-deny PR below is required before further live source access.

### Root hold and exact-head CI

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`. All 9 PR validation workflows passed. In the Free Diagnostic PR job, the public-source fetch and artifact-upload steps were SKIPPED; the dedicated offline regression step passed. The frozen V2 shadow and candidate-recovery jobs passed their offline checks and production `.pkl` guards, while candidate rebuild and archive steps were SKIPPED. HUMAN-MERGE only; this PR has not been merged.
- [PR #1294](https://github.com/MaksimBlud/football-ai/pull/1294) is a direct-main, non-Draft test-only contract guard at HEAD `3529d645d066575e141bd3695301b8894405c7f0`. All 7 PR workflows passed; the exact-head V2 regression suite logged 16 tests and the production `.pkl` guard passed. It pins the candidate SHA, original 19 ordered features, 20x2 weights, lambdas and the original Bet365 → Pinnacle → Average market-source fallback. It does not change model code or weights.
- [PR #1291](https://github.com/MaksimBlud/football-ai/pull/1291) is a direct-main, non-Draft offline StrikerAPI `get_odds` parser at updated HEAD `a76503f79c8d25b964bb1a529a16f9bb74088b9d`. The workflow now pins checkout and setup-python by full action SHA, sets `persist-credentials: false`, and has a regression test for those controls. Push [#53161978305](https://github.com/MaksimBlud/football-ai/actions/runs/53161978305) and PR [#53161984266](https://github.com/MaksimBlud/football-ai/actions/runs/53161984266) both passed; all 7 PR validation workflows passed and the parser suite logged 55 tests. The parser requires exact request/response/source-archive/manifest/witness hashes and source → schedule → quote chronology; it accepts only a scheduled exact fixture and non-null pre-kickoff capture timestamp, and never reads score/result/outcome fields. It performs no provider request, Supabase access, inference, training or persistence. It returns closing prices only and does not activate or replace the original market anchor. HUMAN-MERGE only.
- Continuity PR #1225 itself was at HEAD `f9c6118f0e610a0f357a2be8bec65fd7b921c6ec` with 8/8 PR validations passing before this append. It remains a large 6-file diff (12,409 additions / 5,389 deletions); review the complete diff before any human merge.

### Current-form parser and source-before-quote chain

- Draft #1308 exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa` passed 135 offline tests; Draft #1312 exact HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb` passed 144. The dedicated workflow includes both current-form source-capture and forward-capture test modules. Both remain Draft/stacked; no merge.
- Draft #1322 exact HEAD `c835de65e5bacd1d90edea8f0ad5abc88b6c606a` passed 150 tests; Draft #1323 exact HEAD `cb8adbd0b1518bce035340e04475183a1f0c0984` passed 161; Draft #1325 exact HEAD `4d82e7fb8f446eb04071c6efe79c00e92a9c4608` passed 163 on its exact push run. These remain stacked and are not independently mergeable into main.
- The current main source-capture run's `target_outcomes_read=false` report is not enough to prove the parser never tokenized protected current-season fields: main still uses full-file `pandas.read_csv`. Keep #1308/#1312 as the required outcome-blind parser/identity path. No raw current-season artifact was downloaded or opened in this run.

### Supabase pre-match-only audit and security advisory

- SELECT-only aggregate on `public.odds_snapshots` used timestamps and event IDs only: 3,966 total rows; 3,915 strict `snapshot_time_utc < created_at < commence_time_utc` rows; 327 unique strict events; 0 future strict rows/events. Latest strict snapshot is 2026-10-13 14:48:53 UTC.
- A second timestamp-only aggregate on `public.matches` returned 3,980 rows, 0 fixtures today/future, and latest fixture date 2026-12-30. No scores, odds values, target outcomes or settlement fields were selected. No Supabase writes or DDL occurred.
- Supabase table metadata still flags RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This is a separate security issue; do not enable RLS without table-specific reviewed policies, and do not execute DDL as part of this V2 task.

### Fresh StrikerAPI documentation and compatibility limits

- Official Serie A odds page, updated 2027-01-01, reports 160 finished 2026/27 matches with 100% odds coverage (2,080 book rows) and 380 finished 2025/26 matches with 100% coverage (5,446 rows). The free plan has 500 credits per month and history for the latest two seasons. [Serie A odds coverage](https://strikerapi.com/data/serie-a-odds-history).
- Current `get_odds` docs allow one game or a date range up to seven days / 40 matches per page; captured-at null final lines have unknown capture time and must be rejected. `get_game` accepts up to 10 game IDs but is charged 5 credits per match. [get_odds](https://strikerapi.com/docs/get-odds) · [get_game](https://strikerapi.com/docs/get-game).
- `get_team_stats` supports `last` and `venue` filters, but its documented method averages every final match in the season, including league and cup stages, and it has no points field. It therefore cannot substitute for the original league-only 19-feature builder without a separately proven exact mapping. [get_team_stats](https://strikerapi.com/docs/get-team-stats).
- Current StrikerAPI terms permit storing data, deriving values, research and model training, but third-party source restrictions still apply and upstream sources may limit use. Project-specific upstream rights, card semantics (especially second-yellow treatment), field completeness and exact source parity remain HOLD. No key, API request, estimate-only call or credit spend occurred. [Terms, effective 2026-10-17 / updated 2026-12-07](https://strikerapi.com/terms).

### Frozen original model binding

- Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20x2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, `automatic_promotion=false`.
- Prospective target-outcome gate remains CLOSED at 0/30. No admissible independent Brier/LogLoss comparison exists; no superiority claim is made. No production `.pkl`, candidate, feature order, weights, scaler, imputer, main, schedule, Supabase data/schema or other-agent settings were changed.

## 2027-01-01 17:52 UTC — fresh main V2 runtime and pre-match recheck

**Main remains** `84c9f61e0750e73d052a600b201c04a912edb5ae`. This is a documentation-only checkpoint; no main update or merge.

### Actual main workflow evidence

- Original V2 Forward-Only Preview [run #53166492011](https://github.com/MaksimBlud/football-ai/actions/runs/53166492011) completed SUCCESS on main. Its actual job log reports **71/71** offline tests passed. The separate real-GitHub source attestor verified the source archive SHA, exact parent run, 10 pre-prospective source CSVs and **3,800** historical results. The forward reader then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, `supabase_writes=0`, and `eligible_for_frozen_prospective_cohort=false`. This is a successful source/provenance check, not a forecast.
- Current-Form Forward-Only Preview [run #53167683827](https://github.com/MaksimBlud/football-ai/actions/runs/53167683827) completed SUCCESS on main with **53/53** offline tests. Its verified source manifest reports candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 10 historical files / 3,960 historical rows, one current-season file / **160** feature-input rows, source archive SHA `bcd32248a9ce53e81672df9d3694c4595c7763309a44fb68a57cb91aa9cb4d79`, and parent source run #53148475763. The source archive was created at 13:59:56 UTC and its parent workflow completed at 13:59:59 UTC. The forward run verified that completed parent at 16:42:44 UTC, then reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and zero paid calls/writes. The 160 rows satisfy only the separate feature-input gate; they are not 160 prospective forecasts and do not open the target evaluation gate.
- The current-main original forward workflow still has job-wide Supabase secrets and mutable action tags. The current-form source workflow still uses the pre-fix full-file CSV parser. The existing default-deny root-hold PR #1119 and outcome-blind parser PRs #1308/#1312 remain unmerged; do not treat successful main workflow status as proof that these main-branch gaps are fixed.

### Read-only Supabase pre-match evidence

- Timestamp-only aggregate on `public.odds_snapshots`: 3,966 total rows; 3,915 strict `snapshot_time_utc < created_at < commence_time_utc` rows; 327 unique strict events; **0** future strict rows/events. Latest strict snapshot: 2026-10-13 14:48:53 UTC.
- A separate metadata-only query on `public.matches` for `match_date >= CURRENT_DATE` returned no rows. No odds prices, score/result columns, settlement fields or target outcomes were selected. No writes or DDL.

### Current official StrikerAPI documentation cross-check

- `get_game` costs 5 credits per match (up to 10 game IDs per request, still charged per match) and its response includes score/result and team box-score fields. The example includes `red_cards`, but the formal response-field list does not document `team_stats[].red_cards`. [get_game](https://strikerapi.com/docs/get-game)
- `get_events` costs 10 credits and documents a free-form event `type` string; it does not enumerate second-yellow/red-card semantics. [get_events](https://strikerapi.com/docs/get-events)
- `get_team_stats` supports `last` and `venue`, but returns season/filtered per-match averages, has no points field, and does not provide the exact league-only per-match identity history required to reconstruct the frozen 19-feature builder. It is not a drop-in replacement. [get_team_stats](https://strikerapi.com/docs/get-team-stats)
- The provider's rights page permits storage, research and model training on its plans, but says upstream source lists are not published per dataset; provider terms do not establish third-party upstream rights or historical point-in-time revision completeness. [Usage rights](https://strikerapi.com/docs/usage-rights) · [Data timing and rights](https://strikerapi.com/docs/timing-and-rights)
- No provider key, API call, estimate-only call or credit spend occurred. The get_odds parser remains scheduled-target-only and returns `market_anchor_available=false` / `source_compatibility_status=UNVERIFIED`; StrikerAPI closing prices are not proven equivalent to the original V2 opening-market source.

### PR / exact-head status at this checkpoint

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, **9/9** exact-head PR workflows SUCCESS. It removes job-wide credentials and sets live access default-deny; if manually merged, live source/quote/inference steps remain skipped until the explicit flag is separately changed. Schedules are preserved. HUMAN-MERGE only.
- [#1291](https://github.com/MaksimBlud/football-ai/pull/1291): HEAD `a76503f79c8d25b964bb1a529a16f9bb74088b9d`, **7/7** PR workflows SUCCESS, 55 offline parser tests. It is parser-only and does not enable provider calls or the active market anchor.
- [#1294](https://github.com/MaksimBlud/football-ai/pull/1294): HEAD `3529d645d066575e141bd3695301b8894405c7f0`, **7/7** PR workflows SUCCESS; frozen candidate/market contract test only.
- The source-before-quote stack #1304 → #1305 → #1306 → #1322 → #1323 → #1325 remains open and stacked. #1304 is based on the earlier #1119 head `e443383c...`, not the current #1119 head; restack only after the owner manually integrates #1119. #1325 dedicated exact-head validation remains 163/163 PASS, but it is Draft and not independently mergeable into main.
- #1308 and #1312 remain Draft and stacked on the earlier root-hold base; their dedicated frozen-V2 workflow checks passed on their recorded heads, but they are not on main.

### Frozen model and safety

Candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate FAILED, prospective target-outcome gate CLOSED at 0/30, automatic promotion false. No admissible independent Brier/LogLoss comparison exists.

Supabase Security Advisor still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS DDL was run; policies must be designed before any owner-authorized remediation.

No model/candidate/weight/scaler/imputer/production `.pkl` changes, no Supabase writes/DDL, no paid API requests, no protected target-outcome reads, no merge/main update, no schedule changes, and no other-agent setting changes.


## Run 11 follow-up — 2027-01-01 19:55 UTC

### Fresh main, workflow source, and current scheduled executions

- Fresh `main` is still `84c9f61e0750e73d052a600b201c04a912edb5ae` (committer date 2026-12-06 11:05:01 UTC). The `PROJECT_CONTINUITY.md` file on main still begins with the 2026-10-18 entry; this follow-up is appended only to this documentation PR branch.
- Main's Original Forward workflow is `.github/workflows/serie-a-v2-forward-preview.yml`, blob `48ce3b0d8e31c4cf293b94500e9c320047311467`. It still uses mutable `actions/checkout@v4`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`; exposes Supabase secrets at job scope; and its reader calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`. This is a confirmed main-branch source-before-quote defect, even though the latest run had zero quotes.
- The latest scheduled Original Forward [run #53166492011](https://github.com/MaksimBlud/football-ai/actions/runs/53166492011) completed SUCCESS on main at 16:33:01 UTC. Its log shows **71 tests passed**; real GitHub source attestation verified source artifact `18407533902`, parent run `53154586055`, 10 pre-prospective CSV files and 3,800 historical results. The quote reader reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, `supabase_writes=0`, and `eligible_for_frozen_prospective_cohort=false`. Its uploaded output artifact is `18412846736`, ZIP digest `624def941c3539bbb7c2d01e1780b89d21ef7fe2db81b50e330980e51b8a4197`.
- Current-Form Forward [run #53167683827](https://github.com/MaksimBlud/football-ai/actions/runs/53167683827) completed SUCCESS at 16:42:50 UTC with **53 tests passed**. It verified current-form source artifact `18404144745`, SHA-256 `bcd32248a9ce53e81672df9d3694c4595c7763309a44fb68a57cb91aa9cb4d79`, 10 historical files / 3,960 historical rows and one current-season file / 160 feature-input rows. Parent source run #53148475763 completed at 13:59:59 UTC; source observation was 13:59:54.916 UTC and archive creation was 13:59:56 UTC. The forward run verified that source at 16:42:44 UTC, then reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, and zero paid calls/writes. The three-second archive-before-parent-completion gap is why #1325's stricter parent-completion cutoff is required.
- The latest V2-specific main runs found in the current Actions history are #53167683827 and #53166492011; no later V2 forward/source run was present by this checkpoint.

### Supabase pre-match-only recheck

- Read-only timestamp aggregate on `public.odds_snapshots`: **3,966** total snapshots; **3,915** strict rows satisfying `snapshot_time_utc < created_at < commence_time_utc`; **327** unique strict pre-match events; **0** future events with a strict pre-match snapshot. Latest snapshot time is `2026-10-13 14:48:53.04262+00` UTC.
- Separate metadata-only query on `public.matches` for `match_date >= CURRENT_DATE` returned no rows. No odds prices, score/result columns, settlement fields or target outcomes were selected. No Supabase writes or DDL occurred.

### Root hold and stacked source-before-quote chain

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`; all **9/9** exact-head PR workflow runs are SUCCESS. Its branch pins checkout/setup-python/upload-artifact actions by full SHA, sets `persist-credentials: false`, moves Supabase/GitHub credentials from job scope into gated steps, and defaults `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` across the V2 workflows. If manually merged, external source/quote/inference steps remain skipped until separately authorized; existing cron values are preserved. HUMAN-MERGE only.
- #1119 does **not** by itself fix the Python source-before-quote order. After owner merge, restack #1304 → #1305 → #1306 → #1322 → #1323 → #1325 onto the new main, preserving dependency order. #1304's recorded exact HEAD `9df223826177f6f8976f8cda03b8eb06c0c5e2f1` passed 127 tests; #1322's `c835de65e5bacd1d90edea8f0ad5abc88b6c606a` passed 150; #1323's `cb8adbd0b1518bce035340e04475183a1f0c0984` passed 161; #1325's `4d82e7fb8f446eb04071c6efe79c00e92a9c4608` passed 163 on dedicated exact-head validation. All remain Draft/stacked; do not merge independently.
- #1308 exact HEAD `0db9f442267a41d12e29e4ef4dab8283c4e259aa` passed 135 offline tests; #1312 exact HEAD `b36deb691ff8e85f3c91aa377a7a2af7e8a384eb` passed 144. Both remain Draft/stacked and are required to replace main's full-file CSV parsing with byte-prefix outcome-blind capture plus exact fixture identity reconciliation.
- #1324 remains a separate Draft source-access hold, but #1119 already carries a default-deny gate and equivalent secret scoping for the same free-diagnostic workflow. Do not integrate both independently without a diff-level reconciliation.
- Direct-main [#1294](https://github.com/MaksimBlud/football-ai/pull/1294) remains non-Draft at `3529d645d066575e141bd3695301b8894405c7f0`, with 7/7 PR workflows SUCCESS and 16 exact-head frozen-contract tests. [#1291](https://github.com/MaksimBlud/football-ai/pull/1291) remains non-Draft at `a76503f79c8d25b964bb1a529a16f9bb74088b9d`, with 7/7 PR workflows SUCCESS and 55 parser tests; it is offline parser-only, not provider authorization or market-source compatibility proof.
- PRs #657, #659 and #660 remain verified merged; do not recreate their changes.

### Frozen original model and safety

- Candidate artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered original features, 20×2 weights, 3,799 training rows through `2026-06-30T23:59:59+00:00`, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate FAILED, prospective primary completed-event gate CLOSED at 0/30, and automatic promotion false.
- No admissible independent prospective Brier/LogLoss comparison exists; no superiority claim is made. No production `.pkl`, candidate, feature order, weights, scaler, imputer, main, schedule, Supabase data/schema or other-agent setting changed. No paid API request, protected 2026/27 outcome read, model inference on real fixtures, merge or promotion occurred.

### Supabase security advisory

- Full-schema metadata audit confirms Supabase Security Advisor's critical public-schema warning: RLS is disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS DDL was run. Table-specific policies must be designed and reviewed before any owner-authorized remediation.


## Run 11 follow-up — 2027-01-02 01:02 UTC

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the latest V2 scheduled runs remain Original Forward #53166492011 and Current-Form Forward #53167683827. No newer V2 forward run was present in the current Actions lookup.
- Exact read-only Supabase metadata recheck: `public.odds_snapshots` = 3,966 rows / 327 event IDs; 3,915 rows satisfy `snapshot_time_utc < created_at < commence_time_utc`; 0 rows and 0 events have future kickoffs. `public.matches` has 0 future fixture metadata rows. No odds values, scores or outcomes were selected.
- Fresh GitHub blob check: `historical_football_signal_lab.py` blob SHA `401b3a0893371bfa4a488ec92a4a54af2678c8f7` exactly matches `FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA` in `serie_a_v2_asof_feature_manifest.py`; frozen candidate feature order still matches the original 19-feature set. Candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, weights remain 20×2, `active_lambda=0`, `shadow_lambda=1`; stability gate FAILED and prospective gate remains 0/30.
- PR #1241 advanced to HEAD `7942819e001daadb122d51c2730e682a81fcc042`. Its offline rolling planner now supports the runtime-gated `POST /v1/get_line_at_time` quote budget (one target per request, 5 credits each) while explicitly requiring later actual-book-capture attestation. Exact-head push #53226562925 passed 79 tests and PR validation passed 7/7. This remains planning only: no provider calls, no verified live balance, no real fixture IDs, and no market-anchor claim.
- The synthetic 30-event budget in #1241 is not a measured live cohort. Its quote endpoint is now aligned with `get_line_at_time`; source windows and actual fixture completeness still require a real, rights-cleared pre-match capture. The runtime capture validator in #1313 checks each actual bookmaker `captured_at` against the source archive timestamp, but #1313 remains stacked and provider calls remain default-denied.
- Main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` (lines 278–279); #1304/#1322/#1323/#1325 remain an unmerged dependent source-first chain. Original Forward's last run still had 0 quotes and 0 forecasts.
- The official Football-Data policy page was rechecked after its 2026-12-31 update: automated use is limited to private/academic use and excludes commercial/AI-training projects. The main daily source workflow therefore remains a rights blocker until default-deny root hold #1119 is manually merged (HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, 9/9 checks). No schedule was changed.
- StrikerAPI's current `get_line_at_time` docs still disagree with OpenAPI on `at_time.prices` type (string in endpoint docs/example, object in OpenAPI). No live response was requested. Provider terms permit model training but preserve upstream-source restrictions; no rights manifest was changed.

No PR was merged; main, production `.pkl`, original weights, Supabase, schedules and other agents' settings were not changed. No provider request, credit spend, target-outcome read, model inference, training/refit or auto-promotion occurred.


## Run 11 follow-up delta — 2027-01-02 01:04 UTC

- PR #1241 advanced from `7942819e001daadb122d51c2730e682a81fcc042` to `87686a05dfc05d3bb6737104d20ed666b7684b84` after documenting the new line-at-time budget. Exact-head push #53226783032 passed 79/79 offline tests; the exact-head PR validation matrix passed 7/7.
- The rolling budget code accepts `POST /v1/get_line_at_time` only as one-game requests at 5 credits each, pins the `moneyline` / `seriea` / UTC `at` body, rejects date batching, and explicitly leaves actual per-book capture timestamps and source-before-actual-capture proof unverified. It requires the runtime attestation; it does not authorize provider calls or claim a market anchor.
- The synthetic 30-event cohort is still synthetic (150 quote credits; 254/302/202 total credits across three simulated windows). No live fixture IDs, account balance, source completeness or real 30-event budget has been established.
- No new Original Forward or Current-Form Forward run appeared on main. The last Original Forward remains 0 quotes / 0 forecasts. Supabase future snapshots and future fixture metadata remain zero.

This is an offline planning and documentation improvement only. No provider call, API-key use, credit spend, Supabase write/DDL, target-outcome read, inference, training/refit, production artifact change, schedule change, main change, merge or other-agent setting change occurred.


## 2027-01-02 01:50 UTC — fresh main/runtime/Supabase recheck

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current main `PROJECT_CONTINUITY.md` still ends at the 2026-10-10 append-only checkpoint; the newer consolidated continuity record remains this open PR, not main.
- Re-read the current main Original Forward and Current-Form workflow files and fetched the actual job logs:
  - Original Forward [run #53166492011](https://github.com/MaksimBlud/football-ai/actions/runs/53166492011): 71 regression tests passed; the historical source archive SHA-256 is `e5e563507ca10f315247cab06efa0afc2162ec548d6a0997cea332bf87d241b5`; the run reports `quotes_seen=0`, `future_quotes_checked=0`, and `forecasts_created=0`.
  - Current-Form Forward [run #53167683827](https://github.com/MaksimBlud/football-ai/actions/runs/53167683827): 53 tests passed, 160 current-season history rows, `quotes_seen=0`, and `v2_current_form_shadow_captured=0`.
  - Current-Form Source [run #53148475763](https://github.com/MaksimBlud/football-ai/actions/runs/53148475763): 19 tests passed; its feature-source input gate reports 160 completed historical fixtures and `target_outcomes_scored=false`. This is a feature-input count, not the 30-event prospective evaluation gate.
- Fresh read-only Supabase metadata query selected no scores, prices or outcome fields:
  - `public.odds_snapshots`: 3,966 rows / 327 event IDs; 3,915 rows meet `snapshot_time_utc < created_at < commence_time_utc`; zero future strict rows or events; latest strict snapshot `2026-10-13T14:48:53Z`.
  - `public.league_finished_results` for `SERIE_A` / `2026-2027`: 163 distinct fixture identities; 152 rows have no source label and all 163 lack `source_updated_at_utc`. Only identity/provenance metadata was selected, not results.
  - `public.matches`: zero future Serie A fixture metadata rows at this audit time.
- Fresh official StrikerAPI documentation recheck (accessed 2027-01-02): `get_line_at_time` remains 5 credits and outcome-blind in its documented response; its rendered docs still type `at_time.prices` as a string while the current OpenAPI schema types it as an object, with a string example. OpenAPI also lists optional `is_pregame` and `minutes_before_start`; the existing at-time parser already validates those when present and retains the strict `captured_at < scheduled_start` cut. No live wire response was obtained. `get_line_movement` still returns match score/result and must not be used for protected target quotes before the evaluation gate.
- Exact-head rechecks: root hold PR #1119 HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29` has 9/9 PR validation workflows SUCCESS; PR #1241 HEAD `87686a05dfc05d3bb6737104d20ed666b7684b84` has 79/79 offline tests and 7/7 PR validation workflows SUCCESS; this continuity PR's previous HEAD `540d3359fac6c643df2a28558dbbd5ee85156029` had 10/10 exact-head contract tests and 8/8 PR validation workflows SUCCESS.
- No new live quote, full 19-feature vector, V2 forecast, eligible prospective evaluation, Brier or LogLoss result exists. The 30-primary-completed-event outcome gate remains closed.

No provider request, API key use, credit spend, target-outcome read, Supabase write/DDL, model inference/training/refit, production `.pkl` change, frozen candidate/feature/weight/lambda change, schedule/cron change, other-agent setting change, main update or merge occurred. HUMAN-MERGE only.


## 2027-01-02 02:05 UTC — credit-period semantics correction and PR status

- Rechecked the current [StrikerAPI Terms](https://strikerapi.com/terms): 500 free credits are the starting balance; if email is verified, no active/past-due paid subscription exists, and the total balance is below 500, the provider conditionally tops the balance up to 500 within about three days after each monthly signup anniversary. This is not a guaranteed fresh 500-credit allowance at each UTC calendar-month boundary.
- The previous #1241 rolling-credit plan treated UTC calendar-month buckets as free-credit periods. That was too strong. The #1241 branch now labels the 500-credit buckets as synthetic capacity scenarios only, sets provider credit feasibility to `UNVERIFIED`, records the account signup anniversary and actual balance as unverified, and changes the rolling status to `SCENARIO_ONLY_ACCOUNT_PERIOD_UNVERIFIED`. Legacy `get_line_movement` is explicitly marked outcome-bearing/ineligible for prospective target quotes; `get_odds` remains runtime-unauthorized. The outcome-blind `get_line_at_time` path remains planning-only.
- Updated #1241 HEAD: `dc8823e74e955a10c627f063267b91beecd5b0f8`. The previous 79/79 tests and 7/7 PR validation apply only to old HEAD `87686a05dfc05d3bb6737104d20ed666b7684b84`; no new exact-head workflow run was returned for `dc8823e`. PR #1241 was converted back to Draft to prevent merging an unvalidated HEAD.
- The #1225 continuity branch remains separate from main. The credit-period correction is research-planning semantics only; it does not change original V2 features, weights, candidate, `active_lambda=0`, `shadow_lambda=1`, model artifacts, or any production path.

No provider request, API key use, credit spend, target-outcome read, Supabase write/DDL, model inference/training/refit, production `.pkl` change, schedule/cron change, other-agent setting change, main update or merge occurred. HUMAN-MERGE only.


## 2027-01-02 02:10 UTC — credit planner correction validated

- PR #1241 current HEAD is `60564e74fbe86c0401f54dd215485a9080a2d85b`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`. It is open, ready for review, mergeable, and **not merged**.
- Exact-head push [run #53233214703](https://github.com/MaksimBlud/football-ai/actions/runs/53233214703) passed: 59 source-credit planner tests + 20 rolling-cohort planner tests = **79/79 PASS**; exact SHA checkout and frozen candidate / production `.pkl` guards PASS.
- All **7/7** PR validation workflows passed on that exact HEAD: Research #53233214648, Product #53233214672, Ligue 1 #53233214697, Eredivisie #53233214704, Bundesliga #53233214730, Serie A #53233214777, and the dedicated offline credit-plan run #53233214703.
- Compare to main: 85 commits ahead / 0 behind, seven new planner/test/documentation/workflow files; no production model or data-path files changed. The new status is explicitly scenario-only: the account's signup anniversary, eligibility and live credit balance remain unverified. No provider request was made.
- The previous `dc8823e` unvalidated checkpoint is superseded by this exact-head result.

No model inference, training/refit, provider request, API key use, credit spend, Supabase write/DDL, protected outcome read, production artifact change, cron change, main update or merge occurred. HUMAN-MERGE only.


## 2027-01-02 02:15 UTC — upstream rights boundary for the frozen training source

- Rechecked the official Football-Data fair-data policy, updated **31 December 2026**. It limits the free CSV/Excel archive to private personal betting or academic research, with manual or light automated access, and explicitly excludes commercial or AI data-training projects. The policy says that use outside those purposes should be assumed unlicensed unless a suitable paid source is used.
- The original V2 recovery record identifies the frozen candidate's **3,799-row training fingerprint** as matching the original 2016/17–2025/26 CSV sources, and the original source archive contains ten Football-Data CSVs. Therefore the original candidate's training provenance is not cleared for a commercial AI product by the current free Football-Data policy. Do not infer that existing weights are commercially cleared; keep V2 research-only until the project's rights basis is established. Do not retrain or alter the frozen weights as a workaround.
- The current StrikerAPI usage-rights page says its data may be stored, derived, used for research/model training, and displayed in the user's own commercial app; it also says it does not grant league rights and prohibits redistribution of the raw data as a feed/file/API. Its Free plan covers the latest two seasons and uses a 500-credit balance top-up tied to the account signup anniversary. This may support prospective research capture if the account and upstream rights gates are verified, but it does not retroactively clear Football-Data training provenance.
- The current `get_line_at_time` documentation shows per-book `at_time.captured_at` and also a separate `closing.captured_at` that may be after kickoff. Runtime validation must use only the actual `at_time.captured_at`, reject null timestamps, and never treat closing as a pre-match point-in-time quote. The `get_line_movement` response includes final score and result fields and remains ineligible for protected target capture.

No provider request, credit spend, target-outcome read, Supabase write/DDL, model inference/training/refit, production artifact change, cron change, main update or merge occurred. HUMAN-MERGE only.


## 2027-01-02 — fresh main runtime proof: source archives verified, no prospective quote available

Exact source of truth remains main `84c9f61e0750e73d052a600b201c04a912edb5ae`. This entry records only newly verified read-only/runtime evidence; it does not change the original V2 candidate, either cohort contract, source rights, schedules, or evaluation gates.

**Original old-season forward run:** [GitHub Actions run 53166492011](https://github.com/MaksimBlud/football-ai/actions/runs/53166492011), main HEAD above, scheduled run on 2027-01-01 16:32 UTC, SUCCESS. Exact regression step: **71 tests PASS**. Real source attestation reports `source_archive_sha256_verified=true`, source artifact ID `18407533902`, parent source run `53154586055`, **10** pre-prospective source files and **3,800** historical results. Forward report: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. Output artifact ID `18412846736`, uploaded ZIP SHA-256 `624def941c3539bbb7c2d01e1780b89d21ef7fe2db81b50e330980e51b8a4197`. This is source-attestation/runtime proof, not a forecast or quality result.

**Current-form source and forward runs:** source run [53148475763](https://github.com/MaksimBlud/football-ai/actions/runs/53148475763), SUCCESS, **19 tests PASS**, archived ten frozen historical CSVs plus current `2627/I1.csv`. The current-season source gate observed **160** unique completed fixture identities at capture time; the archive contains **3,960** old-season rows and **160** completed current-season prior-day rows. GitHub artifact ID `18404144745`, exact uploaded ZIP SHA-256 `bcd32248a9ce53e81672df9d3694c4595c7763309a44fb68a57cb91aa9cb4d79`, source observation `2027-01-01T13:59:54.916344Z`, parent run completed `2027-01-01T13:59:59Z`.

The subsequent current-form forward run [53167683827](https://github.com/MaksimBlud/football-ai/actions/runs/53167683827), SUCCESS, **53 tests PASS**, verified that exact source artifact, parent workflow path/head and source digest; source age at verification was 9,769 seconds. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. The 160 completed 2026/27 matches are lagged feature inputs only; they are not prospective target outcomes or evidence that the evaluation gate is open.

**Fresh Supabase read-only metadata audit at 2027-01-02 02:51 UTC:** `public.league_finished_results` returned **163 raw metadata rows**, which become **160 canonical unique fixture identities** after the same `Atalanta BC -> Atalanta` normalization used by the source gate (only `match_date,home_team,away_team` selected; latest date `2026-12-20`). The three duplicate canonical identities were `2026-08-23 Atalanta/Sassuolo`, `2026-08-31 Atalanta/Bologna`, and `2026-09-05 AS Roma/Atalanta`; each appeared once with `Atalanta` and once with `Atalanta BC`. This exactly reconciles to the **160** current-season rows in the SHA-attested January 1 archive; no unexplained three-row delta remains. `public.odds_snapshots` returned **0** distinct future event IDs satisfying `commence_time_utc > now` and `snapshot_time_utc < commence_time_utc`. `public.matches` returned **0** future Serie A fixture metadata rows. No odds, scores, result, settlement or prediction correctness columns were selected in these audit queries.

**Gate interpretation:** the feature-input metadata count exceeds the preregistered minimum of 30, but no eligible saved pre-kickoff quote exists. Therefore there are **0/30 eligible prospective forecasts** and the separate target-outcome evaluation gate remains CLOSED. Do not read target outcomes, backfill the October 13 cohort, or infer model quality from these source-only runs. The next scheduled source refresh may update the 160-row archive to the latest available source; it must retain the existing rights, SHA, same-day exclusion and source-before-quote rules.

## 2027-01-02 09:49 UTC — run 11 fresh GitHub, pre-match and source-rights recheck

**Main remains** `84c9f61e0750e73d052a600b201c04a912edb5ae`. A fresh GET of `refs/heads/main` returned the same SHA; the latest main commit is still dated 2026-12-06. No main update or merge was performed.

### Current exact-head PR and CI state

- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): HEAD `3dcb6f8722b5f7f2726020eb1ea867f63ebf3c29`, clean/mergeable, **10/10** exact-head check-runs SUCCESS. It pins the affected actions, disables persisted checkout credentials, moves Supabase/GitHub credentials into gated steps, and sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`. The external source, quote, inference and artifact-upload steps remain disabled by default. HUMAN-MERGE only.
- Child [#1328](https://github.com/MaksimBlud/football-ai/pull/1328): HEAD `2f2ec53b609628c472b22ea8f1d7272d32fdeaaf`, base exactly #1119 HEAD, clean, not merged. Its exact-head dedicated shadow run [#53275048726](https://github.com/MaksimBlud/football-ai/actions/runs/53275048726) passed **122 tests** and the production `.pkl` diff guard. This is one dedicated shadow check, not the full main-target PR matrix.
- Continuity [#1225](https://github.com/MaksimBlud/football-ai/pull/1225): HEAD `361ad5ec8c844de6ac777c7b2d3217f54565c684`; **9/9** exact-head PR checks SUCCESS, including exact-head-continuity. Still open and not merged.
- Source-before-quote [#1304](https://github.com/MaksimBlud/football-ai/pull/1304): HEAD `2d807b3b134f4ad8d8b4e9bd1cdc2f2fd5eeaf29`, 2/2 dedicated shadow checks SUCCESS, Draft. It remains stacked on an earlier root-hold base; restack only after the owner manually integrates #1119. Main's `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`, so this defect is not fixed on main.
- #1305 remains Draft and `mergeable_state=dirty`; #1306, #1322, #1323 and #1325 remain dependent stacked changes. Their old successful shadow runs do not make the chain independently mergeable.
- [#1241](https://github.com/MaksimBlud/football-ai/pull/1241) current HEAD `c008ef0767e644d8d277f92b2dd7ffc887f2a4e7`: **8/8** exact-head check-runs SUCCESS. The credit planner is offline/scenario-only; the live account balance and signup-anniversary top-up are unverified.
- [#1291](https://github.com/MaksimBlud/football-ai/pull/1291) current HEAD `a76503f79c8d25b964bb1a529a16f9bb74088b9d`: **8/8** checks SUCCESS, 55 offline parser tests. It does not call StrikerAPI or establish original-market compatibility.
- [#1313](https://github.com/MaksimBlud/football-ai/pull/1313) current HEAD `36baead62cf0e60b7e7fca24c5f22460764a84e3`: 3/3 rights-gate/offline checks SUCCESS. The rights manifest remains HOLD and absent from its base; the HTTP boundary denies provider calls.
- #1085 and #1086 both add the same `research/locks/market-anchor-v2-frozen-shadow.lock` path to different V2 validation workflows. They must be diff-reconciled before either is integrated independently.

### Fresh Supabase pre-match-only audit

Read-only SQL selected only event identifiers, league and timestamps from `public.odds_snapshots`:

- **3,966** snapshot rows across nine leagues and **327** unique event IDs;
- **3,915** rows satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`;
- **0** rows / events have a future kickoff with that strict chronology;
- latest snapshot is Serie A, `2026-10-13 14:48:53 UTC`.

A separate metadata-only query on `public.matches` returned **3,981** fixture rows, **0** rows with `match_date >= CURRENT_DATE`, and latest fixture date `2027-01-01`. No odds prices, score/result columns, settlements or prediction correctness fields were selected. The `odds_snapshots` schema still has no source-archive SHA or successful source-workflow-run identity, so its timestamp ordering alone cannot prove source-before-quote.

### Current official StrikerAPI documentation

Rechecked on 2027-01-02:

- `get_line_at_time` costs **5 credits** per call; the free plan advertises a 500-credit monthly balance and the latest two seasons of history. No request or estimate-only call was made.
- The strict point-in-time cut is `minutes_before_scheduled_start > 0`; `is_pregame` alone is looser and may include a capture after scheduled kickoff. Null `captured_at` is not a valid point-in-time quote.
- Rendered endpoint documentation still types `at_time.prices` as a string, while the OpenAPI contract was previously observed as an object and the example is string-shaped. No live wire response was obtained, so the contract remains unverified.
- Provider terms permit storage, research and model training on its plans, but explicitly do not grant league rights and do not publish a per-dataset upstream source list. The source-rights manifest remains HOLD; no credit was spent.

### Frozen original model and evaluation

The main candidate file's Git blob remains `ac1303f6b096664983fbf52443bd0a381b23ba21`; its embedded candidate SHA-256 is `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. It still contains the original **19 ordered features**, **20×2 weights**, **3,799** training rows, fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, training cutoff 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, and `stability_gate_passed=false`.

No admissible prospective V2 forecasts exist: **0/30**. The first target-outcome read gate remains CLOSED; no independent Brier/LogLoss comparison or market-superiority claim exists. The original weights, feature order, scaler, imputer and contract remain unchanged.

Supabase metadata continues to flag RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger` and `public.epl_ai_market_pair_ledger`. No RLS DDL was run; policies require separate review.

No provider request, API key use, credit spend, target-outcome read, Supabase write/DDL, production `.pkl` change, main update, merge, cron/schedule change or other-agent setting change occurred.
