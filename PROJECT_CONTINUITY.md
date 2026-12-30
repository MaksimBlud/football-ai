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
