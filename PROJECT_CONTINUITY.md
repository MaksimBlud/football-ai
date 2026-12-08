## 2026-12-06 05:05 UTC — source-only historical collector, exact-head CI, and unresolved provider hold

### New source-only collector PR
- [PR #1099](https://github.com/MaksimBlud/football-ai/pull/1099) is OPEN / Draft / HUMAN-MERGE, stacked directly on [#1098](https://github.com/MaksimBlud/football-ai/pull/1098) exact base HEAD `02a267e5f96af394cff98b9eaa288332a9aff441`. Current #1099 HEAD: `33cadb66b24882611ba63532e398f9408c6611bb`.
- Exact-head push validation [run #47611232016](https://github.com/MaksimBlud/football-ai/actions/runs/47611232016) completed SUCCESS: **273 tests passed**, guarded entrypoint compilation passed, and the production `.pkl` diff guard passed. This is push-event validation; no separate PR-event run was returned.
- An earlier attempt on prior head `f6818e94...` failed because inherited workflow-inventory tests still expected the retired diagnostic CLI, Supabase credentials, and weaker gate strings. The inventory was updated to require the source-only step and stronger no-push gates; the final exact-head run above is green. Do not treat the superseded failed run as the final result.
- New `serie_a_v2_historical_source_capture.py` is a dedicated source-only collector. It requires the canonical repository and main ref, rejects push events, requires provider source-capture rights/private artifact storage before filesystem or network I/O, captures only the ten frozen pre-2026/27 historical CSVs, verifies every saved byte stream against SHA-256, and writes a source-only manifest. It never imports `database`/`supabase`, reads quotes, runs inference, or reads protected 2026/27 outcomes.
- The inherited source workflow had still invoked the now-retired `serie_a_v2_live_diagnostic_report.py` CLI after the owner flag was cleared. #1099 replaces that invocation with the source-only collector, removes Supabase credentials from the source step, preserves the existing 06:13 UTC schedule and artifact name, and keeps the workflow-level live flag false. All four live/preflight/upload conditions also reject `push` events.
- The archive-gate contract was checked directly: the output retains the required legacy report filename `serie_a_v2_real_quote_diagnostic.json` and required embargo fields `public_source_files`, `2026_27_public_results_downloaded=false`, and `protect_2026_27_prospective_outcomes=true`. The Original Forward verifier pins both exact source workflow blob `296d66206d5f25aeb029bcfd27149aa4c7ff7711` and source script blob `21456b98439b3062dc852ff3a60a97eb1316a6a6`.
- #1099 does not authorize or execute capture: the default flag remains false, no workflow was dispatched, and no provider request was made.

### Parent source-first restack and root hold
- [PR #1098](https://github.com/MaksimBlud/football-ai/pull/1098) remains OPEN / Draft at `02a267e5f96af394cff98b9eaa288332a9aff441`. Exact-head push validation [#47607007177](https://github.com/MaksimBlud/football-ai/actions/runs/47607007177) passed **264 tests**; this was also push-event validation, not a separate PR-event run. It pins exact source-producing job completion and quote-capture job provenance before any quote read.
- Root hold [#781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review at `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`, with 9/9 exact-head checks SUCCESS. Provider-rights/private-storage child [#1089](https://github.com/MaksimBlud/football-ai/pull/1089) remains OPEN at `3764dde6ff5161561947d5e53a5953990cfaaa1d`, with 2/2 exact-head checks SUCCESS; it depends on #781.
- Repository metadata still reports the GitHub repository **public**. #1089 explicitly requires private storage before source/quote access and artifact upload. No repository visibility change was made. HUMAN-MERGE only; no PR was merged.

### Main still contains live-capable workflows
- Main is unchanged at `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Freshly read main workflow blobs: free historical source workflow `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`; current-form source capture `9722416862b42d55ff7181003353c39620f23cf2`; current-form forward `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35`. These main copies still contain scheduled live-capable paths and Supabase credentials but do **not** contain the branch-only `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` hold. The root hold is not merged, so its branch-only flag has no effect on main yet.
- Main Original Forward CLI still imports `database.supabase` and calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives` in `main()` (lines 273–280). The source-first fix is in #1098; #1099 repairs the source producer that #1098 retires.

### Current provider-rights state — no automated capture or inference authorization
- The rights manifest in the #1098/#1099 ancestry is `research/source_rights/football_data_co_uk.json`, blob `96ee20eb99abc2eb73d1ff67d71e1d6fcdeab310`.
- Current manifest fields: `rights_status=V2_FROZEN_INFERENCE_SCOPE_UNRESOLVED`; `research_source_capture_permitted=false`; `research_inference_permitted=false`; `ai_model_training_permitted=false`; `provider_issued_ai_inference_license=false`; `authorization=null`.
- The stated maximum of two automated download sessions per rolling seven days is a ceiling, not permission. The source-only collector and frozen inference must remain blocked until separate provider-issued grants and private storage are verified.

### Fresh read-only pre-match ledger and evaluation gate
- At 2026-12-06 05:05 UTC, a SELECT-only aggregate of `public.odds_snapshots` used strict chronology `snapshot_time_utc < created_at < commence_time_utc`. Across nine leagues: **3,966** total rows, **3,915** strictly pre-match rows, **327** events with at least one such row, **0** future events with a strictly pre-match quote. Serie A: 625 total / 620 strict rows / 63 events / 0 future events; last strict snapshot 2026-10-13 14:48:53 UTC.
- A separate metadata-only query of Serie A `league_finished_results` selected only `league, season, match_date, home_team, away_team`: 133 fixture identities for 2026-2027, 2026-08-22 through 2026-11-30. These are feature-input identities only, not prospective forecasts and not evaluation-gate completions.
- No odds values, scores, settlement fields, or target outcomes were selected. The 30-primary-completed-event gate remains **0/30**; no Brier/LogLoss or V2-over-market claim is available.
- Existing RLS advisory remains critical for `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS DDL or Supabase write was performed.

### Frozen model and safety boundary
- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order and original weights remain unchanged. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only.
- No live source capture, provider request, quote-value read, target-outcome read, Supabase write/DDL, model fit/refit, threshold tuning, promotion, production `.pkl` change, main write/merge, schedule change, or other-agent setting change occurred.

---

## 2026-12-06 04:47 UTC — Original V2 source-first restack, exact-head test evidence, and fresh pre-match availability

### Fresh main, workflow, and repository privacy
- Re-read repository metadata, latest commits, main `PROJECT_CONTINUITY.md`, the Original Forward workflow, and the open V2 PR chain. Main is still `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main continuity blob is still `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and begins at the 2026-10-18 checkpoint. This update is confined to this existing Draft #985 branch.
- GitHub repository metadata reports visibility **public**. Root #781 is OPEN / Ready for review at exact HEAD `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`, with its exact-head push plus eight PR validation workflows all SUCCESS (9/9). Child #1089 is OPEN / Ready at `3764dde6ff5161561947d5e53a5953990cfaaa1d`, with exact-head push and PR checks both SUCCESS. #1089 requires the exact repository to be private before source/quote access and artifact upload; that condition is currently false. No repository visibility change was made.
- Main `.github/workflows/serie-a-v2-forward-preview.yml` blob remains `48ce3b0d8e31c4cf293b94500e9c320047311467`. It retains the daily 08:08 UTC schedule and user-dispatch-only upstream quote workflow trigger. Root hold #781 is not merged, so its branch-only default-deny protections are not active on main.

### Direct Original Forward CLI ordering defect confirmed on main
- Main `serie_a_v2_forward_capture.py` blob is `5db02cbd1367ed25b994b152acf371421859a014`.
- Its current `main()` at lines 273–280 checks repository identity, imports `database.supabase`, reads `fetch_saved_upcoming_serie_a_quotes`, and only then calls `discover_archives`. This is a concrete direct-CLI source-before-quote ordering defect; the scheduled workflow's preceding attestation does not protect a standalone CLI invocation.
- Do not use this main CLI as evidence of safe source-first access. No CLI was run in this audit.

### New original-forward restack and exact test evidence
- [PR #1098](https://github.com/MaksimBlud/football-ai/pull/1098) is OPEN / Draft, stacked on #1095 at exact base `64a63e984683489d204f9f3eac53d7657e5255de`; its exact HEAD is `02a267e5f96af394cff98b9eaa288332a9aff441`.
- Exact-head push validation [run #47607007177](https://github.com/MaksimBlud/football-ai/actions/runs/47607007177) completed SUCCESS. Its job log confirms **264 passed in 4.61s**, guarded entrypoint compilation succeeded, and the production-model diff guard passed. This is a push-event validation; the commit-specific PR-event query returned no separate PR workflow run, so do not describe it as a full PR-event matrix.
- The restack now authenticates the exact successful source-producing `free-diagnostic` job and uses that job's `completed_at`, rather than workflow `updated_at`, as the source-before-quote boundary. It also authenticates the exact one-job `snapshot` job for user-dispatched quote-capture runs, checks workflow YAML blob SHA, binds saved quote rows to a canonical row SHA-256, and delays the Supabase import/read until after source/rights/private-repository preflight.
- Standalone frozen-shadow, live diagnostic, and as-of feature-manifest CLIs are retired in this restack; live quote access is routed through the guarded original-forward orchestration. The exact branch diff contains no production `.pkl`, frozen candidate, weight, feature-order, scaler, imputer, or protocol change.
- #1098 remains a child of #1095 → #1089 → #781. It must not be merged out of order. The exact push run is evidence of offline regressions only, not a live source capture or model-quality result.

### Fresh read-only Supabase pre-match availability
- Queried only aggregate columns from `public.odds_snapshots`; no odds values or score/result/settlement fields were selected. Strict chronology was `snapshot_time_utc < created_at < commence_time_utc`.
- Across nine leagues: **3,966** rows, **3,915** strictly pre-match rows, **327** events with at least one such row, and **0** future events with a strictly pre-match row.
- Serie A: 625 total rows, 620 strict pre-match rows, 63 events, 0 future pre-match events; last strict pre-match snapshot 2026-10-13 14:48:53 UTC. EPL's latest is 2026-10-09 15:25:57 UTC; all other league latest observations remain in September 2026.
- A separate metadata-only query selected only `league, season, match_date, home_team, away_team` identity information from `public.league_finished_results`: Serie A 2026-2027 has 133 rows and 133 unique fixture identities, dated 2026-08-22 through 2026-11-30. These are feature-input identities only; they do not count toward the separate 30-prospective-forecast evaluation gate and no outcome fields were selected.
- No current future pre-match quote cohort is available for original V2 forward inference. This is a data-availability limitation, not evidence for or against V2 quality.

### Evaluation and safety boundary
- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order and original weights remain frozen. `active_lambda=0` remains the market and `shadow_lambda=1` remains research-only.
- Prospective evaluation gate remains **0/30**. No target outcomes were read; no Brier/LogLoss or V2-over-market claim is available.
- Supabase activity was SELECT-only. No provider request, odds-value read, target-outcome read, Supabase write/DDL, model fit/refit, threshold tuning, production `.pkl` change, main update/merge, repository privacy change, schedule change, or other-agent setting change occurred.
- Existing RLS advisory remains critical for five unrelated tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS DDL was applied; policies must be designed before any owner-authorized remediation.
- HUMAN-MERGE only. No PR was merged and no live workflow was dispatched.

---

## 2026-12-06 02:52 UTC — exact-head V2 CI refresh and pre-match quote ledger

### Fresh repository and workflow state
- Re-read repository metadata, the exact `main` commit, `PROJECT_CONTINUITY.md`, the Original Forward workflow, and the open V2 PR chain. Main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc` (commit time 2026-10-18 08:20:05 UTC); main continuity blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This addendum is on the existing Draft #985 branch only.
- Main `.github/workflows/serie-a-v2-forward-preview.yml` still has its 08:08 UTC daily schedule, a user-dispatch-only `Serie A Odds Snapshots` workflow_run path, and job-level Supabase credentials. The fail-closed root hold #781 is not merged, so its branch-only flag has no effect on main yet.
- #781 remains OPEN / Ready for review at exact HEAD `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`. Exact-head push run [#47331768433](https://github.com/MaksimBlud/football-ai/actions/runs/47331768433) and eight exact-head PR validation runs (including frozen V2 shadow tests) are all SUCCESS: 9/9 combined. Its six workflow changes default live access to false, step-scope credentials, gate all live/source/artifact steps, and preserve the existing schedules. HUMAN-MERGE only; no merge was performed.
- Child provider-rights PR #1089 remains OPEN at `3764dde6ff5161561947d5e53a5953990cfaaa1d`; exact-head push [#47405184626](https://github.com/MaksimBlud/football-ai/actions/runs/47405184626) and PR [#47405193003](https://github.com/MaksimBlud/football-ai/actions/runs/47405193003) both SUCCESS. It remains dependent on #781.

### Exact-head source/quote integrity PRs
- #1092 remains OPEN / Ready for review at `92212a5ffd1846a6ea014ca74674f992d0dd42d8`; all seven exact-head PR workflows are SUCCESS. It requires real UTC offsets for original source clocks.
- #1094 remains OPEN / Ready for review at `56fac42ff1da6d8cb9babbae769644d52b7f43ab`; all seven exact-head PR workflows are SUCCESS. It requires persisted quote time strictly after the source snapshot and before kickoff.
- #1096 remains OPEN / Draft, stacked on #1094 at exact parent `56fac42ff1da6d8cb9babbae769644d52b7f43ab`; exact current HEAD `254747912bbb5be3bf6eb2cb83cd3db3e038025b`. Push run [#47568357051](https://github.com/MaksimBlud/football-ai/actions/runs/47568357051) completed SUCCESS; job log confirms **105 tests passed** and the production-model diff guard passed. Earlier attempt #47568305190 failed on a prior commit; it is superseded by the successful exact-current-HEAD run. This change uses bounded descending primary-key pages to avoid PostgREST's single-response row cap; no odds provider or write path is added.
- #1097 remains OPEN / Draft, stacked on #1092 at exact parent `92212a5ffd1846a6ea014ca74674f992d0dd42d8`; exact current HEAD `98251446103ae23b3838fc0b471f7df0d0f2a310`. Push run [#47573888063](https://github.com/MaksimBlud/football-ai/actions/runs/47573888063) completed SUCCESS; job log confirms **101 tests passed** and the production-model diff guard passed. It compares the complete set of completed-event identities from the allowed metadata fields with the current CSV identity set and fails closed on any mismatch. Its exact-head validation is a push run; no separate PR-event run was returned for this head.
- #1093 remains OPEN / Draft, stacked on the prospective artifact-persistence branch; its evaluator workflow defaults live access to false and scopes Supabase/GitHub credentials only to the gated evaluation step. #1040 → #1041 → #1042 and #1083 remain separate source-first/canonical-date chains; do not duplicate or reorder their ancestry.

### Fresh read-only pre-match odds ledger check
- Queried only aggregate metadata from `public.odds_snapshots`; selected no odds values, score/result/settlement fields, or target outcomes. Strict pre-match condition: `snapshot_time_utc < commence_time_utc`, `created_at < commence_time_utc`, and `snapshot_time_utc <= created_at`.
- Across nine leagues: **3,966** rows, **3,915** strictly pre-kickoff rows, **327** events with at least one strictly pre-kickoff row, and **0** future events with a strictly pre-kickoff row.
- By league (strict rows / all rows; strict events): Bundesliga 394/404; 35 events. EPL 1,135/1,151; 70. Eredivisie 410/412; 39. La Liga 798/806; 52. Ligue 1 387/394; 35. Primeira Liga 9/9; 9. RPL 153/156; 15. Serie A 620/625; 63. Turkey Super Lig 9/9; 9.
- Latest strict pre-match snapshot by league: Bundesliga 2026-09-11 15:49:52 UTC; EPL 2026-10-09 15:25:57 UTC; Eredivisie 2026-09-11 15:50:20 UTC; La Liga 2026-09-11 15:45:28 UTC; Ligue 1 2026-09-11 15:49:24 UTC; Primeira Liga 2026-09-11 16:06:24 UTC; RPL 2026-09-05 15:07:55 UTC; Serie A 2026-10-13 14:48:53 UTC; Turkey Super Lig 2026-09-11 16:06:26 UTC.
- This confirms no currently stored future pre-kickoff quote cohort is available for original V2 prospective inference. It is an availability limitation, not evidence for or against V2 quality.

### Research boundary
- Original candidate, 19-feature order, frozen weights/scaler/imputer, `active_lambda=0`, and `shadow_lambda=1` were not changed. No target outcomes were read. No forecast, Brier, or LogLoss result is claimed from this query.
- Supabase activity was SELECT-only. No Supabase write/DDL, paid provider request, production `.pkl` change, model refit, threshold tuning, main write/merge, schedule change, or other-agent setting change occurred.
- This update records CI and pre-match availability evidence only; it does not open the 30-primary-completed-event evaluation gate or authorize provider capture.
  
---

## 2026-12-04 19:10 UTC — exact main V2 runs, no future quotes, and rights-preflight PR

### Fresh main and frozen candidate
- Re-read repository metadata and `main`; it remains `40887ebb215730190d7a6c7a1693373ec4afcdfc` (latest main commit is still 2026-10-18 08:20:05 UTC). The main copy of this file remains stale; this update is on the existing Draft documentation PR #985 only.
- Original frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`. No candidate, feature, weight, scaler, or imputer file changed.

### Actual main Original V2 Forward — 2026-12-04
- [Run #47380668615](https://github.com/MaksimBlud/football-ai/actions/runs/47380668615), job #145207590119, main SHA above, completed SUCCESS.
- The source-attestation step verified artifact #15852862392 from run #47356815713: 10 historical source files and 3,800 historical result rows. The attestation output was `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET`, with 0 forecasts and 0 paid-provider calls.
- The original-forward CLI then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, and `supabase_writes=0`. It created no forecast and is not a prospective evaluation.
- Output artifact #15863387493 is 1,460 bytes; uploaded ZIP SHA-256 `a76b18bb186a55c7c0ebed44edcef84c2c94753fcb9c2a24979d7cd751813249`.

### Actual main Current-Form Forward — 2026-12-04
- [Run #47382211147](https://github.com/MaksimBlud/football-ai/actions/runs/47382211147), job #145213058058, main SHA above, completed SUCCESS.
- It verified source archive #15815701278, SHA-256 `e42a644c6006a9956bfb0c50e494016b6076e0fce4d2aae0cd3b9cc30efc82e6`, from source-capture parent run #47280968924. The archive contains 10 historical CSVs / 3,930 historical rows plus 130 current-season lagged feature-input rows. The feature-input gate count is 130; this is NOT the separate prospective outcome-evaluation gate.
- Source observation time was 2026-12-04 06:24:22.920150 UTC; the parent run completed at 06:24:27 UTC. At forward verification the source age was 38,191 seconds, inside the existing 24-hour limit.
- Runtime reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. No V2 forecast was created.
- Output artifact #15864967062 is 443,015 bytes; uploaded ZIP SHA-256 `86bf6fb28797c41ba288aa5397ac05d4fcfb17159a01431ac5be68ae59306b53`.

### Fresh read-only Supabase pre-match quote metadata
- Re-ran a SELECT-only aggregate against `public.odds_snapshots`, selecting only league, event IDs, snapshot/persistence/kickoff timestamps and counts. No odds values, scores, results, settlements, or target-outcome columns were selected.
- Across nine leagues: **3,966 snapshots**, **327 events**, **3,915 strictly pre-kickoff snapshots**, and **0 future events** with both `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`.
- League strict-pre-kickoff counts: Bundesliga 394/404; EPL 1,135/1,151; Eredivisie 410/412; La Liga 798/806; Ligue 1 387/394; Primeira Liga 9/9; RPL 153/156; Serie A 620/625; Turkey Super Lig 9/9. Every league has 0 future events with a strict pre-kickoff quote.
- This is a market-data availability blocker, not evidence for or against V2 quality.

### New CI-confirmed child security PR
- [PR #1089](https://github.com/MaksimBlud/football-ai/pull/1089), Ready for review / OPEN / unmerged, is stacked on root live-access hold #781 at exact base HEAD `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`. Its exact HEAD is `3764dde6ff5161561947d5e53a5953990cfaaa1d`.
- Exact-head push run [#47405184626](https://github.com/MaksimBlud/football-ai/actions/runs/47405184626) and PR run [#47405193003](https://github.com/MaksimBlud/football-ai/actions/runs/47405193003) both completed SUCCESS. The job reports 118 original V2 regression tests passed, 42 provider-rights/preflight tests passed, and the production `.pkl` diff guard passed.
- #1089 pins the current Football-Data rights manifest Git blob SHA-1 `96ee20eb99abc2eb73d1ff67d71e1d6fcdeab310`, independently checks automated source-capture and frozen-inference permissions, and checks private repository storage before live access and again before source-artifact upload across all five V2 live/recovery workflows. The manifest currently denies both scopes and AI training; the workflow live flag remains false. No live workflow was dispatched.
- #1089 supersedes the overlapping private-only guard in #1061; do not merge #1061 separately if #1089 is accepted. #1089 must not merge before #781. HUMAN-MERGE only.
- Existing source-first capability ancestry #1042 remains open and is not duplicated by #1089.
- The source-first chain remains #1040 (HEAD `501a2563e24cd09777640004f240db8af75afc5d`) → #1041 (HEAD `f71945c064547e4d9265aa58b3fa2af55d9389f6`) → #1042 (HEAD `be42021739142cecf6a8b0ba983998ce8ba25db7`). All three are OPEN / Draft / stacked; #1042's exact PR runs #46876867864 and #46876867929 are SUCCESS. Keep that chain intact; #1089 only adds provider-rights/private-storage workflow preflights and does not replace the source-first capability fix.

### Evaluation boundary
- Prospective primary-completed-event gate remains **0/30**. The 130 current-season feature-input rows do not count as completed primary evaluation events.
- Independent Brier and LogLoss versus the market remain unavailable; no V2-over-market claim is admissible.
- No provider request, quote value read, target-outcome read, Supabase write/DDL, model inference, training/refit, threshold tuning, production `.pkl` change, main write/merge, cron change, or other-agent setting change occurred in this iteration.

---

## 2026-12-03 17:51 UTC — observed main V2 runtime dependency drift

### New reproducibility finding from exact main job logs
- Main is still `40887ebb215730190d7a6c7a1693373ec4afcdfc`; this addendum updates only the existing documentation branch for PR #985.
- Original V2 Forward [run #47082826947](https://github.com/MaksimBlud/football-ai/actions/runs/47082826947), job #144170939407, and Current-Form Forward [run #47084286789](https://github.com/MaksimBlud/football-ai/actions/runs/47084286789), job #144176052133, both installed the numerical stack from unpinned workflow commands (`pip install pandas numpy scipy scikit-learn requests supabase python-dotenv pytest`).
- The actual Python 3.12 install logs for both runs show `numpy 2.5.5`, `scipy 1.18.1`, `pandas 3.1.2`, `scikit-learn 1.9.1`, and `pytest 9.2.0`. These versions are runtime observations, not a model-quality result. A future scheduled run can resolve different package versions without a source commit changing, so this is a reproducibility gap for frozen inference.
- Current-Form Forward still reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, and `target_outcomes_scored=false`; no inference output or Brier/LogLoss was obtained.

### Existing fix; do not duplicate it
- [PR #983](https://github.com/MaksimBlud/football-ai/pull/983), Draft / OPEN, exact HEAD `d1b321276ccd798098305acfc8cf03a5205c45d9`, already adds Python 3.11/3.12 exact dependency lock files and switches the original-forward, current-form source-capture, current-form forward, and free diagnostic workflows to those locks. Its exact-head checks are **2/2 SUCCESS**.
- [PR #984](https://github.com/MaksimBlud/football-ai/pull/984), Draft / OPEN, exact HEAD `faadd6ae7ccd163af58cfcc48e59e51812058b0c`, aligns NumPy/SciPy across Python 3.11 and 3.12 (`numpy 2.4.6`, `scipy 1.17.1`) and has **2/2 exact-head checks SUCCESS**.
- These PRs remain stacked on the private/source-first ancestry under #781 and are not active on main. Keep their ancestry intact; do not create a duplicate lock PR or merge a child ahead of its parents.

### Current source and evaluation boundary
- The same main Current-Form Forward run verified source artifact #15688623806 (SHA-256 `3dce592933d13d49e2e05f78cc406536ce93775860bfcf86392e07ac7d709140`) before its quote-read stage, but found no saved quote. Its public artifact #15707607299 still contains the source-used ZIP directory; root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains the default-deny remedy, OPEN / Ready for review / unmerged, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, **9/9 exact-head checks SUCCESS**.
- Read-only Supabase metadata still shows 133 Serie A 2026-2027 fixture rows, with `source_updated_at_utc` NULL on all 133 and `persisted_at_utc` present on all 133. The odds metadata query still returns zero future events with both snapshot and persistence strictly before kickoff. No score, result, odds value, settlement or target-outcome column was selected.
- Provider rights remain unresolved. No provider request, quote read, target-outcome read, Supabase write/DDL, model inference, refit, threshold tuning, production `.pkl` change, main update, merge, or schedule/other-agent setting change was performed. The frozen candidate SHA, 19-feature order, weights, `active_lambda=0`, and `shadow_lambda=1` remain unchanged.

---

## 2026-12-03 10:17 UTC — run 11: fresh main runtime, zero future quotes, and exact-head V2 checks

### Fresh main and continuity state
- Re-read repository metadata, `main`, and the main copy of `PROJECT_CONTINUITY.md`. Main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main continuity blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and still begins at the 2026-10-18 checkpoint.
- Updated this existing documentation PR #985 only; no main write or merge. The prior PR-branch continuity blob was `a4a9a3a188a26187cc2b838e05667811a9ece3b1`. The update records the verified 2026-12-03 10:07–10:16 UTC runtime evidence below.

### Actual main Original V2 Forward run
- [Run #47082826947](https://github.com/MaksimBlud/football-ai/actions/runs/47082826947), main SHA above, completed SUCCESS at 2026-12-03 10:07 UTC.
- The exact job ran **71 tests PASS** before source attestation and forward capture.
- Independent source attestation verified original historical archive artifact **#15694851199**, created by run **#47054719278**. GitHub artifact metadata confirms SHA-256 `c526e84f392715584ae3ad4f9cb51f77b9f00d9cd25c6174a7311b570fd373fd`, 425,067 bytes, 10 historical CSVs and 3,800 historical results.
- The actual forward CLI reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, and `supabase_writes=0`. It generated no forecast.
- Output artifact **#15707417123** was independently re-read from the run's artifact catalog: SHA-256 `6939cdfe389fa8ec46f65d1434d6f7dcfdba51832f4af75b9d153d328655467a`, 1,460 bytes.
- Important ordering boundary: the workflow has a separate source-attestation step before invoking the CLI, but main `serie_a_v2_forward_capture.py` still initializes the database and reads saved quotes before its own `discover_archives()`. The CLI does not consume an internal capability/result from the earlier attestation step. Do not describe the direct main CLI as independently source-first. The capability-based fix remains in the unmerged #1042 ancestry.

### Actual main Current-Form Forward run
- [Run #47084286789](https://github.com/MaksimBlud/football-ai/actions/runs/47084286789), main SHA above, completed SUCCESS at 2026-12-03 10:16 UTC; **53 tests PASS**.
- It verified the exact current-form source archive **#15688623806**, created by successful main source-capture run **#47044244637**. GitHub artifact metadata confirms SHA-256 `3dce592933d13d49e2e05f78cc406536ce93775860bfcf86392e07ac7d709140`, 441,847 bytes, 11 source files.
- Runtime verification recorded 10 frozen historical CSVs / **3,930 historical rows**, plus **130 current-season lagged feature-input rows**. The feature-input metadata gate count was 130 (above the preregistered 30); source observation was 2026-12-03 05:40:51.190907 UTC and the successful parent run completed at 05:40:55 UTC. At forward verification the source was 16,528 seconds old, within the unchanged 24-hour source-age limit.
- Crucially, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. The feature-input gate is NOT the separate target-outcome evaluation gate.
- Output artifact **#15707607299** was independently re-read from the run's artifact catalog: SHA-256 `db01b8bcf5386d0bb2d1c2b6fbae8af9a32ff0e2b3534102513d93d3536017db`, 443,001 bytes.

### Fresh Supabase pre-match availability
- A SELECT-only query against `public.odds_snapshots` filtered to future kickoffs and required both `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`, with both timestamps no later than database now. It returned **zero rows**. Only league/event counts and timestamps were requested; no odds values, scores, results, settlements, or target outcomes were selected.
- Therefore there is no currently saved future pre-kickoff quote to pair with the verified source archive. This is a data-availability blocker, not evidence for or against V2 quality.

### Exact-head V2 PR checks and integration boundary
- [PR #1083](https://github.com/MaksimBlud/football-ai/pull/1083), HEAD `d4e1aebc6703ac8d85dc97b78f299f047abd0d33`, exact PR run [#47091088359](https://github.com/MaksimBlud/football-ai/actions/runs/47091088359): Python 3.11 **431 passed**, Python 3.12 **431 passed**; compilation and production `.pkl` diff guards passed. It rejects noncanonical historical date tokens before calendar parsing. It remains Draft and stacked on #1082; do not merge it independently of its parent chain.
- [PR #1066](https://github.com/MaksimBlud/football-ai/pull/1066), direct base `main`, HEAD `d6a5a316da586a5ac2f28aae29aa0bd401cf1309`, has **7/7 exact-head PR workflows SUCCESS**. It adds fail-closed pagination/cardinality/total-count/duplicate-ID validation to original and current-form source artifact catalogs.
- [PR #1071](https://github.com/MaksimBlud/football-ai/pull/1071), direct base `main`, HEAD `fd4c7ec04d756ba336297b68a9bfa2ebb5100b7b`, has **8/8 exact-head PR workflows SUCCESS**. It rejects a canonical team appearing in multiple date-only historical fixtures on the same calendar date, avoiding arbitrary rolling-feature order.
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / unmerged at HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, with **8/8 exact-head PR workflows SUCCESS**. It defaults V2 live access off and gates source/quote access and artifact upload; until HUMAN-MERGE and a post-merge audit, main's scheduled workflows remain active.
- No PR was merged and main was not changed.

### Frozen model and scientific status
- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`.
- Historical stability gate remains FAILED. Independent prospective outcome evaluation remains **0/30**. No Brier/LogLoss comparison or V2-over-market claim is admissible.
- The open candidate-freeze/right-controls PR #993 is a stacked change: its own PR diff contains 30 commits / 16 files, while its head is 136 commits ahead of current main and the cumulative main-to-head compare touches 48 files. It is not a small standalone freeze patch; resolve/restack its parent chain before integration.

No provider request/download was initiated. No paid API, Supabase write/DDL, target-outcome read, model inference, training/refit, threshold tuning, production `.pkl` change, main write/merge, schedule change, or other-agent setting change occurred in this audit.

---

## 2026-12-03 07:05 UTC — run 11: exact historical count preservation and fresh live-main hold audit

### New exact-head V2 integrity result
- [PR #1080](https://github.com/MaksimBlud/football-ai/pull/1080), Draft child of #1079, exact HEAD `e712f480e56655047c03c66e6bda69ecdc11d977`, exact parent #1079 HEAD `a4a7cbadf04082690035a284e0669ac660fccb72`; compare is 5 ahead / 0 behind.
- The current-season source parser already used Decimal for exact raw counts, but the ten frozen historical CSVs in the current-form archive were still read with pandas dtype inference before `pd.to_numeric`. A mixed column `9007199254740993` / `1.0` could become float64 `9007199254740992.0` and pass the integral-count check.
- #1080 reads all eight archived goal/corner/card count columns as strings, parses with Decimal, rejects non-finite/fractional/negative/int64-overflow values and ambiguous direct floats at/above 2^53, and returns normalized int64 history from archive verification before quote discovery/read.
- Synthetic archive regression recomputes the inner CSV SHA and outer ZIP SHA, then proves the exact integer survives; direct regressions cover Decimal tokens and ambiguous large floats. No original feature, weight, scaler, imputer, candidate or protocol values changed.
- Exact-head PR run [#47054565015](https://github.com/MaksimBlud/football-ai/actions/runs/47054565015): Python 3.11 **409 passed**, Python 3.12 **409 passed**; compilation and production model-binary diff guard passed in both jobs. Earlier intermediate run #47054181554 failed only because the synthetic test helper attempted to update a non-existent second CSV row; the helper now appends a valid second synthetic fixture and updates its manifest row count. The superseding exact-head run above is the validation checkpoint.
- Parent [#1079](https://github.com/MaksimBlud/football-ai/pull/1079), exact HEAD `a4a7cbadf04082690035a284e0669ac660fccb72`, remains Draft; exact CI #47047944368 passed **406 tests** on Python 3.11 and 3.12. #1078 exact CI #47047070168 passed 366 per Python; #1077 exact CI #47041479967 passed 359 per Python. #1080 must not merge before #1079 and its parent chain.

### Fresh main/runtime and root-hold boundary
- Re-read repository branch, main and main `PROJECT_CONTINUITY.md`. Main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main continuity blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`, whose first section still dates to 2026-10-18. Existing documentation PR #985 is still Draft/open at HEAD `6625b7f5d58c50a198a0a6fb41b1d060fb6755e7`, 36 commits ahead of main; no main write or merge occurred.
- Fresh scheduled main Current-Form Source Capture run [#47044244637](https://github.com/MaksimBlud/football-ai/actions/runs/47044244637) completed SUCCESS on main SHA above. Artifact metadata only: artifact #15688623806, 441,847 bytes, SHA-256 `3dce592933d13d49e2e05f78cc406536ce93775860bfcf86392e07ac7d709140`.
- Current-Form Forward-Only Preview run [#47044352166](https://github.com/MaksimBlud/football-ai/actions/runs/47044352166) also completed SUCCESS on the same main SHA. Artifact metadata only: artifact #15689562793, 442,995 bytes, SHA-256 `f58794d255019cf1eefe5e6170a95f8630da400646786367924982cdfeb1c5ac`.
- Neither artifact was downloaded or opened in this audit. No current-season result/score values were selected from Supabase or artifacts. The runs nevertheless confirm that main's scheduled source/forward jobs and artifact uploads remain active while the hold is unmerged.
- Main source-capture workflow still exposes Supabase credentials at job scope and uploads artifacts with `if: always()`; main current-form forward workflow also has job-level Supabase/GitHub credentials and unconditional `if: always()` artifact upload. The repository remains public. Root [#781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, with 9/9 exact-head checks SUCCESS. This root hold is not active on main until HUMAN-MERGE and a post-merge fresh-main audit.

### Original-forward source-before-quote stack
- Main `serie_a_v2_forward_capture.py` still reads saved quotes before discovering/verifying source archives. Do not claim source-before-quote is implemented on main.
- [#1042](https://github.com/MaksimBlud/football-ai/pull/1042), exact HEAD `be42021739142cecf6a8b0ba983998ce8ba25db7`, contains the original-forward source-first callback: it verifies the newest source artifact, parent workflow/job provenance, archive SHA and frozen-candidate proof before invoking the deferred Supabase quote reader; quote rows additionally require a successful collector run strictly after source completion. Exact-head source-first and frozen-shadow workflows passed on Python 3.11/3.12 (262 and 277 tests per job respectively); the standalone shadow CLI is retired.
- A fresh compare found [#1043](https://github.com/MaksimBlud/football-ai/pull/1043) is stale against the current #1042 head: 5 ahead / 2 behind, merge base `1c07f20b3ee0f56dc920ff837a9fd64dcee4d75c`. Descendants #1045, #1046, #1047 and #1048 are internally stacked on that older #1043 head, so the #1043+ descendant chain must be restacked on current #1042 and exact CI rerun before integration. No branch was rebased in this run.

### Fresh read-only pre-match market audit and safety
- Only aggregate timestamp/identity fields from `public.odds_snapshots` were queried. Serie A: **625** snapshots / **63** event IDs; **620** satisfy both `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`; **5** rows have a snapshot or persistence timestamp at/after kickoff; **0** future events have a strictly pre-kickoff saved snapshot. Latest snapshot: `2026-10-13 14:48:53.042620+00`. No odds values, result, score, goal or settlement fields were selected.
- Supabase schema advisory still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. Critical exposure; no RLS/DDL change was made. Do not enable RLS without deliberate policies.
- Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; historical stability remains FAILED and prospective evaluation remains **0/30**. No Brier/LogLoss or superiority claim is admissible.
- No provider request/download initiated by this audit, no paid API call, no Supabase write/DDL, no target-outcome read, no inference/refit, no threshold change, no production `.pkl` change, no main write/merge, and no schedule or other-agent setting change.

---

## 2026-12-03 03:52 UTC — run 11: exact-head V2 integrity and source-before-quote audit

### Fresh main and frozen candidate
- Re-read GitHub repository metadata, `main`, and `PROJECT_CONTINUITY.md`. The repository is still public. `main` remains exactly `40887ebb215730190d7a6c7a1693373ec4afcdfc` (commit time `2026-10-18T08:20:05Z`); main continuity blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. No main write or merge occurred.
- Original frozen candidate fingerprint remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered inputs, 20×2 weights (including intercept), 3,799 training rows; `active_lambda=0`, `shadow_lambda=1`; historical stability remains FAILED and prospective outcome gate remains 0/30. No feature, weight, scaler, imputer, candidate, or production `.pkl` bytes changed.

### Exact-head PR checks re-read
- [#781](https://github.com/MaksimBlud/football-ai/pull/781), HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`: **9/9 SUCCESS**, Ready/open, direct base `main`. Root live-access hold is still not integrated.
- [#1066](https://github.com/MaksimBlud/football-ai/pull/1066), HEAD `d6a5a316da586a5ac2f28aae29aa0bd401cf1309`: **7/7 SUCCESS**, Ready/open, direct base `main`. It adds bounded, stable-total, exact-cardinality and duplicate-ID validation for both original and current-form source artifact catalogs.
- [#1071](https://github.com/MaksimBlud/football-ai/pull/1071), HEAD `fd4c7ec04d756ba336297b68a9bfa2ebb5100b7b`: **11/11 SUCCESS**, Ready/open, direct base `main`.
- [#1073](https://github.com/MaksimBlud/football-ai/pull/1073), HEAD `3269fa3e18d20e0c3818c1d6f24f5180de9fb729`: **4/4 SUCCESS**, stacked on #1071.
- [#1075](https://github.com/MaksimBlud/football-ai/pull/1075), HEAD `7ee956a2bddce9749f94529c62a8f2f9a80f1e76`: **5/5 SUCCESS**, stacked on #1073.
- [#1074](https://github.com/MaksimBlud/football-ai/pull/1074), HEAD `bebddcc2a11d868bd9cb557a3dae333e2ccf61b0`: **8/8 SUCCESS**, stacked on #1068.
- [#1076](https://github.com/MaksimBlud/football-ai/pull/1076), HEAD `5103baae682937eabb644a4780808239bcde66ff`: **8/8 SUCCESS**, stacked on #1074.
- [#1070](https://github.com/MaksimBlud/football-ai/pull/1070) remains Draft and only adds CI path-trigger coverage for the shared artifact-catalog helper; do not treat it as integrated. No PR was merged in this run.

### Source-before-quote implementation boundary
- Re-read the actual main script. In main `serie_a_v2_forward_capture.py`, `main()` still calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()` (quote-first). Do not claim source-before-quote is implemented on main.
- The source-first capability is in the unmerged #1042 ancestry. Its internal preflight verifies the newest source artifact's successful parent workflow, full ZIP SHA/archive contract and frozen candidate fingerprint before invoking the saved-quote callback; it then checks quote-collector workflow/job provenance and canonical quote-row SHA. This is offline/branch code, not live main proof.
- Main current-form forward code does verify the latest source archive before creating the Supabase client and reading saved quotes, but its source/rights/private-repository guards are still in unmerged dependency PRs. #781 remains the root live-access hold; #1061 and #1068 are additional stacked guards.

### Fresh read-only pre-match odds audit
- Supabase project `besxwboamipygwvrsblz` is `ACTIVE_HEALTHY`. Only `public.odds_snapshots` was queried; no results, goals, settlement or target-outcome columns were read.
- Serie A: **625** saved snapshots / **63** event IDs; **620** satisfy `snapshot_time_utc < created_at < commence_time_utc`; **0** were persisted at/after kickoff; 5 snapshots themselves are at/after kickoff; **0** future strict pre-kickoff rows. Latest snapshot is `2026-10-13 14:48:53.042620+00`; latest persistence is `2026-10-13 14:48:53.157404+00`. No new admissible prospective market observations exist.
- No quote values were selected. The separate 30-completed-prospective-forecast target-outcome gate remains CLOSED at 0/30; no Brier/LogLoss or superiority claim is admissible.

### Additional safety advisory
- Read-only Supabase schema inspection again reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This is a critical exposure advisory. No RLS/DDL change was made; remediation requires deliberate policy design, not enabling RLS blindly.

No provider request/download, paid API call, Supabase write/DDL, target-outcome read, inference, training/refit, threshold tuning, production change, main write, merge, schedule change, or other-agent setting change occurred.

---

## 2026-12-02 20:56 UTC — run 11: current-form boundary audit and exact-head CI refresh

### Fresh repository and original V2 state
- Re-read the repository default branch and this file before work. Public `main` is still `40887ebb215730190d7a6c7a1693373ec4afcdfc` (commit timestamp 2026-10-18T08:20:05Z); main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. No main write or merge occurred.
- Frozen candidate on main remains blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, artifact SHA256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights (19 feature rows plus intercept), 3,799 training rows, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, `research_only=true`. No candidate bytes or original feature/weight/scaler/imputer values changed.
- Current main original-forward workflow blob is `48ce3b0d8e31c4cf293b94500e9c320047311467`; the separate real-source attestation step is ordered before the preview step. However, the standalone original-forward script blob `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()` inside `main()`. The source-first capability implementation is in the unmerged #1042 ancestry; do not treat it as integrated on main.

### New exact-head code/CI evidence
- [PR #1068](https://github.com/MaksimBlud/football-ai/pull/1068) remains Draft/open, exact HEAD `5884b6c6bf508a44cb2b7ded81aa623433d634b1`, parent #1064 exact HEAD `51f7c5af31481c2f3089a473b6784e25fbaa3066`. It adds canonical `GITHUB_REPOSITORY` + `GITHUB_REF=refs/heads/main` guards before current-form source ZIP access, source-capture rights callbacks, Supabase metadata, filesystem staging, or HTTP; pins the verifier to the exact changed source-capture blob. Exact-head checks: **6/6 SUCCESS** (two isolated source-first runs × Python 3.11/3.12 plus two frozen-shadow Python jobs). This is synthetic/offline validation, not live provider access.
- [PR #1067](https://github.com/MaksimBlud/football-ai/pull/1067) remains Draft/open, exact HEAD `36623c41e54a2154ecb3dd1b6dfa1cf7d4499216`; exact-head checks: **8/8 SUCCESS**. It hardens the original-forward `get_archive()` main-context boundary. It is stacked on #1062 → #1042 and is not integrated.
- [PR #1066](https://github.com/MaksimBlud/football-ai/pull/1066) remains open/Ready for review, exact HEAD `d6a5a316da586a5ac2f28aae29aa0bd401cf1309`; **7/7 exact-head checks SUCCESS**. It rejects incomplete/inconsistent GitHub artifact catalogs using stable `total_count`, exact page cardinality, duplicate-ID checks and a bounded three-page catalog.
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains open/Ready for review, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`; **9/9 exact-head checks SUCCESS**. It defaults all V2 live source/quote operations off, removes credentials from default workflow environments, gates live steps and artifact publication behind explicit allow=true and successful completion, and preserves existing schedules. This hold is NOT on main yet. Until manual integration, main's scheduled live workflows and public `if: always()` artifact uploads remain a rights/privacy blocker.
- The #1068 ancestry is #1064 → #1063 → #1042; retain HUMAN-MERGE and do not merge a child before its parent chain. No PR was merged in this run.

### Read-only Supabase pre-match audit (2026-12-02)
- Project status was `ACTIVE_HEALTHY`; only read-only schema/aggregate SELECTs were used.
- `public.league_finished_results` metadata only, Serie A 2026-2027 and dates before database current_date: **133 rows / 133 raw (date, home, away) fixture keys**, **133 NULL `source_updated_at_utc`**, 0 NULL `persisted_at_utc`, latest match date `2026-11-30`, latest persistence `2026-12-02 10:41:35.033944+00`. No score/result columns were selected. Raw SQL identity counts are not a pass of the stricter canonical/duplicate/team-collision gate in #1063.
- `public.odds_snapshots`, Serie A: **625 snapshots / 63 event IDs**; **620** satisfy `snapshot_time_utc < created_at < commence_time_utc`; 5 chronology exceptions; **0 future strict pre-kickoff snapshots / 0 future events**. Latest strict snapshot remains `2026-10-13 14:48:53.042620+00`. No odds values or outcomes were selected.
- Feature-source metadata does not open the separate target-outcome gate. Eligible prospective completed forecasts remain **0/30**; no Brier/LogLoss comparison is admissible and no V2-versus-market superiority claim is made.

No provider request/download, paid API call, quote read, target-outcome read, Supabase write/DDL, model inference, training/refit, threshold tuning, production `.pkl` change, main write, merge, schedule change, or other-agent setting change occurred.

---

## 2026-12-02 15:02 UTC — future-row outcome embargo parser restacked on latest source-first head

### New safe code result: PR #1063
- Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main `PROJECT_CONTINUITY.md` is still the 2026-10-18 checkpoint. No main change was made.
- The older #1050–#1060 parser stack was materially divergent from the latest #1042 capability head: compare #1042 HEAD `be42021739142cecf6a8b0ba983998ce8ba25db7` with #1060 HEAD `c65a7516621d278a8f3c7c3c5c1ee1dfe46e9727` reports **112 ahead / 2 behind / 21 files**. Do not merge that large stale stack as a unit.
- Restacked only the current-form source parser and its dependent forward verifier onto the exact #1042 HEAD in [PR #1063](https://github.com/MaksimBlud/football-ai/pull/1063). Final HEAD: `3a30799108d69a459b58c65b1ea5bf683ee27944`; base is #1042's exact `be42021739142cecf6a8b0ba983998ce8ba25db7`; Draft / OPEN / mergeable. It changes four files and does not touch the frozen candidate, model weights, feature builder, or production artifacts.
- The main current-form parser previously used pandas to materialize the entire current-season CSV before date filtering. The restacked parser now scans only the CSV prefix through the date for same-day/future rows; those row tails are not sent to `csv.reader` or pandas. Only completed prior-day rows are fully parsed as lagged inputs.
- Additional checks require canonical date-only values, exact nonnegative integer parsing (no float precision loss), unique/reversed-fixture rejection, and no same-day team collisions after the V2-local Atalanta alias. The preregistered 30-primary-event gate and separate 30-eligible-prospective-forecast evaluation gate remain unchanged.
- The forward archive verifier now pins the new source-script blob `5691b342f3068e6ff3ed27fea6ce2e9947db7f32` and consumes the expanded validation tuple.
- Exact final-head CI: PR run [#46909188988](https://github.com/MaksimBlud/football-ai/actions/runs/46909188988) and push run [#46909179693](https://github.com/MaksimBlud/football-ai/actions/runs/46909179693) both SUCCESS; Python 3.11 and 3.12 each report **328 passed** in each run (4/4 exact-head checks). Production `.pkl` diff guard passed. An earlier intermediate SHA failed 6 tests because the downstream tuple caller and workflow assertions still reflected the older source-only-budget stack; both were fixed before the final SHA, and the failed intermediate run is not counted as success.
- This PR remains stacked on #1042 and must not be merged before its ancestors. HUMAN-MERGE only.

### Fresh read-only pre-match Supabase metadata
- `public.league_finished_results`, `SERIE_A`, season `2026-2027`, match_date before the current date: **133 rows**, 133 raw ordered fixture keys, **133/133 NULL `source_updated_at_utc`**, 0 missing `persisted_at_utc`; latest match date `2026-11-30`; latest persistence `2026-12-02 10:41:35.033944+00`. Persistence time is not the provider's source-first observation time. No goals/results were selected.
- `public.odds_snapshots`, `SERIE_A`: **625 rows / 63 event IDs**; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 5 chronology exceptions; **0 future strict pre-kickoff rows**. Latest strict snapshot remains `2026-10-13 14:48:53.042620+00`. No odds values or outcomes were selected.
- The existing local V2 alias/duplicate audit previously counted 130 normalized identities from those 133 raw metadata rows. The strict current-form gate must apply the canonical duplicate/team-collision checks in #1063; the SQL count alone is not a gate pass.

### Rights and model invariants
- Football-Data source-capture and inference permissions remain HOLD; no provider request, archive download, or live inference was made. #781 remains OPEN / Ready for review / mergeable / unmerged at `7c7d444de452ab2d0765001283d3a16ff60a1620`; #1061, #1042, #1062 and #1063 remain unmerged.
- 5DollarFootballAPI remains a feature-source candidate only, not an admissible replacement for the frozen multi-book market anchor: no authenticated Free statistics response, no documented current/latest pre-match quote timestamp, and the timestamped tick-history endpoint is Ultra-only. No account/key or API request was made.
- Frozen candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows; original feature-builder Git blob SHA remains `401b3a0893371bfa4a488ec92a4a54af2678c8f7`; `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED.
- Prospective outcome-evaluation gate remains **0/30** eligible completed forecasts. No new Brier/LogLoss comparison or market-superiority claim is admissible.

No merge, main write, Supabase write/DDL, provider request, paid API call, protected target-outcome read, production `.pkl` change, model refit, threshold tuning, auto-promotion, bet, schedule change, or other-agent setting change occurred.

---

## 2026-12-02 12:03 UTC — original-forward main-ref guard and exact-head regression proof

### New original V2 CLI boundary finding and fix
- Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main continuity file remains the 2026-10-18 checkpoint.
- Main original forward workflow exposes `workflow_dispatch` without a branch filter. The original CLI checked repository identity and live-access/provider/private gates, but did not require `GITHUB_REF == refs/heads/main`. The current-form forward CLI already enforces this exact ref.
- Added the missing fail-closed main-ref check to the existing source-first review stack [PR #1042](https://github.com/MaksimBlud/football-ai/pull/1042), immediately after repository identity and before the live-access gate, rights checks, metadata discovery, or quote callbacks.
- Added a dynamic negative CLI regression: a non-main ref is rejected before the live-access gate, any archive/quote metadata, output-directory creation, or database import. The shared synthetic test fixture now sets the expected main ref for legacy CLI tests.
- Updated exact HEAD: `be42021739142cecf6a8b0ba983998ce8ba25db7`. PR #1042 remains Draft / OPEN / HUMAN-MERGE; no merge or main change.
- Exact-head CI on this SHA: 8/8 check-runs SUCCESS. Source-first isolated validation (push and PR) passed **262 tests on Python 3.11 and 3.12** in both runs. Frozen V2 shadow tests (push and PR) passed **277 tests on Python 3.11 and 3.12** in both runs. All four matrices compiled the changed modules; the production `.pkl` diff guard passed.
- GitHub compare confirms #1042's ancestry includes #1028's quote-capture-run provenance head `0756058c3b848b1cb09c1fa1e0f30901b86e9b03` (0 behind, 113 commits ahead). Thus the source-first helper capability stack carries the strict quote-run provenance, exact quote-collector workflow blob pin, source workflow/ZIP verification, and direct-helper guard; do not create a parallel duplicate.
- The new ref check is an execution-boundary guard only. It does not alter the frozen 19 features, 20×2 weights, scaler/imputer, candidate SHA, active/shadow lambda, data, schedule, provider permissions, or production artifacts.

### Rechecked live-main runtime and provider boundary
- Current-form source capture run #46779243558: 19 tests PASS; 128 completed primary-event metadata identities; 130 current-season history rows; 10 historical CSVs; 0 paid calls; 0 Supabase writes. Public Actions artifact #15556153222 is 441,849 bytes, digest `4cfe1984491926523508dfe118681467309d7f95133f7bcb834b895ee8306b35`.
- Current-form forward run #46819739097: 53 tests PASS; source artifact #15556153222 and its digest verified; 0 saved quotes; 0 shadow forecasts; 0 target-outcome reads/scoring; 0 writes. It nevertheless published public artifact #15574469863 (443,012 bytes), digest `cd8ccb8ca26067e25e219709c3445fd1dffbc77ee1f1ccf445c484c7e1fa2355`.
- The attested upstream free-diagnostic run #46792799658 itself completed 53 tests and reported 0 quoted fixtures, 0 scored diagnostics, 0 paid provider requests, and 0 Supabase writes; nevertheless it uploaded public source artifact #15560569545 (425,066 bytes, SHA-256 `079640af43dae15f27818b8435bde77d5554652521fbbd414e3d02cd1c2bf513`). The artifact was not downloaded or opened.
- Original forward run #46818821431: 71 tests PASS; source attestation verified artifact #15560569545 / source run #46792799658; 3,800 historical results; 0 quotes; 0 forecasts; 0 paid calls; 0 Supabase writes. Its output artifact #15574273863 is only 1,460 bytes.
- Raw provider archives were not downloaded or opened. Football-Data rights remain HOLD for automated capture and inference. Public artifact publication is still a material blocker on main until root hold #781 and the private-storage guard chain are manually integrated. Do not start another source capture or inference from this provider before written clearance.
- Metadata-only Supabase recheck: Serie A 2026-2027 has 133 fixture metadata rows through 2026-11-30; all 133 lack `source_updated_at_utc`. After the local identity normalization audit, 130 identities were counted; the workflow's stricter feature-input gate reported 128. This is not the 30-event outcome-read gate.
- Aggregate odds metadata: 3,966 snapshots / 327 event IDs across nine leagues; strict future pre-kickoff quote rows/events remain 0/0. Latest strict Serie A snapshot remains 2026-10-13 14:48:53 UTC.

### Integration and evaluation state
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable at `7c7d444de452ab2d0765001283d3a16ff60a1620`; eight exact-head PR runs plus shadow push run #46281254823 succeeded (9/9). HUMAN-MERGE only.
- [PR #1061](https://github.com/MaksimBlud/football-ai/pull/1061) remains Draft / OPEN on #781 at `401738c3b11907f0996b80da67a09411b6e49557`; its private-repository guard passed 8 tests on each Python version (2/2 matrix jobs). It is an additional child guard, not integrated.
- The candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`, stability gate FAILED.
- Prospective outcome-read/evaluation gate remains CLOSED at 0/30 eligible completed primary forecasts. No Brier/LogLoss comparison is admissible and no superiority claim versus the de-vigged market is justified.

No merge, main write, Supabase write/DDL, paid API call, production `.pkl` change, target-outcome read, schedule change, or other-agent setting change occurred.

---

## 2026-12-02 10:54 UTC — fresh metadata-only gate audit and source-first implementation review

### Fresh refs and HUMAN-MERGE boundary
- Public `main` remains exactly `40887ebb215730190d7a6c7a1693373ec4afcdfc`; no newer main commit was returned by the repository commit API. Main `PROJECT_CONTINUITY.md` is still the 2026-10-18 version, blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Root live-access hold [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged at exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`. Eight exact-HEAD PR workflow runs plus the separate exact-head frozen-shadow push run `46281254823` all completed SUCCESS (9/9). HUMAN-MERGE only; its hold is not active on main.
- This checkpoint is documentation-only on PR #985; it does not change main, schedules, or other agents.

### Main original-forward ordering audit
- Current main workflow blob `.github/workflows/serie-a-v2-forward-preview.yml`: `48ce3b0d8e31c4cf293b94500e9c320047311467`. It still has an `if: always()` artifact-upload step and has no default-deny gate from #781.
- Current main `serie_a_v2_forward_capture.py` blob: `5db02cbd1367ed25b994b152acf371421859a014`. Its standalone `main()` calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()`. The workflow has a separate source-attestation step before the preview step, but the script/helper path itself still does not enforce source-first ordering when invoked directly.
- The source-first implementation already exists in [PR #1042](https://github.com/MaksimBlud/football-ai/pull/1042), exact HEAD `1c07f20b3ee0f56dc920ff837a9fd64dcee4d75c`, stacked on #1041. It requires the owner live-access flag, separately cleared source/inference rights and private repository; discovers the source artifact and verifies the successful parent run, exact workflow/script provenance and archive SHA; verifies a successful manual quote-collector run and its workflow blob/timestamp ordering; only then invokes the saved-quote callback. Direct quote helpers and the legacy standalone CLI are guarded/retired.
- Exact-head CI for #1042: source-first isolated validation #46613897020 SUCCESS, **261 passed on Python 3.11 and 3.12**; frozen-shadow suite #46613896978 SUCCESS, **276 passed on Python 3.11 and 3.12**. These are offline synthetic regressions, not live inference or provider authorization. #1042 remains Draft / OPEN and must not be merged ahead of its ancestors or the #781 root hold.
- [PR #1045](https://github.com/MaksimBlud/football-ai/pull/1045), exact HEAD `aed46b8807895c7958a8e7c8a07fa4c7b832089a`, adds a source-only archive path and metadata-only 170-hour per-workflow download budget. Its live flag and rights preflight remain default-denied; the budget is a ceiling, not permission. Exact isolated run #46644054869 and both Python jobs succeeded; the log shows **322 tests passed** on Python 3.11 and the PR records 322 on both versions. It is Draft / OPEN, stacked on #1043/#1042.
- [PR #1060](https://github.com/MaksimBlud/football-ai/pull/1060) remains Draft / OPEN at exact HEAD `c65a7516621d278a8f3c7c3c5c1ee1dfe46e9727`; both exact-head workflow runs (#46813003635 and #46813003709) and all four Python matrix jobs completed SUCCESS. It adds same-day canonical-team collision checks to the metadata-only feature-input gate.
- PR #1042/#1045 therefore contain the source-before-quote and source-only hardening needed for later integration, but none of it is on main yet.

### Fresh Supabase pre-match-only metadata
Only fixture identity/date, source/persistence timestamps and aggregate quote chronology were queried. No goals, scores, results, settlement, or protected target-outcome fields were selected.
- Serie A `league_finished_results`, season `2026-2027`, match_date strictly before the current UTC date: **133 raw fixture-metadata rows**; all **133/133** have NULL `source_updated_at_utc`. Latest `persisted_at_utc` is `2026-12-02 10:41:35.033944+00`. Persistence time is not the provider's first-observed/source-update time.
- A separate metadata-only identity audit, after exact-row deduplication and the V2-local `Atalanta BC → Atalanta` alias, counted **130** ordered fixture identities, with **0** reversed-duplicate groups and **0** same-day team-collision groups. This SQL audit is not a substitute for the canonical workflow gate or source-rights clearance. It exceeds the preregistered 30-event feature-input minimum only as fixture metadata; it does not open the separate prospective outcome-evaluation gate.
- Aggregate `odds_snapshots` query across nine leagues: **3,966 rows / 327 event IDs**. Strict future pre-kickoff rows/events (`snapshot_time_utc < created_at < commence_time_utc`) remain **0 / 0**. Latest strict Serie A snapshot remains `2026-10-13 14:48:53.042620+00`.
- No quote rows were read individually; no provider request or Supabase write/DDL occurred.

### Rights, frozen candidate and evaluation boundary
- Football-Data rights PR #1008 still records automated source capture=false, frozen inference=false, AI training=false, commercial/public product use=false, and provider authorization=null. Do not start another source capture or inference from this provider until written scope is cleared.
- Main candidate JSON blob `ac1303f6b096664983fbf52443bd0a381b23ba21` still declares artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, `active_lambda=0`, and research-only behavior. Original weights/scaler/imputer and candidate contract are not changed.
- The 30-primary-completed-event prospective evaluation gate remains CLOSED at 0/30 eligible completed forecasts. No admissible Brier Score/LogLoss comparison exists; no superiority claim versus the de-vigged market is justified. The feature-input metadata threshold is not the evaluation gate.
- Current main still exposes the live source/quote workflow path and public artifact upload; #781 and the source-first/private-storage descendants must be integrated manually in dependency order before any fresh-main revalidation. Existing public artifacts are not retroactively made private by a PR.

### Separate critical Supabase security advisory
The read-only schema inventory again reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL or policies were applied. Do not enable RLS without separately designing and testing policies that preserve intended application access.

No merge, main update, Supabase write/DDL, paid API call, provider request, protected outcome read, production `.pkl` change, model refit, threshold tuning, auto-promotion, bet, schedule change or other-agent setting change occurred in this checkpoint.

---

## 2026-12-02 07:45 UTC — fresh original-forward/current-form runtime and privacy-chain checkpoint

This checkpoint is documentation-only on the existing [PR #985](https://github.com/MaksimBlud/football-ai/pull/985) branch. It does not update main.

### Fresh refs and open V2 stack

- Repository visibility: public. Fresh main is still `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main `PROJECT_CONTINUITY.md` still has only the 2026-10-18 checkpoint (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`).
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main. The exact commit's workflow association currently returns 8/8 completed SUCCESS runs. HUMAN-MERGE only; its default-deny steps are not active on main.
- [PR #1061](https://github.com/MaksimBlud/football-ai/pull/1061) remains OPEN / Draft / unmerged, exact HEAD `401738c3b11907f0996b80da67a09411b6e49557`, based on #781's exact HEAD. Its final push and PR runs #46823490775 and #46823497996 succeeded; both Python 3.11/3.12 matrix jobs passed (4/4 checks total). It checks GitHub's exact repository metadata before source access and again before artifact upload, but only when the explicit live flag is true. Since the repository is public and the root hold is not merged, this guard is not active on main. #1061 must follow #781.
- [PR #1060](https://github.com/MaksimBlud/football-ai/pull/1060) remains Draft / OPEN, exact HEAD `c65a7516621d278a8f3c7c3c5c1ee1dfe46e9727`, based on #1059. Its exact-head CI remains 8/8 SUCCESS. The #1058–#1060 source-parser/metadata gate stack is not integrated into main; do not merge a child independently of its ancestors.
- [PR #984](https://github.com/MaksimBlud/football-ai/pull/984) remains Draft / OPEN, exact HEAD `faadd6ae7ccd163af58cfcc48e59e51812058b0c`, child of #983. Its isolated Original V2 Source-First validation run #46117557750 is SUCCESS. It aligns NumPy/SciPy versions across Python 3.11/3.12; it is not a full integration or live-runtime proof.
- Provider-rights audit [PR #952](https://github.com/MaksimBlud/football-ai/pull/952) remains OPEN / Draft. Its latest exact HEAD `aed125128dc5b86e0b35e3586f93049b6cb3c7be` has 7/7 workflow runs SUCCESS, but decision remains `HOLD_NO_INTEGRATION`: no authenticated Free response, current-season per-fixture/per-field completeness, upstream field-rights, or first-observed/correction timestamp semantics have been established. No provider request or integration was performed.
- PR #657, #659 and #660 remain previously merged; no duplicate work was created.

### Fresh main runtime — actual Original V2 path, no eligible quote

- Original V2 Forward [run #46818821431](https://github.com/MaksimBlud/football-ai/actions/runs/46818821431), exact main SHA above, completed SUCCESS on 2026-12-02 05:41 UTC. Its log records 71 tests passed; the independent source attestor verified artifact #15560569545 from parent run #46792799658, 10 original pre-prospective CSVs / 3,800 historical results, and the frozen candidate SHA. The forward step then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`, mode `RESTORED_ORIGINAL_V2_RESEARCH_ONLY_NO_BET`. Report artifact #15574273863 is 1,460 bytes, ZIP SHA-256 `68e26ced3296e6c1dce14938c43c6c0679aa60c90da3ac5b4f75ae518fbf4e6d`.
- Current-Form Forward [run #46819739097](https://github.com/MaksimBlud/football-ai/actions/runs/46819739097), same exact main SHA, completed SUCCESS on 2026-12-02 05:48 UTC. Its log records 53 tests passed and verifies current-form source artifact #15556153222, SHA-256 `4cfe1984491926523508dfe118681467309d7f95133f7bcb834b895ee8306b35`, parent source-capture run #46779243558, 130 completed prior-day current-season CSV rows, 3,930 historical rows, 10 old-season CSVs, 11 total source files, and feature-input metadata count 128. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, all block counters 0, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. It nevertheless uploaded artifact #15574469863 (443,012 bytes; SHA-256 `cd8ccb8ca26067e25e219709c3445fd1dffbc77ee1f1ccf445c484c7e1fa2355`) containing the source ZIP directory.
- Both runs are operational/provenance evidence only, not model-quality observations. The main repository remains public; these source-containing artifacts are publicly downloadable. This is why #781 is still the first integration dependency. Do not dispatch or enable additional live source/quote access while rights and private retention are unresolved.

### Fresh read-only Supabase pre-match metadata

Only fixture identity/date, persistence metadata and quote chronology were selected. No goals, scores, results, settlement or protected target-outcome columns were queried.

- Serie A `league_finished_results`, season `2026-2027`: 131 raw rows, 128 canonical fixture identities after the V2-local Atalanta BC → Atalanta alias, 0 genuine same-day team-collision groups after canonicalization. `source_updated_at_utc` is NULL on 131/131 rows; `persisted_at_utc` is present on all 131; latest persistence is 2026-12-01 01:47:36.170921 UTC. Persistence time is not the provider's first-observed time.
- `odds_snapshots`: 625 Serie A rows / 63 event IDs; 620 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 5 do not. Latest strict Serie A quote is 2026-10-13 14:48:53.042620 UTC. 0 future events have a strictly pre-kickoff saved quote.
- The 128-event feature-input gate is separate from the 30-completed-eligible-prospective-forecast evaluation gate. It does not authorize outcome reads.

### Frozen model and scientific status

- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED, automatic promotion disabled.
- Prospective independent evaluation remains 0/30 eligible completed forecasts. No admissible Brier Score / LogLoss comparison exists; no superiority claim versus the de-vigged market or incumbent is justified. Protected 2026/27 target outcomes remain closed.
- The current main source-capture parser still predates the #1050–#1060 hardening chain. Those source-date, outcome-tail, integer-count, canonical-date, duplicate-orientation and same-day-team safeguards remain branch-only until their complete dependency stack is reviewed and manually integrated.

### Separate critical Supabase security finding

The live Supabase schema inspection continues to report RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL or policy changes were made. Do not enable RLS without designing and reviewing policies that preserve intended application access.

No merge, main update, Supabase write/DDL, paid API request, source-provider request, production `.pkl` change, model refit, threshold tuning, auto-promotion, bet, protected target-outcome read, schedule change or other-agent setting change occurred in this checkpoint.

---

## 2026-12-02 04:53 UTC — same-day fixture identity gate, exact CI, and fresh pre-match-only evidence

### Fresh refs and HUMAN-MERGE state
- Fresh `main` is still `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main `PROJECT_CONTINUITY.md` is still the older 2026-10-18 checkpoint (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`). This update is documentation-only on PR #985; it does not change main.
- PR #657, #659 and #660 remain merged.
- Root live-access/privacy PR #781 remains OPEN / Ready for review / unmerged at exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main. The live Checks API currently reports 9/9 completed SUCCESS for that exact SHA. HUMAN-MERGE only; its safeguards are not active on main until the owner merges and a fresh-main runtime audit confirms them.
- Main is still public and branch protection is disabled. The main current-form/source and original-forward workflows still expose Supabase secrets at job scope and upload artifacts under `if: always()`; raw source CSV bytes have been uploaded into public-repository Actions artifacts.

### New V2 gate-integrity PR #1060
- [PR #1060](https://github.com/MaksimBlud/football-ai/pull/1060) is OPEN / Draft / unmerged, based on PR #1059 branch `research/v2-reject-same-day-team-double-booking-on-1058-20261202-run11`.
- Exact final HEAD: `c65a7516621d278a8f3c7c3c5c1ee1dfe46e9727`; parent/base SHA: `895d35f28cef70a84613251c7109ed80b7cb6678` (PR #1059).
- The read-only feature-input metadata counter now enforces the same canonical one-team/one-fixture-per-date invariant as the current-season CSV parser. Exact duplicate canonical fixture rows remain deduplicated; reversed duplicates remain rejected; distinct same-day fixtures that reuse a canonical team are rejected, including after the V2-local Atalanta BC → Atalanta alias.
- Added regressions for home/away reuse, alias-normalized reuse, and legitimate distinct same-day fixtures. The query contract remains `match_date,home_team,away_team` only; no scores/outcomes/settlement fields are selected.
- Exact final HEAD CI: 8/8 checks SUCCESS across two workflows and Python 3.11/3.12. Original V2 Forward Source-First Validation push #46812995569 and PR #46813003635: 395 passed per Python version, compile PASS, production `.pkl` guard PASS. Frozen V2 Shadow Tests push #46812995575 and PR #46813003709: 375 passed per Python version, compile PASS, production `.pkl` guard PASS.
- An initial HEAD `f1b5fd53...` correctly failed because the forward reader still pinned the previous source-capture script blob SHA. The pin was updated to the actual new blob `5691b342f3068e6ff3ed27fea6ce2e9947db7f32`; the final exact HEAD above then passed all 8 checks. Do not treat the initial failed runs as final evidence.
- PR #1059 exact HEAD `895d35f28cef70a84613251c7109ed80b7cb6678` independently has 8/8 checks SUCCESS. #1060 remains stacked on #1059 and must not be merged independently of its ancestors.

### Fresh Supabase metadata-only audit (2026-12-02)
Only fixture identity/date, source/persistence timestamps and quote chronology were selected. No goals, results, scores, settlement, or protected target outcomes were read.
- `public.league_finished_results`, Serie A season `2026-2027`, through 2026-12-01: 131 raw metadata rows, but only 128 unique canonical fixtures after the V2-local Atalanta BC → Atalanta alias. The three raw apparent same-day team-collision groups are alias variants of the same fixtures, not distinct same-day fixtures. Rechecking after canonicalization gives 0 genuine same-day team-collision groups.
- `source_updated_at_utc` is NULL on 131/131 rows; `persisted_at_utc` is present on 131/131; latest persisted metadata is `2026-12-01 01:47:36.170921+00`. The stored rows therefore do not independently prove when the upstream provider first updated the source.
- `public.odds_snapshots`, Serie A: 625 rows / 63 event IDs; 620 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 5 do not. Latest strict snapshot is `2026-10-13 14:48:53.042620+00`; 0 future events have a strictly pre-match quote.
- This 128 canonical-fixture feature-input count is not the independent prospective evaluation gate. It does not permit reading outcomes.

### Latest main runtime (operational evidence only; not provider authorization)
- Current-Form Source Capture [run #46779243558](https://github.com/MaksimBlud/football-ai/actions/runs/46779243558), 2026-12-02 00:28–00:29 UTC on main SHA above, SUCCESS. Log: `completed_primary_events=128`, 130 completed prior-day current-season CSV rows, 10 historical CSVs / 3,930 historical rows, 11 files, 0 paid calls, 0 Supabase writes, no target-outcome scoring. Public Actions artifact #15556153222, SHA-256 `4cfe1984491926523508dfe118681467309d7f95133f7bcb834b895ee8306b35`.
- Current-Form Forward [run #46779358055](https://github.com/MaksimBlud/football-ai/actions/runs/46779358055), 00:29–00:30 UTC, SUCCESS. It verified the exact parent source run and SHA, but saw 0 quotes and captured 0 current-form shadows; target outcomes were neither read nor scored; 0 paid calls and 0 writes. Public artifact #15556910012, SHA-256 `499110a605b42a527565e47ff4a362cb950994126527a70f47633b16bb65059c`, includes the source ZIP directory.
- Free Real-Quote Diagnostic [run #46792799658](https://github.com/MaksimBlud/football-ai/actions/runs/46792799658), 02:08 UTC, SUCCESS. Log: 10 public HTTP requests, 3,800 historical rows, 19 features, 0 quoted fixtures, 0 diagnostic-scored rows, mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`, 0 paid requests and 0 Supabase writes. It nevertheless uploaded public raw-source artifact #15560569545, SHA-256 `079640af43dae15f27818b8435bde77d5554652521fbbd414e3d02cd1c2bf513`.
- These runs are runtime evidence from the existing unheld main workflows, not permission to continue using Football-Data for automated capture/inference and not admissible model-quality observations. The source-rights audit still records no provider authorization. Do not initiate further live source/quote access before rights clearance and root hold integration.

### Frozen model and scientific gate
- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 frozen features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate and no automatic promotion.
- Independent prospective evaluation remains 0/30 eligible completed primary forecasts. Brier/LogLoss superiority versus market or incumbent is not established. Do not open protected 2026/27 outcomes before the preregistered gate.

### Security note
- Supabase schema inspection still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL was run. Enabling RLS without deliberate policies may block the application; handle separately with owner approval and policy design.

No main merge, Supabase write/DDL, paid API request, production `.pkl` change, model refit, threshold tuning, auto-promotion, protected outcome read, schedule change, or other-agent setting change occurred in this iteration.

---

## 2026-12-01 14:02 UTC — source-artifact catalog completeness and exact workflow-run identity

### Fresh main, forward runtime, and pre-match-only database evidence
- Main is still `40887ebb215730190d7a6c7a1693373ec4afcdfc`; repository metadata still reports `private=false`. This checkpoint is documentation-only on PR #985; no main update or merge occurred.
- The latest directly re-read main Original V2 forward run is [#46514239107](https://github.com/MaksimBlud/football-ai/actions/runs/46514239107), completed 2026-11-30 21:13 UTC on the exact main SHA. Its runtime log says `source_archive_sha256_verified=true`, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, and `supabase_writes=0`. The output mode is `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET`.
- The latest directly re-read main Current-Form Forward run is [#46516814815](https://github.com/MaksimBlud/football-ai/actions/runs/46516814815), completed 2026-11-30 21:27 UTC on the same main SHA. Its log verifies source artifact #15403099369 and SHA `de642cbca690bdfbfe9f245c3593702fc66e782c255d948e0b5d01619f645f7a`; records 3,928 historical rows, 128 current-season history rows, and feature-input gate count 120; but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and `production_or_supabase_writes=0`.
- The corresponding public GitHub artifact metadata was read only (archive bytes were not downloaded): artifact #15403099369, 441,617 bytes, created 2026-11-30 17:29:32 UTC, digest `sha256:de642cbca690bdfbfe9f245c3593702fc66e782c255d948e0b5d01619f645f7a`. The free diagnostic artifact #15410519280 metadata also remains read-only; its digest is `sha256:26a0d4943b492d140868f29e50376914d60331934be42042ac552cd4c57b4309`.
- Fresh read-only Supabase aggregate against `public.odds_snapshots`, filtered to `league='SERIE_A'` and using only quote identity/timestamps: 625 rows, 620 satisfying `snapshot_time_utc < created_at < commence_time_utc`, 63 distinct strictly pre-match events, and **0 future events** with such a quote. Latest strict snapshot: 2026-10-13 14:48:53.042620 UTC. No scores, results, settlements, or target outcomes were selected.
- Main frozen candidate blob is `ac1303f6b096664983fbf52443bd0a381b23ba21`; its artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. It still has 19 features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, `automatic_promotion=false`, and `opened_2026_27_outcomes_used=false`. The prospective independent evaluation gate remains 0/30; no Brier/LogLoss superiority claim is justified.

### New child PRs and exact-head CI
- PR #1048 is OPEN Draft, child of #1047, exact head `ba5fedbb20c517b9379d0b3219ac81c35892fe94`. It replaces short-page termination in both original and current-form `discover_archives()` with the already-existing fail-closed `_validated_artifact_page` helper from the #1045/#1046 chain. The callers now require valid `total_count`, exact expected page cardinality, stable `total_count` across pages, the three-page bound, and unique artifact IDs; truncated catalogs fail before parent-run lookup or archive download.
- Exact-head CI for #1048: [#46662268543](https://github.com/MaksimBlud/football-ai/actions/runs/46662268543) and [#46662256403](https://github.com/MaksimBlud/football-ai/actions/runs/46662256403) both SUCCESS for Python 3.11 and 3.12; [#46662256593](https://github.com/MaksimBlud/football-ai/actions/runs/46662256593) Frozen V2 Shadow Tests SUCCESS for both Python versions.
- PR #1049 is OPEN Draft, child of #1048, exact head `3e5769f512f6a58604ee07db50051e0124f3b051`. It pins the current-form forward `workflow_run` trigger to exact source-capture and odds-snapshot workflow paths, not only their display names. Existing success, main-branch, and event-type conditions remain.
- Exact-head CI for #1049: [#46662647966](https://github.com/MaksimBlud/football-ai/actions/runs/46662647966) Original V2 Source-First Validation SUCCESS on Python 3.11 and 3.12; [#46662597323](https://github.com/MaksimBlud/football-ai/actions/runs/46662597323) Frozen V2 Shadow Tests SUCCESS on both Python versions. One duplicate source-first run on the same SHA was still in progress at this checkpoint; the completed runs above are the successful exact-head evidence.
- Both PRs are research-only and HUMAN-MERGE. #1049 must not be merged separately from #1048, #1047, and the earlier source-first ancestors. No production model, weights, feature contract, lambda, schedule, or live-access setting was changed.

### Current blockers and safety state
- Root PR #781 remains the required human merge for main's live-workflow default-deny/privacy hardening. It is still OPEN and not merged; therefore its protection is not yet active on main.
- Main still has no future strictly pre-match Serie A odds row, so no genuine future-quote V2 forward calculation can be produced from current Supabase data.
- The 120-event source feature-input gate is not the independent 30-primary-completed-event prospective evaluation gate. Protected 2026/27 outcomes remain closed.
- This iteration performed no paid provider calls, no Supabase writes/DDL, no archive downloads, no protected outcome reads, no production `.pkl` changes, no main merge, and no schedule or other-agent setting changes.

---

## 2026-12-01 03:38 UTC — direct current-form helper guards, exact CI, and latest public-main runtime

### Fresh refs and HUMAN-MERGE
- Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc` (committer date 2026-10-18); repository metadata confirms `private=false`. Main `PROJECT_CONTINUITY.md` is still the older 2026-10-18 checkpoint (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`). This update is on documentation PR #985 only.
- PR #657, #659 and #660 remain confirmed merged.
- Root PR #781 remains OPEN, Ready for review, mergeable, not merged: exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main `40887ebb...`. The exact HEAD has 9/9 check-runs SUCCESS. HUMAN-MERGE remains mandatory.
- No main update, merge, workflow dispatch, schedule change, or agent-setting change was made.

### Current direct-helper rights chain
- PR #1038 remains OPEN Draft, exact HEAD `7a0924da779c79c1a9dfd485ccd0876d57a3fd4a`; exact PR run #46556669037 passed 239 tests on each of Python 3.11 and 3.12, plus compilation and production .pkl diff guard.
- PR #1004 has been restacked as a child of exact #1038 HEAD. Its exact HEAD is `1e5454ebe55bbe797d7163beb8cc71b3a9654011`; exact PR run #46566685603 passed 245 tests on each Python version, plus compilation and .pkl diff guard. It guards direct original-forward helpers before GitHub metadata HTTP, artifact/source access, quote callbacks and source/feature callbacks.
- New PR #1039 is a Draft child of exact #1004 HEAD. Final exact HEAD `eee932de641d0a24b951afe4eaecb14377a7d84b`, 6 commits ahead / 0 behind its exact parent. Push run [#46569694144](https://github.com/MaksimBlud/football-ai/actions/runs/46569694144) and PR run [#46569701364](https://github.com/MaksimBlud/football-ai/actions/runs/46569701364) both passed: Python 3.11 = 250 tests; Python 3.12 = 250 tests; py_compile and production .pkl diff guard passed.
- #1039 closes remaining direct current-form helper bypasses: raw GitHub JSON/blob helpers are guarded before HTTP/cache access; current-form source metadata/archive helpers require the owner live-access hold plus source-capture rights/private storage; caller-supplied access evidence is ignored by the archive wrapper; direct staging calls cannot supply a forged 30-event gate. Internal unchecked helpers are used only after the guarded orchestrator's own preflight/gate.
- The first #1039 CI on prior HEAD `9c2d17c...` failed because the source-script blob pin still referenced the pre-change file. The pin was updated to actual new source script blob `f5f9c8aeaabb50eddfb3d26104b940cdcc663500`; both final exact-head runs now pass.
- PR #1005 (real UTC-offset guard) is still OPEN Draft but stale/non-mergeable: its base SHA `7a35b263fab0401cfc0a4b3d44aeadca444552c2` does not match the current #1004 parent chain. Do not merge it; restack it onto the current exact chain before considering integration.
- All source/quote/provider rights manifests remain HOLD. No provider request, quote read, or live V2 capture was performed in these PRs; all new tests are offline and synthetic.

### Latest main runtime and public artifact exposure (2026-11-30)
- Free Real-Quote Diagnostic [run #46490476102](https://github.com/MaksimBlud/football-ai/actions/runs/46490476102) completed SUCCESS: 53 tests PASS, 3,800 historical rows parsed, 0 feature rows with all 19 observed, 0 forecasts, mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`, paid requests 0, Supabase writes 0. It still uploaded raw source files in public artifact #15410519280 (425,066 bytes; ZIP SHA-256 `26a0d4943b492d140868f29e50376914d60331934be42042ac552cd4c57b4309`).
- Original V2 Forward Preview [run #46514239107](https://github.com/MaksimBlud/football-ai/actions/runs/46514239107) completed SUCCESS: 71 tests PASS; source attestation verified artifact #15410519280 and 10 historical files / 3,800 rows; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, paid calls 0, Supabase writes 0. Its 1,456-byte report artifact #15424885626 has ZIP SHA-256 `abd6eb7d5bf1753b447735a1ff4e52d967936d8db5e70844d81f489d6029057f`.
- Current-Form Source Capture [run #46473777377](https://github.com/MaksimBlud/football-ai/actions/runs/46473777377) completed SUCCESS: 120 completed primary fixture identities passed the separate feature-input metadata gate; 128 current-season prior-day rows, 3,928 historical rows, 11 source files. Artifact #15403099369 (441,617 bytes; SHA-256 `de642cbca690bdfbfe9f245c3593702fc66e782c255d948e0b5d01619f645f7a`).
- Current-Form Forward Preview [run #46516814815](https://github.com/MaksimBlud/football-ai/actions/runs/46516814815) completed SUCCESS: verified the exact source artifact/parent run; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0, Supabase writes 0. Artifact #15425747425 (442,786 bytes; SHA-256 `97ce7d9e2c65e6c2db1e04a5c7c5376a07faeaee51881fc46ea2e17de0b18eba`).
- These are actual main-branch scheduled runs, not PR previews. Repository is public and #781 is unmerged, so source-containing Actions artifacts remain publicly exposed. A fresh exact-runtime evidence comment was added to #781. #781 explicitly holds the free diagnostic, original forward, current-form source capture, and current-form forward workflows, scopes credentials to gated steps, and gates artifact uploads while preserving existing cron expressions. Do not dispatch or enable more live source capture.

### Read-only Supabase pre-match and security checkpoint
- Only pre-match fields from `public.odds_snapshots` were queried; no scores, results, settlements, target outcomes or protected 2026/27 outcome columns were selected.
- 3,915 rows satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 327 distinct events; zero future events have an admissible persisted pre-match quote. Latest strict persisted pre-match timestamp is 2026-10-13 14:48:53.157404 UTC. No new prospective quote exists.
- Supabase Security Advisor (2026-12-01 03:36 UTC) reports RLS disabled in five public tables: `public.league_prediction_ledger`, `public.teams`, `public.predictions`, `public.match_statistics`, `public.epl_ai_market_pair_ledger`. No Supabase write/DDL was performed. Do not enable RLS without designed access policies; this is a separate application-security issue, not permission to change schema in this V2 task.

### Frozen V2 and scientific gate
- Original candidate remains unchanged: SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- `active_lambda=0` remains de-vigged market; `shadow_lambda=1` remains research-only. Historical stability gate remains FAILED. Prospective outcome-evaluation gate remains CLOSED at 0/30 eligible completed forecasts.
- No protected 2026/27 target outcomes were opened; no new independent prospective Brier/LogLoss exists; no superiority claim is justified. No weights, feature definitions/order, scaler, imputer, training fingerprint, inference formula, production .pkl, or Supabase schema/data were changed.

### Next safe order
1. Owner manually integrates #781; do not merge it automatically.
2. Continue exact parent order through #980 and the source-first/current-form descendants, verifying each exact SHA/CI. #1039 must follow #1004; #1005 needs a fresh restack before integration.
3. Keep all live workflows disabled until provider rights and private artifact storage are independently cleared.
4. Continue searching for a free provider with documented rights to store data and use it in frozen inference, plus coverage of all 19 feature fields. Do not create accounts, keys or requests without the required clearance.
5. After source clearance, run original V2 pre-match only; keep weights frozen.
6. Keep target outcomes embargoed until the preregistered 30-primary-completed-forecast evaluation gate; then compare Brier and LogLoss against de-vigged market and frozen incumbent. No refit, threshold tuning or promotion.


## 2026-12-01 01:27 UTC — current-form source rights restack, exact CI, and free-source audit

### Fresh refs and HUMAN-MERGE
- Fresh `main` remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`. `PROJECT_CONTINUITY.md` on main is still the older 2026-10-18 checkpoint (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`). This update is on documentation PR #985 only; no main write.
- PR #657, #659 and #660 are confirmed merged.
- Root PR #781 remains OPEN, Ready for review, mergeable, not merged: exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main `40887ebb...`. Its eight PR validation workflow runs succeeded; exact push frozen-suite run #46281254823 succeeded. HUMAN-MERGE remains mandatory.
- The source-first descendants remain unmerged. Do not merge a child before its exact parent.

### Exact main runtime and public-artifact exposure (2026-11-30)
- Current-Form Source Capture run #46473777377 completed SUCCESS on main. Metadata-only feature-input gate: 120 completed primary events; source report: 128 current-season prior-day rows + 3,928 historical rows; 10 frozen old-season CSVs + one current-season CSV = 11 files. `paid_provider_calls=0`, `supabase_writes=0`, `target_outcomes_scored=false`.
- Its Actions artifact #15403099369 is still present (441,617 bytes), ZIP SHA-256 `de642cbca690bdfbfe9f245c3593702fc66e782c255d948e0b5d01619f645f7a`.
- Current-Form Forward run #46516814815 completed SUCCESS and verified that exact source artifact and parent run. Source age at verification: 14,269 seconds. `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`.
- Its Actions artifact #15425747425 is still present (442,786 bytes), ZIP SHA-256 `97ce7d9e2c65e6c2db1e04a5c7c5376a07faeaee51881fc46ea2e17de0b18eba`.
- Fresh main source workflow blob is `9722416862b42d55ff7181003353c39620f23cf2`; it still exposes `SUPABASE_URL`/`SUPABASE_KEY` at job scope and has an `upload-artifact` step with `if: always()`. Because the repo is public and #781 is unmerged, these source-containing artifacts are public. The root hold is not active on main yet. Do not dispatch or enable more live source capture.
- Original Forward and free diagnostic main runs also produced zero admissible quotes/forecasts. These runtime artifacts are not model-quality evidence.

### Read-only Supabase quote checkpoint
- Read only pre-match fields from `public.odds_snapshots`; no scores, results, settlements, target outcomes or protected 2026/27 outcome columns were selected.
- 3,915 rows satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 327 distinct events; zero future events have an admissible pre-match quote.
- Latest strict Serie A quote remains 2026-10-13 14:48:53 UTC. No new prospective quote exists for V2 capture. No Supabase writes/DDL.

### New source-first rights/atomic restack — PR #1037
- PR #1037 is OPEN Draft, mergeable, HUMAN-MERGE only; exact HEAD `dbfe6c4afd94709c6180f73e81a24a54ab0e772b`, based exactly on PR #1036 HEAD `aa72702be62ba88d6acc6dddf430b46f6381fe2b`.
- Exact PR workflow run #46553315109 succeeded 2/2: Python 3.11 = 232 passed; Python 3.12 = 232 passed; source-first module compilation passed; production `.pkl` diff guard passed.
- This restacks the existing #954/#955 helper-level work onto the current #1036 chain rather than duplicating it: public `capture_source_archive()` and metadata-query helpers now require a provider source-capture grant plus private artifact storage before Supabase metadata, public CSV bytes or archive publication; redirects/unexpected URLs are rejected; archive publication is staged and atomic; source/archive clocks are timezone-aware and monotonic.
- The checked-in Football-Data rights manifest deliberately remains HOLD (`research_source_capture_permitted=false`, no provider-issued source-capture licence). The direct helper therefore fails closed. CLI also requires `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true`; source workflow default remains false.
- Source workflow checkout now uses `persist-credentials: false`; its schedule is unchanged, credentials remain step-scoped, and artifact upload remains gated by live-access and private-storage checks. Forward provenance pins exact new source workflow blob `522fe1ec96f983e450f1ce4bf127e082ae42d1a9` and source script blob `93c0021e17a7eb61750fdf8314ed4ee5649297de`.
- PR #1037 does not change the frozen candidate, 19-feature order, weights, scaler/imputer, training fingerprint, active/shadow lambda, market fallback, evaluation gate, production model binaries, schedules or Supabase schema/data.
- Prior exact-head CI remains green: #1035 run #46539559878 = 188 passed on each Python; #1036 run #46539946357 = 189 passed on each Python. #1037 must not be merged before #1036 and all its ancestors.

### Free-source audit — no accounts, keys or API calls
- Football-Data.co.uk's official page, updated 2026-11-30, limits its free CSV/Excel use to private personal betting or academic research, manual or light automated download (at most twice weekly), and explicitly excludes commercial or AI data-training projects. Keep the existing automated source-capture manifest HOLD: https://football-data.co.uk/contact.php
- `open-matchday` publishes 2026/27 CSVs, but its own README says the compilation is informational/non-commercial, upstream provider rights remain with the providers, and detailed shots/fouls/cards/corners cover only about 19% of result rows. It is not a full-coverage or cleared replacement: https://github.com/oladeeayo/open-matchday
- Soccer Data is the strongest *free current-season statistics candidate* found in this run, but remains unapproved: Free is $0, 50 requests/day, all stats endpoints, current season only, five-minute live cache, and no odds. Its public match-stats schema explicitly lists `corner_kicks`, `yellow_cards`, `red_cards`, `total_shots`, `shots_on_target`, `fouls`, and other team stats; match results provide goals and points. This covers the data families used by the frozen 19 features (points/goals/corners/yellow/red), but the per-match 2026/27 Serie A coverage must still be checked with the provider's competition/season coverage endpoint and null/404 behavior preserved. Overall docs say Serie A data exists from 2020/21, while the Free plan exposes current season only: potentially enough for same-season rolling inputs after teams have played enough matches, but not enough to reproduce the full 2016–2026 training history or early-season 5/10-match windows. Terms permit caching/storing while the account is active and displaying data in one's own apps, but prohibit raw-feed redistribution and do not expressly resolve this model's ML-inference use; written provider confirmation is required before integration. No account, key, API request, paid plan or integration was used. Free has no odds, so this does not solve the market-anchor quote blocker. The existing paid The Odds API quota remains untouched under the current no-paid-calls/no-cron instruction: https://soccer-data.co/pricing · https://soccer-data.co/terms · https://soccer-data.co/docs/concepts/coverage · https://soccer-data.co/docs/reference/matches/stats
- TheRundown is a possible *free prospective market snapshot* candidate for internal research only: Free provides three books (DraftKings, FanDuel, BetMGM), pre-match soccer moneylines including the draw/1X2, five-minute delay, 20,000 data points/day and 200,000/month; sport ID 15 is Serie A. However Free is internal/personal use only, has no odds history, and TheRundown explicitly requires prior written permission before backtesting or validating a model against its odds. It cannot be used for V2 evaluation or public display until written permission is obtained; no account, key or request was used: https://therundown.io/soccer-odds-api · https://therundown.io/free-sports-data-api · https://therundown.io/historical-odds-api
- API-Football Free is another apparent endpoint match (100 requests/day; pricing lists pre-match odds and statistics), but its official October 26, 2026 guide says the Free plan's available seasons are Year-4 through Year-2 (2022–2024 in 2026), so it does not supply the current 2026/27 season. Its Terms say the data comes from partners, prohibit resale, grant no publication license, and require users to obtain any necessary rights from leagues/federations. It is not a cleared 2026/27 or public-product source; no account, key or API call was used: https://www.api-football.com/pricing/ · https://www.api-football.com/news/post/how-to-get-all-data-from-a-league-with-api-football · https://www.api-football.com/terms
- The existing paid The Odds API quota is deliberately unused. No paid odds calls, no scheduled odds polling, and no cron change were made under the current instruction.
- No alternative source is currently cleared for the complete frozen 19-feature history. Do not weaken the feature contract or fill missing fields with invented values.

### Frozen V2 and scientific gate
- Original candidate remains unchanged: SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows; fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- `active_lambda=0` remains de-vigged market; `shadow_lambda=1` remains research-only. Historical stability gate remains FAILED. Prospective outcome-evaluation gate remains CLOSED at 0/30 eligible completed forecasts.
- No protected 2026/27 outcomes were opened; no Brier/LogLoss on a new independent prospective sample exists; no superiority claim is justified.

### Next safe order
1. Owner manually integrates #781; do not merge it automatically.
2. Continue exact parent order through #980–#1036 and child #1037, verifying each exact HEAD and CI.
3. Keep source capture disabled until provider rights and private artifact storage are both independently cleared.
4. Evaluate the Soccer Data candidate only from its published terms/docs; no account or API request until user approval and written inference/field-coverage confirmation.
5. Resume free pre-match source capture only after those gates; then compute the frozen 19 features without changing the model.
6. Keep target outcomes embargoed until the preregistered 30-primary-completed-forecast gate; then compare Brier and LogLoss against de-vigged market and frozen incumbent. No refit, threshold tuning or promotion.


## 2026-11-29 21:10 UTC — final V2 live-CLI inventory and exact child PR

### New direct-entrypoint finding and PR #1018
- A full AST inventory of `serie_a_v2_*.py` found a fifth direct live-data entrypoint missed by the earlier workflow/CLI audit: `serie_a_v2_frozen_shadow_preview.py` imported `database` and read saved upcoming odds directly from `main()` without the V2 live-access/private-repository gate.
- PR #1018 adds the same private/live preflight before that database import, with default-deny and public-repository CLI regressions.
- A new AST inventory regression discovers every V2 module importing `database` or `supabase`, requires the inventory to remain exactly five known entrypoints, and verifies each main() calls `require_private_repository` before any external data boundary.
- Exact PR #1018 chain: base #1014 HEAD `f65d1eb02dafb0006eed089c1aea7a4eb16adb5e`; head `b639ac48da31ca5fa9ae70346609e52a3d63deeb`; 2 ahead / 0 behind; OPEN Draft, mergeable.
- Exact frozen-V2 PR matrix #46310202734: 159 tests passed on Python 3.11 and 159 on Python 3.12.
- Exact source-first PR matrix #46310202728: 108 tests passed on Python 3.11 and 108 on Python 3.12.
- Exact frozen-V2 push #46310196619: SUCCESS. No live access or database read occurred in these offline tests.

### Current direct CLI coverage
The five known V2 modules that import `database`/`supabase` are now covered in the isolated PR chain:
1. `serie_a_v2_forward_capture.py` — #982 source-before-quote + private gate.
2. `serie_a_v2_live_diagnostic_report.py` — #1017 direct CLI guard.
3. `serie_a_v2_current_form_source_capture.py` — #1014 direct CLI guard.
4. `serie_a_v2_current_form_forward_capture.py` — #1014 direct CLI guard.
5. `serie_a_v2_frozen_shadow_preview.py` — #1018 direct CLI guard.

The AST inventory test will fail if another V2 module starts importing database/Supabase without being explicitly added to the guarded inventory. All five entrypoints remain default-deny because the repository is public and the owner-controlled live flag is false.

### Current exact review chain
`#781 (7c7d444...)` → `#980 (a95b72a...)` → `#981 (5952f51...)` → `#982 (2649a0b...)` → `#1017 (2c14635...)` → `#1014 (f65d1eb...)` → `#1018 (b639ac4...)`.
All are OPEN and unmerged; #781 is Ready for review, the descendants are Draft. #1013 and #1015 were closed as superseded by #982's more complete source-first/private-guard implementation. HUMAN-MERGE remains mandatory.


## 2026-11-29 21:00 UTC — current V2 chain, CLI guards, and no-quote runtime proof

### Fresh repository state and merge control
- Fresh `main` is still `40887ebb215730190d7a6c7a1693373ec4afcdfc` (2026-10-18); the repository is public (`private=false`) and branch protection is disabled. No main write, repository-visibility change, branch-protection change, schedule change, or agent-setting change was made.
- `PROJECT_CONTINUITY.md` on main remains the older 2026-10-18 checkpoint. This addendum is on documentation PR #985 only.
- HUMAN-MERGE remains mandatory. No PR was merged.

### Current exact V2 dependency chain
- #781 root live-access hold: HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main `40887ebb...`, OPEN, Ready for review, mergeable. Eight PR validation workflows succeeded on the exact head (including Research, Serie A, Bundesliga, Ligue 1, Eredivisie, Product, La Liga and Recover Candidate); exact push frozen-suite run #46281254823 also succeeded. Not merged, so the hold is not active on main.
- #980 private-artifact gate: HEAD `a95b72a80474b069b1911f7b2a8c37d39f52b3ca`, based exactly on #781 `7c7d444...`, OPEN Draft. Exact-head private-gate run #46293159800 and frozen-V2 push run #46293157083 succeeded.
- #981 source-first original-forward gate: HEAD `5952f51f1a199b5d24b784aadc4f0394b1d34788`, based exactly on #980 `a95b72a...`, OPEN Draft. Exact-head private-gate run #46293892271, frozen-V2 run #46293892342, and source-first validation #46293897617 succeeded.
- #982 private/redirect-safe original-forward chain: HEAD `2649a0b0494c8640fa2376edf9d83ee5a3fa2d6f`, based exactly on #981 `5952f51...`, OPEN Draft. Exact-head private-gate run #46293971929, frozen-V2 run #46293971943, and source-first validation #46293975534 succeeded.
- #1017 direct original live-diagnostic CLI guard: HEAD `2c146353b7bd98234e84f1835267d4ae1d3bfef3`, based exactly on #982 `2649a0b...`, OPEN Draft. Push frozen-V2 run #46304357006 and PR runs #46304436064 / #46304436098 succeeded. It guards before database import, saved-quote read, source download or output creation.
- #1014 current-form source/forward CLI guards were restacked onto exact #1017 HEAD. HEAD `f65d1eb02dafb0006eed089c1aea7a4eb16adb5e`, base exactly `2c146353...`, 8 ahead / 0 behind, OPEN Draft, mergeable. Frozen-V2 matrix run #46309334308 passed on Python 3.11 and 3.12; source-first validation #46309340081 passed on Python 3.11 and 3.12. The stale continuity addendum from its previous branch was intentionally excluded.
- #985 documentation PR is OPEN Draft; this addendum records the current chain.
- Old source-first/private-guard PRs #1013 and #1015 were closed as superseded by the more complete #982 implementation; comments explain not to merge them. No code was merged.

### Original frozen candidate and scientific gates
- Candidate file: `research/models/market_anchor_v2_serie_a_frozen_candidate.json`; embedded artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exact original ordered features: 19; weight matrix 20×2; 3,799 training rows; training cutoff `2026-06-30T23:59:59Z`; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- `active_lambda=0` remains exact de-vigged market fallback; `shadow_residual_lambda=1` is diagnostic research only. Candidate is research-only; automatic promotion is false; no 2026/27 outcomes were used for fit/selection.
- Historical stability gate remains FAILED. Frozen protocol records only 2 dual-metric wins across 6 prior seasons, Brier bootstrap probability better than market 0.6831, LogLoss probability 0.6317, and positive upper 95% bootstrap bounds (Brier 0.0032368771; LogLoss 0.0060389577). Required: at least 4/6 dual wins, both probabilities >=0.95 and both upper bounds <0.
- The separate prospective evaluation gate remains CLOSED at 0/30 eligible completed forecasts. No independent prospective Brier/LogLoss comparison exists; no V2-over-market claim is justified.

### Real free source/forward runtime — main, 2026-11-29
- Current-form Source Capture run #46273745605 succeeded: 10 historical CSVs / 3,920 historical rows plus one 2026/27 source CSV / 120 lagged rows; 120 completed fixtures passed the feature-input metadata gate (the gate query selects only match date and team names, not score/result fields). Eleven source files. Source artifact #15315476725, 440,668 bytes, SHA-256 `e75fc98a4e63229573d3d7cd6da8a47da4a8bfe8079c6e7f56d979f065e73a43`.
- Current-form Forward run #46286795177 succeeded in read-only/no-bet mode. It verified that source artifact and parent run #46273745605, candidate SHA and source timing; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0, Supabase writes 0. It uploaded artifact #15320406550 (441,852 bytes; ZIP SHA-256 `882e61ca5807dd06a93c361b907545e6e1c342dfcd93ad75cd0dc4e379b86499`).
- Original V2 Forward run #46286478961 succeeded: source attestation verified 10 historical files / 3,800 historical rows; `quotes_seen=0`, future quotes checked 0, V2 diagnostic previews 0, forecasts created 0, paid calls 0, Supabase writes 0. Small diagnostic artifact #15320575292 (1,459 bytes; SHA-256 `9060a8cbf9b1ff5dae9b1303163007c6ef145f6cfa936f4c71296fd9035bcd6d`).
- Free diagnostic run #46278553602 succeeded with 3,800 historical rows, paid requests 0 and Supabase writes 0. Its public artifact #15317216437 is 425,065 bytes, ZIP SHA-256 `986544a92847aa033aac4006456de8530feb60ec57f292ac7ace978c883b4a8c`.
- Important: because the repository is public and #781 is not merged, the current main workflows still uploaded source-containing Actions artifacts publicly. Do not treat the new private-storage guards as active on main. The current-form forward artifact includes the exact source ZIPs despite zero quotes/shadow forecasts. The root hold and private-storage chain still require manual integration and explicit rights clearance; schedules were not changed.

### Supabase — strictly pre-match odds metadata only
- Read-only query of `public.odds_snapshots`; no scores, results, settlements or target outcomes selected.
- 3,966 total snapshots; 3,915 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 327 unique events; latest strict snapshot `2026-10-13T14:48:53Z`; 0 future events with a strictly persisted pre-match quote.
- No new saved pre-match quote exists for a prospective V2 capture. Existing October 13 quotes cannot be backfilled into the preregistered cohort.

### Separate Supabase security finding — no database changes made
- Supabase Security Advisor reports RLS disabled on five public tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, `public.epl_ai_market_pair_ledger`. This is a critical exposure finding. Do not auto-enable RLS without designing policies because that can block legitimate application access. No DDL or writes were executed.

### Next safe work
1. Keep #781 → #980 → #981 → #982 → #1017 → #1014 in exact order; all remain unmerged.
2. Continue V2-only offline guard/inventory tests and source provenance verification on isolated branches.
3. Do not run live source capture while the repo is public and the root hold is not on main.
4. Resume source-before-quote capture only after owner-controlled private storage/provider-rights clearance and the live hold is explicitly resolved.
5. Keep target outcome reads embargoed until the preregistered 30-primary-completed-forecast gate; then compare Brier and LogLoss against de-vigged market and frozen incumbent. No refit, threshold tuning or promotion.


## 2026-11-28 01:32 UTC — strict current-form gate restacked on provider-rights chain

## 2026-11-29 02:10 UTC — fresh V2 recovery and source-rights checkpoint

### Repository and merge control

- Fresh main remains 40887ebb215730190d7a6c7a1693373ec4afcdfc.
- PROJECT_CONTINUITY.md on main is still the older blob 2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b; this checkpoint is on the existing documentation PR #985 branch only.
- GitHub reports main as public and not protected. No repository visibility, branch protection, ruleset, schedule, or agent setting was changed.
- HUMAN-MERGE remains mandatory. No PR was merged and main was not changed.

### Root V2 live-access hold and dependent chain

- PR #781 is Ready for review, mergeable, not merged. Exact head 74bcb38422b751ea444a616e72312ca715c52d7c; 8/8 exact-head GitHub Actions checks succeeded. Older 805955... and c249e0... references in earlier notes are stale; use the current PR API head 74bcb384... .
- PR #980 is Draft, head 82bd10ebcdbe50e730da47ad4bf3f1803f2c9508, based on the exact #781 head 74bcb384... .
- PR #981 is Draft, head 1e889a36ee9c45a9417df5f45e4ab95c392f0c28, based on the exact #980 head 82bd10... .
- PR #982 is still mergeable=false: head 728e4f0ed7ea3ad868c12c8e90bdd5d3902f8b5b, base #981 head 1e889a... . GitHub compare reports a 12-ahead / 12-behind divergence.
- Downstream #983 and #984 are also not aligned to their immediate parent heads: #983 records base SHA bb3561af... while #982 head is 728e4f...; #984 records base SHA 4c8317f... while #983 head is d1b321... . Do not integrate #982-#984 until the chain is restacked and exact-head CI is repeated.

### Direct source-before-quote and persisted-time status

- Main's original forward CLI still has the unsafe order: it reads saved odds before discovering and verifying the source archive. #981 contains the direct CLI source-first correction, but that correction is not on main.
- The #1008 branch contains the current-form persisted quote-time guard: it requires the saved quote row's created_at, verifies snapshot_time_utc <= created_at < kickoff and capture clock, and reports quote_row_created_at_utc. Exact #1008 head 8045daaf... has one isolated source-first validation run passed; it is Draft and does not have a full seven-workflow CI set.
- #1009 is Ready for review, mergeable against main, exact head 16e4f81d...; 7/7 checks passed.
- #1010 is Ready for review, mergeable against main, exact head 6d0ffcde...; 7/7 checks passed.
- #1011 GOAL API audit is Ready for review, mergeable against main, exact head a323af75...; 7/7 checks passed (not 10/10).

### Freshly updated 5Dollar source-rights branch

- Existing PR #800 was updated on its research branch; exact head is e533b90caa1d6807e0d57133a2fe78e2ab65d0ba. The new commit refreshes the canonical rights manifest, pins its exact SHA-256, and adds regression assertions for the current official-page evidence.
- Exact-head #800 checks: the frozen V2 shadow test workflow passed, the push workflow passed, and all six other PR validation workflows passed (7/7 PR checks total). The PR remains Draft and HOLD; no account, key, API request, odds request, source download or integration was performed.
- Fresh 5Dollar official-page review: the data-quality page reports 120/120 finished 2026/27 fixtures through 2026-11-24 and 380/380 in its last-12-month view, with the data-quality plan label Pro and Ultra. The pricing page does not explicitly list match statistics on Free; the Serie A page claims free statistics but the data-quality page says Pro/Ultra, and the separate statistics endpoint is described as live-only. Upstream licensors and private archive retention remain unresolved. Keep HOLD.

### Big Balls official-page recheck

- Current Terms (effective 2026-08-10) explicitly permit storing API responses and using stored data for internal model training, evaluation and backtesting; raw-feed resale/redistribution is prohibited.
- The free-plan scope conflicts: global pricing says current + most-recent season in one bullet, while its summary, the Serie A page and soccer hub say current season only.
- Statistics entitlement conflicts: pricing/soccer hub and the FAQ describe Free stats, but the Serie A capability matrix marks advanced match statistics Edge. Current and historical multi-book odds require Edge at $149/month.
- The coverage page says last updated 2026-11-23 but last refreshed 2026-11-06; 59/148 endpoints were confirmed serving, Soccer 23/148, and soccer team_stats is Partial. No per-fixture first-observed or per-field correction timestamp was confirmed.
- Big Balls remains a promising private-statistics candidate but cannot be treated as a verified free source for the frozen 19-feature history plus market quotes. Existing #952 remains HOLD; no account, API key, API call, data download or integration was made.

### Latest real GitHub Actions runtime evidence

- Source Capture run 46155416831: 120 completed primary events passed the feature-input source gate; 120 current-season prior-day rows and 11 source files were recorded. Source archive SHA-256: 4606992bd4cb455abfb3d4ac6a70c77a8da780ac4e4a44d4558aea4791f81dbf. This is the feature-input gate, not the prospective model-evaluation gate.
- Free Real-Quote Diagnostic run 46159866436: 53 tests passed; 0 eligible/future quotes and 0 forecasts.
- Original Forward run 46167017151: 71 tests passed, historical source archive verified, 0 eligible quotes and 0 forecasts.
- Current-Form Forward run 46167580207: 120 current-season history rows, source archive SHA verified, 0 eligible quotes, 0 shadow forecasts, target_outcomes_read=false.
- These main-branch workflows still publish public Actions artifacts because #781/#980 have not been manually integrated and the repository is public. Do not start new source captures or use the public archive until the hold/private-artifact chain is integrated and source rights are cleared.

### Supabase — strictly pre-match odds only

- Read-only query was restricted to public.odds_snapshots and selected no scores, results, settlements or outcome fields.
- 3,966 total snapshots; 3,915 satisfy strict snapshot_time_utc < created_at < commence_time_utc; 327 unique events.
- 51 rows are persisted at or after kickoff and are excluded; 0 rows have missing created_at; 0 have created_at before snapshot_time_utc; 0 have equal snapshot_time_utc and created_at.
- 0 future events have a strictly persisted pre-match quote. Latest strict Serie A snapshot is 2026-10-13 14:48:53 UTC.
- Supabase writes/DDL remain 0.

### Frozen model and evaluation gate

- Original MARKET_ANCHOR_1X2_V2 remains unchanged: 19 features, 20x2 weight matrix, 3,799 training rows, candidate SHA-256 a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6.
- active_lambda=0 remains the market; shadow_lambda=1 remains research-only. Historical stability remains FAILED. Prospective evaluation gate remains 0/30.
- No independent Brier or LogLoss result exists. No superiority claim is permitted.
- No production .pkl, scaler, imputer, weights, feature contract, production XGBoost model, or target outcomes were changed/read.

### Next safe sequence

1. Human review/merge decision for #781 using exact head 74bcb384... and its 8/8 CI; do not merge automatically.
2. After #781 is integrated by the user, revalidate #980 and #981 on fresh main; then restack #982-#984 instead of merging the diverged branches.
3. Continue free-source rights work without provider API calls; #800 and #952 remain HOLD until the free field/history entitlements and upstream rights are clear.
4. Obtain only authorized private source captures and strict pre-match quotes; verify source archive SHA and source completion before quote snapshot and persisted created_at before kickoff.
5. Run the frozen original V2 only after the data contract is satisfied; preserve the 30-primary-completed-event outcome gate and evaluate Brier/LogLoss only on the allowed independent cohort.

Safety for this checkpoint: main unchanged; no PR merged; no Supabase writes/DDL; no paid API requests; no provider API calls; no production artifact changes; no target-outcome reads; no model weights or contract changes.
### New child PR #992 — exact-head regression result

- [PR #992](https://github.com/MaksimBlud/football-ai/pull/992) is OPEN / Draft / mergeable, based on the exact #991 HEAD `6b39c22b8064f029fdf8ddf29a58d150841ed965`; its own exact HEAD is `4be834880a6362b040acc9fe3f2309761288bbb8`.
- Changed files are limited to:
  - `serie_a_v2_current_form_source_capture.py`;
  - `tests/test_serie_a_v2_current_form_source_capture.py`;
  - `.github/workflows/market-anchor-v2-original-forward-source-first-validation.yml`.
- It restacks the existing strict date-only fixture identity validation and provider source-capture/private-storage guard from #966/#977 onto the current #991 rights chain. It rejects timestamp-suffixed dates, malformed dates and reversed home/away duplicates after the existing V2-local alias; it requires the owner live flag, provider capture grant and private storage before metadata or archive access. The Supabase feature-input projection remains metadata-only `match_date,home_team,away_team`.
- The source-first workflow now explicitly includes current-form source capture and rights/provenance files in its path filters, compile list and regression set. Checkout uses `persist-credentials: false`; the current source-capture workflow keeps `GH_TOKEN` scoped to the private-repository check only and does not expose `GITHUB_TOKEN` to the capture step.
- Final exact-head push run [#46093316910](https://github.com/MaksimBlud/football-ai/actions/runs/46093316910) and PR run [#46093321062](https://github.com/MaksimBlud/football-ai/actions/runs/46093321062) both SUCCESS. Python 3.11: **177 passed**; Python 3.12: **177 passed**; production `.pkl` diff guards passed on both runs.
- Earlier intermediate commits failed on stale workflow assertions (three, then one). Those failures were fixed; the two final exact-head runs above are the only success evidence cited for #992. No provider request, archive download, Supabase access, inference or target-outcome read occurred.
- #992 is a child of #991 and must not be merged independently. HUMAN-MERGE only.

### Existing source-rights candidate — #952 remains HOLD, not an integration

The current [#952 audit report](https://github.com/MaksimBlud/football-ai/pull/952) and its checked-in `research/source_rights/bigballs_openapi_recheck_20261126.json` remain the source of truth for Big Balls Sports Data:

- Official Terms permit private response storage and internal model training/evaluation/backtesting, but prohibit raw-feed redistribution.
- OpenAPI and the gateway endpoint registry mark `GET /v1/matches/{id}/statistics` Free; its schema documents corners, yellow cards and red cards. `expected_goals` is Solo+ and is not part of the frozen 19-feature contract.
- The dedicated Serie A plan matrix still says Edge while its FAQ says Free; Free season depth is current-season-only. The coverage page is stale/Partial (prior aggregate 4,210/4,591) and current 2026/27 per-fixture/per-field completeness remains unknown.
- The route is stored-only, persisted hourly, and receives upstream statistics roughly 30 minutes after full time. It can only provide lagged features. It has no documented per-match upstream first-observation or per-field correction timestamp; local receipt UTC + exact raw-body SHA proves project possession before a later quote, not upstream first observation.
- No authenticated Free response, account, key, API request, download or integration was performed. Upstream field-level rights and retention after account closure remain unresolved. Decision: `HOLD_NO_INTEGRATION`.

### Fresh Supabase security advisor and odds snapshot check

- Security Advisor observed at `2026-11-28T01:30:33.740Z`: RLS disabled on five externally exposed public tables (`league_prediction_ledger`, `teams`, `predictions`, `match_statistics`, `epl_ai_market_pair_ledger`) — severity ERROR. Four tables have RLS enabled but no policies (`competitions`, `match_stats`, `matches`, `standings`) — severity INFO.
- Remediation references: [RLS disabled in public](https://supabase.com/docs/guides/database/database-linter?lint=0013_rls_disabled_in_public) and [RLS enabled with no policy](https://supabase.com/docs/guides/database/database-linter?lint=0008_rls_enabled_no_policy). No DDL or policy change was applied; enabling RLS without reviewed policies may block application access.
- Latest read-only `odds_snapshots` aggregate is unchanged: 3,966 rows across 327 event identities; 3,915 pass `snapshot_time_utc <= created_at < commence_time_utc`; **zero future events** have a strict persisted quote. Latest strict Serie A snapshot remains `2026-10-13T14:48:53.042620Z`. This predicate is a persistence-time check, not proof of upstream source-before-quote.

### Frozen V2 remains unchanged

Candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`; 3,799 training rows; exact 19 ordered features; 20×2 weights; `active_lambda=0`; `shadow_lambda=1`. Historical stability remains FAILED, prospective target-outcome gate remains CLOSED at 0/30, and Brier/LogLoss are not calculated. No model, scaler, imputer, weights, production `.pkl`, Supabase data/schema, main branch, schedule or other-agent setting changed.

---

## 2026-11-28 01:18 UTC — Original V2 provider-rights restack and fresh runtime audit

This checkpoint supersedes the earlier current-form chain status where noted. It is documentation-only; no live workflow was dispatched.

### Fresh repository and integration state

- Default branch `main` is still exact SHA `40887ebb215730190d7a6c7a1693373ec4afcdfc`; repository metadata confirms `private=false` / public.
- Root workflow hold [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged at `8059553b6b0db4a76b94989bddbc0e4a065aa90a`. Its eight exact-head workflows remain SUCCESS. Until owner HUMAN-MERGE and a fresh-main audit, the hold is not active on main.
- [PR #990](https://github.com/MaksimBlud/football-ai/pull/990) remains the current-form redirect/persisted-quote restack, exact HEAD `9ecf31622e10b5536c0a7fbcbed255e8bfeae502`, base exact #989 HEAD `f3488cb8328b263d93d271cf9e75c410839dfdcf`.
- New [PR #991](https://github.com/MaksimBlud/football-ai/pull/991) is a Draft child of #990. Exact HEAD `6b39c22b8064f029fdf8ddf29a58d150841ed965`, exact base #990 HEAD `9ecf31622e10b5536c0a7fbcbed255e8bfeae502`. It restacks the existing provider-rights controls from #958 onto the current original-forward chain; it does not grant rights or change the model.
- Final exact-head CI for #991:
  - Source-first isolated validation [#46091963891](https://github.com/MaksimBlud/football-ai/actions/runs/46091963891): Python 3.11 and 3.12, **145 passed each**; compile and production `.pkl` diff guards passed.
  - Provider-rights validation [#46091963883](https://github.com/MaksimBlud/football-ai/actions/runs/46091963883): Python 3.11 and 3.12, **134 passed each**; compile and production `.pkl` diff guards passed.
  - Push validation [#46091959327](https://github.com/MaksimBlud/football-ai/actions/runs/46091959327): Python 3.11 and 3.12, **134 passed each**; compile and production `.pkl` diff guards passed.
  - Earlier intermediate commits on this branch had failing runs; the three successful runs above are tied to the final exact HEAD only. #991 remains OPEN / Draft / HUMAN-MERGE only.
- Existing strict feature-input identity validation must not be duplicated: [#966](https://github.com/MaksimBlud/football-ai/pull/966) has exact HEAD `b086251e58eb78af018dd5159231c0f7cfa68bb2` and 543 tests passed on each Python version; [#977](https://github.com/MaksimBlud/football-ai/pull/977) restacks that strict date-only and reversed home/away identity gate onto the separate frozen-candidate chain, exact HEAD `401426a2bc272450566be3c4d5427a316f3210cb`. Neither #966 nor #977 is an ancestor of #991. Do not treat main's reported 120 current-season identities as strictly validated until the identity-gate branch is integrated into the relevant source-capture ancestry.
- No PR was merged and main was not changed. The separate Safe Engineering Agent Auto-Merge workflow run [#46092302640](https://github.com/MaksimBlud/football-ai/actions/runs/46092302640) completed as a healthy no-op: `SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI`; no PR was merged by that run.

### Provider rights and direct-entrypoint guard

- #991 adds fail-closed provider source-capture and frozen-inference rights checks to original-forward direct helpers, frozen shadow preview, live diagnostic reads and source attestation. The owner live-access flag and private-repository check are separate required controls.
- Current Football-Data manifest remains denied: `research_source_capture_permitted=false`, `research_inference_permitted=false`, `ai_model_training_permitted=false`, provider-issued source/inference licences false, and `authorization=null`.
- The policy evidence is a local paraphrase note, explicitly not provider-page bytes. Its presence/SHA is an integrity record, not provider permission. The two-session automated-download ceiling is not authorization. No automated source capture or V2 inference is cleared.
- No source download or provider request was made in this audit.

### Latest main runtime — actual Original V2 and current-form workflows

The following job logs were read from the exact main runs; no artifacts were downloaded.

1. Original V2 Forward-Only Preview [run #46046608625](https://github.com/MaksimBlud/football-ai/actions/runs/46046608625), main SHA above:
   - **71 tests passed**.
   - Historical source attestation verified 3,800 historical results / 10 pre-prospective source files; source ZIP SHA verification passed.
   - `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`.
   - `paid_provider_calls=0`, `supabase_writes=0`, mode `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET`.
   - Small report artifact #15221678888 SHA-256 `999dc3238e8efb37d8b8f404beee17378c709f6ce116a9a674e301d4014366bf`.
2. Current-Form Source Capture [run #46026789681](https://github.com/MaksimBlud/football-ai/actions/runs/46026789681):
   - **19 tests passed**; log reports 120 current-season prior-day rows/identities and feature-input gate true, 10 frozen historical CSVs plus one current-season CSV (11 files), no outcome scoring, no paid calls and no Supabase writes.
   - This 120 count remains provisional pending strict identity-gate ancestry (#966/#977).
   - Public Actions artifact #15211304625: 440,660 bytes, SHA-256 `d7e2a644ac8659ef6de97a3be35f2e091ef5787fb657d5fa5dfdcb6bbaad2af5`. It was not downloaded.
3. Current-Form Forward-Only Preview [run #46047607281](https://github.com/MaksimBlud/football-ai/actions/runs/46047607281):
   - **53 tests passed**; source artifact and successful parent provenance/SHA were verified.
   - `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, paid calls 0 and Supabase writes 0.
   - Despite zero quotes it re-uploaded the source bundle as public artifact #15223387104, SHA-256 `6c96174cf49dcebb3867337f6d6b2171a5d197265ac9008677a30625626c7a42`. It was not downloaded.
4. Free Real-Quote Diagnostic [run #46034615245](https://github.com/MaksimBlud/football-ai/actions/runs/46034615245):
   - **53 tests passed**, 10 public-source requests, zero quoted fixtures and zero diagnostics scored; zero paid-provider calls.
   - Public report artifact #15215338622 SHA-256 `ecc824ea4f823c3744d88308d332c8e3eccd588a159bc42a3d682fb99891d5a8`. It was not downloaded.

The last three source-related runs are historical runtime evidence, not permission to continue using Football-Data. Public source archives are an unresolved rights/privacy exposure while main is public and #781 is unmerged. Do not download, copy or republish their raw bytes. Do not dispatch these live workflows before the root hold is integrated and provider rights are explicitly cleared.

### Fresh read-only pre-match Supabase inventory

Only `public.odds_snapshots` metadata was selected: league, event identity, snapshot time, persistence time and kickoff time. No score, result, settlement or target-outcome columns were queried.

| League | Rows | Events | Strict persisted pre-match rows | Future events with strict quote |
|---|---:|---:|---:|---:|
| Bundesliga | 404 | 35 | 394 | 0 |
| EPL | 1,151 | 70 | 1,135 | 0 |
| Eredivisie | 412 | 39 | 410 | 0 |
| La Liga | 806 | 52 | 798 | 0 |
| Ligue 1 | 394 | 35 | 387 | 0 |
| Primeira Liga | 9 | 9 | 9 | 0 |
| RPL | 156 | 15 | 153 | 0 |
| Serie A | 625 | 63 | 620 | 0 |
| Turkey Super Lig | 9 | 9 | 9 | 0 |
| **Total** | **3,966** | **327** | **3,915** | **0** |

The persistence-time predicate is `snapshot_time_utc <= created_at < commence_time_utc`. It does **not** prove source-before-quote: Supabase `created_at` is our persistence time, not upstream bookmaker publication time. A valid source-before-quote proof still requires independently timestamped source observation/archive and authenticated successful parent completion strictly before the saved quote. Latest strict Serie A snapshot: `2026-10-13T14:48:53.042620Z`.

### Supabase security metadata — no remediation applied

Security Advisor reports RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. Four other tables have RLS enabled but no policies: `competitions`, `match_stats`, `matches`, and `standings`. No RLS change was applied; enabling RLS without reviewed policies may block application access. The user’s no-DDL restriction remains binding.

### Frozen original model and scientific status

- Candidate SHA: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Training fingerprint: `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- 3,799 training rows; original 19-feature order and 20×2 weights unchanged.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only.
- Historical stability gate remains FAILED. Prospective outcome-read gate remains CLOSED at **0/30** eligible completed prospective forecasts. No protected target outcomes were read; no Brier/LogLoss comparison exists.
- No candidate, feature, weight, scaler, imputer, production `.pkl`, Supabase data/schema, workflow schedule or other-agent setting changed. No paid API call, bet, publication, refit, threshold tuning or promotion occurred.

### Next safe sequence

1. Owner manually integrates exact #781 HEAD, then re-read fresh main and prove the root hold skips live source/quote access and every public raw-artifact upload.
2. Reconcile the existing strict identity-gate branch (#977/#966) with the #991 rights chain without duplicating implementation or weakening the 30-event contract.
3. Keep Football-Data source capture/inference denied until provider-issued rights are actually established; continue rights/coverage audits without API calls or downloads.
4. Only after a permitted private source and permitted pre-kickoff quote exist, capture the unchanged 19-feature V2 vector, exact candidate SHA, source bytes/SHA, source observation time, parent completion time and quote chronology.
5. Keep prospective target outcomes sealed until 30 valid primary events; then independently compare frozen V2 shadow vs de-vigged market using Brier and LogLoss. No refit or threshold tuning.

HUMAN-MERGE only. No main update or merge in this checkpoint.

---

# Football AI — Project Continuity

## 2026-11-28 — Original V2 current-form transport and quote-persistence restack

This checkpoint supersedes the earlier current-form transport/persistence status below. It is evidence and integration tracking only; no live capture was dispatched.

### Current source-first chain

- Fresh main remains 40887ebb215730190d7a6c7a1693373ec4afcdfc; repository metadata still says private=false / public.
- Root workflow hold PR #781 remains OPEN / Ready for review / mergeable / unmerged at 8059553b6b0db4a76b94989bddbc0e4a065aa90a; its eight exact-HEAD PR workflows are SUCCESS. Until HUMAN-MERGE, the root hold is not active on main.
- PR #990 is a new Draft child of #989, restacking the already-existing current-form redirect work from #936 and persisted-quote preflight work from #953 onto the current #989 → #988 → #987 → #984 source-first chain. It is not a new provider integration or model experiment.
- #990 base is exact #989 HEAD f3488cb8328b263d93d271cf9e75c410839dfdcf; #990 exact HEAD is 9ecf31622e10b5536c0a7fbcbed255e8bfeae502. Compare is 2 commits ahead / 0 behind; exactly two files changed (current-form forward reader and tests).
- Exact isolated CI run #46085711031 completed SUCCESS on that exact HEAD. Python 3.11: 143 passed; Python 3.12: 143 passed. Both jobs passed dependency check, compilation, the complete source-first/frozen-contract regression suite and the production .pkl diff guard. #990 remains OPEN / Draft / HUMAN-MERGE only.

### Restacked current-form guards

- Artifact download now requires exactly one un-followed HTTP 302 from the exact GitHub artifact API URL, validates the HTTPS Azure host/authority/path/query, then makes a separate bare GET with redirects disabled and without GitHub Authorization/API headers. The storage response must be exactly HTTP 200 at the exact signed URL with no redirect history. Existing archive-size and SHA-256 checks remain downstream.
- _latest_quotes() now requires persisted created_at before parent-run verification or source-archive callbacks: snapshot_time_utc <= created_at <= capture_clock and created_at < kickoff. The validated value is retained as quote_row_created_at_utc.
- Offline regressions cover hostile/malformed redirects, missing locations, second redirects, unexpected final URLs, credential non-forwarding, invalid artifact IDs, missing tokens, and missing/backdated/future/post-kickoff quote persistence. Invalid persistence must cause zero parent/source callbacks.
- The current-form saved-quote reader already receives created_at through the separate SAVED_QUOTE_KEYS projection from #987; the frozen inference MARKET_KEYS and original 19-feature contract are unchanged.

### Re-read main workflow runtime and public-artifact exposure

All four runs below were re-read from the GitHub Actions API and their job logs. They are historical execution evidence, not authorization to continue source access.

1. Original V2 Forward-Only Preview run #46046608625, main SHA above:
   - 71 tests passed; historical source attestation verified 3,800 historical rows / 10 pre-prospective source files.
   - quotes_seen=0, future_quotes_checked=0, forecasts_created=0, v2_diagnostic_previews_captured=0; 0 paid calls and 0 Supabase writes.
   - Small public report artifact #15221678888, SHA-256 999dc3238e8efb37d8b8f404beee17378c709f6ce116a9a674e301d4014366bf (1,460 bytes).
2. Current-Form Source Capture run #46026789681:
   - 19 tests passed; main reported 120 canonical completed primary-event identities, but treat this count as provisional: main still truncates timestamp-bearing dates and does not reject reversed home/away duplicates after V2-local alias normalization. Separate Draft PR #966 (child of #958, exact HEAD b086251e58eb78af018dd5159231c0f7cfa68bb2) carries the strict date-only and orientation audit; its exact run #45640158400 passed 543 tests on Python 3.11 and 543 on Python 3.12. #966 is not in the #989/#990 ancestry, so do not treat the main-reported 120 as fully validated until #966 or an equivalent restack is integrated.
   - Captured 10 frozen historical CSVs plus one current-season CSV (11 files); no evaluation scoring, 0 paid calls, 0 Supabase writes.
   - Public Actions artifact #15211304625, 440,660 bytes, SHA-256 d7e2a644ac8659ef6de97a3be35f2e091ef5787fb657d5fa5dfdcb6bbaad2af5.
   - This is not permission to use Football-Data: automated AI-use rights remain HOLD in #958, and the repository/artifact storage was public. The artifact was not downloaded in this audit.
3. Current-Form Forward-Only Preview run #46047607281:
   - 53 tests passed; verified source artifact #15211304625 and its successful parent run/SHA.
   - quotes_seen=0, v2_current_form_shadow_captured=0, target_outcomes_read=false, target_outcomes_scored=false; 0 paid calls and 0 Supabase writes.
   - Despite zero quotes, it re-uploaded the 441,814-byte source bundle as public artifact #15223387104, SHA-256 6c96174cf49dcebb3867337f6d6b2171a5d197265ac9008677a30625626c7a42. It was not downloaded.
4. Free Real-Quote Diagnostic run #46034615245:
   - 53 tests passed; 10 public-source HTTP requests; quoted_fixtures=0, diagnostic_scored=0, 0 paid-provider requests and 0 Supabase writes.
   - Public artifact #15215338622, 425,067 bytes, SHA-256 ecc824ea4f823c3744d88308d332c8e3eccd588a159bc42a3d682fb99891d5a8. It was not downloaded.

The current-form source/forward artifacts are a concrete privacy/rights exposure while #781 remains unmerged. Do not fetch, copy, or re-publish their raw source bytes. After the owner manually merges #781, verify fresh main and confirm all live source/quote steps and every always() upload are skipped before treating the hold as active. Do not merge any child independently.

### Fresh read-only pre-match market and Supabase security metadata

- Read-only public.odds_snapshots aggregate selected only league, event identity and snapshot/persistence/kickoff timestamps. It returned 3,966 rows / 327 events, 3,915 satisfying snapshot_time_utc <= created_at < commence_time_utc, and 0 future events with a strict saved pre-match quote across all nine leagues. Serie A: 625 rows / 63 events, 620 strict rows; latest strict snapshot 2026-10-13T14:48:53.157404Z.
- No result, score, settlement, or target-outcome columns were queried. Database created_at is persistence time, not upstream bookmaker/source publication time; it does not by itself prove source-before-quote.
- Supabase Security Advisor reports five public tables with RLS disabled (teams, predictions, match_statistics, league_prediction_ledger, epl_ai_market_pair_ledger) and four RLS-enabled tables without policies (competitions, match_stats, matches, standings). No RLS change was applied; enabling RLS without reviewed policies could break access.

### Frozen model and scientific status

- Original candidate SHA remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6; training fingerprint remains f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098; 3,799 training rows; original 19 features and 20×2 weights.
- Protocol blob experiments/market_anchor_1x2_v2_protocol.json remains 65729e9639720e67624c1481190aa22ae606f151; active_lambda=0, shadow_residual_lambda=1, stability gate FAILED, NO_BET, automatic promotion false.
- The feature-input gate (120 identities) is not the prospective evaluation gate. The latter remains CLOSED at 0/30 eligible completed prospective forecasts; no protected target outcomes were read and no Brier/LogLoss comparison was calculated.

No main change, merge, Supabase write/DDL, paid provider call, production .pkl change, candidate/feature/weight/scaler/imputer change, schedule or other-agent change, bet, publication, refit, threshold tuning or promotion occurred.

---


## 2026-11-27 21:52 UTC — superseding exact-head original V2 checkpoint

This checkpoint supersedes the earlier same-day runtime/PR inventory below. Historical records are retained; they are not permission to continue live source access.

- Fresh `main`: `40887ebb215730190d7a6c7a1693373ec4afcdfc`; no main update or merge occurred.
- GitHub repository metadata confirms `MaksimBlud/football-ai` is still `private=false`, `visibility=public`. Raw source artifacts must not be published there.
- Frozen original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, 3,799 training rows, exact 19-feature order and 20×2 weights, `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED and promotion remains disabled.

### Exact open V2 chain and CI

- [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable at `8059553b6b0db4a76b94989bddbc0e4a065aa90a`; exact-head CI 8/8 SUCCESS. It is the root workflow hold and has not been merged.
- [PR #984](https://github.com/MaksimBlud/football-ai/pull/984) remains OPEN / Draft at `a75153905cf77c7d63faec85db1e453f288430bc`; Python 3.11/3.12 each passed 104 regressions with the pinned numerical runtime.
- [PR #987](https://github.com/MaksimBlud/football-ai/pull/987) remains OPEN / Draft at `09d0c8f9b313ecbd68d4e09489b253a6a0895a60`; exact run [#46060428677](https://github.com/MaksimBlud/football-ai/actions/runs/46060428677) passed both Python matrix jobs. It adds `created_at` to the separate saved-quote projection without changing inference `MARKET_KEYS`.
- [PR #988](https://github.com/MaksimBlud/football-ai/pull/988) remains OPEN / Draft at `6f520b0f76571f070f6b2ee56d24db62b690a372`; exact run [#46067342982](https://github.com/MaksimBlud/football-ai/actions/runs/46067342982) passed both Python matrix jobs. The shared owner-flag/private-repository guard now runs inside the saved-quote reader before Supabase table access.
- [PR #989](https://github.com/MaksimBlud/football-ai/pull/989) is a child of #988, OPEN / Draft / mergeable at exact HEAD `f3488cb8328b263d93d271cf9e75c410839dfdcf`, base exactly `6f520b0f76571f070f6b2ee56d24db62b690a372`. Exact validation [run #46072984001](https://github.com/MaksimBlud/football-ai/actions/runs/46072984001) completed SUCCESS: Python 3.11 and 3.12 jobs both passed compile, the expanded original/current-form V2 regression suite, and the production-`.pkl` diff guard.
  - Finding: current-form forward `discover_archives()` and `get_archive()` ran before the shared guarded quote reader. Direct callers could therefore inspect/download source artifacts while the repo was public if the owner flag were manually set.
  - Fix: require the shared owner live-access + exact-private-repository guard before artifact discovery and again at the source-ZIP byte-download boundary.
  - Regressions prove default-deny before GitHub access, public-repository rejection before artifact catalog/ZIP access, and the private-repository positive call order.
  - The isolated validation workflow now explicitly includes the current-form forward module and test file, so this exact change is actually exercised by the Python 3.11/3.12 CI.
- Chain order is `#781 → #980 → #981 → #982 → #983 → #984 → #987 → #988 → #989`. HUMAN-MERGE only; none of these PRs was merged in this checkpoint.

### Latest actual forward workflow evidence

- Original V2 Forward-Only Preview [run #46046608625](https://github.com/MaksimBlud/football-ai/actions/runs/46046608625) completed SUCCESS on main: 71 tests passed, historical source attestation passed, but no eligible saved quotes and no forecasts.
- Current-Form Forward-Only Preview [run #46047607281](https://github.com/MaksimBlud/football-ai/actions/runs/46047607281) completed SUCCESS on main: 53 tests passed, no saved quote rows, no current-form shadow captures and no target-outcome reads. Its public artifact is not an authorized private source archive.
- Current-Form Source Capture [run #46026789681](https://github.com/MaksimBlud/football-ai/actions/runs/46026789681) completed SUCCESS with 120 canonical completed-event identities in the feature-input metadata gate and 11 captured source files. This is historical runtime evidence only; Football-Data automated AI-use rights remain HOLD under #958 and the artifact was public.
- Free Real-Quote Diagnostic [run #46034615245](https://github.com/MaksimBlud/football-ai/actions/runs/46034615245) completed SUCCESS with 10 public-source HTTP requests but zero quoted fixtures. A zero count of late source observations is not proof of source-before-quote when no quote exists.

### Fresh read-only pre-match odds inventory

Read-only aggregate from `public.odds_snapshots`; selected only league, event identity and quote/kickoff/persistence timestamps. No score, result, settlement or prediction-outcome fields were queried.

| League | Rows | Valid persisted pre-match rows | Future valid rows |
|---|---:|---:|---:|
| Bundesliga | 404 | 394 | 0 |
| EPL | 1,151 | 1,135 | 0 |
| Eredivisie | 412 | 410 | 0 |
| La Liga | 806 | 798 | 0 |
| Ligue 1 | 394 | 387 | 0 |
| Primeira Liga | 9 | 9 | 0 |
| RPL | 156 | 153 | 0 |
| Serie A | 625 | 620 | 0 |
| Turkey Super Lig | 9 | 9 | 0 |
| **Total** | **3,966** | **3,915** | **0** |

The persistence-time predicate is `snapshot_time_utc <= created_at < commence_time_utc`. The source-before-quote requirement is separate and stricter: the verified source observation/archive and authenticated successful parent run must complete before `snapshot_time_utc`. A compact chronology is `source_observed_at_utc <= artifact_created_at_utc <= parent_completed_at_utc < snapshot_time_utc <= quote_row_created_at_utc < kickoff_utc`. The latest saved Serie A snapshot remains `2026-10-13T14:48:53.157404Z`. No league has a future event with a strictly admissible saved quote.

### Safety and next work

- Repository is still public, so the owner/private-storage gate is not satisfied. PR #781 remains unmerged; existing main workflows can continue to run until the human merge, so do not treat the hold as active on main yet.
- Provider rights remain unresolved; no new provider account/key/API request/download is authorized. Existing public-source capture artifacts are not permission to reuse or redistribute their bytes.
- No Supabase writes/DDL, paid API calls, production `.pkl` changes, candidate/feature/weight/scaler/imputer/lambda changes, protected target-outcome reads, bets, promotion, schedule changes or other-agent setting changes.
- Prospective outcome-read gate remains CLOSED until 30 eligible prospective forecasts from the preregistered cohort have completed. Only then may independent Brier/LogLoss be computed against the de-vigged market; no threshold tuning or refit.

---



## 2026-11-27 — Original MARKET_ANCHOR_1X2_V2: current runtime evidence and fail-closed status

**This section supersedes the 2026-10-18 V2 entry's "runtime proof pending" and 63-fixture feature-input count for current status.** Historical entries below are retained unchanged.

- Fresh `main` at inspection: `40887ebb215730190d7a6c7a1693373ec4afcdfc`.
- Existing continuity blob before this update: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Repository visibility: PUBLIC. Raw source bytes must not be uploaded as public artifacts.
- The V2 candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, 3,799 training rows, exact ordered 19 features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED, automatic promotion false. No candidate, weights, scaler, imputer, or production `.pkl` changed.

### Verified main-branch runtime (all runs are historical evidence, not authorization to continue live access)

1. **Original Forward-Only Preview** [run #45875076256](https://github.com/MaksimBlud/football-ai/actions/runs/45875076256), main SHA above:
   - 71 tests PASS.
   - Historical source attestation verified 3,800 historical results and 10 pre-prospective source files; this is not a read of protected 2026/27 target outcomes.
   - `forecasts_created=0`, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, eligibility false.
   - 0 paid-provider calls and 0 Supabase writes.
   - Small report artifact ID `15145330885`, ZIP SHA-256 `8dee1f9cd1df221777208bfc26e7dbf76bc1fafbf3b28a29b5bc72186c285110` (1,455 bytes).

2. **Current-Form Source Capture** [run #46026789681](https://github.com/MaksimBlud/football-ai/actions/runs/46026789681):
   - 19 tests PASS; outcome-free feature-input metadata gate admitted 120 canonical completed Serie A 2026/27 identities.
   - Captured 10 frozen historical CSVs plus one current-season CSV (11 files total) as lagged-source material; no target evaluation or scoring.
   - 0 paid-provider calls and 0 Supabase writes.
   - Public Actions artifact ID `15211304625`, ZIP SHA-256 `d7e2a644ac8659ef6de97a3be35f2e091ef5787fb657d5fa5dfdcb6bbaad2af5`.
   - This run used the Football-Data source while its automated AI-use rights remain on HOLD in [PR #958](https://github.com/MaksimBlud/football-ai/pull/958). The repository is public; do not treat this public artifact as an authorized private source archive.

3. **Current-Form Forward-Only Preview** [run #46026912189](https://github.com/MaksimBlud/football-ai/actions/runs/46026912189):
   - 53 tests PASS; verified the exact source artifact SHA and parent run/commit.
   - `quotes_seen=0`, `v2_current_form_shadow_captured=0`; evaluation gate closed; no target outcome read/scored.
   - Public artifact ID `15211798900`, ZIP SHA-256 `9f6289010509c0397c384d6987482703cd58150cda0c24af8eee0ae60eb1dce0`.
   - This proves artifact/parent integrity only. With zero quote rows it does **not** prove a source-before-quote pair and is not a forecast.

4. **Free Real-Quote Diagnostic** [run #46034615245](https://github.com/MaksimBlud/football-ai/actions/runs/46034615245):
   - 53 tests PASS; 10 public-source HTTP requests; `quoted_fixtures=0`.
   - Mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`; 0 paid requests and 0 Supabase writes.
   - Public artifact ID `15215338622`, ZIP SHA-256 `ecc824ea4f823c3744d88308d332c8e3eccd588a159bc42a3d682fb99891d5a8`.
   - A zero count for "source observed after quote" is not proof when there were no quotes.

### Fresh read-only pre-match market inventory

A read-only aggregate of `public.odds_snapshots` used only league, event ID and timestamps, with persistence chronology `snapshot_time_utc <= created_at < commence_time_utc`. It found **0 future events with a strict pre-match quote across all queried leagues**. Serie A: 625 total rows, 620 strict rows, 63 distinct events; latest strict snapshot `2026-10-13T14:48:53.157404Z`. No result or settlement fields were queried. This explains why the recent source/forward runs created no prospective forecasts.

The 120-event current-form input gate is separate from the outcome-read gate. The latter remains CLOSED until 30 eligible prospective forecasts have completed; target outcomes must not be read before that gate.

### Provider and archive decision

- Big Balls Sports Data Terms permit private response storage and internal model training/evaluation/backtesting, while prohibiting raw-feed resale or redistribution: https://bigballsdata.com/legal/terms.
- Current OpenAPI describes `GET /v1/matches/{id}/statistics` as Free, with `expected_goals` Solo+ (not part of the original 19 features), stored-only and post-match. The dedicated Serie A plan matrix still says Edge while its FAQ and endpoint registry say Free. Current 2026/27 per-fixture field completeness, upstream field-level rights, account-termination retention, and upstream first-observation/per-field correction semantics remain unverified. Decision remains `HOLD_NO_INTEGRATION`; no account, key, API request, download, or provider data capture is authorized.
- If later authorized, only a private archive of exact response bytes, UTC receipt times, SHA-256 and a manifest is acceptable. Local receipt time/SHA proves project possession before a later quote, not the provider's upstream first observation.
- Football-Data automated AI source use remains on HOLD pending rights clarification; no new use is authorized by the successful technical workflow runs.

### Open PRs and human gate

- [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) is the root live-workflow hold, OPEN / Ready for review / mergeable at exact HEAD `8059553b6b0db4a76b94989bddbc0e4a065aa90a`, with 8/8 exact-head CI successful. It has not been merged. Until HUMAN-MERGE, main's scheduled/current-form workflows can still run and upload public artifacts. Do not merge automatically.
- The private-artifact/source-first/redirect/runtime chain #980–#984 remains open and stacked on #781. #984 exact HEAD `a75153905cf77c7d63faec85db1e453f288430bc` passed the Python 3.11 and 3.12 offline matrix, 104 tests each, with pinned NumPy 2.4.6 and SciPy 1.17.1 and no production `.pkl` diff.
- [PR #952](https://github.com/MaksimBlud/football-ai/pull/952) remains Draft / HOLD_NO_INTEGRATION. Its latest exact HEAD is `d6bc3ec5e09bffcc4c39daca1ba79ef1bf7241a8`, 7/7 PR workflows SUCCESS. The new offline guard requires the finished-match response receipt to precede the statistics receipt; 36 audit/archive tests pass on each of Python 3.11 and 3.12. This is a conservative chronology check, not provider authorization or upstream first-observation proof.
- Other existing V2 PRs remain subject to fresh exact-head/CI checks; no PR has been merged in this run.

### Next safe sequence

1. Preserve HUMAN-MERGE for #781. After owner merge, re-read fresh main and verify live source fetches, quote reads, Supabase reads and raw artifact uploads are skipped until rights/private storage are cleared.
2. Resolve a provider's Free entitlement, 2026/27 per-fixture completeness, upstream field rights, retention and timestamp/correction semantics without creating an account/key or making API requests unless separately authorized.
3. Only after explicit rights and private-storage clearance, capture exact raw bytes with UTC receipt time and SHA-256; require the source archive and parent run to complete before a later persisted quote, and require `snapshot_time_utc <= created_at < kickoff_utc`.
4. Calculate only the frozen original 19 features with the original artifact; keep `active_lambda=0` and `shadow_lambda=1` research-only.
5. Do not read target outcomes until 30 eligible prospective forecasts have completed. Then perform independent Brier and LogLoss comparison against the de-vigged market and frozen incumbent. No threshold tuning, refit, promotion, bets, production writes, or model artifact changes.

**Safety record for this inspection:** main unchanged; no merge; Supabase writes/DDL 0; paid provider calls 0; provider account/key/API requests 0; production `.pkl` unchanged; original feature order and weights unchanged; protected target outcomes not read; no bets or promotion; no schedule or other-agent settings changed.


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
- `public.odds_snapshots` Serie A increased from **605 to 625** rows. **20** new separate future fixtures, all 20 pre-kickoff, no null/invalid decimal 1X2 prices, source timestamp **2026-10-13T14:48:53.157404Z**; kickoffs 2026-10-16 through 2026-10-25; bookmaker contributions per averaged event **14–24**.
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
- Live Supabase read-only proof 2026-10-10: 20 future EPL odds snapshots across 20 events, 20 public model-prediction snapshots, 20 AI/market pairs; newest paid-provider market snapshot is `2026-10-09T15:25:58.115706Z`. The separately user-authorized single H2H request spent **one** The Odds API credit; **499/500** remained at the last provider preflight. That consent is exhausted; **no additional paid API calls or paid cron** without a new explicit authorization (hard reserve >=100).
- Next: Frontend Builder owns responsive `static/match.html` and #582; Backend Builder handles #581 / PR #598 with as-of paging/atomic consistency caveats. Research Brain and Signal Scout separately validate independent new signal ideas. No model `.pkl` changes, promotion, research frozen gate relaxation, live DB writes, or production Vercel promotion.


## 2026-11-27 19:59 UTC — Original V2 persisted quote-clock gate

- Main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; root live-access hold [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready / mergeable / unmerged at exact HEAD `8059553b6b0db4a76b94989bddbc0e4a065aa90a`, with 8/8 exact-head CI SUCCESS. The hold is not active on public main until HUMAN-MERGE and a fresh-main verification.
- Fresh read-only schema inspection confirms `public.odds_snapshots.created_at` exists. The original shadow reader's shared `MARKET_KEYS` did not select it. A helper-only `created_at` guard would therefore have failed on real rows unless the saved-quote projection was also corrected.
- New child [PR #987](https://github.com/MaksimBlud/football-ai/pull/987) is Draft / OPEN / mergeable, based on exact #984 HEAD `a75153905cf77c7d63faec85db1e453f288430bc`; final HEAD `09d0c8f9b313ecbd68d4e09489b253a6a0895a60`. It keeps inference `MARKET_KEYS` unchanged and adds a separate `SAVED_QUOTE_KEYS = MARKET_KEYS + ("created_at",)` for the read-only Supabase query. Forward rows now require `snapshot_time_utc <= created_at <= capture_time` and `created_at < kickoff`, while source archive and successful parent completion must remain strictly before `snapshot_time_utc`. The persisted timestamp is retained as `quote_row_created_at_utc`.
- Exact-head isolated CI [run #46060428677](https://github.com/MaksimBlud/football-ai/actions/runs/46060428677): SUCCESS; Python 3.11 **108 passed**, Python 3.12 **108 passed**; production `.pkl` diff guard passed in both jobs. Initial superseded HEAD failed six shadow fixtures because it widened the shared inference key tuple; the final separate saved-quote projection corrected that without changing the 19-feature inference contract.
- Fresh read-only pre-match odds inventory: 3,966 total rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 327 unique events; **0 future events** have a strict saved quote. Serie A: 625 total rows, 620 strict rows, 63 events, 0 future strict events; latest strict snapshot remains `2026-10-13T14:48:53.157404Z`. No outcome/settlement columns were selected.
- Main Original Forward run [#46046608625](https://github.com/MaksimBlud/football-ai/actions/runs/46046608625) remained source-only: 71 tests passed, source ZIP SHA verified, 0 quotes and 0 previews. Current-Form Forward [#46047607281](https://github.com/MaksimBlud/football-ai/actions/runs/46047607281) verified its source parent and SHA, but also had 0 quotes / 0 shadow forecasts and uploaded a 441,814-byte Actions artifact containing the `current_form_sources_used` path. The repository is public; do not download/re-publish raw source bytes. Root hold #781 gates future live steps/uploads but does not retroactively remove existing artifacts.
- Supabase Security Advisor (2026-11-27 19:59 UTC) still reports 5 public tables with RLS disabled and 4 tables with RLS enabled but no policies. No Supabase write/DDL was performed. See the advisor remediation links in the run report; do not enable RLS without reviewing policies.
- No model, 19-feature order, weights, scaler/imputer, candidate SHA, `active_lambda=0`, `shadow_lambda=1`, NO_BET, frozen gates, production `.pkl`, schedule, other agent, or main branch changed. No paid calls, target-outcome reads, or merge.

## 2026-11-27 — persisted quote timestamp and direct-reader access follow-up

### Original forward quote persistence

PR [#987](https://github.com/MaksimBlud/football-ai/pull/987) is stacked on the original forward runtime chain and adds `created_at` only to the read-only saved-quote projection (`SAVED_QUOTE_KEYS`); the frozen inference `MARKET_KEYS` contract remains unchanged. Each row now requires an offset-aware database persistence timestamp satisfying:

- `snapshot_time_utc <= created_at <= capture_clock`;
- `created_at < kickoff`.

Exact final HEAD: `09d0c8f9b313ecbd68d4e09489b253a6a0895a60`; isolated Python 3.11/3.12 CI run [#46060428677](https://github.com/MaksimBlud/football-ai/actions/runs/46060428677) passed 108 tests in each environment and the production `.pkl` guard. The first attempt was rejected because widening the shared inference key tuple broke six frozen-shadow fixtures; the final patch keeps that tuple unchanged.

Read-only Supabase catalog audit found `odds_snapshots.created_at` has database default `now()`, no table trigger, and the current Serie A writer's `DB_COLUMNS` omits `created_at`, so its normal upsert relies on the database default. This is persistence-time evidence, not an upstream bookmaker/source timestamp or cryptographic proof.

### Direct frozen-shadow reader bypass closed in a separate draft

A code-path audit found `serie_a_v2_frozen_shadow_preview.py` could call `fetch_saved_upcoming_serie_a_quotes()` directly without the owner-controlled live-access flag or exact-private-repository guard. This bypassed the workflow/forward-CLI hold for direct invocations.

Draft PR [#988](https://github.com/MaksimBlud/football-ai/pull/988), child of #987, extracts the existing V2 guard into `serie_a_v2_live_access_guard.py` and enforces it inside the shared saved-quote reader before any Supabase query. Exact HEAD `6f520b0f76571f070f6b2ee56d24db62b690a372`; isolated validation [#46067342982](https://github.com/MaksimBlud/football-ai/actions/runs/46067342982) completed successfully on Python 3.11 and 3.12, including regression and production `.pkl` guard steps. It remains Draft / HUMAN-MERGE only.

### Fresh pre-match-only database evidence

Read-only query of `odds_snapshots` returned 3,966 rows across nine leagues and **zero future rows**; strict future quote count was also zero in every league. Latest saved snapshot remains 2026-10-13 14:48:53 UTC (Serie A), 2026-10-09 15:25:57 UTC (EPL), and 2026-09-11 for the other listed leagues.

Read-only metadata query for season `2026-2027` returned 123 Serie A fixture identities; all 123 have NULL `source_updated_at_utc` while having `persisted_at_utc`. Therefore DB persistence time does not establish upstream publication/update time. La Liga metadata had 134 rows with non-NULL source update timestamps, but this does not authorize mixing its cohort into the Serie A V2 protocol.

The prospective outcome gate remains CLOSED at 0/30 eligible completed primary events. No target outcomes were read.

### Security and integration state

Supabase Security Advisor still reports five public tables with RLS disabled and four RLS-enabled tables without policies. No remediation was applied because enabling RLS without reviewed policies can break application access.

The original integration sequence remains #781 -> #980 -> #981 -> #982 -> #983 -> #984 -> #987 -> #988. All are HUMAN-MERGE; no merge or main update was performed. The public main SHA remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`.

No paid provider call, Supabase write/DDL, production `.pkl` change, model/feature/weight change, protected outcome read, schedule change, other-agent setting change, betting, or promotion occurred.


## 2026-11-28 01:14 UTC — Original V2 provider-rights restack and fresh evidence

### Exact frozen candidate and protocol re-read from main

Fresh public main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`.

- Candidate: `research/models/market_anchor_v2_serie_a_frozen_candidate.json`; candidate artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Training fingerprint: `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`; 3,799 training rows through 2026-06-30.
- Exactly 19 frozen ALL_FOOTBALL features; 20×2 residual-weight matrix. The candidate's feature order matches `FEATURE_SETS["ALL_FOOTBALL"]` in `historical_football_signal_lab.py`.
- `active_lambda=0`; `shadow_residual_lambda=1`; `stability_gate_passed=false`; `automatic_promotion=false`; `opened_2026_27_outcomes_used=false`.
- Protocol `experiments/market_anchor_1x2_v2_protocol.json` retains a Serie-A-only first outcome-read gate of 30 completed primary events. Current prospective eligible count remains 0/30. No protected 2026/27 outcomes were read.
- The existing 10-event saved-cohort replay is explicitly `POST_OUTCOME_DIAGNOSTIC_REPLAY`, with outcomes known before replay; it is not prospective/untouched evidence and is excluded from all claims of V2 superiority.

### New original-forward provider-rights restack

Draft child PR [#991](https://github.com/MaksimBlud/football-ai/pull/991) is stacked directly on #990.

- Base #990 exact HEAD: `9ecf31622e10b5536c0a7fbcbed255e8bfeae502`.
- PR #991 final exact HEAD: `6b39c22b8064f029fdf8ddf29a58d150841ed965`.
- [Source-first CI #46091963891](https://github.com/MaksimBlud/football-ai/actions/runs/46091963891): Python 3.11 and 3.12 each passed 145 tests; compile and production `.pkl` diff guard passed.
- [Provider-rights CI #46091963883](https://github.com/MaksimBlud/football-ai/actions/runs/46091963883): Python 3.11 and 3.12 each passed 134 tests; compile and production `.pkl` diff guard passed. Duplicate push validation #46091959327 also passed 134 tests in each Python version.
- Adds explicit provider source-capture/inference rights manifests and direct-access checks for original forward readers, frozen shadow preview, live diagnostic reader and source attestation. The manifest currently denies automated source capture and inference; tests prove fail-closed behavior before archive/quote/DB access.
- PR #991 remains Draft / OPEN / mergeable. It is a child of #990 and must follow the parent chain. No merge or main update was performed.

### Fresh main workflow evidence — 2026-11-27

All runs below used public main SHA `40887ebb215730190d7a6c7a1693373ec4afcdfc`:

- [Original Forward #46046608625](https://github.com/MaksimBlud/football-ai/actions/runs/46046608625): SUCCESS, 71 tests, source ZIP SHA verification passed, 0 saved quotes and 0 previews.
- [Free Real-Quote Diagnostic #46034615245](https://github.com/MaksimBlud/football-ai/actions/runs/46034615245): SUCCESS, 53 tests, 10 public-source calls, 0 quote rows.
- [Current-Form Source Capture #46026789681](https://github.com/MaksimBlud/football-ai/actions/runs/46026789681): SUCCESS, 19 tests, 120 event identities, 11 source CSV files. The run published a 440,660-byte Actions artifact (#15211304625).
- [Current-Form Forward #46047607281](https://github.com/MaksimBlud/football-ai/actions/runs/46047607281): SUCCESS, 53 tests, 0 saved quotes and 0 shadow forecasts; it published a 441,814-byte Actions artifact (#15223387104).
- The latter current-form runs are safety/provenance evidence only, not evaluation evidence for the original 19-feature candidate. Existing public artifacts were not downloaded or re-published.

Critical integration blocker: root live-access hold [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready / mergeable / unmerged at exact HEAD `8059553b6b0db4a76b94989bddbc0e4a065aa90a`, with 8/8 exact-head CI SUCCESS. Public main therefore still has the old live workflows and public artifact paths. HUMAN-MERGE of #781 is required before fresh-main verification; the hold does not retroactively remove already-published artifacts.

### Fresh read-only pre-match Supabase inventory

Only `public.odds_snapshots` timestamp and event/league columns were queried; no outcome, score, settlement or target fields were selected.

Strict persisted pre-match condition: `snapshot_time_utc <= created_at < commence_time_utc`.

- Total rows: 3,966.
- Strict pre-match rows: 3,915.
- Distinct events: 327; strict-pre-match events: 327.
- Future events with a strict pre-match quote: **0**.
- Latest strict Serie A `created_at`: `2026-10-13 14:48:53.157404+00`.
- Latest strict EPL `created_at`: `2026-10-09 15:25:58.115706+00`.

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

Database `created_at` is persistence time, not an upstream bookmaker publication timestamp or cryptographic proof. Source-before-quote still requires the source archive bytes/SHA and successful parent workflow completion strictly before the quote snapshot. No new prospective quote was available.

### Integration and safety

- #657, #659 and #660 remain merged; no duplicate work was performed.
- #984–#990 remain stacked and unmerged; #991 is the new child of #990. PR #966/#958 contain the previously validated strict identity/source-rights work but are not on public main.
- No main changes, merges, Supabase writes/DDL, paid API calls, cron changes, production `.pkl` edits, model/feature/weight changes, target-outcome reads, betting, promotion, schedule changes or other-agent setting changes occurred.


## 2026-11-28 16:02 UTC — exact current-form run, policy evidence refresh, and V2 identity gate

This entry supersedes earlier status statements in this document where the root hold #781 HEAD was recorded as `8059553b6b0db4a76b94989bddbc0e4a065aa90a`. The current GitHub API reports the exact root HEAD as `c249e0fa55138c67d05ea9d0e57d12902b35698d`.

### Fresh main and live workflow evidence

Fresh public main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`. The main `PROJECT_CONTINUITY.md` is still the older version; this update is on this documentation PR branch only.

All three runs below used that exact main SHA:

- [Current-Form Source Capture #46155416831](https://github.com/MaksimBlud/football-ai/actions/runs/46155416831), 2026-11-28 14:35 UTC: SUCCESS. The log reports 120 completed primary events in the feature-input metadata gate, 120 completed prior-day 2026/27 CSV rows, 10 historical CSVs plus the current-season CSV (11 files), frozen candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 0 paid-provider calls, 0 Supabase writes, and no target-outcome scoring. Public Actions artifact ID `15267413431`; ZIP SHA-256 `4606992bd4cb455abfb3d4ac6a70c77a8da780ac4e4a44d4558aea4791f81dbf`.
- [Current-Form Forward Preview #46155494589](https://github.com/MaksimBlud/football-ai/actions/runs/46155494589), 2026-11-28 14:36 UTC: SUCCESS. It verified artifact `15267413431`, its SHA, the exact parent run, and that source observation/archive/parent completion preceded any quote. The log reports 3,920 historical rows and 120 current-season history rows, but `quotes_seen=0` and `v2_current_form_shadow_captured=0`; target outcomes were neither read nor scored. This is source-provenance verification, not a forecast or evaluation.
- [Free Real-Quote Diagnostic #46159866436](https://github.com/MaksimBlud/football-ai/actions/runs/46159866436), 2026-11-28 15:26 UTC: SUCCESS; 10 public HTTP requests, 0 quoted fixtures, 0 quotes with source observed after quote, 0 paid requests, and 0 Supabase writes.

Important: the 120-event feature-input gate is distinct from the evaluation gate. The 120 completed matches can serve only as lagged feature inputs under the source contract. The prospective target-outcome evaluation gate remains CLOSED because there are 0 eligible completed prospective V2 forecasts out of 30. No protected target outcomes were read.

These live main runs predate the root hold integration. The current main source-capture and forward workflows still contain the old unguarded live steps and public artifact upload. The runs above therefore demonstrate the operational risk that the root hold is intended to stop; they are not permission evidence and must not be repeated until rights and private storage are cleared.

### Fresh read-only Supabase pre-match inventory

Only pre-match quote columns and fixture metadata were queried; no score, result, settlement, or target-outcome fields were selected.

- `public.odds_snapshots`: 3,966 rows, 327 unique events, 3,915 rows with `snapshot_time_utc < commence_time_utc`, and 0 future events with a saved pre-kickoff quote. Latest snapshot remains 2026-10-13 14:48:53 UTC.
- Serie A 2026/27 `public.league_finished_results` metadata: 123 rows and 123 raw date/home/away identities; all 123 have NULL `source_updated_at_utc`. The metadata query selected only `match_date, home_team, away_team`. Persistence time is not an upstream source-publication timestamp.

### Provider-rights evidence refreshed, permissions remain denied

The official Football-Data data page and fair-use/contact page both display `Updated: 27/11/26`:

- https://football-data.co.uk/data
- https://football-data.co.uk/contact.php

The data page describes the free CSV/Excel datasets as intended for private individuals and excludes commercial or data-training products using automated bots/scrapers/AI. The contact page describes personal betting or academic research as the intended use, permits manual or at most light automated access twice per week, and excludes commercial or AI data-training projects involving bots/scrapers. The project makes no legal inference that every form of frozen inference is expressly prohibited; absent a provider-issued grant for this project's automated capture and frozen-inference scopes, the internal rights manifest keeps both denied.

Child PR [#1008](https://github.com/MaksimBlud/football-ai/pull/1008) is stacked on #1007. It adds separately SHA-256-pinned local paraphrase notes for both official pages (not provider page bytes), makes the offline rights verifier require both page URLs/dates/review clocks/evidence paths/hashes, and adds tamper tests. Exact HEAD `8045daaf5b2420987e271569062945fb0d62b19f`; [push CI #46162782660](https://github.com/MaksimBlud/football-ai/actions/runs/46162782660) and [PR CI #46162863674](https://github.com/MaksimBlud/football-ai/actions/runs/46162863674) both passed 465 tests on Python 3.11 and 3.12. Compile, pip check, and production `.pkl` diff guard passed. The manifest still has source capture=false, frozen inference=false, AI training=false, commercial/public product use=false, and authorization=null. #1008 is OPEN / Draft / HUMAN-MERGE only.

### Current source identity reconciliation PR

Draft child PR [#1007](https://github.com/MaksimBlud/football-ai/pull/1007) adds canonical date/home/away identity-set SHA-256 reconciliation between the read-only Supabase feature-gate metadata and the archived current-season CSV, and rechecks the exact archived CSV bytes in forward verification. Exact HEAD `fd8e23c6b1f80621a49ff5abbbada095759e587f`; [push CI #46158529288](https://github.com/MaksimBlud/football-ai/actions/runs/46158529288) and [PR CI #46158534692](https://github.com/MaksimBlud/football-ai/actions/runs/46158534692) passed 438 tests on Python 3.11 and 3.12. This check is not yet on main and the 2026-11-28 main source run used the older V1 manifest.

### Manual integration root and chain

Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) is OPEN / Ready for review / mergeable, exact HEAD `c249e0fa55138c67d05ea9d0e57d12902b35698d`, with 8/8 exact-head CI checks successful. It sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, gates source/quote reads and artifact uploads, removes job-level credentials, pins actions, and preserves existing workflow schedules. It is not merged. Until the user manually merges this root, public main remains capable of the unguarded scheduled source capture shown above. Do not merge any child before its parent.

PR #1007 is based on the #1006 head; PR #1008 is based on #1007. All remain Draft / HUMAN-MERGE. The existing documentation PR #985 is also still Draft; this entry is on its branch, not main.

### Frozen model and safety

The original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: exactly 19 features, original 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED, no automatic promotion. No independent prospective Brier/LogLoss result exists; superiority over market is not established.

No merge or main change, Supabase write/DDL, paid API request, protected target-outcome read, production `.pkl` edit, candidate/feature/weight/contract change, betting action, promotion, schedule change, or other-agent setting change occurred in this cycle.


## 2026-11-29 11:52 UTC — exact CLI source-order audit, workflow inactivity, and fresh pre-match ledger

This checkpoint is appended only to the existing documentation branch for [PR #985](https://github.com/MaksimBlud/football-ai/pull/985). It does not modify main.

### Main and continuity identity

- Default branch remains `main` at exact commit `40887ebb215730190d7a6c7a1693373ec4afcdfc` (commit time 2026-10-18 08:20:05 UTC).
- Repository visibility is `public`.
- `PROJECT_CONTINUITY.md` on main remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`, ending at the 2026-10-18 entry. This checkpoint is documentation-branch-only.
- Frozen candidate on main remains blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, artifact SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.

### Direct Original Forward CLI — verified remaining main-branch gap

A fresh read of `serie_a_v2_forward_capture.py` on main confirms the direct CLI still executes this order:

1. import `database.supabase`;
2. call `fetch_saved_upcoming_serie_a_quotes(...)`;
3. only then call `discover_archives(...)` and `prepare_forward_capture(...)`.

Thus main is still quote-first for direct CLI invocation. The existing [PR #1010](https://github.com/MaksimBlud/football-ai/pull/1010) tests YAML workflow step ordering only; its own reviewer clarification explicitly says it does not fix direct CLI ordering.

The direct-entrypoint correction is present in [PR #1013](https://github.com/MaksimBlud/football-ai/pull/1013), not main:
- default-deny `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED`;
- attest the real source ZIP, candidate SHA and successful parent run before importing Supabase or reading saved quotes;
- persist the source attestation in the diagnostic report.

Exact HEAD `58d9c00e4cceb998b33c5fb428d947430a7d640d`: 11/11 check-runs SUCCESS. The dedicated exact-HEAD push run [#46231996380](https://github.com/MaksimBlud/football-ai/actions/runs/46231996380) checked out that SHA and passed 12 tests on Python 3.11 and 12 on Python 3.12; the PR validation run [#46232000960](https://github.com/MaksimBlud/football-ai/actions/runs/46232000960) also checked out that SHA and passed 12 tests on each version. Candidate identity and production `.pkl` diff guards passed. PR #1013 remains Draft / HUMAN-MERGE.

[PR #1015](https://github.com/MaksimBlud/football-ai/pull/1015) adds the private-repository defense before source attestation. Exact HEAD `f7c0ed223d079733527ab801fb84ea5a0c78b852`: 4/4 check-runs SUCCESS across two exact-SHA push/PR runs; each Python 3.11/3.12 job passed 19 tests and the candidate/`.pkl` guards. The repository is still public, so this guard intentionally prevents live source/artifact/quote access until private storage is explicitly resolved. PR #1015 remains Draft / HUMAN-MERGE.

### Root hold and dependency integrity

- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable, exact HEAD `74bcb38422b751ea444a616e72312ca715c52d7c`, 60 ahead / 0 behind main.
- GitHub's exact commit check-runs endpoint reports 8/8 SUCCESS. The Frozen V2 Shadow Tests job [#46178608583](https://github.com/MaksimBlud/football-ai/actions/runs/46178608583) passed 117 tests and the production `.pkl` diff guard, but its log checks out synthetic PR merge SHA `5becf124...`, not the branch HEAD alone. This is merge-ref validation, not a standalone exact-head push run.
- [PR #982](https://github.com/MaksimBlud/football-ai/pull/982) remains non-mergeable and diverged: 12 commits ahead / 12 behind its #981 base. [PR #1014](https://github.com/MaksimBlud/football-ai/pull/1014) is based on #982 and must not be integrated ahead of a clean parent restack.
- No PR was merged and main was not changed.

### Actual Original V2 workflow execution on 2026-11-29

GitHub Actions was queried for all main-branch runs created from 2026-11-29 00:00 UTC through 11:52 UTC: 111 runs across two pages. **Zero** used any of the four original Serie A V2 scheduled/source/forward workflow paths.

The latest confirmed main-branch V2 runs remain on 2026-11-28:
- Source Capture [#46155416831](https://github.com/MaksimBlud/football-ai/actions/runs/46155416831), 14:35:05 UTC, SUCCESS.
- Current-Form Forward (source-capture workflow_run) [#46155494589](https://github.com/MaksimBlud/football-ai/actions/runs/46155494589), 14:35:57 UTC, SUCCESS.
- Free Real-Quote Diagnostic [#46159866436](https://github.com/MaksimBlud/football-ai/actions/runs/46159866436), 15:26:22 UTC, SUCCESS.
- Original Forward [#46167017151](https://github.com/MaksimBlud/football-ai/actions/runs/46167017151), 16:47:22 UTC, SUCCESS.
- Current-Form Forward scheduled run [#46167580207](https://github.com/MaksimBlud/football-ai/actions/runs/46167580207), 16:53:52 UTC, SUCCESS.

The absence of any V2 run in the complete 2026-11-29 main-run set is confirmed; the reason (workflow disabled, schedule delivery, or another GitHub-side condition) is not established by the available read endpoints. No manual dispatch or schedule change was made. Root hold #781 remains unmerged, so the existing main workflows have not yet inherited its default-deny live-access protections.

### Fresh read-only pre-match quote ledger

Only `public.odds_snapshots` was queried; no scores, results, settlements, or target outcomes were selected. The strict local timestamp test was:

`snapshot_time_utc < commence_time_utc AND created_at >= snapshot_time_utc AND created_at < commence_time_utc`.

| League | Snapshots | Strict pre-match rows | Unique events | Future events with strict pre-match quote |
|---|---:|---:|---:|---:|
| Bundesliga | 404 | 394 | 35 | 0 |
| EPL | 1,151 | 1,135 | 70 | 0 |
| Eredivisie | 412 | 410 | 39 | 0 |
| La Liga | 806 | 798 | 52 | 0 |
| Ligue 1 | 394 | 387 | 35 | 0 |
| Primeira Liga | 9 | 9 | 9 | 0 |
| RPL | 156 | 153 | 15 | 0 |
| Serie A | 625 | 620 | 63 | 0 |
| Turkey Super Lig | 9 | 9 | 9 | 0 |
| **Total** | **3,966** | **3,915** | **327** | **0** |

Across all leagues, 51 rows have `snapshot_time_utc >= commence_time_utc`; zero rows have `created_at < snapshot_time_utc`. Serie A's latest strictly pre-match saved quote remains 2026-10-13 14:48:53 UTC. The database timestamps establish local persistence chronology only; they do not prove upstream first-observed time or source-before-quote.

### Frozen model and source rights

- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered inputs, 20×2 weights, 3,799 training rows, training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098), training cutoff 2026-06-30 23:59:59 UTC.
- `active_lambda=0`; `shadow_residual_lambda=1); historical stability gate FAILED; prospective primary completed-event outcome-read gate remains 0/30 and CLOSED.
- API-Football audit [#1016](https://github.com/MaksimBlud/football-ai/pull/1016) remains HOLD for incomplete per-field coverage and unresolved upstream ML/retention rights. Its exact HEAD `79c404373bdf3b8d90fa908a27c7ce2e783b56c8` has 10/10 check-runs SUCCESS; the dedicated exact-head jobs passed 5 tests on Python 3.11 and 5 on Python 3.12. This validates the audit contract only, not provider authorization or data integration.
- GOAL API audit [#1011](https://github.com/MaksimBlud/football-ai/pull/1011) remains HOLD_INCOMPLETE_FEATURE_COVERAGE_AND_UPSTREAM_RIGHTS; no account, key, API call, dataset download or integration was performed.

### Safety record

No main update, merge, Supabase write/DDL, paid API request, protected 2026/27 outcome read, model inference, refit, threshold tuning, production `.pkl` edit, candidate/feature/weight/lambda change, bet, promotion, schedule change or other-agent setting change occurred in this checkpoint.


## 2026-11-29 18:57 UTC — fresh main, public source-artifact exposure, exact V2 chain, and pre-match ledger

This checkpoint is appended only to the existing documentation branch for [PR #985](https://github.com/MaksimBlud/football-ai/pull/985). It does not modify main.

### Main and frozen candidate identity

- Fresh default branch remains `main` at `40887ebb215730190d7a6c7a1693373ec4afcdfc`.
- `PROJECT_CONTINUITY.md` on main remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (6,152 lines; last substantive entry 2026-10-18). This update is documentation-branch-only.
- This PR branch's continuity file before this checkpoint was blob `7829933ecd30c71df413fdc1d109fc5e44d4b362`.
- The repository is public.
- The frozen original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`; historical stability remains FAILED and automatic promotion remains false.

### Fresh main-branch Original V2 Forward runtime

[Original V2 Forward-Only Preview run #46286478961](https://github.com/MaksimBlud/football-ai/actions/runs/46286478961) ran on exact main SHA `40887ebb215730190d7a6c7a1693373ec4afcdfc` at 2026-11-29 16:53 UTC.

- 71 regression tests passed.
- Real source-only attestation succeeded: source artifact #15317216437, parent source run #46278553602, 10 pre-prospective CSVs and 3,800 historical matches; source archive SHA verification passed.
- The forward step reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, `supabase_writes=0`, `no_bet=true`.
- Output artifact #15320575292 is 1,459 bytes, SHA-256 `9060a8cbf9b1ff5dae9b1303163007c6ef145f6cfa936f4c71296fd9035bcd6d`; the log confirms only two small report files were uploaded. This is a source-integrity runtime proof, not a forecast or quality result.

### Fresh Current-Form source and forward runtime — public artifact exposure confirmed

- [Current-Form Source Capture #46273745605](https://github.com/MaksimBlud/football-ai/actions/runs/46273745605), 2026-11-29 14:36 UTC, succeeded on main. It published source artifact #15315476725 (440,668 bytes), SHA-256 `e75fc98a4e63229573d3d7cd6da8a47da4a8bfe8079c6e7f56d979f065e73a43`.
- [Current-Form Forward Preview #46286795177](https://github.com/MaksimBlud/football-ai/actions/runs/46286795177), 2026-11-29 16:56 UTC, independently verified that source artifact and its successful main parent run. The verified parent was #46273745605, completed 14:37:13 UTC; source archive created 14:37:09 UTC; latest source observation was 14:37:07.991144 UTC. The manifest had 10 old-season CSVs, one current-season CSV, 3,920 historical rows and 120 current-season history rows. The source age at verification was 8,398 seconds.
- The forward report still says `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`.
- **Public artifact exposure is confirmed by the actual job log and artifact metadata:** `verify_latest_source_archive(..., write_sources_to=...)` writes the exact source ZIP into the upload directory before quote retrieval; the workflow's upload step is unconditional (`if: always()`). It uploaded artifact #15320406550, 441,852 bytes, SHA-256 `882e61ca5807dd06a93c361b907545e6e1c342dfcd93ad75cd0dc4e379b86499`, created 2026-11-29 16:57:09 UTC and expiring 2027-02-27 16:56:34 UTC. Because the repository is public, this is a public Actions artifact containing the source ZIP, not merely a report. No quote or forecast was needed for the leak to occur.

### Root hold and exact-head chain

- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged. Current exact HEAD is `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main `40887ebb215730190d7a6c7a1693373ec4afcdfc`.
- Exact-HEAD Actions query returned 9 successful runs: push #46281254823 plus PR checks #46281260100, #46281260167, #46281260210, #46281260170, #46281260098, #46281260105, #46281260156, and #46281260143.
- The root diff holds all five relevant original/current-form source/quote workflows and their artifact uploads behind `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, removes inherited job-level provider credentials, pins the actions used by the changed workflows, and preserves existing schedules. These changes are **not on main** until HUMAN-MERGE.
- Child chain exact heads and latest exact-HEAD successful validation runs:
  - #980 `a95b72a80474b069b1911f7b2a8c37d39f52b3ca`: #46293159800, #46293156963, #46293157083 — all SUCCESS.
  - #981 `5952f51f1a199b5d24b784aadc4f0394b1d34788`: #46293897617, #46293892342, #46293892271 — all SUCCESS.
  - #982 `2649a0b0494c8640fa2376edf9d83ee5a3fa2d6f`: #46293975534, #46293971943, #46293971929 — all SUCCESS.
- Direct Original Forward CLI source-first correction remains separate from main: [#1013](https://github.com/MaksimBlud/football-ai/pull/1013), exact HEAD `58d9c00e4cceb998b33c5fb428d947430a7d640d`, has exact-SHA push/PR validation runs #46231996380 and #46232000960 SUCCESS. [#1015](https://github.com/MaksimBlud/football-ai/pull/1015), exact HEAD `f7c0ed223d079733527ab801fb84ea5a0c78b852`, adds a fail-closed private-repository check before source/quote access; exact-SHA runs #46238109643 and #46238113127 SUCCESS. The repository is still public, so the private-repository guard must reject live access.
- [#1016](https://github.com/MaksimBlud/football-ai/pull/1016) records API-Football as HOLD due to incomplete authenticated season/field coverage, missing upstream first-observed timestamps, and ungranted private retention/training rights. No account, key, API call, or integration was created.

### Read-only Supabase pre-match inventory

Queries were read-only and did not select score, result, settlement, or target-outcome columns.

- `public.odds_snapshots`: 3,966 total rows; 3,915 rows satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`; 327 unique events; latest strict snapshot 2026-10-13 14:48:53.042620 UTC; 0 future events and 0 future rows have a strict pre-kickoff quote.
- Serie A `public.league_finished_results` metadata for season `2026-2027`: 123 rows and 123 raw date/home/away identities; all 123 have NULL `source_updated_at_utc`; latest persistence time is 2026-11-24 09:41:47.903802 UTC. Persistence time is not an upstream source-observation timestamp.
- The 120-event feature-input gate recorded in the verified source manifest is distinct from the evaluation gate. Eligible prospective completed forecasts remain 0/30; the outcome-evaluation gate is CLOSED. No protected target outcomes were read.

### Decision and next safe steps

The current main live workflows remain capable of public source capture/upload because #781 is not merged. The root hold is the first integration priority; after owner HUMAN-MERGE, re-read fresh main and prove the live source/quote steps and raw artifact uploads are skipped. Do not merge children before their current parents. Continue the exact source-first/private-CLI chain and provider-rights review only on separate branches. No source provider is cleared for integration.

No merge or main update, Supabase write/DDL, paid API request, protected target-outcome read, production `.pkl` change, candidate/feature/weight/contract change, betting action, promotion, schedule change, or other-agent setting change occurred in this checkpoint.


## 2026-11-30 23:23 UTC — current-form source workflow SHA pin and exact-head validation

This checkpoint is appended only to the existing documentation branch for [PR #985](https://github.com/MaksimBlud/football-ai/pull/985). It does not modify main.

### Fresh main and continuity identity

- Default branch remains `main` at `40887ebb215730190d7a6c7a1693373ec4afcdfc`.
- `PROJECT_CONTINUITY.md` on main remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (6,152 lines; latest main entry remains 2026-10-18).
- This documentation branch's current file blob before this checkpoint was `22406cb0fea38bb6af0100d97e89d9fc27dd6f87`.
- Original frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, original 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED.

### Fresh main-branch V2 runtime — no forecast, public source archive still exposed

- Original Forward [run #46514239107](https://github.com/MaksimBlud/football-ai/actions/runs/46514239107), exact main SHA `40887ebb215730190d7a6c7a1693373ec4afcdfc`, SUCCESS at 2026-11-30 21:13 UTC. The source archive SHA verification succeeded; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`, `no_bet=true`. The report-only artifact #15424885626 was 1,456 bytes (SHA-256 `abd6eb7d5bf1753b447735a1ff4e52d967936d8db5e70844d81f489d6029057f`).
- Current-Form Forward [run #46516814815](https://github.com/MaksimBlud/football-ai/actions/runs/46516814815), same exact main SHA, SUCCESS at 21:27 UTC. It verified source artifact #15403099369, SHA-256 `de642cbca690bdfbfe9f245c3593702fc66e782c255d948e0b5d01619f645f7a`; manifest metadata reported 120 feature-input gate fixtures, 128 current-season history rows, 3,928 historical rows and 11 source files. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`.
- Despite no quotes or shadows, the Current-Form Forward job uploaded public artifact #15425747425 (442,786 bytes; SHA-256 `97ce7d9e2c65e6c2db1e04a5c7c5376a07faeaee51881fc46ea2e17de0b18eba`). No artifact bytes were downloaded. Because the repository is public and root #781 is unmerged, raw source ZIPs remain publicly publishable by main.
- These are provenance/runtime facts only, not a prospective forecast or model-quality result. The 120-feature-input gate is distinct from the 30-completed-forecast outcome-evaluation gate, which remains CLOSED.

### Read-only Supabase pre-match ledger

Only `public.odds_snapshots` quote/fixture/timestamp columns were queried; no scores, results, settlement or target-outcome fields were selected.

- Total rows: **3,966**.
- Rows satisfying strict local chronology `snapshot_time_utc < created_at < commence_time_utc`: **3,915**.
- Unique events with strict pre-match rows: **327**.
- Future events with a strict saved pre-match quote: **0**.
- Latest strict Serie A snapshot: **2026-10-13 14:48:53.042620 UTC**.

This proves only database persistence chronology, not upstream first-observed time. No Supabase write or DDL occurred.

### Critical Supabase security finding

The current Supabase Security Issues endpoint reports **5 critical** `rls_disabled_in_public` findings:
- `public.teams`
- `public.predictions`
- `public.match_statistics`
- `public.league_prediction_ledger`
- `public.epl_ai_market_pair_ledger`

No RLS DDL or policy change was applied. Do not enable RLS blindly; policies must first preserve only intended application access. Documentation: https://supabase.com/docs/guides/database/database-linter?lint=0013_rls_disabled_in_public

### Root hold and current exact-head PR chain

- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`; exact commit endpoint reports **8/8 SUCCESS**. HUMAN-MERGE only.
- [PR #1033](https://github.com/MaksimBlud/football-ai/pull/1033) pins the original quote-collector workflow YAML on the #1024 source-first chain. Exact HEAD `d47ac37e7b60271fc7c8be6cd1178661bd421444`; exact run #46533181567 passed **152 tests on Python 3.11 and 152 on Python 3.12**, including compile and production `.pkl` diff guard. It remains Draft.
- New child [PR #1034](https://github.com/MaksimBlud/football-ai/pull/1034) pins the current-form source workflow YAML and source-capture script at the exact source-run commit:
  - workflow blob `a981a7f14fc91651d8e7247e77f3fd4540321138`;
  - source-capture script blob `d76a697d3aa24eb0438551ea453ac9a80673f500`.
  - final HEAD `ba4f58c6273e4812b18f53968ea1427e07a092c1`, base exactly #1033 HEAD, 6 commits ahead / 0 behind.
  - exact push run #46536845395 and exact PR run #46536849128 both passed **184 tests on Python 3.11 and 184 on Python 3.12**, compile and production `.pkl` diff guard. The validation workflow also retains the original frozen-shadow test path filter. PR #1034 remains Draft / HUMAN-MERGE.
  - #781's intermediate source workflow/script blobs (`7629ee5bc8cd87d76452ca455c41092a30a49811` / `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`) are intentionally not accepted by #1034; the exact post-restack #1033 blobs must be present before any source run can be admitted.
- PRs #657, #659 and #660 were rechecked: all are closed/merged with recorded merge commits. No duplicate work was created for them.

### Remaining next task and binding limits

Two separate current-form provenance gaps remain beyond #1034:
1. The public current-form `capture_source_archive()` helper can still be called without the CLI's private-repository preflight. Existing #1001/#955 attempts are stale relative to the current chain; restack only the minimal helper-level guard and tests onto the current #1034 chain before any future rights-cleared enablement.
2. Current-form quote rows now require strict persisted chronology (`snapshot_time_utc < created_at < commence_time_utc`, from the #1025 ancestor), but the current-form forward path does not yet bind each quote row to a successful exact quote-collector run. #1033's quote-collector workflow SHA pin applies to the original-forward path only. Port exact collector-run/workflow/script provenance to current-form as a separate child before any quote admission.
Do not enable live capture or merge children ahead of their parents.

No protected target-outcome evaluation, Brier/LogLoss comparison, market-superiority claim, refit, threshold tuning, candidate/feature/weight/lambda change, production `.pkl` edit, paid API request, Supabase write/DDL, merge, main change, betting action, promotion, schedule change or other-agent setting change occurred in this checkpoint.


## 2026-12-01 01:55 UTC — superseding current-form source-first chain and direct-helper rights checkpoint

This section supersedes the older "Remaining next task" list above. It records exact current heads and does not change main.

### Fresh main and root hold

- Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Repository visibility remains public. Main source-capture workflow blob is `9722416862b42d55ff7181003353c39620f23cf2`; its cron remains `50 5 * * *` and its source artifact upload still has `if: always()`. The workflow has not yet inherited the root hold.
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`. The exact commit endpoint currently reports **9/9 SUCCESS**. HUMAN-MERGE is required before treating the default-deny hold as active on main.
- Last source-capture run inspected for this checkpoint: [#46473777377](https://github.com/MaksimBlud/football-ai/actions/runs/46473777377), schedule event on exact main SHA, SUCCESS at 2026-11-30 17:29:36 UTC. Its source artifact #15403099369 was 441,617 bytes with SHA-256 `de642cbca690bdfbfe9f245c3593702fc66e782c255d948e0b5d01619f645f7a`. Artifact bytes were not downloaded in this checkpoint.

### Current source-first child chain

- [PR #1034](https://github.com/MaksimBlud/football-ai/pull/1034) already binds current-form quotes to the exact successful quote-collector run and pinned workflow/script provenance. Exact HEAD `ba4f58c6273e4812b18f53968ea1427e07a092c1`; its prior exact-head CI is recorded above.
- [PR #1035](https://github.com/MaksimBlud/football-ai/pull/1035) and [PR #1036](https://github.com/MaksimBlud/football-ai/pull/1036) add source-first collector provenance and skip collector/quote reads when the source archive is stale. Their exact-head CI results are recorded in the PRs.
- [PR #1037](https://github.com/MaksimBlud/football-ai/pull/1037) restacks the existing #954/#955 helper-level source-rights/atomic-archive work onto exact parent #1036 HEAD `aa72702be62ba88d6acc6dddf430b46f6381fe2b`. Current exact HEAD `f07191382b6e23ca8dae7f88ad121d67e6230714`, **22 ahead / 0 behind**. Exact push #46554525318 and PR #46554529205 both SUCCESS; each run completed Python 3.11 and 3.12 offline-regression jobs plus compile and production .pkl guard.
- New child [PR #1038](https://github.com/MaksimBlud/football-ai/pull/1038) adds direct current-form forward helper preflights for owner live-access, separate provider source-capture and frozen-inference rights, and private storage. It also pins the private artifact gate to the exact `MaksimBlud/football-ai` repository, so another private repository cannot satisfy the gate. Exact parent #1037 HEAD `f07191382b6e23ca8dae7f88ad121d67e6230714`; current HEAD `7a0924da779c79c1a9dfd485ccd0876d57a3fd4a`, **6 ahead / 0 behind**. Exact push #46556542119 and PR #46556669037 both SUCCESS; each run completed Python 3.11 and 3.12 offline-regression jobs, compilation, and production .pkl diff guard.
- #1037 and #1038 remain Draft / OPEN / HUMAN-MERGE. Neither is integrated into main.

### Provider and evaluation gates remain closed

- The Football-Data source-capture and frozen-inference manifest remains HOLD; source-capture and inference grants are false. The live-access flag remains false. The new guards therefore fail closed; offline synthetic grants are test-only.
- Read-only `public.odds_snapshots` query selected only league, event identity, quote and fixture timestamps. **3,915** rows satisfy `snapshot_time_utc < created_at < commence_time_utc`; **327** distinct events; **0** future fixtures have a strict saved pre-match quote. Latest strict Serie A quote remains **2026-10-13 14:48:53.042620 UTC**. This proves local persistence chronology, not provider first-observed time.
- Frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows; `active_lambda=0`; `shadow_lambda=1`; historical stability gate FAILED.
- Feature-input gate's 120 completed fixtures is distinct from the preregistered 30-primary-completed-prospective-forecast outcome gate. No protected target outcomes were read; no eligible prospective evaluation forecast was admitted. Brier/LogLoss and market superiority remain unestablished.

### Safety record

No main update, merge, schedule change, other-agent setting change, provider/API request, source download, paid call, Supabase write/DDL, protected-outcome read, inference, training/refit, threshold change, production .pkl edit, bet, or promotion occurred in this checkpoint. The only Supabase access was the read-only pre-match quote/timestamp aggregate described above.

## 2026-12-01 06:57 UTC — current source runtime, #1042 CI correction, and root-hold dependency

This checkpoint is appended only to the existing documentation branch for PR #985. It does not modify main.

### Fresh main identity and live workflow state

- Default branch remains main at 40887ebb215730190d7a6c7a1693373ec4afcdfc.
- Main PROJECT_CONTINUITY.md remains blob 2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b, 6,152 lines, latest main entry 2026-10-18.
- Main V2 live workflow blobs remain unheld: current-form source 9722416862b42d55ff7181003353c39620f23cf2, current-form forward 6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35, original forward 48ce3b0d8e31c4cf293b94500e9c320047311467, free diagnostic 60bd304153e5c731ff6246c76fe2f3ace1bc0dcb, recovery b809d1e72b3472ab33b335fb864205317cad9864. Main uses tag-pinned actions and still has live source/quote and artifact-upload steps. Root #781 is not integrated.
- Root PR #781 remains OPEN / Ready for review / mergeable / unmerged, exact HEAD 7c7d444de452ab2d0765001283d3a16ff60a1620; exact commit endpoint reports 9/9 SUCCESS. HUMAN-MERGE only.

### Latest main runtime — actual source capture, no quote forecast

- Current-Form Source Capture run #46473777377, main SHA above, SUCCESS at 2026-11-30 17:29:36 UTC. Artifact #15403099369, 441,617 bytes; workflow report and following forward verifier agree on SHA-256 de642cbca690bdfbfe9f245c3593702fc66e782c255d948e0b5d01619f645f7a. Manifest: 11 files, 10 old-season CSVs / 3,928 historical rows, 128 current-season history rows, feature-input gate count 120. Target outcomes were not scored; paid calls 0; Supabase writes 0. Artifact bytes were not downloaded in this checkpoint.
- Current-Form Forward run #46516814815, SUCCESS at 2026-11-30 21:27 UTC. It verified the same source artifact and SHA; parent source run #46473777377 completed before forward verification; source age 14,269 seconds. quotes_seen=0, v2_current_form_shadow_captured=0, target outcomes read/scored false, paid calls 0, writes 0.
- Original Forward run #46514239107, SUCCESS at 21:12 UTC: source SHA verified, 0 quotes, 0 forecasts, paid calls 0, writes 0.
- These are provenance/runtime facts only. No prospective V2 forecast or Brier/LogLoss result exists. The 120 feature-input gate is distinct from the 30-prospective-forecast target-outcome evaluation gate, which remains CLOSED. No protected target outcome was opened for evaluation.

### Read-only pre-match Supabase inventory

Only public.odds_snapshots league, event identity, quote and fixture timestamp fields were queried:

- 3,966 total rows;
- 3,915 rows satisfy snapshot_time_utc < created_at < commence_time_utc;
- 327 distinct events;
- 0 future events with a strict saved pre-match quote;
- latest strict Serie A snapshot: 2026-10-13 14:48:53.042620 UTC.

This is database persistence chronology, not independent upstream first-observed time. No Supabase write or DDL occurred.

### Current source-first PR chain and exact CI

- #1039: exact HEAD eee932de641d0a24b951afe4eaecb14377a7d84b; 250 tests per Python version in its final exact-head push and PR runs.
- #1040: exact HEAD 501a2563e24cd09777640004f240db8af75afc5d; 252 tests per Python version in the exact-head runs.
- #1041: exact HEAD f71945c064547e4d9265aa58b3fa2af55d9389f6; exact-head push and PR offline-regression jobs passed on Python 3.11/3.12.
- #1042: current exact HEAD 57cbac5c125336d8a3f9e8eac983eab6661ccae1, exact parent #1041 HEAD, 18 ahead / 0 behind. A deterministic test-fixture typo was corrected: the away team's fixture history ends 2025-10-11, not 2026-10-11. Isolated source-first validation #46594283945 passed on Python 3.11 and 3.12. Frozen shadow validation #46594283769 still fails on both versions only at the two root-hold assertions; 272 tests pass in each job. The remaining failures are unmodified main current-form workflow unnamed live-capable steps and missing immutable action pins. Do not weaken these assertions; #781 is the required integration dependency.
- #1042 remains Draft / OPEN / HUMAN-MERGE. No PR was merged and no main branch was changed.

### Provider and frozen-model limits

- Football-Data automated source capture and frozen inference remain HOLD; no provider grant has been established.
- Candidate SHA-256 remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, 19 ordered features, 20×2 weights, 3,799 training rows, active_lambda=0, shadow_lambda=1, historical stability gate FAILED.
- No original feature, weight, scaler/imputer, formula, training fingerprint, threshold, or production .pkl changed. No target outcomes read, no model inference/refit, no betting, no promotion, no paid API call, no Supabase write/DDL, no schedule or other-agent setting change.

### Separate Supabase security advisory

The current Supabase table inspection still reports RLS disabled on five public tables: teams, predictions, match_statistics, league_prediction_ledger, and epl_ai_market_pair_ledger. No RLS DDL was applied. Do not enable RLS without first designing policies that preserve intended application access.

# Continuity update — 2026-12-03 — current-form fixture identity and full source preflight

## Exact repository state

- Fresh `main` remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; no merge or main update was performed.
- The `main` copy of `PROJECT_CONTINUITY.md` is blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and still ends with the 2026-10-10 update. This continuity PR is the existing documentation branch; it remains Draft / HUMAN-MERGE.
- Original frozen candidate re-read from main: SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows; `active_lambda=0`; `shadow_lambda=1`; historical stability gate FAILED. No candidate, feature, weight, scaler/imputer, or production .pkl change.

## New current-form integrity work

- #1077, exact HEAD `317076de4277a460aeca8a5facd7bfb261bd1ac4`, adds canonical fixture-identity-set SHA-256 reconciliation between metadata-only Supabase gate identities and the archived current-season CSV. Exact isolated source-first CI run #47041479967 passed on Python 3.11 and 3.12: 359 tests per job.
- #1078, exact HEAD `f3e1ee2de9e981b79aeb226bee74a6180fcb6aa6`, adds strict date-only parsing to the current-form archive verifier. Exact CI run #47047070168 passed on Python 3.11 and 3.12: 366 tests per job. Draft child of #1077.
- #1079, exact HEAD `a4a7cbadf04082690035a284e0669ac660fccb72`, restacks historical-only integrity into the current-form source-first path. It validates date-only dates, finite nonnegative integer goal/corner/card counts, H/D/A consistency, and same-day canonical-team uniqueness inside `verify_and_load_archive()` before quote-collector discovery or saved-quote reads. Exact CI run #47047944368 passed on Python 3.11 and 3.12: 406 tests per job; production .pkl diff guard passed. Draft child of #1078.
- Required order remains #1076 → #1077 → #1078 → #1079, with root hold #781 first. Do not merge any child ahead of its parent. HUMAN-MERGE only.

## Root hold and live access

- #781 remains OPEN / Ready for review / unmerged, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main `40887ebb215730190d7a6c7a1693373ec4afcdfc`. Eight PR validation workflows and the separate push Frozen V2 Shadow Tests run #46281254823 passed. The root hold is still not integrated.
- Main Current-Form Source Capture workflow blob `9722416862b42d55ff7181003353c39620f23cf2` still has a scheduled trigger, job-level Supabase credentials, and an `if: always()` artifact upload; it has no explicit `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` guard. The protected branch copy in the current-form research chain contains the hold. Do not manually dispatch source capture while provider rights remain unresolved.
- Main Current-Form Forward-Only Preview workflow blob `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35` still has its existing schedule and workflow_run trigger. No schedule was changed in this run.
- Football-Data automated source capture remains HOLD pending provider-issued permission. No live source request or archive download was made in this run.

## Read-only Supabase evidence (no outcomes selected)

- `public.odds_snapshots`, Serie A: 625 rows, 63 unique events; 0 future events with a snapshot whose `snapshot_time_utc` and `created_at` are both strictly before kickoff. Latest qualifying future snapshot: none.
- Metadata-only `public.league_finished_results` query selected only `match_date`, `home_team`, and `away_team` (no goals or result fields): current season `2026-2027`, 133 raw rows / 133 raw ordered identities, 130 canonical fixture identities after the exact V2 aliases (three duplicate Atalanta/Atalanta BC rows), zero reversed pairs and zero same-day team collisions, 2026-08-22 through 2026-11-30. The feature-input gate count is therefore 130 (above the preregistered 30-event minimum), but no current-season outcome values were read; the separate prospective evaluation gate remains 0/30.
- Supabase schema inspection still reports RLS disabled on `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No RLS DDL or data writes were performed.

## Binding evaluation status

- No future strictly pre-match Serie A quotes are currently available in `odds_snapshots`; prospective comparison cannot proceed.
- The separate target-outcome evaluation gate remains 0/30 eligible prospective forecasts. No Brier Score or LogLoss claim is permitted.
- No current-season target outcomes were read or scored; no inference, refit, threshold search, betting, publication, promotion, paid API call, Supabase write/DDL, production .pkl change, schedule change, or other-agent setting change.


# Continuity update — 2026-12-03 — exact-count parser and fresh runtime audit

## Exact original V2 source/count validation chain

- #1080 is an OPEN / Draft child of #1079. Exact HEAD `252d8cfb0613adb286427648aef922197333d8a7`, base #1079 HEAD `a4a7cbadf04082690035a284e0669ac660fccb72`. Exact CI run #47055698034: 411 passed on Python 3.11 and 411 passed on Python 3.12. It carries the historical count-token preservation and full validation before quote reads. Its original-forward CLI verifies source-parent workflow, exact provenance and ZIP SHA before the lazy Supabase quote reader; the standalone free diagnostic CLI is retired in this branch.
- #1081 is an OPEN / Draft child of #1080, exact parent #1080 HEAD above. Final HEAD `65e83ee90b7d256d6aca2d6d5a983e315dedd433`, 8 commits ahead / 0 behind. Exact CI run #47057705749: 421 passed on Python 3.11 and 421 passed on Python 3.12; compile and production-model-binary guard passed. It aligns historical/current-form count tokens to ASCII base-10 digits with an optional all-zero fractional suffix, rejecting underscores, exponents, signs, negative zero and non-ASCII digits. It does not change any frozen model input/weight or production artifact.
- #1081 remains Draft / HUMAN-MERGE. Do not merge before #1080, its ancestors and root hold #781. No main update was performed.

## Fresh main-vs-branch source-before-quote audit

- Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`.
- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()`. The source-first implementation is present only in the open #1079/#1080 chain; its CLI preflights authenticated source-parent metadata and ZIP SHA before lazy Supabase quote reads.
- Main `serie_a_v2_live_diagnostic_report.py` blob `fae3698769f857fbcb6c8d3ea7826eb81135fec4` still has a quote-first standalone CLI. Scheduled free diagnostic run #47054719278 used it: 10 public Football-Data HTTP requests, 3,800 historical rows, 0 quoted fixtures, 0 diagnostic scores, 0 paid-provider requests, 0 Supabase writes. It uploaded artifact ID `15694851199`, ZIP SHA-256 `c526e84f392715584ae3ad4f9cb51f77b9f00d9cd25c6174a7311b570fd373fd`. The output correctly remained `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET` and ineligible for prospective/product use. The quote-first CLI is retired only in the open #1080 branch, not yet in main.
- Main Original Forward-Only workflow still has its existing 08:08 UTC free schedule and workflow_run trigger; the paid odds workflow remains workflow_dispatch-only. No workflow schedule was changed or manually dispatched in this run.

## Fresh current-form source archive evidence

- Main Current-Form Source Capture run #47044244637 (2026-12-03 05:40 UTC) completed with 130 metadata-gated current-season feature-input rows, 10 frozen historical files, 11 source files total, `paid_provider_calls=0`, `supabase_writes=0`, and `target_outcomes_scored=false`.
- Artifact ID `15688623806`, ZIP SHA-256 `3dce592933d13d49e2e05f78cc406536ce93775860bfcf86392e07ac7d709140`, 441,847 bytes. Source observation: 2026-12-03 05:40:51.190907 UTC.
- Current-Form Forward-Only run #47044352166 verified the exact artifact SHA and parent workflow; 3,930 historical+current feature-source rows were available, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, and `target_outcomes_scored=false`. This is source/archive integrity proof, not a prospective model-quality observation.
- The 130 current-season feature-input rows do not open the separate prospective outcome-evaluation gate. That gate remains 0/30; no Brier Score or LogLoss claim is permitted.

## Binding holds

- Root hold #781 remains OPEN / Ready for review / unmerged, exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`; 8 PR validation workflows and the separate push Frozen V2 Shadow Tests run #46281254823 passed. Main is still public, and the scheduled source workflows still have job-level Supabase credentials and public artifact upload paths. Keep HUMAN-MERGE; do not auto-merge or alter schedules.
- Supabase SELECT-only odds metadata still shows 625 Serie A snapshots, 63 distinct events, and 0 future events with both `snapshot_time_utc` and `created_at` strictly before kickoff. Latest snapshot is 2026-10-13 14:48:53 UTC.
- Supabase RLS remains disabled on `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No RLS DDL or data writes were performed.
- Original frozen candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED. No target outcomes, inference, refit, threshold search, betting, publication, promotion, paid API request, Supabase write/DDL, production `.pkl` change, schedule change or other-agent setting change.


## 2026-12-03 07:55 UTC — run 11: current-form CLI source-read gate regression proof

### New exact-head regression PR
- [PR #1082](https://github.com/MaksimBlud/football-ai/pull/1082), Draft test-only child of [#1081](https://github.com/MaksimBlud/football-ai/pull/1081), exact parent HEAD `65e83ee90b7d256d6aca2d6d5a983e315dedd433`.
- Exact child HEAD: `6ff39c8310977e39bf6b8f42d403b85a49bf6379`; compare to parent is **1 ahead / 0 behind**, one changed file only: `tests/test_serie_a_v2_current_form_forward_capture.py`.
- New CLI-level regressions prove that missing source, stale source, and absence of a successful post-source quote collector run all skip quote-run discovery or Supabase quote reads as appropriate. They assert explicit skip reason, zero quote rows, no target-outcome reads/scoring, and zero writes.
- Exact Actions run [#47061725023](https://github.com/MaksimBlud/football-ai/actions/runs/47061725023): **424 passed on Python 3.11 and 424 passed on Python 3.12**; module compilation and production `.pkl` diff guard passed. No live access was enabled; tests are synthetic/offline.

### Fresh original candidate and forward-workflow audit
- Main is still `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main candidate JSON blob `ac1303f6b096664983fbf52443bd0a381b23ba21` carries unchanged candidate fingerprint `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Re-read main original forward workflow `.github/workflows/serie-a-v2-forward-preview.yml` (blob `48ce3b0d8e31c4cf293b94500e9c320047311467`) and `serie_a_v2_forward_capture.py` (blob `5db02cbd1367ed25b994b152acf371421859a014`). Main CLI still imports database and calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; workflow still has job-level Supabase credentials and an `if: always()` artifact upload. Do not claim original-forward source-before-quote is active on main.
- Main `serie_a_v2_frozen_shadow_preview.py` blob `799d2e2f8e6f5733e2d2310c7d02546b00714268` also still exposes a standalone quote reader that selects no `created_at` and performs no persisted-time validation. The current unmerged source-first branch retires that standalone CLI and requires the guarded original-forward capability; exact branch test coverage verifies parent/ZIP SHA before lazy database import and quote read.
- Current-form forward main code still has an older unconditional quote-reader call after source verification. The #1081 branch instead skips quote-run discovery and quote reads unless the latest source is verified and fresh, and only initializes Supabase after a successful post-source collector run. PR #1082 pins these branch-local skip paths; it does not change main.

### Exact frozen contract and read-only market state
- Current main feature-builder blob remains exactly `401b3a0893371bfa4a488ec92a4a54af2678c8f7`.
- Candidate: 19 ordered original features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate **FAILED**.
- Read-only aggregate of `public.odds_snapshots` used only pre-match identity/timestamps: Serie A **625** rows / **63** event IDs; **620** satisfy both snapshot and persistence timestamps strictly before kickoff; **0** future events have a strictly pre-kickoff saved quote. Latest snapshot remains `2026-10-13T14:48:53.042620Z`. No odds values or outcomes were selected.
- Prospective target-outcome evaluation gate remains **0/30**. No Brier/LogLoss or superiority claim is admissible.

### Root hold and integration boundary
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / mergeable / unmerged at exact HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main `40887ebb215730190d7a6c7a1693373ec4afcdfc`. Exact root checks re-read: eight PR validation workflows SUCCESS plus one exact-head push workflow SUCCESS.
- Main remains public; root hold is not active until HUMAN-MERGE and a post-merge fresh-main audit. No source/provider access, Supabase write/DDL, paid request, protected outcome read, production `.pkl` change, main update, merge, or schedule/other-agent setting change occurred in this iteration.
- #1082 remains Draft and must not merge before #1081 and the full source-integrity ancestry, with #781 integrated separately under HUMAN-MERGE.


## 2026-12-03 08:52 UTC — all-league pre-match quote inventory and provider-rights hold

### Read-only Supabase inventory

At 2026-12-03 08:52 UTC, a SELECT-only aggregate of `public.odds_snapshots` used only league, event identity, snapshot/persistence timestamps and kickoff. No odds values, scores, settlement fields or target outcomes were selected. A row is counted as strictly pre-match only when both `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`.

| League | Snapshot rows | Distinct events | Strict pre-match rows | Latest strict pre-match snapshot (UTC) |
|---|---:|---:|---:|---|
| BUNDESLIGA | 404 | 35 | 394 | 2026-09-11 15:49:52.864729 |
| EPL | 1,151 | 70 | 1,135 | 2026-10-09 15:25:57.102061 |
| EREDIVISIE | 412 | 39 | 410 | 2026-09-11 15:50:20.804995 |
| LA_LIGA | 806 | 52 | 798 | 2026-09-11 15:45:28.192487 |
| LIGUE_1 | 394 | 35 | 387 | 2026-09-11 15:49:24.632280 |
| PRIMEIRA_LIGA | 9 | 9 | 9 | 2026-09-11 16:06:24.367764 |
| RPL | 156 | 15 | 153 | 2026-09-05 15:07:55.574301 |
| SERIE_A | 625 | 63 | 620 | 2026-10-13 14:48:53.042620 |
| TURKEY_SUPER_LIG | 9 | 9 | 9 | 2026-09-11 16:06:26.034182 |
| **TOTAL** | **3,966** | **327** | **3,915** | — |

The same aggregate found **0 future events** with both snapshot and persistence timestamps strictly before kickoff. This is a market-data availability blocker across the inspected leagues, not evidence that the model failed or succeeded.

### Provider-rights stop is binding

- Open [PR #1008](https://github.com/MaksimBlud/football-ai/pull/1008), exact HEAD `8045daaf5b2420987e271569062945fb0d62b19f`, explicitly records automated source capture=false, frozen inference=false, AI training=false, commercial/public product use=false and provider authorization=null. Its exact PR Actions run #46162863674 passed on Python 3.11 and 3.12 (465 tests each).
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / unmerged at `7c7d444de452ab2d0765001283d3a16ff60a1620`; main remains public and branch protection is disabled. Until provider authorization is separately cleared and the root hold is manually integrated, do not initiate further Football-Data source capture, frozen inference, or reuse public raw-source artifacts. “Free” does not itself grant automated-use rights.
- This run made no provider request or source download.

### Clarification of the open source-first branches

- Main `serie_a_v2_forward_capture.py` remains quote-first: it imports the database, reads saved quotes, and only then discovers source archives. Main workflow `.github/workflows/serie-a-v2-forward-preview.yml` still exposes job-level Supabase credentials and an `if: always()` artifact upload. These are exact current-main files, not a branch-only observation.
- Original-forward source-first capability work is in open PR #1042, current HEAD `be42021739142cecf6a8b0ba983998ce8ba25db7`; exact associated source-first and frozen-shadow runs #46876867864 and #46876867929 completed SUCCESS. It remains a Draft child of #1041 and is not on main. PR #1080 explicitly requires the #1042 source-first ancestry and descendants to be restacked on the exact historical-count parser changes before integration.
- PR #1082 HEAD `6ff39c8310977e39bf6b8f42d403b85a49bf6379` changes only `tests/test_serie_a_v2_current_form_forward_capture.py`. Exact run #47061725023 passed 424 tests on each of Python 3.11 and 3.12. It is current-form CLI regression coverage on the #1081 branch; it does **not** change main or repair the original-forward quote-first main CLI.

No merge, main update, source download, paid API call, Supabase write/DDL, target-outcome read, inference, production `.pkl` change, schedule change or other-agent setting change occurred while preparing this addendum.


## 2026-12-04 07:08 UTC — fresh source, quote, runtime and provider recheck

### Exact main and root hold
- Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`. The main copy of this document is still the older 2026-10-18 record; this addendum is on the existing documentation branch for PR #985 only.
- Root [PR #781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready for review / unmerged, HEAD `7c7d444de452ab2d0765001283d3a16ff60a1620`, base main. Its exact-head checks were re-read: 8/8 PR validations SUCCESS. Do not treat the hold as active on main until HUMAN-MERGE and a fresh-main post-merge audit.

### New scheduled main runtime evidence (read-only audit)
- Current-form source capture [run #47280968924](https://github.com/MaksimBlud/football-ai/actions/runs/47280968924) ran on main by schedule and completed SUCCESS. Exact job #144866182624 reported 19 tests passed, 130 completed rows for feature-input, 10 frozen old-season CSVs / 3,930 historical rows, 11 source files total, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid calls and zero Supabase writes. It produced public artifact #15815701278 (441,847 bytes, SHA-256 `e42a644c6006a9956bfb0c50e494016b6076e0fce4d2aae0cd3b9cc30efc82e6`). The artifact was not downloaded or inspected.
- Source-verified current-form forward [run #47281074621](https://github.com/MaksimBlud/football-ai/actions/runs/47281074621) completed SUCCESS and verified the parent source run and artifact ID/SHA. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero production/Supabase writes.
- These 130 feature-input rows are not prospective forecasts and do not satisfy the separate 30-event outcome-read gate. Because main is still public and the source provider's automated-use rights are uncleared, this run is evidence of the live-workflow blocker, not authorization to use the archive.

### Current pre-match quote inventory — Supabase SELECT only
A fresh aggregate selected only league/event identity and snapshot/persistence/kickoff timestamps from `public.odds_snapshots`; no odds values, scores or outcomes were selected. Across nine leagues: **3,966** snapshot rows, **327** distinct events and **3,915** strictly pre-kickoff rows. Every league has **0** upcoming events with a saved strictly pre-kickoff quote. Serie A remains 625 rows / 63 events / 620 strictly pre-kickoff rows; latest saved snapshot is 2026-10-13 14:48:53 UTC. A separate metadata-only query found no future fixture rows after 2026-12-04 in `public.matches`. No Supabase write or DDL occurred.

### Original V2 runtime PRs — exact heads re-read
- [PR #1085](https://github.com/MaksimBlud/football-ai/pull/1085): HEAD `4e973d87703f7d86ca9cda93c2dc64a3e9b6a238`, 7/7 exact-head PR checks SUCCESS. It pins the numerical dependency lock for the frozen shadow runtime.
- [PR #1086](https://github.com/MaksimBlud/football-ai/pull/1086): HEAD `463faf4efb0185ca177feb8239c989b8dbd7e4fb`, 7/7 exact-head PR checks SUCCESS. It hardens the original shadow validation workflow (pinned actions, read-only permissions, no credentials/publish/replay paths).
- Both remain OPEN / Ready for review / based on main / unmerged. #1085 and #1086 are separate workflow scopes; no merge was performed.

### Free-source recheck — Big Balls remains held
- Existing [PR #952](https://github.com/MaksimBlud/football-ai/pull/952) now contains a 2026-12-04 official-docs-only recheck and an updated offline archive gate. Current branch HEAD is `baee3594b75604f6446a7dd54291582bdb7d0b8f`; the dedicated source-audit workflow and push workflow passed. Six of seven PR workflows were SUCCESS at this addendum; Research PR Validation was still running, so do not claim full PR CI completion yet.
- Provider Terms permit private response storage and internal model training/evaluation/backtesting, while prohibiting raw-feed redistribution. However the same Serie A statistics endpoint is marked Free by OpenAPI, the Serie A endpoint registry and FAQ, but Edge in the dedicated page capability matrix. Free Serie A history is current-season-only; odds are paid and are not used.
- `FixtureTeamStatistics.stats_as_of` is a per-team last-written time, not first-observed or per-field correction time. The offline gate requires exact response-body SHA-256 and source kickoff < stats_as_of <= local receipt < quote snapshot < target kickoff. This proves project possession before the later quote, not upstream first observation.
- The Serie A page lists 4,679 finished matches across 13 seasons; the older public coverage snapshot lists 4,591 finished matches and 4,210 with team stats (91.7%), a difference of 88 not reconciled by public docs. The latest 2026/27 field-coverage snapshot is 110 finished matches as of 2026-11-29, labelled Pro/Ultra; current Free-plan per-fixture completeness after that date is unknown. Attribution names Football-Data.org generically, but no field-level upstream mapping or sublicense is verified.
- Decision remains `HOLD_NO_INTEGRATION`. No account/key, API request, source download, Supabase access, feature calculation, inference or protected target-outcome read occurred.

### Frozen model and evaluation state unchanged
- Original `MARKET_ANCHOR_1X2_V2`: 19 ordered features, 20×2 weights, 3,799 training rows, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- `active_lambda=0`; `shadow_lambda=1). Historical stability gate remains **FAILED**; prospective completed-event gate remains **0/30**. No independent Brier/LogLoss or superiority claim is available.
- No production `.pkl`, original weights, feature contract, main, Supabase, schedules or other-agent settings were changed. No paid calls, betting, promotion or merge occurred.


## 2026-12-04 19:45 UTC — future-row outcome parser gap, latest exact runtime and provider recheck

### Main parser finding — do not equate the report flag with parser isolation

Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`. Main `serie_a_v2_current_form_source_capture.py` blob is `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. Its current `validate_current_season_csv()` calls `pandas.read_csv(BytesIO(raw), low_memory=False)` for the whole 2026/27 CSV and then evaluates `frame["FTR"]` across all rows before filtering by date. This means future-row result fields can be parsed/accessed if present. A runtime report saying `target_outcomes_read=false` or `target_outcomes_scored=false` does not itself prove that future outcome columns were never parsed. This is a code-path finding only: no source CSV/artifact was downloaded or inspected, and no assertion is made that any populated future outcome was present in the scheduled run.

### Tested date-prefix parser fix exists, but is not on main

Open Draft source-first chain #1050 → #1051 → #1052 → #1053 changes current-form validation to:
- parse the CSV header and require Date before result/stat fields;
- scan each row only through its Date field;
- discard same-day/future row tails without passing them to `csv.reader`;
- fully parse only prior-day rows eligible as lagged feature inputs;
- retain raw bytes only for the separate source SHA/provenance archive;
- include mutation regressions showing future-row score/result/stat changes cannot alter the eligible feature frame.

Exact #1053 branch HEAD: `87820ab4ee6e63eac4be357e1e8049bdafc443ca`; current source-capture file blob: `ee97951c70d509266be16d58b0a5ed13f618da1e`.

Exact-head push and PR validations both succeeded:
- Original V2 Forward Source-First runs #46732465329 and #46732486562: **335 tests passed** on Python 3.12 and Python 3.11, with production `.pkl` diff guards passing.
- Frozen V2 Shadow runs #46732465390 and #46732486449: **315 tests passed** on Python 3.11 and Python 3.12, with production `.pkl` guards passing.

This chain is still Draft and not on main. #1054–#1060 add further strict date/count/identity validation and must be considered with their ancestry. The separate historical-before-quote validation chain #1079–#1083 also remains Draft. Do not merge a child independently or re-enable source capture before the complete parser/provenance chain and provider rights are reviewed.

### Latest exact-main V2 runtime logs (metadata/logs only)

- Original Forward #47380668615 on main: source attestation verified source artifact #15852862392 from parent run #47356815713 (10 pre-prospective CSVs / 3,800 historical results; SHA-256 verified). The forward step reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. Its own uploaded artifact is #15863387493 (1,460 bytes; digest `a76b18bb186a55c7c0ebed44edcef84c2c94753fcb9c2a24979d7cd751813249`).
- Current-Form Forward #47382211147 on main: source archive #15815701278 was verified (10 old-season CSVs / 3,930 historical rows, 130 current-season feature-input rows, 11 source files; candidate SHA unchanged). Latest source observation was `2026-12-04T06:24:22.920150Z`; it was fresh under the existing 24-hour source-age rule at verification. Nevertheless `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0 and production/Supabase writes 0. Artifact #15864967062 is 443,015 bytes (digest `86bf6fb28797c41ba288aa5397ac05d4fcfb17159a01431ac5be68ae59306b53`). No artifact was downloaded or opened.
- These are successful technical runs, not forecasts or model-quality evidence. Zero quotes means no real source-before-quote pair was exercised in either forward run.

### Latest read-only Supabase pre-match inventory

Aggregate SELECT from `public.odds_snapshots` selected only league/event identity and snapshot/persistence/kickoff timestamps. Across nine leagues: **3,966** snapshot rows, **327** distinct events, **3,915** strict pre-kickoff rows, and **0** future events with both `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`. No odds values, scores or outcomes were selected. No writes or DDL.

### Big Balls latest official-document recheck

The existing #952 branch now pins `research/source_rights/bigballs_upstream_rights_recheck_20261204.json` at blob `b12283d9c22aa9c1355533ee701bf9e8061461b7`. Decision remains `HOLD_NO_INTEGRATION`: statistics endpoint plan entitlement is internally inconsistent (Free vs Edge), current Free per-fixture completeness after 2026-11-29 is unknown, upstream field-level identity/sublicensing is not independently verified, and `stats_as_of` is a per-team last-written timestamp, not first-observed or per-field correction history. No account/key, API request, source download, Supabase access, feature calculation or inference was performed.

### Current root/child hold heads

- Root #781 remains open / Ready for review / unmerged at `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`, based on main. Its default-false live hold is not active on main until HUMAN-MERGE and a fresh-main audit.
- Child #1089 remains open / Ready for review / unmerged at `3764dde6ff5161561947d5e53a5953990cfaaa1d`, based on #781. Exact push and PR runs #47405184626 / #47405193003 both passed: 118 original-V2 regression tests, 42 rights/preflight tests, and the production `.pkl` diff guard. It does not replace the separate source-first capability/parser chains.
- The frozen candidate remains SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; historical stability remains FAILED and the protected prospective evaluation gate remains 0/30.

No main update, merge, workflow dispatch, provider request, artifact download/deletion, Supabase write/DDL, target-outcome read, model/weight/production artifact change, schedule change or other-agent setting change occurred while preparing this addendum.


## 2026-12-04 23:45 UTC — fresh original-forward order, exact CI, and metadata-only provenance audit

### Fresh main and current continuity state
- Re-read GitHub main: `40887ebb215730190d7a6c7a1693373ec4afcdfc`; latest main commit remains 2026-10-18. The main copy of `PROJECT_CONTINUITY.md` still ends at the 2026-10-18 entry. This addendum is appended only to the existing Draft documentation branch for [PR #985](https://github.com/MaksimBlud/football-ai/pull/985); no main update or merge.
- The frozen original candidate is unchanged: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered inputs, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; historical stability remains FAILED and prospective evaluation remains 0/30.

### Original forward on main is still quote-first
A fresh read of main `serie_a_v2_forward_capture.py` confirms this exact order in `main()`:
1. import/initialize `database.supabase`;
2. call `fetch_saved_upcoming_serie_a_quotes(...)`;
3. only then call `discover_archives(...)`;
4. pass quotes and archives to `prepare_forward_capture(...)`.

The main workflow `.github/workflows/serie-a-v2-forward-preview.yml` also exposes Supabase credentials at job environment scope. Therefore the original-forward source-before-quote requirement is **not yet satisfied on main**.

The existing source-first implementation is still branch-only: [PR #1042](https://github.com/MaksimBlud/football-ai/pull/1042), HEAD `be42021739142cecf6a8b0ba983998ce8ba25db7`, based on #1041. Its CLI requires the default-false live-access gate, provider-rights preflight and private-repository check; it discovers and verifies source archive/parent provenance before a lazy `fetch_quotes()` function imports/initializes Supabase. The standalone frozen-shadow CLI is retired in that branch. Exact associated source-first and shadow workflow runs #46876867864 and #46876867929 passed. #1042 remains Draft and is not on main.

### Current-form branch distinction
- Main `serie_a_v2_current_form_forward_capture.py` does discover and verify a source archive before creating a Supabase client, but then reads saved quotes unconditionally even when the source-verification result is missing/stale or there is no verified post-source quote-collector run.
- Draft [PR #1082](https://github.com/MaksimBlud/football-ai/pull/1082), HEAD `6ff39c8310977e39bf6b8f42d403b85a49bf6379`, adds the branch-local fail-closed skip: no quote-run discovery or Supabase quote read unless the source artifact and parent are verified and fresh and a qualifying post-source collector run exists. Its exact PR run #47061725023 passed. Child #1083 adds a separate historical date-token hardening; these are not main changes.

### Latest exact-main Original V2 runtime
- Original Forward [run #47380668615](https://github.com/MaksimBlud/football-ai/actions/runs/47380668615) completed SUCCESS on main. Its source-attestation step verified artifact #15852862392 from parent run #47356815713 (10 historical CSVs / 3,800 historical rows). The forward report had `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, paid calls 0 and Supabase writes 0. Uploaded output artifact #15863387493 is 1,460 bytes. This is source-attestation/runtime evidence, not a forecast.
- Current-Form Forward [run #47382211147](https://github.com/MaksimBlud/football-ai/actions/runs/47382211147) completed SUCCESS. It verified current-form source artifact #15815701278 (SHA-256 `e42a644c6006a9956bfb0c50e494016b6076e0fce4d2aae0cd3b9cc30efc82e6`), containing 10 historical CSVs / 3,930 historical rows plus 130 current-season lagged input rows (11 source files total). It nevertheless reported `quotes_seen=0` and `v2_current_form_shadow_captured=0`; target outcomes were neither read nor scored. Output artifact #15864967062 is 443,015 bytes.
- The later scheduled Serie A Live Cycle [run #47386902934](https://github.com/MaksimBlud/football-ai/actions/runs/47386902934) failed at its single `Run durable Serie A live cycle` step after the MARKET_ONLY safety step passed. The connector exposed step conclusions but not the failing step log, so the cause is **unresolved** and is not attributed to V2 or to a provider failure.

### Read-only Supabase provenance snapshot
Only aggregate metadata was selected; no odds values, scores, result fields, settlement data or target outcomes were read.
- `public.odds_snapshots`: 3,966 rows / 327 event IDs / 3,915 rows with both snapshot and persistence timestamps strictly before kickoff; 0 future events with a strictly pre-kickoff saved quote. Serie A: 625 rows / 63 event IDs / 620 strictly pre-kickoff rows; latest snapshot 2026-10-13 14:48:53 UTC.
- `public.league_finished_results`, Serie A season `2026-2027`: 133 distinct fixture metadata rows, 2026-08-22 through 2026-11-30; `source_updated_at_utc` is NULL on 133/133 rows, while `persisted_at_utc` is populated on all 133. This table-level metadata does not prove upstream first-observation time; a separately archived raw source response, receipt time and SHA are still required.

### Exact open-PR checks re-read
- Root [#781](https://github.com/MaksimBlud/football-ai/pull/781): OPEN / Ready / unmerged, HEAD `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`; 9/9 exact-head checks SUCCESS. Its default-false live hold is not active on main until HUMAN-MERGE and a fresh-main audit.
- Child [#1089](https://github.com/MaksimBlud/football-ai/pull/1089): OPEN / Ready / unmerged, HEAD `3764dde6ff5161561947d5e53a5953990cfaaa1d`; 2/2 exact-head checks SUCCESS. It remains dependent on #781.
- [#1087](https://github.com/MaksimBlud/football-ai/pull/1087): 2/2 exact-head guard checks SUCCESS at `8f3c23af5b32858238cc498bc431da33ace009a7`; child [#1090](https://github.com/MaksimBlud/football-ai/pull/1090) has 2/2 exact-head Python-matrix checks SUCCESS at `ae795077ba1a6eb2023b58c9d88e4aa7d1ebfba5`. #1090 explicitly adds `main` to the recovery pickle-guard workflow's PR target branches while retaining the #781 branch target. Both remain open; #1090 must follow #1087.
- [#1083](https://github.com/MaksimBlud/football-ai/pull/1083): current exact HEAD `ab0777ffd6b5200bef849ff9bd39db7582738d4c`; 4/4 push+PR matrix checks SUCCESS across Python 3.11/3.12. Its actual scope is strict canonical ASCII `DD/MM/YY` or `DD/MM/YYYY` tokens in the historical feature manifest, with regressions for unpadded/invalid-width dates. It is not the current-form CSV future-tail parser fix.
- [#1088](https://github.com/MaksimBlud/football-ai/pull/1088): 2/2 exact-head targeted checks SUCCESS at `756f0a602f9f889da025efbaa516ad57b4fe4d27`; it remains Draft and addresses persistence-before-kickoff evidence for the 30-event evaluator.
- Existing docs PR [#985](https://github.com/MaksimBlud/football-ai/pull/985) was at HEAD `fae5189f98ef8af71d170ea038722d8af0c66a93` with 7/7 exact-head checks SUCCESS before this addendum. Its new commit must receive its own exact-head checks before the documentation update is treated as verified.

### Binding interpretation
- No new saved future quotes exist; no prospective V2 forecast was captured. The 30-event target-outcome gate remains CLOSED at 0/30. No Brier/LogLoss or superiority claim is available.
- Provider rights/private-storage clearance and HUMAN-MERGE remain blockers. No source download/API request, paid request, Supabase write/DDL, target-outcome read, production `.pkl` change, model/weight/feature-contract change, merge, main update, schedule change or other-agent setting change occurred in this iteration.


## 2026-12-05 17:49 UTC — fresh main, current-form runtime, strict pre-match inventory and evaluator-gate audit

### Fresh main and frozen candidate
- Fresh GitHub main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; main `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and still begins with the 2026-10-18 record. This addendum is confined to this existing documentation PR branch.
- Main candidate JSON blob remains `ac1303f6b096664983fbf52443bd0a381b23ba21`; frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability FAILED. No model file or weights changed.

### Fresh exact-main Original V2 runtime
- Original Forward [run #47545421808](https://github.com/MaksimBlud/football-ai/actions/runs/47545421808), main SHA above, completed SUCCESS on 2026-12-05 17:02 UTC. Its exact job passed **71 tests**. Real source attestation verified source artifact #15939378827 from successful parent run #47536656272: 10 pre-prospective CSVs / 3,800 historical results / SHA verified. Forward step reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `eligible_for_frozen_prospective_cohort=false`, no paid calls and no Supabase writes. Output artifact #15942998905 is 1,459 bytes, ZIP SHA-256 `d061728178ba284fb886ada2a28e235d89f743d3bf2bd7ebcfc0a0a431411030`. This is source-attestation evidence only, not a forecast.
- Current-Form Forward [run #47546615447](https://github.com/MaksimBlud/football-ai/actions/runs/47546615447), main SHA above, completed SUCCESS on 2026-12-05 17:14 UTC. Its exact job passed **53 tests**. It verified current-form source artifact #15937568374, SHA-256 `0b0b152b8918abe2cb60c09f11ccb6c47df6cddec2c593700bf526ef1ab84aa3`, from source parent run #47532223522. Source observation: 14:45:09.053585 UTC; artifact creation: 14:45:10 UTC; parent completion: 14:45:13 UTC. The archive contained 10 old-season CSVs / 3,800 rows plus 130 current-season lagged rows (11 files / 3,930 combined rows); feature-input gate count 130. The forward run verified the archive at 17:14:31 UTC, but reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, all block counters zero, target outcomes neither read nor scored, zero paid calls and zero writes. Its public Actions artifact #15943158881 is 443,030 bytes, SHA-256 `30c74049cb65f76a48d53704eaf701d1d7dde99c389af7345d09efcfde62a2cd`. The upload log says two files were uploaded, including the report and source ZIP(s); no artifact was downloaded or opened in this audit.
- The current-form source archive and forward artifact were uploaded while the repository is public. This is a material confidentiality/provider-rights blocker, not permission to continue capture. Main workflows still lack the root hold; #781/#1089 must be manually integrated before any further live access. Existing public artifacts were not deleted and repository visibility was not changed.

### Strict pre-match Supabase inventory — SELECT only
- The aggregate now requires **both** `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`. Across nine leagues: **3,915** strictly pre-kickoff snapshots / **327** unique events. Serie A: **620** snapshots / **63** events; latest strictly pre-kickoff snapshot remains **2026-10-13 14:48:53.042620 UTC**.
- A separate query restricted to `commence_time_utc > now()` with the same two strict pre-match conditions returned **zero upcoming events and zero snapshots** across all leagues. Only league, event identity and timestamps were used; no odds values, scores, settlement fields or target outcomes were selected. No writes or DDL.

### Source-before-quote status on main versus the existing branch
- Main `serie_a_v2_forward_capture.py` still calls `fetch_saved_upcoming_serie_a_quotes` before `discover_archives`; original Forward is still quote-first on main. Main current-form forward verifies the latest source archive first, but still discovers/reads saved quotes without first requiring a qualifying successful post-source quote-collector job.
- Existing Draft [#1042](https://github.com/MaksimBlud/football-ai/pull/1042), HEAD `be42021739142cecf6a8b0ba983998ce8ba25db7`, adds the internal source-first capability: rights/private-repository/source-parent/ZIP checks precede a lazy Supabase quote reader; current-form quote reads are skipped unless a verified fresh source and successful post-source collector job exist. Exact associated PR runs #46876867864 and #46876867929 and push runs #46876855625 and #46876855679 completed SUCCESS. It remains a Draft child of #1041, not main; do not merge it independently of its ancestry.

### Outcome-gate and scientific evaluator audit
- Main current-form policy blob `394a426c7ced81e27e12de61087a349bb972b612` keeps two distinct gates: **30 completed primary fixtures** for lagged feature-source input, and separately **30 eligible prospective forecasts that have completed** before any target-outcome read. The 130 source metadata rows satisfy only the feature-input gate, not the prospective evaluation gate.
- Draft evaluator chain #1088 → #1093 pins the original candidate, `active_lambda=0`, `shadow_residual_lambda=1`, and a lazy exact-outcome loader. The separate market-only diagnostic is the path aligned with the user's V2-versus-market request: after 30 unique eligible completed prospective fixtures it compares de-vigged market and frozen V2 lambda-1 shadow on multiclass Brier and LogLoss; its bootstrap is descriptive only and it emits no review signal or promotion. The full three-way evaluator remains blocked because its frozen incumbent reference is not pinned. Do not revive the old XGBoost model to fill that gap.
- [#1093](https://github.com/MaksimBlud/football-ai/pull/1093) remains Draft on #1088, HEAD `af8a92836726c2b9de2f312fb44976c4ac717930`; its workflow sets live access false, removes Supabase secrets from job-level scope and gates the live evaluator step. Exact Research PR and push validations #47527863447 / #47527841988 completed SUCCESS. No evaluator or target-outcome run was executed.

### Manual integration boundary and next safe sequence
- Root [#781](https://github.com/MaksimBlud/football-ai/pull/781) remains OPEN / Ready / unmerged, HEAD `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`, base main. Eight PR validation workflows and the exact push workflow completed SUCCESS. It default-denies live source/quote access and gates raw artifact upload.
- Child [#1089](https://github.com/MaksimBlud/football-ai/pull/1089) remains OPEN / Ready / unmerged, HEAD `3764dde6ff5161561947d5e53a5953990cfaaa1d`, based on #781. Its exact PR and push workflows completed SUCCESS; it adds provider-rights/private-storage preflight before any re-enabled live access.
- Main remains public and unchanged. HUMAN-MERGE only. After manual integration of #781 then #1089, re-read fresh main and prove the workflows are default-denied before considering any provider/source reactivation. Keep #1040–#1042 source-first ancestry separate and restack only after its parents are resolved.
- No provider request/download, paid odds request, target-outcome read, inference, training/refit, production `.pkl` change, Supabase write/DDL, main update, merge, schedule change or other-agent setting change occurred while preparing this addendum.


## 2026-12-05 — STRICT_PERSISTED_QUOTE_CHRONOLOGY_MAIN_RESTACK, PR #1094

- Fresh main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`; the continuity file on main is still the older 2026-10-18 version. This addendum is on the existing documentation PR #985 only; main was not changed.
- A fresh code-path audit found that main `serie_a_v2_frozen_shadow_preview.py` omitted Supabase `created_at` from `MARKET_KEYS` and from the shared `fetch_saved_upcoming_serie_a_quotes()` projection. The original and current-form forward paths therefore could not independently prove that a saved row was persisted strictly after its declared `snapshot_time_utc` and before kickoff. A backdated snapshot timestamp alone is not proof of persistence chronology.
- Open #1020–#1025 already contain related work, but the strict-time branch is **122 commits ahead of main** and includes a long parent chain. To avoid pulling that unrelated ancestry into the review, [PR #1094](https://github.com/MaksimBlud/football-ai/pull/1094) is a minimal main-based restack: 9 files, 8 commits, only the shared V2 quote reader, original/current-form forward validation, frozen shadow preview, and focused synthetic tests.
- Exact PR head: `56fac42ff1da6d8cb9babbae769644d52b7f43ab`; base main: `40887ebb215730190d7a6c7a1693373ec4afcdfc`. Exact-head CI: **7/7 SUCCESS**, including [Serie A Frozen V2 Shadow Tests](https://github.com/MaksimBlud/football-ai/actions/runs/47556902677), with **101 passed**. The production-artifact guard passed; no `.pkl` or frozen candidate JSON/model file changed. PR #1094 is Ready for Review, **not merged**; HUMAN-MERGE only.
- The new guard requires `snapshot_time_utc < created_at < commence_time_utc` and `created_at <= capture_clock` in the shared saved-quote reader and repeats the checks in the direct original-forward and current-form paths. It does not change the original 19 features, weights, imputer/scaler, candidate SHA, `active_lambda=0`, `shadow_lambda=1`, cohort/gate rules, or evaluation thresholds.
- This is a data-integrity fix, not a model-quality result. Supabase still has no future event with a strictly pre-kickoff quote; the latest Serie A strictly pre-kickoff snapshot remains 2026-10-13 14:48:53.042620 UTC. The latest main current-form forward run #47546615447 saw zero quotes and captured zero V2 shadows. No target outcomes were read or scored.
- Root live-access hold #781 and provider/private-storage child #1089 remain the manual integration boundary. No provider/API request, artifact download, paid request, Supabase write/DDL, target-outcome read, model refit, production artifact change, main update, merge, schedule change, or other-agent setting change occurred in this iteration.


## 2026-12-06 — fresh-main, exact-head CI and read-only pre-kickoff recheck

### Fresh main and live-access boundary

- Repository default branch remains `main` at `40887ebb215730190d7a6c7a1693373ec4afcdfc` (commit 2026-10-18 08:20:05 UTC). Repository visibility is still public; GitHub reports the main branch as unprotected. No main update or repository-setting change was made.
- Main `PROJECT_CONTINUITY.md` is still blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and begins with the 2026-10-18 entry. This addendum is on existing documentation PR #985 only.
- Main `.github/workflows/serie-a-v2-forward-preview.yml` is still live-capable: it has `workflow_dispatch`, the existing 08:08 UTC schedule, the restricted successful `Serie A Odds Snapshots` workflow_run trigger, job-scoped Supabase secrets, and artifact upload. It still uses mutable action tags. Root hold #781 is not merged, so its branch-local default-deny and pinned-action protections are not yet on main. Do not infer that the main workflow is held merely because #781 passes CI. Do not alter the existing schedule.

### Latest real main-branch V2 runtime evidence

- Original V2 forward [run #47545421808](https://github.com/MaksimBlud/football-ai/actions/runs/47545421808), 2026-12-05 17:01:53 UTC, exact main SHA above: job SUCCESS; **71 tests passed**. Real GitHub source attestation reported `source_archive_sha256_verified=true`, source artifact `15939378827`, parent source run `47536656272`, 10 pre-prospective source CSVs and 3,800 historical results. Its artifact ZIP SHA-256 was `d061728178ba284fb886ada2a28e235d89f743d3bf2bd7ebcfc0a0a431411030`. Forward output: `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `supabase_writes=0`, `paid_provider_calls=0`, `no_bet=true`.
- Current-form source [run #47532223522](https://github.com/MaksimBlud/football-ai/actions/runs/47532223522), 2026-12-05 14:44:30 UTC: job SUCCESS; **19 tests passed**; 130 completed prior-day metadata rows passed the feature-input gate; 10 frozen old-season CSVs plus current source (11 files total); source artifact `15937568374`; SHA-256 `0b0b152b8918abe2cb60c09f11ccb6c47df6cddec2c593700bf526ef1ab84aa3`. Candidate SHA remained `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- **Provider-rights incident / live hold not yet on main:** that scheduled source-capture run did in fact fetch and archive the Football-Data CSVs while the repository remained public. The contemporaneous provider-rights audit on open PR #1089 (not yet on main) classifies automated capture and frozen inference as unauthorized pending provider clarification. This is a historical runtime fact, not authorization or permission to reuse/publish those bytes. The resulting artifact must not be treated as private or rights-cleared. Root hold #781 must reach main before any further scheduled source capture/forward access; do not alter the existing schedule as a workaround.
- Latest current-form forward [run #47546615447](https://github.com/MaksimBlud/football-ai/actions/runs/47546615447), 2026-12-05 17:13:57 UTC: job SUCCESS; **53 tests passed**; independently verified the source artifact and successful parent run #47532223522 (completed 14:45:13 UTC), 130 current-season history rows and 3,930 combined historical rows. It saw **0 saved quotes** and captured **0** V2 current-form shadows. `target_outcomes_read=false`, `target_outcomes_scored=false`, `supabase_writes=0`, `paid_provider_calls=0`. Forward artifact ZIP SHA-256: `30c74049cb65f76a48d53704eaf701d1d7dde99c389af7345d09efcfde62a2cd`.
- These runs prove source archive/parent/SHA attestation and safe no-quote behavior, not a prospective model forecast or model-quality result.

### Read-only saved-odds metadata

A read-only aggregate on `public.odds_snapshots` selected no odds values and no match-result fields, restricted to Serie A rows satisfying the strict pre-kickoff chronology `snapshot_time_utc < created_at < commence_time_utc`:

- 620 strictly pre-kickoff snapshots across 63 unique events.
- 0 strictly pre-kickoff snapshots for future kickoffs; 0 future events with such a snapshot.
- Latest strictly pre-kickoff snapshot: 2026-10-13 14:48:53.042620 UTC.

No saved future quote is currently available for a new original-V2 shadow capture. No target outcomes were queried.

### Exact-head PR/CI state

- Root [#781](https://github.com/MaksimBlud/football-ai/pull/781): HEAD `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`, ready for review, unmerged; eight exact-head PR validation workflows plus exact-head push shadow validation succeeded. It sets live access false and gates live source/quote access and raw artifact upload. It does not change the schedule.
- Child [#1089](https://github.com/MaksimBlud/football-ai/pull/1089): HEAD `3764dde6ff5161561947d5e53a5953990cfaaa1d`, ready for review, unmerged; exact-head PR and push shadow validations succeeded. It adds separate provider-rights and private-storage preflight; it must follow #781.
- [#1092](https://github.com/MaksimBlud/football-ai/pull/1092): HEAD `92212a5ffd1846a6ea014ca74674f992d0dd42d8`, ready for review, exact-head PR validation **7/7 SUCCESS**. It requires real UTC offsets in original source clocks.
- [#1094](https://github.com/MaksimBlud/football-ai/pull/1094): HEAD `56fac42ff1da6d8cb9babbae769644d52b7f43ab`, ready for review, exact-head PR validation **7/7 SUCCESS**. It requires `snapshot_time_utc < created_at < kickoff` and capture-clock validity in the shared saved-quote reader.
- Draft child [#1097](https://github.com/MaksimBlud/football-ai/pull/1097): HEAD `98251446103ae23b3838fc0b471f7df0d0f2a310`, exact-head push shadow tests **101 passed**; parent #1092. It reconciles complete fixture identity sets rather than counts alone.
- Draft child [#1096](https://github.com/MaksimBlud/football-ai/pull/1096): HEAD `254747912bbb5be3bf6eb2cb83cd3db3e038025b`, exact-head push shadow tests **105 passed**; parent #1094. It adds bounded keyset pagination for saved quotes.
- Draft child [#1095](https://github.com/MaksimBlud/football-ai/pull/1095): HEAD `64a63e984683489d204f9f3eac53d7657e5255de`, exact-head runtime-lock validation **3 passed** plus production `.pkl` diff guard; parent #1089.
- Draft [#1016](https://github.com/MaksimBlud/football-ai/pull/1016): HEAD `a73d5e043f9728850a5807970b1ccd10cb12ddb3`; exact-head provider-rights audit push and PR validations succeeded. API-Football remains HOLD pending written permission for betting-related use and upstream data rights.
- Draft [#1093](https://github.com/MaksimBlud/football-ai/pull/1093): HEAD `af8a92836726c2b9de2f312fb44976c4ac717930`; its Research PR validation succeeded. The prospective evaluator live step and metrics upload are default-denied. It is stacked on #1088/#701 and must be reconciled with the root hold/source-first ancestry before any evaluator activation. No evaluator or target-outcome run was executed.
- Source audits #952 (Big Balls), #973 (PitchAPI), #1026 (5DollarFootballAPI), #1084 (Highlightly), and #1091 (Open-Matchday) remain non-integrated HOLDs for unresolved rights, field parity, timing, or prohibited-use conditions. None authorizes automated capture or frozen inference.

### Frozen model and scientific boundary

- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered inputs and the 20×2 original weight matrix remain unchanged.
- `active_lambda=0` remains the market path; `shadow_lambda=1` remains research-only. Historical stability gate remains FAILED. No qualifying prospective completed primary cohort of 30 has been established; the evaluation gate remains CLOSED.
- No new Brier or LogLoss result exists. No superiority over market is claimed. No protected 2026/27 target outcomes were read or scored.

HUMAN-MERGE only. No PR was merged; main, Supabase data/schema, production `.pkl`, schedules, other-agent settings, original V2 weights/features, or evaluation gates were changed. No provider request/download, paid The Odds API call, inference, training/refit, bet, publication, or promotion occurred.

## 2026-12-06 — original MARKET_ANCHOR_1X2_V2 source-first and evaluator restack

### Current main and continuity state

- Main remains `40887ebb215730190d7a6c7a1693373ec4afcdfc`.
- Main's `PROJECT_CONTINUITY.md` remains the older blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this update is on the existing continuity PR only, not main.
- Root live-access hold #781 is open, non-Draft, mergeable, exact HEAD `d8bfd3d4eaf4dbd45619fea95248120e5087c55d`; push CI plus eight PR checks are SUCCESS (9/9).
- Provider-rights/private-storage PR #1089 is open, non-Draft, mergeable, exact HEAD `3764dde6ff5161561947d5e53a5953990cfaaa1d`; exact push and PR checks SUCCESS (2/2). It depends on #781.
- Neither PR has been merged. Main still contains the prior live-capable scheduled source workflows until the owner manually integrates #781.

### Current source-first dependency chain

The latest #1100 head moved to `e6a04d965bf122f554dc83d2f0586c295f2f081d`. All downstream restacks were updated to include it; no PR was merged.

| PR | Current exact HEAD | Exact-head CI evidence | State |
|---|---|---|---|
| #1095 | `64a63e98...` | 2/2 | Draft |
| #1098 | `02a267e5...` | 264 tests | Draft |
| #1099 | `33cadb66...` | 273 tests | Draft |
| #1100 | `e6a04d96...` | Source-first 304 tests; shadow 259 + 42 rights tests; .pkl guard PASS | Draft |
| #1101 | `5ff44f87bd97ec624696f87484aded49d3160ee1` | Source-first 313; shadow 268 + 42 rights; .pkl guard PASS | Draft |
| #1102 | `5d03fe5bbac578c1632afd8a82ac198c7b2db1c5` | Source-first 319; shadow 274 + 42 rights; .pkl guard PASS | Draft |
| #1103 | `f571e5a07d8913df20651a0673595de8d2db1e22` | Prospective evaluator restack 278 tests; .pkl guard PASS | Draft |

Dependency order: #781 → #1089 → #1095 → #1098 → #1099 → #1100 → #1101 → #1102 → #1103. All child PRs are mergeable but must be integrated in order. HUMAN-MERGE only.

### What the restacks now enforce

- #1100 pins the latest original source workflow/script and carries the shared source-only budget guard.
- #1101 replaces a single capped odds_snapshots query with descending primary-key keyset pages (500 rows; 10,000-row fail-closed bound), preserving #1098's internal source-first capability, provider-rights, private-repository and strict snapshot < persisted < kickoff checks.
- #1102 reads only match_date/home_team/away_team metadata, requires exact identity-set equality with the current-season CSV, and fails before downloading historical CSVs when the sets differ. It records sorted identity-only fixtures plus count/SHA and re-verifies them on archive load. The verified source identity set is exposed in memory for evaluator freshness checks.
- #1103 restacks the 30-primary-completed-prospective-event evaluator onto that source identity contract. Its completed-fixture preflight reads only identity metadata; the lazy target-outcome loader is called only after the 30-event gate and source preflight pass. The workflow is default-denied, main-only, non-push, has no schedule, uses the pinned Python lock, and scopes Supabase/GitHub credentials only to the gated step.
- Original #1096 pagination, #1097 identity reconciliation, and #1093 evaluator branches should not be merged standalone; their compatible functionality is restacked in #1101, #1102 and #1103 respectively.

### Current evidence and scientific status

- Original frozen candidate SHA-256 remains `a9d5abc2...626ade6`; 19-feature order and original 20×2 weights remain unchanged; `active_lambda=0` remains the market and `shadow_lambda=1` remains research-only.
- Historical stability gate remains FAILED. No refit, threshold tuning, incumbent substitution or production promotion.
- The last read-only odds_snapshots aggregate: 3,966 rows, 3,915 satisfying snapshot_time_utc < created_at < commence_time_utc, 327 distinct events, zero future events with eligible quotes. Latest eligible persisted quote remains 2026-10-13 14:48:53 UTC.
- The last metadata-only current-form comparison observed 133 finished-result identities versus 130 current CSV rows. No fresh CSV comparison was made because provider rights remain unresolved. #1102 now fails closed on any exact-set mismatch before historical source downloads.
- The Football-Data rights manifest still denies automated source capture and frozen inference; provider-issued AI inference authorization is absent. The source capture and evaluator therefore remain blocked. No live source request or live inference was performed.
- Prospective evaluation gate remains 0/30. Brier and LogLoss are not calculated; no superiority claim versus market is supported. The full incumbent comparison remains blocked while `FROZEN_INCUMBENT_REFERENCE` is unpinned; the market-only diagnostic remains research-only after the 30-event gate.
- No protected 2026/27 target outcomes were read.

### Supabase and security

- Read-only odds_snapshots aggregate only; no quote values, scores or settlement fields selected.
- No Supabase writes or DDL.
- Security Advisor still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. These are separate application-security remediation items; do not enable RLS without designing policies first.
- RLS remains enabled on the odds_snapshots and league_finished_results tables used by the V2 metadata/quote checks.

### Safety confirmation

No main change, PR merge, production .pkl change, Supabase write/DDL, paid provider request, The Odds API call, schedule modification, bet, auto-promotion, target-outcome read, or other-agent setting change occurred in this iteration. All new CI evidence is synthetic/offline.



## Scheduled current-form capture audit — 2026-12-08 17:15 UTC

A fresh scheduled run on the still-unmodified main was inspected from its exact job log and artifact metadata:

- Main SHA: `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Workflow run: [Serie A V2 Current-Form Source Capture #48115920737](https://github.com/MaksimBlud/football-ai/actions/runs/48115920737), completed SUCCESS.
- The job executed `python serie_a_v2_current_form_source_capture.py` and uploaded artifact `serie-a-v2-current-form-source-capture`, ID `16193766261`, 443,068 bytes, ZIP SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef85080bf369`.
- Runtime summary: candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 140 completed primary events; feature-input gate passed; 10 historical-season files plus one current-season file (11 source files total); `paid_provider_calls=0`; `supabase_writes=0`; `target_outcomes_scored=false`.
- This is a current-form feature-source archive, not a quote snapshot, not a forecast, and not a model-quality result. The 140 completed fixtures passed the separate feature-input gate for lagged features; the distinct prospective evaluation gate remains 0/30. No Brier/LogLoss result is produced.
- The run's successful status does not establish provider permission. The current main workflow still has the daily schedule and executes the capture command without the unmerged default-deny hold. The source-rights manifest on the #1128 chain explicitly denies automated capture and inference pending provider-issued authorization; it is not present on main. Therefore this run is recorded as a rights-control incident/blocker, not as permission to repeat capture or use the archive for inference.
- Root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the required default-deny hold on all six live/source/recovery workflows. Its exact head `2ad94f559a4e43a65379d9857d7c625e6908bf6f` has 8/8 successful PR-event runs, but it is not merged. HUMAN-MERGE remains required.

Fresh SELECT-only metadata (no score/result/odds-value columns):

- `league_finished_results`, `SERIE_A`, season `2026-2027`: 143 rows through 2026-12-07; 132 missing `source`, 132 missing `source_competition`, and all 143 missing `source_updated_at_utc`; latest persistence `2026-12-08 01:49:17.161745+00`.
- `odds_snapshots`, `SERIE_A`: 625 snapshots / 63 events / 620 strict pre-match snapshots / 0 future events with a strict pre-match snapshot. Latest strict pre-match snapshot remains `2026-10-13 14:48:53.04262+00`.
- Strict quote chronology remains `snapshot_time_utc < created_at < commence_time_utc`.

No new source request was made by this audit; no artifact was downloaded or opened. The source capture was not repeated, no quote or prospective target-outcome scoring was performed, and no Supabase write/DDL, model/weight/lambda change, production artifact change, main update, merge, or schedule change occurred.


## OpenLigaDB feature-coverage audit — 2026-12-08

A zero-request review of the provider's current official license, API terms and OpenAPI schema was completed. No API endpoint was called and no data was downloaded.

- Data licence: Open Database License (ODbL) 1.0; free use including commercial use is permitted with attribution and share-alike obligations for redistributed modified databases: https://www.openligadb.de/en/license.
- API access: currently free and unauthenticated; official API documentation requests restrained polling, recommends using `getlastchangedate`, caching, and only a few full-data requests per day outside live matches: https://www.openligadb.de/en/terms-of-use and https://api.openligadb.de/index.html.
- Official OpenAPI `Match` schema includes fixture date/time, league, teams, last-update timestamp, match-finished flag, match results and goal events. It does **not** expose per-match corners, yellow cards, red cards or shots. Separately, the official licence page states that no public change history or immutable historical snapshots are available. See https://api.openligadb.de/swagger/v1/swagger.json (Match schema) and https://www.openligadb.de/en/license.
- The original frozen candidate remains 19 features: points, goals for/against, corners for/against, yellow cards and red cards over the frozen rolling/venue windows. The current V2 source contract requires `HC`, `AC`, `HY`, `AY`, `HR`, `AR` alongside results. OpenLigaDB therefore cannot supply the complete frozen feature vector and cannot replace the Football-Data statistical source. It may be a fixture/result metadata source only, subject to a separate coverage/provenance check; no integration is proposed.
- Provider data is community-entered with no editorial review or accuracy/completeness warranty; league/season coverage is selective. The official licence page says there is no public change history or immutable historical state. Those limitations prevent source-before-quote reconstruction from the current API alone.

Decision: `REJECT_FOR_FROZEN_V2_FEATURE_INGESTION`; keep no integration, no inference, and no use as a substitute for missing corners/cards. The ODbL licence is a useful rights improvement over Football-Data's unresolved AI/source-capture scope, but it does not cure the feature-coverage or immutable-provenance gaps.

The 19-feature order, candidate SHA-256, 20×2 weights, scaler/imputer, training fingerprint, `active_lambda=0`, `shadow_lambda=1`, source-before-quote contract and prospective evaluation gate remain unchanged.
