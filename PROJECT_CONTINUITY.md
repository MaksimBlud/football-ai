## 2026-12-13 22:03 UTC — exact source-job and persisted-quote chronology gaps on current main

A second source-before-quote audit was performed against the current main original-forward reader; no saved target outcomes or artifact bytes were opened.

### Current main code evidence
- `serie_a_v2_forward_capture.py` main blob: `5db02cbd1367ed25b994b152acf371421859a014`.
- `verify_source_run()` reads the parent workflow-run JSON and treats `updated_at` as `run_completed_at_utc`; it does not fetch the run's jobs collection, select the unique `free-diagnostic` source job, or attest that job's exact `started_at/completed_at` interval and workflow YAML blob.
- `fetch_saved_upcoming_serie_a_quotes()` currently selects/uses `snapshot_time_utc` and `commence_time_utc`; current main does not independently require persisted `created_at` to satisfy `snapshot_time_utc < created_at < commence_time_utc` and `created_at <= capture_clock`.
- Thus current main's original forward path is not yet a complete source-job-before-quote + persisted-row chronology proof, even though its artifact SHA checks and synthetic tests pass.

### Existing fixes — do not duplicate
- Direct-main [#1094](https://github.com/MaksimBlud/football-ai/pull/1094), exact HEAD `bf9a7308bf85a7074246c60c0b523b9e68eec107`, is non-Draft and has 7/7 exact-head validations SUCCESS. It adds `created_at` to the exact read-only projection and requires strict persisted-before-kickoff/capture chronology in all relevant readers. Its own audit records 625 Serie A quote rows, 620 strict rows and 5 persisted at/after kickoff; `service_role` can still technically modify `created_at`, so this is not cryptographic immutability.
- Draft [#1098](https://github.com/MaksimBlud/football-ai/pull/1098), exact HEAD `02a267e5f96af394cff98b9eaa288332a9aff441`, already implements the stronger original source-first orchestration: exact source workflow YAML blob, source run and unique source job, exact job start/completion, artifact identity/SHA, exact manual quote workflow/job window, canonical quote-row SHA, rights/private-storage preflight, and internal capabilities before DB/source access. Its offline validation #47607007177 reports 264 tests and production-`.pkl` guard SUCCESS.
- #1098 is not merge-ready: it is Draft on the older #1095 → #1089 → #781 ancestry, and its body explicitly requires reconciling #1094/#1096 quote-reader changes. Do not duplicate its implementation or merge it ahead of the root hold and quote-reader reconciliation.
- Root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the current direct-main default-deny restack; its exact HEAD is `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, 8/8 checks SUCCESS. HUMAN-MERGE only.

### Current real-data implication
- The latest original-forward main run remains #49043014583 (Dec 12); the Dec 13 schedule-run query found no newer original-forward run.
- Latest free real-quote diagnostic #49165667636 produced a source artifact after all currently saved strict quotes; the newest strict Serie A saved snapshot remains 2026-10-13 14:48:53 UTC. The read-only Supabase aggregate at 2026-12-13 21:56:13 UTC still showed 0 strict future-event quotes.
- No quote can be newly admitted or scientifically scored from the present ledger. Do not dispatch another no-op forward run.

No merge, main change, Supabase write/DDL, paid request, target-outcome read, production artifact change, model/feature/weight/lambda/gate change, schedule edit, or other-agent setting change occurred.


## 2026-12-13 21:56 UTC — current-form archive embargo audit, fresh original-forward check, and read-only pre-match state

This addendum covers only the original `MARKET_ANCHOR_1X2_V2`. It records the current main/runtime state and does not authorize use of the current-form artifacts below.

### Fresh main and frozen contract
- GitHub `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` main blob: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Current-form source-capture script blob on main: `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`; workflow blob: `9722416862b42d55ff7181003353c39620f23cf2`.
- Original forward workflow blob: `48ce3b0d8e31c4cf293b94500e9c320047311467`.
- Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered inputs, 20×2 weights, 3,799 training rows through 2026-06-30, unchanged scaler/imputer, `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED. No refit or parameter change.

### New main Actions evidence (metadata and job steps only; artifacts unopened)
- Current-form Source Capture [run #49159555865](https://github.com/MaksimBlud/football-ai/actions/runs/49159555865) on main completed SUCCESS at 2026-12-13 20:27:14 UTC. Job steps 1–7 all SUCCESS. Artifact ID `16695372223`, 443,073 bytes, GitHub digest `sha256:fb1168e4a7383fabb937ed1064990e5eff571f8787d58d31c203ac5998ba2cbf`, created 20:27:10 UTC.
- Current-Form Forward-Only [run #49159665996](https://github.com/MaksimBlud/football-ai/actions/runs/49159665996) completed SUCCESS at 20:27:58 UTC. Job steps, including source-integrity/no-outcome tests and read-only shadow step, report SUCCESS. Artifact ID `16695093942`, 444,238 bytes, digest `sha256:1398e9bdec52742960ec1b3a3a67e529a5bdd0f306d75eabaa96fc0ef2c4a0bd`, created 20:27:53 UTC.
- Free Real-Quote Diagnostic [run #49165667636](https://github.com/MaksimBlud/football-ai/actions/runs/49165667636) completed SUCCESS at 21:24:06 UTC. Offline tests, no-paid-credential check, public-source/SHA diagnostic, and artifact steps report SUCCESS. Artifact ID `16698320290`, 425,071 bytes, digest `sha256:8522416d782deea064098ebed439b7b7d154f13abb569cb93abfc5bd5711562b`.
- Original Forward-Only remains at [run #49043014583](https://github.com/MaksimBlud/football-ai/actions/runs/49043014583), 2026-12-12 23:58 UTC; all job steps SUCCESS, output artifact ID `16645078685`, 1,456 bytes, digest `sha256:b11415ec27fc26cc2da8ef497b8b1bf01c7b8149747604d65c1b5ce227e4addd`. The current main schedule-run list contains no newer Dec 13 Original Forward-Only run.
- Artifact bytes for both current-form runs remain unopened and quarantined; their metadata/digests do not prove that protected current/future result tails were absent.

### Critical current-form embargo finding — main run is not safe evidence
The current main source-capture code reads the complete current-season CSV with `pandas.read_csv(BytesIO(raw))`, accesses the `FTR` result column across rows before date filtering, tests future rows using that result field, and then writes the unfiltered original bytes via `current_path.write_bytes(raw)`. The manifest's `target_outcomes_read=false` is therefore not an independently valid attestation for same-day/future row tails. The current-form forward workflow then consumes this artifact. Do not open, reuse, or score artifacts `16695372223` or `16695093942`; do not treat their success as embargo-safe current-form evidence or as 140 admissible V2 forecasts.

The exact existing fixes are already present and must not be duplicated:
- Draft [#1143](https://github.com/MaksimBlud/football-ai/pull/1143), HEAD `8b9ec8cf9f91a36e8baab7692a3ce28ed7414a8d`, parent #1137. It parses the date prefix first, does not pass same-day/future row tails to the full parser, counts rows in one pass, and removes the second full-file pandas parse. Its exact-head validation has 2/2 workflows SUCCESS (including the 414-test current-form/source suite).
- Draft [#1144](https://github.com/MaksimBlud/football-ai/pull/1144), HEAD `c7a993541602b3af968eb80adcca5fc7bd715020`, child of #1143. It stores only validated strictly prior-day rows, retains raw-response SHA/length as provenance, separates raw-response and filtered-archive digests, and rejects reintroduced same-day/future rows. Its exact-head validation has 2/2 workflows SUCCESS.
- Full ancestry is still open; #1144 must not merge before #1143, #1137 and the full source-rights/root chain. This is a review/CI result, not live proof.

### Root hold and source rights
- Direct-main [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; 8/8 exact-head checks SUCCESS. It default-denies live V2 access, removes job-wide Supabase credentials and gates live steps/uploads without changing schedules. It is HUMAN-MERGE only.
- Main's current-form workflow still has job-wide `SUPABASE_URL`/`SUPABASE_KEY` and the existing `50 5 * * *` schedule; no schedule change was made. The source-capture run above occurred while #1119 remained unmerged. Main branch API currently reports `protected=false`.
- Football-Data source rights/private-retention approval remain unresolved in the existing audit. No further live current-form collection should be treated as authorized until the root hold and written source-rights/storage clearance are resolved.

### Read-only Supabase pre-match snapshot — 2026-12-13 21:56:13 UTC
Only pre-match quote timestamps and fixture identity metadata were selected; no goals, scores, result or settlement columns were queried:
- Serie A `odds_snapshots`: 625 rows, 63 event IDs; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 0 strict future-event rows; newest strict snapshot `2026-10-13 14:48:53.042620+00` UTC.
- Serie A 2026/27 `league_finished_results` identity-only projection (`match_date,home_team,away_team`): 143 rows / 143 unique fixture identities, 2026-08-22 through 2026-12-07. This is feature-input metadata only, not the prospective target-outcome gate.
- Separate prospective outcome gate remains 0/30; no independent Brier/LogLoss or evidence of V2 superiority over market.

No Supabase write/DDL, paid request, artifact download/open, workflow dispatch, PR merge, main update, production `.pkl` change, model/feature/weight/lambda/gate change, schedule edit, or other-agent setting change occurred.


## 2026-12-13 20:02 UTC — bounded artifact download, exact live evidence, and PR relationship correction

This addendum covers only the original `MARKET_ANCHOR_1X2_V2`. It supersedes earlier contradictory wording in this continuity file about #1094 and #1119.

### Fresh main and frozen candidate
- Fresh GitHub main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (top entry 2026-10-18).
- Original frozen candidate file blob on main: `ac1303f6b096664983fbf52443bd0a381b23ba21`; embedded candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Frozen contract remains 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, unchanged scaler/imputer and training fingerprint, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED, automatic promotion false.

### Corrected relationship of direct-main PRs
- #1119 is the workflow-only default-deny root hold, direct-main base `84c9f61e...`, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; 9/9 exact-head checks SUCCESS. It gates the six V2 source/forward/recovery workflows and removes job-wide Supabase credentials without changing schedules.
- #1094 is a separate direct-main Python chronology change, exact HEAD `bf9a7308bf85a7074246c60c0b523b9e68eec107`; 7/7 exact-head PR validations SUCCESS. It requires persisted quote `created_at` strictly after snapshot, strictly before kickoff, and not after capture time across the original/current-form readers.
- These PRs are **complementary, not superseding**. #1119 does not contain #1094's quote-reader chronology code. Manual review order remains #1119 first, then #1094 after the default-deny hold is on main. HUMAN-MERGE only.
- #1171 remains an independent direct-main core runtime-lock PR, HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`, 7/7 exact-head checks SUCCESS.
- PRs #657, #659 and #660 were rechecked as merged; no duplicate work is proposed for them.

### New compressed-artifact response gap and fix
- The #1175 ZIP expansion guard and its #1178 transport restack bounded decompressed ZIP members, but the signed artifact download still read `download.content` and checked `MAX_ZIP_BYTES` only after buffering the complete compressed response.
- New Draft child PR [#1180](https://github.com/MaksimBlud/football-ai/pull/1180), exact HEAD `9fda8e7bc882dd1474aa0e734ab9be324edb0b91`, is based on #1178 exact HEAD `e02d17d5481d1b82b4ad272c60fe010910bdfdce`. Its one exact-head `Serie A Frozen V2 Shadow Tests` check passed: [run #49156788960](https://github.com/MaksimBlud/football-ai/actions/runs/49156788960).
- #1180 fetches the signed URL with `stream=True`, validates a present `Content-Length` before reading, streams 64-KiB chunks with an incremental `MAX_ZIP_BYTES` ceiling, verifies declared-vs-received length, closes both redirect and storage responses, and does not forward GitHub bearer headers to storage. Synthetic tests cover declared oversize, chunked overflow/early stop, truncated bodies, closure and no `.content` buffering.
- #1180 changes only `serie_a_v2_forward_capture.py` and its offline test. It remains Draft and stacked on #1178 → #1177 → #1176; do not merge it separately or ahead of its parents.

### Latest real V2 Actions evidence
- Current-form source capture [run #49026231695](https://github.com/MaksimBlud/football-ai/actions/runs/49026231695) completed SUCCESS on main at 2026-12-12 21:06:43 UTC. Artifact ID `16639106786`, 443,068 bytes, GitHub artifact digest `1cb0066717c20da307f798fd78c0dde027b1ba187e7e8cf685d406608f4b1f75`.
- Original forward-only [run #49043014583](https://github.com/MaksimBlud/football-ai/actions/runs/49043014583) completed SUCCESS at 2026-12-12 23:58:28 UTC; artifact ID `16645078685`, digest `b11415ec27fc26cc2da8ef497b8b1bf01c7b8149747604d65c1b5ce227e4addd`.
- Current-form forward-only [run #49044018538](https://github.com/MaksimBlud/football-ai/actions/runs/49044018538) completed SUCCESS at 2026-12-13 00:09:27 UTC; artifact ID `16646725238`, digest `248a9b27537fa399774b74855ccbe085902878cd33a6cfbcdba05d9bc5d4dc8c`.
- All three run job step sequences were re-read and every step concluded SUCCESS. Artifact digests above are GitHub artifact digests, not assertions about a provider signature. No protected target-outcome fields were read in this check.

### Fresh Supabase SELECT-only metadata
- Serie A `odds_snapshots`: 625 rows / 63 event IDs; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 5 were persisted at or after kickoff; 0 strict future rows; newest snapshot remains `2026-10-13 14:48:53.042620+00` UTC.
- Serie A 2026/27 `league_finished_results` identity-only query (`match_date,home_team,away_team`): 143 rows / 143 unique fixture identities, 2026-08-22 through 2026-12-07. No score, result, odds or settlement fields selected.
- Thus the feature-input metadata count exceeds the 30-event input minimum, but there are no new strict future quotes. The separate prospective target-outcome evaluation gate remains 0/30.

### Source rights, database security and scientific boundary
- 11footy remains HOLD (CC BY-NC 4.0, undisclosed upstream lineage, signature key not verified); open-matchday remains HOLD (noncommercial terms and row-level provenance unresolved); DataWorld remains HOLD (no authorized free continuous source). No source assets were downloaded in these audits.
- Supabase table inspection continues to report RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This is a critical security advisory; no DDL or policy change was performed.
- No new eligible prospective V2 forecasts, no independent Brier/LogLoss, and no evidence that V2 beats the market. No paid provider request, Supabase write/DDL, production `.pkl` change, model/weight/feature/lambda/gate change, schedule edit, main update or merge was performed.


## 2026-12-13 08:55 UTC — scheduled-run absence, current PR ancestry, and fresh read-only gate

This addendum covers only the original `MARKET_ANCHOR_1X2_V2`. It records the fresh main, source/forward schedules, exact PR ancestry, and pre-match-only database evidence.

### Fresh main / continuity
- Re-read GitHub `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`; latest main commit message remains `revert accidental V2 test-file addition from research automation` (2026-12-06).
- Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its top entry is still 2026-10-18. This PR branch carries the newer 2026-12-13 audit trail.
- Frozen original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 inputs, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`.

### V2 scheduled source/forward runs — no new Dec 13 execution visible
Read the active workflow definitions on main and the latest 100 repository Actions runs through 2026-12-13 08:56 UTC. Existing cron expressions remain unchanged:
- Current-form source capture: `50 5 * * *` UTC; no Dec 13 scheduled run found.
- Free real-quote diagnostic: `13 6 * * *` UTC; no Dec 13 scheduled run found.
- Original forward-only preview: `8 8 * * *` UTC; no Dec 13 scheduled run found.
- Current-form forward-only preview: `18 8 * * *` UTC; no Dec 13 scheduled run found.

Latest visible successful runs remain:
- Current-form source capture #49026231695, Dec 12 21:05:56 UTC; artifact #16639106786.
- Free real-quote diagnostic #49031586711, Dec 12 21:59:36 UTC.
- Original forward-only #49043014583, Dec 12 23:57:58 UTC.
- Current-form forward-only #49044018538, Dec 13 00:08:47 UTC.

The source archive is still the Dec 12 artifact; no manual dispatch was made. Workflow definitions and schedules were not changed. The source/forward reports still show zero eligible new quotes and zero V2 prospective shadow forecasts; successful archive verification is not a forecast or a source-before-quote matched pair.

### Current source rights remain unresolved
The latest official Football-Data policy observation is pinned by Draft PR #1168 (official pages dated 2026-12-11). Its explicit deny remains: automated source capture=false, frozen inference=false, AI training=false, commercial/public product use=false, provider authorization=null. The public CSV source must remain HOLD until written scope/rights and private-retention approval are resolved. No new source bytes were collected or downloaded in this audit.

Other screened free candidates remain HOLD:
- #1170 soccer-dataset: upstream rights and actual first-observed provenance not established.
- #1169 Open-Matchday: non-commercial compilation terms, upstream sublicensing unresolved, no per-field first-seen timestamps.
- #1157 Sports Data Vault: free seven-day sample scope, repeat access and upstream rights unresolved.

### Fresh read-only Supabase evidence
Only metadata/aggregate columns were selected:
- `public.odds_snapshots`: 3,966 rows, 327 event IDs, 3,915 satisfying strict `snapshot_time_utc < created_at < commence_time_utc`, 51 excluded, 0 future events with a strict saved quote.
- Latest strict snapshot: 2026-10-13 14:48:53.042620 UTC; latest strict persisted time: 14:48:53.157404 UTC.
- `public.league_finished_results` metadata-only Serie A 2026/27 query: 143 rows / 143 raw fixture identities / 140 canonical identities after the V2 Atalanta alias; dates 2026-08-22 through 2026-12-07. No goals, results, scores or settlement fields selected.
- No Supabase write or DDL occurred.

### Exact-head PR checks and ancestry correction
- #1119 HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: 8 pull-request workflow runs plus 1 push run, all completed SUCCESS (9 total). Open, non-Draft, direct-main root default-deny hold; HUMAN-MERGE only.
- #1121 prior HEAD `5f72ec1d2052a564ead136aca012b4291a178026`: 7 PR runs plus 2 push audit runs, all SUCCESS (9 total).
- #1171: 7/7 exact-head PR runs SUCCESS.
- #1175: 7 PR validations plus 2 push validations, all SUCCESS (9 total).
- #1176: 2 PR-event plus 2 push-event workflow runs SUCCESS; its PR body records four workflow runs and five individual check-runs.

**Correction to the earlier “diverged” note for #1175/#1176:** GitHub compare proves #1176 is not divergent from #1175. #1176 base `52e521ed2e4dc6c444b219e70b2882af64cc459f` is 12 commits ahead of #1175 HEAD `c262472481c2b2e278fd401894e04b199a1c106e`, with #1175 HEAD as the merge base. #1176 HEAD `0bbccd145f4487798969c9b04f72377814839d0d` is 20 commits ahead of #1175 HEAD. Therefore #1176 already contains the bounded original-forward ZIP work from #1175 plus the artifact-catalog pagination guard. It remains Draft behind its #1133 parent chain; no branch restack or merge was needed in this run.

### Scientific boundary
- Feature-input metadata gate: 140 canonical fixtures; this only allows lagged feature inputs.
- Prospective evaluation gate: **0/30** eligible completed forecasts.
- Historical stability gate remains FAILED.
- No prospective Brier/LogLoss result; no V2-over-market claim.
- No target outcomes, result fields, quotes or odds values were read in the new Supabase queries. No paid provider request, inference, training/refit, production `.pkl` change, main update, merge, bet or promotion occurred.

---

## 2026-12-12 06:52 UTC — fresh main runtime, credential-scope proof, and no prospective quotes

This addendum covers only the unchanged original `MARKET_ANCHOR_1X2_V2`. It uses exact GitHub run logs and pre-match-only Supabase quote metadata. No target-outcome columns or rows were read.

### Canonical main and frozen model

- Canonical `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `main/PROJECT_CONTINUITY.md` is still the 2026-10-18 checkpoint. This open PR carries the newer continuity addenda.
- Frozen candidate artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- Contract remains exactly 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30 23:59:59 UTC, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability FAILED, and automatic promotion false. No candidate/weight/feature/scaler/imputer/threshold or production `.pkl` change.

### Fresh main V2 workflow executions

All three runs below use exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`.

- Current-Form Source Capture [run #48889288572](https://github.com/MaksimBlud/football-ai/actions/runs/48889288572), completed 2026-12-11 22:29 UTC: 19 offline tests passed; feature-input metadata gate reports 140 completed prior-day rows; 10 frozen old-season CSVs plus one current-form CSV; 11 source files; candidate SHA matches frozen candidate; `paid_provider_calls=0`, `supabase_writes=0`, `target_outcomes_scored=false`. Artifact #16574184757, 443,067 bytes, ZIP SHA-256 `ebcead4febcc449f45090f55d8b9e28f6102002ea547932e72013e692318f160`. Artifact bytes remain unopened/quarantined.
- Original Forward-Only [run #48912511746](https://github.com/MaksimBlud/football-ai/actions/runs/48912511746), completed 2026-12-12 01:24 UTC: 71 tests passed; original historical source archive SHA verified (10 old-season CSVs / 3,800 historical matches); `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, zero paid calls and zero Supabase writes. Output artifact #16589185761 is only 1,458 bytes.
- Current-Form Forward-Only [run #48913368723](https://github.com/MaksimBlud/football-ai/actions/runs/48913368723), completed 2026-12-12 01:32 UTC: 53 tests passed; verifies exact source artifact #16574184757 and parent run #48889288572 completed before the forward audit; 140 current-form rows and 3,940 total historical rows across 11 source files; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero production/Supabase writes. Output artifact #16589406916 ZIP SHA-256 `2f5e8244ec65a49d67c1a4a8d2cbe8a83d6d962bd86418d96d6743a9f957fb85`. Artifact bytes remain unopened/quarantined.

The 140-row feature-input gate is not the separate prospective outcome-evaluation gate. It does not authorize reading target outcomes and does not create 140 forecasts.

### Newly confirmed live-workflow credential exposure

The actual job log for Source Capture #48889288572 shows `SUPABASE_URL` and `SUPABASE_KEY` in the job-wide environment, not only in the capture step. The run reports zero writes, but those credentials are inherited by earlier setup/test steps. This confirms a real exposure in current main, not merely a static YAML concern.

The open root default-deny PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, removes job-wide credentials, scopes them only to the explicitly gated live step (workflow flag defaults false), gates artifact upload on successful authorized execution, pins Actions by immutable SHA, and keeps offline tests/schedules. Exact-head PR validation is 8/8 SUCCESS; separate push validation is SUCCESS. It remains open/unmerged and HUMAN-MERGE only. Main branch protection is still reported disabled; this PR does not change repository settings.

### Read-only pre-match odds ledger

One aggregate SELECT used only `public.odds_snapshots` league, event identity, snapshot, created and kickoff timestamps. It did not select odds values, probabilities, scores, results, settlement, or target-outcome fields.

Across nine leagues:
- 3,966 total snapshot rows;
- 3,915 satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`;
- 327 unique events;
- 0 upcoming events with a strict pre-match quote;
- 0 upcoming events with a strict quote created during the last 24 hours.

Serie A: 625 rows, 620 strict rows, 63 unique events; latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC. No fresh prospective quote is available.

### Provider rights and merge dependency state

- Football-Data policy refresh #1168 still does not grant automated capture/inference/training rights; authorization remains unresolved.
- Open-Matchday #1169, DataWorld Sports #1121, 11Footy #1121, and Sports Data Vault #1157 remain HOLD; no sample or paid file was downloaded.
- Current-form integrity chain #1143 → #1144 → #1154 → #1156 → #1159 → #1160 → #1161 → #1162 → #1163 → #1164 → #1165 remains unmerged; children must not be merged before parents.
- Prospective target-outcome evaluation gate remains 0/30 and CLOSED. Brier Score and LogLoss are not calculated; V2 superiority over market is not established.

No artifact bytes were opened; no Supabase writes/DDL, paid requests, target-outcome reads, workflow dispatch, merge, main change, schedule change, production `.pkl` change, or other-agent setting change occurred.


---

## 2026-12-11 20:02 UTC — bounded original-forward ZIP and historical CSV readers

This checkpoint covers only the unchanged original `MARKET_ANCHOR_1X2_V2`. It records code-integrity work and pre-match metadata; it does not open or evaluate any target outcome.

### Exact main and frozen candidate

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` is still the 2026-10-18 checkpoint; this open continuity PR carries the newer addenda.
- Frozen candidate blob: `ac1303f6b096664983fbf52443bd0a381b23ba21`; candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- Contract remains exactly 19 features, 20×2 weights, 3,799 training rows through 2026-06-30 23:59:59 UTC, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability FAILED, and automatic promotion false.

### New source-download hardening PRs

**PR #1164 — original forward artifact ZIP bounded streaming**

- Parent #1163 exact HEAD: `f593a2be4eea82655f06a9957d61db57277d896e`.
- PR #1164 exact HEAD: `a039652d2bfbb4eb3f54c08abf6887cdcd95bb18`.
- Finding: the original old-season-only forward reader still buffered the entire GitHub artifact ZIP via `download.content` before enforcing its 12 MB cap, and did not close API/storage responses on every failure path.
- Change: exact one-step 302 validation, separate bare signed-URL GET, `stream=True`, no automatic redirects, 64 KiB bounded reads, preflight Content-Length, 12 MB hard cap, and response closure in `finally`.
- Synthetic regressions cover stream options, token isolation, Content-Length rejection, chunked early stop, and response closure.
- Exact-head push [#48863540568](https://github.com/MaksimBlud/football-ai/actions/runs/48863540568) and PR [#48863597958](https://github.com/MaksimBlud/football-ai/actions/runs/48863597958) both SUCCESS. Each ran 383 V2/source regression tests and 52 rights/preflight tests; production `.pkl` diff guard PASS.

**PR #1165 — shared historical source CSV bounded streaming**

- Parent #1164 exact HEAD: `a039652d2bfbb4eb3f54c08abf6887cdcd95bb18`.
- PR #1165 final exact HEAD: `a69dba1829b87f4455276e384892be4ac60a59f4`.
- Finding: the shared `fetch_public_history()` still used `response.content` for each of the ten pre-2026/27 Football-Data CSVs, without a body cap or response closure. Both original and current-form source capture call this function.
- Change: exact URL/status/no-redirect check, `stream=True`, malformed/oversized Content-Length rejection, 64 KiB bounded reads with a 2 MB per-CSV cap, and guaranteed response closure. SHA-256 is calculated only after the bounded body is complete. The protected 2026/27 season remains excluded.
- Three synthetic regressions cover declared oversize, chunked early stop, malformed Content-Length; existing source tests now also assert streaming and closure.
- The first test attempt at head `ff44886d` failed two new tests because the helper's default argument captured the size limit at import time. This was corrected by resolving the limit at call time; the failed attempt is not treated as evidence.
- Final exact-head push [#48864201350](https://github.com/MaksimBlud/football-ai/actions/runs/48864201350) and PR [#48864221214](https://github.com/MaksimBlud/football-ai/actions/runs/48864221214) both SUCCESS. Each ran 386 V2/source regression tests and 52 rights/preflight tests; production `.pkl` diff guard PASS.

Both PRs are Draft, open, and HUMAN-MERGE only. All live source, provider-rights, quote, and artifact-upload steps were absent/skipped; these are synthetic/offline code validations, not real source downloads or prospective predictions.

### Current source-rights disposition

- Provider rights manifest in the #1120 chain records `rights_status=V2_FROZEN_INFERENCE_SCOPE_UNRESOLVED`, `research_source_capture_permitted=false`, `research_inference_permitted=false`, `ai_model_training_permitted=false`, and `authorization=null`.
- The stated two-downloads-per-week limit is a ceiling, not permission. Do not fetch, archive, infer from, or train on Football-Data until explicit provider clarification and private-retention rights are established.
- The current-form source artifact #16458926010 remains quarantined and unopened.

### Read-only pre-match ledger check

- `public.odds_snapshots`: 3,966 total rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 327 unique strictly pre-match events; zero future events have a valid strictly pre-kickoff quote.
- Latest strictly pre-match snapshot remains 2026-10-13 14:48:53 UTC.
- No odds/probability values, score/result, or settlement fields were selected in this aggregate query. No Supabase write/DDL occurred.

### Merge order and scientific status

- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, remains open/unmerged with 8/8 PR runs plus 1/1 push run SUCCESS. Main is not protected by branch rules; HUMAN-MERGE remains a human action.
- Provider-rights [#1120](https://github.com/MaksimBlud/football-ai/pull/1120) and outcome-blind replay hold [#1158](https://github.com/MaksimBlud/football-ai/pull/1158) remain stacked on #1119/#1120.
- Current-form integrity chain remains #1143 → #1144 → #1154 → #1156 → #1159 → #1160 → #1161 → #1162 → #1163 → #1164 → #1165. No child is to be merged ahead of its parents.
- Prospective target-outcome gate remains **0/30 and CLOSED**. Brier Score and LogLoss are not calculated; V2 superiority over market is not established.

No PR was merged; main, schedules, and other-agent settings were not changed. Production `.pkl`, original weights/features, and model contract were not changed. Supabase writes/DDL, paid API calls, target-outcome reads, training/refit, betting, and promotion: zero.


---

## 2026-12-11 17:02 UTC — current-form row-integrity restack and exact-head CI

This addendum covers only the original `MARKET_ANCHOR_1X2_V2`. It records source-integrity work and pre-match metadata; it does not open or evaluate any target outcome.

### Fresh main and actual scheduled V2 runs

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` still has the 2026-10-18 checkpoint.
- Latest main Current-Form Source Capture remains run [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677), completed 2026-12-10 21:27:57 UTC. Its log reports 140 prior-day current-season rows, 10 frozen old-season CSVs, 11 source files, candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, and archive ZIP SHA-256 `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43626618ffc90d0ce2d`.
- Original Forward-Only [#48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080) completed SUCCESS on exact main SHA: 71 tests, 3,800 historical results, 10 pre-prospective source files, source SHA verified, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, zero paid calls and zero Supabase writes.
- Current-Form Forward-Only [#48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516) completed SUCCESS on exact main SHA: 53 tests, 140 current-form rows, 3,940 total historical rows; verified parent #48651440677 and source artifact #16458926010; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero production/Supabase writes. Output ZIP SHA-256 `4662962e628eaa7d0c10edc881e956f1c1d9e95c3dff04a0eb6ab04d27f957b5`.
- No newer scheduled main V2 Source Capture / Original Forward / Current-Form Forward run was visible in the checked schedule history by 2026-12-11 17:00 UTC. Workflows remain active; this is an absence-of-run observation, not proof they are disabled. No dispatch or schedule edit was made.
- The current-form source artifact remains quarantined and unopened because source authorization and private-retention rights remain unresolved.

### Read-only Supabase pre-match/identity audit

- `public.odds_snapshots`: 3,966 total rows; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 327 unique strictly pre-match event identities; zero future events have a strictly pre-kickoff quote. Latest strict snapshot: 2026-10-13 14:48:53 UTC.
- `public.league_finished_results`, Serie A 2026/27: 143 raw rows and 143 raw fixture identities; 140 canonical identities after the existing V2 alias `Atalanta BC → Atalanta`; 3 rows contain that alias; dates 2026-08-22 through 2026-12-07. Only date and home/away identity metadata were selected; no score/result/settlement fields were selected.
- The 140 count is a feature-input/source gate only. The separate prospective target-outcome evaluation gate remains 0/30 and CLOSED.

### New source-row integrity restack: PR #1161

- Existing PR #1076 contains this fix but is stacked on the older #1074 chain. The current #1160 source parser still skipped every strictly prior-day row whose `FTR` was not H/D/A, even when score/stat cells were populated.
- New Draft [PR #1161](https://github.com/MaksimBlud/football-ai/pull/1161) restacks the same narrow correction onto #1160 exact HEAD `4f3f5c21e41f9625259b0af1d4e569a48d946f4c`. New exact HEAD: `8523830aa094c3ef277e7425aeae02f8481266fc`.
- A prior-day row with invalid/blank result is now skipped only if all eight score/stat count cells are blank. If any count is populated without valid H/D/A, the source parser fails closed. Same-day/future row tails remain un-tokenized.
- Added three parameterized invalid-result cases (blank, X, P) and one genuinely blank incomplete-row case. Updated the forward reader's exact source-capture script blob pin to `e25ed0e16f10c166bf3ca3d51703e6aa52942718`.
- Exact-head CI: [push Frozen V2 Shadow Tests #48831313426](https://github.com/MaksimBlud/football-ai/actions/runs/48831313426) SUCCESS (375 source-first/regression tests, 52 rights/preflight tests, production `.pkl` diff guard PASS); [PR Frozen V2 Shadow Tests #48831322842](https://github.com/MaksimBlud/football-ai/actions/runs/48831322842) SUCCESS; [Market Anchor V2 Shadow Validation #48831322817](https://github.com/MaksimBlud/football-ai/actions/runs/48831322817) SUCCESS (12 frozen-contract tests, 388 prospective/source-first tests, production artifact guard PASS); [Current-Form Source Capture #48831322792](https://github.com/MaksimBlud/football-ai/actions/runs/48831322792) SUCCESS (111 tests). Live rights preflight, download budget, source capture, and artifact upload steps were SKIPPED in PR CI.
- PR #1161 remains Draft/open, based on #1160, and is HUMAN-MERGE only. It is not model-performance evidence.

### Merge and scientific status

- Root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, remains open/unmerged with 8/8 exact-head checks SUCCESS. Main reports `protected=false`; manual review is therefore not technically enforced by branch protection.
- Source rights remain HOLD; authorization is null. Do not open/reuse the quarantined raw source archive.
- Frozen candidate remains unchanged: 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED. Prospective gate remains 0/30. No Brier/LogLoss comparison or V2-over-market claim is available.
- No merge, main update, production `.pkl` change, model weight/contract change, Supabase write/DDL, paid API call, target-outcome read, schedule edit, or other-agent configuration change occurred.

---

## 2026-12-11 09:06 UTC — fresh main, exact-head replay hold, and pre-match quote recheck

This addendum covers only the original `MARKET_ANCHOR_1X2_V2`. It does not change the frozen model or evaluate any target outcome.

### Main and real Original V2 workflow runs

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` is still the 2026-10-18 checkpoint; this PR branch carries the newer continuity history.
- Original Forward-Only [run #48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080), on exact main SHA, completed SUCCESS at 2026-12-11 01:24:44 UTC. Its log reports 71 tests passed, 3,800 verified historical results, 10 pre-prospective source files, source archive SHA verified, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, zero paid calls and zero Supabase writes. Output artifact #16476625106 has ZIP SHA-256 `ab73dfcd91992fb6427b7d957a6a0e4aa5fe65f80d72fc5e8d268a4ab1157c9e`.
- Current-Form Forward-Only [run #48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516), same main SHA, completed SUCCESS at 2026-12-11 01:34:02 UTC. Its log reports 53 tests passed, candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 140 current-season history rows and 3,940 total history rows. It verified source parent #48651440677 and artifact #16458926010, ZIP SHA-256 `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43626618ffc90d0ce2d`; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero production/Supabase writes. Output artifact #16477350413 has ZIP SHA-256 `4662962e628eaa7d0c10edc881e956f1c1d9e95c3dff04a0eb6ab04d27f957b5`.
- Latest main Current-Form Source Capture remains [run #48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677), completed 2026-12-10 21:27:57 UTC. It passed 19 tests and archived 140 prior-day rows, 10 old-season CSVs, 11 files total; artifact #16458926010 has the SHA above. No 2026-12-11 05:50 scheduled source-capture run was visible by 2026-12-11 09:06 UTC. This is an absence-of-run observation only; no workflow was dispatched and no schedule was edited. The source archive remains quarantined and unopened because provider authorization and private-retention rights remain unresolved.

### Read-only Supabase pre-match/identity audit

- Across nine leagues, `public.odds_snapshots` has 3,966 rows, 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`, and 327 event identities; zero future events have a strictly pre-kickoff quote.
- Serie A has 625 rows, 620 satisfying the strict chronology, 63 event identities, and zero future events with a strict quote. Latest strict Serie A snapshot remains 2026-10-13 14:48:53 UTC.
- A separate metadata-only query of `public.league_finished_results` selected only `season, match_date, home_team, away_team`: 143 Serie A 2026/27 rows reduce to 140 canonical fixture identities under the existing V2 alias `Atalanta BC → Atalanta`, from 2026-08-22 through 2026-12-07. No score, goals, result, or settlement columns were selected.
- No odds/probability values or target-outcome fields were selected in the timestamp audit.

### Outcome-blind replay hold restacked on the current rights chain

- The older [PR #914](https://github.com/MaksimBlud/football-ai/pull/914) is based on stale parent #913 and is not the current merge target.
- New [PR #1158](https://github.com/MaksimBlud/football-ai/pull/1158) restacks the existing replay/training-rights hold on #1120's exact HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`. New exact HEAD: `76919b767d0887176e37c9b0d1fd4064def22a8a`.
- Exact branch-push run [#48750823376](https://github.com/MaksimBlud/football-ai/actions/runs/48750823376) completed SUCCESS: Python 3.11 and 3.12 both passed; each matrix job reports 19 tests passed, compile passed, and the production `.pkl` diff guard passed.
- The restack removes the embedded legacy post-outcome target list from the replay source and places an unconditional `PermissionError` hold on retrospective target access, replay, feature building, validation, and report comparison. Historical CSV/training access also requires the provider AI-training and source-capture rights checks. CI uses outcome-blind AST checks and synthetic rights fixtures; it does not import the replay module or read target rows.
- During code review, the existing main replay module was found to contain a static legacy post-outcome target list. The replay was not executed and no metrics were computed from it. This is an existing main-branch exposure, not prospective evidence; #1158 removes that embedded list on its branch and hard-blocks the replay entrypoints.
- #1158 is Draft, open and unmerged. Required HUMAN-MERGE order: #1119 → #1120 → #1158. Do not merge #1158 independently of its parent rights chain.

### Exact-head PR state and frozen gate

- #1119 root live-workflow default-deny: 8/8 exact-head PR workflows SUCCESS; still open/unmerged.
- #1120 provider-rights preflight child of #1119: 1/1 observed exact-head workflow SUCCESS; still Draft/open.
- #1121 continuity/source-audit PR: current HEAD `ad54237f51a11c1fc368c4b912ded9cc0757ecb1`, 7/7 exact-head repository checks SUCCESS; still open/unmerged.
- #1157 Sports Data Vault audit: 7/7 exact-head checks SUCCESS; candidate remains HOLD, not integrated.
- The source-rights disposition remains HOLD: current Football-Data policy evidence does not authorize this automated capture/inference/training workflow; authorization remains null. Do not reuse the quarantined raw source artifact.
- Feature-input/source gate: 140 canonical completed events. Separate prospective target-outcome evaluation gate: **0/30**, CLOSED. Frozen candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED. No Brier/LogLoss comparison or V2-over-market claim is available.

No PR was merged, main was not changed, no Supabase writes/DDL, paid API calls, production `.pkl` changes, threshold/weight/contract changes, workflow dispatches, or schedule edits occurred.

## 2026-12-09 23:53 UTC — fresh main runs, forwarded raw-source archive, and identity reconciliation

This checkpoint is restricted to the unchanged original `MARKET_ANCHOR_1X2_V2`. It records current main/runtime evidence and the exact open safeguards. No target outcome fields were queried or read.

### Fresh main and frozen candidate

- Latest observed main commit: `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` blob: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its top-level V2 checkpoint is still 2026-10-18. This branch carries the newer continuity record.
- Frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; historical stability remains FAILED.

### New actual main workflow runs

**Current-form source capture** [#48386307407](https://github.com/MaksimBlud/football-ai/actions/runs/48386307407), SUCCESS:

- 140 prior-day current-season rows, 10 frozen old-season CSVs, 11 source files total, 3,940 total historical rows.
- Source parent completed at 2026-12-09 19:29:28 UTC; artifact 16326493434 was created at 19:29:24 UTC; artifact ZIP SHA-256 `e1cf80f3b4467c640e0d7a5a888a465fc48b92e1c05dc7fa7a29f604f1905f06`.
- Exact main source script blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still calls `current_path.write_bytes(raw)`. The full upstream current-season response is therefore persisted in the public source artifact. The artifact was not downloaded or opened and remains quarantined.

**Current-form forward** [#48430691089](https://github.com/MaksimBlud/football-ai/actions/runs/48430691089), SUCCESS:

- It verified source artifact 16326493434, its ZIP SHA, exact successful parent run 48386307407, 140 current-form rows and 3,940 historical rows.
- Source observation 19:29:22 UTC, source artifact 19:29:24 UTC, source parent completion 19:29:28 UTC, forward verification 23:28:22 UTC. This is a genuine source-before-quote chronology, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, and the target-outcome read/score flags were both false.
- The current main forward reader writes the verified input ZIP bytes to `--sources-output-dir` at lines 306 and 443. Its output artifact 16346692286 (444,236 bytes; ZIP SHA-256 `a66bb23e44af143d1d4e382784d029e969afc96c5a9f571b8af7def6e02081e4`) therefore re-carries the unfiltered source ZIP. It is also quarantined and was not downloaded/opened.
- No paid calls or Supabase/production writes occurred.

**Original old-season Forward** [#48429473064](https://github.com/MaksimBlud/football-ai/actions/runs/48429473064), SUCCESS:

- Real GitHub source attestation verified the separate free historical artifact 16333780837, 10 old-season files and 3,800 historical rows.
- `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`; paid calls and Supabase writes were zero.
- Output artifact 16347116802 is 1,455 bytes (ZIP SHA-256 `b9ac59d23df574b6370fb4f9c5cab9c7cdcb823da88c69b2043b2281a91616cc`). This is source attestation/NO_BET evidence, not a forecast.

### Read-only Supabase pre-match reconciliation

Project `besxwboamipygwvrsblz`; SELECT only:

- `public.odds_snapshots`, `SERIE_A`: 625 rows; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 63 unique strictly pre-match event IDs; zero future events have a strictly pre-match quote. Latest valid persisted quote `created_at`: 2026-10-13 14:48:53.157404 UTC.
- `public.league_finished_results`, Serie A 2026/27: 143 raw metadata rows reduce to 140 canonical fixture identities when the existing V2-local alias `Atalanta BC → Atalanta` is applied; date range 2026-08-22 through 2026-12-07. Only match date and home/away names were selected; no score, goal, result, or settlement columns were queried.
- This reconciles the 140 current-form source count with the 143 raw metadata count. The 140 count is a feature-input/source gate only. The separate target-outcome evaluation gate remains CLOSED at 0/30.

### Open safeguards and exact-head CI

- Root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: 8/8 exact-head PR workflows SUCCESS. It default-denies all six V2 live source/forward/recovery entrypoints, removes job-wide Supabase credentials, gates live steps and artifact uploads, pins the existing actions, and preserves existing schedules. It is open/unmerged and HUMAN-MERGE only.
- [#1136](https://github.com/MaksimBlud/football-ai/pull/1136), exact HEAD `e471cabd77a9ed80220ae387d6c190d0f3d849f7`: exact original paid-workflow path guard CI SUCCESS. [#1138](https://github.com/MaksimBlud/football-ai/pull/1138), exact HEAD `7dd7b8c0432a182c32162ce9ee1210b5a946cb70`: original and current-form path guard CI SUCCESS. Both are children of #1119 and must follow it in dependency order.
- [#1143](https://github.com/MaksimBlud/football-ai/pull/1143), exact HEAD `8b9ec8cf9f91a36e8baab7692a3ce28ed7414a8d`, and child [#1144](https://github.com/MaksimBlud/football-ai/pull/1144), exact HEAD `c7a993541602b3af968eb80adcca5fc7bd715020`, each have 2/2 offline exact-head workflows SUCCESS. #1143 parses date prefixes before protected row tails; #1144 archives only validated prior-day rows, keeps separate raw-response and filtered-CSV hashes, and makes the forward reader reject any same-day/future row. No live capture was run on these branches; they remain stacked and unmerged.
- Prospective outcome-read audit child [#1146](https://github.com/MaksimBlud/football-ai/pull/1146), exact HEAD `9ca9ab7b564415e54ef9729443b7e969c80c2423`, has exact-head CI SUCCESS (327 source-first/prospective tests and 12 frozen V2 tests). It keeps the audit flag false when the exact result query returns an empty list. This is synthetic/offline validation; no real target outcome query ran. It remains behind #1145/#1129 and their source-rights ancestors.

### Binding disposition

Do not use either unfiltered current-form artifact. Keep root live access default-denied until #1119 is manually reviewed and merged and the provider-rights/private-storage gate is resolved. Then merge the source parser/archive chain only in dependency order and validate with a new permitted live source capture. No future/target outcomes were read; no model inference, refit, threshold change, promotion, paid API call, Supabase write/DDL, production `.pkl` change, main update, merge, schedule change, or other-agent configuration change occurred. No Brier/LogLoss result or V2-over-market claim is available.



## 2026-12-09 — current-form artifact minimization, exact-head CI, and live-workflow hold

This checkpoint is for the unchanged original MARKET_ANCHOR_1X2_V2 only. It records read-only verification and the new child PR; it does not change main, model artifacts, Supabase, schedules, or another agent.

### Fresh main and current continuity

- Fresh main HEAD remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main's `PROJECT_CONTINUITY.md` is still the 2026-10-18 checkpoint (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`). This PR branch carries the newer 2026-12-09 continuity history.
- Original frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 historical training rows, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED. No Brier/LogLoss comparison is available.

### Read-only Supabase pre-match/identity checks

Project `besxwboamipygwvrsblz`; SELECT only:

- `public.odds_snapshots`, `league='SERIE_A'`: 625 rows; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; zero future event identities have a strict pre-match quote; latest strict pre-match persisted quote is `2026-10-13 14:48:53.157404+00`.
- `public.league_finished_results`, Serie A 2026/27 before 2026-12-09: 143 rows / 143 unique identities. Selected only `match_date, home_team, away_team`; no score, goal, result, or settlement columns were selected.
- The current-form archive's earlier feature-input gate count was 140. The later metadata count is 143. This remains a count-only discrepancy; no raw identity reconciliation or outcome read was performed.
- The feature-input gate minimum is 30 completed primary identities and the metadata count exceeds it. This is distinct from the target-outcome evaluation gate, which remains 0/30 and CLOSED.

### Actual main runs and artifact metadata (no artifact downloads)

- Original Forward run [48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238), main SHA `84c9f61e...`: 71 tests passed; historical source-only attestation verified 10 files / 3,800 historical rows; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. Diagnostic artifact 16210657344, 1,458 bytes.
- Current-form source run [48115920737](https://github.com/MaksimBlud/football-ai/actions/runs/48115920737), main SHA `84c9f61e...`: 19 tests passed; manifest reported 140 prior-day 2026/27 rows and feature-input gate count 140; source artifact 16193766261, 443,068 bytes, SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef85080bf369`.
- Current-form forward run [48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679), main SHA `84c9f61e...`: 53 tests passed; verified source parent/artifact, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `production_or_supabase_writes=0`; forward artifact 16212890348, 444,226 bytes.
- Only workflow logs and artifact metadata/manifests were inspected. No CSV bytes, individual fixture rows, or target outcomes were opened or downloaded. The two current-form artifacts remain public GitHub Actions artifacts and must be treated as quarantined; their contents were not inspected.

### Provider rights and main live-workflow blocker

The refreshed rights manifest in stacked PR #1142 (HEAD `4a30808e02fa0cb745bc3ef4c66f8ccf6a1cadd8`, manifest blob `f3f0bf8523889b03c32b7074a8e1c4c1cbf9ed11`) explicitly sets:

- `research_source_capture_permitted=false`;
- `research_inference_permitted=false`;
- `ai_model_training_permitted=false`;
- `commercial_use_permitted=false`;
- `public_product_use_permitted=false`;
- `authorization=null`.

The two-session weekly download ceiling is not authorization. No provider-issued automated capture/inference permission or field-level first-observed/correction timestamps are established.

Fresh main's `serie-a-v2-current-form-source-capture.yml` and `serie-a-v2-current-form-forward-preview.yml` still have scheduled/dispatch live steps without the default-deny environment guard. Root PRs #1119 and #1130 both patch the four V2 source/forward/diagnostic workflow entrypoints to default-deny, remove job-level secrets, pin actions, and gate live steps/artifact uploads. Both are open, mergeable, and have 8/8 successful PR workflow runs; their workflow changes overlap substantially. They are alternative root holds, not two changes to merge independently. HUMAN-MERGE only; main has not been changed.

### New current-form artifact minimization PR

The #1143 prefix-only parser fixed tokenization of same-day/future row tails, but its source capture still wrote the full upstream current-season response into the artifact. A filtered feature frame alone did not minimize persisted bytes. New Draft child [PR #1144](https://github.com/MaksimBlud/football-ai/pull/1144), exact HEAD `c7a993541602b3af968eb80adcca5fc7bd715020`, based on #1143 HEAD `8b9ec8cf9f91a36e8baab7692a3ce28ed7414a8d`, now:

- retains the upstream response SHA-256 and byte length as provenance only;
- archives only validated completed prior-day rows;
- stores a separate SHA-256 for the filtered CSV;
- records explicit raw-response-not-archived and same-day/future-result-not-archived flags;
- makes the forward reader verify those hashes, flags, and row accounting, and reject any excluded row in the artifact even if archive hashes are recomputed;
- adds synthetic future-result sentinel and negative tamper regressions.

Exact-head PR CI:
- [Market Anchor 1X2 V2 Shadow Validation #48297304172](https://github.com/MaksimBlud/football-ai/actions/runs/48297304172): 355 passed; frozen V2 validation job and production `.pkl` guard passed.
- [Current-Form Source Capture #48297304114](https://github.com/MaksimBlud/football-ai/actions/runs/48297304114): 99 passed; live rights/storage/capture/upload steps were skipped in the PR workflow.
- Parent #1143 exact-head push validation [#48288906652](https://github.com/MaksimBlud/football-ai/actions/runs/48288906652): 414 passed; no production `.pkl` changes.

PR #1144 is a Draft child of #1143 and must not merge independently of #1143 and its source-rights/root chain. These are synthetic/offline tests only; no live capture or inference was performed by this iteration.

### Frozen safety state

The separate target-outcome gate remains 0/30 and closed. No target outcomes, Brier, LogLoss, threshold tuning, refit, promotion, bets, paid provider calls, Supabase writes/DDL, production `.pkl` changes, main changes, merges, schedule changes, or other-agent configuration changes occurred in this iteration. Original active market fallback and research-only lambda-1 shadow remain unchanged.

---

## 2026-12-09 08:54 UTC — read-only pre-match refresh: 143 Serie A identities, no future quotes

This checkpoint updates only evidence metadata for the unchanged original `MARKET_ANCHOR_1X2_V2`. It does not open target outcomes or source CSV rows, calculate features, run inference, or alter the frozen cohort.

### Supabase — SELECT only, pre-match/identity metadata only

Project `besxwboamipygwvrsblz` reports `ACTIVE_HEALTHY`. Two read-only aggregate queries were executed:

- `public.odds_snapshots`, filtered to `league='SERIE_A'`: 625 rows; 620 satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`; **0 future event identities** have a strict pre-match quote; latest strict pre-match snapshot is `2026-10-13 14:48:53.042620 UTC`.
- `public.league_finished_results`, filtered to Serie A 2026/27 and dates before 2026-12-09, selected only `match_date, home_team, away_team`: 143 rows and 143 unique fixture identities, from 2026-08-22 through 2026-12-07. No score, goal, result, or settlement column was selected.

The Serie A-only odds count is not the earlier all-league aggregate. The database currently has no future Serie A quote from which to begin a prospective observation.

### Actual main-run artifacts inspected by manifest/report only

- Original Forward artifact `16210657344`, generated 2026-12-08 20:15:27 UTC: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`; no 2026/27 results used. Its separate old-season attestation verifies 10 historical files / 3,800 rows and the frozen candidate SHA.
- Current-form source artifact `16193766261`, parent run `48115920737`: the JSON manifest records 140 completed prior-day 2026/27 rows, a feature-input gate count of 140 (minimum 30), current-season source observation `2026-12-08T17:15:38.398941Z`, and CSV SHA-256 `5b6b35cdbb1b376daa0f4937222c48970c05adf14637349553e0142db1f67d6e`. Its target-outcome evaluation gate remains closed; `target_outcomes_read=false` and `target_outcomes_scored=false`. The artifact itself has SHA-256 `de3a4401aeaffe17ea1dc927b4d3be907d27478b27ccb48676c77a464f4cf71`.
- Current-form forward artifact `16212890348`, as of 2026-12-08 20:28:53 UTC: source-parent/archive verification succeeded, but `quotes_seen=0`, `rows=[]`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, and `target_outcomes_scored=false`.

Only artifact file names and JSON manifests/previews were inspected; no CSV bytes or individual match rows were opened. The source artifact and nested copy remain quarantined because the checked-in Football-Data rights manifest denies automated capture and inference and has `authorization=null`. The 140-row archive count and the later 143-identity Supabase metadata count differ by three; this is a count-level discrepancy only. No raw identity reconciliation was performed, so no claim is made about which fixtures differ.

The 30-event prospective outcome-evaluation gate remains **0/30** and closed. The separate 140-event current-form feature-input gate is not an evaluation gate and does not authorize source use or publication.

### Rights refresh and live-workflow blocker

Both official Football-Data pages now display `Updated: 08/12/26` (2026-12-08). The data page continues to restrict the free dataset to private individuals and excludes commercial or AI/data-training products using bots/scrapers; the contact page limits intended use to personal betting or academic research and excludes commercial/AI data-training projects involving bots/scrapers. Neither page grants this project automated capture, frozen inference, or AI-training rights, and the data page provides no per-fixture/per-field first-observed or correction timestamps.

- [PR #1142](https://github.com/MaksimBlud/football-ai/pull/1142) refreshes both SHA-pinned paraphrase notes and keeps all rights false. It is Draft, stacked on #1128; latest exact-head offline validation was still running at this checkpoint.
- [Root PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the human-reviewed default-deny fix for the six V2 source/forward/recovery workflows. Its exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` has 8/8 successful PR workflow runs and is mergeable, but it is still open and unmerged. Main still contains the prior live workflow configuration; do not rely on the unmerged hold.

### Frozen invariants

Candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 historical training rows; `active_lambda=0`; `shadow_lambda=1`; historical stability FAILED; prospective target-outcome gate 0/30. No Brier/LogLoss comparison or superiority claim is available.

No main mutation, PR merge, Supabase write/DDL, paid request, production `.pkl` change, model-weight/feature-contract change, schedule change, or other-agent configuration change occurred. HUMAN-MERGE only.

---

## 2026-12-09 07:50 UTC — open-matchday free dataset screened; HOLD, no data rows opened

A new free-source candidate was screened from public documentation only for the unchanged original `MARKET_ANCHOR_1X2_V2`.

- Candidate: [open-matchday](https://github.com/oladeeayo/open-matchday), a daily CSV compilation covering Serie A and other leagues.
- Official README states the compilation is for informational, non-commercial use; it may not be sold, sublicensed, or presented as a commercial feed. It says provider terms remain applicable and there is no OSI-approved licence file.
- The official disclaimer identifies upstream sources and their own restrictions. For Serie A, the league index lists fixturedownload, ESPN, and football-data.co.uk; the README additionally says FotMob supplies top-10-league corner totals/splits.
- The data dictionary has a per-row winning-provider `source` field, but no per-row first-observed or correction timestamp. The release/build summary has only a dataset-level build timestamp. That is insufficient to establish upstream first-seen chronology or correction history.
- The published schema can represent goals/points, corners, yellow cards, and red cards, but the README estimates shots/fouls/cards and corner totals in only about 19% of all result rows. Per-fixture, per-field Serie A coverage and exact parity with the original 19-feature builder were not verified.
- Metadata-only `build_summary.json` reports generated `2026-12-08T10:30:47Z`, Serie A latest date `2026-12-07`, 140 results rows and 240 fixture rows. No result CSV, fixture CSV, goal CSV, match page, or outcome row was opened.
- Decision: `HOLD_NONCOMMERCIAL_AND_UPSTREAM_RIGHTS_AND_ROW_LEVEL_PROVENANCE_UNRESOLVED`. No dataset asset/row download, source capture, feature calculation, inference, or outcome read. Do not integrate or publish.

The local receipt-time + SHA design could prove that a pinned compilation was in project custody before a later quote, but the available documentation does not prove first publication or corrections of each upstream field. The non-commercial compilation terms and unresolved underlying provider rights independently block use in a public/commercial product. See `research/OPEN_MATCHDAY_V2_SOURCE_AUDIT_20261209.md` and `research/source_rights/open_matchday_v2_candidate.json`.

Frozen original V2 invariants remain unchanged: candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, and prospective target-outcome gate 0/30. No merge or main change. HUMAN-MERGE only.

---

## 2026-12-09 05:59 UTC — Big Balls latest-official-rights gate repaired; exact-head CI green

This is a follow-up to the existing Big Balls source audit, not a new provider integration or a new model cohort.

- Updated existing [PR #952](https://github.com/MaksimBlud/football-ai/pull/952), exact new HEAD `2b6de75827f7e5fc5ccbf36328548eda5ce1c1e5`.
- Exact-head check-runs: **10/10 SUCCESS**, all ten check runs report the same HEAD SHA. This includes the offline source audit on Python 3.11 and 3.12 and the broad targeted research test job.
- Code review found that `market_anchor_v2_bigballs_archive_gate.py` pinned only the 2026-11-24 rights manifest and 2026-12-04 upstream recheck, while the same PR also contained a newer 2026-12-09 official recheck. The gate could therefore ignore a newer restrictive decision if older pinned evidence were later changed.
- The validator now loads and verifies `research/source_rights/bigballs_official_recheck_20261209.json` by exact Git blob SHA-1 `0cc77f6ebe73674a19ea0f20ecd53c324dd02d01`. It requires the latest decision to be APPROVED, private response storage and internal model use, prohibition on raw-feed republication, published per-field upstream mapping, independently verified field-level rights, and sublicensing authority.
- Three regression tests cover: latest HOLD blocking even when older rights fixtures are mocked APPROVED; missing per-field mapping; and latest-recheck Git blob SHA mismatch. The current official 2026-12-09 manifest is HOLD, so the real validator remains fail-closed.
- No API account/key, API request, source download, source archive, feature calculation, inference, protected outcome read, Supabase write/DDL, model change, production artifact change, or schedule change occurred. The synthetic fixture tests do not represent real provider data.
- The source chronology gate still distinguishes local receipt/immutable SHA before target quote from upstream first-observation time. Big Balls `stats_as_of` is last-written, not first-observed; that upstream chronology is not proven.
- PR #952 remains Draft and its base is an older main commit; do not merge until it is safely restacked on current main. It is not authorization to integrate Big Balls.

### Current read-only pre-match state

- `public.odds_snapshots`: 3,966 rows across 9 leagues, 327 events, 3,915 strict pre-match snapshots; 0 future events with a strict snapshot. Strict condition: `snapshot_time_utc < created_at < commence_time_utc`.
- Serie A last strict snapshot remains 2026-10-13 14:48:53 UTC.
- Current-season fixture provenance aggregate: Serie A 143 identities, 132 missing source, 132 missing source_competition, 143 missing source_updated_at_utc. Other league-level gaps are retained in the SQL audit; do not infer missing result values from these metadata counts.
- Supabase Security Advisor at 2026-12-09 05:54:52 UTC still reports five public tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`. Four other tables have RLS enabled but no policies. No remediation SQL was run.

### Original V2 runtime and root hold

- Latest inspected Original Forward #48151503238: `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`.
- Latest inspected Current-Form Forward #48154097679: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`.
- Source Capture #48115920737 still published artifact `16193766261` (SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef850bf369`) despite the source-rights manifest setting automated capture/inference false. Treat that public artifact as quarantined; do not reuse it.
- Root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, has 9/9 exact-head checks SUCCESS and remains Ready for review, unmerged. It disables V2 live access by default, scopes credentials to guarded steps, pins actions and prevents public artifact upload while access is held.
- [PR #1130](https://github.com/MaksimBlud/football-ai/pull/1130) overlaps the same four source/forward workflow paths and is an alternative root; do not merge it together with #1119. #1120 remains dependent on #1119.

The frozen candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; historical stability FAILED and prospective outcome gate 0/30. No Brier/LogLoss superiority claim is permitted.

Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. HUMAN-MERGE remains mandatory. No merge, main write, production change, Supabase write/DDL, paid request, or schedule/other-agent change was performed.

---

## 2026-12-09 04:02 UTC — new SportStatsAPI free-tier audit (#1141), offline only

A separate provider candidate was screened because it had not appeared in the existing source-rights register or open PR search. This is an offline documentation audit only; it does not authorize integration.

- [PR #1141](https://github.com/MaksimBlud/football-ai/pull/1141), Draft / HUMAN-MERGE only, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, exact HEAD `b1e74151310d5259aff84e24864be665e1b0e018`.
- Exact-head CI: 7/7 PR workflows SUCCESS plus 1/1 dedicated push workflow SUCCESS. The dedicated audit ran 8 offline tests. An earlier failed attempt was corrected; the final exact HEAD is green.
- SportStatsAPI documents Serie A history from 2016-08-20 and box scores since 2026-04, but the match-statistics endpoint is explicitly not on the Free plan and returns 403 PLAN_REQUIRED for Free keys. The free plan has only basic match details; the corner/card/statistics inputs required by the frozen 19-feature V2 contract are paid-only. Paid access remains excluded.
- Free use is non-commercial with attribution; the FAQ allows private model/own-bets analysis, but that does not unlock match statistics. From 2027-01-01 the Free plan drops to 30 requests/day and a 3-day back/forward match window.
- Terms permit factual-record storage subject to third-party rights, but underlying commercial supplier identities and sublicence documents are not disclosed in the standard plan. The Terms acknowledge corrections long after first publication and do not document per-field first-seen/correction history. Local receipt time + SHA could prove project possession before quote, not upstream first publication.
- The Terms page says published 2026-11-11 while labelling its current version 2026-12-11, future-dated relative to this audit. No account was created; no account-specific applicability is assumed.
- Decision: `HOLD_NO_FREE_MATCH_STATISTICS_AND_UPSTREAM_RIGHTS_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED`. No account/key, API call, download, archive, Supabase access, feature calculation, inference, or outcome read. Candidate SHA, original 19 features/20×2 weights, scaler/imputer, lambdas and all model gates remain unchanged.

This audit is now tracked in #1141; do not repeat it unless provider documentation or terms materially change.

## 2026-12-08 22:55 UTC — exact main/runtime recheck, unlicensed scheduled source-capture incident, and current pre-match metadata

This is a read-only evidence checkpoint added to the existing documentation PR #1121. It does not change main, model artifacts, workflow schedules, Supabase, or any production state.

### Fresh repository and exact PR state

- Default branch remains `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` is still the older 2026-10-18 snapshot, blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Repository visibility is public. Branch metadata reports `protected=false`; repository rulesets endpoint returned an empty list. No protection settings were changed.
- Root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, Ready for review, mergeable, unmerged; exact base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. Current exact-head check-run enumeration: **9/9 SUCCESS**, every check's `head_sha` equals that HEAD. HUMAN-MERGE only.
- [PR #1121](https://github.com/MaksimBlud/football-ai/pull/1121) is the existing Draft documentation PR, exact HEAD before this entry `295ad3c9007793cc97a92b80223f409be6aa2b7c`; current exact-head checks: **7/7 SUCCESS**, all seven checks point to that exact SHA. This new documentation commit requires a new exact-head CI run; previous 7/7 must not be inherited.
- #1130 is the overlapping alternative root and must not be merged alongside #1119. #1136/#1138 remain dependent exact-workflow-path children of #1119. #1120/#1128 and #1129 remain stacked provider-rights/evaluator work, not permission to capture or infer.

### New actual main-branch V2 runs — job logs inspected

**Current-Form Source Capture** — [run #48115920737](https://github.com/MaksimBlud/football-ai/actions/runs/48115920737), main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, job `147653170865`, SUCCESS.

- The job executed the feature-input gate, current-form capture, and artifact upload steps.
- Gate summary: 140 canonical completed primary-event identities; current-season completed prior-day rows 140; ten old-season CSVs plus one current-season CSV; 11 files total; 3,800 old-season historical rows plus 140 current-season rows (3,940 total); frozen candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Source artifact ID `16193766261`, finalized at `2026-12-08T17:15:39Z`; ZIP SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef850bf369`.
- The log shows `SUPABASE_URL` and `SUPABASE_KEY` at job scope. No Supabase write or paid provider call is reported.
- **Rights/control incident:** the SHA-pinned Football-Data policy manifest on the open #1128 chain explicitly sets automated source capture and frozen inference to false, with `authorization=null`. Nevertheless, the still-live main workflow automatically fetched and archived the current-season Football-Data CSV and uploaded it as an Actions artifact in this public repository. Treat this artifact as **quarantined / not cleared for reuse**. Do not repeat source capture, download, feature calculation, or inference until provider-issued written authorization and private-storage conditions are resolved and the default-deny root is on main. This is an observed workflow-control failure, not a claim that the source provider granted permission.

**Free Real-Quote Diagnostic** — [run #48126956039](https://github.com/MaksimBlud/football-ai/actions/runs/48126956039), main SHA, job `147692450467`, SUCCESS.

- The job ran its source fetch/SHA archive and diagnostic step.
- Diagnostic log: historical source `FOOTBALL_DATA_CSV`, 3,800 rows; `feature_rows_with_all_19_observed=0`; `feature_rows_all_median_imputed=0`; `quotes_with_source_observed_after_quote=0`; paid provider requests 0; Supabase writes 0.
- It produced no quote-backed feature rows or forecast. Output artifact ID `16197017789`, ZIP SHA-256 `dd876a16a911d0129e81dc927b4d3be907d27478b27ccb48676c77a464f4cf71`.

**Original Forward-Only** — [run #48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238), main SHA, job `147779554300`, SUCCESS.

- It verified the historical-only source artifact `16197017789`, parent run `48126956039`, ten original pre-prospective CSVs and 3,800 historical fixtures.
- Source ZIP SHA verified. `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `eligible_for_frozen_prospective_cohort=false`, paid provider calls 0, Supabase writes 0.
- Output artifact `16210657344`, ZIP SHA-256 `0c27d25d4effb6da9408575bbb811ef00d11f37d6e8158f28be2675fae306366`.

**Current-Form Forward-Only** — [run #48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679), main SHA, job `147788685005`, SUCCESS.

- It verified source artifact `16193766261`, exact ZIP SHA `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef850bf369`, and parent source run `48115920737` on main. Parent completed at `2026-12-08T17:15:42Z`; source archive was finalized at `17:15:39Z`, before this forward run.
- Source verification reported 10 historical CSVs / 3,800 old-season rows plus 140 current-season rows, 11 files total, current-season feature-input gate count 140, and the unchanged candidate SHA.
- At forward time: `quotes_seen=0`; `v2_current_form_shadow_captured=0`; all seven block counters 0 because there was no quote to classify; `target_outcome_evaluation_gate_open=false`; target outcomes read/scored false; paid calls 0; production/Supabase writes 0.
- Output artifact `16212890348`, ZIP SHA-256 `f68a3c8894d95eab7092f6693ad3ba82997591f9fad0e2ae192005817fc6acfd`.
- This proves archive/parent chronology and a no-quote fail-closed run only. It does not establish a source-before-quote pair or a V2 forecast. Because the source artifact itself is not rights-cleared, do not use it as an admissible source for future V2 calculations.

All four workflow jobs exposed Supabase credentials in job-level environment on main. The root hold #1119 has not been merged, so its credential scoping, default-deny, and artifact-upload gates are not active on main. Do not dispatch or repeat live workflows.

### Fresh Supabase SELECT-only pre-match metadata

Project `besxwboamipygwvrsblz`. Queries selected only fixture identities, source-provenance metadata, and quote timestamps; no score, goal, result, settlement, or odds-price columns were selected.

- `league_finished_results`, SERIE_A / `2026-2027`: **143** raw rows and raw unique fixture identities; **140** canonical identities after the already-frozen aliases (`Inter → Inter Milan`, `Milan → AC Milan`, `Roma → AS Roma`, `Verona → Hellas Verona`, V2-local `Atalanta BC → Atalanta`). Missing `source`: 132; missing `source_competition`: 132; missing `source_updated_at_utc`: 143. Date range 2026-08-22 through 2026-12-07. The capture run's 140 gate count matches the canonical identity count; it is not the 30-forecast evaluation gate.
- `odds_snapshots`, SERIE_A: **625** snapshots / **63** events; **620** satisfy `snapshot_time_utc < created_at < commence_time_utc`; **0** future events have a strictly pre-kickoff snapshot; latest strict pre-match snapshot `2026-10-13T14:48:53.042620Z`. No new prospective quote cohort is available.
- No Supabase writes or DDL were performed.

Supabase's current security issue check independently returns a **CRITICAL** `rls_disabled_in_public` finding affecting five tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL was run. Do not blindly enable RLS without application-safe policies; owner review and policy design are required. Documentation: https://supabase.com/docs/guides/database/database-linter?lint=0013_rls_disabled_in_public

### Additional free-source triage — no candidate admitted

- SportsAPI.app is distinct from SportAPI.ai. Its current Terms describe the Free tier as evaluation/testing/development only, non-commercial, with ambiguous Free raw-retention rights; its Free access is a **three-day trial**, seven-day history, and no continuing free access after trial. Upstream data rights are not disclosed. [Existing audit PR #1139](https://github.com/MaksimBlud/football-ai/pull/1139), exact HEAD `c3e64c4110c80d54414d7dd36a09dd2d6e625b73`, 9/9 exact-head checks SUCCESS. Decision HOLD / no account, key, API call, download, feature calculation, or inference.
- PitchAPI's Terms permit some internal/research uses, but the provider disclaims ownership of third-party competition data; its comparison page says it is not a licensed feed for betting integration. The OpenAPI statistic key/title strings are unconstrained, no exact corner/card key catalogue or semantic parity is established, and no per-field first-observed/correction timestamps exist. [Existing audit PR #973](https://github.com/MaksimBlud/football-ai/pull/973), exact HEAD `388d5eb9355dbce44757ce68d600bdd47b424871`, 10/10 exact-head checks SUCCESS. Decision HOLD; no account, key, API request, data download, feature calculation, or inference.
- The new World Football Database CC BY 4.0 subset is match-results-only and its published scope does not establish full Serie A 19-feature statistics; openfootball is CC0 but provides fixtures/results rather than the needed corner/card history. A newly indexed CC0 45-match regional dataset is synthetic and not real Serie A. None is a replacement for the frozen training source or a prospective 19-feature source. Sources: https://huggingface.co/datasets/mattcrawford/world-football-match-results, https://github.com/openfootball/football.json, https://databasesample.com/datasets/soccer-league-matches-goals-and-cards-dataset.
- The already-audited open-matchday and 11footy sources remain inadmissible because of non-commercial/upstream restrictions, incomplete 19-feature coverage or absent per-row first-observed provenance. No source download or feature calculation was performed.

### Frozen V2 state and scientific boundary

- Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered original features; 20×2 weights; 3,799 training rows through 2026-06-30.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only.
- Historical stability gate remains FAILED. Prospective outcome gate remains **0/30 eligible completed forecasts**.
- No Brier/LogLoss comparison on an admissible independent prospective cohort exists; no claim that V2 beats the market is justified.
- No candidate/feature/weight/scaler/imputer/threshold or production `.pkl` changes, no target-outcome reads, no paid requests, no bets, no promotion, no main merge/update, no schedule change, and no other-agent configuration change occurred.

### Next safe sequence

1. HUMAN-MERGE root #1119 only after reviewing exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` and its 9/9 exact-head checks; do not merge #1130 as a second overlapping root.
2. Keep the provider-rights and private-storage children fail-closed. A green CI result is not a provider licence.
3. Do not reuse the Dec 8 Football-Data source archive or repeat capture/inference until written permission and private retention are established.
4. Continue only offline, rights-safe V2 contract/regression work while the source gate is blocked; after lawful source capture and a new pre-kickoff quote, prove source receipt/ZIP completion < quote snapshot < kickoff with exact SHA.
5. Preserve the separate 30-eligible-prospective-forecast completed-event evaluation gate. Only after it opens may the preregistered independent Brier/LogLoss comparison be run.


## 2026-12-08 11:58 UTC — exact release freshness for alternative datasets

Follow-up to the 11:45 UTC rights triage; metadata only, no dataset asset downloaded.

### 11footy release metadata

GitHub release API returned one release:
- Tag: `11footy-2026-11-10`.
- Release created: 2026-11-10 22:08:24 UTC.
- Published: 2026-11-11 00:13:37 UTC.
- Serie A asset: `italy.serie-a.db.xz`, 35,841,640 bytes.
- The release includes `SHA256SUMS` and `SHA256SUMS.sig`; the README documents OpenSSH signature verification.

The release is 27 days old at this review. It is a useful release-integrity design, but it does not establish a current 2026/27 update, source-provider rights, per-row first-observed times, or parity with the original Football-Data feature values. It remains HOLD and was not downloaded.

### open-matchday latest build metadata

Latest public commit:
- SHA: `022e8f03d119263e5720587f855a284578cf9045`.
- Commit time: 2026-12-08 10:38:07 UTC.
- `build_summary.json` generated: 2026-12-08 10:30:47 UTC.
- Serie A summary: 140 result rows, latest match date 2026-12-07, 240 fixtures, `corners: 0`, and warning `fotmob corners: fotmob blocked earlier in this run; using cache`.
- `LEAGUE_INDEX.md` lists Serie A sources as fixturedownload + ESPN + fd.co.uk.

This is fresh publication metadata, not proof that every row's underlying source was first observed at the build time. The public disclaimer still restricts use to non-commercial purposes and says upstream provider terms apply. The latest summary's corner field/warning also does not establish the coverage required for all 19 original V2 features. No CSV was downloaded or parsed.

No alternative source is admitted. The frozen Football-Data source/rights hold remains unchanged.

## 2026-12-08 11:45 UTC — new free-dataset rights/provenance triage (offline web review only)

A fresh search found two additional top-five-league datasets with useful statistics, but neither is currently admissible for the original V2 source pipeline.

### 11footy dataset — conditional non-commercial research lead; HOLD

Repository: https://github.com/fm-devlab/11footy-dataset
Dataset license: https://github.com/fm-devlab/11footy-dataset/blob/main/LICENSE
Related project: https://github.com/fm-devlab/11footy

Documented positives:
- Top five European leagues, including Italy Serie A, with historical match/team statistics.
- Match/team tables include goals, corners, yellow cards and red cards needed by the frozen V2 feature family.
- Each release declares a `built_at` value; `SHA256SUMS` and an OpenSSH signature are documented, giving a potentially useful release-level integrity chain.
- Dataset is described as rebuilt after each round.

Blocking limitations:
- The dataset license is CC BY-NC 4.0: non-commercial use only. The related application code is separately PolyForm Noncommercial. No commercial or paid-product use is authorized by those terms.
- The inspected dataset README does not provide a complete per-row upstream source lineage or a source-observation timestamp for each match/statistic. A release `built_at` plus signed SHA can attest a release snapshot, but cannot prove when every underlying statistic first became available.
- The dataset distinguishes official-report and live-feed statistic layers; the V2 historical training source uses Football-Data fields. Exact semantic parity for all 19 frozen inputs has not been demonstrated.
- No dataset bytes were downloaded, no adapter was written, and no V2 feature calculation was run.

Decision: retain only as a conditional non-commercial research lead. Before any use, require confirmation that the Football AI project/use is non-commercial, inspect the complete data-source/rights statement, pin a signed release, and run a read-only feature-parity audit against the exact frozen training source. It must not replace the original training source or alter the frozen candidate.

### open-matchday — REJECT for current V2 ingestion

Repository: https://github.com/oladeeayo/open-matchday
Disclaimer: https://github.com/oladeeayo/open-matchday/blob/master/DISCLAIMER.md

Documented positives:
- Includes Serie A and other top-five competitions, with results, corners, cards and shots.
- Publishes a daily build and exposes per-row `source` labels.

Blocking limitations:
- Its terms expressly limit the compilation to informational, non-commercial use and state that underlying provider terms continue to apply.
- The disclaimer identifies upstream sources including Football-Data.co.uk, ESPN, FotMob, Soccerway, OpenLigaDB and fixturedownload, and explicitly says the compilation does not override those providers' terms.
- The README reports uneven coverage: shots/fouls/cards and corner totals are available for only about 19% of result rows; it is not a complete 19-feature history.
- The inspected schema documents a daily publication cadence, not a per-row first-observed timestamp. A repository build time alone cannot establish source-before-quote for every input.

Decision: reject for current automated V2 ingestion. No data downloaded or imported.

### qhtexas/football-dataset — not a rights workaround

Repository: https://github.com/qhtexas/football-dataset/tree/main/datasets/serie-a

Its Serie A README declares PDDL but explicitly identifies Football-Data.co.uk as the underlying source. A downstream PDDL declaration does not establish that the downstream publisher can waive the upstream provider's restrictions. It also does not provide the required per-row source-observation history. Decision: HOLD; no download or use.

### Consequence for V2

These candidates do not remove the existing provider-rights blocker. The current Football-Data manifest remains fail-closed. No source workflow was dispatched, no public CSV was fetched, no quote was read, and no target outcome was accessed. The next valid route is either written permission from the relevant rights holder or a dataset whose own license, upstream rights, source lineage, release timing, and 19-feature semantic parity can all be independently established.

## 2026-12-08 09:05 UTC — source-download budget artifact catalog integrity (PR #1137; exact CI PASS)

**New finding:** the two existing V2 public-source download workflows share a rolling 170-hour per-workflow budget. Their budget reader validates `total_count`, exact page cardinality and stable totals, but its independent marker/legacy catalog loops did not reject malformed or repeated GitHub artifact IDs across pages. A shifting catalog could repeat an ID while omitting another reservation marker without changing the reported total, causing the budget guard to select an incomplete view of recent download attempts.

**PR #1137** ([Draft; child of #1134](https://github.com/MaksimBlud/football-ai/pull/1137)) adds fail-closed positive-integer ID validation and cross-page uniqueness checks for both marker and legacy catalogs, before expired/non-main filtering. Offline regressions cover duplicate IDs across pages in both catalogs and malformed IDs (`true`, zero, negative, string, null). It changes only:
- `serie_a_v2_public_source_download_budget.py`
- `tests/test_serie_a_v2_public_source_download_budget.py`

Base is exact #1134 HEAD `96bbe6395d12c33a6e49c8163b494084c822ce74`; final exact PR HEAD `8ddbc7b04f7ad9032fbaf25e6aa11efcd5aa7206`.

**Exact final-head CI: 3/3 SUCCESS**
- [Market Anchor 1X2 V2 Shadow Validation #48025654346](https://github.com/MaksimBlud/football-ai/actions/runs/48025654346): 12 frozen V2/runtime tests PASS; production `.pkl` guard PASS.
- The same run's `prospective-market-only-restack-validation`: 350 tests PASS; production candidate diff guard PASS.
- [Current-Form Source Capture PR validation #48025654422](https://github.com/MaksimBlud/football-ai/actions/runs/48025654422): 96 source/gate tests PASS. Live rights preflight, budget reservation, source download, recheck and artifact upload were all SKIPPED because `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`; no source was downloaded.

The first candidate HEAD `3c0615fca5cc8a29ccfd846aa52e23bbab8d86e1` correctly failed one pre-existing pagination test because that test reused the same synthetic artifact ID across pages, so the new duplicate-ID guard fired before the test's intended changing-`total_count` assertion. The fixture was corrected to use distinct IDs on each page; the final HEAD above passed all checks. This was a test-fixture correction, not a weakening of the guard.

**Fresh read-only Supabase state (identity/timing metadata only; no score/result columns selected):** Serie A 2026–27 has 143 rows and 143 distinct fixture keys, with 132 missing `source`, 132 missing `source_competition`, and all 143 missing `source_updated_at_utc`. Last match date is 2026-12-07; latest persistence is 2026-12-08 01:49:17 UTC. The 143 identity rows exceed the 30-event *feature-input* count, but do not open the separate target-outcome evaluation gate and do not prove source provenance.

**Saved Serie A odds metadata:** 625 snapshots / 63 events; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; zero strictly pre-kickoff snapshots belong to future events. Latest strictly pre-kickoff quote time remains 2026-10-13 14:48:53 UTC. No new prospective quote cohort is available.

**Frozen candidate unchanged:** `MARKET_ANCHOR_1X2_V2` artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED. Target-outcome evaluation remains CLOSED; no eligible prospective 30-forecast cohort or Brier/LogLoss comparison exists.

Provider rights remain unresolved in the SHA-pinned Football-Data manifest: automated source capture and frozen inference are denied pending provider clarification; AI model training, commercial use and public-product use are also denied. No live source request was attempted. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; root #1119 remains open for HUMAN-MERGE. No PR was merged, no Supabase write/DDL, paid request, protected outcome read, production `.pkl` change, model/feature/weight/lambda change, or schedule change occurred.

---

## 2026-12-08 08:05 UTC — alternative free-source rights triage (offline only)

The current source-rights review was consolidated to avoid repeating provider audits. No provider request, account/key creation, source download, quote read, or Supabase operation was performed.

| Candidate | What the public evidence supports | Unresolved blocker | Decision |
|---|---|---|---|
| Football-Data.co.uk | Public CSVs cover the frozen historical source set | Fair-use policy limits light automation to twice weekly and excludes automated AI/data-training use absent permission; no source-update timestamp | HOLD |
| Big Balls Sports Data ([#952](https://github.com/MaksimBlud/football-ai/pull/952)) | Terms permit private storage and internal model training/evaluation; statistics endpoint is described as Free by OpenAPI/FAQ | Serie A capability matrix conflicts on Free vs Edge; upstream Football-Data.org attribution does not prove field-level sublicense; latest detailed 2026/27 coverage snapshot is 110 matches (2026-11-29) while standings imply 130 by 2026-12-02; no authenticated Free response; `stats_as_of` is last-write, not first-observation/correction history | HOLD_NO_INTEGRATION |
| 5DollarFootballAPI ([#1026](https://github.com/MaksimBlud/football-ai/pull/1026)) | Terms allow internal models and cached responses | Free full-statistics entitlement conflicts across pricing/Serie A pages; data-quality coverage is Pro/Ultra; Free odds are Bet365-only and cannot replace the frozen multi-book market anchor; no clear quote timestamp/freshness contract | HOLD |
| API-Football ([#1016](https://github.com/MaksimBlud/football-ai/pull/1016)) | Free tier advertises 100 requests/day and statistics fields | Third-party data rights/required authorization, 2026/27 per-field completeness, historical season entitlement, and source-first timestamp semantics are unverified | HOLD |
| PitchAPI ([#973](https://github.com/MaksimBlud/football-ai/pull/973)) | Free plan advertises current/previous season and statistics at a high level | No explicit API-data licence/upstream identity; exact corners/card field semantics, 19-feature parity, per-fixture completeness, and first-observation/correction times are unverified | HOLD |
| Highlightly ([#1084](https://github.com/MaksimBlud/football-ai/pull/1084)) | Free Basic plan advertises Serie A statistics | Terms section 7.3 prohibits betting/wagering use; written provider permission would be required | REJECT_FOR_CURRENT_USE |

No candidate currently clears all required conditions together: lawful automated/private retention for this betting-related internal research, explicit Free entitlement for all original V2 input fields and required historical depth, per-fixture coverage, and a defensible source-receipt-before-quote SHA archive. Do not select a provider merely because an endpoint is publicly documented or a Free badge appears on one page. Big Balls remains the most promising rights-text candidate, but it is not authorized and no key/request is approved.

The original V2 market anchor remains the existing multi-book saved market; no single-book provider quote can replace it. The candidate, 19-feature order, 20×2 weights, scalers/medians, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate, and closed 30-primary-completed-forecast outcome gate remain unchanged.

---

## 2026-12-08 08:03 UTC — exact original-forward workflow path restacked on current root

### Exact trigger provenance

A fresh read of main `.github/workflows/serie-a-v2-forward-preview.yml` confirmed that its `workflow_run` gate checked success, `head_branch == main`, and `event == workflow_dispatch`, but relied on the display-name subscription `Serie A Odds Snapshots` without checking the source workflow path. A duplicate-name workflow could therefore satisfy the event gate if the live-access hold were later enabled.

The older exact-path PR [#1047](https://github.com/MaksimBlud/football-ai/pull/1047) was still open/Draft but based on the stale #1046 chain (base SHA `b7ae21632862fc41c0141e522ce15c85531eea04`). Its exact-path patch was independently reviewed and had historical exact-head tests, but it was not safe to merge from that stale base.

The patch has now been restacked as Draft child [#1136](https://github.com/MaksimBlud/football-ai/pull/1136) on the exact current root #1119 head `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. It requires:
```
github.event.workflow.path == '.github/workflows/serie-a-odds-snapshots.yml'
```
and adds an exact static regression plus a dedicated Python 3.11/3.12 validator. Manual dispatch and existing schedules are unchanged; no paid workflow was dispatched, no provider call was made, and no quote/source/outcome data was read.

Exact #1136 HEAD: `e471cabd77a9ed80220ae387d6c190d0f3d849f7`.

- Branch push validation [#48015550689](https://github.com/MaksimBlud/football-ai/actions/runs/48015550689): **2/2 matrix jobs SUCCESS**, exact HEAD.
- PR-event validation [#48015576841](https://github.com/MaksimBlud/football-ai/actions/runs/48015576841): **2/2 matrix jobs SUCCESS**, exact HEAD.
- Both Python versions completed the trigger-contract tests and production `.pkl` diff guard successfully.
- #1136 remains Draft/HUMAN-MERGE and must not be merged before #1119.
- Stale #1047 was closed as superseded by #1136; no code was merged.

### Fresh data and main status

SELECT-only Supabase metadata check (no scores, goals, result, settlement or odds values selected):

- Serie A 2026-2027 `league_finished_results`: **143** rows / raw fixture identities; 132 rows have null `source`; all 143 have null `source_updated_at_utc`; latest persisted metadata is 2026-12-08 01:49:17.161745 UTC; latest fixture date 2026-12-07.
- Serie A `odds_snapshots`: **625** snapshots / **63** events; **620** satisfy `snapshot_time_utc < created_at < commence_time_utc`; **0** future events have a strictly pre-match quote; latest strict pre-match snapshot 2026-10-13 14:48:53.042620 UTC.
- No new source-before-quote pairs exist for the additional identities. The previous current-form archive (130 canonical identities) cannot be treated as a complete match for the current 140 canonical identity set.
- No new scheduled Current-Form Source Capture run was visible on main after the latest known successful parent [#47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205). The workflow remains enabled; no schedule was edited or dispatched.

Root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, unmerged, and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; all **8/8** exact-head PR validations remain SUCCESS. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.

Original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 frozen features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, and eligible prospective completed forecasts 0/30. No Brier/LogLoss superiority claim is available.

No main update, merge, production `.pkl` change, model/feature/weight/lambda change, Supabase write/DDL, paid request, source download, protected target-outcome read, inference, refit, threshold tuning, bet, promotion, schedule change or other-agent configuration change occurred.

---

## 2026-12-08 06:56 UTC — fresh identity-only Supabase delta and exact root status

### Current main, root hold, and branch protection

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; its GitHub branch metadata explicitly reports `protected=false`, `protection.enabled=false`, and required status-check enforcement `off`. No repository setting was changed.
- Root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, unmerged, and mergeable. Exact base is main `84c9f61e0750e73d052a600b201c04a912edb5ae`; exact head is `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. Fresh exact-HEAD PR-event enumeration returned 8 workflow runs and all 8 concluded SUCCESS. Separate push validation [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) passed 118 tests and the production `.pkl` guard. HUMAN-MERGE remains mandatory.
- Provider-rights child [PR #1120](https://github.com/MaksimBlud/football-ai/pull/1120) remains Draft on #1119 at exact head `5a38cd338f4b89db4735374835d84b6d6eaaf84b`; its two exact-head checks remain successful. The rights manifest still denies automated capture and inference; provider authorization is null.
- #1134 remains Draft at `96bbe6395d12c33a6e49c8163b494084c822ce74`; its two source-first/frozen-shadow push validations and PR-event validation remain successful. No merge occurred.

### Fresh identity-only Supabase delta

A new SELECT read only `match_date`, `home_team`, and `away_team` for Serie A 2026/27. No scores, goals, result, settlement, or odds values were selected.

- Current rows: **143 raw fixture identities**.
- Applying the already-frozen runtime aliases (`Inter → Inter Milan`, `Milan → AC Milan`, `Roma → AS Roma`, `Verona → Hellas Verona`) plus the V2-local `Atalanta BC → Atalanta` alias yields **140 canonical identities**.
- The three canonical collapses remain the already-known duplicate Atalanta/Atalanta BC rows for 2026-08-23 vs Sassuolo, 2026-08-31 vs Bologna, and 2026-09-05 at AS Roma. This confirms that alias collapse is intentional frozen behavior; do not replace it with a blanket duplicate rejection.
- Ten additional identities now appear after the previous 2026-11-30 cutoff: four fixtures dated 2026-12-04/05, four dated 2026-12-06, and two dated 2026-12-07.
- All ten new rows have `source IS NULL`, `source_competition IS NULL`, and `source_updated_at_utc IS NULL`; they were persisted between `2026-12-08T01:49:13Z` and `2026-12-08T01:49:17Z`. Persistence time is not a source-update timestamp and does not establish source-before-quote provenance.
- The last attested current-form archive remains artifact `16088171169`, SHA-256 `5a866a7525251edd723fc0ff0f4f4af4a78351c57e07ccf8d14680ef25ac167b`, with 130 canonical current-season feature-input identities. The latest metadata snapshot now has 140 canonical identities: **do not treat that old archive as a complete match to the current identity set**. The source-first adapter must fail closed until a separately permitted archive proves exact identity-set equality and SHA.
- No new scheduled Current-Form Source Capture run was visible on main by this check; latest remains [#47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205), completed 2026-12-07 17:37:39Z. The main workflow is still live because #1119 is not merged; no schedule was edited or triggered by this audit.

### Pre-match market availability and evaluation boundary

- Fresh SELECT-only odds metadata remains 625 snapshots / 63 events, 620 satisfying `snapshot_time_utc < created_at < commence_time_utc`, and **0 future events** with a strictly pre-match quote. Latest admissible snapshot remains 2026-10-13 14:48:53 UTC.
- Consequently no source-before-quote pair exists for the new ten identities; no forecast can be honestly produced from them.
- The market-only prospective evaluator in the #1129 chain remains the allowed comparison path after 30 unique eligible completed forecasts. The separate full three-way review remains suppressed while its non-legacy incumbent identity/SHA is unpinned; no incumbent was invented and no legacy XGBoost model was used.

### Rejected false-positive change — PR #1135

- A proposed blanket rejection of canonical alias-collapsed identities was tested in Draft child PR #1135 and **closed without merge**.
- Exact-head CI [#48006268989](https://github.com/MaksimBlud/football-ai/actions/runs/48006268989) reported 404 passed / 3 failed because existing frozen evaluator regressions explicitly require Atalanta/Atalanta BC alias collapse. The positive-control fixture also exposed the existing `Roma → AS Roma` runtime alias.
- The branch was reset and verified at parent #1134 HEAD `96bbe6395d12c33a6e49c8163b494084c822ce74`; PR #1135 has zero changed files. No frozen alias contract was changed. Do not repeat this proposal.

### Frozen model and safety

Candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, and eligible prospective forecasts 0/30 remain unchanged. No target outcomes were read. No Supabase writes/DDL, paid calls, source downloads, production `.pkl` changes, model refit, threshold tuning, bets, promotion, main update, merge, schedule change, or other-agent configuration change occurred.

---

## 2026-12-08 02:56 UTC — exact PR-event validation and artifact-level forward evidence

This checkpoint records the additional PR-event validation and exact artifact metadata verified after the prior 02:08 UTC note. Main and the frozen candidate remain unchanged.

### PR #1134: third exact-head CI path confirmed

- PR [#1134](https://github.com/MaksimBlud/football-ai/pull/1134) remains Draft, based on exact parent #1133 HEAD `8e6339b34356e8b97172ae232eb7f8c570015e73`; final head remains `96bbe6395d12c33a6e49c8163b494084c822ce74`.
- In addition to its two exact-branch push validations, PR-event run [#47968108237](https://github.com/MaksimBlud/football-ai/actions/runs/47968108237) completed SUCCESS with both jobs successful.
- Job `147146929658` explicitly asserted `HEAD == 96bbe6395d12c33a6e49c8163b494084c822ce74`, ran **343 tests**, and its `git diff origin/main...HEAD -- '*.pkl'` guard passed.
- Job `147146929975` validated the synthetic merge commit `86ff0b0c18821d7849f27d6839acf5420039dfdc` and passed **12** frozen-shadow/runtime tests.
- This is offline/synthetic validation only; it is not a live source capture or a V2 forecast. #1134 remains a child of #1133 and must not be merged independently of the complete source-rights/root chain.

### Exact output-artifact evidence from main Current-Form Forward-Only

- Main run [#47928197479](https://github.com/MaksimBlud/football-ai/actions/runs/47928197479) completed SUCCESS on main `84c9f61e0750e73d052a600b201c04a912edb5ae`; its offline test step passed **53 tests**.
- Its forward report verified source artifact `16088171169`, ZIP SHA-256 `5a866a7525251edd723fc0ff0f4f4af4a78351c57e07ccf8d14680ef25ac167b`, with 10 historical CSVs / 3,930 rows plus 130 current-season feature-input rows. Parent source run `47880850205` was SUCCESS and completed at `2026-12-07T17:37:39Z`; source observation was `17:37:34Z`.
- The actual forward report at `2026-12-07T21:55:20Z` recorded `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. It therefore produced **no forecast**.
- Despite zero quotes/forecasts, the main workflow uploaded Actions artifact `16108039363` (443,028 bytes), ZIP SHA-256 `e6406c691fd591e20b9495b6ea9b35b4be23e68fc1e491a2dfe2cb287b3ba8fd`. The repository is public; this is additional concrete evidence that the unmerged default-deny/private-artifact hold remains necessary. Do not treat successful upload as provider permission or as an approved durable archive.

### Current read-only pre-match market metadata

A fresh SELECT used only `league`, `event_id`, `snapshot_time_utc`, `created_at`, and `commence_time_utc` from `public.odds_snapshots`; no odds values or outcomes were selected. For Serie A: **625** rows, **63** distinct events, **620** rows satisfying `snapshot_time_utc < created_at < commence_time_utc`, latest snapshot `2026-10-13 14:48:53.042620Z`, and **0** future events with that strict ordering. No new prospective market quote is available.

### Binding state

Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Root hold #1119 is still open and unmerged; the current main workflows remain live until the owner manually merges the reviewed root. Original candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate and 0/30 prospective outcome gate are unchanged. No outcomes were read, no Brier/LogLoss comparison exists, and no superiority claim is available.

No merge, main update, production `.pkl` change, Supabase write/DDL, paid request, schedule change, promotion, bet, or other-agent configuration change occurred.

---

## 2026-12-07 21:02 UTC — provider-evidence timestamp repair and exact evaluator restack

This checkpoint supersedes the earlier #1128/#1129 head references below. Main and all protected model state remain unchanged.

### Exact new CI-confirmed work

- PR [#1128](https://github.com/MaksimBlud/football-ai/pull/1128) now has exact HEAD `e78fc31c31b9796ad23dcaa4c89da16f652be625`. The provider-policy report's two unresolved literal `${checked}` placeholders were replaced with the exact manifest review timestamp `2026-12-07T16:56:35Z`. A regression now requires both manifest review timestamps and both page-update dates to appear in the report, with no unresolved template marker. Exact source-first validation [#47917724655](https://github.com/MaksimBlud/football-ai/actions/runs/47917724655): SUCCESS, **350 tests passed**, compile passed, production `.pkl` diff guard passed.
- PR [#1129](https://github.com/MaksimBlud/football-ai/pull/1129) was restacked on that exact #1128 HEAD using a two-parent commit that preserves both branch histories. Exact base: `e78fc31c31b9796ad23dcaa4c89da16f652be625`; exact HEAD: `0c3508dc13780199da9b726312254c26e4ffd033`; compare is **34 ahead / 0 behind**. Exact PR validation [#47917763027](https://github.com/MaksimBlud/football-ai/actions/runs/47917763027): SUCCESS; prospective/source-first regression suite **324 passed**, original shadow/runtime suite **12 passed**, production `.pkl` diff guard passed.
- The report correction changes documentation/tests only. Candidate SHA, original 19-feature order, 20×2 weights, scalers/medians, `active_lambda=0`, `shadow_lambda=1`, cohort protocol, and both frozen gates are unchanged.
- PR #1124 remains Draft and superseded by #1125. The #1125 head contains the #1124 source-first commit plus CI repair; #1126–#1129 continue from the repaired #1125 chain. Do not merge #1124 separately.

### Fresh read-only Supabase metadata and security advisory

Project `besxwboamipygwvrsblz`; only aggregate counts, fixture identities and pre-match quote timestamps were selected. No score/result/outcome columns were queried.

- Serie A 2026/27 `league_finished_results`: **133 rows / 133 raw identities**, latest match date `2026-11-30`; all 133 have `source_updated_at_utc IS NULL`. V2's existing alias normalization accounts for the previously documented 130 canonical identities; no count-only substitution was used.
- Serie A `odds_snapshots`: **625 rows**, **620** strictly pre-match rows, **63** distinct events, **0** future events with a strictly pre-match quote; latest eligible pre-match snapshot `2026-10-13 14:48:53 UTC`.
- Supabase security advisor (2026-12-07 20:56 UTC): RLS disabled on `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`; RLS enabled but no policies on `competitions`, `match_stats`, `matches`, and `standings`. No DDL or data mutation was performed. These findings need a separate policy design; do not blindly enable RLS without application-safe policies.

### Remaining blockers

- Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; the default-deny root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) is not merged. #1130 overlaps the same four live workflows and must not be merged as a second independent root.
- The current rights manifest still denies automated source capture and frozen inference; provider authorization is `null`. Public Actions artifacts remain a privacy concern until the root hold and private-storage requirements are resolved.
- The prospective target-outcome gate remains **0/30** eligible completed primary forecasts. No target outcomes were read; no Brier/LogLoss comparison exists.
- The 133 identity rows lack `source_updated_at_utc`; the frozen identity-only gate remains metadata-only and does not infer a provider update timestamp from persistence time.

No PR was merged, main was not changed, no source/odds provider was called, no protected outcomes were opened, no Supabase writes/DDL occurred, and no schedule, production `.pkl`, original weights, or other agent settings changed.

---

## 2026-12-07 17:50 UTC — fresh main live source/forward proof and corrected workflow map

This checkpoint supersedes contradictory earlier #1119/#1130 descriptions and the stale statement that no 2026-12-07 source/forward runs existed.

### Fresh main and actual scheduled source capture

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main is still the older 2026-10-18 checkpoint.
- [Current-Form Source Capture run #47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205) completed SUCCESS on that exact main SHA at 2026-12-07 17:37 UTC. Its exact job ran 19 source-capture tests successfully.
- It created artifact [16088171169](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205/artifacts/16088171169), ZIP SHA-256 `5a866a7525251edd723fc0ff0f4f4af4a78351c57e07ccf8d14680ef25ac167b`.
- The archive manifest records 11 source files: ten frozen historical seasons (3,800 matches) plus current 2026/27 CSV with 130 completed prior-day rows. Current CSV SHA-256: `e996b9bf57361aadbbabe7d173202f713e20d549808664cb81d18a88af1f416c`. Candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; feature count 19; paid provider calls 0; Supabase writes 0.
- The feature-input gate selected only `match_date,home_team,away_team`, counted 130 canonical completed fixture identities, and passed the preregistered minimum of 30. The separate prospective target-outcome evaluation gate remains CLOSED; manifest and logs say no target outcomes were read or scored.
- Artifact bytes were downloaded and independently hashed. Only the manifest and ZIP file listing were inspected for this audit; the protected 2026/27 CSV score/result columns were not opened.

### Immediate forward run: source attestation passed, no quote/prediction

- [Current-Form Forward-Only run #47881058911](https://github.com/MaksimBlud/football-ai/actions/runs/47881058911) completed SUCCESS on the same main SHA. Exact test step: **53 passed**.
- Its artifact [16086237876](https://github.com/MaksimBlud/football-ai/actions/runs/47881058911/artifacts/16086237876), ZIP SHA-256 `6dbb101e7d030f2ac8b90047a45f3ab72c2ae5bc1cc28b170a3bd4267f3b201f`, contains a source-verification report plus the exact source ZIP.
- It verified source artifact 16088171169 and its ZIP SHA; source parent run 47880850205 was SUCCESS on main SHA, created 17:36:43Z and completed 17:37:39Z, before the forward audit time 17:38:16Z. Source observed at 17:37:34Z. Source age at verification: 42 seconds.
- Forward report: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `source_artifacts_used=[]`, `no_bet=true`, `active_lambda=0`, `shadow_residual_lambda=1`, target outcomes read/scored false, paid calls 0, production/Supabase writes 0.
- This is real source-archive + parent-run attestation, **not** a source-before-quote matched forecast. There was no quote to evaluate and no V2 prediction was produced.

### Exact read-only Supabase reconciliation (metadata only)

Project `besxwboamipygwvrsblz`; queries selected fixture identity/timestamp fields and aggregate counts only.

- Serie A 2026/27 `league_finished_results`: 133 raw rows and 133 raw (date,home,away) identities; 130 canonical identities after the V2-local `Atalanta BC → Atalanta` alias; all 133 lack `source_updated_at_utc`; date range 2026-08-22 to 2026-11-30; latest persistence 2026-12-02 10:41:35Z.
- The three excess raw identities are duplicate Atalanta/Atalanta BC labels for the same three fixtures (2026-08-23 vs Sassuolo, 2026-08-31 vs Bologna, 2026-09-05 at Roma). The source run's 130 canonical count is therefore consistent; it is not a missing-three-fixtures discrepancy.
- Serie A `odds_snapshots`: 625 total rows, 620 strict historical pre-kickoff rows satisfying `snapshot_time_utc < created_at < commence_time_utc`, 63 distinct events, **0 future events** satisfying the same strict ordering; latest snapshot 2026-10-13 14:48:53Z.
- No current saved quote is available for a prospective source-before-quote match.

### Critical integration hold: live source workflow still ran on main

Main's current `.github/workflows/serie-a-v2-current-form-source-capture.yml` still exposes Supabase credentials at job scope, has no `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` guard, and uploads with `if: always()`. Main's current-form forward workflow likewise has job-level credentials and an unguarded live step. The two successful runs above prove that the unmerged hold has not yet taken effect on main.

The provider-rights evidence restack #1128 still records automated source capture/inference permission false and provider authorization null; the repository is public and the archive was stored as a public-repository Actions artifact. Therefore the successful run is technical provenance only, **not evidence of provider permission**. Do not treat this artifact as cleared for ongoing automated use. The default-deny workflow root must be manually merged before further scheduled live capture is considered safe.

### Corrected exact PR map: #1119 and #1130 overlap

The exact current diffs were re-read, not inferred from PR descriptions:

- #1119 HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` changes the recovery workflow, frozen-shadow validation workflow, **and all four** active original-V2 source/forward workflows. In those four workflows it sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, gates the live source/quote/inference steps and artifact uploads, removes job-level Supabase/GitHub credentials, scopes credentials to gated steps, sets checkout `persist-credentials: false`, and pins checkout/setup-python/upload-artifact by immutable SHA. Exact head has **9/9 successful check-runs**; branch push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) passed 118 tests and the production `.pkl` guard.
- #1130 HEAD `b0d7c156b31ec5c4335e5143521a9961ab297d1e` changes the same four active workflows, adds explanatory comments, a dedicated offline access-hold validation workflow, and extra contract tests. Its current exact head also pins immutable Action SHAs (the older `66f4...` revision with mutable tags is superseded). Exact head has **9/9 successful check-runs**; dedicated push run [#47859553184](https://github.com/MaksimBlud/football-ai/actions/runs/47859553184) passed 8 tests and the `.pkl` guard.
- Thus #1119 and #1130 are overlapping alternatives for the same four workflow changes, not two independent protections. Prefer #1119 as the broader single root because it includes recovery/frozen-shadow protections and the wider workflow inventory test. Do not merge both histories. If #1130's unique standalone validator is desired, restack only that workflow/test value on top of #1119 while retaining the exact immutable pins.
- HUMAN-MERGE remains mandatory; no PR was merged and main was not changed in this audit.

### Source-first identity binding remains a separate unmerged code dependency

PR #1127 adds exact equality between canonical Supabase fixture metadata identities and the current CSV fixture identity set, hashes both sorted sets, and rejects same-count/different-fixture source data before downloading the ten historical CSVs or creating an output directory. This is not yet on main. Its purpose is materially stronger than comparing only counts and should remain in the #1124–#1129 source-first chain; do not duplicate it in a new branch.

### Exact current CI state

- #1119: 9/9 exact-head checks SUCCESS.
- #1130: 9/9 exact-head checks SUCCESS.
- #1121 documentation branch before this checkpoint: 7/7 exact-head checks SUCCESS on `aa5afaf6cc7b31d2eeb749df61fd74010a8ac54a`; this new documentation commit requires its own CI and must not inherit those results.
- #1128: exact-head `offline-regression` check SUCCESS on `ba3c6cd6cf4b6e396d38d7e2a24883e5eb2ab0b1`; 349-test run [#47873702839](https://github.com/MaksimBlud/football-ai/actions/runs/47873702839). It remains a stacked Draft on #1127.

### Frozen model and evaluation state

Original candidate, 19-feature order, 20×2 weights, scaler/imputer, protocol, and candidate SHA remain unchanged. `active_lambda=0` remains exact market fallback; `shadow_lambda=1` remains research-only. The source run's 130 completed feature-input identities do **not** open the separate target-outcome evaluation gate: eligible prospective forecasts remain 0/30, no outcomes were read, no Brier/LogLoss comparison exists, and no superiority claim is justified. No production `.pkl`, Supabase write/DDL, paid API request, model refit, threshold tuning, bet, publication, or promotion occurred.

---

# Football AI — Project Continuity

## 2026-12-13 18:48 UTC — Fresh exact-head and pre-match checkpoint

Fresh read of canonical `main`:
- Main commit: `84c9f61e0750e73d052a600b201c04a912edb5ae` (committed 2026-12-06 11:05:01 UTC).
- Main `PROJECT_CONTINUITY.md` blob: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- The current documentation branch is separate; no main update or merge was made.

### Frozen original candidate re-read

- Protocol: `experiments/market_anchor_1x2_v2_protocol.json`, blob `65729e9639720e67624c1481190aa22ae606f151`.
- Frozen candidate manifest: `research/models/market_anchor_v2_serie_a_frozen_candidate.json`, blob `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Candidate artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exact ordered feature count: 19; weight matrix: 20×2; training rows: 3,799; training cutoff: 2026-06-30.
- `active_lambda=0` / `MARKET_FALLBACK`; `shadow_residual_lambda=1`; historical stability gate remains FAILED.
- Protocol requires 30 eligible completed primary Serie A prospective forecasts before the first target-outcome read. No target outcomes were read in this checkpoint.

### Read-only Supabase pre-match aggregate — 2026-12-13 18:48:18 UTC

Only `public.odds_snapshots` timestamp/event metadata was selected; no odds prices, score, result, settlement or target-outcome columns were selected:
- 3,966 total snapshots across 327 event IDs.
- 3,915 rows / 327 event IDs satisfy strict `snapshot_time_utc < created_at < commence_time_utc`.
- 51 rows do not satisfy that strict chronology and are not admissible as proven pre-match observations.
- 0 future events have a strict saved quote.
- Latest strict snapshot: `2026-10-13 14:48:53.042620 UTC`.
- Query observation time: `2026-12-13 18:48:18.461913 UTC`.
- Supabase writes/DDL: 0.

### Main runtime and root-hold status

- The latest 100 main-branch Actions runs contained no successful run for the four target V2 source/diagnostic/forward workflow paths. The only matching target-path run in that sample was Current-Form Forward-Only run [49112364919](https://github.com/MaksimBlud/football-ai/actions/runs/49112364919), event `workflow_run`, conclusion `skipped`; its only job was skipped and no live step executed. The event payload does not establish which upstream condition caused the skip, so no more specific cause is claimed.
- Main's current-form source/forward workflow definitions still have live access enabled by default and job-level credentials. They remain unmerged.
- PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) exact HEAD `2ad94f559a4e43a65379d9857c7d625e6908bf6f` is open, non-Draft, direct-main and mergeable. Its branch sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, scopes Supabase/GitHub credentials only to gated live steps, preserves existing cron expressions, and uses immutable checkout/setup-python SHAs. Exact-head PR workflow runs independently re-read: **8/8 SUCCESS**. This supersedes older 9/9 wording in earlier notes; use the raw 8-run result.
- PR [#1094](https://github.com/MaksimBlud/football-ai/pull/1094) exact HEAD `bf9a7308bf85a7074246c60c0b523b9e68eec107`: **7/7 exact-head PR workflow runs SUCCESS**. It enforces `snapshot_time_utc < created_at < kickoff` and `created_at <= capture_clock`; it does not make privileged direct service-role timestamp edits impossible.
- PR [#1171](https://github.com/MaksimBlud/football-ai/pull/1171) exact HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`: **7/7 exact-head PR workflow runs SUCCESS**. It pins the core Python 3.11.18 regression runtime only; it does not claim to reproduce the original training environment.
- PR [#1175](https://github.com/MaksimBlud/football-ai/pull/1175) exact HEAD `c262472481c2b2e278fd401894e04b199a1c106e`: **7/7 exact-head PR workflow runs SUCCESS**; stacked on #1146, not a standalone merge candidate.
- PR [#1177](https://github.com/MaksimBlud/football-ai/pull/1177) exact HEAD `37246d53f632f7f888c0a31686db08ea1dcf272b`: **3/3 exact-head PR workflow runs SUCCESS**; Draft and stacked on #1176.
- PR [#1178](https://github.com/MaksimBlud/football-ai/pull/1178) exact HEAD `e02d17d5481d1b82b4ad272c60fe010910bdfdce`: **1/1 exact-head PR workflow run SUCCESS**; Draft child of #1177.
- PR [#1179](https://github.com/MaksimBlud/football-ai/pull/1179) exact HEAD `62a1cc7d7df92100c1b3c9d89004c4291e5e1047`: **7/7 exact-head PR workflow runs SUCCESS**; Draft, source remains HOLD.
- PR [#1170](https://github.com/MaksimBlud/football-ai/pull/1170) exact HEAD `42b2bb30694be66db46fcc0da2161d9f06ad9049`: **6/6 exact-head PR workflow runs SUCCESS**; non-Draft source audit remains HOLD.

### New source-candidate evidence: soccer-dataset (#1170)

The repository's CC-BY-4.0 claim does not clear upstream API-Football / football-data.co.uk rights for automated capture, durable storage or V2 inference. Its `match_stats.known_at` is kickoff +105 minutes, `stats_fetched_at` is absent on 74% of rows, and odds `known_at` is described as at/around kickoff. It cannot prove `source_observed_at < quote_observed_at < kickoff`. No dataset rows were downloaded or opened. Decision: HOLD, no integration.

### Scientific status

- No new strict future quote; no new prospective shadow forecast.
- Prospective primary evaluation gate remains 0/30.
- No prospective Brier/LogLoss is available; no V2-over-market claim is supported.
- Original candidate, feature order, weights, scaler/imputer, lambdas, thresholds, production artifacts and all evaluation gates remain unchanged.

HUMAN-MERGE only. No PR was merged, no main ref was changed, no Supabase write/DDL or paid provider request occurred, no production `.pkl` was changed, no schedule or other agent setting was changed.

## 2026-12-07 17:02 UTC — provider-page date correction and exact source-rights CI

### Fresh official-policy recheck and correction in #1128

The official Football-Data data page currently displays `Updated: 04/12/26` (2026-12-04), not 2026-12-03 as recorded in the previous local data-page note. The official contact/fair-use page also displays 04/12/26. Both pages were opened and reviewed on 2026-12-07T16:56:35Z:
- Data page: https://football-data.co.uk/data
- Contact/fair-use page: https://football-data.co.uk/contact.php

The earlier #1128 manifest therefore contained a stale data-page update date. It was corrected on the existing Draft branch `research/v2-provider-policy-evidence-on-1127-20261207-run11`:

- New #1128 HEAD: `ba3c6cd6cf4b6e396d38d7e2a24883e5eb2ab0b1`.
- Data-page note: `research/source_rights/evidence/football_data_data_page_20261204.md`, SHA-256 `06083c1383886f74b60692d9e68f660ae60d19fcd7f0b385432da73b38723d43`.
- Contact/fair-use note SHA-256: `0a56be18ee39391c51a75d4503389528eaf4853875c040b2425322a533434f3c`.
- Both review timestamps: `2026-12-07T16:56:35Z`.
- Manifest Git blob SHA-1: `72d2e4860791d20ded40ed93d7534089ffe297e3`; `market_anchor_v2_workflow_access_preflight.py` pins this exact blob.
- Checked-in tests now assert the data-page date/path and that evidence-note dates/review timestamps match the manifest.

The first updated-branch run [#47873316315](https://github.com/MaksimBlud/football-ai/actions/runs/47873316315) failed three tests: one fair-use-note SHA mismatch and two consequences of a source-capture test clock earlier than the refreshed review timestamp. The SHA was recalculated from the exact committed note bytes and the affected test clocks were advanced to 2026-12-07 17:00 UTC. No production or rights semantics were relaxed.

The final exact-head run [#47873702839](https://github.com/MaksimBlud/football-ai/actions/runs/47873702839) succeeded: **349 passed**, guarded entrypoints compiled, and the production-model-artifact guard passed. #1128 remains Draft and stacked on #1127.

The rights manifest still explicitly denies automated source capture, frozen inference, AI training, commercial use, and public-product use; `authorization=null`. The two-download weekly ceiling is not authorization. No CSV was downloaded, no provider was contacted, and no quote/target outcome was read. The new CI proves offline policy-evidence integrity only, not permission.


## 2026-12-07 16:50 UTC — fresh main, exact PR overlap, and pre-match data recheck

**Read-only source of truth:** main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (the 2026-10-18 snapshot). This checkpoint is added only to this documentation PR branch. No main update or merge occurred.

### Corrected exact overlap: #1119 is the broader root hold; #1130 is redundant

A fresh file-list and byte-content comparison supersedes the earlier incorrect review statement that #1119 did not touch the four active forward/source workflows.

- #1119 HEAD: `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; changed files include all four active workflows (`serie-a-v2-forward-preview.yml`, `serie-a-v2-current-form-source-capture.yml`, `serie-a-v2-current-form-forward-preview.yml`, `serie-a-v2-free-real-quote-diagnostic.yml`), plus recovery, frozen-shadow validation, and two test files.
- #1130 HEAD: `b0d7c156b31ec5c4335e5143521a9961ab297d1e`; changed files include those same four active workflows, a dedicated validation workflow, and the manual-trigger test file.
- Exact branch fetches of each of the four overlapping YAML files show byte-identical executable content. Each #1130 copy differs from #1119 only by one explanatory comment line.
- #1119 adds `tests/test_serie_a_v2_workflow_external_access_hold.py` (1,058 lines). It already checks default-deny across all four active workflows plus recovery, live-step and artifact gates, credential scope, unchanged cron strings, immutable Action SHA pins, checkout `persist-credentials: false`, and the inventory of unlisted live-capable steps. The #1119 frozen-shadow workflow explicitly invokes this test file.
- Exact #1119 push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) and all eight PR validation runs succeeded. Exact #1130 push run [#47859553184](https://github.com/MaksimBlud/football-ai/actions/runs/47859553184) and all eight PR validation runs also succeeded, but its additional checks do not add a new live-workflow behavior absent from #1119.

**Integration conclusion:** #1119 is the broader root-hold PR and is sufficient for the four active workflows plus recovery. Do not merge #1130 as a second overlapping root. If a unique test is desired, port only that test deliberately into #1119 and rerun its exact-head CI. The earlier comment on #1130 was corrected in place (comment ID `7486114583`). HUMAN-MERGE remains mandatory.

### Current exact PR states

- #1119: Ready for review, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; push plus eight PR checks successful.
- #1130: Ready for review, HEAD `b0d7c156b31ec5c4335e5143521a9961ab297d1e`; push plus eight PR checks successful, but redundant with #1119.
- #1121: this documentation PR's prior HEAD `ca6265c76c292ae932b11870e4005ab030c76c61` had seven PR validation workflows successful and no push run. This checkpoint creates a new document commit; those earlier checks do not validate the new HEAD.
- #1128: provider policy evidence remains a Draft child of #1127; exact push validation on `aa4982e9369efbf66d0993d7c5f0f6e3630523bc` succeeded.
- #1129: Draft child of #1128; exact PR validation on `b36e763927c2a7b21b47c8832b23ec5cebb96216` succeeded with 324 tests and production `.pkl` guard. This is offline CI only, not a live evaluation or outcome read.

### Fresh main Actions evidence

- The latest observed current-form forward `workflow_run` event is [#47806431927](https://github.com/MaksimBlud/football-ai/actions/runs/47806431927), 2026-12-07 11:04:42 UTC. Its only job completed as `skipped`; no forward-capture job ran. The run API does not expose the triggering parent conclusion, so no more specific skip reason is inferred.
- The last successful scheduled original forward remains [#47676209307](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307), 2026-12-06 16:58:01 UTC.
- The last successful current-form source capture remains [#47662591697](https://github.com/MaksimBlud/football-ai/actions/runs/47662591697), 2026-12-06 14:43:56 UTC.
- The last successful current-form forward remains [#47677503675](https://github.com/MaksimBlud/football-ai/actions/runs/47677503675), 2026-12-06 17:10:36 UTC.
- No newer 2026-12-07 scheduled run for original forward, current-form source capture, or free real-quote diagnostic appeared in the inspected main Actions pages. This is an observation of the run list, not proof that the schedules are disabled.

The existing successful source/forward artifacts remain evidence of archive verification only. Their reports contain zero admissible quotes and zero V2 shadow forecasts. No new prediction or target-outcome read occurred.

### Fresh read-only Supabase pre-match aggregates

Only fixture identity metadata and quote timestamps were selected; no goals, scores, result labels, target outcomes, or odds prices were read.

- `league_finished_results`, `SERIE_A` / `2026-2027`: 133 rows, 133 unique `(match_date, home_team, away_team)` metadata keys, and all 133 have `source_updated_at_utc IS NULL`.
- `odds_snapshots`, `SERIE_A`: 625 rows; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; zero satisfy that strict ordering while kickoff is still in the future; latest saved snapshot is 2026-10-13 14:48:53 UTC.
- These metadata counts do not constitute a source archive, a new prospective quote, or permission to capture/infer. The public Football-Data rights manifest in #1128 still has automated source capture, inference, and AI training set to false, with `authorization=null`; the repository remains public.

### Frozen candidate and scientific status

Main candidate blob `ac1303f6b096664983fbf52443bd0a381b23ba21` is byte-identical to the candidate on #1129. Its artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 original features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, failed historical stability gate, and no opened 2026/27 outcomes in training. No feature, weight, scaler, imputer, protocol, or production artifact changed.

The feature-input metadata count exceeds the preregistered 30-event minimum, but source rights and private storage still block a lawful current-form archive and live inference. The prospective evaluation gate remains 0/30 eligible completed forecasts; no independent Brier/LogLoss comparison exists. No protected target outcomes were queried.

No paid request, source download, Supabase write/DDL, inference, training/refit, threshold tuning, bet, promotion, production `.pkl` change, schedule change, main merge, or other-agent configuration change occurred.


## 2026-12-07 — Original MARKET_ANCHOR_1X2_V2 recovery checkpoint (read-only audit)

**Source of truth at this checkpoint:** `main` = `84c9f61e0750e73d052a600b201c04a912edb5ae`. This entry records a read-only audit; it does not change the frozen candidate, feature contract, weights, workflows, schedules, Supabase, or production artifacts.

### 2026-12-07 06:03 UTC — exact Python runtime restack, PR #1122

- Created [PR #1122](https://github.com/MaksimBlud/football-ai/pull/1122), a Draft stacked on #1120 (base HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`), not on main. Exact current head: `9b7196b36ff2d09a7e3a3c5c7d440890a606c529`; 10 changed files, all workflow YAML, tests, or the shared runtime lock. No candidate/model/production artifact file is changed.
- This is a focused restack of the already-existing runtime-lock work from #1116 onto the newer provider-rights/default-deny root. It deliberately does not import the full diverged #1095–#1118 history.
- Five exact-head workflow runs passed on `9b7196b36ff2d09a7e3a3c5c7d440890a606c529`:
  - push #47760463115 and PR #47760472542: frozen V2 shadow suite, 118 V2 tests + 42 provider-rights tests; production `.pkl` guard PASS;
  - push #47760462491 and PR #47760472433: runtime-lock validation, 5 tests PASS and `pip check` reports no broken requirements;
  - PR #47760472520: original V2 shadow validation, 12 tests PASS.
- An intermediate run #47760294739 on the earlier head `b88debc7d57283c9cc94b7e5c8c06188b10d5bd6` failed because the frozen shadow workflow still selected Python 3.11 while the lock is Python 3.12. The workflow was corrected to Python 3.12; the five final exact-head runs above passed.
- The shared lock pins 50 package versions for Python 3.12; it does **not** assert wheel hashes. This is version-lock reproducibility, not a fully hash-locked binary environment.
- The PR preserves all cron strings, default-deny and provider-rights checks, frozen 19-feature candidate SHA, weights, `active_lambda=0`, `shadow_lambda=1`, outcome gates, and production `.pkl` state. No source capture, inference, paid request, Supabase write, or merge was performed.
- #1122 must remain stacked until #1119/#1120 are reviewed and integrated by the human owner. It is not a request to merge the old #1116 branch.

### Additional 2026-12-07 read-only status

- Fresh Supabase metadata query uses `SERIE_A` / `2026-2027`: 133 rows, 133 unique fixture metadata keys, 133 missing `source_updated_at_utc`; dates 2026-08-22 through 2026-11-30; latest persistence 2026-12-02 10:41:35 UTC. No goals/results columns were selected.
- Fresh `odds_snapshots` aggregate for Serie A: 625 total, 620 satisfying `snapshot_time_utc < created_at < commence_time_utc`, zero future-event snapshots satisfying that ordering; latest snapshot 2026-10-13 14:48:53 UTC. No odds values were selected.
- Through 2026-12-07 06:03 UTC, no newer V2 scheduled run appeared on main than #47662591697, #47667713960, #47676209307, and #47677503675. In particular, the 05:50 UTC current-form source-capture schedule had no new run visible yet; do not infer that the schedule is disabled. Other cron definitions remain unchanged.
- Supabase returned a critical `rls_disabled` advisory for `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. These tables are exposed to anon/authenticated roles without RLS. No DDL was run. Enabling RLS without carefully designed policies can block the application; owner review is required. Suggested SQL from Supabase:
  ```sql
  ALTER TABLE "public"."teams" ENABLE ROW LEVEL SECURITY;
  ALTER TABLE "public"."predictions" ENABLE ROW LEVEL SECURITY;
  ALTER TABLE "public"."match_statistics" ENABLE ROW LEVEL SECURITY;
  ALTER TABLE "public"."league_prediction_ledger" ENABLE ROW LEVEL SECURITY;
  ALTER TABLE "public"."epl_ai_market_pair_ledger" ENABLE ROW LEVEL SECURITY;
  ```



### Repository and open PR state

- Repository visibility is **public**. The GitHub branch API reports `main` as unprotected, with required status checks disabled. This is a governance limitation; do not change branch settings in this research task.
- `PROJECT_CONTINUITY.md` on main was still the 2026-10-18 snapshot (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`) before this documentation-only update.
- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119): root default-deny workflow hold; exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; 9/9 exact-HEAD check runs SUCCESS; Ready for review; not merged.
- [PR #1120](https://github.com/MaksimBlud/football-ai/pull/1120): provider-rights/private-storage preflight child of #1119; exact HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`; 2/2 exact-HEAD check runs SUCCESS; Draft; not merged. Current manifest deliberately denies automated source capture and inference; the repository is public, so private-artifact eligibility is also false.
- [PR #1118](https://github.com/MaksimBlud/football-ai/pull/1118) remains Draft at `e9c8e8dc1faa791bb99be9443c6ee90b5d9e153e`; its visible exact-head `offline-regression` check is SUCCESS. Comparing it with #1120 reports `diverged` (253 ahead, 13 behind; 50 changed files). Do not merge or merely retarget it; it needs a controlled restack and full exact-head validation.
- Older direct-main PRs #1091, #1092, and #1094 remain open and are based on `40887ebb215730190d7a6c7a1693373ec4afcdfc`, not current main. Their visible head checks passed, but they require current-base integration review; do not treat them as already merged.

### Actual original V2 forward-only evidence

- [Original Forward-Only run #47676209307](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307), main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, SUCCESS. Its artifact `15998846865` has GitHub digest `sha256:9d30f0f9758fba64b6473a9b977f13df3a35341348ed608fbb8c98cc41a3280a`. The extracted report states: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, `supabase_writes=0`, `uses_2026_27_results=false`, and no frozen-prospective eligibility. The separate source attestation verifies 10 old-season CSVs / 3,800 historical results and the exact source artifact `15995815187` with SHA-256 `fe70051743359648047ae70567c40d3b8342d6f06c9ad9c4b17161bdab95f708`; it records zero quote reads and zero protected 2026/27 outcome reads.
- [Current-Form Forward-Only run #47677503675](https://github.com/MaksimBlud/football-ai/actions/runs/47677503675), same main SHA, SUCCESS. Artifact `15999537237` has digest `sha256:eec9a5c3eb9a6d8d596f0415ed7535e472d14924bc1321a6fd58b1cfebf1815b`. Its preview JSON (not the embedded source CSV) states: 130 current-season feature-input rows, 3,930 historical match rows, 10 old-season CSVs / 11 total source files, verified source artifact `15993725822` SHA-256 `92a3985074fc9b2605f6fd7ed3b4dcaa65f860824ffcd25e92002639b2c070e9`, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `target_outcome_evaluation_gate_open=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Protected source CSV contents were not opened.
- The current main workflow YAML still uses `actions/checkout@v4`, `actions/setup-python@v5`, and unpinned pip dependencies. The source-capture and forward jobs expose Supabase credentials in job-level environment. Root hold #1119 is intended to change these controls, but it is not on main until human merge.
- Scheduled main workflow times remain unchanged: current-form source capture 05:50 UTC, free real-quote diagnostic 06:13 UTC, original forward-only 08:08 UTC, current-form forward-only 08:18 UTC. These workflows are not root-held on main yet.

### Read-only Supabase pre-match metadata

- `league_finished_results`, filtered to `SERIE_A` / `2026-2027`, returned 133 rows and 133 distinct fixture metadata keys, all 133 with `source_updated_at_utc IS NULL`; dates span 2026-08-22 to 2026-11-30; latest `persisted_at_utc` is 2026-12-02 10:41:35 UTC. The query selected no goals or result columns.
- `odds_snapshots`, filtered to `SERIE_A`, returned 625 rows; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 0 snapshots belong to a future event with that strict ordering; latest snapshot is 2026-10-13 14:48:53 UTC. The query selected only timestamps and counts, not odds values.
- Thus there are no currently available strictly pre-match future Serie A quotes in the saved table, and the result-source timestamp provenance remains incomplete. Supabase operations in this checkpoint were SELECT-only.

### Frozen model and evaluation boundary

- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; the original 19-feature contract and frozen weights must not be changed.
- `active_lambda=0` remains the market baseline; `shadow_lambda=1` remains research-only. No model refit, threshold tuning, production `.pkl` change, promotion, or betting is permitted.
- The independent prospective outcome gate remains closed at 0/30. No protected target outcomes were read or scored in the audited forward artifacts. Brier/LogLoss comparison on an admissible independent cohort is not yet available; no V2-over-market claim is justified.

### Next safe sequence

1. Human-merge #1119 only after reviewing its exact SHA and 9/9 checks; do not merge it automatically.
2. Revalidate #1120 on the resulting main and keep it fail-closed until rights and private storage are genuinely authorized.
3. Restack the #1095–#1118 source-first/direct-access/runtime/evaluation chain onto the accepted root without bulk-merging a diverged history; preserve every regression and rerun full exact-head CI.
4. Reconcile source identity and independent source timestamps before any new capture; do not use stale October 13 quotes or read protected target outcomes before the preregistered 30-event gate.
5. Only after permitted source capture and fresh pre-kickoff quotes, calculate the unchanged original 19 features and shadow probabilities; evaluate Brier/LogLoss only after the independent gate opens.

---



### 2026-12-07 12:10 UTC — SHA-pinned provider policy evidence restack, PR #1128

- [PR #1128](https://github.com/MaksimBlud/football-ai/pull/1128) is Draft and HUMAN-MERGE only. It is stacked on #1127's exact HEAD `7824d5a6989a58a5ace2d64b1d387a10331e0ad2`; its exact HEAD is `aa4982e9369efbf66d0993d7c5f0f6e3630523bc`.
- Adds an offline verifier for the exact official Football-Data data and fair-use page URLs, review/update dates, local evidence-note paths, and SHA-256. The evidence kind is explicitly `LOCAL_PARAPHRASE_NOTE_NOT_PROVIDER_PAGE_BYTES`: the SHA pins the repository's paraphrase, not the provider's page bytes and not a provider-issued licence.
- The rights manifest still sets automated source capture=false, frozen inference=false, AI training=false, provider-issued licence=false, and authorization=null. The new verifier grants no rights and performs no network request.
- Exact pushed-HEAD validation: [run #47817252472](https://github.com/MaksimBlud/football-ai/actions/runs/47817252472) SUCCESS. The job explicitly asserted `git rev-parse HEAD == GITHUB_SHA`, installed the Python 3.12 lock, compiled the guarded original V2 entrypoints, ran **349 tests PASS**, and passed the production `.pkl` diff guard. This is an exact branch-push run; no pull-request-event run for #1128 was present in the checked run list.
- Clarification of the preceding #1127 evidence: exact source-first restack push [#47806347010](https://github.com/MaksimBlud/football-ai/actions/runs/47806347010) ran **325 tests PASS** on the exact pushed HEAD; the separate Current-Form Source Capture PR check [#47806357292](https://github.com/MaksimBlud/football-ai/actions/runs/47806357292) ran **29 tests PASS**, while its provider-rights, download-budget, source-capture, and upload steps were skipped because the live flag remained false. Neither run performed live capture.
- No provider API, data download, Supabase operation, quote read, feature inference, protected-outcome read, training, production artifact change, schedule change, main update, or merge occurred in this update.
- Existing independent source audits remain HOLD: #868 (OpenLigaDB/Soccer Data and other free candidates), #952 (Big Balls upstream rights and timestamp semantics), #973 (PitchAPI upstream rights/feature parity), and #1016 (API-Football free-season/upstream rights). No candidate is currently cleared for the unchanged 19-feature V2 contract.
- Next safe step: continue an offline source-rights/provenance feasibility review or harden the original V2 evaluator/source chain; do not activate Football-Data capture or inference without written compatible permission and private artifact storage.



### 2026-12-07 12:26 UTC — prospective market-only evaluator restack, PR #1129

- [PR #1129](https://github.com/MaksimBlud/football-ai/pull/1129) is Draft/HUMAN-MERGE only, stacked directly on #1128's exact base HEAD `aa4982e9369efbf66d0993d7c5f0f6e3630523bc`. Current PR HEAD: `12fd480288983c6711e6e5fe0fcb3369606b5a97`.
- Restacks the preregistered pure evaluator, forward-artifact adapter, metadata-only completed-fixture gate, runner, selection policy, and evaluator workflow onto the current #1128 source-first/provider-policy chain. No model candidate, 19-feature definition, weight, scaler/imputer, lambda, selection rule, 24-hour limit, or 30-event gate was changed.
- Preserves the supplementary market-only path: de-vigged market at `active_lambda=0` versus the original V2 research shadow at `shadow_lambda=1`. It never loads or substitutes the legacy XGBoost model or another incumbent. It always reports `review_signal=false` and cannot promote, publish, or bet.
- The frozen three-way review path remains blocked because its preregistered non-legacy incumbent identity/artifact SHA is still unpinned. No incumbent was invented and no protocol amendment was made.
- A new direct-reader bypass was found: the public `read_completed_fixture_gate(client)` could query the identity-only Supabase table directly without independently enforcing the owner flag, canonical main context, provider inference rights, and private storage. PR #1129 now fails closed before the first query and adds four direct-reader regressions for default-deny, canonical-main, provider-rights, and rights-before-query ordering.
- The current #1128 source archive schema carries count and SHA identity attestations rather than a raw identity list. The evaluator bridge was adapted to verify the metadata/CSV/gate SHA equality, reconstruct the current source identity set from the hash-verified CSV, and check quote-date freshness against the metadata-only current gate. It does not weaken the source-before-quote contract.
- First integration run [#47819169532](https://github.com/MaksimBlud/football-ai/actions/runs/47819169532) exposed 11 compatibility failures (308 passed): missing freshness adapter, old privacy lookup injection signature, direct-reader test assumptions, and an unlisted workflow inventory entry. These were fixed in the same branch; failures were not hidden or counted as success.
- Earlier exact pushed-HEAD validation [#47819812335](https://github.com/MaksimBlud/football-ai/actions/runs/47819812335) completed SUCCESS on `12fd480288983c6711e6e5fe0fcb3369606b5a97`: **319 tests PASS** and the production `.pkl` diff guard passed. This run predates subsequent privacy-transport hardening and source-freshness tests; it is not validation of the current PR head.
- The next exact-head run [#47820930280](https://github.com/MaksimBlud/football-ai/actions/runs/47820930280) on `a66a508f5e2cb4e9e83d38b335b6fe3eaff56c11` passed checkout, exact-head assertion, Python 3.12 setup, dependency installation and compilation, but the test step failed: **321 passed, 3 failed**. The failures were stale test assumptions that the privacy transport could be caller-injected. The current branch removes that public injection point and updates tests to patch the internal `requests.get` transport; it also adds quote-date source-freshness tests and a PR-event exact-head job in the existing main V2 shadow-validation workflow.
- Current PR HEAD is `b36e763927c2a7b21b47c8832b23ec5cebb96216`. No GitHub Actions run has yet been observed for this exact HEAD. PR #1129 remains Draft and is not ready for merge. Do not treat either earlier run as final validation of the current HEAD.
- The prospective evaluation workflow has no schedule and no paid-provider call. Its workflow-level live flag remains `false`; its only Supabase/outcome step is step-scoped and additionally requires canonical main. No live step ran in the observed CI. No Supabase query, source download/capture, quote read, feature inference, protected 2026/27 outcome read, training, production change, schedule change, main update, or merge occurred.
- Existing provider-rights blocker is unchanged: Football-Data automated capture/inference remains denied, and the repository is public. Therefore no real prospective V2 forecasts exist and the 30-event evaluation gate remains unopened. The market-only evaluator is now integrated offline, but no Brier/LogLoss result exists.

Next: keep #1129 stacked under #1128 and the earlier source-first chain; obtain human review in dependency order. Do not merge any child independently. After a compatible written provider grant and private storage are established, run only the frozen source-first capture and market-only V2 shadow path; read outcomes only after the preregistered 30-event gate.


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



## 2026-12-07 — Exact-head recovery checkpoint: source gate, public artifacts, and live blockers

This checkpoint is research-only. The default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; this document update is still a Draft PR and has not changed main.

### Current V2 PR chain

| PR | Current head | State | Exact verified checks |
|---|---|---|---|
| [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) | `2ad94f559a4e43a65379d9857d7c625e6908bf6f` | Ready for review, mergeable | 9/9 success (8 PR + 1 push) |
| [#1120](https://github.com/MaksimBlud/football-ai/pull/1120) | `5a38cd338f4b89db4735374835d84b6d6eaaf84b` | Draft, mergeable | 2/2 success |
| [#1121](https://github.com/MaksimBlud/football-ai/pull/1121) | `0d9beda4307a411bf80682e135fc9abf4d405a4a` | Draft documentation refresh | 7/7 success before this appended checkpoint |
| [#1122](https://github.com/MaksimBlud/football-ai/pull/1122) | `cdac16df7392a88640dddd0c80da6f52fd9fad14` | Draft, mergeable | 6/6 success |
| [#1123](https://github.com/MaksimBlud/football-ai/pull/1123) | `8d7933d2ca4d19fe565874351aee21d7baca3d2b` | Draft, stacked on #1122 | Exact-head source-gate run success; 26 tests pass |

#1122's six checks are:
- [Runtime lock push](https://github.com/MaksimBlud/football-ai/actions/runs/47768465789) and [PR](https://github.com/MaksimBlud/football-ai/actions/runs/47768471878): exact Python 3.12 lock installed, `pip check` clean, 5 runtime-lock tests pass.
- [Frozen V2 push](https://github.com/MaksimBlud/football-ai/actions/runs/47768465778) and [PR](https://github.com/MaksimBlud/football-ai/actions/runs/47768471963): 118 frozen V2 regression tests and 42 provider-rights tests pass; production `.pkl` guard passes.
- [Shadow validation](https://github.com/MaksimBlud/football-ai/actions/runs/47768471995): 12 tests pass; production artifact guard passes.
- [Current-form source workflow](https://github.com/MaksimBlud/football-ai/actions/runs/47768472058): 19 tests pass; all live preflight/capture/upload steps skipped because live access remains default-denied.

#1123 is a controlled restack of the current-form single-response identity gate from #1118 onto #1122. It adds an explicit owner live-access flag before provider-rights/private-storage checks, a one-response exact-count metadata read (maximum 1,000 rows), strict identity/date validation, and offline regression tests. [Exact-head run #47768800550](https://github.com/MaksimBlud/football-ai/actions/runs/47768800550) passed on `8d7933d2ca4d19fe565874351aee21d7baca3d2b`: `py_compile` passed and 26 tests passed. Provider-rights preflight, Supabase capture, and artifact upload were skipped. #1123 remains Draft and must follow #1122; it does not replace the broader diverged #1095–#1118 restack.

### Read-only Supabase evidence

The 2026/27 Serie A feature-input query selected only `match_date,home_team,away_team`, never score or result columns:
- 133 raw rows; 133 distinct raw identities.
- 130 canonical fixture identities after the frozen team-alias normalization.
- 0 exact raw duplicate groups, 0 reversed duplicate pairs, 0 same-day team-conflict groups.
- Date span: 2026-08-22 through 2026-11-30.

This passes the separate feature-input threshold of 30 and supports lagged current-form inputs only. It does **not** open the prospective evaluation gate.

The `public.odds_snapshots` timestamp-only audit returned 3,966 rows total, 3,915 satisfying `snapshot_time_utc < created_at < commence_time_utc`, and **zero future events** with a strictly pre-match snapshot. Latest saved snapshots remain stale:
| League | Rows | Strictly pre-match | Latest snapshot UTC |
|---|---:|---:|---|
| Bundesliga | 404 | 394 | 2026-09-11 15:49:52 |
| EPL | 1,151 | 1,135 | 2026-10-09 15:25:57 |
| Eredivisie | 412 | 410 | 2026-09-11 15:50:20 |
| La Liga | 806 | 798 | 2026-09-11 15:45:28 |
| Ligue 1 | 394 | 387 | 2026-09-11 15:49:24 |
| Primeira Liga | 9 | 9 | 2026-09-11 16:06:24 |
| RPL | 156 | 153 | 2026-09-05 15:07:55 |
| Serie A | 625 | 620 | 2026-10-13 14:48:53 |
| Turkey Super Lig | 9 | 9 | 2026-09-11 16:06:26 |

No odds values or match outcomes were selected in these queries.

### Actual main-branch workflow runs and artifact exposure

The repository is confirmed **public**. The latest actual main-branch runs are still on `84c9f61e0750e73d052a600b201c04a912edb5ae`:

- [Current-Form Source Capture #47662591697](https://github.com/MaksimBlud/football-ai/actions/runs/47662591697) succeeded on 2026-12-06. Its log reports 130 completed prior-day fixture identities, 11 source files, no target outcomes scored, and zero Supabase writes. It uploaded artifact [#15993725822](https://github.com/MaksimBlud/football-ai/actions/runs/47662591697/artifacts/15993725822), 441,849 bytes, SHA-256 `92a3985074fc9b2605f6fd7ed3b4dcaa65f860824ffcd25e92002639b2c070e9`.
- [Current-Form Forward-Only #47677503675](https://github.com/MaksimBlud/football-ai/actions/runs/47677503675) succeeded on 2026-12-06. It verified that source archive and 130 lagged history rows, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, and `target_outcomes_scored=false`. It uploaded artifact [#15999537237](https://github.com/MaksimBlud/football-ai/actions/runs/47677503675/artifacts/15999537237), 443,026 bytes, SHA-256 `eec9a5c3eb9a6d8d596f0415ed7535e472d14924bc1321a6fd58b1cfebf1815b`.
- [Original Forward-Only #47676209307](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307) succeeded. Its log confirms 3,800 historical matches from 10 old-season CSVs, verified source SHA, `quotes_seen=0`, `v2_diagnostic_previews_captured=0`, zero paid calls and zero Supabase writes. Its summary artifact [#15998846865](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307/artifacts/15998846865) is 1,460 bytes, SHA-256 `9d30f0f9758fba64b6473a9b977f13df3a35341348ed608fbb8c98cc41a3280a`.

The two current-form artifacts were uploaded to a public repository while the current main workflow still had job-level Supabase credentials and an unconditional `if: always()` artifact-upload step. The provider-rights manifest in #1120 denies automated capture/inference pending authorization, and private artifact storage is not confirmed. Raw source archives were **not downloaded or inspected** in this audit. Artifact metadata shows retention through 2027-03-06. No deletion, visibility change, or other repository setting was performed.

As of 2026-12-07 07:04 UTC, no new 2026-12-07 scheduled run was listed for the 05:50 source-capture or 06:13 free-diagnostic slots. Absence of a run does not prove that the schedules are disabled. The later 08:08/08:18 forward slots had not yet arrived at that audit time.

### Frozen model and evaluation boundary

The original candidate remains unchanged: SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 3,799 training rows, `active_lambda=0` (market) and `shadow_lambda=1` (research only). Historical stability gate remains FAILED. Prospective evaluation remains 0/30 eligible completed forecasts; no independent prospective Brier/LogLoss exists, so V2 superiority is not established.

### Required manual sequence

1. HUMAN-MERGE #1119 only after reviewing its exact head and 9/9 checks; it is the urgent default-deny root.
2. Review/merge #1120 after #1119; its provider-rights/private-storage manifest currently denies live access.
3. Review/merge #1122 after #1120; its 6/6 exact-head checks are successful.
4. Review #1123 after #1122; its exact-head 26-test source-gate check passed.
5. Restack the remaining source-first/evaluator chain without importing the diverged history blindly.

No main, Supabase, production `.pkl`, candidate weights, feature contract, evaluation protocol, schedules, or other agents were changed by this checkpoint.

## 2026-12-07 — Original V2 source-first restack and current-form runtime audit

This checkpoint supersedes the earlier 07:04 UTC operational snapshot where later CI and Supabase metadata were rechecked. It remains scoped exclusively to `MARKET_ANCHOR_1X2_V2`.

### Main and frozen artifact

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update was performed.
- The frozen candidate remains Git blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- The candidate has exactly 19 features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`.
- The frozen feature-builder source blob is still exactly `401b3a0893371bfa4a488ec92a4a54af2678c8f7`; the as-of manifest verifies that pin and excludes every same-UTC-calendar-day historical fixture because historical source timestamps are date-only.
- The feature manifest explicitly remains diagnostic-only: `independently_attested_information_time=false`, `eligible_for_frozen_prospective_cohort=false`.
- Historical stability remains FAILED. The original protocol requires at least 4/6 prior seasons with both metrics better and >=95% bootstrap probability for each metric; the stored result is only 2/6, 68.31% Brier and 63.17% LogLoss. Active V2 therefore remains the exact de-vigged market; no superiority claim is supported.

### Fresh read-only Supabase metadata

Only fixture identity, season, source timestamps, and quote timestamps were selected; no score, result, settlement, or odds-value columns were read.

- `SERIE_A`, season `2026-2027`: 133 rows and 133 distinct raw fixture identities, 2026-08-22 through 2026-11-30; latest persistence 2026-12-02 10:41:35 UTC.
- All 133 Serie A rows have `source_updated_at_utc IS NULL`; they are not independently source-time-attested by that table.
- `SERIE_A` odds snapshots: 625 total, 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`, zero belong to future fixtures at this checkpoint. Latest snapshot remains 2026-10-13 14:48:53 UTC.
- Thus the separate 30-event feature-input identity threshold is met numerically, but there is no approved, freshly archived, source-attested current-season capture and no future quote cohort.

### Provider and storage blockers

The provider-rights manifest carried by #1120 records:
- automated source capture: `false`;
- frozen inference: `false`;
- AI model training: `false`;
- commercial and public-product use: `false`;
- no provider-issued automated-capture license or authorization evidence.

This is a fail-closed project control, not a legal conclusion. The GitHub repository is still public, so it also fails the private-artifact-storage requirement. No provider download or source archive was attempted. The paid `Serie A Odds Snapshots` workflow remains `workflow_dispatch` only and was not triggered.

### New source-first PR chain

- [#1124](https://github.com/MaksimBlud/football-ai/pull/1124), exact HEAD `7f356e76a96b933a54d52c19db15c2bc2b1ee3fb`: source-capture PR workflow #47798542451 passed 27 tests, but dedicated source-first validation #47798531737 failed with 314 passed / 6 failed. The failures were stale source-workflow SHA pins, an overly broad workflow_run event condition, and static hold tests that did not match the compound/inline source-only guards.
- [#1125](https://github.com/MaksimBlud/football-ai/pull/1125), child of #1124, exact HEAD `980cc1520c622e4eb943ab134cffb7a0da366d14`: fixes both exact workflow blob pins, restricts automatic forward preview to a successful scheduled source capture (without changing cron schedules), and corrects regression assertions for compound fail-closed conditions. Exact push validation [#47800001254](https://github.com/MaksimBlud/football-ai/actions/runs/47800001254) is SUCCESS: 320 tests passed and the production-model-artifact guard passed.
- [#1126](https://github.com/MaksimBlud/football-ai/pull/1126), child of #1125, exact HEAD `029693c1823adad8188ca67ac31c1bd57852377d`: fixes a runtime capability omission in the current-form wrapper. The shared quote reader now requires the original-forward internal capability; the current-form wrapper had not supplied it after source preflight. The wrapper now passes the exact capability only through its guarded internal helper, with regression tests for capability identity, rejection without the wrapper capability, and source-preflight-before-quote-read ordering. Exact push validation [#47800375334](https://github.com/MaksimBlud/football-ai/actions/runs/47800375334) is SUCCESS: 322 tests passed and the production-model-artifact guard passed.

All three PRs remain Draft and unmerged. HUMAN-MERGE is mandatory; the child PRs must be reviewed in dependency order. The earlier #1124 failed run is retained as historical evidence, not relabelled successful.

### Current execution and evaluation status

- The recent Actions list contains no 2026-12-07 scheduled run for the 05:50 current-form source capture, 06:13 free source diagnostic, or 08:18 current-form forward preview. The absence of a run does not prove a schedule is disabled.
- The workflow_run current-form forward attempts #47798660865 and #47796957532 were skipped because their parent events did not satisfy the main/success allow condition.
- Prospective eligible completed forecasts remain 0/30. The target-outcome read gate is closed; no 2026/27 target outcomes were read.
- No Brier/LogLoss comparison on an admissible prospective cohort exists. Do not claim V2 beats the market.

No production `.pkl`, model weights, feature order, scaler, imputer, protocol, Supabase rows/schema, main branch, paid-provider workflow, cron schedule, or other agent configuration was changed. No paid API request, Supabase write, quote read, target-outcome read, inference, training, bet, or promotion occurred in this checkpoint.



## 2026-12-07 11:05 UTC — exact current-form fixture identity join

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no merge was performed. The source-first implementation remains a child PR chain, not yet present on main.

### New child PR #1127

- PR: https://github.com/MaksimBlud/football-ai/pull/1127
- Base: `research/v2-current-form-quote-reader-capability-on-1125-20261207-run11` (PR #1126 HEAD `029693c1823adad8188ca67ac31c1bd57852377d`).
- Head: `7824d5a6989a58a5ace2d64b1d387a10331e0ad2`.
- Exact source-first validation run: https://github.com/MaksimBlud/football-ai/actions/runs/47806347010 — SUCCESS, 325 tests passed, exact pushed HEAD asserted, runtime lock clean, production `.pkl` diff empty.
- PR-triggered source-capture workflow: https://github.com/MaksimBlud/football-ai/actions/runs/47806357292 — SUCCESS, 29 offline tests passed; all provider-rights, budget, Supabase capture and artifact-upload steps were SKIPPED because live access is default-denied. This is not a live source capture.

### Defect and repair

The #1126 source-capture code required at least 30 unique canonical metadata fixtures and at least 30 completed current-CSV rows, but did not prove the two fixture-identity sets were equal. Equal counts could admit a different set of fixtures into the feature archive.

#1127 now:
- reads only `match_date,home_team,away_team` from the Supabase feature-input gate;
- canonicalizes and hashes the metadata identity set;
- downloads and validates the current-season CSV, then requires exact equality with the metadata identity set before historical-source downloads or output-directory creation;
- stores both identity SHA-256 values and the exact count in the source manifest;
- rechecks the attestation against the actual archived CSV before the forward reader accepts it;
- requires the archive timestamp to follow every source component, not only the current-season CSV.

The feature-input gate remains 30 unique completed Serie A fixture identities. The separate target-outcome evaluation gate remains 30 eligible completed prospective forecasts. No target outcomes were read.

### Fresh read-only data check

- Serie A 2026/27 identity-only metadata: 133 raw rows, 130 canonical fixture identities after the three Atalanta alias duplicates; dates 2026-08-22 through 2026-11-30.
- Saved Serie A odds snapshots: 625 total, 620 satisfying `snapshot_time_utc < created_at < commence_time_utc`, zero currently valid future-event quotes; latest saved row 2026-10-13 14:48:53 UTC.
- Current repository visibility remains public and the source-capture/inference rights manifests remain default-denied. Therefore no real current CSV archive or V2 shadow forecast was produced.

HUMAN-MERGE remains mandatory. #1127 is Draft and must not be merged independently of #1126 and its parents. No main, Supabase, production artifact, model-weight, feature-contract, schedule, or other-agent changes were made.


## 2026-12-07 11:52 UTC — official Football-Data usage-policy check

The official provider page was checked directly on 2026-12-07. The page itself shows **Updated: 04/12/26** and states that free CSV/Excel data are intended for private individuals' personal betting or academic research, via manual download or at most light automated download (twice per week maximum). It explicitly excludes commercial or AI data-training projects that use automated bots/scrapers with heavy server demand and says that requests for such use should be treated as unapproved if no permission is granted.

Sources:
- https://football-data.co.uk/contact.php (official usage policy; lines 46–48 in the page view).
- https://football-data.co.uk/data (official data page; reiterates private-individual-only use and excludes commercial/data-training products using automated bots/scrapers/AI).

This does **not** establish a blanket prohibition on every private academic use of the existing historical files. It does establish that the current daily automated 11-file capture workflow is outside the stated maximum frequency for light automated downloads, and the intended use as inputs to an AI model is not affirmatively licensed by the published wording. Therefore the current provider-rights manifest remains fail-closed for automated capture and inference. Do not reinterpret “free” as permission, increase automation, or enable the workflow. A compliant next route requires either a different source with explicit compatible terms or an owner-approved manual/limited research process whose scope is confirmed against the provider policy. Existing cron schedules remain unchanged in this task.


## 2026-12-07 12:43 UTC — market-only prospective evaluator and provider-policy restack

Fresh default-branch main was re-read and remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The current main workflow `.github/workflows/serie-a-v2-forward-preview.yml` is enabled (GitHub workflow state `active`); no 2026-12-07 scheduled run for the original forward preview was found in the latest scheduled-run listing. The last confirmed original-forward scheduled run remains #47676209307 on 2026-12-06. Absence of a run does not establish that the schedule is disabled.

### New provider-policy evidence restack — PR #1128

- [PR #1128](https://github.com/MaksimBlud/football-ai/pull/1128), exact current HEAD `aa4982e9369efbf66d0993d7c5f0f6e3630523bc`, based on #1127 HEAD `7824d5a6989a58a5ace2d64b1d387a10331e0ad2`.
- Exact push validation [#47817252472](https://github.com/MaksimBlud/football-ai/actions/runs/47817252472) completed SUCCESS on that SHA: **349 tests passed**, Python 3.12 runtime/compile checks passed, and the production `.pkl` diff guard passed.
- The branch refreshes SHA-pinned paraphrase/evidence notes for the official Football-Data data page and fair-use/contact page, including the page update dated 2026-12-04. The manifest requires a review date no earlier than the published policy-page update dates.
- The authorization remains deliberately NOT GRANTED: automated source capture and frozen AI inference stay disabled. No source download, odds read, Supabase access, inference, training, target-outcome read, or schedule change occurred. #1128 is Draft and must follow #1127 in HUMAN-MERGE order.

### New market-only prospective evaluator restack — PR #1129

- [PR #1129](https://github.com/MaksimBlud/football-ai/pull/1129), exact current HEAD `b36e763927c2a7b21b47c8832b23ec5cebb96216`, based on #1128 HEAD `aa4982e9369efbf66d0993d7c5f0f6e3630523bc`.
- Exact PR validation [#47821370228](https://github.com/MaksimBlud/football-ai/actions/runs/47821370228) completed SUCCESS on that SHA: **324 tests passed**, compile and exact-head assertions passed, and production `.pkl` diff guard passed.
- Adds the separate preregistered-cohort market-only diagnostic: exact source/forward artifact SHA and parent-run checks, fixture-identity-bound current-source freshness, metadata-only completed-fixture gate, and a lazy exact-identity H/D/A outcome reader that cannot run below 30 unique eligible completed prospective forecasts.
- The market-only path compares the de-vigged market (`active_lambda=0`) with the unchanged V2 `shadow_residual_lambda=1` probabilities using multiclass Brier, LogLoss, and paired fixture bootstrap summaries. It always suppresses the review signal and cannot promote or bet. The full three-way review remains separately blocked because no exact non-legacy incumbent identity is pinned; do not substitute the legacy XGBoost model.
- The workflow's live-access flag remains hard-coded false; provider inference rights and private-repository checks also fail closed. The successful run is offline CI only, not a live evaluation and not a target-outcome read.

### Fresh read-only Supabase metadata check (2026-12-07)

Only identity and timestamp columns were selected; no goals, scores, result labels, odds prices, or protected 2026/27 outcomes were queried.

- `league_finished_results`, Serie A 2026/27: **133** fixture rows, all **133** missing `source_updated_at_utc`; dates 2026-08-22 through 2026-11-30; latest persistence 2026-12-02 10:41:35 UTC.
- `odds_snapshots`, Serie A: **625** total snapshots; **620** satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; **0** currently future events have an eligible saved quote; latest snapshot 2026-10-13 14:48:53 UTC.
- Therefore the separate prospective outcome gate remains **0/30 eligible completed forecasts**. No live V2 shadow forecast or independent Brier/LogLoss result exists.

### Security metadata surfaced during read-only schema inspection

Supabase's schema advisory reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This was metadata-only inspection; no policy or schema was changed. Treat this as a separate project security issue for owner review, not as permission to alter Supabase in this V2 task.

No main merge, Supabase write/DDL, paid API request, source download, protected outcome read, model inference, training, threshold change, production artifact change, schedule change, or other-agent configuration change occurred. HUMAN-MERGE remains mandatory.


## 2026-12-07 — Fresh audit of active original-V2 source workflows; default-deny hold

Source of truth remains `main` at `84c9f61e0750e73d052a600b201c04a912edb5ae`. A fresh audit of the actual main-branch workflows found four original-V2 live entrypoints that were not covered by the separate recovery-candidate hold in PR #1119:

- `.github/workflows/serie-a-v2-forward-preview.yml`;
- `.github/workflows/serie-a-v2-current-form-source-capture.yml`;
- `.github/workflows/serie-a-v2-current-form-forward-preview.yml`;
- `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml`.

Before the new hold, all four had unguarded live steps; source/quote credentials were available at job scope in three of them, and all four uploaded artifacts with `if: always()`. Exact main-run evidence on 2026-12-06:

- Original forward run [#47676209307](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307): 71 tests passed; actual source attestation verified 10 historical CSVs / 3,800 historical rows and source artifact #15995815187; the forward step reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `supabase_writes=0`, and `paid_provider_calls=0`. Output artifact #15998846865, SHA-256 `9d30f0f9758fba64b6473a9b977f13df3a35341348ed608fbb8c98cc41a3280a`.
- Current-form source capture [#47662591697](https://github.com/MaksimBlud/football-ai/actions/runs/47662591697): 19 tests passed; the metadata-only feature-input gate reported 130 prior-day completed fixture identities, 11 source files and no target-outcome scoring or Supabase writes. It uploaded artifact #15993725822, SHA-256 `92a3985074fc9b2605f6fd7ed3b4dcaa65f860824ffcd25e92002639b2c070e9`.
- Current-form forward [#47662691890](https://github.com/MaksimBlud/football-ai/actions/runs/47662691890): 53 tests passed; verified source artifact #15993725822 and SHA, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `supabase_writes=0`. Output artifact #15992814251, SHA-256 `063453a10cda6f8804f90d5a796fcb848c1d4870686922261d0f87e6a12306ab`.
- Free diagnostic [#47667713960](https://github.com/MaksimBlud/football-ai/actions/runs/47667713960): 53 tests passed; 19-feature diagnostic ran in `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET` mode, with no target-outcome scoring and `supabase_writes=0`. It uploaded artifact #15995815187, SHA-256 `fe70051743359648047ae70567c40d3b8342d6f06c9ad9c4b17161bdab95f708`.

A separate read-only Supabase query used only `public.odds_snapshots` pre-match fields for Serie A 2026/27 (no scores, results, or outcome tables): 625 rows / 63 distinct events; 620 rows and 63 events satisfy `snapshot_time_utc < commence_time_utc`; latest snapshot 2026-10-13 14:48:53 UTC; latest kickoff 2026-10-25 19:45 UTC; **0** future pre-match rows and **0** future fresh pre-match rows as of 2026-12-07.

The unmerged provider-rights evidence in PR #1128 records `research_source_capture_permitted=false`, `research_inference_permitted=false`, `provider_issued_ai_inference_license=false`, and a pending clarification status. This is a conservative internal risk-control interpretation of the reviewed provider pages, not a legal conclusion. The two-downloads-per-week ceiling is explicitly not treated as authorization.

### New safety PR #1130

[PR #1130](https://github.com/MaksimBlud/football-ai/pull/1130) is an independent Draft against main, not stacked on the research PR chain. Exact HEAD: `66f4f408a133d3593bd703aaea53e834d5c809e6`.

It adds workflow-level `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"` to all four entrypoints, keeps offline tests active, gates each source/quote live step, moves Supabase/GitHub credentials from job scope to the gated step, and replaces every `if: always()` artifact upload with a success-plus-live-flag condition. All four existing cron expressions and event triggers are preserved unchanged. No source fetch, quote read, Supabase write, outcome read, paid request, model/feature/weight/lambda change, or production artifact change is added.

Exact-head offline proof:
- Push run [#47837207744](https://github.com/MaksimBlud/football-ai/actions/runs/47837207744): **7/7 contract tests passed**, production `.pkl` diff guard passed.
- PR run [#47837221461](https://github.com/MaksimBlud/football-ai/actions/runs/47837221461): **7/7 contract tests passed**, production `.pkl` diff guard passed.
- All eight repository PR validation workflows completed successfully on this HEAD.
- PR remains Draft until human review; HUMAN-MERGE only. Existing public artifacts were not deleted or rewritten.

### Binding next step

Do not re-enable any of these live steps until provider-issued source/inference scope and private artifact storage are independently verified. Do not infer model success from the successful workflow jobs: the four actual runs above produced **zero** new V2 shadow forecasts. The separate prospective evaluation gate remains **0/30**; no protected 2026/27 target outcomes were read. Preserve the frozen candidate SHA, 19 features, weights, `active_lambda=0`, `shadow_lambda=1`, and the existing 30-event contract.


### Recovery-candidate entrypoint: why PR #1119 is also required

A separate read of the main-branch `.github/workflows/recover-market-anchor-v2-candidate.yml` and `market_anchor_v2_saved_cohort_replay.py` found that this non-scheduled `workflow_dispatch` / relevant-`pull_request` entrypoint is not purely offline in main: `download_csv()` calls `requests.get` against Football-Data for the fixed 2016–2026 training seasons, and `build_training_frame()` passes those rows to `v2.fit_candidate_artifact()`. The workflow asserts the recovered candidate SHA and does not modify production `.pkl`, but it still performs automated provider downloads and an exact-reproduction fit.

PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, adds the default-false live flag and gates that download/refit, proof, and artifact-upload steps while retaining offline regressions. Its eight PR validation workflows all passed. The frozen candidate already exists on main with the expected SHA; do not run the network-backed recovery step until the provider scope is cleared. This is a separate hold from #1130, which covers the four forward/source workflows.

## 2026-12-07 14:xx UTC — exact latest forward run and PR review-state reconciliation

Fresh default-branch main was re-read at `84c9f61e0750e73d052a600b201c04a912edb5ae`. Its commit message is `revert accidental V2 test-file addition from research automation`; the commit removes the prior 862-line `tests/test_market_anchor_1x2_v2_prospective_runner.py` from parent `1f55c0a9e7f33570c06ee8358db9796d5acb2a52`. This is a real main-branch change and must not be silently undone. PR #1129 currently proposes a new 928-line test file at the same path alongside the prospective evaluator implementation. Treat that as a deliberate-but-review-required reintroduction, not as an already accepted main test; inspect its full diff during human review.

### Latest exact main-branch pre-match runs

- Original forward-only run [#47676209307](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307) completed SUCCESS on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae` at 2026-12-06 16:58:01 UTC. Its log reports `forecasts_created=0`, mode `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET`, `paid_provider_calls=0`, verified SHA for the historical source archive, 3,800 historical matches and 10 pre-prospective source files. The subsequent original forward reader reports `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, and `supabase_writes=0`. Output artifact [#15998846865](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307) is 1,460 bytes, SHA-256 `9d30f0f9758fba64b6473a9b977f13df3a35341348ed608fbb8c98cc41a3280a`.
- Latest current-form forward-only run [#47677503675](https://github.com/MaksimBlud/football-ai/actions/runs/47677503675) completed SUCCESS on the same main SHA at 2026-12-06 17:10:36 UTC. Its log reports 53 tests passed; the exact current-form source archive #15993725822 and SHA-256 `92a3985074fc9b2605f6fd7ed3b4dcaa65f860824ffcd25e92002639b2c070e9` were verified. The parent source-capture run #47662591697 completed before the archive and quote stage. The archive contained 3,930 historical match rows, 130 completed prior-day current-season fixture rows and 11 source files; source observation was 2026-12-06 14:44:51.866 UTC and archive creation was 14:44:53 UTC. The forward reader then reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Output artifact [#15999537237](https://github.com/MaksimBlud/football-ai/actions/runs/47677503675) is 443,026 bytes, SHA-256 `eec9a5c3eb9a6d8d596f0415ed7535e472d14924bc1321a6fd58b1cfebf1815b`.
- These are real source-capture/forward-reader executions, not model forecasts: both paths captured **zero** new V2 shadow predictions because no admissible saved quotes were available. They did not read or score protected target outcomes.

### PR #1130 review state and branch coordination

- [PR #1130](https://github.com/MaksimBlud/football-ai/pull/1130) is now **Ready for review** (not Draft), exact HEAD `66f4f408a133d3593bd703aaea53e834d5c809e6`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Exact push validation [#47837207744](https://github.com/MaksimBlud/football-ai/actions/runs/47837207744) and exact PR validation [#47837221461](https://github.com/MaksimBlud/football-ai/actions/runs/47837221461) both completed SUCCESS. The dedicated access-hold contract job passed 7/7 tests on each event; all eight repository PR validation workflows completed successfully on the PR head. No live source/quote/Supabase/model step ran.
- #1130 is an independent root PR against main and overlaps the source/forward workflow files changed by the #1119 → #1120 → #1122… rights/runtime restack. Do not merge both histories blindly. If #1130 is merged first, rebase/restack the #1119/#1120 child chain on the new main and rerun exact-head CI before presenting its descendants for review. Do not merge any child PR independently of its required parent.
- Existing public Actions artifacts were not deleted or rewritten. The default-deny PR prevents new live source capture and upload while rights/private storage remain unresolved; it does not retroactively make the existing public artifacts private.

The latest read-only Supabase snapshot recorded in the preceding checkpoint remains the last available database evidence. No new Supabase query was performed in this follow-up. No main merge, Supabase write/DDL, paid API request, source download, target-outcome read, model inference, production artifact change, schedule change, or other-agent configuration change occurred. HUMAN-MERGE remains mandatory.

### #1129 test-file reintroduction review note

The main revert and #1129's replacement test file were compared by exact Git blob content, not by filename alone:

- Removed main blob: `1b6907af0a473b0ce87966e4659cd1e62487251b`, 863 newline-split lines, 23 test functions.
- Proposed #1129 blob: `1b9916b06ed4e64c5df42b6fabb01aa1e5e5d5b4`, 929 newline-split lines, 25 test functions.
- 22 of the prior 23 test functions are reused; the replacement adds three capability-gate tests and removes one older entrypoint test.
- Normalized nonblank-line overlap is 355/403 unique lines (88.1% of the new file; 95.4% of the removed file).

This is consistent with an updated version of the previously reverted suite, not a wholly new test suite. It may be justified by the new private-capability implementation in #1129, but the high overlap and explicit main revert make it a required human-review item. Do not treat the file's reintroduction as automatically approved. The #1129 evaluator/code is separate from the model candidate: the frozen candidate JSON is byte-identical to main (Git blob `ac1303f6b096664983fbf52443bd0a381b23ba21`) and the frozen protocol JSON is byte-identical to main (Git blob `65729e9639720e67624c1481190aa22ae606f151`). Candidate artifact SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with exactly 19 features, 20×2 weights, `active_lambda=0`, `shadow_residual_lambda=1`, 3,799 training rows through 2026-06-30, and `opened_2026_27_outcomes_used=false`.



## 2026-12-07 14:57 UTC — correction: #1119 already guards all four original forward/source workflows; #1130 is overlapping and weaker

A second exact branch-content audit compared the four active original-V2 workflow files at main, #1119, and #1130. This supersedes the earlier sentence in this checkpoint that described #1119 as covering only candidate recovery.

### Exact overlap

PR #1119 (HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`) changes eight files, including all four active source/forward entrypoints:

- `.github/workflows/serie-a-v2-forward-preview.yml`;
- `.github/workflows/serie-a-v2-current-form-source-capture.yml`;
- `.github/workflows/serie-a-v2-current-form-forward-preview.yml`;
- `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml`;
- plus the candidate-recovery workflow, frozen-shadow validation workflow, and two regression files.

The exact #1119 branch content already sets the workflow-level live flag to false on all four source/forward workflows, gates every live step, scopes Supabase/GitHub credentials to those gated steps, and gates every artifact upload on successful execution plus the false-by-default live flag. The recovery workflow is also held. The 32-function external-access test suite explicitly checks the workflow inventory, every live step/upload, preserved cron expressions, credential scope, immutable action pins, and the production artifact guard.

### Exact CI for #1119

- Eight PR validation workflows completed SUCCESS on exact HEAD: [#47703315336](https://github.com/MaksimBlud/football-ai/actions/runs/47703315336), [#47703315277](https://github.com/MaksimBlud/football-ai/actions/runs/47703315277), [#47703315329](https://github.com/MaksimBlud/football-ai/actions/runs/47703315329), [#47703315324](https://github.com/MaksimBlud/football-ai/actions/runs/47703315324), [#47703315333](https://github.com/MaksimBlud/football-ai/actions/runs/47703315333), [#47703315440](https://github.com/MaksimBlud/football-ai/actions/runs/47703315440), [#47703315303](https://github.com/MaksimBlud/football-ai/actions/runs/47703315303), and [#47703315294](https://github.com/MaksimBlud/football-ai/actions/runs/47703315294).
- Exact branch-push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) completed SUCCESS: 118 tests passed; the production `.pkl` diff guard passed.
- The four workflow schedules remain unchanged: 06:13, 05:50, 08:18, and 08:08 UTC.

### Why #1130 should not be merged independently

PR #1130 (HEAD `66f4f408a133d3593bd703aaea53e834d5c809e6`, same base main) changes the same four workflow files plus its own validation workflow and contract-test file. Its claim that #1119 did not cover those four entrypoints is contradicted by the exact #1119 branch contents and test inventory.

The two branches are not identical. In particular, #1119 pins `actions/upload-artifact` to immutable SHA `ea165f8d65b6e75b540449e92b4886f43607fa02` in the four workflows, while #1130 uses the mutable major tag `actions/upload-artifact@v4`. #1119 also has the broader workflow-inventory / unknown-entrypoint tests. #1130's own dedicated contract job passed 7/7 and its repository PR validations passed, but that does not make its duplicate workflow edits a separate required safety layer.

**Review recommendation:** prefer #1119 as the single root default-deny PR. Do not merge #1130 independently or merge both overlapping histories. If a unique test from #1130 is desired, restack only that non-duplicate value on top of #1119 and retain immutable action pins. HUMAN-MERGE only; neither PR was merged by this audit.

### Source-first code remains a separate dependency

The main-branch `serie_a_v2_frozen_shadow_preview.py` still has a direct saved-quote reader selecting market fields without `created_at`, using a single 1,000-row limit, and without the internal source-first capability. The restacked #1126 branch adds the capability check, provider-rights/private-storage preflight, mandatory `created_at`, strict `snapshot < created_at < kickoff` checks, and bounded keyset pagination. The #1124 source-first orchestrator verifies the source archive and successful parent run before invoking its quote callback. These code changes are separate from the workflow-level hold in #1119 and remain unmerged; the live workflow hold must not be mistaken for proof that every direct Python entrypoint has already been repaired on main.

### Fresh read-only Supabase metadata — 2026-12-07 14:57 UTC

Only fixture identity and timestamp metadata were selected; no score, goal, result, price, or protected 2026/27 outcome columns were queried.

- Serie A 2026/27 `league_finished_results`: 133 rows; 130 canonical identities after the frozen V2 alias `Atalanta BC → Atalanta`; all 133 lack `source_updated_at_utc`; date range 2026-08-22 through 2026-11-30; latest persistence 2026-12-02 10:41:35 UTC.
- Serie A `odds_snapshots`: 625 rows; 620 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 63 distinct events have at least one such quote; zero future events have an eligible saved quote; latest snapshot 2026-10-13 14:48:53 UTC.
- A first query using display label `Serie A` returned zero because the stored enum is `SERIE_A`; the corrected query above is authoritative. Do not interpret the first empty result as missing table data.
- The separate prospective evaluation gate remains 0/30 eligible completed forecasts. No target outcomes were read.

### Scheduled execution and automation audit

The fresh scheduled-run list for current main SHA contains no 2026-12-07 run of Original Forward-Only, Current-Form Source Capture, Current-Form Forward-Only, or Free Real-Quote Diagnostic. The last confirmed runs remain on 2026-12-06: Original Forward [#47676209307](https://github.com/MaksimBlud/football-ai/actions/runs/47676209307), Current-Form Source [#47662591697](https://github.com/MaksimBlud/football-ai/actions/runs/47662591697), Current-Form Forward [#47677503675](https://github.com/MaksimBlud/football-ai/actions/runs/47677503675), and Free Diagnostic [#47667713960](https://github.com/MaksimBlud/football-ai/actions/runs/47667713960). These prior runs produced zero new eligible V2 forecasts.

Safe Engineering Agent Auto-Merge run [#47841627753](https://github.com/MaksimBlud/football-ai/actions/runs/47841627753) completed with `SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI`; it did not merge a PR. No automation, schedule, or other-agent setting was changed.

### Supabase security advisory (separate owner decision)

The current Supabase security advisory still reports RLS disabled on five public tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. It also reports four RLS-enabled tables with no policies. No schema or policy change was made. Do not enable RLS blindly without designing the intended policies first.

No main merge, Supabase write/DDL, paid API request, source download, quote read, target-outcome read, model inference, training, production artifact change, schedule change, or other-agent configuration change occurred. Frozen candidate, 19-feature order, weights, `active_lambda=0`, `shadow_lambda=1`, and both separate 30-event gates remain unchanged.


## 2026-12-07 15:55 UTC — corrected workflow dependency map, action pins, and fresh read-only data audit

This checkpoint supersedes the earlier inaccurate review note on PR #1130. The exact GitHub file diffs were re-read.

### Correct distinction between #1119 and #1130

- **#1119** HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` changes the recovery-candidate workflow, the frozen-shadow validation workflow, and their related tests. It does **not** change the four active original-forward/current-form workflows.
- **#1130** independently changes the four active source/forward workflows: original forward preview, current-form source capture, current-form forward preview, and free real-quote diagnostic. It sets the live flag false, gates source/quote/inference steps and artifact uploads, scopes credentials to gated steps, and preserves their existing schedules/triggers.
- The previous top-level comment #7486114583 on #1130 incorrectly described #1119 as already changing those four workflows. It was corrected in place after the exact diff audit. Do not rely on the earlier statement.

### #1130 immutable action hardening

PR #1130 now has exact HEAD `b0d7c156b31ec5c4335e5143521a9961ab297d1e`. All four live workflows pin:
- checkout v4.2.2: `11bd71901bbe5b1630ceea73d27597364c9af683`;
- setup-python v5.6.0: `a26af69be951a213d495a4c3e4e4022e16d87065`;
- upload-artifact v4.6.2: `ea165f8d65b6e75b540449e92b4886f43607fa02`.

The three tag-to-commit mappings were verified from upstream `actions/*` Git refs. Each workflow's checkout also sets `persist-credentials: false`. Regression coverage checks the exact three action references in all four workflows and preserves the existing schedule contracts.

Exact-head proof:
- Dedicated push validation [#47859553184](https://github.com/MaksimBlud/football-ai/actions/runs/47859553184): **8 tests passed**, production `.pkl` diff guard PASS.
- All **9 exact-head check-runs** completed SUCCESS on `b0d7c156b31ec5c4335e5143521a9961ab297d1e`, including targeted research tests and repository PR validations.
- An intermediate head `068fcf37be387173a7a15ee3e40c8023aee3e11c` failed one newly added static test because the regex omitted dash-prefixed YAML `- uses:` lines. The test was corrected and the final exact head above passed. The intermediate failure is superseded, not hidden.

### Integration order — do not merge overlapping workflow edits blindly

- #1119 is the recovery/frozen-validation root.
- #1130 is the distinct live source/forward default-deny root.
- #1120 and #1122–#1129 form the provider-rights, runtime, source-first and evaluator chain; several of those PRs also edit the four workflows changed by #1130.
- Safe human sequence: review/merge #1119, then #1130, then restack #1120 and its descendants onto the resulting main while preserving both holds; re-run exact-head CI for every restacked PR. The alternative is to restack #1130 onto the completed #1120–#1129 chain. Do not merge the overlapping branches independently or use stale base SHAs.
- No merge was performed by this automation.

### Fresh Supabase SELECT-only metadata (2026-12-07)

Project `besxwboamipygwvrsblz`; only timestamp/fixture identity metadata was selected, not odds values or protected target outcomes.

- `league_finished_results`, `SERIE_A` / `2026-2027`: **133 rows**, **133 distinct** (date, home, away) keys, **133 missing** `source_updated_at_utc`; date range 2026-08-22 to 2026-11-30; latest persistence 2026-12-02 10:41:35 UTC.
- `odds_snapshots`, `SERIE_A`: **625** rows total, **620** satisfying `snapshot_time_utc < created_at < commence_time_utc`, **0** future-event rows satisfying that strict ordering; latest snapshot 2026-10-13 14:48:53 UTC.
- These counts are table- and league-filter-specific; they do not establish current future quote availability. The latest stored quote remains stale for new prospective capture.
- No Supabase writes or DDL were performed.

### Frozen model and remaining gates

- Candidate path: `research/models/market_anchor_v2_serie_a_frozen_candidate.json`; Git blob `ac1303f6b096664983fbf52443bd0a381b23ba21`; artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Original 19 features, 20×2 weights, scaler/imputer, and protocol SHA `65729e9639720e67624c1481190aa22ae606f151` remain unchanged. `active_lambda=0` is the market baseline; `shadow_lambda=1` is research-only. Historical stability remains FAILED.
- Provider rights/private-storage clearance remains unresolved; the current rights manifest still denies automated capture and inference. No new source archive or prospective V2 shadow forecast was created.
- The protected prospective target-outcome gate remains **0/30**. No 2026/27 target outcomes were read. No Brier/LogLoss superiority claim is justified.
- Supabase also reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS/DDL remediation was run; policy design and owner approval are required before changing those tables.


## 2026-12-07 19:02 UTC — prospective evaluator restacked on current policy evidence

PR #1129 has been restacked onto the current exact #1128 head without changing main:

- Current #1128 base: `ba3c6cd6cf4b6e396d38d7e2a24883e5eb2ab0b1`.
- New #1129 HEAD: `58e4941cf6fe2bc372e7869436cb847f08a312cd`.
- The restack is a two-parent merge commit preserving both #1129 and #1128 histories. GitHub compare is **33 ahead / 0 behind**, with the same 18-file evaluator diff and no overlap between the two PR file sets.
- Exact pushed-HEAD run [#47897524803](https://github.com/MaksimBlud/football-ai/actions/runs/47897524803) SUCCESS: **324 tests passed**, production `.pkl` diff guard PASS.
- Offline-only validation. No provider, Supabase, quote, target-outcome, or inference access was enabled. #1129 remains Draft and stacked; HUMAN-MERGE only.

## 2026-12-07 — Supabase security advisory (read-only)

A fresh Supabase schema inspection reports RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No DDL or data mutation was performed. Enabling RLS without reviewed policies may block application access; this requires a separate owner-controlled security change.

The current main source-capture artifact `16088171169` remains in the public repository's Actions artifacts until 2027-03-07. The unmerged default-deny root PR #1119 must be manually reviewed before further scheduled live source/forward activity is considered safe. Do not download or inspect protected result columns from that archive before the frozen outcome gate.


## 2026-12-07 19:47 UTC — fresh main/run reconciliation, source gate and root hold status

This checkpoint is based on a fresh read of main, the exact open PR refs, the latest Actions job logs/artifact metadata, and SELECT-only Supabase timestamp/identity aggregates. No main ref or Supabase data/schema was changed.

### Main and accidental test-file revert

- Main remains 84c9f61e0750e73d052a600b201c04a912edb5ae (commit 2026-12-06 11:05:01 UTC, message: "revert accidental V2 test-file addition from research automation").
- That commit removed tests/test_market_anchor_1x2_v2_prospective_runner.py, blob 1b6907af0a473b0ce87966e4659cd1e62487251b.
- #1129 proposes a replacement at the same path, blob 1b9916b06ed4e64c5df42b6fabb01aa1e5e5d5b4: 929 newline-split lines / 25 test functions versus the removed 863 lines / 23 functions. The new file reuses 22 of 23 prior test functions; normalized nonblank-line overlap is 88.1% of the new file. This is an updated reintroduction, not a wholly new suite, and remains a mandatory human-review item because main explicitly reverted the earlier addition.
- #1129 remains Draft, exact HEAD 58e4941cf6fe2bc372e7869436cb847f08a312cd, based on #1128 HEAD ba3c6cd6cf4b6e396d38d7e2a24883e5eb2ab0b1. Compare is 33 ahead / 0 behind. Exact push validation #47897524803 and exact PR validation #47897541103 both SUCCESS; push run reports 324 tests and production .pkl guard PASS. This does not waive review of the reintroduced test file.

### Latest original-V2 main diagnostic

[Free Real-Quote Diagnostic #47898342596](https://github.com/MaksimBlud/football-ai/actions/runs/47898342596) completed SUCCESS on the exact main SHA above at 2026-12-07 19:06 UTC.

- 53 offline tests passed.
- Ten public Football-Data HTTP requests; 3,800 historical source rows.
- quoted_fixtures=0, diagnostic_scored=0, feature_rows_with_all_19_observed=0, and feature_rows_with_missing_values=0 (there were no quote rows to build feature vectors for).
- mode=RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET; eligible_for_frozen_prospective_cohort=false; eligible_for_product_publication=false.
- paid_provider_requests=0 and supabase_writes=0.
- Artifact ID 16094888984, 425,067 bytes, artifact ZIP SHA-256 6531043e995fa1441e189161cbcf478ea056b3f6eaaf3a609e9af067dd0c04e3, expires 2027-03-07. It contains the diagnostic plus ten public CSV source files. This is not a source-before-quote matched forecast or a verified prospective V2 observation. It is a public Actions artifact and remains part of the privacy/rights hold; no artifact was downloaded or opened in this audit.

### Current-form source and forward chain (same main SHA)

[Current-Form Source Capture #47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205) SUCCESS:

- 19 tests passed.
- Feature-input gate: 130 completed prior-day Serie A fixtures, exceeding the separate 30-fixture input threshold.
- Ten frozen historical source files / 3,930 historical rows plus the current-season file: 11 files total.
- Frozen candidate SHA a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6.
- target_outcomes_scored=false, paid_provider_calls=0, supabase_writes=0.
- Artifact ID 16088171169; archive SHA-256 5a866a7525251edd723fc0ff0f4f4af4a78351c57e07ccf8d14680ef25ac167b.

[Current-Form Forward-Only #47881058911](https://github.com/MaksimBlud/football-ai/actions/runs/47881058911) SUCCESS:

- 53 tests passed.
- Verified the exact source artifact ID/SHA and parent run ID 47880850205, workflow path, main SHA, and parent completion time before forward verification; source age at verification was 42 seconds.
- quotes_seen=0, v2_current_form_shadow_captured=0, target_outcomes_read=false, target_outcomes_scored=false.
- paid_provider_calls=0 and production_or_supabase_writes=0.
- Output artifact ID 16086237876, archive SHA-256 6dbb101e7d030f2ac8b90047a45f3ab72c2ae5bc1cc28b170a3bd4267f3b201f.

The two 30-related gates must remain distinct: the 130 completed fixtures satisfy the current-form feature-input gate; the prospective evaluation/outcome gate remains CLOSED at 0/30 eligible completed forecasts. No 2026/27 target outcomes were read or scored. The current-form source artifact was not downloaded or inspected in this audit.

### Exact current Supabase metadata (SELECT only)

Project besxwboamipygwvrsblz. Queries selected only fixture identity/timestamp fields and aggregate counts; no score, goal, result, odds-price, or protected target-outcome columns were selected.

- public.league_finished_results, SERIE_A / 2026-2027: 133 rows, 133 distinct (date, home, away) identities, 133 missing source_updated_at_utc; date range 2026-08-22 to 2026-11-30; latest persistence 2026-12-02 10:41:35 UTC.
- public.odds_snapshots, SERIE_A: 625 snapshots, 620 satisfy strict snapshot_time_utc < created_at < commence_time_utc, 63 distinct events with at least one such snapshot, zero future-event snapshots satisfying the same ordering; latest snapshot 2026-10-13 14:48:53 UTC.
- No Supabase write or DDL was performed.

### Root PR distinction and HUMAN-MERGE sequence

Fresh PR metadata and exact diffs confirm the following; this supersedes any earlier incorrect recommendation that #1119 alone holds all four active source/forward workflows:

- #1130 is the separate live source/forward default-deny root. It is open and Ready for review at exact HEAD b0d7c156b31ec5c4335e5143521a9961ab297d1e. It changes all four active source/forward workflows, sets MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false, removes job-level Supabase credentials, gates live steps and artifact uploads, pins checkout/setup-python/upload-artifact actions to immutable SHAs, and disables persisted checkout credentials. Its exact push validation #47859553184 and eight exact-head PR validation workflows (including #47859566785) completed SUCCESS. It does not alter schedules or start a live job.
- #1119 is a separate recovery-candidate / frozen-shadow-validation default-deny root; it does not change the four active source/forward workflows. Its exact eight PR validations and push run remain SUCCESS. It can be reviewed independently.
- #1120–#1129 form the provider-rights, quote-reader, source-first and evaluator chain; some descendants overlap the four workflow files in #1130. Human integration must merge/review #1130 before restacking the overlapping #1120–#1129 chain, preserving the hold and rerunning exact-head CI. #1119 is independent. Do not merge overlapping workflow histories blindly.
- Safe Engineering Agent Auto-Merge run #47898121130 was a healthy no-op: SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI. It did not merge a PR.
- #1121 continuity PR HEAD remains f64b4b8d490f07cd0db7844dd08331fb54c78337 with seven exact-head PR validation workflows SUCCESS. This checkpoint is a new documentation commit and requires fresh checks.

### Security advisory and unchanged boundaries

Supabase schema metadata still reports RLS disabled on five public tables: public.teams, public.predictions, public.match_statistics, public.league_prediction_ledger, and public.epl_ai_market_pair_ledger. These are exposed to anon/authenticated client roles. No RLS change was made; enabling RLS without reviewed policies could block the application. This remains a separate owner-controlled security decision.

No PR was merged, no main ref changed, no Supabase write/DDL occurred, no paid provider request occurred, no artifact was downloaded, no protected target outcome was read, no production .pkl changed, and no schedule or other-agent configuration was changed. Frozen V2 candidate/protocol, 19-feature contract, original weights, active_lambda=0, shadow_lambda=1, and both separate gates remain unchanged.


## 2026-12-07 19:52 UTC — correction after exact cross-branch workflow comparison

This section supersedes the contradictory root-PR statements in the 2026-12-07 15:55 UTC and 19:47 UTC checkpoints above. I re-fetched each of the four workflow files from main, #1119, and #1130 and compared normalized executable YAML (blank lines and YAML comment lines removed).

### Exact finding

- **#1119 DOES change all four active source/forward workflows**: original forward preview, current-form source capture, current-form forward preview, and free real-quote diagnostic. Its eight-file diff also includes the recovery-candidate workflow, frozen-shadow validation workflow, and two test files.
- For each of those four active workflow files, normalized executable YAML in #1119 and #1130 is **identical**. The only content difference is an explanatory comment line; no executable workflow difference was found.
- Both branches set MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false, remove job-level Supabase credentials, scope credentials to guarded live steps, gate artifact uploads, pin checkout/setup-python/upload-artifact actions to immutable SHAs, and set persist-credentials:false.
- #1119's broader workflow external-access regression suite covers the four active workflows, recovery/frozen-shadow entrypoints, live-step and artifact gates, credential scope, action pins, and schedule preservation. #1130 adds a separate validation workflow and extends the manual-quote-trigger test, but does not add a distinct executable hold for the four workflows.
- Exact #1119 CI remains eight PR validation workflows SUCCESS plus exact push run #47703292966 SUCCESS (118 tests and production .pkl guard). Exact #1130 CI also passed, but its four workflow changes are functionally duplicate.

### Correct integration decision

- **#1119 is the single root default-deny hold PR to prefer for manual review.**
- **Do not merge #1130 separately**; it duplicates the four workflow holds already present in #1119. Leave its state unchanged pending owner review; no PR was closed.
- #1120 is based directly on #1119. #1122–#1129 are its sequential descendants. The safe sequence is manual review/merge of #1119, then restack and exact-head validate #1120 through #1129 in dependency order. Do not merge a child while its parent/base SHA is stale.
- #1121 is a separate documentation PR based on main.
- The previous 19:47 statement that #1130 is the distinct live root and #1119 does not touch the four active workflows was incorrect; the exact file comparison above is authoritative. The earlier comment #7486114583 on #1130, which identifies #1119 as the broader root and #1130 as redundant, is consistent with this verified result.

No PR was merged or closed, no main ref changed, and no workflow schedule or other-agent configuration was modified.


## 2026-12-07 19:55 UTC — frozen candidate, protocol and gate byte-parity recheck

Fetched the exact JSON files from main and the current #1129 head and compared Git blob SHAs. All three are byte-identical across main and #1129:

- Frozen candidate path research/models/market_anchor_v2_serie_a_frozen_candidate.json: blob ac1303f6b096664983fbf52443bd0a381b23ba21 on both refs; artifact SHA-256 a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6.
- Parent protocol path experiments/market_anchor_1x2_v2_protocol.json: blob 65729e9639720e67624c1481190aa22ae606f151 on both refs.
- Current-form policy path experiments/market_anchor_1x2_v2_current_form_policy.json: blob 394a426c7ced81e27e12de61087a349bb972b612 on both refs.

The frozen candidate declares exactly 19 features in this order: diff_points_5, diff_points_10, diff_points_venue5, diff_goals_for_5, diff_goals_for_10, diff_goals_against_5, diff_goals_against_10, diff_corners_for_5, diff_corners_for_10, diff_corners_against_5, diff_corners_against_10, diff_yellow_5, diff_yellow_10, diff_red_5, diff_red_10, diff_goals_for_venue5, diff_goals_against_venue5, diff_corners_for_venue5, diff_corners_against_venue5. The weight matrix remains 20×2. Training rows remain 3,799 through 2026-06-30 23:59:59 UTC. Candidate metadata remains stability_gate_passed=false, automatic_promotion=false, opened_2026_27_outcomes_used=false, active_lambda=0 and shadow_residual_lambda=1.

### Two distinct 30-event gates — do not conflate them

The frozen current-form policy explicitly separates:

1. Feature-input gate: at least 30 completed primary Serie A 2026/27 fixture identities, with the query selecting only match_date/home_team/away_team and no score/result columns. Its purpose is to permit already completed current-season matches as lagged features for later quotes. The 130-event source run satisfies this input threshold.
2. Target-outcome evaluation gate: at least 30 unique eligible prospective forecasts from the frozen primary cohort must themselves have completed. Only then may the evaluator read exact target outcomes for diagnostic Brier/LogLoss scoring. Current eligible completed prospective forecasts remain 0/30, so this gate is CLOSED and no target outcomes have been read or scored.

The evaluator's constant MIN_COMPLETED_ELIGIBLE_FORECASTS=30 and its early return before outcome_loader are present in #1129. The source capture's 130 completed fixtures do not open the separate evaluation gate. No gate, threshold, candidate, protocol, feature order, weight, or lambda was changed in this audit.


## 2026-12-07 19:58 UTC — continuity PR revision status

- Documentation-only PR #1121 remains Draft, base main 84c9f61e0750e73d052a600b201c04a912edb5ae, current HEAD cb9bf0aed9f3d6d40c20b885129a287d696c14bf.
- Its only changed file is PROJECT_CONTINUITY.md. The exact commit currently has zero GitHub check-runs; no new CI validation is claimed. Earlier seven PR validation runs belong to prior HEAD f64b4b8d490f07cd0db7844dd08331fb54c78337 and must not be attributed to this commit.
- #1119 remains open/Ready for review at exact HEAD 2ad94f559a4e43a65379d9857d7c625e6908bf6f. #1130 remains open/Ready for review at b0d7c156b31ec5c4335e5143521a9961ab297d1e but is functionally redundant with #1119 on all four active source/forward workflows. #1129 remains Draft at 58e4941cf6fe2bc372e7869436cb847f08a312cd, stacked on #1128.
- No merge, branch-base change, schedule change, Supabase write/DDL, paid request, artifact download, target-outcome read, or production artifact change occurred.


## 2026-12-07 20:02 UTC — source-first CI repair promoted to direct child of #1123

Exact CI inspection found #1124 HEAD 7f356e76a96b933a54d52c19db15c2bc2b1ee3fb had 314 passed / 6 failed. Failures were stale workflow blob pins, a current-form workflow_run event predicate mismatch, static test expectations missing GitHub expression delimiters, and rights-preflight inventory assertions that did not match the source-only preflight contract.

The existing repair commit #1125 HEAD 980cc1520c622e4eb943ab134cffb7a0da366d14 is a descendant of #1124 and contains its full source-first changes plus the fixes. GitHub compare confirms #1125 is 9 commits ahead / 0 behind #1123 HEAD 8d7933d2ca4d19fe565874351aee21d7baca3d2b. I retargeted the existing #1125 PR directly to #1123 rather than creating another PR. #1125 is now the complete repaired diff; its description was updated accordingly.

- Exact push validation [#47800001254](https://github.com/MaksimBlud/football-ai/actions/runs/47800001254): SUCCESS, 320 tests passed, production .pkl diff guard PASS.
- The head SHA did not change during the base edit. No new check-runs were returned for the base-edit event; do not claim new PR-merge-commit CI.
- #1124 remains Draft and unmodified, with a comment pointing to #1125 as its repaired replacement; do not merge #1124 separately. #1125 remains Draft.
- #1126 continues to use the #1125 branch as its base, so its branch SHA is unchanged.

This restack also makes a direct-runtime gap explicit: main's serie_a_v2_live_diagnostic_report.py and serie_a_v2_current_form_source_capture.py do not yet contain the provider-rights/private-storage direct-entrypoint guards present in the #1120–#1125 source-first chain. The root workflow hold #1119 blocks scheduled/manual GitHub Actions live steps, while the source-first chain adds guards to direct Python entrypoints. Both layers are required before any authorized live use. No direct script was executed against provider or Supabase data.

No main update, merge, PR close, Supabase write/DDL, paid request, quote read, target-outcome read, production artifact change, schedule change, or other-agent configuration change occurred.


## 2026-12-07 21:54 UTC — historical feature-source hardening restacked and exact-head validated

### Fresh-main and documentation state

- Fresh default-branch commit remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- The current main `PROJECT_CONTINUITY.md` still ends with the 2026-10-10 website checkpoint. This documentation branch is the current recovery record; it remains a separate Draft PR #1121 and is not on main.
- Documentation branch `research/v2-continuity-refresh-20261207-run11` compares 26 commits ahead / 0 behind main before this checkpoint. This update changes only `PROJECT_CONTINUITY.md`; no code, workflow, schedule, model, Supabase or production file is changed.

### Root hold and current V2 chain

- #1119 exact head `2ad94f559a4e43a65379d9857d7c625e6908bf6f` compares 8 commits ahead / 0 behind main and changes the recovery/frozen-shadow workflow plus all four active original-V2 source/forward workflows. Its exact PR validation has eight successful workflow runs; separate exact push run #47703292966 passed 118 tests and the production `.pkl` guard.
- #1130 exact head `b0d7c156b31ec5c4335e5143521a9961ab297d1e` overlaps the same four active source/forward workflows. It has eight successful PR workflow runs plus its dedicated successful push validation #47859553184. It adds a separate offline validator/test extension but no distinct live-workflow hold. Prefer #1119 as the single broader root; do not merge both overlapping histories.
- #1128 current exact head `e78fc31c31b9796ad23dcaa4c89da16f652be625` is based on #1127 and passed exact push validation #47917724655: 350 tests, compilation and production `.pkl` guard. Provider source-capture and inference permissions remain false; authorization remains null.
- #1129 current exact head `0c3508dc13780199da9b726312254c26e4ffd033` is based on that exact #1128 head, 34 commits ahead / 0 behind, and passed #47917763027: 324 prospective/source-first tests plus 12 original shadow/runtime tests; production `.pkl` guard passed.
- New child PR [#1131](https://github.com/MaksimBlud/football-ai/pull/1131) restacks the existing strict historical parser/count/identity hardening from the older #1075/#1083 line onto exact #1129 HEAD. It is three commits ahead / 0 behind #1129 and changes only the historical feature adapter, its tests, and the offline prospective-restack validation workflow. Exact head `ff76c990ff53416c9889f5f909ef4e9554a2cfd6`; exact push validation [#47927957907](https://github.com/MaksimBlud/football-ai/actions/runs/47927957907) SUCCESS. Exact-head assertion, Python 3.12 dependency installation, compilation, offline evaluator/source-first/historical-parser test step, and production `.pkl` diff guard all passed. This is push validation only; PR remains Draft and HUMAN-MERGE, stacked on #1129. Do not merge it independently.

### Historical source parser finding and fix

Main's `serie_a_v2_asof_feature_manifest.py` still used `pandas.to_datetime(..., dayfirst=True, format="mixed")`, accepted ambiguous date representations, and coerced historical count fields before exact integer validation. The selective restack restores the previously tested original-V2 safeguards without importing the old divergent branch:

- Fixed-width ASCII Football-Data dates only: DD/MM/YY or DD/MM/YYYY.
- Reject ISO/timestamp/non-string/invalid date tokens.
- Exact finite nonnegative integer parsing for goals, corners and cards; reject fractional, negative, non-finite, noncanonical and unprovable large-float values.
- Validate H/D/A against all goal comparisons.
- Reject same-day canonical-team reuse after V2-local Atalanta BC → Atalanta normalization, while allowing unrelated teams to play on the same date.

The original 19-feature builder, 30-match window, feature order, frozen candidate, protocol, and standalone CLI retirement remain unchanged. The new tests are synthetic/offline only.

### Frozen candidate parity and gates

Fetched main and #1129 exact candidate/protocol/current-form-policy files. All three Git blob SHAs match byte-for-byte:

- Candidate: `ac1303f6b096664983fbf52443bd0a381b23ba21`; artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Protocol: `65729e9639720e67624c1481190aa22ae606f151`.
- Current-form policy: `394a426c7ced81e27e12de61087a349bb972b612`.

Candidate remains exactly 19 features, 20×2 weights, 3,799 training rows through 2026-06-30 23:59:59 UTC, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED, automatic promotion false. Feature-input gate is 30; target-outcome evaluation gate is separately 30. Eligible completed prospective forecasts remain 0/30; no target outcomes were read and no Brier/LogLoss comparison is available.

### Provider rights

The exact #1128 rights manifest still reports:

- `research_use_permitted=true` only within the stated scope;
- automated research source capture false;
- frozen inference false;
- AI training false;
- provider-issued source-capture and inference licenses false;
- `authorization=null`;
- `rights_status=V2_FROZEN_INFERENCE_SCOPE_UNRESOLVED`.

The two policy-page evidence notes are local paraphrases, not provider-issued permission. No live source capture or inference is authorized. The repository is still public, so public Actions artifacts are not an acceptable private source archive.

### Fresh Supabase SELECT-only metadata

The Serie A identity check must use `public.league_finished_results`, not `public.matches` (the latter currently contains EPL only). The query selected only league/season/date/team identity and source-update timestamp metadata—no score/result fields:

- SERIE_A 2026-2027: 133 raw fixture rows and 133 distinct raw identities.
- `source_updated_at_utc` missing on all 133.
- Date range 2026-08-22 through 2026-11-30.

The separate `public.odds_snapshots` query selected only league/event/timestamp metadata and applied strict chronology `snapshot_time_utc < created_at < commence_time_utc`:

- SERIE_A: 625 snapshot rows, 63 distinct events, 620 strict pre-kickoff rows across 63 events.
- Future strict pre-kickoff rows: 0.
- Latest strict pre-kickoff snapshot: 2026-10-13 14:48:53 UTC.

No quote values, target outcomes, scores or settlements were selected. No Supabase write/DDL occurred.

### Supabase application security advisory

Security Advisor still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. These five tables are exposed to anon/authenticated client roles. Do not auto-enable RLS without designed policies; the recommended DDL remains unexecuted.

### Safety and integration

No main update, merge, production `.pkl` change, candidate/protocol/feature/weight/lambda change, Supabase write/DDL, paid request, quote read, protected outcome read, source capture, live inference, training/refit, bet, publication, promotion, schedule change or other-agent configuration change occurred. #1131 is a Draft child; #1119 remains the root human-review hold; #1120–#1129 remain a dependency chain. HUMAN-MERGE only.


## 2026-12-07 21:56 UTC — fresh-main original V2 runtime recheck (no admissible forecasts)

Main is still exactly `84c9f61e0750e73d052a600b201c04a912edb5ae`. The `PROJECT_CONTINUITY.md` blob on main is still the older 2026-10-18 entry (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`); this update is documentation-only on the existing Draft #1121 branch.

### Fresh original historical Forward-Only run

[Main run #47925949196](https://github.com/MaksimBlud/football-ai/actions/runs/47925949196) completed SUCCESS on main:

- Existing original-V2/source-before-quote regression suite: **71 passed**.
- Real GitHub source attestation succeeded for artifact `16094888984`, parent source run `47898342596`, 10 pre-prospective Football-Data CSVs / 3,800 historical finished rows; GitHub ZIP SHA-256 verified.
- Existing saved-quote reader returned **0 quotes**, **0 future quotes**, **0 V2 previews**.
- Paid provider calls: 0; Supabase writes: 0; target outcomes: not read.
- Output artifact `16106969395`, 1,459 bytes, ZIP SHA-256 `1cd3100ce7ddeb49bba55eed3fc51b81326222c275e34f204fc60f3f76e1e7f1`.

This is a real source-archive attestation, not a prospective V2 prediction or quality result.

### Fresh current-form source and forward runtime

[Main source capture #47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205) completed SUCCESS at 2026-12-07 17:37:39 UTC:

- 19 offline/source-gate tests passed.
- Feature-input identity gate: 130 completed primary fixture identities; 130 prior-day current-season rows.
- 10 frozen old-season CSVs plus current `2627/I1.csv`: 11 files / 3,930 total rows.
- Original candidate SHA remained `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Source artifact `16088171169`, ZIP SHA-256 `5a866a7525251edd723fc0ff0f4f4af4a78351c57e07ccf8d14680ef25ac167b`.

[Main current-form forward run #47928197479](https://github.com/MaksimBlud/football-ai/actions/runs/47928197479) completed SUCCESS at 2026-12-07 21:55 UTC:

- 53 regression tests passed.
- Independently verified source artifact `16088171169`, its SHA-256, and successful parent run `47880850205` completed before any quote.
- Source age at verification: 15,466 seconds.
- **0 quotes**, **0 current-form V2 shadows**, no blocked quote cases because no quote was present.
- Target-outcome evaluation gate remains closed; target outcomes read/scored: false.
- Paid provider calls: 0; Supabase writes: 0.
- Output artifact `16108039363`, ZIP SHA-256 `e6406c691fd591e20b9495b6ea9b35b4be23e68fc1e491a2dfe2cb287b3ba8fd`.

The 130 completed fixtures satisfy only the separate feature-input gate. They do NOT satisfy the 30 completed prospective-forecast target-outcome gate. No Brier/LogLoss comparison is available.

### Main live-workflow hold remains urgent

The current main `.github/workflows/serie-a-v2-forward-preview.yml` is active and still has a daily schedule, job-wide `SUPABASE_URL/SUPABASE_KEY`, mutable `actions/checkout@v4` and `actions/setup-python@v5` references, and an `if: always()` artifact upload. The current-form forward/source workflows also ran on main and uploaded public GitHub Actions artifacts. The provider-rights manifest still denies automated source capture and frozen inference (`authorization=null`), and the repository is public.

Root PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the preferred single default-deny hold for all four active original-V2 source/forward workflows plus recovery/frozen-shadow entrypoints. Its base is exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`; eight PR validation workflow runs succeeded, and separate exact-head push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) passed 118 tests and the production `.pkl` guard. It remains open and HUMAN-MERGE only. Do not merge overlapping #1130 as a second root.

### Exact #1131 CI count correction

The exact pushed-head log for [#1131 run #47927957907](https://github.com/MaksimBlud/football-ai/actions/runs/47927957907) reports **385 passed in 3.77s** (not 350); exact-head assertion, Python 3.12 install, compilation and production `.pkl` diff guard all passed. PR #1131 remains Draft, three commits ahead / zero behind its exact #1129 parent, and must not merge independently.

### Current read-only Supabase metadata

A fresh SELECT-only aggregate again returned 133 Serie A 2026/27 fixture rows / 133 distinct identities; `source_updated_at_utc` is null for all 133. The strict odds timestamp query (`snapshot_time_utc < created_at < commence_time_utc`) returned 620 pre-kickoff snapshots across 63 events and **0 future events**; latest snapshot remains 2026-10-13 14:48:53 UTC. No odds values, scores, result fields or settlements were selected.

Security Advisor still reports RLS disabled on five public tables (`teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, `epl_ai_market_pair_ledger`). No DDL was executed.

No main update, merge, production `.pkl` change, model/feature/weight/lambda change, Supabase write/DDL, paid request, target-outcome read, bet, publication, promotion, schedule change or other-agent configuration change occurred.


### Important qualification — current-form main artifact is not yet fixture-set-attested

The fresh main current-form source run `47880850205` proves its GitHub ZIP digest, source observation time, parent workflow identity and 130-row feature-input count. It does **not** prove that the canonical fixture-identity set in the identity-only Supabase response equals the fixture-identity set in the current-season CSV: main's current `serie_a_v2_current_form_source_capture.py` still uses the count-only `read_completed_primary_event_count` path.

The required exact-set safeguard is in stacked PR [#1127](https://github.com/MaksimBlud/football-ai/pull/1127), exact HEAD `7824d5a6989a58a5ace2d64b1d387a10331e0ad2`:

- Fetch one bounded, exact-count identity-only metadata response.
- Canonicalize `(match_date, home_team, away_team)` from both metadata and CSV.
- Require set equality before old-history downloads/output directory creation.
- Record SHA-256 for both identity sets.
- Revalidate those identity hashes against the archived CSV before the forward reader accepts it.
- Keep the 30-event feature-input gate separate from the 30-forecast target-outcome gate.

Exact source-first validation [#47806347010](https://github.com/MaksimBlud/football-ai/actions/runs/47806347010) passed **325 tests** and the production `.pkl` diff guard. The PR-triggered source-capture validation [#47806357292](https://github.com/MaksimBlud/football-ai/actions/runs/47806357292) passed 29 offline tests and skipped provider/Supabase/artifact steps under default-deny.

Therefore artifact `16088171169` is SHA/parent-time verified but must **not** be treated as having the stronger exact fixture-set attestation until #1127 and its parent chain are reviewed and merged by the owner. This does not invalidate the 130 identity count; it limits the provenance claim. No source or target outcome was read in this review.


## 2026-12-08 01:25 UTC — strict current-form token handling and root-hold diff correction

### New source-parser defect and CI-confirmed fix

The exact #1132 current-form parser preserved source cells as strings but still allowed pandas' default NA-token inference. A literal date token such as `NA`, `N/A`, `NULL` or `NaN` could become a missing value before the strict date parser, and a completed row with an empty date could be silently filtered. This is a source-integrity defect, not a model change.

Stacked [PR #1133](https://github.com/MaksimBlud/football-ai/pull/1133) fixes this on exact HEAD `8e6339b34356e8b97172ae232eb7f8c570015e73` (four commits ahead / zero behind exact #1132 parent `9f9d02ea09370413ab87648e6daf38804fb8e059`):

- Read CSV source tokens with `dtype=str, keep_default_na=False`.
- Reject a completed H/D/A row with an empty fixture date.
- Retain strict rejection of nonblank malformed date tokens.
- Add synthetic regressions for NA/N/A/NULL/NaN and empty completed-row dates.
- Update the forward-reader's pinned source-capture script blob SHA to the exact changed parser blob.

Exact final-HEAD CI, all SUCCESS:

- [Original V2 Prospective Evaluator Restack #47962094830](https://github.com/MaksimBlud/football-ai/actions/runs/47962094830): **402 passed**, exact pushed-HEAD assertion and production `.pkl` diff guard PASS.
- [Market Anchor V2 Shadow Validation #47962105118](https://github.com/MaksimBlud/football-ai/actions/runs/47962105118): **341 prospective/source-first tests + 12 frozen-shadow tests PASS**.
- [Current-Form Source Capture #47962105111](https://github.com/MaksimBlud/football-ai/actions/runs/47962105111): **96 tests PASS**.

The first #1133 head `28dd3c438d114ba2ea65aa580f01e89af92eda7c` exposed one stale source-script blob pin after 401 tests passed; the exact pin was corrected and the final HEAD above passed. This is offline validation only: live steps remain default-denied; no source download, Supabase access, quote read, inference, protected target-outcome read, paid request or production change occurred. #1133 remains Draft and must follow its complete parent chain.

### Correction — actual overlap between root PRs #1119 and #1130

A direct changed-file and patch comparison corrects the earlier #1121 note:

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) changes **all four** active original-V2 source/forward workflows (`serie-a-v2-forward-preview.yml`, current-form source capture, current-form forward preview, and free real-quote diagnostic), plus the recovery-candidate and frozen-shadow workflows and two regression files. Its patches set the live flag false, gate source/quote/inference and artifact upload steps, move credentials to gated steps, pin checkout/setup-python/upload-artifact and disable persisted checkout credentials. Exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; base main `84c9f61e0750e73d052a600b201c04a912edb5ae`; 8/8 PR checks SUCCESS and exact push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) passed 118 tests plus the production `.pkl` guard.
- [PR #1130](https://github.com/MaksimBlud/football-ai/pull/1130) repeats the same four workflow access-hold changes and adds a dedicated offline validation workflow plus exhaustive assertions for all four workflows' default-deny behavior, unchanged cron strings, immutable Action pins and `persist-credentials: false`. Exact HEAD `b0d7c156b31ec5c4335e5143521a9961ab297d1e`; base main is the same SHA; all 9 exact-head check-runs SUCCESS.

Therefore the #1130 description's statement that #1119 does not guard the four active source/forward entrypoints is contradicted by the actual #1119 changed-file list and patches. #1119 is the broader root; #1130 is overlapping supplemental validation, not a second independent root. Do not merge both as competing roots. If the exhaustive validator is retained, carry/restack its unique workflow and regression assertions after #1119; no such restack has been made in this update. HUMAN-MERGE remains mandatory.

### Fresh Supabase metadata — SELECT only

Queries selected only fixture identity and timestamp metadata:

- `public.league_finished_results`, SERIE_A 2026-2027: **133 rows / 133 distinct fixture identities**; `source_updated_at_utc` missing on all 133; latest `persisted_at_utc` 2026-12-02 10:41:35.033944 UTC; latest match date 2026-11-30.
- `public.odds_snapshots`, SERIE_A: **625** snapshots; **620** satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`, across **63** events; **0** future events have strict pre-match snapshots; latest strict pre-match snapshot 2026-10-13 14:48:53.042620 UTC.

No odds values, scores, target outcomes or settlements were selected. No Supabase write/DDL occurred.

### Security and frozen-model state

Supabase Security Advisor still reports RLS disabled on five public tables: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. These tables are exposed to anon/authenticated client roles. Do not auto-enable RLS without designed policies; the remediation DDL remains unexecuted.

Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main's `PROJECT_CONTINUITY.md` blob remains the older `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this update is only on documentation PR #1121.

Original frozen candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`. Historical stability gate remains FAILED; target-outcome gate remains CLOSED at 0/30 eligible prospective completed forecasts. No Brier/LogLoss comparison or superiority claim is available.

No main update, merge, production `.pkl` change, candidate/feature/weight/lambda change, Supabase write/DDL, paid request, quote read, protected outcome read, inference, refit, bet, publication, promotion, schedule change or other-agent configuration change occurred.


## 2026-12-08 — Football-Data.co.uk source-rights blocker (official policy review)

The official [Football-Data.co.uk contact / fair data usage policy](https://football-data.co.uk/contact.php) was checked on 2026-12-08. It says the free CSV/Excel data is intended for private individuals for personal betting and/or academic research, via manual download or at most light automated download (**twice per week maximum**). It explicitly says the free data is not intended for commercial or AI data-training projects involving automated bots/scrapers or heavy host demand, and that permission should be assumed absent for uses outside the stated purposes unless permission is granted.

This is a material provider-rights blocker, not merely a technical rate-limit. Publicly downloadable CSVs do not establish permission for this project's automated AI/research pipeline. No assumption is made that this private Football AI project qualifies as academic research or personal use.

The current main workflow definitions include daily source-download schedules:
- `.github/workflows/serie-a-v2-current-form-source-capture.yml`: `50 5 * * *` (daily; downloads ten frozen historical CSVs plus current-season CSV).
- `.github/workflows/serie-a-v2-free-real-quote-diagnostic.yml`: `13 6 * * *` (daily; downloads the historical public CSV set).

Those frequencies exceed the provider's stated maximum of two automated download sessions per week. Do not run, dispatch, retry, or expand automated downloads from this provider while rights remain unresolved. Do not infer permission from the fact that the files are public. No further provider download was made during this review.

The existing default-deny root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, gates the live source/forward/diagnostic entrypoints and their artifact uploads behind `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, while preserving existing schedules. This is the safe code-level hold; it has not been merged. HUMAN-MERGE remains mandatory. No schedule, main branch, workflow setting, provider account, Supabase data, or model artifact was changed.

If this source is ever to be used again, require documented owner/provider clearance for the actual use and permitted automation frequency first, or select a source with explicit compatible rights. This rights gate is independent of the frozen 30-primary-completed-forecast target-outcome gate.


## 2026-12-08 — CURRENT_FORM_FORWARD_EXACT_WORKFLOW_PATH_GUARD_V1, PR #1138

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main changes were made by this run.
- Re-read the current-form forward-only workflow on main and on its dependency branch. It accepted two upstream workflow display names but did not bind either name to the exact source workflow file path. This left the same display-name spoofing/provenance gap already found in the original forward-only workflow.
- PR [#1138](https://github.com/MaksimBlud/football-ai/pull/1138) adds exact path checks for both accepted upstream sources:
  - `Serie A V2 Current-Form Source Capture` -> `.github/workflows/serie-a-v2-current-form-source-capture.yml`.
  - `Serie A Odds Snapshots` (manual `workflow_dispatch` only) -> `.github/workflows/serie-a-odds-snapshots.yml`.
- Uses the documented top-level `workflow` object in the `workflow_run` webhook payload, exposed to Actions expressions as `github.event.workflow.path`; see [GitHub workflow_run webhook payload](https://docs.github.com/en/webhooks/webhook-events-and-payloads#workflow_run).
- Added a static regression binding each accepted display-name/event pair to its exact path and a dedicated Python 3.11/3.12 CI workflow. Both push validation and PR validation ran on exact head `7dd7b8c0432a182c32162ce9ee1210b5a946cb70`; the inherited original-forward path guard also ran on that same head. All six check-runs succeeded, including the production `.pkl` diff guards.
- PR #1138 is Draft and is a child of [#1136](https://github.com/MaksimBlud/football-ai/pull/1136), itself a child of root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119). Required HUMAN-MERGE order remains #1119 -> #1136 -> #1138. None has been merged by this research task.
- The current-form workflow's `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` remains unchanged. No workflow dispatch, provider request, quote read, Supabase write, schedule change, production artifact change, or target-outcome read occurred.
- Fresh Supabase SELECT-only metadata check remains: Serie A 2026/27 `league_finished_results` has 143 identities, 132 missing `source`, 132 missing `source_competition`, and all 143 missing `source_updated_at_utc`; `odds_snapshots` has 625 total rows, 620 satisfying `snapshot_time_utc < created_at < commence_time_utc`, and 0 future events with valid pre-match quotes. No new prospective cohort can be formed from these records.
- Original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 frozen features, active lambda 0, shadow residual lambda 1, and prospective target-outcome gate 0/30. No Brier/LogLoss superiority claim is available.


## 2026-12-08 10:54 UTC — fresh main runtime and pre-match evidence refresh

### Main and workflow state

- Fresh default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main branch protection is still disabled. No main update or repository-setting change was made.
- The four relevant main workflows are still enabled (`state=active`) and their checked cron expressions remain unchanged:
  - current-form source capture: `50 5 * * *`;
  - free real-quote diagnostic: `13 6 * * *`;
  - original forward-only: `8 8 * * *`;
  - current-form forward-only: `18 8 * * *`.
- The latest scheduled runs returned for main as of this check are still on 2026-12-07: source capture [#47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205) at 17:36:43 UTC; free diagnostic [#47898342596](https://github.com/MaksimBlud/football-ai/actions/runs/47898342596) at 19:05:52 UTC; original forward [#47925949196](https://github.com/MaksimBlud/football-ai/actions/runs/47925949196) at 21:42:41 UTC; current-form forward [#47928197479](https://github.com/MaksimBlud/football-ai/actions/runs/47928197479) at 21:54:47 UTC. No later scheduled run for these four workflows was returned by the main-SHA schedule-run query as of 2026-12-08 10:54 UTC. Their state is active, so absence of a later run is not evidence that a workflow was disabled.
- Two newer current-form forward `workflow_run` runs, [#48025565238](https://github.com/MaksimBlud/football-ai/actions/runs/48025565238) and [#48025763843](https://github.com/MaksimBlud/football-ai/actions/runs/48025763843), completed as **SKIPPED**. They did not produce a live quote-read or shadow-capture result.
- The root default-deny PR #1119 is still unmerged. Consequently, its workflow-level live-access hold is not yet present on main. Do not dispatch or retry any provider/source workflow while provider rights remain unresolved. The scheduled runs below are existing main activity, not actions initiated by this research run.

### Exact main runtime results — no prospective quotes

- Current-form source capture [#47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205) completed successfully on main. Its actual summary reported 130 completed primary-event metadata identities, 130 completed prior-day current-season CSV rows, 10 frozen historical files, 11 source files total, the unchanged candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid-provider calls, zero Supabase writes, and no target-outcome scoring. It created source artifact **16088171169**, 441,850 bytes, at 2026-12-07 17:37:35 UTC. Its verified SHA-256, later reported by the forward reader, is `5a866a7525251edd723fc0ff0f4f4af4a78351c57e07ccf8d14680ef25ac167b`.
- Current-form forward [#47928197479](https://github.com/MaksimBlud/football-ai/actions/runs/47928197479) verified that exact source artifact and its successful main parent run before any quote read. The verified source was 15,466 seconds old at verification; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and `production_or_supabase_writes=0`. It created artifact **16108039363** (443,028 bytes), which is a zero-quote forward report, not a prospective observation.
- Free diagnostic [#47898342596](https://github.com/MaksimBlud/football-ai/actions/runs/47898342596) succeeded but reported **0 quoted fixtures, 0 diagnostic scores, and no frozen prospective eligibility**.
- Original forward [#47925949196](https://github.com/MaksimBlud/football-ai/actions/runs/47925949196) verified historical source artifact **16094888984** from parent run #47898342596: 10 pre-prospective historical files and 3,800 historical rows. Its actual summary reported `future_quotes_checked=0`, `quotes_seen=0`, `v2_diagnostic_previews_captured=0`, zero paid-provider calls, and zero Supabase writes. Artifact **16106969395** therefore contains source attestation / empty forward diagnostics, not a V2 prospective forecast.
- These successful workflow conclusions prove code-path execution and source SHA checks, not model quality or a market comparison.

### Supabase metadata — SELECT only, no target fields

- Read only `league`, `season`, fixture dates/team identities, source labels, source-update timestamps and persistence timestamps from `public.league_finished_results`; no goals or result columns were selected.
- Serie A 2026-2027: **143 rows / 143 raw fixture keys**; 132 null `source`, 132 null `source_competition`, and all 143 null `source_updated_at_utc`. Match-date range: 2026-08-22 through 2026-12-07. Latest persistence time: 2026-12-08 01:49:17.161745 UTC.
- The last current-form archive contains 130 prior-day current-season rows from its 2026-12-07 17:37 UTC capture. The current metadata count is now 143. This is a **13-row count difference**, not proof of exactly 13 missing canonical identities; an exact fixture-set join was not recomputed in this check. The archive must not be represented as matching the current 143-row set.
- Serie A odds metadata: **625** snapshots, **620** satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`, across **63** events; **0** future events have strict pre-match quotes. Latest strict pre-match `created_at`: 2026-10-13 14:48:53.157404 UTC. No odds values or outcomes were selected.
- No Supabase writes or DDL occurred.

### Open PR chain correction and exact CI

- Root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, based on main, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; **9/9 exact-head checks SUCCESS**. It changes all four active source/forward/diagnostic workflows plus recovery/frozen validation to default-deny live access, scoped credentials, pinned Actions and gated artifact uploads. It is the root to review manually; no merge occurred.
- [#1136](https://github.com/MaksimBlud/football-ai/pull/1136) remains Draft child of #1119, exact HEAD `e471cabd77a9ed80220ae387d6c190d0f3d849f7`; **4/4 exact-head checks SUCCESS**.
- [#1138](https://github.com/MaksimBlud/football-ai/pull/1138) remains Draft child of #1136, exact HEAD `7dd7b8c0432a182c32162ce9ee1210b5a946cb70`; **6/6 exact-head checks SUCCESS**.
- [#1134](https://github.com/MaksimBlud/football-ai/pull/1134) remains Draft on the parser/source-first chain; [#1137](https://github.com/MaksimBlud/football-ai/pull/1137) remains its Draft child, exact HEAD `8ddbc7b04f7ad9032fbaf25e6aa11efcd5aa7206`; **3/3 exact-head checks SUCCESS**.
- Source-first restack [#1125](https://github.com/MaksimBlud/football-ai/pull/1125) is the repaired complete replacement for sibling [#1124](https://github.com/MaksimBlud/football-ai/pull/1124): #1124 exact HEAD `7f356e76a96b933a54d52c19db15c2bc2b1ee3fb` had one failed offline-regression check; #1125 exact HEAD `980cc1520c622e4eb943ab134cffb7a0da366d14` passed its exact push validation. #1125 contains the direct CLI source-capture/inference guards and the source-first changes; do not merge #1124 separately.
- #1121's preceding documentation HEAD had **7/7 exact-head checks SUCCESS**. This appended update is a new commit and must receive its own exact-head validation before the documentation PR can be described as fully validated.

### Frozen V2 state

- Main candidate JSON blob SHA-1: `ac1303f6b096664983fbf52443bd0a381b23ba21`; its embedded frozen artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Protocol blob SHA-1 remains `65729e9639720e67624c1481190aa22ae606f151`.
- The unchanged contract remains 19 features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, and target-outcome gate **0/30** eligible completed prospective forecasts.
- No Brier/LogLoss comparison or V2-over-market superiority claim is available.

No merge, main change, production `.pkl` modification, model/feature/weight/lambda change, Supabase write/DDL, paid request, quote read, target-outcome read, inference, training/refit, bet, publication, promotion, schedule change, or other-agent configuration change was performed by this research run.


---

## 2026-12-08 — fresh main, workflow and source-rights audit (run 11)

### Main and exact workflow state

- Fresh default-branch SHA remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Its commit message is `revert accidental V2 test-file addition from research automation`; no new main commit was observed in this run.
- GitHub's branch object reports `main.protected=false` and protection disabled. The separate protection endpoint returned 403 to the connected integration, so no additional branch-protection detail is claimed.
- The four V2 workflows are still `active` on main:
  - Original Forward-Only Preview, workflow 384396543, `.github/workflows/serie-a-v2-forward-preview.yml`;
  - Current-Form Forward-Only Preview, workflow 388278241;
  - Current-Form Source Capture, workflow 388278243;
  - Free Real-Quote Diagnostic, workflow 383357181.
- Their latest observed scheduled main runs are still from 2026-12-07:
  - source capture #47880850205, 17:36:43 UTC, SUCCESS;
  - free diagnostic #47898342596, 19:05:52 UTC, SUCCESS;
  - original forward #47925949196, 21:42:41 UTC, SUCCESS;
  - current-form forward #47928197479, 21:54:47 UTC, SUCCESS.
- No scheduled V2 run on main dated 2026-12-08 was present in the Actions run list as of 12:49 UTC. The newer current-form forward run #48025763843 (09:05:05 UTC) was a `workflow_run` event and its only job was SKIPPED; the source-capture parent was a pull-request run, not a successful main source capture. It created no live V2 observation.
- The 2026-12-07 successful runs remain zero-quote evidence, not forecasts: source capture #47880850205 archived 130 completed current-season identities; free diagnostic #47898342596 reported zero quoted fixtures and zero diagnostic scores; original forward #47925949196 reported zero future quotes; current-form forward #47928197479 reported zero quotes and zero current-form shadows.
- The default-deny root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, based on main, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; all 9 exact-head check-runs are SUCCESS. It has not been merged, so its live-access hold is not yet active on main.

### Supplemental root #1130 — do not merge as a second root

- [#1130](https://github.com/MaksimBlud/football-ai/pull/1130) is an additional offline workflow-validation proposal, not a missing default-deny root. Its exact HEAD is `b0d7c156b31ec5c4335e5143521a9961ab297d1e`; all 9 exact-head check-runs are SUCCESS.
- GitHub compare from #1119 HEAD to #1130 HEAD reports `diverged`, `ahead_by=16`, `behind_by=8`, with main as their merge base. The PR body explicitly says its workflow patches overlap #1119 and it must not be merged as a competing root. Its unique offline validation workflow/test assertions would need a clean child restack after #1119 if retained. No rebase, retarget, close, merge or other PR mutation was performed in this run.

### Exact original V2 feature contract

The current main candidate JSON still has blob SHA-1 `ac1303f6b096664983fbf52443bd0a381b23ba21` and embedded artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. The 19 ordered features are:

`diff_points_5`, `diff_points_10`, `diff_points_venue5`,
`diff_goals_for_5`, `diff_goals_for_10`,
`diff_goals_against_5`, `diff_goals_against_10`,
`diff_corners_for_5`, `diff_corners_for_10`,
`diff_corners_against_5`, `diff_corners_against_10`,
`diff_yellow_5`, `diff_yellow_10`,
`diff_red_5`, `diff_red_10`,
`diff_goals_for_venue5`, `diff_goals_against_venue5`,
`diff_corners_for_venue5`, `diff_corners_against_venue5`.

The candidate remains 20x2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, and target-outcome gate 0/30. The protocol blob SHA-1 remains `65729e9639720e67624c1481190aa22ae606f151`. No feature, scaler, imputer, weight, lambda or gate was changed; no target outcomes were read.

### New free-source rights screening

- Football-Data.co.uk's current fair-data-use policy says its free files are intended for private individuals' personal betting and/or academic research, via manual download or at most light automated download twice weekly. It explicitly says the files are not intended for commercial or AI data-training projects. This is incompatible with enabling the current automated AI-model source-capture/inference path absent a separately valid licence; no download was performed. Official policy: https://football-data.co.uk/contact.php
- [openplay](https://github.com/nlbair/openplay) declares CC-BY 4.0 and reports 4,549 Serie A matches with event data across 2014/15–2025/26. Its data dictionary includes source-page URL and scrape timestamp fields, but the release does not establish rights from the underlying WhoScored source; 2026/27 is not included. The dataset licence alone is insufficient to clear upstream rights. HOLD; no download or model use. README: https://github.com/nlbair/openplay ; data dictionary: https://github.com/nlbair/openplay/blob/main/DATA_DICTIONARY.md
- [StatsBomb Open Data](https://github.com/hudl/open-data) — direct catalogue/match-metadata audit 2026-12-16: the official README describes public research use and requires StatsBomb attribution/logo; GitHub repository metadata is `Other/NOASSERTION`, and `LICENSE.pdf` exists but remains unreviewed, so no complete project-use permission is established (README blob `6b55bd017eb520c99948958f56a410f716ca1b40`; LICENSE.pdf blob `66c0b4be6bf38b720d347bb140d70b9c47d9a676`). The official catalogue has 80 competition-season entries (blob `bd6defcc115c97094e12d07fea152da42e999151`); men’s Serie A contains only 2015/16 (380 matches, match-file blob `3d4bb57463ab6590397b7b04bce944b32d11cd86`) and 1986/87 (one match, blob `086b598b93d35de78459b0de592e6186e036c7ef`); 2023/24 women’s Serie A has 130 matches and is not eligible for the men’s primary cohort. There is no men’s 2016/17–2025/26 panel or 2026/27 feed. For the 380-match 2015/16 file, `last_updated` ranges from 2023-03-10 to 2025-08-15 and is on/after the match date for all 380 records; it is not a first-observed timestamp and cannot prove source-before-quote. Only catalogue/match metadata were inspected; no event/lineup/Parquet bulk files were downloaded or ingested. Machine-readable HOLD: `research/source_rights/statsbomb_open_data_candidate.json`; offline guard: `tests/test_v2_statsbomb_open_data_audit.py`. HOLD for V2 capture/inference/training pending review of the agreement/upstream rights and a complete timestamped prospective feed.
- [Sports Data Vault](https://sportsdatavault.com/en/terms) is not free (published archive/monthly pricing) and its terms limit files to the purchaser's internal research/analysis; its source statement says data is collected from public pages/APIs and that it is not affiliated with or licensed by those sources. REJECT for the free, rights-cleared source requirement.
- Existing open-matchday and 11footy candidates remain HOLD for the previously recorded non-commercial/upstream-provenance reasons. No new source has been admitted.

### Read-only Supabase metadata refresh

Only SELECT aggregates over fixture identity/provenance timestamps and quote chronology were run. No score/result/settlement/odds-price fields were selected.

- `public.league_finished_results`, `SERIE_A`: 143 rows, 143 raw fixture identities; 132 null `source`, 132 null `source_competition`, and 143 null `source_updated_at_utc`. Latest match date 2026-12-07; latest persistence 2026-12-08 01:49:17.161745 UTC.
- `public.odds_snapshots`, `SERIE_A`: 625 snapshots; 620 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 63 events; zero future events with a strict pre-match snapshot. Latest strict snapshot time 2026-10-13 14:48:53.042620 UTC.
- No Supabase writes or DDL occurred.

### Next safe sequence

1. Owner manually reviews/merges root #1119 only at its verified exact HEAD; do not merge #1130 as a competing root.
2. Continue dependency-ordered source-first and workflow-path children only after their parents.
3. Keep all source capture/inference disabled until both provider rights and private artifact storage are positively proven.
4. Obtain an authorized source archive, verify exact identity membership and SHA, and prove source/archive completion before any quote read.
5. Calculate only the frozen 19 V2 features with the original weights; keep `active_lambda=0` and `shadow_lambda=1`.
6. Preserve the 30-primary-completed-event outcome-read gate. Only after it is satisfied may the independent market comparison be opened and Brier/LogLoss computed.

No main change, merge, production `.pkl` change, Supabase write/DDL, paid request, quote read, target-outcome read, inference, training/refit, bet, promotion, schedule change or other-agent configuration change occurred in this run.


## Verified V2 research addendum — 2026-12-08 14:15 UTC

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. No main mutation or PR merge occurred.

### New source candidate audit — SportsAPI.app (distinct from SportAPI.ai)

- New PR [#1139](https://github.com/MaksimBlud/football-ai/pull/1139), latest exact HEAD `c3e64c4110c80d54414d7dd36a09dd2d6e625b73`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Follow-up exact-head PR CI: **9/9 SUCCESS** — Targeted Research Tests, Product Contract Tests, Research Validation, SportsAPI.app offline audit on Python 3.11 and 3.12, frozen shadow regressions, Bundesliga, Ligue 1 and Serie A validation. Exact runs: [#48081237732](https://github.com/MaksimBlud/football-ai/actions/runs/48081237732), [#48081236677](https://github.com/MaksimBlud/football-ai/actions/runs/48081236677), [#48081236752](https://github.com/MaksimBlud/football-ai/actions/runs/48081236752), [#48081236804](https://github.com/MaksimBlud/football-ai/actions/runs/48081236804), [#48081236854](https://github.com/MaksimBlud/football-ai/actions/runs/48081236854), [#48081236713](https://github.com/MaksimBlud/football-ai/actions/runs/48081236713), [#48081236735](https://github.com/MaksimBlud/football-ai/actions/runs/48081236735).
- Provider is `sportsapi.app` / 456MEDYA LTD; do not conflate it with `sportapi.ai` audited in PR #995.
- Schema lists match-level `cornerKicks`, `yellowCards`, `redCards` and event detail `secondYellow`, which is promising schema overlap with the original 19 features. Exact Serie A per-fixture completeness and semantic parity remain unverified.
- Free is a **3-day trial**, not a permanent free tier: 500 requests/day, 10/minute and seven days of history are available during the trial; the official error reference says every key receives HTTP `402 free_trial_ended` on every route after the trial until a paid plan starts. Terms updated 2026-12-08 limit Free to evaluation/testing/development, not commercial use; public/live websites are commercial even when free. Section 4 describes data storage while an active paid plan or free trial exists, but does not clearly grant continuing Free-plan raw retention; rights end with the subscription/account. Upstream third-party field rights are not disclosed. Official limits: https://sportsapi.app/pricing and https://sportsapi.app/docs/errors.
- Decision: `HOLD_FREE_PLAN_NONCOMMERCIAL_AND_RETENTION_SCOPE`. No account/key, API call, download, feature calculation, inference, training, target-outcome read, or Supabase access. No integration.

### New exact workflow provenance guard in prospective evaluator

- Updated existing [PR #1129](https://github.com/MaksimBlud/football-ai/pull/1129), exact HEAD `c8351c156f8685fb4970b5365c5da4fb37fbed70`, base PR #1128 exact HEAD `e78fc31c31b9796ad23dcaa4c89da16f652be625`.
- The evaluator's `workflow_run` trigger now requires exact upstream workflow path `github.event.workflow.path == '.github/workflows/serie-a-v2-current-form-forward-preview.yml'`, in addition to the existing name/branch/conclusion/event predicates. A regression assertion pins this path.
- Exact-head validation [#48078027829](https://github.com/MaksimBlud/football-ai/actions/runs/48078027829): **2/2 jobs SUCCESS** (frozen V2 validation and prospective/source-first restack validation); production `.pkl` diff guard passed.
- PR #1129 remains Draft and depends on #1128 → #1127 → #1126 → #1125. No merge.
- Live-access remains false. This was offline validation only; no source/quote requests, Supabase access, or target-outcome reads.

### Current frozen-model and gate state

- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 original features, 20×2 weights, 3,799 training rows through 2026-06-30.
- `active_lambda=0`; `shadow_residual_lambda=1`; historical stability gate FAILED.
- Preregistered prospective completed-event outcome gate remains 0/30. No Brier/LogLoss comparison on an eligible independent sample exists; no superiority claim is supported.

All changes above are in separate open PR branches. HUMAN-MERGE remains mandatory. No production `.pkl`, original weights/features/scaler, Supabase rows/schema, schedules, or other-agent settings were changed.


### Supabase exact season-key clarification — independently rechecked 2026-12-08

A fresh metadata-only SELECT confirms the stored Serie A season key is `2026-2027` (not `2026/27`). This exact filter is required for repeatable queries.

`public.league_finished_results`, filter `league='SERIE_A' AND season='2026-2027'`:
- 143 rows and 143 raw fixture identities;
- `source IS NULL`: 132;
- `source_competition IS NULL`: 132;
- `source_updated_at_utc IS NULL`: 143;
- latest match date: 2026-12-07;
- latest persisted timestamp: 2026-12-08 01:49:17.161745 UTC.

`public.odds_snapshots`, filter `league='SERIE_A'`:
- 625 snapshots across 63 events;
- 620 rows satisfy `snapshot_time_utc < created_at < commence_time_utc`, covering 63 events;
- future events with a strict pre-match snapshot: 0;
- latest strict pre-match snapshot: 2026-10-13 14:48:53.042620 UTC.

These queries selected only fixture identity/timestamps/source metadata and odds-snapshot timestamps/counts. No score, result, settlement or target-outcome columns were selected. No writes or DDL occurred. The source-provenance gaps remain unchanged.


### 2026-12-08 — PitchAPI audit restack and exact schema review

- Existing PitchAPI audit [#973](https://github.com/MaksimBlud/football-ai/pull/973) was restacked onto current main `84c9f61e0750e73d052a600b201c04a912edb5ae`; it is now **1 commit ahead / 0 behind**, exact HEAD `388d5eb9355dbce44757ce68d600bdd47b424871`, with **10/10 exact-head checks SUCCESS**. No duplicate PR was created.
- New official evidence: PitchAPI's comparison page says the service is **not a licensed feed for broadcast or betting integration** and does not resell another party's proprietary dataset. Its Terms allow broad use of API responses but expressly disclaim ownership of third-party competition data; upstream provider identities/licences remain undisclosed.
- The OpenAPI `MatchStats` schema defines `MatchStatItem.key` and `title` as unconstrained strings, without an enum or stable field catalogue. The schema contains no literal corner field name. High-level corner/card availability therefore does not prove exact frozen V2 field semantics or per-fixture completeness.
- Free REST scope remains current + previous season only, not the full historical fitting window. No historical per-match first-observed or correction timestamps are published. Local receipt UTC + immutable bytes + SHA could prove project-side source-before-quote, but that capture is not authorized or implemented.
- Decision remains `HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED`; no PitchAPI account/key/request/download, source archive, feature calculation, inference or model evaluation was performed.
- Older PitchAPI audit PR #857 remains open and is not an independent authorization; #963 is closed unmerged. Use #973 as the current audited branch and do not merge duplicate audit branches independently.


### 2026-12-08 — prospective market-only evaluator exact-head refresh

- [PR #1129](https://github.com/MaksimBlud/football-ai/pull/1129) is still Draft/HUMAN-MERGE and remains stacked on [#1128](https://github.com/MaksimBlud/football-ai/pull/1128), exact base HEAD `e78fc31c31b9796ad23dcaa4c89da16f652be625`. Current #1129 HEAD: `c8351c156f8685fb4970b5365c5da4fb37fbed70`; exact-head CI **3/3 SUCCESS** (offline regression, prospective market-only restack validation, validate).
- The evaluator workflow has only `workflow_dispatch` and `workflow_run`; no cron/schedule. It is main-only, exact-upstream-path checked, has `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, and has no paid odds provider. Live step and artifact publication remain gated.
- Direct `read_completed_fixture_gate` now independently checks default-deny, canonical repository/main, provider inference rights and private artifact storage before the metadata-only Supabase query. The runner requires lazy outcome loading and source-archive SHA preflight before evaluation.
- The market-only path compares de-vigged market (`active_lambda=0`) with the unchanged V2 research shadow (`shadow_lambda=1`); it does not load or revive the legacy XGBoost model, never emits a promotion signal, and does not change the frozen 30-primary-completed-event gate. The target-outcome gate remains closed; no protected outcomes were read in this review.


## 2026-12-08 14:47 UTC — Football Charts free-tier audit and fresh main/runtime recheck

### New free-source candidate: Football Charts — rejected for original V2 ingestion

Official pages re-read on 2026-12-08:

- API/developer plans: https://www.football-charts.com/developers
- Match-statistics coverage: https://www.football-charts.com/match-statistics
- Pricing and feature limits: https://www.football-charts.com/football-api-pricing
- Terms of Sale: https://www.football-charts.com/terms

Findings:

- The free key is 200 requests/day and covers only the current and previous season. It returns results, fixtures, tables, goal timing and probabilities, but not the per-match `stats` object.
- The provider explicitly says per-match statistics are paid-plan-only. The 17 documented per-team fields include corners, yellow cards and red cards; missing fields are null, and red-card coverage is particularly sparse.
- The Personal plan (€19/month) adds historical seasons and per-match statistics for personal/research use. The Commercial plan (€39/month) is required for any app, site, bot or channel used by other people, even if it is free.
- Free and Personal use is restricted to personal projects/private research; the terms prohibit redistribution of raw API responses or substantial extracts. The provider says data is compiled from public match reports and data providers, but the reviewed public terms do not identify upstream providers or field-level licences.
- No per-match first-observed timestamp or immutable correction history is documented. A daily table `updated_at` is not a field-level source-before-quote attestation.
- The separately advertised CC BY 4.0 open dataset is a fixed results/goal-minutes snapshot (2023–2026); it does not provide the detailed per-match corners/cards required by the frozen 19-feature V2 vector and does not replace the live 2026/27 source archive.

Decision: `REJECT_FREE_TIER_FOR_FROZEN_V2_FEATURE_INGESTION`. It cannot supply the full original feature inputs on the free tier, and its free-use scope is not suitable for a public prediction site. Paid plans are not authorized. No account, key, API request, download, source archive, feature calculation, inference or integration was performed.

### Fresh main and live workflow audit

- Current main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; branch protection remains disabled.
- Main's latest original-V2 continuity section is dated 2026-10-18; this PR branch contains the updated 2026-12-08 continuity record.
- All four relevant V2 workflows are still reported `active` by GitHub:
  - Original Forward-Only, workflow ID `384396543`;
  - Free Real-Quote Diagnostic, `383357181`;
  - Current-Form Forward-Only, `388278241`;
  - Current-Form Source Capture, `388278243`.
- The newest scheduled runs found in the latest 100 main schedule runs are still from 2026-12-07:
  - source capture [#47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205), 17:36:43 UTC, SUCCESS;
  - free diagnostic [#47898342596](https://github.com/MaksimBlud/football-ai/actions/runs/47898342596), 19:05:52 UTC, SUCCESS;
  - original forward [#47925949196](https://github.com/MaksimBlud/football-ai/actions/runs/47925949196), 21:42:41 UTC, SUCCESS;
  - current-form forward [#47928197479](https://github.com/MaksimBlud/football-ai/actions/runs/47928197479), 21:54:47 UTC, SUCCESS.
- No later V2 scheduled run appeared in that latest-100 schedule-run page through 2026-12-08 11:30:52 UTC. This is a missing-run observation, not evidence that the workflows are disabled; all four workflow resources still report `active`.
- Step-level inspection of #47925949196 confirms tests, real historical source ZIP attestation, forward capture and artifact upload all completed SUCCESS. #47928197479 likewise completed tests, current-form forward capture and artifact upload SUCCESS. Their artifacts are old runs, not new 2026-12-08 predictions; the prior JSON audit remains `forecasts_created=0` / empty rows, with no eligible new V2 shadow forecast.
- Root PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, mergeable and unmerged at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. The GitHub workflow-run API enumerates eight completed exact-head PR workflow runs, all SUCCESS. In the recovery job, offline regressions and the production-pickle hash guard passed; candidate rebuild, candidate attestation and candidate artifact upload were SKIPPED by the default-deny flag. Main therefore still contains the pre-merge live workflow configuration; do not treat the PR CI as deployed protection.

No workflow was dispatched or rerun. No paid request, Supabase write/DDL, production model change, protected-outcome read, schedule change or merge occurred.


### New technical candidate — API-Football / API-Sports free tier (2026-12-08)

Official pages re-read:

- Pricing: https://www.api-football.com/pricing/
- Terms: https://www.api-football.com/terms
- Coverage (page states last update 2026-12-08): https://www.api-football.com/coverage
- V3 documentation: https://www.api-football.com/documentation-v3
- Rate-limit guidance (2026-06-12): https://www.api-football.com/news/post/how-ratelimit-works

Technical fit is promising but not yet sufficient for admission:

- Published Free plan: 100 requests/day, 10 requests/minute; the pricing page lists the Statistics endpoint and all other endpoint categories, while stating that free plans are limited by available seasons.
- The fixtures endpoint supports up to 20 fixture IDs in one `ids` request and documents a combined response including fixture events, lineups, statistics and players. This may reduce the number of source requests for a whole matchday.
- Fixture statistics explicitly list `Corner Kicks`, `Yellow Cards` and `Red Cards`; fixture records provide the score fields needed for the original V2 goal/points inputs.
- The API exposes a per-competition `statistics_fixtures` coverage flag, but its own documentation warns that coverage varies by season and fixture and that `true` does not guarantee 100% availability. The public coverage page lists the five top leagues and is dated 2026-12-08, but the reviewed page does not provide a reliable machine-readable per-fixture completeness guarantee. Exact free-plan 2026/27 entitlement remains unverified.
- Documentation gives approximate update frequencies (fixture data every 15 seconds, fixture statistics every minute), but the terms say availability and update timing are not guaranteed; some competitions may report a final status with delayed update.
- The terms say data are obtained from partners, disclaim a licence to use/publish the supplied data on user applications, websites or products, and put responsibility for obtaining permissions on the user. They also warn that some sports data are subject to third-party league/federation/event-organizer rights and that the provider grants no commercial rights in those competitions. The terms do not identify upstream partners or field-level licences and were last updated 2025-05-21.

Decision: `HOLD_PROVIDER_RIGHTS_AND_FEATURE_PARITY`. It is a technically stronger current-form candidate than results-only feeds, and a project-side source-before-quote design could archive exact response bytes with UTC receipt time and SHA before any quote. However, that would prove only when this project possessed the response; it would not supply missing upstream rights or prove provider first-publication time. Before any use, obtain written confirmation for private model research, derived model inference/publication and retention; verify the free 2026/27 season/fixture coverage and exact statistical semantics against the frozen Football-Data feature builder; then build offline source/quote/SHA tests. Do not call the API or create an account/key until those rights questions are resolved.

No API account/key, request, response download, odds endpoint, paid request, source archive, feature calculation, inference, training, Supabase access/write/DDL or integration was performed.


### Code-level duplicate audit of PR #1130 — 2026-12-08

Compared exact commits:

- Root PR #1119: `2ad94f559a4e43a65379d9857d7c625e6908bf6f`.
- Competing root PR #1130: `b0d7c156b31ec5c4335e5143521a9961ab297d1e`.
- GitHub compare: `diverged`, #1130 is 16 commits ahead and 8 behind #1119; six files differ.

The six changed files in #1130 are the same four V2 live workflows, `tests/test_serie_a_v2_manual_quote_trigger_contract.py`, and one new `.github/workflows/market-anchor-v2-original-forward-access-hold-validation.yml`.

A code-level check against #1119's exact branch shows the substantive additions are redundant:

- #1119 already has `tests/test_serie_a_v2_workflow_external_access_hold.py` with explicit tests that all live V2 workflows default to `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, every live step and artifact upload is gated, original daily cron strings are preserved, immutable action SHAs are pinned, checkout credentials are not persisted, token permissions are read-only, and production `.pkl` changes are rejected.
- #1119's `serie-a-frozen-v2-shadow-tests.yml` already runs `tests/test_serie_a_v2_manual_quote_trigger_contract.py` on both the exact root branch push and pull-request path, with the same offline dependencies and production-pickle diff guard.
- #1130 adds three manual-quote tests for default-deny, preserved schedules and action pins, but these are covered by the broader root-hold test suite above.
- #1130's new validation workflow repeats the exact-head offline validation already provided by #1119's branch-only frozen-shadow workflow.

Decision: keep #1119 as the single root PR; do not merge #1130 independently or create a duplicate restack. No unique production/runtime capability from #1130 is required for the root hold. If a future review finds a genuinely new assertion in #1130, it should be cherry-picked as a small child PR on #1119 only after checking for duplicate coverage.

The root PR's exact-head recovery job confirms offline V2 regressions and the production-pickle hash guard SUCCESS; candidate rebuild, candidate attestation and candidate artifact upload are SKIPPED by the default-deny flag. Its exact-head shadow-test job confirms the synthetic original-V2 regression suite and no-production-pickle-change guard SUCCESS. Root PR remains open and HUMAN-MERGE only.


## 2026-12-08 15:52 UTC — fresh-main, live-run and read-only Supabase recheck

### GitHub state

- Fresh `main` is still `84c9f61e0750e73d052a600b201c04a912edb5ae` (2026-12-06 11:05:01 UTC). The branch reports `protected=false`; required branch protection is disabled. No main update was made.
- The current-main `PROJECT_CONTINUITY.md` blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and still begins with the 2026-10-18 state. This documentation branch is the current refresh path.
- Root default-deny PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. GitHub lists **8/8 exact-head PR workflow runs SUCCESS**. The recovery job passed offline regressions and the production-pickle hash guard; candidate rebuild, candidate attestation and candidate artifact upload were skipped by the default-deny flag. This is branch CI evidence, not deployed protection: main remains unchanged until HUMAN-MERGE.
- Exact-head follow-up validations remain successful: #1136 (1/1), #1138 (2/2), #1129 (1/1), and #1139 (7/7). All remain unmerged; dependent branches must retain their parent order.

### Actual original and current-form V2 runs

- Original Forward-Only run [#47925949196](https://github.com/MaksimBlud/football-ai/actions/runs/47925949196), 2026-12-07 21:42 UTC: **71 tests passed**. Real historical source attestation succeeded (10 CSV files / 3,800 historical matches; source archive SHA verified). The actual quote reader then reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. Artifact ID `16106969395`, ZIP digest `1cd3100ce7ddeb49bba55eed3fc51b81326222c275e34f204fc60f3f76e1e7f1`.
- Current-Form Source Capture run [#47880850205](https://github.com/MaksimBlud/football-ai/actions/runs/47880850205), 2026-12-07 17:36 UTC: SUCCESS. Its own report records **130** completed prior-day Serie A source rows, 10 frozen historical CSVs plus the current-season CSV (11 source files), the feature-input gate passed, and no paid calls, Supabase writes or target-outcome scoring. This is only the lagged-feature-input gate, not the evaluation gate.
- Current-Form Forward-Only run [#47928197479](https://github.com/MaksimBlud/football-ai/actions/runs/47928197479), 2026-12-07 21:54 UTC: **53 tests passed**. It verified the parent source archive `16088171169`, SHA256 `5a866a7525251edd723fc0ff0f4f4af4a78351c57e07ccf8d14680ef25ac167b`, 11 source files and 130 current-season history rows. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, no paid calls and no writes. Artifact ID `16108039363`, ZIP digest `e6406c691fd591e20b9495b6ea9b35b4be23e68fc1e491a2dfe2cb287b3ba8fd`.
- These are real successful infrastructure runs, but they created **zero new prospective V2 forecasts**. They do not establish predictive quality.

### Read-only Supabase metadata (2026-12-08)

Only metadata/identity fields and pre-match quote chronology were queried; no score, result, settlement or prediction-correctness columns were selected.

- `league_finished_results`, Serie A season `2026-2027`: 143 rows / 143 distinct fixture identities; 132 rows lack `source`, 132 lack `source_competition`, and all 143 lack `source_updated_at_utc`. Last match date is 2026-12-07; latest persistence is 2026-12-08 01:49:17 UTC. These identity rows are not prospective forecasts and do not open the target-outcome gate.
- `odds_snapshots`, SERIE_A: 625 snapshots across 63 events; 620 satisfy the strict chronology `snapshot_time_utc < created_at < commence_time_utc`; **zero future events** have a strict pre-kickoff quote. Latest strict snapshot is 2026-10-13 14:48:53 UTC.
- No Supabase write or DDL was performed.

### Frozen model and gates

- Candidate SHA256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30.
- `active_lambda=0` remains exact de-vigged market fallback; `shadow_residual_lambda=1` remains research-only.
- Historical stability gate remains FAILED. The target-outcome evaluation gate remains **0/30 eligible completed prospective forecasts**. The 130-row feature-input gate and 143 Supabase identities do not count toward those 30 forecasts.
- No Brier/LogLoss comparison on an admissible independent prospective sample exists; no superiority claim is supported.

### Supabase security advisory

The current schema inspection again reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This is a critical exposure warning for anon/authenticated roles. No DDL was applied, in accordance with the explicit no-Supabase-DDL constraint; remediation requires owner-approved policies, not merely enabling RLS and potentially breaking application access.

### Binding interpretation

The only demonstrated new fact is that the historical source-attestation and current-form source/forward infrastructure can complete its checks while correctly producing no forecasts when there are no eligible saved future quotes. The provider-rights HOLD and default-deny root remain necessary. Do not enable the Football-Data capture path, use paid odds calls, relax chronology, read target outcomes, or change the frozen candidate while these gates remain closed.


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
- Provider data is community-entered with no editorial review or accuracy/completeness warranty; league/season coverage is selective. Those limitations prevent source-before-quote reconstruction from the current API alone.

Decision: `REJECT_FOR_FROZEN_V2_FEATURE_INGESTION`; keep no integration, no inference, and no use as a substitute for missing corners/cards. The ODbL licence is a useful rights improvement over Football-Data's unresolved AI/source-capture scope, but it does not cure the feature-coverage or immutable-provenance gaps.

The 19-feature order, candidate SHA-256, 20×2 weights, scaler/imputer, training fingerprint, `active_lambda=0`, `shadow_lambda=1`, source-before-quote contract and prospective evaluation gate remain unchanged.


## 2026-12-08 18:11 UTC — scheduled free diagnostic and source/quote recheck

### Fresh main and exact live workflow evidence

Fresh default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main branch API currently reports `protected=false`. No merge, branch mutation, or schedule change was performed.

A new scheduled free diagnostic on that exact main completed:

- [Serie A V2 Free Real-Quote Diagnostic #48126956039](https://github.com/MaksimBlud/football-ai/actions/runs/48126956039), 2026-12-08 18:10:11–18:11:05 UTC, SUCCESS.
- Exact job log confirms the command ran against the original frozen 19-feature diagnostic, with 3,800 historical Football-Data rows.
- `quoted_fixtures=0`, `diagnostic_scored=0`, `feature_rows_with_all_19_observed=0`, `feature_rows_with_missing_values=0`, `feature_rows_all_median_imputed=0`.
- `eligible_for_frozen_prospective_cohort=false`, `eligible_for_product_publication=false`, `no_bet=true`.
- `public_http_requests=10`, `paid_provider_requests=0`, `supabase_writes=0`, `quotes_with_source_observed_after_quote=0`.
- Runtime mode: `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`. With zero quoted fixtures there was no feature row to calculate or score; this is not a forecast or quality result.
- Uploaded artifact ID `16197017789`, 425,068 bytes, ZIP SHA-256 `dd876a16a911d0129e81dc927b4d3be907d27478b27ccb48676c77a464f4cf71`. It was not downloaded or opened.

The job log also shows masked `SUPABASE_URL` and `SUPABASE_KEY` in the diagnostic job environment at artifact-upload time. This is further direct evidence that the current-main workflow still has job-scope credentials; root PR #1119 removes them from job scope and gates only the protected steps. Do not treat successful workflow completion as evidence that the unmerged root hold is active.

The same day's current-form chain was checked from exact job logs:

- [Current-Form Source Capture #48115920737](https://github.com/MaksimBlud/football-ai/actions/runs/48115920737), completed 17:15:42 UTC: 140 completed primary fixture identities passed the feature-input gate; 10 historical-season CSVs plus one current-season CSV (11 files); candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; paid provider calls 0; Supabase writes 0; target outcomes not scored. Artifact ID `16193766261`, ZIP SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef85080bf369`.
- [Current-Form Forward-Only #48116125010](https://github.com/MaksimBlud/football-ai/actions/runs/48116125010), completed 17:16:25 UTC: verified the exact parent run/path/SHA and source archive; source age at verification 41 seconds; 11 files and 140 current-season history rows. It reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and no writes or paid calls. Artifact ID `16193056324`, ZIP SHA-256 `42a5ebb9ccc60043a64969ce5506f23dfc74a718ee6007fc4407164dd2887231`.

These runs prove only that source/forward infrastructure can verify an archive and fail closed when no saved eligible pre-kickoff quote exists. They do not prove source rights, a forecast, or predictive quality.

### Provider-rights gate remains closed

The exact Football-Data rights manifest on the #1128 source-rights branch has Git blob SHA `72d2e4860791d20ded40ed93d7534089ffe297e3` and records:

- `research_source_capture_permitted=false`;
- `research_inference_permitted=false`;
- `ai_model_training_permitted=false`;
- `provider_issued_ai_inference_license=false`;
- `provider_issued_source_capture_license=false`;
- `authorization=null`.

The two-automated-download-sessions-per-week ceiling is explicitly not authorization. The 17:15 source capture and 18:10 public-source diagnostic on main therefore remain rights-control incidents because the protective PR is not merged. Do not repeat automated Football-Data capture or use these archives for inference until provider-issued written scope is recorded and independently reviewed. The current rights branch is evidence for a deny decision, not a permission grant.

### Read-only Supabase pre-match metadata

Only fixture identity/provenance metadata and quote chronology were selected. No goals, result, settlement, or prediction-correctness fields were queried.

- `league_finished_results`, Serie A / `2026-2027`: 143 raw rows, 143 unique date/home/away identities; 132 missing source, 132 missing source competition, 143 missing source-updated timestamp; latest fixture date 2026-12-07; latest persistence 2026-12-08 01:49:17.161745 UTC.
- `odds_snapshots`, SERIE_A: 625 snapshots across 63 events; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; latest strict pre-match snapshot 2026-10-13 14:48:53.042620 UTC; 0 future snapshot rows and 0 future events.
- `league_multi_market_snapshots` and `league_h2h_bookmaker_snapshots` remain empty in the inspected schema.

No Supabase write or DDL was performed.

### Exact-head PR state

- Root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; 8/8 exact-head PR workflow runs SUCCESS; open and not merged. This remains the single root default-deny PR.
- [#1136](https://github.com/MaksimBlud/football-ai/pull/1136): exact HEAD `e471cabd77a9ed80220ae387d6c190d0f3d849f7`; exact-path guard for Original Forward; child of #1119.
- [#1138](https://github.com/MaksimBlud/football-ai/pull/1138): exact HEAD `7dd7b8c0432a182c32162ce9ee1210b5a946cb70`; exact-path guard for Current-Form Forward; child of #1136.
- [#1128](https://github.com/MaksimBlud/football-ai/pull/1128) and [#1129](https://github.com/MaksimBlud/football-ai/pull/1129) remain stacked on the current-form source/rights chain; #1129's exact-head prospective validation is successful but live access remains denied.
- [#1130](https://github.com/MaksimBlud/football-ai/pull/1130) is a redundant competing root; the prior code-level audit remains binding: do not merge it separately from #1119.
- This addendum is documentation-only; no candidate, feature, weight, scaler/imputer, lambda, production artifact, workflow schedule, or Supabase object was changed.

### Binding conclusion

The new diagnostic still has zero eligible quotes and zero scored forecasts. The feature-input count of 140 is not the 30-primary-completed-prospective-forecast evaluation gate. Prospective outcome gate remains 0/30. Independent Brier/LogLoss remains unavailable; no claim of V2 superiority over market is supported. Preserve `active_lambda=0` as the market and `shadow_lambda=1` as research only.

## 2026-12-08 — external free-dataset candidate screen: open-matchday rejected for frozen V2

A read-only review of the public [oladeeayo/open-matchday](https://github.com/oladeeayo/open-matchday) repository was performed as a potential free current-season source. No integration, API call, clone, or project change was made.

### Non-outcome metadata and rights findings

- Its README describes daily 2026/27 CSVs for 75 competitions, including Serie A, and states informational/non-commercial use only.
- Its Serie A index lists the contributing sources as fixturedownload, ESPN and football-data.co.uk.
- Its disclaimer says upstream provider terms continue to apply and the compilation does not override them. It describes football-data.co.uk and ESPN use as personal/non-commercial and requires attribution.
- The README's source field is a single winning-row provider label; the documented schema does not expose a per-feature source attribution or provider-observed timestamp. The build summary supplies a repository generation time, not a source observation time for each match/statistic.
- Therefore the repository does not establish immutable source-before-quote provenance for each of the 19 V2 feature inputs, and it does not supply provider-issued AI inference permission. The football-data upstream rights HOLD remains unresolved.

Decision: `REJECT_FOR_FROZEN_V2_CAPTURE_AND_INFERENCE`. Do not substitute this compilation for the frozen Football-Data source or use it to calculate V2 features. Its non-commercial compilation terms do not cure upstream rights, feature-level provenance, or point-in-time archive gaps.

References:
- https://github.com/oladeeayo/open-matchday
- https://github.com/oladeeayo/open-matchday/blob/master/README.md
- https://github.com/oladeeayo/open-matchday/blob/master/DISCLAIMER.md
- https://github.com/oladeeayo/open-matchday/blob/master/LEAGUE_INDEX.md
- https://github.com/oladeeayo/open-matchday/blob/master/DATA_DICTIONARY.md
- https://github.com/oladeeayo/open-matchday/blob/master/build_summary.json

### Outcome-isolation procedural incident

During this candidate screen, a single public 2026/27 Serie A results CSV was inadvertently fetched before the outcome gate. The file visibly contained completed-match score/result columns. Inspection stopped immediately upon recognizing that it was outcome-bearing. No score/result values were used in analysis, code, feature calculation, inference, tuning, selection, scoring, or documentation; no metric was calculated from it. The file must remain excluded and must not be revisited before the preregistered gate. This is recorded as a procedural access violation, not as evidence or a research result.

The prospective outcome gate remains 0/30. No protected outcome was joined to a V2 forecast, and no Brier/LogLoss evaluation was performed. No Supabase write/DDL, provider call, project source archive, production artifact, model or weight change occurred.

## 2026-12-08 20:30 UTC — fresh scheduled Original / Current-Form Forward runtime audit

### Fresh main and PR state

- Default branch remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, not merged, non-Draft, mergeable; exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; exact-head CI remains 8/8 SUCCESS.
- Child [#1136](https://github.com/MaksimBlud/football-ai/pull/1136) exact HEAD `e471cabd77a9ed80220ae387d6c190d0f3d849f7`: push and PR path-guard workflows SUCCESS.
- Child [#1138](https://github.com/MaksimBlud/football-ai/pull/1138) exact HEAD `7dd7b8c0432a182c32162ce9ee1210b5a946cb70`: current-form and inherited original-forward path-guard workflows SUCCESS.
- No merge, main update, schedule edit, or other-agent change was performed.

### New exact main scheduled runs — job logs and artifacts inspected

**Original V2 Forward-Only Preview**

- [Run #48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238), completed 2026-12-08 20:15 UTC, SUCCESS.
- Exact job: `original-v2-forward-preview`; all source attestation, forward preview, and artifact steps completed.
- The source attestation verified the earlier free diagnostic source artifact `16197017789`, parent run `48126956039`, ten frozen pre-prospective CSVs and 3,800 historical rows; archive SHA was verified.
- Forward counters: `future_quotes_checked=0`, `quotes_seen=0`, `v2_diagnostic_previews_captured=0`, `blocked_no_prior_source=0`; `eligible_for_frozen_prospective_cohort=false`.
- `paid_provider_calls=0`, `supabase_writes=0`, `no_bet=true`.
- Output artifact `16210657344`, 1,458 bytes, ZIP SHA-256 `0c27d25d4effb6da9408575bbb811ef00d11f37d6e8158f28be2675fae306366`. It was not downloaded or opened.

**Current-Form Forward-Only Preview**

- [Run #48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679), completed 2026-12-08 20:28 UTC, SUCCESS.
- Exact job: `current-form-forward-preview`; all offline tests, source verification, forward command and artifact steps completed.
- It verified source artifact `16193766261`, parent run `48115920737`, exact workflow path `.github/workflows/serie-a-v2-current-form-source-capture.yml`, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, and source ZIP SHA `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef850bf369`.
- Verified archive contained 10 old-season CSVs / 3,800 historical rows plus the gated current-season CSV / 140 completed prior-day rows; 11 files total. Source parent completed at 17:15:42 UTC; forward verification occurred at 20:28:53 UTC (11,595 seconds after source observation).
- Crucially, `quotes_seen=0` and `v2_current_form_shadow_captured=0`. All listed per-quote block counters were zero because there were no quote rows to classify; this does not mean any quote passed.
- `target_outcome_evaluation_gate_open=false`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`, `no_bet=true`.
- Output artifact `16212890348`, 444,226 bytes, ZIP SHA-256 `f68a3c8894d95eab7092f6693ad3ba82997591f9fad0e2ae192005817fc6acfd`. It was not downloaded or opened.

These two SUCCESS runs prove only that the existing source-verification and no-quote fail-closed paths executed. They produced **zero new V2 previews and zero eligible prospective forecasts**; they are not model-quality evidence.

### Current source-rights and public-artifact blocker

The main repository is public. The current main source workflow still uploads its raw source archive, and the current main workflow files still contain job-wide Supabase credentials and live steps without the proposed default-deny gate (main workflow blob SHAs are recorded in the #1119 review above). The current Football-Data rights manifest exists only on the unmerged #1128 chain and explicitly denies automated source capture and inference. Therefore the successful 17:15 capture remains a rights-control incident, not authorization. Do not repeat capture or use that archive for feature calculation/inference until the default-deny root is on main, private storage is established, and provider-issued rights are documented.

### Read-only Supabase pre-match metadata refresh

Only fixture identity/source metadata and quote timestamps were selected; no score, result, settlement, or prediction-correctness field was read.

- Serie A `2026-2027` in `league_finished_results`: 143 rows / 143 unique date-home-away identities; 132 missing `source`, 132 missing `source_competition`, 143 missing `source_updated_at_utc`; fixture dates 2026-08-22 through 2026-12-07.
- `odds_snapshots`, `SERIE_A`: 625 rows / 63 event IDs; 620 satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 0 future strict pre-match snapshots; latest snapshot 2026-10-13 14:48:53 UTC.
- No Supabase write or DDL was performed.

### Binding model conclusion

Frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features and 20×2 weights remain unchanged; `active_lambda=0`, `shadow_lambda=1`. The 140-event feature-input count is not the prospective evaluation gate. Prospective outcome gate remains 0/30, historical stability remains FAILED, and independent Brier/LogLoss remain unavailable. No claim of V2 superiority over market is supported.


## 2026-12-08 21:53 UTC — exact-main, root-hold, live-forward and pre-match metadata checkpoint

### Main and branch safety

- Fresh `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; latest commit message is `revert accidental V2 test-file addition from research automation`.
- Branch metadata reports `protected=false`, with required status-check enforcement off. Repository rulesets API returned an empty list. No protection setting was changed.
- Reverted parent commit `1f55c0a9e7f33570c06ee8358db9796d5acb2a52` had added an 862-line test module whose autouse fixture monkeypatched `runner._require_live_evaluation_access` to a no-op. Current main commit `84c9f61...` removes that test file. This is a reverted test-only main-branch incident; no production model file was changed by the revert. Do not reintroduce the bypass fixture.
- [Safe Engineering Agent Auto-Merge run #48159741116](https://github.com/MaksimBlud/football-ai/actions/runs/48159741116) completed SUCCESS but its job log explicitly reports `SAFE_AUTO_MERGE_HEALTHY_NOOP: no eligible bot PR with verified six-check CI`. No PR was merged by this run.

### Root default-deny PR

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, mergeable, and unmerged.
- Exact HEAD: `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; exact-head commit API currently reports **9/9 successful check-runs** (including two `shadow-tests` entries), all bound to that SHA.
- Its eight-file diff sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, gates six original-V2 source/forward/recovery workflow paths and artifact uploads, removes job-wide Supabase credentials, pins the existing actions, and preserves existing cron expressions.
- HUMAN-MERGE remains mandatory. Do not merge this PR or alter main from automation.

### Latest real main forward runs

**Original V2 Forward-Only Preview**
- [Run #48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238) completed SUCCESS on main SHA `84c9f61...`.
- Real source attestation verified artifact `16197017789`, parent run `48126956039`, ten frozen pre-prospective CSVs / 3,800 historical rows, and the archive SHA.
- Forward result: `future_quotes_checked=0`, `quotes_seen=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`; paid calls 0, Supabase writes 0, no-bet true.
- Output artifact `16210657344`, SHA-256 `0c27d25d4effb6da9408575bbb811ef00d11f37d6e8158f28be2675fae306366`, 1,458 bytes; not downloaded or opened.

**Current-Form Forward-Only Preview**
- [Run #48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679) completed SUCCESS on the same main SHA.
- It verified source artifact `16193766261`, parent run `48115920737`, exact workflow path `.github/workflows/serie-a-v2-current-form-source-capture.yml`, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, and source archive SHA `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef850bf369`.
- The source manifest reported 10 old-season CSVs / 3,800 historical rows plus the separately gated current-season history / 140 completed prior fixtures; 11 files total. Parent run completed before forward verification; source age at verification was 11,595 seconds.
- Forward result: `quotes_seen=0`, `v2_current_form_shadow_captured=0`; `target_outcomes_read=false`, `target_outcomes_scored=false`, `target_outcome_evaluation_gate_open=false`; paid calls 0, production/Supabase writes 0, no-bet true. Zero per-quote block counters mean no quote rows existed to classify, not that any quote passed.
- Output artifact `16212890348`, 444,226 bytes, SHA-256 `f68a3c8894d95eab7092f6693ad3ba82997591f9fad0e2ae192005817fc6acfd`; not downloaded or opened.

Both current main forward job logs show `SUPABASE_URL` and `SUPABASE_KEY` in the job environment and show the live attestation/forward steps actually ran. The output counters are read-only and zero-write, but the live credential scope and public artifact publication remain unsafe while the repository is public and provider-rights HOLD is unresolved. The root #1119 default-deny diff addresses this; it is not yet on main.

### Fresh Supabase SELECT-only pre-match metadata

- `public.odds_snapshots`, `SERIE_A`: 625 rows, 63 event IDs, 620 strict pre-match rows, 63 events with at least one strict pre-match row, **0 future strict pre-match rows**; latest strict pre-match snapshot `2026-10-13 14:48:53.04262+00`.
- Strict predicate: `snapshot_time_utc < created_at < commence_time_utc`. No odds values or outcomes were selected.
- `public.league_finished_results`, `SERIE_A`, season `2026-2027`: 143 fixture identity rows / 143 distinct date-home-away identities; 132 missing `source`, 132 missing `source_competition`, and all 143 missing `source_updated_at_utc`; fixture dates 2026-08-22 through 2026-12-07; latest persistence timestamp 2026-12-08 01:49:17 UTC. The query selected identity/provenance metadata only, not score/result columns.
- No Supabase write or DDL was performed.

### Frozen candidate verification

- Main candidate file blob SHA: `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Embedded frozen artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exact original feature order is 19 features; weight matrix is 20×2 including intercept; training rows 3,799 through 2026-06-30.
- Candidate retains `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, `automatic_promotion=false`, `opened_2026_27_outcomes_used=false`.
- Current-form policy blob SHA `394a426c7ced81e27e12de61087a349bb972b612` remains preregistered. Its feature-input gate is separate from target-outcome evaluation: it requires 30 completed primary fixture identities using only date/home/away fields; the target-outcome gate still requires 30 eligible prospective forecasts completed before any target outcome read.
- Prospective target-outcome gate remains **0/30**. No Brier/LogLoss comparison or market-superiority claim is available.

### Binding conclusion

The source archive SHA and parent-run chronology are now proven by actual forward runtime, but both latest forward jobs found zero saved quotes and generated zero forecasts. Main still executes live workflows with job-wide credentials until #1119 is manually merged; provider-issued automated capture/inference permission is not established. Keep all source capture/inference blocked pending rights and private-storage clearance. No weights, feature order, scaler/imputer, candidate, production `.pkl`, Supabase data/schema, schedules, main, or other agents were changed in this checkpoint.


## 2026-12-09 00:55 UTC — Original V2: fresh source/forward audit and 11footy candidate HOLD

### Fresh main and PR state

- Repository default branch remains public; current main SHA is `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` is still the older 2026-10-18 checkpoint (blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`). This documentation branch is the current continuity update; no main write occurred.
- Root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, Ready for review, exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, **8/8 exact-head PR workflow runs SUCCESS**. HUMAN-MERGE only.
- Child [PR #1120](https://github.com/MaksimBlud/football-ai/pull/1120) is exact HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`, based directly on #1119, **2/2 exact-head push+PR validation SUCCESS**. It checks separate provider source-capture rights, frozen-inference rights, and private artifact storage before live access and again before upload. The current provider manifest deliberately denies capture/inference; the public repository also fails private storage. Do not merge before #1119.
- [PR #1136](https://github.com/MaksimBlud/football-ai/pull/1136) exact HEAD `e471cabd77a9ed80220ae387d6c190d0f3d849f7`, 1/1 exact-head path-guard validation SUCCESS; [PR #1138](https://github.com/MaksimBlud/football-ai/pull/1138) exact HEAD `7dd7b8c0432a182c32162ce9ee1210b5a946cb70`, 2/2 exact-head path-guard validations SUCCESS. Both are stacked behind #1119 in dependency order.
- [PR #1121](https://github.com/MaksimBlud/football-ai/pull/1121) was read at HEAD `1b9e9157b28a2be892b85451c71509c3cccf0dc0`, with 7/7 exact-head checks SUCCESS before this checkpoint. This new documentation commit requires its own new exact-head CI; previous 7/7 does not transfer to the new SHA.
- [PR #1130](https://github.com/MaksimBlud/football-ai/pull/1130) explicitly documents that it overlaps #1119 and is supplemental validation only; do not merge it as a second root.

### Fresh real Original V2 forward runtime

[Original Forward-Only run #48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238), main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, completed successfully on 2026-12-08. Its actual job log reports:
- Source attestation: source artifact `16197017789`, parent run `48126956039`, 3,800 historical rows, 10 original pre-prospective files, source ZIP SHA verified.
- Forward capture: `future_quotes_checked=0`, `quotes_seen=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `eligible_for_frozen_prospective_cohort=false`.
- Paid provider calls 0; Supabase writes 0.
- Output artifact `16210657344`, ZIP SHA-256 `0c27d25d4effb6da9408575bbb811ef00d11f37d6e8158f28be2675fae306366`.

[Current-Form Forward-Only run #48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679), main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, completed successfully at 2026-12-08 20:28 UTC. Its actual job log independently confirms:
- Parent source run `48115920737`, exact path `.github/workflows/serie-a-v2-current-form-source-capture.yml`, completed at 17:15:42 UTC; source archive created at 17:15:39 UTC.
- Source artifact `16193766261`, SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef850bf369`.
- 10 historical CSVs / 3,800 historical rows plus 140 current-season input rows; total 3,940; 11 source files. Source age at forward verification: 11,595 seconds.
- `quotes_seen=0`, `v2_current_form_shadow_captured=0`; target-outcome gate closed; target outcomes read/scored false; paid calls 0; Supabase writes 0.
- Output artifact `16212890348`, ZIP SHA-256 `f68a3c8894d95eab7092f6693ad3ba82997591f9fad0e2ae192005817fc6acfd`.

The chronology of the existing source artifact and forward job is verified, but no quote exists, so this is not a forecast or a source-before-quote model observation. The source artifact `16193766261` was produced by the still-unheld main workflow while provider automated-capture/inference rights were not granted. The public forward workflow re-uploaded its source bytes in artifact `16212890348`. Neither archive was opened or used here. Both remain excluded from V2 inference pending provider rights and private storage. The new run is evidence of the current main exposure, not permission to repeat it. Do not rerun or dispatch source capture.

### New free-source candidate: 11footy dataset — HOLD, not integrated

Official repository: https://github.com/fm-devlab/11footy-dataset

Read-only review of the public repository's README, LICENSE, Vesta format document, release metadata and commit list only; no dataset asset was downloaded or opened.

- Dataset repo main commit: `37db9c77c4509b9dcf4915b60b058cdeb1a6a772`, dated 2026-11-10; GitHub search returned no later repository commit.
- Latest release: [11footy-2026-11-10](https://github.com/fm-devlab/11footy-dataset/releases/tag/11footy-2026-11-10), published 2026-11-11 00:13:37 UTC. No later release was found in the GitHub Releases API.
- README blob: `25bd2f50a0ebe9ad370c299ce90634e613f0e1f0`; LICENSE blob: `aa6e256e9aa538925ad2dc33709370f3d7fd2ae5`; Vesta format blob: `9e91c517774f8e9ceb45ea803bd50e8e057db31a`.
- Dataset licence is CC BY-NC 4.0, attribution to 11footy required, non-commercial use only. It is not cleared for a commercial/public paid prediction product.
- Schema-level mapping looks promising for the unchanged V2 inputs: `matches` has regular-time goals/status; `match_team_statistics` has corners, yellow/red cards and other team stats; points can be derived from match results. This is only a schema-level possibility, not observed 19-feature coverage or exact feature-builder parity.
- The Vesta format explicitly states **“No provider names. No column says where a row came from.”** The dataset's `format_version.built_at` is a release-level build time, not per-match first-observed/correction time. README says the release includes `SHA256SUMS` and a signed `SHA256SUMS.sig`; this could attest downloaded release bytes, but does not establish upstream provider provenance or when an individual statistic first became available.
- README says rebuilt after each round, but GitHub currently exposes only the first public release dated 2026-11-11 and no later main commit/release. Current freshness is therefore unproven.
- Decision: `HOLD_RESEARCH_ONLY_NOT_INTEGRABLE`. Do not download the data, read 2026/27 outcome-bearing rows, calculate V2 features, or infer until non-commercial project scope, upstream data rights/provenance, update cadence and source-before-quote observability are independently resolved. No source integration PR was created; the documentation, machine-readable HOLD manifest, and offline-only audit test are tracked in this existing continuity PR #1121.

### Fresh read-only Supabase metadata

Project `besxwboamipygwvrsblz`; only SELECT queries were run. The fixture query selected metadata columns only (`league, season, match_date, home_team, away_team, source, source_competition, source_updated_at_utc, persisted_at_utc`); no scores, goals, result or settlement fields.

Serie A 2026/27:
- 143 rows / 143 distinct fixture identities.
- 132 missing source; 132 missing source_competition; all 143 missing source_updated_at_utc.
- Date range 2026-08-22 through 2026-12-07.
- Latest persisted_at_utc 2026-12-08 01:49:17 UTC; latest source_updated_at_utc is null.

Odds metadata query selected only league, event identity, snapshot/created/kickoff timestamps; no odds values or outcomes:
- 625 snapshots / 63 events.
- 620 snapshots strictly satisfying `snapshot_time_utc < created_at < commence_time_utc`.
- 0 future events with a strict pre-match snapshot.
- Latest strict pre-match snapshot 2026-10-13 14:48:53 UTC.

The 140 canonical current-form input identities are not an evaluation cohort. Prospective target-outcome gate remains 0/30.

### Supabase security advisory re-confirmed

The live Supabase table inventory and critical security issues query again confirm RLS disabled on five public tables:
`public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`.
No DDL or writes were executed. Enabling RLS without designed policies can block the application; do not apply remediation SQL as part of this V2 research task.

### Frozen original candidate remains unchanged

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 original features, 20×2 weights, 3,799 training rows through 2026-06-30.
- `active_lambda=0` remains market; `shadow_lambda=1` remains research-only.
- Historical stability gate FAILED; prospective target-outcome gate 0/30.
- No Brier/LogLoss comparison, no superiority claim, no refit, no threshold change, no production `.pkl` change, no Supabase write/DDL, no paid request, no target-outcome read, no bet, no publication or promotion.

Next useful sequence remains: HUMAN-MERGE #1119 by exact SHA, then #1120 rights/private-storage preflight before any child or future live access; resolve provider-issued rights and private storage before any new source capture; only then obtain a genuinely pre-quote source archive and later quote, calculate the unchanged 19-feature candidate, and wait for the preregistered 30 completed prospective forecasts before independent Brier/LogLoss evaluation.


## 2026-12-09 — Original V2 scheduled-run and nine-league metadata recheck (read-only; no new quote)

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main is still the older 2026-10-18 checkpoint. Main branch protection is disabled and the repository has no rulesets. No main change or merge was made.

### Actual latest scheduled Original V2 workflow runs

The latest scheduled runs found for the four V2 source/diagnostic/forward workflows are:

- [Current-Form Source Capture #48115920737](https://github.com/MaksimBlud/football-ai/actions/runs/48115920737), completed 2026-12-08 17:15:42 UTC, main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`. Job log confirms 140 completed fixture identities were admitted only to the feature-input metadata gate; 10 historical CSVs plus current input CSV (11 files total) were archived. Output: `paid_provider_calls=0`, `supabase_writes=0`, `target_outcomes_scored=false`. Source artifact `16193766261`, ZIP SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef850bf369`.
- [Free Diagnostic #48126956039](https://github.com/MaksimBlud/football-ai/actions/runs/48126956039), completed 2026-12-08 18:11:05 UTC. The actual output reports 3,800 historical rows, zero feature rows with all 19 observed, zero feature rows with missing values, and zero all-median rows because no quote/fixture feature row was admitted. Paid requests 0; Supabase writes 0. Artifact `16197017789`, ZIP SHA-256 `dd876a16a911d0129e81dc927b4d3be907d27478b27ccb48676c77a464f4cf71`.
- [Original Forward-Only #48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238), completed 2026-12-08 20:15:31 UTC. The real log reports source archive SHA verified, 3,800 historical results across 10 pre-prospective files, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, and `eligible_for_frozen_prospective_cohort=false`. Paid calls 0; Supabase writes 0. Output artifact `16210657344`, ZIP SHA-256 `0c27d25d4effb6da9408575bbb811ef00d11f37d6e8158f28be2675fae306366`.
- [Current-Form Forward-Only #48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679), completed 2026-12-08 20:29:02 UTC. It verified parent run `48115920737`, exact workflow path, artifact `16193766261`, and source ZIP SHA. Source age at verification was 11,595 seconds. Crucially, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, evaluation gate closed, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0, and Supabase writes 0. Output artifact `16212890348`, ZIP SHA-256 `f68a3c8894d95eab7092f6693ad3ba82997591f9fad0e2ae192005817fc6acfd`.

The source artifact was created before the forward job, but **there was no quote**, so no source-before-quote model observation exists. The Football-Data source manifest still does not grant automated capture, private raw retention, or inference. The source artifact and its public derivative therefore remain excluded from V2 inference and must not be recaptured or reused pending written rights and private-storage clearance.

The actual job logs also show `SUPABASE_URL` and `SUPABASE_KEY` at job scope and public Actions artifact uploads. The current main workflow steps still use mutable `actions/checkout@v4` and `actions/setup-python@v5`. This is direct runtime evidence for root security PR #1119; it is not evidence that the fixes are active on main.

### Read-only Supabase metadata across all stored leagues

Project `besxwboamipygwvrsblz`; only SELECT. No score, goals, result, odds values, settlement or target-outcome columns were selected.

Across `public.odds_snapshots`:

- 3,966 snapshots across 327 events.
- 3,915 satisfy the strict chronology `snapshot_time_utc < created_at < commence_time_utc`.
- 0 future events have a strict pre-match snapshot.

By league (snapshots / events / strict pre-match snapshots / latest strict snapshot UTC):

- BUNDESLIGA: 404 / 35 / 394 / 2026-09-11 15:49:52.864729.
- EPL: 1,151 / 70 / 1,135 / 2026-10-09 15:25:57.102061.
- EREDIVISIE: 412 / 39 / 410 / 2026-09-11 15:50:20.804995.
- LA_LIGA: 806 / 52 / 798 / 2026-09-11 15:45:28.192487.
- LIGUE_1: 394 / 35 / 387 / 2026-09-11 15:49:24.632280.
- PRIMEIRA_LIGA: 9 / 9 / 9 / 2026-09-11 16:06:24.367764.
- RPL: 156 / 15 / 153 / 2026-09-05 15:07:55.574301.
- SERIE_A: 625 / 63 / 620 / 2026-10-13 14:48:53.042620.
- TURKEY_SUPER_LIG: 9 / 9 / 9 / 2026-09-11 16:06:26.034182.

No future event currently has an admissible saved pre-match quote in this table.

The metadata-only aggregation of `public.league_finished_results` found inconsistent season labels (`2026/2027` for EPL versus `2026-2027` for the other listed leagues). It returned:

- EPL: 146 identities; source and competition populated for all 146; source_updated_at missing for all 146.
- BUNDESLIGA: 118 identities; source and competition missing for 108; source_updated_at missing for all 118.
- EREDIVISIE: 141 identities; source and competition missing for 131; source_updated_at missing for all 141.
- LA_LIGA: 156 identities; source, competition and source_updated_at populated for all 156.
- LIGUE_1: 122 identities; source and competition missing for 110; source_updated_at missing for all 122.
- PRIMEIRA_LIGA: 116 identities; source and competition missing for all 116; source_updated_at missing for all 116.
- RPL: 8 identities; source and competition populated for all 8; source_updated_at missing for all 8.
- SERIE_A: 143 identities; source and competition missing for 132; source_updated_at missing for all 143.

This is source-provenance metadata only. Inconsistent season labels must be normalized only in a separate identity/provenance layer; they do not authorize any change to the original V2 feature contract. The 140 Serie A current-form identities remain a feature-input count, not the prospective evaluation cohort.

### Security advisory and exact PR state

Supabase Security Advisor remains CRITICAL: RLS is disabled on five public tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL or writes were performed. Do not enable RLS without designing and testing policies, because that can block application access.

Fresh GitHub checks:

- Root [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: eight PR-validation workflows, all SUCCESS (8/8), Ready for review, not merged.
- [PR #1120](https://github.com/MaksimBlud/football-ai/pull/1120), exact HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`: PR validation SUCCESS; dependent on #1119.
- This continuity PR #1121, exact HEAD before this checkpoint `bfe5ad078152a1b813cdd9cb0e2ecde0d69b2c23`: 7/7 exact-head workflows SUCCESS.
- [PR #1136](https://github.com/MaksimBlud/football-ai/pull/1136): 1/1 exact-head workflow SUCCESS; [PR #1138](https://github.com/MaksimBlud/football-ai/pull/1138): 2/2 exact-head workflows SUCCESS.
- [PR #1139](https://github.com/MaksimBlud/football-ai/pull/1139), exact HEAD `c3e64c4110c80d54414d7dd36a09dd2d6e625b73`: 7/7 exact-head workflows SUCCESS. Its SportsAPI.app audit correctly remains HOLD: free tier is a three-day trial, private retention and upstream rights are not granted, and per-field first-observed/correction timestamps are undocumented.

No PR was merged. #1119 remains the root dependency; #1120 and trigger-path PRs must follow it in order. #1130 is an alternative default-deny root and must not be merged alongside #1119 without reconciling duplicate scope.

### Frozen Original V2 unchanged

Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 original features, 20×2 weights, `active_lambda=0` market and `shadow_lambda=1` research-only. Historical stability gate remains FAILED. Prospective target-outcome gate remains 0/30. No Brier/LogLoss comparison exists.

No new admissible quote, feature row, V2 forecast, outcome read, training/refit, threshold change, production artifact change, paid provider request, Supabase write/DDL, schedule change, main mutation or merge occurred in this iteration.


---

## 2026-12-09 04:54 UTC — Big Balls official source recheck and access-control note

The existing [Big Balls source audit PR #952](https://github.com/MaksimBlud/football-ai/pull/952) has been updated on its existing branch; no duplicate provider PR was opened.

New exact commit: `672c636eb430c3358a4146d1cf96a772139e1ce5`.

The updated offline audit records:
- OpenAPI `x-bbs-min-plan=free`, the league-endpoint registry's Free label, and the 2026-11-11 changelog's Free entitlement for `/v1/matches/{id}/statistics`; `expected_goals` remains Solo+.
- The dedicated Serie A capability matrix still labels the broader advanced-statistics capability Edge, so the public documentation remains internally inconsistent. No authenticated Free response was examined.
- Provider Terms expressly permit private response storage and internal model training/evaluation/backtesting, and permit derived outputs; raw feed resale/republication is prohibited.
- OpenAPI describes 19+ upstream sources and 10 MCP scrapers. Public attribution names Football-Data.org for football, but no per-field upstream mapping or field-level sublicensing rights are published. Rights remain unresolved.
- `stats_as_of` is the per-team last-write time, not upstream first-observation time or a per-field correction history. A future authorized capture must preserve exact body bytes, local UTC receipt, SHA-256, canonical match ID, and a private immutable archive before the target quote.
- The 2026-11-29 public quality snapshot covers 110 completed matches with 100% listed corner/yellow/red field coverage; the 2026-12-02 standings imply 130 fixtures, but do not prove statistics coverage. Per-fixture completeness after 2026-11-29 remains unknown. The global coverage page still labels team stats Partial.
- Free quota is advertised as 1,000 requests/day and 100/minute, current season only, one selected sport. Odds remain Edge-only and are not used.

**Decision remains HOLD — no integration, no key, no provider API request, no source download, no feature calculation, no inference.** The detailed evidence is in `research/source_rights/bigballs_official_recheck_20261209.json`; the offline test pins the decision and the missing rights/coverage gates.

### Access-control incident

A public provider page was opened inadvertently during documentation review and included a current-season match preview with outcome content. No score/event value was copied into the audit, stored, scored, used as a feature, or used for model evaluation; no protected project outcome table was queried. This is recorded as an access-control incident. Keep the 30-primary-completed-event gate closed and do not treat that page as evaluation evidence.

No candidate, feature, weight, scaler, imputer, lambda, production artifact, Supabase table, schedule, or main branch was changed. No paid request or merge occurred.


## 2026-12-09 06:51 UTC — fresh pre-match availability recheck (metadata-only)

This checkpoint records only new read-only metadata evidence. It does not open match outcomes, use source archives, calculate features, run inference, or alter the frozen cohort.

### Supabase pre-match availability

Project `besxwboamipygwvrsblz`; project status `ACTIVE_HEALTHY`. The only database operations in this checkpoint were SELECTs.

- `public.odds_snapshots`: 3,966 total rows across 327 event identities; 3,915 rows satisfy the strict chronology `snapshot_time_utc < created_at < commence_time_utc`.
- Future quote rows with `commence_time_utc > now()`: **0**.
- Future event identities with a strict pre-match quote: **0**.
- Latest strict pre-match snapshot: **2026-10-13 14:48:53.042620 UTC**.
- `public.matches` metadata-only query (`match_date` only, no score/result columns) found **0** fixture identities dated on or after 2026-12-09 UTC.

The 0-row future result is specific to these two tables and this query window; it is not a claim that no fixtures exist in every external schedule. It does establish that the current saved odds table contains no upcoming quote capable of starting a prospective V2 observation. Do not synthesize or backfill one.

### Latest inspected Original V2 runtime remains quote-empty

The latest scheduled main runs remain the 2026-12-08 executions:

- [Original Forward-Only #48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238): exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`; source archive SHA verified (3,800 historical rows / 10 pre-prospective files), but `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, paid calls 0, Supabase writes 0.
- [Current-Form Forward-Only #48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679): source parent/artifact chronology verified, 140 current-season input identities present in the archived source, but `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, paid calls 0, Supabase writes 0. Its source artifact remains excluded/quarantined because the source-rights manifest denies automated capture/inference and the artifact was publicly uploaded by the unheld main workflow. Do not reuse or recapture it.

No newer scheduled Original V2 run was returned for main after those two runs. Main still exposes the job-wide credentials and mutable action references recorded above; [root PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the human-reviewed default-deny path and has not been merged.

### Frozen candidate and gates unchanged

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 original features, 20×2 weights, 3,799 training rows through 2026-06-30.
- `active_lambda=0`; `shadow_lambda=1` research-only.
- Historical stability gate: FAILED. Prospective primary completed-event gate: **0/30**.
- No Brier/LogLoss comparison or superiority claim.

No PR merge, main write, production `.pkl` change, Supabase write/DDL, paid request, target-outcome read, schedule change, or other-agent configuration change occurred. HUMAN-MERGE remains mandatory.


## 2026-12-09 06:57 UTC — two additional free-source screens; both HOLD

These were documentation-only screens of generic provider data/licence pages. No API key, API request, match-data download, fixture-row access, feature calculation, or inference occurred.

### Cornerflick — HOLD, no automated capture

Official generic data page: https://cornerflick.com/data. It advertises per-match JSON/CSV, team-stat CSV, dated correction notes, a `last_updated_at` metadata field, and a CC BY 4.0 licence for the published compilation. However, the same page says underlying match facts come from third-party providers and remain subject to their terms. The site's Terms (last updated 2026-11-18; https://cornerflick.com/terms) grant a personal non-exclusive licence for non-commercial reading and prohibit scraping, harvesting, or bulk downloading except as permitted by law. Public page snippets identify API-Football as a source, while API-Football's own Terms (https://www.api-football.com/terms) state that its data comes from partners and that it does not provide a licence for publication of provider data in user applications, websites or products; any such permission must be separately obtained.

The CC BY 4.0 compilation notice therefore does not establish a clear automated private-archive / model-inference / public-product rights chain for the underlying statistics. The Terms and data-page reuse language also need written reconciliation. No Cornerflick endpoint, match page, JSON, CSV, or source record was opened or downloaded. Decision: `HOLD_NO_AUTOMATED_CAPTURE_OR_INFERENCE` until Cornerflick and the relevant upstream rights holder provide written clarification and field-level provenance.

### Football Charts — free tier lacks the frozen V2 match-stat fields

Official developer page: https://www.football-charts.com/developers. The free key is advertised at 200 requests/day for personal projects and covers the current and previous season. The page lists results, fixtures, tables, goal timing and probabilities in the free tier. It explicitly places per-match shots/passes and other match-statistics history on paid Personal/Commercial plans; its free result endpoint is described as scores/results, with no free per-match stats. The open 2022–2026 CC BY 4.0 dataset is a fixed historical snapshot, not a current 2026/27 feed. A public app/site requires the Commercial plan. The free tier therefore cannot supply the unchanged original 19-feature V2 contract's corner/card inputs. Decision: `HOLD_FREE_TIER_FEATURE_GAP`; no paid plan or request considered.

### Restricted-search exposure note

A generic search for source documentation unexpectedly returned snippets from current-season match pages containing outcome-bearing text. No score, event, or result value was copied into a file, retained as evidence, used as a feature, or used for evaluation. No match page was opened after the snippets appeared; further match-page browsing was stopped. Treat this as a search-snippet exposure incident and keep the 30-primary-completed-forecast outcome gate closed. Future source screening must stay on generic licence, API schema, and terms pages, not current-season match URLs or result snippets.

Neither candidate changes the source decision: no new provider is cleared for automated capture, immutable private archival, and original V2 inference. Frozen candidate, feature order, weights, scaler/imputer, lambdas, gates, main, Supabase and production artifacts remain unchanged.

## 2026-12-09 11:15 UTC — current-form row-tail embargo hardening; PR #1143

### New parser defect on current main

Fresh main remains 84c9f61e0750e73d052a600b201c04a912edb5ae. The main serie_a_v2_current_form_source_capture.py still uses a full-file pandas.read_csv before filtering same-day/future rows, then performs a second full-file pandas parse solely to count source rows. Therefore same-day/future result/stat tails are materialized by the parser even though they are not admitted to the lagged feature frame. This is distinct from the separate 30-eligible-prospective-forecast evaluation gate; do not treat the existing feature-input gate as permission to inspect target fixture outcomes.

### Fix staged on current source-rights chain

- [PR #1143](https://github.com/MaksimBlud/football-ai/pull/1143) is a Draft child of #1137, based on exact parent HEAD 8ddbc7b04f7ad9032fbaf25e6aa11efcd5aa7206.
- Exact child HEAD: 8b9ec8cf9f91a36e8baab7692a3ce28ed7414a8d; compare 12 ahead / 0 behind, six changed files.
- Exact push validation [#48288906652](https://github.com/MaksimBlud/football-ai/actions/runs/48288906652): SUCCESS; 414 tests passed; Python 3.12 install and compile passed; production .pkl diff guard passed.
- Parser reads only the CSV header and date prefix first, requires Date first or after optional Div, and never passes same-day/future row tails to csv.reader. Only prior-day rows are fully parsed. Exact date/count validation from #1132/#1133 remains; row totals are counted in the same pass, with no second pandas parse.
- Forward reader pins source-script blob d6f482c44086c50f7d0145ea23d114ead7d78b14 and checks parser attestations plus completed/excluded/total counts.
- Synthetic/offline only. No source download, provider request, quote read, Supabase operation, target-outcome read, inference, training, production artifact change, main update, merge, or schedule change. Provider rights and private artifact storage remain HOLD. Do not merge #1143 before #1137 and its ancestors.

### Fresh pre-match-only availability check

At 2026-12-09T11:10:31Z, SELECT-only Supabase checks for Serie A returned 625 odds snapshots, 620 strict pre-match rows satisfying snapshot_time_utc < created_at < commence_time_utc, zero future event identities with a strict pre-match quote, and latest strict snapshot 2026-10-13T14:48:53.042620Z. A separate identity-only query (date/home/away only; no scores/results) returned 143 rows and 143 unique Serie A fixture identities from 2026-08-22 through 2026-12-07. No prospective quote is available; do not synthesize/backfill one.

### Main runtime and security remain blocked

- Latest inspected Original Forward main run [#48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238), main SHA 84c9f61e0750e73d052a600b201c04a912edb5ae: source SHA attestation passed, but future_quotes_checked=0, quotes_seen=0, forecasts_created=0, paid_provider_calls=0, supabase_writes=0. A 1,458-byte JSON diagnostic artifact 16210657344 was uploaded to Actions storage; no forecast or Supabase write resulted.
- Root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, Ready for review, exact HEAD 2ad94f559a4e43a65379d9857d7c625e6908bf6f, 8/8 workflows SUCCESS. It is still the required human-reviewed root hold; main live workflows have not yet been held.
- Supabase Security Advisor still reports RLS disabled on public.teams, public.predictions, public.match_statistics, public.league_prediction_ledger, and public.epl_ai_market_pair_ledger. Do not apply RLS DDL without policies; this remains a separate critical security issue.

### Frozen V2 status

Candidate SHA remains a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6; 19 features, 20×2 weights, 3,799 training rows through 2026-06-30; active_lambda=0, shadow_lambda=1. Historical stability gate remains FAILED; prospective completed-forecast gate remains 0/30. No Brier/LogLoss comparison or superiority claim. PRs #657, #659 and #660 remain confirmed merged (2026-10-14).

No candidate, feature, weight, scaler/imputer, production .pkl, Supabase table, main branch, schedule, or other-agent configuration was changed. No Supabase write/DDL, paid request, target-outcome read, bet, promotion, or merge occurred. HUMAN-MERGE remains mandatory.


## 2026-12-09 13:02 UTC — outcome-read audit and strict pre-match quote chronology

This checkpoint adds the next original-V2-only finding. It does not alter main, model artifacts, weights, feature contract, Supabase, schedules, or another agent.

### Fresh main and PR chain

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains the older 2026-10-18 blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Root default-deny PRs #1119 and #1130 remain alternative, overlapping root holds on this exact main. Both remain open/Ready for review, mergeable, and each has 8/8 exact-head CI jobs successful. Do not merge both independently; HUMAN-MERGE only.
- #1129 remains Draft on the provider-policy/source-first chain. New child PR #1145 is Draft, mergeable, and based on exact #1129 HEAD `c8351c156f8685fb4970b5365c5da4fb37fbed70`; its HEAD is `8940ec251dbcd4308ffea1b35a5f2b2ef5b3556e`. Do not merge it independently or before its parent chain.

### New audit-truthfulness defect and correction — PR #1145

The #1129 restack's market-only runner invoked `on_outcome_read` after observation-clock validation but before the first exact Supabase result `.execute()` returned. A pre-query validation failure or query exception could therefore mark `target_outcomes_read=true` without a returned exact result query.

PR #1145 moves that callback to immediately after the first exact `.execute()` returns, once only. It adds synthetic tests for pre-query clock failure (flag false, zero queries), query exception (flag false, one attempted query), and the positive boundary (flag false while the first query is still executing, true only after it returns). Existing 29-vs-30 and exact selected-column checks remain.

Exact HEAD CI:
- PR Shadow Validation [#48307595613](https://github.com/MaksimBlud/football-ai/actions/runs/48307595613): 2/2 jobs SUCCESS; prospective/source-first suite 326 passed; frozen V2 runtime suite 12 passed; production `.pkl` guard passed.
- PR Outcome-Read Audit [#48307595704](https://github.com/MaksimBlud/football-ai/actions/runs/48307595704): SUCCESS; 32 runner tests passed; exact-head assertion, compile, and production `.pkl` guard passed.
- Branch-push validation [#48307545889](https://github.com/MaksimBlud/football-ai/actions/runs/48307545889): SUCCESS on the same exact HEAD; 32 passed.

These are offline/synthetic checks only. No Supabase query, target outcome, provider request, quote read, inference, training, or production artifact change occurred in this PR. The 30-eligible-completed-primary-forecast gate remains 0/30 and closed.

### Fresh Supabase SELECT-only pre-match checks

Project `besxwboamipygwvrsblz` is ACTIVE_HEALTHY. No writes or DDL.

- `public.odds_snapshots`, `league='SERIE_A'`: 625 rows; 620 satisfy the full strict chronology `snapshot_time_utc < created_at < commence_time_utc`; 0 rows have invalid snapshot-before-persist ordering; 5 rows were not persisted before kickoff; 0 future event IDs have a strict pre-match quote.
- Latest qualifying provider snapshot: `2026-10-13 14:48:53.042620 UTC`; latest project persistence time: `2026-10-13 14:48:53.157404 UTC` (114.784 ms later).
- `public.league_finished_results`, Serie A 2026/27: 143 rows / 143 unique fixture identities, dates 2026-08-22 through 2026-12-07. Only `match_date,home_team,away_team` were selected; no score, goal, result, settlement, or target-outcome columns were read.
- The 143 identity count is metadata only. It does not establish 30 eligible prospective forecasts, source rights, or permission to read outcomes. The target-outcome gate remains CLOSED_0_OF_30.

### Free-source recheck

The official Big Balls documentation-only recheck dated 2026-12-09 remains `HOLD_UPSTREAM_FIELD_RIGHTS_AND_CURRENT_SEASON_COVERAGE_UNRESOLVED` (see the source audit in PR #952 and `research/source_rights/bigballs_official_recheck_20261209.json` on its audit branch). Provider terms appear to permit private response storage and internal model evaluation, and the statistics route has stronger Free-tier evidence, but upstream field-level rights/sublicensing remain unverified, the Free/Edge capability presentation is inconsistent, exact 19-feature parity is unverified, and per-fixture completeness after the 2026-11-29 110-match snapshot is unknown. No account/key, API request, source download, or authenticated response was used.

The public-documentation review recorded an accidental opening of a current-season provider preview; no preview value was copied into the audit, stored, scored, or used. Do not treat it as prospective evaluation evidence. The 30-event outcome gate remains closed.

### Supabase security finding

The current schema inventory still reports RLS disabled on five public tables: `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL was executed. Enabling RLS without reviewed policies may block the application; this is a separate security remediation requiring human policy design.

### Frozen V2 invariants

Candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 historical training rows; `active_lambda=0`; `shadow_lambda=1`; historical stability FAILED; prospective outcome gate 0/30. No Brier/LogLoss comparison exists. No weight, scaler/imputer, candidate, production `.pkl`, main, Supabase, schedule, or other-agent configuration change occurred. HUMAN-MERGE only.


## 2026-12-09 13:55 UTC — nonempty outcome-response audit and fresh runtime verification

This checkpoint is limited to the unchanged original `MARKET_ANCHOR_1X2_V2`. No main, Supabase, model, schedule, or other-agent configuration was changed.

### Fresh main / workflow code

- Main HEAD remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Re-read `.github/workflows/serie-a-v2-forward-preview.yml`, `.github/workflows/serie-a-v2-current-form-forward-preview.yml`, and `.github/workflows/serie-a-v2-current-form-source-capture.yml`.
- The current-form source script on main still writes the complete upstream current-season response with `current_path.write_bytes(raw)` and re-parses the full raw bytes with pandas for the total-row count. This confirms why #1143/#1144 are necessary; the current main implementation is not the filtered-archive implementation.
- Main's source/forward workflows still expose Supabase secrets at job scope and upload artifacts under `if: always()`. Root holds #1119 and #1130 remain open. Both have eight exact-head CI workflows successful; they overlap and are alternative root holds. #1119 covers the broader recovery/frozen-shadow entrypoints. HUMAN-MERGE only.

### Actual main runtime logs

Read only workflow logs and manifests; no source CSV artifact was downloaded or opened.

- Original V2 Forward run [48151503238](https://github.com/MaksimBlud/football-ai/actions/runs/48151503238), main SHA above: 71 tests passed; the old-source attestation verified 10 source files / 3,800 historical rows; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. Diagnostic artifact 16210657344, 1,458 bytes, ZIP SHA-256 `0c27d25d4effb6da9408575bbb811ef00d11f37d6e8158f28be2675fae306366`.
- Current-form source run [48115920737](https://github.com/MaksimBlud/football-ai/actions/runs/48115920737): 19 tests passed; manifest reported 140 prior-day rows and `feature_source_gate_passed=true`; 10 historical files plus one current-season file; 0 paid calls and 0 Supabase writes. Artifact 16193766261, 443,068 bytes, ZIP SHA-256 `de3a4401aeaffe17ea1dc5a546e524e7016eccf94c8b9fcc9285ef85080bf369`. Because main archived the raw upstream current-season response, this artifact remains quarantined; no CSV bytes were opened.
- Current-form forward run [48154097679](https://github.com/MaksimBlud/football-ai/actions/runs/48154097679): 53 tests passed; verified the source parent/artifact and the 140-row feature-input gate; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `production_or_supabase_writes=0`, `paid_provider_calls=0`. Artifact 16212890348, 444,226 bytes, ZIP SHA-256 `f68a3c8894d95eab7092f6693ad3ba82997591f9fad0e2ae192005817fc6acfd`.
- All three runs completed successfully at the workflow level. This is runtime/infrastructure evidence only, not a prediction-quality result.

### Supabase SELECT-only pre-match refresh

Project `besxwboamipygwvrsblz`; only aggregate/pre-match fields were queried.

- `public.odds_snapshots`, `league='SERIE_A'`: 625 rows, 620 satisfying `snapshot_time_utc < created_at < commence_time_utc`, 63 distinct event IDs, zero future event IDs with a strict pre-match snapshot. Latest snapshot time `2026-10-13 14:48:53.042620+00`.
- `public.league_finished_results` metadata for Serie A 2026/27: 143 rows / 143 unique (date, home, away) identities, 2026-08-22 through 2026-12-07. Only aggregate identity metadata was selected; no score/result/settlement columns were selected.
- Earlier source artifact gate count remains 140 versus later metadata identity count 143. This is unresolved; no raw identity reconciliation or target-outcome read was performed.
- The 140/143 feature-input metadata counts do not open the separate prospective outcome-evaluation gate, which remains 0/30 and CLOSED.

### New audit defect and PR #1146

Draft child [PR #1146](https://github.com/MaksimBlud/football-ai/pull/1146), exact HEAD `9ca9ab7b564415e54ef9729443b7e969c80c2423`, is based on PR #1145 exact HEAD `8940ec251dbcd4308ffea1b35a5f2b2ef5b3556e`.

PR #1145 correctly moved the `on_outcome_read` callback until after the first exact Supabase query returned, but it still invoked the callback when that query returned an empty `data=[]`. The new child requires a nonempty exact result-row list before setting the audit flag and adds a synthetic empty-response regression. The callback remains one-shot across the 30 exact fixture queries.

Exact-head CI:
- Branch push [48317278507](https://github.com/MaksimBlud/football-ai/actions/runs/48317278507): SUCCESS; 33 prospective-runner tests passed; exact-head assertion and production `.pkl` guard passed.
- PR validation [48317290608](https://github.com/MaksimBlud/football-ai/actions/runs/48317290608): both jobs SUCCESS; frozen V2 suite 12 passed; source-first/prospective suite 327 passed; exact PR-head assertion and production `.pkl` guard passed.

These are synthetic/offline tests. No real result query was run, no protected outcome was read, and no Brier/LogLoss was calculated. PR #1146 remains Draft and must not be merged before #1145 and its ancestors.

### Frozen invariants

Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows; `active_lambda=0`; `shadow_lambda=1`; historical stability FAILED; prospective outcome gate 0/30 and CLOSED. No model artifact, weight, scaler/imputer, feature contract, production `.pkl`, main, Supabase, schedule, or other-agent setting changed. No paid request, target-outcome read, refit, threshold tuning, promotion, or bet.


## 2026-12-10 02:50 UTC — fresh original-V2 runtime, quote freshness, and source-archive embargo recheck

This checkpoint updates only the continuity record for the original `MARKET_ANCHOR_1X2_V2`. It does not change `main`, the frozen candidate, model weights, feature definitions, Supabase, schedules, or other agents.

### Fresh main and frozen candidate identity

- Current `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main continuity blob is `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and is still the older 2026-10-18 checkpoint.
- Re-read the exact main workflows `.github/workflows/serie-a-v2-forward-preview.yml` and `.github/workflows/serie-a-v2-current-form-source-capture.yml`.
- Main source-capture script blob remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. `validate_current_season_csv()` still calls full-file `pandas.read_csv(BytesIO(raw))` before filtering, and `capture_source_archive()` still writes all raw current-season bytes to the artifact and reparses the full response for row counts. The unsafe parser/archive implementation remains on main.
- Frozen candidate file blob is `ac1303f6b096664983fbf52443bd0a381b23ba21`; its embedded artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. The 19-feature order still matches the original `historical_football_signal_lab.py` blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`; weights are 20×2, scaler and imputer vectors each have length 19, training rows = 3,799, training cutoff = 2026-06-30 23:59:59 UTC, `active_lambda=0`, `shadow_residual_lambda=1`, `stability_gate_passed=false`, and `opened_2026_27_outcomes_used=false`.

### Actual main workflow runs — logs only; no source artifacts opened

- Current-Form Source Capture [#48386307407](https://github.com/MaksimBlud/football-ai/actions/runs/48386307407), main SHA above, completed SUCCESS on 2026-12-09 19:29:28 UTC. Its log reports 19 tests passed, 140 prior-day current-season rows, 10 old-season CSVs, 11 source files total, candidate SHA unchanged, 0 paid calls, 0 Supabase writes, and no target-outcome scoring. The uploaded source ZIP digest is `e1cf80f3b4467c640e0d7a5e888a465fc48b92e1c05dc7fa7a29f604f1905f06` (source artifact ID 16326493434). Because main archives the full raw current-season response, this artifact remains quarantined; no CSV or archive bytes were downloaded/opened.
- Original Forward-Only [#48429473064](https://github.com/MaksimBlud/football-ai/actions/runs/48429473064) completed SUCCESS on 2026-12-09 23:20:58 UTC. Exact job log: 71 tests passed; the real historical source attestation verified artifact 16333780837, its successful parent source run 48401044829, 10 pre-prospective CSVs / 3,800 historical rows; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, and `supabase_writes=0`. This is source-attestation evidence only.
- Current-Form Forward-Only [#48430691089](https://github.com/MaksimBlud/football-ai/actions/runs/48430691089) completed SUCCESS on 2026-12-09 23:28:27 UTC. Exact job log: 53 tests passed; source artifact 16326493434 and parent run 48386307407 were verified, with parent completion before inspection; 140 current-season history rows and 3,940 total historical rows were attested; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `production_or_supabase_writes=0`, and `paid_provider_calls=0`. The forward workflow uploaded artifact 16346692286 (ZIP SHA-256 `a66bb23e44af143d1d4e382784d029e969afc96c5a9f571b8af7def6e02081e4`), which re-archives the source bytes; it also remains quarantined. No public artifact was downloaded or opened.
- All three workflow conclusions are SUCCESS, but no real quote or V2 forecast was present. A successful source attestation is not prospective prediction evidence and does not establish provider permission.

### Supabase SELECT-only pre-match refresh

Project `besxwboamipygwvrsblz` is ACTIVE_HEALTHY. Only `public.odds_snapshots` pre-kickoff timing/identity columns were queried; no scores, results, settlements, or target outcomes were selected.

- Serie A: 625 snapshot rows across 63 event IDs.
- 620 rows across all 63 events satisfy the full chronology `snapshot_time_utc < created_at < commence_time_utc`; five rows fail that strict chronology.
- Latest strictly pre-kickoff snapshot: `2026-10-13 14:48:53.042620 UTC`; latest persistence: `2026-10-13 14:48:53.157404 UTC`.
- At query time (2026-12-10 02:51 UTC), future Serie A events with any strictly pre-kickoff quote = **0**; future pre-kickoff snapshots in the prior 24 hours = **0**. The same future-event query returned zero for every league in `odds_snapshots`.
- Thus the quote/input path is currently empty for future fixtures. No paid request is authorized or required to establish this blocker.

### Open PRs and safe dependency order

- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable, based on the exact current main SHA. Its exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` has 8/8 PR validation checks SUCCESS plus exact push validation [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966) SUCCESS (118 tests and production `.pkl` guard). It has not been merged. HUMAN-MERGE only.
- Parser hardening [#1143](https://github.com/MaksimBlud/football-ai/pull/1143), HEAD `8b9ec8cf9f91a36e8baab7692a3ce28ed7414a8d`, has exact push validation [#48288906652](https://github.com/MaksimBlud/football-ai/actions/runs/48288906652) SUCCESS. It prevents same-day/future row tails from being tokenized, but by itself preserves raw response bytes.
- Filtered archive [#1144](https://github.com/MaksimBlud/football-ai/pull/1144), HEAD `c7a993541602b3af968eb80adcca5fc7bd715020`, has exact PR validation [#48297304172](https://github.com/MaksimBlud/football-ai/actions/runs/48297304172) SUCCESS. It archives only validated prior-day rows and separates raw-response and filtered-CSV hashes. Its live source-capture workflow [#48297304114](https://github.com/MaksimBlud/football-ai/actions/runs/48297304114) skipped rights preflight, source-budget check, live capture, and upload; no live proof exists.
- #1143 → #1144 remain a dependency chain and must not be merged out of order. Neither change is live on main.

### Binding interpretation and next action

The feature-source metadata gate has 140 identities, but the independent prospective outcome gate remains **0/30 and CLOSED**. There are no future pre-kickoff market quotes in Supabase, no prospective V2 observations, and no basis for Brier/LogLoss comparison. The original historical stability gate remains FAILED. Do not open 2026/27 target outcomes, backfill October quotes, tune thresholds, change the 19 features/weights/scaler/imputer, or claim V2 superiority.

Next safe work remains: human review of #1119; resolve provider rights and private artifact storage; then merge the parser/archive fixes in dependency order only after exact-head review; only after a lawful source and new pre-kickoff quotes exist can unchanged V2 shadow observations accumulate. No paid provider request, Supabase write/DDL, main change, production artifact change, model refit, promotion, schedule change, or other-agent configuration change occurred in this checkpoint.

## 2026-12-10 — current-form source-job provenance restack and fresh runtime audit

### Fresh main and live evidence (metadata/logs only)
- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Re-read the main `PROJECT_CONTINUITY.md`, original-forward workflow, current-form forward workflow, current-form source-capture workflow, and open V2 PR chain. Main's current-form source capture still uses the unfiltered raw-response parser/archive implementation; do not download or open its artifact.
- Current-Form Source Capture run [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677), on the exact main SHA, completed SUCCESS. The exact GitHub Jobs API response reports one successful `capture-current-form` job (workflow name `Serie A V2 Current-Form Source Capture`, run attempt 1, job ID `149527657388`, job start `2026-12-10T21:27:01Z`, job completion `2026-12-10T21:27:57Z`). Source artifact #16458926010 was created `2026-12-10T21:27:53Z`, inside that job interval; ZIP size 443,069 bytes, SHA-256 `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43626618ffc90d0ce2d`. Artifact bytes were not downloaded or opened.
- Current-Form Forward-Only run [#48651634938](https://github.com/MaksimBlud/football-ai/actions/runs/48651634938), triggered by the successful source workflow, completed SUCCESS on the same main SHA. Its log verifies source artifact #16458926010 and exact source parent run #48651440677; source age at verification 37 seconds; candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. It reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. Output artifact #16459545473 has ZIP SHA-256 `cc287b9cc6b8661c079009d4a1d8732071f4bcba64cdffc5bb0930c657f362f7`; it was not opened.
- The current main source-capture code still parses the full raw current-season CSV before date filtering and archives the raw response. This is a source-row embargo/provenance defect, not proof that protected outcomes were scored. Existing #1143 (date-prefix-only parser) and #1144 (filtered prior-day archive with separate raw-response and filtered-CSV hashes) address it; both remain open and are descendants of the #1119 → #1120 rights/source chain. Neither fix is on main.

### Restacked exact current-form source-job completion proof
- New Draft child PR [#1154](https://github.com/MaksimBlud/football-ai/pull/1154), exact HEAD `6b4407c010125b0f162be208a4652de71f25113f`, base #1144 exact HEAD `c7a993541602b3af968eb80adcca5fc7bd715020`.
- This selectively restacks the existing older #1064 source-job-boundary change onto the current #1144 filtered-archive/source-rights chain; it does not create a competing root or duplicate #1064's intent.
- The current-form verifier now requires the exact source workflow and its single `capture-current-form` job; binds job ID, run attempt, workflow name, branch, head SHA, status and conclusion; fails closed on truncated/ambiguous job catalogs; requires artifact creation inside the exact job window; and uses job `completed_at`, not workflow `updated_at`, as the source-before-quote boundary. Existing workflow/script blob-SHA pins and archive SHA-256 checks remain intact.
- Exact-head CI for #1154: **6/6 workflow runs SUCCESS** on HEAD `6b4407c010125b0f162be208a4652de71f25113f`:
  - Frozen V2 Shadow Tests [#48667877680](https://github.com/MaksimBlud/football-ai/actions/runs/48667877680): 353 + 52 tests passed; production `.pkl` guard passed.
  - Market Anchor 1X2 V2 Shadow Validation [#48667877690](https://github.com/MaksimBlud/football-ai/actions/runs/48667877690): 12 + 374 tests passed; production `.pkl` guard passed.
  - Original V2 Source-First Restack [#48667843907](https://github.com/MaksimBlud/football-ai/actions/runs/48667843907): 454 tests passed.
  - Prospective Evaluator Restack [#48667843895](https://github.com/MaksimBlud/football-ai/actions/runs/48667843895): 435 tests passed; production `.pkl` guard passed.
  - Current-Form Forward-Only Preview [#48667843813](https://github.com/MaksimBlud/football-ai/actions/runs/48667843813): 210 tests passed. Provider-rights/private-storage preflight, live quote/inference step, and artifact upload were SKIPPED because live access remains false.
  - Frozen V2 Shadow Tests push validation [#48667843790](https://github.com/MaksimBlud/football-ai/actions/runs/48667843790): 353 + 52 tests passed; production `.pkl` guard passed.
- PR #1154 remains Draft / HUMAN-MERGE only and must not merge before #1144 and all ancestors. No main change or merge.

### Fresh Supabase metadata-only quote check
- Read-only aggregate over `public.odds_snapshots` selected only league, counts, event IDs, and timestamps; no odds/probabilities or outcomes were selected.
- Across all leagues: 3,966 snapshots; 3,915 satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`; zero future event IDs have a strict pre-kickoff quote; zero strict snapshots were added in the last seven days.
- Serie A: 625 total snapshots, 620 strict pre-match, 63 distinct events, zero future events with a strict quote; latest strict snapshot `2026-10-13T14:48:53.042620Z`.
- No new eligible quote exists, so no prospective V2 shadow forecast was created.

### Frozen model and evaluation status
- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 historical training rows; `active_lambda=0` remains market and `shadow_lambda=1` remains research-only.
- Historical stability gate remains FAILED. Prospective target-outcome gate remains **0/30**; no protected 2026/27 outcomes were opened, and no independent Brier/LogLoss comparison exists. No V2 superiority claim is supported.
- Root default-deny PR #1119 remains open, non-Draft, unmerged at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, with 8/8 exact-head CI SUCCESS. HUMAN-MERGE remains required.

No provider request/download, paid The Odds API call, Supabase write/DDL, outcome read, feature calculation on protected current-season rows, inference, fit/refit, threshold tuning, production `.pkl` change, main update, merge, schedule change, or other-agent configuration change occurred in this checkpoint.


## 2026-12-11 00:49 UTC — latest original V2 source/runtime and pre-match quote recheck

### Fresh repository state and workflow status
- Fresh default-branch ref is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob is still `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Main's Original Forward-Only workflow is enabled (`state=active`), workflow file blob `48ce3b0d8e31c4cf293b94500e9c320047311467`, with its existing free-reader schedule `8 8 * * *`. No workflow or schedule was changed.
- The latest scheduled Original Forward run associated with this main SHA remains [#48429473064](https://github.com/MaksimBlud/football-ai/actions/runs/48429473064), 2026-12-09 23:20:58 UTC. No later scheduled Original Forward run is present in the current main-SHA schedule-run listing.
- Exact run log: 3,800 historical rows and 10 pre-prospective source files were attested; source archive SHA verification passed; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, `paid_provider_calls=0`, `supabase_writes=0`. The output is source-attestation evidence, not a forecast.
- Main Current-Form Source Capture [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677) and Current-Form Forward-Only [#48651634938](https://github.com/MaksimBlud/football-ai/actions/runs/48651634938) both completed SUCCESS. The exact source job completed at 21:27:57 UTC; artifact #16458926010 was created at 21:27:53 UTC inside that job interval. Its SHA-256 is `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43618ffc90d0ce2d`. Artifact bytes remain unopened/quarantined because main still archives the raw current-season response before date-prefix filtering.
- The current-form forward run verified its source parent and reported zero quotes, zero current-form V2 shadows, no target-outcome reads/scoring, zero paid calls, and zero production/Supabase writes.

### Latest free original-V2 diagnostic
- Scheduled run [#48662895184](https://github.com/MaksimBlud/football-ai/actions/runs/48662895184) completed SUCCESS on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Its log reports 3,800 historical rows, 10 public HTTP requests, `quoted_fixtures=0`, `feature_rows_with_all_19_observed=0`, mode `RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET`, `no_bet=true`, zero paid-provider requests, and zero Supabase writes. With no quoted fixture, no feature vector or forecast was produced; zero late-source quotes is not evidence that source-before-quote was proven for a real quote.
- Artifact #16464541841 was created with ZIP SHA-256 `cb7ed77382fb754902688a20cf4bfcdeac01fa5fe89bb78f915f5854f856f0f3`; its bytes were not downloaded or opened.

### Fresh SELECT-only pre-match market snapshot
- Supabase project `besxwboamipygwvrsblz` is ACTIVE_HEALTHY. Only `public.odds_snapshots` identity/timestamp columns were aggregated; no odds, probabilities, scores, results, settlement fields, or target outcomes were selected.
- Across nine leagues: **3,966 total snapshots; 3,915** satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`. There are **zero future events with a strict pre-kickoff snapshot** in every league.
- Strict pre-match counts by league: Bundesliga 394/404; EPL 1,135/1,151; Eredivisie 410/412; La Liga 798/806; Ligue 1 387/394; Primeira Liga 9/9; RPL 153/156; Serie A 620/625; Turkey Super Lig 9/9.
- Latest strict snapshot remains Serie A `2026-10-13 14:48:53.042620 UTC`; EPL `2026-10-09 15:25:57.102061 UTC`. No future quote can currently feed a genuine prospective original-V2 shadow.

### Exact-head CI and duplicate-stack reconciliation
- Preferred root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable, and unmerged at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; its eight PR validation workflows all completed SUCCESS. HUMAN-MERGE only.
- Preferred filtered-archive/source-job chain remains #1137 → #1143 → #1144 → [#1154](https://github.com/MaksimBlud/football-ai/pull/1154). #1154 remains Draft at HEAD `6b4407c010125b0f162be208a4652de71f25113f`, based on #1144 HEAD `c7a993541602b3af968eb80adcca5fc7bd715020`; its six exact-head PR/push validations completed SUCCESS. It binds the exact current-form source job completion and artifact creation interval, while preserving the original candidate and feature/weight contract.
- Parallel CI-repair PR #1155 was closed unmerged as superseded by the preferred #1144/#1154 chain; it was not reopened. Its final branch HEAD `efcd90846c8b7377a6660b52bab28cdc5f68c9c3` nevertheless received two successful push validations: [#48677040967](https://github.com/MaksimBlud/football-ai/actions/runs/48677040967) (320 tests and production `.pkl` guard) and [#48677040972](https://github.com/MaksimBlud/football-ai/actions/runs/48677040972) (251 + 42 tests and production `.pkl` guard). This is test/runtime evidence only; it is not a new open PR and does not change the preferred dependency chain.

### Frozen scientific status
- Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows; `active_lambda=0` remains the market and `shadow_lambda=1` remains research-only.
- Historical stability remains FAILED; prospective completed-event outcome gate remains **0/30 and CLOSED**. No protected 2026/27 outcome was read. No independent prospective Brier/LogLoss comparison exists and no V2 superiority claim is supported.
- No main update/merge, production `.pkl` change, Supabase write/DDL, paid API request, target-outcome read, model refit, threshold change, promotion, schedule change, or other-agent configuration change occurred in this checkpoint.


## 2026-12-11 01:50 UTC — fresh scheduled Original Forward / Current-Form Forward and metadata-only gate refresh

This checkpoint is restricted to the unchanged original `MARKET_ANCHOR_1X2_V2`. Main and the frozen candidate are unchanged. Only identity/timestamp metadata and forward-workflow status were read; no target scores, result values, settlement fields, or protected 2026/27 outcomes were queried or opened.

### Fresh main and scheduled Original Forward runtime

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main continuity blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- The enabled main workflow `.github/workflows/serie-a-v2-forward-preview.yml` remains at blob `48ce3b0d8e31c4cf293b94500e9c320047311467`; its schedule is still `8 8 * * *`. No workflow or schedule was changed.
- New scheduled Original Forward run [#48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080) completed SUCCESS on the unchanged main SHA. Job `original-v2-forward-preview` ID `149662334774` completed successfully.
- Exact log summary: `forecasts_created=0`, mode `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET`, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `paid_provider_calls=0`, `supabase_writes=0`. It attested source artifact #16464541841 from diagnostic run #48662895184: 3,800 historical rows, 10 source files, source archive SHA verification passed. This is source-attestation evidence, not a forecast.
- Its small metadata artifact #16476625106 (1,460 bytes) has GitHub digest `sha256:ab73dfcd91992fb6427b7d957a6a0e4aa5fe65f80d72fc5e8d268a4ab1157c9e`; artifact bytes were not downloaded or opened.

### New Current-Form Forward runtime

- Scheduled [Current-Form Forward run #48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516) completed SUCCESS on the same main SHA. Job `current-form-forward-preview` ID `149666703505` completed successfully.
- Its log reports candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, source archive #16458926010 with ZIP SHA-256 `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43618ffc90d0ce2d`, 10 old-season CSVs / 3,940 historical rows, 140 current-season history rows, and feature-input gate count 140 at the source capture time. The source parent #48651440677 completed at 2026-12-10 21:27:57 UTC; its artifact was created at 21:27:53 UTC.
- Forward log: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`, `no_bet=true`. No forecast was produced.
- Artifact #16477350413 has GitHub digest `sha256:4662962e628eaa7d0c10edc881e956f1c1d9e95c3dff04a0eb6ab04d27f957b5`; bytes were not downloaded or opened.
- The forward log's blocked-reason counters are all zero because no saved quote was found to evaluate; they do not prove that a real quote passed or failed the source gate.

### Fresh metadata-only feature-input gate and pre-match market audit

- A read-only aggregate over only `match_date, home_team, away_team` for `SERIE_A` / `2026-2027` returned **143 unique completed fixture identities** (first date 2026-08-22, latest date 2026-12-07). This is the feature-input gate only; it is not the prospective target-outcome evaluation gate.
- The source archive used by the 01:34 UTC forward run reported 140 current-season rows at its 21:27 UTC capture, while the later metadata-only query returned 143 unique fixture identities. A separate read-only query filtered to `persisted_at_utc > 2026-12-10T21:27:57Z` returned **zero rows**. Therefore the 140/143 discrepancy is **not explained by three fixture identities being inserted after the archive capture**; it remains unresolved at the source/identity reconciliation layer. No source archive bytes or match outcome fields were opened to reconcile it. Keep the existing archive quarantined; do not infer missing rows or treat the 143 metadata count as proof of archive completeness. Any future quote requires a new permitted source capture plus explicit identity reconciliation.
- A timestamp-only aggregate of `public.odds_snapshots` across nine leagues returned 3,966 snapshots, of which 3,915 satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`. It found **zero future events with a strict pre-kickoff quote** in every league. Latest strict Serie A snapshot remains 2026-10-13 14:48:53 UTC. No odds or probabilities were selected.
- Thus the 30-event feature-input gate is satisfied, but the separate prospective outcome gate remains **0/30 and CLOSED**. No target outcomes were read.

### Open safeguards and exact-head CI

- Preferred root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable, unmerged; base main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`, head `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. GitHub check-runs endpoint returns **9/9 SUCCESS**. HUMAN-MERGE only.
- Rights preflight child [#1120](https://github.com/MaksimBlud/football-ai/pull/1120) remains Draft at `5a38cd338f4b89db4735374835d84b6d6eaaf84b`, **2/2 SUCCESS**.
- Filtered-archive PR [#1144](https://github.com/MaksimBlud/football-ai/pull/1144) remains Draft at `c7a993541602b3af968eb80adcca5fc7bd715020`, **3/3 SUCCESS**.
- Exact source-job provenance child [#1154](https://github.com/MaksimBlud/football-ai/pull/1154) remains Draft at `6b4407c010125b0f162be208a4652de71f25113f`, **7/7 SUCCESS**. It remains stacked on #1144 and must not be merged independently.
- Continuity/source-audit PR #1121 was at `a96746306b6e356f50703f6311bb571818b34c60` with 9/9 checks SUCCESS before this documentation update; the new documentation commit requires its own exact-head CI.

### Security and rights boundary

- Main still runs the current-form source capture without the root default-deny hold. The source script parses the full Football-Data current-season CSV before filtering; PRs #1143/#1144 contain the safer prefix-first and filtered-archive correction but are not in main. The just-used source archive remains quarantined; it is not accepted as a rights-cleared, safe-to-use source artifact.
- Football-Data rights remain unresolved; the provider-rights manifest in #1120 intentionally denies automated capture, inference, AI training, and public artifact storage pending authorization. No new provider API or paid request was made.
- Supabase table metadata continues to report RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This is a critical project security advisory; no DDL or policy change was made. `odds_snapshots` and the metadata-only query path were used read-only.
- Frozen candidate remains unchanged at SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED. No independent prospective Brier/LogLoss comparison exists and no superiority claim is supported.

No main update/merge, production `.pkl` change, Supabase write/DDL, paid request, target-outcome read, refit, threshold tuning, promotion, schedule change, or other-agent configuration change occurred in this checkpoint.


## 2026-12-11 run11 — fresh Original V2 runtime, rights and source-candidate recheck

This is a documentation-only update on the existing continuity PR branch. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update or merge was performed.

### Exact main runtime evidence

- Original Forward-Only [run #48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080), main SHA above, completed SUCCESS at 2026-12-11 01:24:44 UTC. Its log reports `forecasts_created=0`, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `supabase_writes=0`, and `paid_provider_calls=0`. It verified 3,800 historical results and 10 pre-prospective source files. The run output artifact is #16476625106, SHA-256 `ab73dfcd91992fb6427b7d957a6a0e4aa5fe65f80d72fc5e8d268a4ab1157c9e`.
- Current-Form Forward-Only [run #48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516), same main SHA, completed SUCCESS at 2026-12-11 01:34:02 UTC. Its log reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `production_or_supabase_writes=0`, and `paid_provider_calls=0`. The source parent is run #48651440677, artifact #16458926010, with 140 current-season history rows and 3,940 total historical rows. The forward output artifact is #16477350413, SHA-256 `4662962e628eaa7d0c10edc881e956f1c1d9e95c3dff04a0eb6ab04d27f957b5`.
- Current-Form Source Capture [run #48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677) completed SUCCESS at 2026-12-10 21:27:57 UTC. This was an actual main-branch source capture; its rights remain unapproved by the project rights manifest. Do not treat workflow success as source authorization.
- Free Real-Quote Diagnostic [run #48662895184](https://github.com/MaksimBlud/football-ai/actions/runs/48662895184) completed SUCCESS, but the Original Forward log shows zero quotes and zero forecasts. No paid quota was used.

### Unchanged pre-match-only Supabase check

A fresh read-only aggregate over `public.odds_snapshots` selected only league and timestamp metadata; it did not select odds, probabilities, results, or settlement.

Strict predicate: `snapshot_time_utc < created_at AND created_at < commence_time_utc`.

- Total snapshots: 3,966.
- Strict pre-match snapshots: 3,915.
- Distinct strict pre-match events: 327.
- Future events with a strict pre-match quote: 0.
- Latest strict Serie A snapshot: 2026-10-13 14:48:53 UTC.

No protected 2026/27 outcome rows were queried. No Supabase write or DDL occurred.

### Main workflow rights blocker

Main file `.github/workflows/serie-a-v2-current-form-source-capture.yml` has blob SHA `9722416862b42d55ff7181003353c39620f23cf2`. It still has cron `50 5 * * *`, job-wide `SUPABASE_URL` / `SUPABASE_KEY` secrets, and no explicit `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`. Its existing schedule was not changed in this run.

Root default-deny PR [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-draft, mergeable, and unmerged. Exact HEAD: `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; exact pull-request checks: 8/8 SUCCESS. It remains the manual safety handoff before the next scheduled source-capture trigger. No automatic merge is permitted.

### New free-source candidate audit

New Draft PR [#1157](https://github.com/MaksimBlud/football-ai/pull/1157), HEAD `7663caec638aba196d9c2b6cd24fa23cd84c67aa`, adds a documentation-only Sports Data Vault candidate audit. Exact PR checks: 7/7 SUCCESS; branch-push audit: 1/1 SUCCESS.

The official pages show a free Football sample limited to seven days (9.9 MB), while the full 2026/27 season file is paid (US$19 single season; US$10/month; US$99 full archive). The page claims single-user research use and prohibits redistribution/public re-hosting. The Terms explicitly license purchased files for internal research and say the dataset is not affiliated with or licensed by upstream sources such as Livescore. Free-sample repeat access, its specific licence scope, automated capture, durable private retention, internal AI/ML inference, upstream rights, and exact Serie A field coverage remain unverified. Decision: HOLD. No sample or dataset was downloaded.

### Exact open V2 PR checks

- #1119 root default-deny: 8/8 PR checks SUCCESS; open and unmerged.
- #1154 source-job provenance: 2/2 PR-event checks and 4/4 push-event checks SUCCESS (6 total); Draft, child of #1144.
- #1156 direct-helper main guards: 3/3 PR-event checks and 3/3 push-event checks SUCCESS (6 total); Draft, child of #1154.
- #1157 Sports Data Vault source audit: 7/7 PR checks SUCCESS and 1/1 push audit SUCCESS; Draft, independent documentation-only branch from main.
- #1121 continuity refresh before this update: 7/7 PR-event checks SUCCESS on prior HEAD `d64f594c93bef2d29bb9ee579e9a34f9c281d869`; this new documentation commit requires fresh exact-head CI.

### Frozen V2 state

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features; 20×2 weights; `active_lambda=0` market; `shadow_residual_lambda=1` research-only. The latest main forward runs created zero eligible prospective forecasts, so the preregistered 30-primary-completed-forecast outcome gate remains closed. No independent Brier/LogLoss comparison exists and no superiority claim is supported.

No legacy XGBoost revival, model refit, threshold tuning, candidate/production `.pkl` change, paid The Odds API call, betting, Supabase write/DDL, protected outcome read, schedule change, other-agent setting change, or main update occurred.


## 2026-12-11 06:47 UTC — fresh main, scheduled V2 workflow and pre-match quote recheck

This checkpoint continues only the original frozen `MARKET_ANCHOR_1X2_V2`. Main and the frozen model contract were read again before examining open PRs and current runtime evidence. Only pre-match odds timestamps and non-outcome source/run metadata were queried. No result, score, settlement, or protected 2026/27 target-outcome fields were selected.

### Fresh main and frozen candidate identity

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This update is on the existing continuity PR branch only.
- Main source-capture workflow `.github/workflows/serie-a-v2-current-form-source-capture.yml` remains blob `9722416862b42d55ff7181003353c39620f23cf2`, active, with cron `50 5 * * *`, job-wide Supabase credentials, and no explicit `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`.
- At 2026-12-11 06:47 UTC, no 2026-12-11 05:50 scheduled Current-Form Source Capture run was visible in the latest main Actions run history. The latest observed main source-capture run remains [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677), completed 2026-12-10 21:27:57 UTC. This is an absence-of-run observation, not an explanation for why GitHub did not start it. Do not assume a new archive exists.
- Original frozen candidate file `research/models/market_anchor_v2_serie_a_frozen_candidate.json` remains blob `ac1303f6b096664983fbf52443bd0a381b23ba21`, candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate false.
- The original shared feature builder `historical_football_signal_lab.py` remains Git blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, matching the frozen V2 manifest's pinned builder SHA. No candidate, feature, weight, scaler/imputer, lambda, training data, or production `.pkl` changed.

### Latest actual original-V2 runtime

- Original Forward-Only [run #48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080) on main completed SUCCESS. Its exact log counters: `forecasts_created=0`, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `paid_provider_calls=0`, `supabase_writes=0`. It verified 3,800 historical results, 10 pre-prospective source files and source archive SHA; mode `SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET`.
- Current-Form Forward-Only [run #48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516) on the same main SHA completed SUCCESS. It verified candidate SHA, source artifact #16458926010 and ZIP SHA-256 `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43626618ffc90d0ce2d`; 10 old-season files / 3,940 historical rows / 140 current-season rows; parent source run #48651440677 completed before the archive and quote checks. However, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, `production_or_supabase_writes=0`. No forecast was produced.
- The 140 current-season archived rows versus 143 later metadata-only fixture identities remain unreconciled. The archive remains quarantined and was not opened. A successful source-parent/ZIP chronology check does not resolve source rights or the identity-set discrepancy.

### Fresh Supabase pre-match-only odds check

A read-only aggregate over only `public.odds_snapshots` timestamp and event-identity fields was run at 2026-12-11 06:47 UTC. No odds/probabilities, results, scores, settlement fields or target outcomes were selected.

Strict chronology: `snapshot_time_utc < created_at AND created_at < commence_time_utc`.

- Total snapshots: **3,966**.
- Strict pre-match snapshots: **3,915**.
- Rows with kickoff still in the future: **0**.
- Future events with a strict pre-kickoff quote: **0**.
- Latest stored snapshot: **2026-10-13 14:48:53.042620 UTC**.
- Latest stored row creation: **2026-10-13 14:48:53.157404 UTC**.

There is still no fresh saved quote for a future original-V2 prospective shadow. The 30-primary-completed-forecast outcome gate remains **0/30 and CLOSED**. No target outcomes were read.

### Open safeguards and exact-head checks

- Preferred root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains Open, non-Draft, mergeable, and unmerged at HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; its eight exact pull-request workflow runs completed SUCCESS. HUMAN-MERGE only. Main source capture remains live-enabled until this root is manually merged.
- Source-job provenance [#1154](https://github.com/MaksimBlud/football-ai/pull/1154) remains Draft at `6b4407c010125b0f162be208a4652de71f25113f`, based on #1144; the exact-head PR/push checks recorded previously are successful.
- Direct source-helper canonical-main guards [#1156](https://github.com/MaksimBlud/football-ai/pull/1156) remain Draft at `fa8d0ecadae75777ae063e8e037428f0765740f9`; the current GitHub commit-run lookup shows 3/3 pull-request workflows SUCCESS. Its branch-push checks are separately recorded in the existing continuity entry.
- Sports Data Vault rights/coverage audit [#1157](https://github.com/MaksimBlud/football-ai/pull/1157) remains Draft at `7663caec638aba196d9c2b6cd24fa23cd84c67aa`; 7/7 pull-request workflows and 1/1 source-audit push workflow SUCCESS. Decision remains HOLD: no free-sample download or automated source access is authorized by this audit.
- This continuity update is on the existing #1121 branch, not main. Its new exact HEAD must receive fresh CI before any human merge.

### Separate Supabase security advisory

The current Supabase table inventory still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. This is a critical exposure warning. No DDL or policy change was made; enabling RLS without suitable policies may block existing application access. The `public.odds_snapshots` table used for the pre-match-only aggregate has RLS enabled.

No main update/merge, Supabase write/DDL, paid request, protected outcome read, model refit, threshold tuning, promotion, schedule change, production `.pkl` change, or other-agent configuration change occurred in this checkpoint.


## 2026-12-11 07:53 UTC — exact-head CI refresh and metadata-only reconciliation

This checkpoint is limited to the original frozen `MARKET_ANCHOR_1X2_V2`. Main was re-read first. All Supabase queries below selected only pre-match quote timestamps or fixture identity metadata; no odds/probabilities, scores, results, settlement fields, or prospective target-outcome rows were selected.

### Fresh main, frozen contract, and scheduled workflow state

- Main HEAD remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains the older 2026-10-18 checkpoint. This update is confined to the existing #1121 documentation branch.
- Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED. Original builder blob remains `401b3a0893371bfa4a488ec92a4a54af2678c8f7`.
- Main current-form source-capture workflow remains active at blob `9722416862b42d55ff7181003353c39620f23cf2`, with cron `50 5 * * *`, job-wide Supabase credentials, and no explicit `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`.
- The latest scheduled main run inventory through 2026-12-11 07:53 UTC contains no new Current-Form Source Capture run after #48651440677 (completed 2026-12-10 21:27:57 UTC). This is only an absence-of-run observation; it does not explain GitHub scheduling behavior. No workflow was dispatched and no schedule was edited.

### Actual Original V2 runtime and source provenance

- Original Forward-Only [#48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080) completed SUCCESS on main at 2026-12-11 01:24:44 UTC. Its exact job log reports 71 tests passed, 3,800 verified historical results, 10 pre-prospective source files, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, zero paid calls and zero Supabase writes.
- The Original Forward output artifact is #16476625106; ZIP SHA-256 `ab73dfcd91992fb6427b7d957a6a0e4aa5fe65f80d72fc5e8d268a4ab1157c9e`. Its source attestation verified prior Free Real-Quote Diagnostic artifact #16464541841, SHA-256 `cb7ed77382fb754902688a20cf4bfcdeac01fa5fe89bb78f915f5854f856f0f3`, from successful parent run #48662895184, with the original candidate SHA and 10 historical files. This verifies archive identity/provenance; because no quote was present, it does not establish an admitted source-before-quote event.
- Current-Form Source Capture [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677) completed SUCCESS at 2026-12-10 21:27:57 UTC: 19 tests passed, 140 canonical prior-day current-season events, 10 old-season files, 11 files total, zero paid calls and zero Supabase writes. Artifact #16458926010 has ZIP SHA-256 `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43626618ffc90d0ce2d`. The current-season source archive remains quarantined because provider authorization and public-artifact/private-retention requirements are unresolved; do not open or reuse it.
- Current-Form Forward-Only [#48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516) completed SUCCESS at 2026-12-11 01:34:02 UTC: 53 tests passed; the parent source run and artifact SHA were verified, with 140 current-season rows and 3,940 total historical rows. Its log reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, zero paid calls and zero production/Supabase writes. No forecast was produced.
- Free Real-Quote Diagnostic [#48662895184](https://github.com/MaksimBlud/football-ai/actions/runs/48662895184) completed SUCCESS with 53 tests passed and 3,800 historical rows. Its report says zero rows with all 19 observed features, zero all-median-imputed rows, zero quotes whose source was observed after the quote, no frozen-cohort eligibility, and zero Supabase writes. It is not a forecast or quality result.

### Read-only Supabase pre-match and identity checks

- `public.odds_snapshots`: 3,966 total rows; 3,915 satisfy strict chronology `snapshot_time_utc < created_at < commence_time_utc`; 327 distinct events have a strictly pre-match snapshot; zero future events have one. Latest strict pre-match snapshot time is 2026-10-13 14:48:53.042620 UTC. No odds or probabilities were selected.
- Independently reconciled the current-form 140-versus-143 count using only `match_date, home_team, away_team` from `public.league_finished_results` for Serie A 2026/27. Result: 143 raw metadata rows / 143 raw identities; 140 canonical identities after the already-frozen V2-local alias `Atalanta BC → Atalanta`; three alias duplicate rows. This resolves the apparent count discrepancy and agrees with the 140 feature-input gate. No score, goal, result, or settlement column was queried.
- The 140-event feature-input gate is distinct from the prospective target-outcome evaluation gate, which remains CLOSED at 0/30. No target-outcome evaluation query was run.

### Exact open-PR state

- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, open, non-Draft, mergeable, 9/9 exact-head check-runs SUCCESS. It gates all six V2 source/forward/recovery entrypoints, removes job-wide credentials, gates live steps and artifact uploads, pins Actions and preserves existing cron strings. HUMAN-MERGE only; do not merge overlapping root #1130 as a second root.
- Direct source-helper guards [#1156](https://github.com/MaksimBlud/football-ai/pull/1156): exact HEAD `fa8d0ecadae75777ae063e8e037428f0765740f9`, Draft child of #1154, 7/7 exact-head check-runs SUCCESS. Its current-form source/forward checks ran with `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false` on the research branch and executed offline tests (102, 215 and 464 passed in the corresponding jobs); no live source request or Supabase operation was performed by these checks.
- Sports Data Vault audit [#1157](https://github.com/MaksimBlud/football-ai/pull/1157): exact HEAD `7663caec638aba196d9c2b6cd24fa23cd84c67aa`, Draft, 8/8 exact-head check-runs SUCCESS. Decision remains HOLD; no free sample or dataset was downloaded and no integration is authorized.
- This continuity PR #1121 was at HEAD `db43baaf62f2785e019861ea97d44cf33500c9b5` with 9/9 exact-head check-runs SUCCESS before this appended checkpoint. The new documentation commit requires a fresh exact-head CI run; do not inherit the previous result.

### Remaining blockers and scientific status

- Main still contains a scheduled current-form source-capture workflow with live credentials and no default-deny flag. Root #1119 is the human-reviewed hold; it has not been merged. The current-form source script still writes the full raw current-season CSV into its public Actions artifact. Stacked #1143/#1144 propose prefix-first parsing and a filtered prior-day archive with separate raw-response/filtered-CSV hashes, but remain unmerged; the unfiltered artifact remains quarantined.
- Football-Data automated capture/inference authorization remains unproven/denied by the project rights manifest. Sports Data Vault, Big Balls, 5DollarFootballAPI, PitchAPI and other reviewed free candidates remain HOLD for unresolved plan entitlement, upstream rights, per-fixture completeness, exact 19-feature semantics and/or first-observed/correction timestamps. No provider request or download was made.
- The RLS inventory still warns that `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger` have RLS disabled. No DDL or policy change was made; enabling RLS without appropriate policies could block application access. `public.odds_snapshots` has RLS enabled.
- Prospective eligible forecasts remain 0/30. Independent Brier/LogLoss versus the de-vigged market and frozen incumbent are not calculable; no V2 superiority claim is supported.

No merge or main update, no Supabase write/DDL, no paid provider call, no protected target-outcome evaluation read, no model refit, threshold tuning, promotion, production `.pkl` change, schedule change, or other-agent configuration change occurred in this checkpoint.


## 2026-12-11 09:56 UTC — all-league pre-match quote audit and exact V2 PR checks

This checkpoint is restricted to the original `MARKET_ANCHOR_1X2_V2`; all database reads below are metadata/quote-only and no target outcomes were selected.

### Fresh main and live workflow state

- Canonical main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` still ends at the 2026-10-18 checkpoint. This update is on the existing documentation PR branch only.
- Original Forward-Only scheduled run [#48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080) completed SUCCESS on that exact main at 2026-12-11 01:24:44 UTC.
- Current-Form Forward-Only scheduled run [#48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516) completed SUCCESS on that exact main at 2026-12-11 01:34:02 UTC.
- Free Real-Quote Diagnostic [#48662895184](https://github.com/MaksimBlud/football-ai/actions/runs/48662895184) completed SUCCESS on 2026-12-10 22:29:30 UTC.
- Latest observed scheduled Current-Form Source Capture is [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677), 2026-12-10 21:26:57 UTC. The schedule-event run listing contains no 2026-12-11 scheduled source-capture run. Do not infer a cause.
- On PR #1156 exact HEAD, source workflow PR run [#48710322017](https://github.com/MaksimBlud/football-ai/actions/runs/48710322017) completed SUCCESS, but the live-rights, source-download, and artifact-upload steps were explicitly SKIPPED; this was offline guard validation, not a live capture.

### Read-only Supabase pre-match snapshot audit

One aggregate SELECT on `public.odds_snapshots` read only league, event identity, snapshot/created/kickoff timestamps. Strict validity remained:

`snapshot_time_utc < created_at < commence_time_utc`.

| League | Snapshot rows | Strict pre-match rows | Latest strict snapshot (UTC date) |
|---|---:|---:|---|
| Bundesliga | 404 | 394 | 2026-09-11 |
| EPL | 1,151 | 1,135 | 2026-10-09 |
| Eredivisie | 412 | 410 | 2026-09-11 |
| La Liga | 806 | 798 | 2026-09-11 |
| Ligue 1 | 394 | 387 | 2026-09-11 |
| Primeira Liga | 9 | 9 | 2026-09-11 |
| RPL | 156 | 153 | 2026-09-05 |
| Serie A | 625 | 620 | 2026-10-13 |
| Turkey Super Lig | 9 | 9 | 2026-09-11 |
| **Total** | **3,966** | **3,915** | — |

The query found **0 future events with a strict pre-match quote** across all nine leagues. It did not select scores, results, settlement, or post-kickoff fields. The Serie A count independently remains 625/620, with latest strict snapshot 2026-10-13 14:48:53.042620 UTC.

### Exact-head PR checks and merge boundary

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, **8/8 SUCCESS**, open and unmerged. Main still has the live-capable workflow configuration; the default-deny root remains a HUMAN-MERGE blocker.
- [#1156](https://github.com/MaksimBlud/football-ai/pull/1156): exact HEAD `fa8d0ecadae75777ae063e8e037428f0765740f9`, **7/7 SUCCESS**, Draft; its source/forward live steps were skipped in PR validation.
- [#1158](https://github.com/MaksimBlud/football-ai/pull/1158): exact HEAD `76919b767d0887176e37c9b0d1fd4064def22a8a`, **2/2 SUCCESS** (Python 3.11 and 3.12; 19 offline tests per job), Draft, stacked on #1120.
- Existing documentation PR [#1121](https://github.com/MaksimBlud/football-ai/pull/1121) before this append had exact HEAD `3775a12d71cf034ba5a13214000fb20fcc029dfd`, **9/9 SUCCESS**. This append creates a new HEAD and requires fresh exact-head CI; the prior 9/9 does not validate the new commit.

### Frozen and scientific status

The candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, original 19-feature order and 20×2 weights unchanged, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED. No new admissible prospective V2 forecasts or quotes were observed; target-outcome gate remains **0/30**. No Brier/LogLoss comparison or market-superiority claim is available.

No source capture, provider request, quote write, Supabase write/DDL, production `.pkl` modification, model refit, threshold change, or merge occurred in this checkpoint.


## 2026-12-11 10:02 UTC — main source artifact quarantine and filtered-archive correction

### Actual main source-capture artifact and privacy correction

- Main scheduled Source Capture [run #48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677) completed SUCCESS. Its sole job completed the live `Capture frozen historical seasons plus gated current-form source` step and the artifact upload step.
- GitHub reports artifact **#16458926010**, name `serie-a-v2-current-form-source-capture`, size **443,069 bytes**, created 2026-12-10 21:27:53 UTC. Artifact bytes were **not downloaded or opened** in this checkpoint.
- Exact main source-capture script blob is `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. Static code inspection shows `validate_current_season_csv(raw, ...)` creates the prior-day completed `current_rows` frame, but the main writer then executes `current_path.write_bytes(raw)`. Therefore the public Actions artifact stores the complete upstream current-season response rather than only the validated prior-day rows. This is a code-path finding; no claim is made about the unopened artifact's row contents.
- This is a real data-minimization/provenance defect: excluded same-day/incomplete/future fixture rows remain in the uploaded archive even though the feature frame excludes them. Keep artifact #16458926010 quarantined; do not treat it as a clean filtered archive or use it to create forecasts.

### Existing correction — do not duplicate

- [PR #1144](https://github.com/MaksimBlud/football-ai/pull/1144), exact HEAD `c7a993541602b3af968eb80adcca5fc7bd715020`, changes the archive writer to serialize only the validated prior-day `current_rows`. It stores the raw upstream response SHA-256 and byte length separately from the filtered archived-CSV SHA-256 and row count. The forward reader verifies both digests, exact row accounting and explicit privacy flags, and rejects any same-day/future/incomplete row reintroduced into the archived CSV even if ZIP and CSV digests are recomputed. Its exact-head CI is **3/3 SUCCESS**.
- This correction is already in the dependency ancestry of [PR #1156](https://github.com/MaksimBlud/football-ai/pull/1156), whose exact HEAD `fa8d0ecadae75777ae063e8e037428f0765740f9` has **7/7 SUCCESS**. PR #1156 remains Draft and stacked; none of this is on main.
- Main therefore remains exposed until the root default-deny [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) is manually merged, and the filtered archive correction remains unavailable on main until its full source-rights dependency chain is reviewed and merged in order.

No artifact bytes, target outcomes, scores or settlements were opened. No new source capture, provider request, quote read, Supabase write/DDL, model inference, production `.pkl` change, model/weight/feature change, or merge occurred.


## 2026-12-11 10:08 UTC — historical-source redirect guard PR

### New independent source-provenance hardening

- Created Draft [PR #1159](https://github.com/MaksimBlud/football-ai/pull/1159), stacked on #1156. Exact head: `45823fdf76b6cb84ae2df3cc499365c062403ceb`; exact base: `fa8d0ecadae75777ae063e8e037428f0765740f9`.
- Finding: the shared historical Football-Data fetcher used default redirect-following behavior and checked HTTP 200, but did not require the final response URL to equal the configured HTTPS CSV URL. This affected the ten frozen historical CSV requests used by original source capture and by current-form lagged-history capture. The current-season URL already had an exact URL check.
- Change: historical requests now set `allow_redirects=False` and fail closed unless `response.url == expected_url`, before reading the body, hashing, or writing the archive. Synthetic regressions cover HTTP downgrade, cross-host redirect, changed path, and prove no source file is written on mismatch.
- Exact-head push run [#48760508680](https://github.com/MaksimBlud/football-ai/actions/runs/48760508680): **SUCCESS**; 366 V2/source tests and 52 provider-rights/preflight tests passed; production `.pkl` diff guard passed.
- Exact-head PR run [#48760516929](https://github.com/MaksimBlud/football-ai/actions/runs/48760516929): **SUCCESS** on the same head; runtime, synthetic V2 tests, offline-only rights preflight, and production `.pkl` guard all passed.
- The first attempt on stale head `a4b623bd20d2f4ee1633c18e4a8309020ba9c650` found one test-double signature mismatch (365 passed, 1 failed). The fake was corrected to accept and assert `allow_redirects=False`; no production code was weakened. Both final exact-head runs above are green.
- PR #1159 remains Draft and mergeable, but it is a child of #1156 and must not be merged ahead of its source-rights dependency chain. It is not on main.

No live source request was made by this PR's CI. No Supabase access/write/DDL, quote read, target-outcome read, paid provider request, model inference/training, production `.pkl` change, model/feature/weight/contract change, or merge occurred.


## 2026-12-11 11:51 UTC — DataWorld Sports source candidate HOLD

### New public-source audit

- Reviewed only the official [DataWorld homepage](https://sports.data-world.app/), [sample description](https://sports.data-world.app/sample), [pricing/schema page](https://sports.data-world.app/pricing), and [terms](https://sports.data-world.app/terms), last updated 2026-12-09. No sample or paid dataset was downloaded; no account, licence key, provider API, or purchase was used.
- The public schema has a plausible structural mapping to the unchanged V2 families: match goals/points in `matches.csv` / `team_matches.csv`, and corners/cards in `team_stats.csv`. The public page lists shots, corners, fouls, yellow/red cards, saves and other team statistics. This is schema-level fit only; per-fixture completeness and exact original 19-feature field-definition parity are unverified.
- The free sample is described as the newest days of each dataset in the same format as paid files, but its exact date span and automated capture/private retention/model-use licence are not explicit on the reviewed pages. It is not proven to contain the complete last-5/last-10 rolling history for every club.
- The only listed football purchase is a 2026/27 snapshot for **US$12**. Terms say the files are as built on the purchase day; later matches are not included and a newer build requires another purchase. This is not a free continuous source. No purchase was made.
- Purchased-file terms permit research, analysis and the buyer's own models, including internal business models, but are personal and non-transferable; reselling, republishing, sharing the files and building a competing data product are prohibited. Public terms do not name upstream football providers and state DataWorld is not affiliated with or licensed by leagues, clubs, federations or data providers. Public-output scope remains unresolved.
- No per-record first-observed/correction timestamps or public SHA manifest were verified. A future authorized local capture would still need its own exact source bytes, capture timestamp and SHA-256 before quote admission.
- Decision: `HOLD_NO_FREE_CONTINUOUS_SOURCE_AUTHORIZED`. No source integration, capture, feature calculation or inference is authorized by this screen.

### Exact frozen and safety boundary

The candidate SHA, 19-feature order, 20×2 weights, scaler/imputer, training fingerprint, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate and 30-primary-completed-event target-outcome gate remain unchanged. No source sample, paid data, score/result row, Supabase record, quote, inference, or production artifact was accessed or changed.



## 2026-12-11 11:51 UTC — scheduled V2 workflow and merge-protection audit

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. The three V2 workflows are still reported by GitHub as `active`; their main YAML schedules are Source Capture `50 5 * * *`, Original Forward `8 8 * * *`, and Current-Form Forward `18 8 * * *` (UTC).
- Read the latest three pages of repository Actions runs and filtered by exact workflow path and `event`. The latest observed scheduled Source Capture remains [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677), 2026-12-10 21:26:57 UTC. The latest observed scheduled Original Forward remains [#48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080), 2026-12-11 01:24:44 UTC. The latest observed scheduled Current-Form Forward remains [#48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516), 2026-12-11 01:34:02 UTC. No later `event=schedule` run for these three workflow paths was present in the checked run pages as of 11:51 UTC; no cause is inferred.
- The 2026-12-11 04:03 Source Capture run [#48710322017](https://github.com/MaksimBlud/football-ai/actions/runs/48710322017) is a `pull_request` validation on #1156, not a scheduled live capture; its live source/artifact steps were skipped. The related Current-Form Forward run [#48710398555](https://github.com/MaksimBlud/football-ai/actions/runs/48710398555) is a `workflow_run` event and was skipped. Do not count either as new prospective data capture.
- GitHub reports `protected=false` for main. Thus HUMAN-MERGE is not enforced by branch protection/required checks at the GitHub branch level. No repository settings were changed; the manual merge boundary remains mandatory.
- Root default-deny [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, unmerged, and mergeable at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; 9/9 exact-head checks remain SUCCESS. Main therefore still contains the prior live-capable workflow configuration until the user performs the manual merge.



## 2026-12-11 13:53 UTC — latest main V2 runtime and pre-match recheck

This checkpoint is restricted to the unchanged original `MARKET_ANCHOR_1X2_V2`. It rechecks current main, scheduled V2 runs, exact-head PR validation and pre-match-only Supabase chronology. No protected target-outcome fields were queried.

### Fresh main and continuity state

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its top-level V2 checkpoint is still 2026-10-18. This PR branch carries the newer December continuity addenda, including the 2026-12-11 11:51 UTC DataWorld HOLD audit.
- This is a read-only audit of current main and existing PR branches. No workflow was dispatched and no branch protection, cron or other agent setting was changed.

### Latest V2 scheduled runs on current main

A fresh GitHub Actions schedule-event query for exact main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae` returned these latest V2 scheduled runs:

- Original Forward-Only: [#48689911080](https://github.com/MaksimBlud/football-ai/actions/runs/48689911080) — SUCCESS; exact job and all steps completed.
- Current-Form Forward-Only: [#48691188516](https://github.com/MaksimBlud/football-ai/actions/runs/48691188516) — SUCCESS; exact job and all steps completed.
- Free Real-Quote Diagnostic: [#48662895184](https://github.com/MaksimBlud/football-ai/actions/runs/48662895184) — SUCCESS; exact job and all steps completed.
- Current-Form Source Capture: [#48651440677](https://github.com/MaksimBlud/football-ai/actions/runs/48651440677) — SUCCESS; exact job and all steps completed.

No later V2 scheduled run appeared in the schedule-event result for this main SHA. This is an absence-of-newer-run observation, not proof that the workflows are disabled; all four workflow definitions remain active.

### Actual forward/source results

- Original Forward #48689911080: 71 tests passed; 3,800 verified historical results and 10 pre-prospective source files; source archive SHA verified. `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`; no paid calls or Supabase writes. Output artifact #16476625106 SHA-256 `ab73dfcd91992fb6427b7d957a6a0e4aa5fe65f80d72fc5e8d268a4ab1157c9e`.
- Current-Form Forward #48691188516: 53 tests passed; 140 current-season history rows and 3,940 total history rows. It verified source parent #48651440677 and source artifact #16458926010, SHA-256 `7e8a8ae278350f84bdf646315b3e31d465ba7a4edca5e43626618ffc90d0ce2d`. `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`; no paid calls or writes. Output artifact #16477350413 SHA-256 `4662962e628eaa7d0c10edc881e956f1c1d9e95c3dff04a0eb6ab04d27f957b5`.
- Current-Form Source Capture #48651440677: 19 tests passed; 140 prior-day rows, 10 historical CSVs and 11 files total. Artifact #16458926010 is 443,069 bytes with the SHA above. Its bytes remain quarantined and unopened because provider authorization and private-retention rights are unresolved.
- Free Real-Quote Diagnostic #48662895184: workflow/job steps completed successfully; its success is operational only and does not create prospective quotes or validate model quality.

### Pre-match-only Supabase recheck

One aggregate read-only SELECT used only `league`, `snapshot_time_utc`, `created_at`, `commence_time_utc` and `event_id` from `public.odds_snapshots`. No odds/probability, score, result or settlement columns were selected.

- All nine leagues: **3,966** snapshots; **3,915** satisfy `snapshot_time_utc < created_at < commence_time_utc`; **327** distinct strictly pre-match event IDs; **0** future events with a strict pre-match quote.
- Serie A: **625** snapshots; **620** strict pre-match; **63** event IDs; **0** future strict pre-match quotes.
- Latest strict Serie A snapshot remains **2026-10-13 14:48:53 UTC**.

The market-quote blocker is unchanged: no current future quote can be paired with an independently archived source.

### Exact-head PR and dependency recheck

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119): exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; eight exact-head PR workflow runs returned, all SUCCESS. Open, non-Draft and mergeable; still the root HUMAN-MERGE blocker.
- [#1120](https://github.com/MaksimBlud/football-ai/pull/1120): exact HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`; its exact-head shadow-validation run #47712704580 SUCCESS. Draft/open, stacked on #1119.
- [#1121](https://github.com/MaksimBlud/football-ai/pull/1121): exact HEAD before this documentation commit `b4c5f441e6e2151117fc49fa7035cc2753021725`; the current PR query returned seven exact-head PR workflow runs, all SUCCESS. Open/unmerged; this addendum is documentation-only.
- [#1128](https://github.com/MaksimBlud/football-ai/pull/1128): exact-head source-first push validation #47917724655 SUCCESS; still Draft/open and stacked on #1127.
- [#1129](https://github.com/MaksimBlud/football-ai/pull/1129): exact-head prospective shadow validation #48078027829 SUCCESS; still Draft/open and stacked on #1128.
- [#1144](https://github.com/MaksimBlud/football-ai/pull/1144): its two exact-head PR workflow runs #48297304172 and #48297304114 SUCCESS; still Draft/open in the filtered-archive ancestry.
- [#1154](https://github.com/MaksimBlud/football-ai/pull/1154): four exact-head push workflows and two exact-head PR workflows returned, all SUCCESS; still Draft/open.
- [#1156](https://github.com/MaksimBlud/football-ai/pull/1156): three exact-head PR workflows returned, all SUCCESS; still Draft/open.
- [#1157](https://github.com/MaksimBlud/football-ai/pull/1157): seven exact-head PR workflows returned, all SUCCESS; Sports Data Vault remains HOLD, not integrated.
- [#1158](https://github.com/MaksimBlud/football-ai/pull/1158): exact-head branch-push run #48750823376 SUCCESS; both Python 3.11/3.12 matrix jobs passed 19 tests, compile and production `.pkl` guard. Still Draft/open; required order #1119 → #1120 → #1158.
- [#1159](https://github.com/MaksimBlud/football-ai/pull/1159): exact-head push #48760508680 and PR #48760516929 both SUCCESS. The change rejects redirected historical-source responses before reading/hashing/writing bytes. Still Draft/open and stacked on #1156.

No PR was merged. The root live-workflow hold remains unmerged; the provider-rights manifest still denies automated capture, inference and training, with authorization null. The raw current-form artifact remains quarantined.

### Binding model/evaluation state

The original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED and prospective target-outcome gate **0/30**. No Brier/LogLoss comparison is available and no V2-over-market claim is made.

No model/feature/weight/threshold/contract change, production `.pkl` change, Supabase write/DDL, paid API request, target-outcome read, workflow dispatch, merge, main update or schedule/other-agent change occurred.


## 2026-12-11 14:50 UTC — exact-head current-form redirect regression and pre-match checkpoint

### Main and frozen candidate

- Fresh canonical main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` blob: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Frozen candidate blob: `ac1303f6b096664983fbf52443bd0a381b23ba21`; artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Original feature builder blob remains `401b3a0893371bfa4a488ec92a4a54af2678c8f7`; 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED.
- No feature, weight, scaler, imputer, threshold, candidate, training fingerprint, production `.pkl`, or model contract changed.

### Main workflow and raw-archive blocker

Fresh reads of the exact main workflows confirm:
- Original Forward cron remains `8 8 * * *`; its only `workflow_run` source is the existing Serie A Odds Snapshots workflow and its job condition requires a successful main `workflow_dispatch` event. This run did not invoke any paid provider.
- Current-Form Forward cron remains `18 8 * * *`.
- Current-Form Source Capture cron remains `50 5 * * *`.
- No schedule was changed.

Main current-form source writer blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still contains `current_path.write_bytes(raw)` at line 202. Thus the main writer archives the full upstream response rather than only the validated prior-day frame. Keep the existing source artifact quarantined. PR #1144 contains the filtered-archive correction, but it is not on main.

The last actual main scheduled runs remain:
- Source Capture #48651440677, 2026-12-10 21:26:57 UTC — SUCCESS; capture and artifact-upload steps actually completed.
- Original Forward #48689911080, 2026-12-11 01:24:44 UTC — SUCCESS; attestation and forward preview steps completed.
- Current-Form Forward #48691188516, 2026-12-11 01:34:02 UTC — SUCCESS; forward and archive steps completed.

No later V2 scheduled run appeared in the checked schedule-event results for main SHA `84c9f61e...`. All workflow definitions remain active; absence of a later run does not prove they are disabled. The root default-deny hold #1119 is still open/unmerged, so do not trigger any live V2 source/forward path while rights remain unresolved.

### New exact-head PR #1160

[PR #1160](https://github.com/MaksimBlud/football-ai/pull/1160) is a Draft child of #1159. A duplicate parent-branch allowlist entry in its offline validation workflow was removed without changing test behavior.

- Final exact HEAD: `4f3f5c21e41f9625259b0af1d4e569a48d946f4c`.
- Push #48806943344 — SUCCESS: 371 original V2/source tests and 52 provider-rights/preflight tests passed; production `.pkl` diff guard passed.
- PR shadow validation #48806953010 — SUCCESS: 12 frozen candidate/runtime tests passed; production model artifact guard passed.
- PR current-form source workflow #48806953051 — SUCCESS: 107 source-capture tests passed. Rights/private-storage, download-budget, source-capture, and archive-upload steps were SKIPPED; no live source request or artifact upload occurred in this PR run.
- The allowlist now contains one entry for the exact #1159 parent branch.

### Open dependency chain status

- #1119 root default-deny live-workflow hold: HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; 8/8 exact-head PR workflow runs SUCCESS; open, non-Draft, mergeable; HUMAN-MERGE blocker.
- #1121 continuity/source-audit PR: HEAD before this addendum `52d34997f107488b6b8a4f7eb652dbadc462d7cf`; 7/7 exact-head PR validation and 2/2 dedicated source-audit push runs SUCCESS; open/unmerged.
- #1154 source-job completion provenance: HEAD `6b4407c010125b0f162be208a4652de71f25113f`; 4 push and 2 PR exact-head runs SUCCESS; Draft/open.
- #1156 canonical-main direct-helper guards: HEAD `fa8d0ecadae75777ae063e8e037428f0765740f9`; 3 push and 3 PR exact-head runs SUCCESS; Draft/open.
- #1159 historical source response-origin guard: HEAD `45823fdf76b6cb84ae2df3cc499365c062403ceb`; push and PR exact-head runs SUCCESS; Draft/open.
- #1160 current-form response-origin regressions: exact-head 3/3 workflow runs SUCCESS; Draft/open, stacked on #1159.
- #1144 filtered current-form archive and its ancestors remain unmerged; do not merge children out of order.

### Pre-match-only Supabase checkpoint

One aggregate read-only query selected only league, event identity, snapshot/created/kickoff timestamps from `public.odds_snapshots`. No odds, score, result, settlement, or target-outcome fields were selected.

| League | Snapshots | Strict pre-match | Events | Future strict-quote events |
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

Strict chronology remains `snapshot_time_utc < created_at < commence_time_utc`. Latest strict Serie A quote remains 2026-10-13 14:48:53 UTC. There are no future events with an eligible quote.

### Binding evaluation status and safety

The prospective target-outcome evaluation gate remains **0/30**. No protected 2026/27 outcome was read. Brier Score and LogLoss are not available; no V2-over-market superiority claim is supported. Provider-issued automated source-capture, retention, inference and AI-training rights remain unresolved/unauthorized. No paid request, Supabase write/DDL, workflow dispatch, PR merge, main change, production artifact change, schedule change, or other-agent setting change occurred in this cycle.

## 2026-12-12 — persisted quote chronology and exact-main V2 runtime checkpoint

This addendum is limited to the original `MARKET_ANCHOR_1X2_V2`. It records only GitHub code/CI evidence and pre-match quote metadata. No target-outcome columns or rows were queried.

### Frozen model and gates

- Canonical main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main's continuity blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (the 2026-10-18 checkpoint).
- Frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30 23:59:59 UTC.
- `active_lambda=0` / exact de-vigged market fallback; `shadow_lambda=1` research-only; historical stability gate FAILED; automatic promotion, betting and publication remain false.
- Keep the gates distinct: the current-form feature-input gate counts only completed primary fixture identities (date/home/away) and does not read scores; the prospective target-outcome evaluation gate remains **0/30 eligible completed forecasts**. No target outcomes may be read before that separate frozen gate.

### Latest exact-main V2 runs — 2026-12-12

All runs below use main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae`.

- [Free Real-Quote Diagnostic #49031586711](https://github.com/MaksimBlud/football-ai/actions/runs/49031586711): SUCCESS; 53 offline tests passed; 3,800 historical rows; `feature_count=19`; `quoted_fixtures=0`; `paid_provider_requests=0`; `supabase_writes=0`. Artifact #16641590477, ZIP SHA-256 `ab9762d34a30a6d3b8de1a71832d3cb2bea8945e2f61750ab3cdf4dd19d1c148`. The zero `quotes_with_source_observed_after_quote` count is vacuous with no quotes; it is not a positive live source-before-quote sample.
- [Current-Form Source Capture #49026231695](https://github.com/MaksimBlud/football-ai/actions/runs/49026231695): SUCCESS; 19 tests passed; metadata feature-input gate count 140; 10 old-season CSVs plus one current-form file; 11 source files; candidate SHA unchanged; no paid calls or Supabase writes. Artifact #16639106786, ZIP SHA-256 `1cb0066717c20da307f798fd78c0dde027b1ba187e7e8cf685d406608f4b1f75`. Keep the artifact quarantined: provider rights and private-storage preflight remain unresolved.
- [Current-Form Forward-Only #49026311340](https://github.com/MaksimBlud/football-ai/actions/runs/49026311340): SUCCESS; 53 tests passed; verified source artifact #16639106786 and its successful parent run; source age at verification 44 seconds; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes read/scored false, paid calls 0, writes 0. Artifact #16638812057, ZIP SHA-256 `7447ae332fd9124ab51b1e2e09017d5093dcc067b1813bb46ba9491489e74ad8`.

### Pre-match-only Supabase ledger and persistence-clock caveat

A read-only aggregate over `public.odds_snapshots` selected only league, event identity, snapshot timestamp, row creation timestamp and kickoff. It did not select odds values, scores, results or settlement:

- All leagues: 3,966 snapshots / 327 events; 3,915 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 51 were persisted at/after kickoff; currently upcoming strict rows: 0.
- Serie A: 625 snapshots / 63 events; 620 strict rows; 5 persisted at/after kickoff; latest snapshot 2026-10-13 14:48:53.042620 UTC; currently upcoming strict rows: 0.

Live schema metadata: `created_at` is `timestamptz NOT NULL DEFAULT now()`; `id` is a non-null primary key with BY DEFAULT identity; RLS is enabled; no table triggers were found. The canonical Serie A writer `save_serie_a_odds_snapshot.build_db_rows` uses the shared `DB_COLUMNS`, which omits both `created_at` and `id`, so its normal upsert relies on the database default. Authenticated/service-role column grants include timestamp writes, however; service-role can bypass RLS. Therefore `created_at` is a useful canonical-writer persistence clock, **not a tamper-proof database receipt**. No Supabase DDL or writes were performed.

### Persisted-quote chronology PR

[PR #1094](https://github.com/MaksimBlud/football-ai/pull/1094) adds `created_at` to the exact read-only market projection and fails closed unless `snapshot_time_utc < created_at < commence_time_utc` and `created_at <= capture_clock`. A further offline regression now verifies that the canonical Serie A writer payload omits caller-supplied `created_at` and `id`, preserving the DB default.

- Latest branch HEAD: `bf9a7308bf85a7074246c60c0b523b9e68eec107`.
- Exact V2 shadow test run [#49037495876](https://github.com/MaksimBlud/football-ai/actions/runs/49037495876): **102 tests passed**, production model hash guard passed.
- At this checkpoint, six of seven repository PR validations are SUCCESS; Research PR Validation #49037495949 is still running. Do not call this 7/7 until it completes.
- [Child PR #1096](https://github.com/MaksimBlud/football-ai/pull/1096) adds bounded keyset pagination and had 105 tests pass on its earlier exact head; it remains dependent on #1094 and must be rechecked against the updated parent before review.

### Root live-workflow hold and other exact-head PRs

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119), root default-deny hold, remains open and unmerged. Exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` has 8/8 PR workflow runs plus one push regression run (9/9 SUCCESS). Its description was refreshed with the latest Dec 12 main-run evidence. It keeps schedules unchanged but defaults live access false, removes job-wide Supabase secrets, gates live steps and artifact uploads. Main still has the old live configuration; HUMAN-MERGE is required.
- [PR #1171](https://github.com/MaksimBlud/football-ai/pull/1171): exact HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`, 7/7 PR workflow runs SUCCESS; original core runtime lock.
- [PR #1175](https://github.com/MaksimBlud/football-ai/pull/1175): exact HEAD `4c95a1dca764a7c9ece95cec67d90cf9ed3c802a`, 7/7 PR workflow runs SUCCESS; bounded original-forward ZIP expansion.
- Prospective outcome-read audit chain #1129 → #1145 → #1146 has successful offline exact-head runs, but remains draft/stacked and is not on main. No live outcome query was executed.

### Rights and scientific conclusion

The Football-Data policy refresh #1168 still denies automated source capture, inference and AI training; authorization remains null. Candidate audits #1169, #1170 and #1157 remain HOLD. Do not repeat automated source capture/inference or unquarantine source artifacts until provider rights and private storage are independently resolved.

No new quote exists after the archived source; no new prospective forecast was captured. Brier/LogLoss are unavailable for the prospective cohort, the target-outcome gate is 0/30, and V2 superiority over market is **not demonstrated**. No weights/features/scaler/imputer/threshold/contract, production `.pkl`, main, Supabase data/schema, schedules or other-agent settings were changed; no paid provider request, merge, promotion or bet occurred.


## 2026-12-13 — latest original-V2 source, rights, and bounded-archive checkpoint

This checkpoint is restricted to the unchanged original `MARKET_ANCHOR_1X2_V2`. GitHub and Supabase evidence below is limited to code/CI and pre-match quote/fixture metadata. No target-outcome fields or rows were queried.

### Frozen model and prospective gate

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main continuity blob is still `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (top-level V2 checkpoint 2026-10-18).
- Frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered inputs, 20×2 weights, 3,799 training rows through 2026-06-30.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. Historical stability gate remains FAILED.
- Prospective target-outcome gate remains **0/30**. No protected 2026/27 target outcome was read. Brier/LogLoss remain unavailable; no superiority claim is supported.

### New exact-main Original Forward-Only run

- [Run #49043014583](https://github.com/MaksimBlud/football-ai/actions/runs/49043014583) completed SUCCESS on the unchanged main SHA.
- Its exact artifact #16645078685 contains only the two JSON reports; the report records 3,800 old-season historical rows, 10 archived CSVs, verified old-source archive SHA `ab9762d34a30a6d3b8de1a71832d3cb2bea8945e2f61750ab3cdf4dd19d1c148`, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `archived_sources_used={}`, and `protected_2026_27_results_read=false`.
- This is a successful source-integrity/offline run, **not** a new forecast or a live source-before-quote observation.

### Current-form artifact quarantine and live-workflow blocker

- [Current-Form Source Capture #49026231695](https://github.com/MaksimBlud/football-ai/actions/runs/49026231695) completed SUCCESS with 140 prior-day feature-input fixture identities, 10 old-season CSVs plus one current-form file, and zero paid calls/Supabase writes. Artifact #16639106786 is 443,068 bytes with SHA-256 `1cb0066717c20da307f798fd78c0dde027b1ba187e7e8cf685d406608f4b1f75`.
- [Current-Form Forward-Only #49026311340](https://github.com/MaksimBlud/football-ai/actions/runs/49026311340) completed SUCCESS with `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, and zero paid calls/writes. Artifact #16638812057 is 444,227 bytes with SHA-256 `7447ae332fd9124ab51b1e2e09017d5093dcc067b1813bb46ba9491489e74ad8`.
- The repository is public (`private=false`), so these Actions artifacts are not private-retention evidence. Their bytes remain quarantined and unopened. The Football-Data rights manifest still denies automated source capture, inference and AI training; provider-issued authorization remains null. Main's current scheduled source-capture workflow has not yet received the default-deny/provider-rights/private-storage preflight.
- Do not repeat capture or use/unquarantine these artifacts until both provider rights and private retention are independently resolved. No schedule was changed.

### Fresh pre-match-only Supabase ledger

A read-only aggregate selected only league, event identity, snapshot/created/kickoff timestamps:

- 3,966 total snapshots across 327 events.
- 3,915 satisfy strict persisted chronology `snapshot_time_utc < created_at < commence_time_utc`.
- 51 were persisted at/after kickoff.
- Future events with a strict saved quote: **0**.
- Serie A: 625 snapshots / 63 events; 620 strict; 5 late; latest snapshot 2026-10-13 14:48:53 UTC.

No odds values, scores, results, settlement fields or target outcomes were selected. No Supabase writes/DDL were performed.

### Current dependency chain and superseded branches

- Root [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open/unmerged on main; exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, 8/8 exact PR workflow validations SUCCESS. It defaults live access off, scopes secrets to permitted steps, and gates live steps/artifact upload without changing schedules.
- Rights/runtime/direct-access/source-first chain: #1120 → #1122 → #1123 → #1125 → #1126 → #1127 → #1128 → #1129. The prospective outcome-read audit continues #1129 → #1145 → #1146. These remain open/stacked; exact offline push/PR validations checked in this run are SUCCESS. No merge was performed.
- [#1175](https://github.com/MaksimBlud/football-ai/pull/1175) has been restacked as a child of #1146. Exact head `c262472481c2b2e278fd401894e04b199a1c106e`, base SHA `9ca9ab7b564415e54ef9729443b7e969c80c2423`; [exact PR-branch source-first validation #49043683668](https://github.com/MaksimBlud/football-ai/actions/runs/49043683668) SUCCESS. It adds bounded ZIP member/aggregate decompression and synthetic regressions only. Do not merge it ahead of #1129 → #1145 → #1146.
- Older [#1094](https://github.com/MaksimBlud/football-ai/pull/1094) and child #1096 are not independent merge targets: the repository-owner comment on #1094 says the persisted-time guard is carried forward in the newer #1125–#1129 chain; the newer chain also already contains keyset quote pagination. Do not merge #1094/#1096 separately. [#1171](https://github.com/MaksimBlud/football-ai/pull/1171) runtime-lock work is superseded by the newer #1122 chain and should not be merged independently.

HUMAN-MERGE remains binding. No PR was merged, main was not changed, no model weights/features/lambdas or production `.pkl` changed, no paid API was called, no Supabase write/DDL occurred, and no schedule or other-agent setting was changed.


## 2026-12-13 — latest forward-only artifact and source-rights hold (automation turn 11)

This addendum updates the V2 continuity record from the latest exact-main GitHub executions and a fresh pre-match-only Supabase aggregate. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main or model artifact was changed.

### Latest original and current-form forward executions

- [Original Forward-Only #49043014583](https://github.com/MaksimBlud/football-ai/actions/runs/49043014583) completed SUCCESS on main. Its artifact #16645078685 contains only JSON reports: 10 verified old-season source CSVs / 3,800 historical rows, source ZIP SHA-256 `ab9762d34a30a6d3b8de1a71832d3cb2bea8945e2f61750ab3cdf4dd19d1c148`, `quotes_seen=0`, `future_quotes_checked=0`, `forecasts_created=0`, `v2_diagnostic_previews_captured=0`, `archived_sources_used={}`, and protected 2026/27 results read=false. This is a source-integrity execution, not a prospective forecast.
- [Current-Form Source Capture #49026231695](https://github.com/MaksimBlud/football-ai/actions/runs/49026231695) completed SUCCESS on main and created artifact #16639106786 (SHA-256 `1cb0066717c20da307f798fd78c0dde027b1ba187e7e8cf685d406608f4b1f75`). Its manifest records 10 historical CSVs plus one 2026/27 source CSV, 140 prior-day feature-input rows and the unchanged candidate SHA. The raw current-season CSV was not opened during this audit. Keep this public Actions artifact quarantined: provider rights and private retention are unresolved.
- [Current-Form Forward-Only #49044018538](https://github.com/MaksimBlud/football-ai/actions/runs/49044018538) completed SUCCESS on main. Its output artifact #16646725238 was inspected only at the JSON report level; the nested source ZIP/current-season CSV was not opened. The report verifies source artifact #16639106786 and its SHA, source archive age 10,962 seconds at verification, 140 lagged current-season rows, but `quotes_seen=0`, `rows=[]`, `v2_current_form_shadow_captured=0`, `source_artifacts_used=[]`, target outcomes read/scored=false, paid calls=0 and writes=0. No prediction was produced.
- [Workflow-run preview #49044694904](https://github.com/MaksimBlud/football-ai/actions/runs/49044694904) was skipped; it is not another successful forward capture.

### Fresh pre-match-only Supabase aggregate

A SELECT-only query against `public.odds_snapshots` read only league, event identity, snapshot/persistence/kickoff timestamps. No odds values, scores, results, settlement or target-outcome columns were selected:

- 3,966 snapshots / 327 unique events.
- 3,915 rows satisfy `snapshot_time_utc < created_at < commence_time_utc`.
- 51 rows fail that strict persisted chronology and remain excluded.
- Future events with a strict saved quote: **0**.
- Serie A: 625 snapshots / 63 events; 620 strict rows / 5 late rows; latest snapshot 2026-10-13 14:48:53 UTC.

No Supabase write or DDL occurred.

### Current root hold and PR dependency correction

- [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the root live-workflow hold: exact HEAD `2ad94f559a4e43a65379d9857c7d625e6908bf6f`, base main `84c9f61e0750e73d052a600b201c04a912edb5ae`, GitHub mergeable/clean. **Fresh exact-head validation correction:** the current SHA returns no GitHub Actions runs for `pull_request`, `push`, `workflow_run`, `workflow_dispatch`, or `schedule`, and the combined-status endpoint returns no status entries. The earlier 9/9 claim is therefore not supported for this current HEAD; do not treat #1119 as CI-validated or merge until exact-head offline validation is visible. The PR keeps schedules unchanged while default-denying live access, removing job-wide Supabase secrets and gating source/quote/inference/artifact steps. Main still has the old live configuration. Do not repeat source capture or unquarantine artifacts until provider rights and private retention are independently resolved.
- [PR #1094](https://github.com/MaksimBlud/football-ai/pull/1094) is superseded by the fresh-main root hold #1119. [PR #1171](https://github.com/MaksimBlud/football-ai/pull/1171) is **not** superseded by #1172: it is a separate direct-main, CI-only lock for the original core regression workflow (exact HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`, 7/7 exact-head PR workflows SUCCESS). It does not change model/data/production artifacts and can be reviewed independently under HUMAN-MERGE. [PR #1172](https://github.com/MaksimBlud/football-ai/pull/1172) is a distinct source/forward runtime lock, Draft child of #1119 (exact HEAD `39cf0c7140af82e46e759d756f07a3caee24a6f2`), with one exact-head push validation #49000510883 SUCCESS; keep #1172 behind #1119.
- [PR #1175](https://github.com/MaksimBlud/football-ai/pull/1175) remains a child of #1146, exact HEAD `c262472481c2b2e278fd401894e04b199a1c106e`. Fresh exact-SHA query confirms **9/9 successful runs**: seven PR validations plus two push validations (#49043687666, #49043687618, #49043687607, #49043687633, #49043687601, #49043687603, #49043687616, #49043683668, #49043602074). Its PR description has been corrected to show all nine. It adds bounded ZIP expansion only; wait for #1129 → #1145 → #1146 before considering it.
- Historical/current-form parser chain: #1131 HEAD `105f17f56704b20259a10356ab42719e91757c66` (exact push validation #49044286866 SUCCESS); #1132 HEAD `c0a844e719342bf520f35965d06e8356e705d3a6` (exact push validation #49044436416 SUCCESS); #1133 HEAD `52e521ed2e4dc6c444b219e70b2882af64cc459f` (five exact-head validation jobs SUCCESS across #49044631577, #49044631594, #49044626311 and #49044545736). These remain Draft and HUMAN-MERGE only.
- [PR #1134](https://github.com/MaksimBlud/football-ai/pull/1134) is still dirty: current head `96bbe6395d12c33a6e49c8163b494084c822ce74`, base #1133 head `52e521ed2e4dc6c444b219e70b2882af64cc459f`, compare 21 ahead / 23 behind, mergeable=false. Its old CI is not evidence for the current ancestry. It requires a conflict-aware restack and fresh exact-head CI.

### Frozen scientific boundary

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features and 20×2 weights unchanged; `active_lambda=0` remains the market and `shadow_lambda=1` remains research-only. The target-outcome evaluation gate remains **0/30**. No protected target outcomes were read or scored, Brier/LogLoss are unavailable, and no V2 superiority claim is supported. No training/refit, threshold tuning, production `.pkl` change, paid API request, bet, publication, promotion, schedule change, main update or merge occurred.


## 2026-12-13 — clean artifact-catalog restack and exact-head validation

Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. This addendum records a clean replacement for the dirty catalog branch; no main change or model-artifact change occurred.

### Clean restack replacing the dirty catalog attempt

- [PR #1176](https://github.com/MaksimBlud/football-ai/pull/1176) is a Draft child of #1133, based on exact base SHA `52e521ed2e4dc6c444b219e70b2882af64cc459f`.
- Exact head: `0bbccd145f4487798969c9b04f72377814839d0d`; compare is 8 commits ahead / 0 behind and merge-base equals the base SHA. GitHub reports mergeable=true; no merge was performed.
- #1176 cleanly replays only the unique artifact-catalog work from dirty #1134: shared bounded page validator, complete `total_count`/page-cardinality checks, stable totals, 3-page/300-artifact bound, duplicate-ID rejection before filtering, and synthetic regressions in both original and current-form forward readers.
- The restack preserves the stricter date/count and NA-sentinel parser work inherited from #1133. It does not copy stale parser/workflow files from #1134. #1134 remains dirty (21 ahead / 23 behind) and must not be merged; #1176 is its clean replacement for the unique catalog changes.
- Exact-head CI is green: source-first offline regression [#49054183777](https://github.com/MaksimBlud/football-ai/actions/runs/49054183777) (410 tests); frozen-shadow push [#49054183894](https://github.com/MaksimBlud/football-ai/actions/runs/49054183894) (333 tests + 52 rights/preflight tests); PR validation [#49054201923](https://github.com/MaksimBlud/football-ai/actions/runs/49054201923) (12 frozen candidate/runtime tests + 349 prospective/source-first tests); PR frozen-shadow [#49054201931](https://github.com/MaksimBlud/football-ai/actions/runs/49054201931) (333 tests + 52 rights/preflight tests). All four exact-head workflow runs are SUCCESS (two `pull_request` and two `push` events); no fifth run was found for this SHA. Each workflow's production `.pkl` guard passed.
- The PR remains Draft and must remain behind the #1133 parent chain. HUMAN-MERGE only.

### Additional pre-match metadata check

A fresh SELECT-only query against `public.league_finished_results` read only season, fixture date and home/away identity. It returned 143 raw-label fixture identities; after the V2 alias normalization, the canonical count is 140. This is metadata-only and does not mean 143 canonical matches or forecasts. The earlier source archive also reports 140 lagged feature-input rows; the separate prospective evaluation gate remains 0/30. See the 2026-12-13 alias-duplicate correction below.

The fresh `public.odds_snapshots` aggregate remains unchanged: 3,966 snapshots / 327 events; 3,915 strict `snapshot_time_utc < created_at < commence_time_utc` rows; 51 late rows excluded; zero future events with a strict saved quote. No odds values or target outcomes were selected. Supabase writes/DDL remain zero.

### Scientific boundary unchanged

The frozen candidate SHA, 19 features, 20×2 weights, scaler/imputer, training fingerprint/cutoff and lambdas remain unchanged. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. No target outcomes were opened or scored, no Brier/LogLoss result exists, and no superiority claim is supported. No paid provider request, inference, training/refit, production `.pkl` modification, bet, publication, promotion, schedule change, main update or merge occurred.


## 2026-12-13 — correction: canonical Serie A feature-input gate count

The preceding addendum's 143 count was a raw-label identity count, not the canonical count used by the frozen V2 feature-input gate. Rechecked the current Supabase metadata with SELECT-only queries over `match_date, home_team, away_team`; no goals, scores, result, settlement or prediction fields were selected.

- Raw distinct identities: 143.
- Canonical distinct identities after applying the exact Serie A runtime aliases (`Inter → Inter Milan`, `Milan → AC Milan`, `Roma → AS Roma`, `Verona → Hellas Verona`) and the V2-local alias (`Atalanta BC → Atalanta`): **140**.
- Metadata rows: 143.
- The three canonical duplicate pairs are:
  - 2026-08-23: `Atalanta BC–Sassuolo` and `Atalanta–Sassuolo`;
  - 2026-08-31: `Atalanta BC–Bologna` and `Atalanta–Bologna`;
  - 2026-09-05: `AS Roma–Atalanta BC` and `AS Roma–Atalanta`.

This is a provider-label duplication in the read-only metadata table, not three additional fixtures. The existing `count_unique_completed_primary_events` implementation canonicalizes team names and deduplicates fixture identities; its existing regression test explicitly covers alias duplicates. The actual source-capture run #49026231695 recorded `completed_primary_events=140`, matching the canonical count. The source archive's 140 lagged rows are a separate CSV-derived count and are not forecasts.

The feature-input gate is therefore open (140 ≥ 30) for lagged features only. This does **not** open the target-outcome evaluation gate, which remains 0/30 eligible prospective forecasts. No Supabase write/DDL or target-outcome read occurred. No correction or cleanup was attempted in Supabase; duplicates remain untouched.


## 2026-12-13 — fresh original-forward artifact and exact-head audit corrections

### Main/document freshness
- Fresh GitHub read confirms main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- `PROJECT_CONTINUITY.md` on main remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its last dated update is 2026-10-10. This branch carries the newer December continuity updates; none are on main until a human merge of #1121.

### Latest original forward-only runtime evidence
- Main run [#49043014583](https://github.com/MaksimBlud/football-ai/actions/runs/49043014583) completed SUCCESS on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae` at 2026-12-12 23:58:26 UTC.
- Artifact [#16645078685](https://github.com/MaksimBlud/football-ai/actions/runs/49043014583) is a 1,456-byte ZIP; downloaded ZIP SHA-256: `b11415ec27fc26cc2da8ef497b8b1bf01c7b8149747604d65c1b5ce227e4addd`. It contains only the two JSON summary/attestation reports, not the current-form CSV archive or target outcomes.
- `serie_a_v2_forward_source_checked.json`: `rows=[]`, `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `eligible_for_frozen_prospective_cohort=false`, `eligible_for_product_publication=false`, `uses_2026_27_results=false`, `paid_provider_calls=0`, `supabase_writes=0`, `no_bet=true`.
- `serie_a_v2_real_source_attestation.json`: source run #49031586711, source artifact #16641590477, source artifact SHA-256 `ab9762d34a30a6d3b8de1a71832d3cb2bea8945e2f61750ab3cdf4dd19d1c148`; verified original candidate SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 3,800 historical results and 10 pre-prospective source files verified. `protected_2026_27_results_read=false`, `quotes_read=0`, `supabase_reads=0`, `supabase_writes=0`, `forecasts_created=0`. This is source attestation only, not a forecast or quality result.

### Fresh pre-match-only Supabase quote aggregate
A SELECT-only aggregate at 2026-12-13 04:53:11.842 UTC selected no odds values or outcomes:
- 3,966 snapshots / 327 events;
- 3,915 rows satisfy `snapshot_time_utc < created_at < commence_time_utc`;
- 51 rows fail strict persisted chronology and remain excluded;
- future events with a strict saved quote: **0**;
- latest strict snapshot: 2026-10-13 14:48:53.042620 UTC.
No Supabase write or DDL occurred.

### Exact-head PR evidence corrections
- #1171 direct-main core CI lock: 7/7 exact-head PR workflows SUCCESS; its separate core-regression lock is not superseded by #1172's source/forward lock.
- #1170 direct-main soccer-dataset rights audit: 6/6 exact-head PR workflows SUCCESS; decision remains HOLD, no source integration.
- #1172 source/forward runtime lock: Draft child of #1119; exact-head push validation #49000510883 SUCCESS; no exact PR-event run was returned.
- #1175 original-forward ZIP expansion: 9/9 exact-head runs SUCCESS (seven PR validations, two push validations); its PR description was corrected with all run links.
- #1176 artifact catalog: 4/4 exact-head runs SUCCESS (two PR validations, two push validations), not 5/5; its PR description was corrected. It remains a Draft child of #1133.
- #1119 current root-hold HEAD: the workflow-run list endpoint returned only one push run and no PR/workflow_run/workflow_dispatch/schedule runs; the combined status endpoint was empty. However, the exact commit check-runs endpoint independently returned **9/9 completed SUCCESS checks**, each linked to a GitHub Actions job. Therefore the earlier wording that there were no exact-head Actions runs was too broad; the 9/9 check-run result is valid and supersedes that statement.

### Scientific and safety boundary
The frozen candidate, 19-feature order, 20×2 weights, scaler/imputer, training fingerprint/cutoff, `active_lambda=0`, `shadow_lambda=1`, stability/evaluation gates and production `.pkl` remain unchanged. The independent target-outcome evaluation gate remains 0/30. No Brier/LogLoss result or V2-over-market claim exists. No protected target outcomes were read, no provider request was made, and no Supabase write/DDL, training/refit, bet, promotion, schedule change, main update or merge occurred.


## 2026-12-13 — independent byte-level verification of the original source archive

- GitHub artifact metadata for source run [#49031586711](https://github.com/MaksimBlud/football-ai/actions/runs/49031586711) identifies artifact **#16641590477**, `serie-a-v2-free-real-quote-diagnostic`, size **425,066 bytes**, created 2026-12-12 22:00:23 UTC.
- Downloaded the artifact ZIP as raw bytes solely to compute SHA-256; it was **not extracted, parsed, or opened**. Independently computed SHA-256: `ab9762d34a30a6d3b8de1a71832d3cb2bea8945e2f61750ab3cdf4dd19d1c148`, exactly matching the SHA recorded by the later original-forward source attestation.
- The forward report artifact #16645078685 was separately inspected; it contains only the two JSON summary/attestation reports. The attestation says the source run completed at 22:00:25 UTC and the original forward-only capture occurred at 23:58:25 UTC. This verifies source-artifact-before-forward chronology and byte identity, but **not** a source-before-quote forecast pair: the forward report has zero quotes, zero future quote checks, zero rows, and zero forecasts.
- The attestation's frozen candidate SHA matches the main candidate manifest `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`. No protected 2026/27 outcome was read, no quote was read, and no Supabase/provider request was made for this byte-level check.
- This remains provenance evidence only; it does not qualify the archive for integration while provider rights/private-retention approval is unresolved.



## 2026-12-13 06:51 UTC — current-form source schedule and exact-head CI reconciliation

### Source/forward workflow state
- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; the original V2 candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Main's `Serie A V2 Current-Form Source Capture` workflow is still **active**, with its existing `50 5 * * *` UTC schedule. No 2026-12-13 schedule-triggered run for this workflow was visible in the Actions schedule-run listing through 06:51 UTC.
- The latest source artifact remains #16639106786 from run #49026231695, created 2026-12-12 21:06:40 UTC. At 06:51 UTC on Dec 13 it is about 9h45m old, inside the unchanged 24-hour age bound, but it is not a new Dec 13 capture. Do not manually dispatch while source rights and private-retention approval remain unresolved.
- Latest current-form forward run #49044018538 succeeded on main at 2026-12-13 00:08:47 UTC (artifact #16646725238); latest original forward run #49043014583 succeeded at 2026-12-12 23:57:58 UTC (artifact #16645078685). The reports remain empty of eligible quotes/forecasts: no new quote, no V2 shadow forecast, no target-outcome read or scoring.
- The next existing original-forward and current-form-forward schedules are 08:08 and 08:18 UTC respectively. No manual dispatch or schedule change was made.

### Fresh pre-match-only Supabase aggregate
A read-only aggregate over `public.odds_snapshots` selected only timestamps, event IDs and aggregate counts (no odds values, match results or settlement):
- snapshots: **3,966**; distinct events: **327**;
- strict `snapshot_time_utc < created_at < commence_time_utc`: **3,915**;
- excluded non-strict chronology rows: **51**;
- future events with a strict saved quote: **0**;
- latest strict snapshot: **2026-10-13 14:48:53.042620 UTC**; latest strict persisted time: **2026-10-13 14:48:53.157404 UTC**.
No Supabase write or DDL occurred.

### Unrelated scheduled failure, kept out of V2 scope
Main run [#49077611963](https://github.com/MaksimBlud/football-ai/actions/runs/49077611963), workflow `serie-a-live-cycle.yml`, failed at `serie_a_live_cycle.py:73` with `No future Serie A fixtures available`. Its secrets and MARKET_ONLY preflight passed. This is not an original V2 source/forward workflow and does not establish a V2 regression; no unrelated live-cycle code or schedule was changed.

### Exact-head check-run reconciliation
Queried GitHub's check-runs endpoint for each exact PR HEAD, rather than inferring check count from workflow-run count:
- #1119 `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: **9/9 checks SUCCESS**.
- #1121 `8d4eedfe11406b9149ec72451236cad08b65a889`: **9/9 checks SUCCESS**.
- #1171 `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`: **7/7 checks SUCCESS**.
- #1175 `c262472481c2b2e278fd401894e04b199a1c106e`: **9/9 checks SUCCESS**.
- #1176 `0bbccd145f4487798969c9b04f72377814839d0d`: **5/5 check runs SUCCESS**. The earlier 4/4 figure counted four Actions workflow runs; GitHub exposes five individual check runs across them. This is a count distinction, not a failing check.

PR #1119 remains open, non-Draft, clean/mergeable and based directly on current main; it is the default-deny hold for all five V2 live workflows and their artifact uploads. PR #1171 remains an independent direct-main CI runtime lock. No PR was merged and main was not changed.

### Frozen-model boundary
The 19-feature order, 20×2 weights, scaler/imputer, training fingerprint/cutoff, candidate SHA, `active_lambda=0`, `shadow_lambda=1`, historical stability result and prospective evaluation gate are unchanged. Prospective evaluation remains **0/30**; no Brier/LogLoss comparison or V2-over-market claim is available. Protected target outcomes were not read.


## 2026-12-13 07:56 UTC — independent current-form source and forward-artifact byte verification

### Current-form source archive: independent SHA confirmed
- Source run [#49026231695](https://github.com/MaksimBlud/football-ai/actions/runs/49026231695) completed successfully on main at **2026-12-12 21:06:43 UTC**. Its artifact **#16639106786** was created at 21:06:40 UTC, is 443,068 bytes, and contains 11 source CSVs plus the manifest (12 ZIP members).
- Downloaded the ZIP as raw bytes and independently computed SHA-256 **`1cb0066717c20da307f798fd78c0dde027b1ba187e7e8cf685d406608f4b1f75`**. This exactly matches the GitHub Actions artifact API digest `sha256:1cb0066717c20da307f798fd78c0dde027b1ba187e7e8cf685d406608f4b1f75`.
- Inspected only the ZIP central-directory listing and `serie_a_v2_current_form_source_manifest.json`; **no CSV member was opened**, including `serie_a_2627.csv`. The current-season source bytes were not parsed or exposed in this verification.
- The manifest records: current season `2026-2027`, 140 prior-day rows, feature-input metadata gate 140/30 passed, metadata fields `match_date,home_team,away_team`, ten old-season files, original candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, original feature-builder blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, paid calls 0, Supabase writes 0, and target-outcome evaluation gate closed.
- The archive's manifest source observation time is 21:06:39.401 UTC; artifact creation is 21:06:40 UTC; successful parent-run completion is 21:06:43 UTC. The parent run therefore completed after artifact creation, and both were available before the later forward check. This proves source archive integrity and chronology, **not** a source-before-quote forecast pair.

### Current-form forward artifact: independently verified, no quote to score
- Forward run [#49044018538](https://github.com/MaksimBlud/football-ai/actions/runs/49044018538) completed successfully at 2026-12-13 00:09 UTC. Artifact **#16646725238** is 444,233 bytes; independent SHA-256 is **`248a9b27537fa399774b74855ccbe085902878cd33a6cfbcdba05d9bc5d4dc8c`**, matching GitHub's artifact digest.
- The ZIP contains the JSON forward report and the verified source archive. Only the JSON report and ZIP member listing were inspected; no CSV was opened.
- Report confirms source archive status `VERIFIED`, exact source artifact SHA, parent run #49026231695 completed before the forward check, source age 10,962 seconds, and candidate SHA unchanged. It also confirms `quotes_seen=0`, `v2_current_form_shadow_captured=0`, zero rows, and no source artifacts used for a quote. `active_lambda=0` remains exact de-vigged market; `shadow_residual_lambda=1` remains research-only. Target outcomes read/scored 0; paid provider calls 0; Supabase/production writes 0.
- Thus the successful workflow proves source verification, but no actual pre-kickoff quote existed and no V2 forecast was created.

### Fresh read-only database metadata checkpoint
- `public.odds_snapshots` aggregate remains: 3,966 snapshots, 327 event IDs, 3,915 rows satisfying `snapshot_time_utc < created_at < commence_time_utc`, 51 chronology failures excluded, and 0 future events with a strict saved quote. Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- A separate metadata-only query to `public.league_finished_results` using `league='SERIE_A'`, `season='2026-2027'`, and dates from 2026-07-01 through before 2026-12-13 returned 143 rows / 143 raw `(match_date,home_team,away_team)` identities, 2026-08-22 through 2026-12-07. It selected no goals, result, score, settlement, or prediction fields. This is a feature-input metadata count only; it is not the 30-forecast evaluation gate and is not directly interchangeable with the archive manifest's canonicalized count.

### Exact-head PR checks
- #1119 HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: **9/9 individual check-runs SUCCESS**; open, non-Draft, based directly on main. HUMAN-MERGE only.
- #1121 current HEAD before this documentation commit `0efd694d8bc767047651418a15f36d05cd615b39`: **9/9 GitHub Actions check-runs SUCCESS**; the separate Render check suite is queued and remains pending.
- #1171: 7/7 exact-head check-runs SUCCESS; #1175: 9/9; #1176: 5/5. These counts are individual GitHub check-runs, not workflow-run counts.
- No PR was merged. Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.

### Scientific boundary
The 140-event feature-input gate permits current-season history only as lagged inputs for future quotes. It does **not** open target-outcome evaluation. The independent prospective evaluation gate remains **0/30 eligible completed forecasts**; Brier/LogLoss on a new prospective cohort remain unavailable. No protected target outcome was read or scored, no source CSV was opened in this verification, and no model weights, feature definitions, scaler/imputer, lambda, production artifact, schedule, or main branch was changed.


## 2026-12-13 10:55 UTC — scheduled-run gap and exact current-form chain divergence

### Fresh repository state
- Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; `main` is reported `protected=false`. No main ref or repository setting was changed.
- Re-read the main candidate JSON. Candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features, 20×2 weights, original scaler/imputer, training fingerprint/cutoff, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability false and automatic promotion false remain unchanged.
- Main `PROJECT_CONTINUITY.md` still has its last committed section dated 2026-10-18. This PR branch is the current documentation candidate; it is not main.

### Four expected daily V2 schedule runs are absent
Main workflow files were fetched directly and their cron expressions re-read:
- Current-form source capture: `50 5 * * *` UTC, workflow blob `9722416862b42d55ff7181003353c39620f23cf2`.
- Free real-quote diagnostic: `13 6 * * *` UTC, blob `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`.
- Original forward-only: `8 8 * * *` UTC, blob `48ce3b0d8e31c4cf293b94500e9c320047311467`.
- Current-form forward-only: `18 8 * * *` UTC, blob `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35`.

At the 2026-12-13 10:55 UTC audit, no `schedule` event for 2026-12-13 was present for any of these four workflows. Latest schedule runs still observed:
- source capture #49026231695 — 2026-12-12 21:05:56 UTC;
- free diagnostic #49031586711 — 2026-12-12 21:59:36 UTC;
- original forward #49043014583 — 2026-12-12 23:57:58 UTC;
- current-form forward #49044018538 — 2026-12-13 00:08:47 UTC.

The workflow definitions are active and schedules were not changed. The reason GitHub did not produce the expected daily schedule runs is not established; do not infer a code defect or manually dispatch a source workflow without resolved source rights. Existing previous-day archives do not create a new quote or forecast.

### Fresh SELECT-only odds metadata
A read-only aggregate on `public.odds_snapshots` returned:
- 3,966 snapshots / 327 unique event IDs;
- 3,915 rows satisfying `snapshot_time_utc < created_at < commence_time_utc`;
- 51 chronology failures excluded;
- 0 future events with a strict saved snapshot;
- latest snapshot `2026-10-13 14:48:53.042620+00` UTC; no future kickoff timestamp present.

No odds values, match scores, target outcomes, or settlement fields were selected. Supabase writes/DDL remained zero.

### Exact current-form PR divergence: #1176 must stay Draft
GitHub compare was rerun on exact commit SHAs:
- #1174 HEAD `476a8a628e383681a32bd701ddbed521d1d4124c`;
- #1176 HEAD `0bbccd145f4487798969c9b04f72377814839d0d`;
- compare status `diverged`, #1176 is 31 commits ahead and 70 behind #1174, merge base `0c3508dc13780199da9b726312254c26e4ffd033`.

The exact #1176 current-form reader still has followed GitHub metadata requests, whole-body `.content` artifact loading, and unbounded ZIP `z.read()`; its source-capture script pin is `daf48dde3dce689ba7d6068e33bcc67dca9642d9`. The #1174 chain contains exact no-redirect metadata checks, validated two-step artifact download with bounded streaming, ZIP member/aggregate limits, and bounded current-season source handling with source-capture script blob `de79cca531426fffd2ebfa30a7c9e4e8a20cff65`.

The #1176 PR description was updated with this exact integration blocker. Keep #1176 Draft; do not merge or mark ready until a clean restack preserves its fail-closed artifact-catalog pagination together with the #1174 transport/ZIP/source protections. Its five exact-head check-runs all pass, but CI success does not resolve the branch divergence or missing protections.

### Exact-head CI snapshot
- #1119 `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: 9/9 exact-head check-runs SUCCESS; open, non-Draft, direct-main default-deny root hold.
- #1121 prior HEAD `c54af8262c448eaf388b6f50ec55e6c42716ef83`: 9/9 Actions runs SUCCESS; separate Render check remains a separate status and must be checked before declaring fully green.
- #1171 `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`: 7/7 exact-head check-runs SUCCESS.
- #1175 `c262472481c2b2e278fd401894e04b199a1c106e`: 9/9 exact-head check-runs SUCCESS.
- #1176 `0bbccd145f4487798969c9b04f72377814839d0d`: 5/5 exact-head check-runs SUCCESS (four workflow runs; five individual checks).

No PR was merged. No main, workflow schedule, production model, or Supabase object was changed.

### Scientific boundary
Feature-input metadata is not the prospective evaluation gate. The prospective cohort remains 0/30 eligible completed forecasts; no current prospective Brier/LogLoss is available. The historical stability gate remains failed. No protected target outcomes were read or scored. Original V2 weights, features, scaler/imputer, cohort and evaluation contract remain frozen.


## 2026-12-13 20:27 UTC — fresh current-form source capture and raw-response embargo finding

### Fresh main and live pre-match evidence
- Re-read current main: `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this entry is on the documentation PR branch only.
- Scheduled current-form source capture run [#49159555865](https://github.com/MaksimBlud/football-ai/actions/runs/49159555865), job `151224973165`, completed SUCCESS on main. Its actual log reports 19 source-capture regression tests passed, feature-input metadata gate **140/30**, 140 completed prior-day 2026/27 source rows, 10 frozen historical files plus one current-season file (11 total), exact candidate `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid calls, zero Supabase writes, and `target_outcomes_scored=false`.
- GitHub artifact metadata: ID `16695372223`, name `serie-a-v2-current-form-source-capture`, size 443,073 bytes, created `2026-12-13T20:27:10Z`, artifact ZIP digest `sha256:fb1168e4a7383fabb937ed1064990e5eff571f8787d58d31c203ac5998ba2cbf`. This is the GitHub ZIP digest, not a provider signature. The artifact was not downloaded or opened in this audit.
- SELECT-only Serie A odds aggregate: 625 rows / 63 event IDs; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 5 fail chronology; 0 future events have a strict saved quote; latest strict snapshot `2026-10-13T14:48:53.042620Z`. No odds values or outcome columns were selected.

### Newly confirmed current-form artifact embargo defect on main
- Main source-capture script blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still calls `pd.read_csv(BytesIO(raw))` on the entire current-season Football-Data response, reads `FTR` for every row, and writes the unfiltered raw response to `CURRENT_FILENAME` with `current_path.write_bytes(raw)`. The manifest row-count path also reparses the entire raw CSV.
- Therefore same-day/future/incomplete 2026/27 result/stat tails are still parsed and retained in the uploaded source artifact even though only prior-day completed rows enter the lagged feature frame. This is not a target-outcome evaluation, but it violates the stronger no-read/no-retention boundary for protected same-day/future tails. This audit did not download or inspect the raw artifact or any outcome values.
- The exact fix already exists and must not be duplicated: [#1143](https://github.com/MaksimBlud/football-ai/pull/1143) parses the date prefix before any same-day/future row tail reaches the full parser; [#1144](https://github.com/MaksimBlud/football-ai/pull/1144) retains only validated prior-day completed rows in the archived current-season CSV, preserves the upstream response SHA/byte length as provenance, and records a separate filtered-CSV SHA. Exact current heads: #1143 `8b9ec8cf9f91a36e8baab7692a3ce28ed7414a8d` (2/2 PR workflow runs SUCCESS) and #1144 `c7a993541602b3af968eb80adcca5fc7bd715020` (2/2 SUCCESS). Both remain Draft; #1144 is a child of #1143, which is itself stacked on #1137 and earlier source-rights work. They are not integrated on main and must not be merged as isolated children.
- Keep source capture and forward inference default-denied until the complete current-form source-rights/privacy/transport chain is safely restacked and human-reviewed. Do not fetch the just-created artifact to inspect its protected tails.

### Original-forward transport guard
- [#1180](https://github.com/MaksimBlud/football-ai/pull/1180) exact HEAD `9fda8e7bc882dd1474aa0e734ab9be324edb0b91`, Draft child of #1178, exact run [#49156788960](https://github.com/MaksimBlud/football-ai/actions/runs/49156788960) SUCCESS. The exact job log reports 397 + 52 tests passed and the production `.pkl` hash guard passed. It streams the signed artifact response and enforces the ZIP byte cap before and during reads. This is a nested child of the source transport/current-form guard chain; do not merge it independently.

### Frozen scientific boundary
- Feature-input gate is 140/30; this only permits prior-day current-season records as lagged inputs for future quotes.
- Separate target-outcome evaluation gate remains **0/30 eligible completed prospective forecasts**. No protected target outcome was read or scored in this audit; no prospective Brier/LogLoss or superiority claim exists.
- Original candidate SHA, 19-feature order, weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate, NO_BET and no-promotion contract remain unchanged.
- No merge, main write, Supabase write/DDL, paid API call, production artifact change, or schedule/agent-setting change was performed.


## 2026-12-13 23:56 UTC — fresh original and current-form forward runtime checkpoint

### Fresh main and exact source evidence
- Re-read `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` blob: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`.
- Original Forward-Only Preview run [#49180302957](https://github.com/MaksimBlud/football-ai/actions/runs/49180302957) completed SUCCESS on that exact main SHA. The job log confirms the real source attestation: source artifact `16698320290`, parent source run `49165667636`, SHA verification true, 10 historical source files / 3,800 historical matches. The forward report is `RESTORED_ORIGINAL_V2_RESEARCH_ONLY_NO_BET`: 0 quotes seen, 0 future quotes checked, 0 diagnostic previews, 0 forecasts, `eligible_for_frozen_prospective_cohort=false`, 0 paid calls and 0 Supabase writes. Output artifact `16703702743`, size 1,455 bytes, GitHub artifact ZIP digest `sha256:cd879504c2027536b6dfc716fd7f6e9474cdd24566cdf5ab32a3a9b16a9555ad`.
- Current-Form Forward-Only Preview run [#49180949036](https://github.com/MaksimBlud/football-ai/actions/runs/49180949036) completed SUCCESS on the same main SHA. Its log verifies source artifact `16695372223`, digest `sha256:fb1168e4a7383fabb937ed1064990e5eff571f8787d58d31c203ac5998ba2cbf`, parent run `49159555865` / exact main SHA, parent completed `2026-12-13T20:27:14Z`, artifact created `20:27:10Z), 11 source files, 140 prior-day current-season history rows, 3,940 total historical rows, and source age 12,111 seconds at verification. The forward report has 0 quotes and 0 current-form shadow forecasts; target-outcome evaluation gate remains closed; target outcomes read/scored false; paid calls and writes 0. Output artifact `16704386182`, size 444,244 bytes, digest `sha256:23cd51979be1bae22296e359910347526d4e32247d943e4172c5f5e0f8bc4f0c`.
- Neither new forward artifact was downloaded or opened. The current-form forward job includes its `sources_used` directory in the output artifact; because main's current-form source capture still uses the unfiltered raw response, both current-form source artifacts remain quarantined for any later feature/evaluation use until the existing date-prefix/filtered-archive fixes #1143/#1144 are integrated. The latest run did not create a quote or forecast and is not prospective evidence.

### Read-only Supabase pre-match checkpoint
- Serie A `odds_snapshots`: 625 rows / 63 event IDs; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 5 do not; 0 future events have a strict saved quote; latest strict snapshot `2026-10-13T14:48:53.042620Z`.
- Serie A 2026/27 completed-fixture metadata query selected only `match_date,home_team,away_team` and aggregate identity/date fields: 143 rows / 143 unique identities, 2026-08-22 through 2026-12-07. No score, result, settlement or target-outcome column was selected.
- No new usable quote is present. The old October 13 quote set is stale and cannot be backfilled into the frozen prospective cohort.

### Exact-head PR checks refreshed
- #1121 `d64e666f021b67794c0fa2421099596b499442f3`: 7/7 PR workflow runs SUCCESS.
- #1119 `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: 8/8 SUCCESS; direct-main default-deny root hold, open/non-Draft, HUMAN-MERGE.
- #1094 `bf9a7308bf85a7074246c60c0b523b9e68eec107`: 14/14 SUCCESS; persisted quote timestamp guard, open/non-Draft, HUMAN-MERGE.
- #1143 `8b9ec8cf9f91a36e8baab7692a3ce28ed7414a8d` and #1144 `c7a993541602b3af968eb80adcca5fc7bd715020`: 2/2 each; both remain Draft and stacked; do not merge #1144 without its full parent chain.
- #1175: 7/7; #1176: 2/2; #1177: 3/3; #1178: 1/1; #1180: 1/1 at their exact currently open heads. These are dependency-stacked transport/catalog guards, not independent main-ready PRs.

### Binding interpretation
- Real original forward source attestation now executes successfully against an actual GitHub source artifact, but no saved quotes exist and no V2 preview was generated.
- Current-form source archive verification is technically successful, but raw current-form archive retention remains quarantined pending #1143/#1144. The successful run is not proof of safe current-form archive integration.
- Feature-input gate metadata remains 143 identities; prospective target-outcome gate remains 0/30. No Brier/LogLoss on a new independent prospective cohort is available.
- Frozen candidate `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19-feature contract, original weights/scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate and NO_BET/no-promotion remain unchanged.
- No merge, main write, Supabase write/DDL, paid API call, production artifact change, protected target-outcome read, or schedule/agent-setting change was performed.


## 2026-12-13 23:59 UTC — source-job attestation chain cross-check

A fresh PR-chain review found that the current-form source-job completion control already exists and must not be reimplemented:
- [#1154](https://github.com/MaksimBlud/football-ai/pull/1154), exact HEAD `6b4407c010125b0f162be208a4652de71f25113f`, Draft child of #1144. Its patch authenticates the exact `capture-current-form` job, one-job catalog cardinality and `total_count`, parent run attempt/head SHA, job start/completion, artifact creation inside that job, and strict job completion before quote. It also checks the exact source workflow/script blob SHAs. Exact-head CI: 2/2 SUCCESS.
- [#1156](https://github.com/MaksimBlud/football-ai/pull/1156), exact HEAD `fa8d0ecadae75777ae063e8e037428f0765740f9`, Draft child of #1154. It restacks canonical repository/main and owner-access checks onto direct source helper entrypoints. Exact-head CI: 3/3 SUCCESS.
- Current-form transport controls also exist: #1162 `cf9999b8bf2e6700710a78d7686bb09e94b04896` (3/3), #1163 `f593a2be4eea82655f06a9957d61db57277d896e` (3/3), and #1167 `eeca8a72c0378da717b522f9b990549daf594f8a` (7/7). These remain Draft/stacked; #1173/#1174 are subsequent restacks. Do not treat any child as independently mergeable.
- The analogous original-forward exact source-job fix remains #1098 (Draft child of #1095); main's current `serie_a_v2_forward_capture.py` still uses workflow `updated_at` as its completion value. Do not duplicate #1098; its dependency/rights chain must be reconciled before use.

No new source provider is admitted by these code changes. Current-form source rights remain unresolved and root default-deny #1119 remains the human gate. The fresh runs #49180302957 and #49180949036 both produced zero quotes and zero shadow forecasts, so none of these source/job controls has yet yielded a prospective V2 observation. The separate target-outcome gate remains 0/30.


## 2026-12-14 01:55 UTC — fresh-main run 11 correction and runtime evidence

### Main and active workflow state

- Re-read the default branch and this file: main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (the main file's top entry is still 2026-10-18; this December continuity is still only on this open PR).
- The four active V2 workflow blobs on main remain: original forward `48ce3b0d8e31c4cf293b94500e9c320047311467`, current-form source `9722416862b42d55ff7181003353c39620f23cf2`, current-form forward `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35`, and free diagnostic `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`. They still contain scheduled/live entrypoints and job-wide Supabase credentials; the default-deny root remains unmerged.
- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) is open/non-Draft at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. Fresh API lookup found **8/8 pull_request validations SUCCESS** plus an exact-head branch-push run [#47703292966](https://github.com/MaksimBlud/football-ai/actions/runs/47703292966), whose only job passed **118 tests** and the production `.pkl` diff guard. Corrected total: **9/9 observed checks** (8 PR events + 1 push event). This supersedes the older note that no ninth push run was found. HUMAN-MERGE remains mandatory; no merge was performed. Main branch protection still reports disabled, and no protection setting was changed.

### Fresh scheduled runtime — zero forecast evidence

- Original Forward-Only [#49180302957](https://github.com/MaksimBlud/football-ai/actions/runs/49180302957) completed SUCCESS on main. Exact job log: 71 tests passed; actual source attestation verified artifact `16698320290`, parent source run `49165667636`, 10 old-season CSVs / 3,800 historical matches and source ZIP SHA. Forward result: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, forecasts 0, paid calls 0, Supabase writes 0. Output artifact `16703702743`, ZIP SHA-256 `cd879504c2027536b6dfc716fd7f6e9474cdd24566cdf5ab32a3a9b16a9555ad`.
- Current-Form Forward-Only [#49180949036](https://github.com/MaksimBlud/football-ai/actions/runs/49180949036) completed SUCCESS on main. Exact job log: 53 tests passed; source artifact `16695372223`, SHA-256 `fb1168e4a7383fabb937ed1064990e5eff571f8787d58d31c203ac5998ba2cbf`, parent run `49159555865` completed at `2026-12-13T20:27:14Z`, 140 lagged current-season rows, 3,940 total historical rows, source age 12,111 seconds at verification. Result: 0 quotes, 0 current-form shadows, 0 target outcomes scored/read according to the program's counters. Output artifact `16704386182`, ZIP SHA-256 `23cd51979be1bae22296e359910347526d4e32247d943e4172c5f5e0f8bc4f0c`.
- Neither current-form artifact was downloaded or opened. The counters `target_outcomes_read=false` are **not sufficient proof of non-reading on current main**: exact source file blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` calls `pandas.read_csv(BytesIO(raw))` before filtering, reads `FTR` for the whole frame, then writes the original `raw` bytes to the artifact. Exact forward blob `326ac1921ce901a31aa6d73e6cbddb0782071964` calls `validate_current_season_csv(current_raw)` on the downloaded current-season member. Therefore the source/forward artifact chain on main remains quarantined and cannot be used as evidence that protected same-day/future result tails were not parsed or persisted.
- Existing fixes are already present and must not be duplicated: #1143 (date-prefix-only parser) -> #1144 (filtered archive, raw-response digest separated from filtered CSV digest) -> #1154 (exact source-job completion attestation) -> #1156 (direct-entrypoint guards) -> #1181 (quote-time identity freshness). All remain unmerged/stacked; #1181 is a Draft child of #1156. A green synthetic CI is not live proof.

### Read-only Supabase pre-match checkpoint

- `public.odds_snapshots`, `league='SERIE_A'`: 625 rows / 63 event IDs; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 5 were persisted at/after kickoff; 0 have snapshot time at/after persistence; 0 strict future rows/events; latest strict persistence `2026-10-13 14:48:53.157404+00`.
- `public.league_finished_results`, `league='SERIE_A'`, `season='2026-2027'`: identity-only metadata query returned 143 raw rows, 140 canonical identities after the existing `Atalanta BC -> Atalanta` alias, 3 alias rows, 2026-08-22 through 2026-12-07. Only date and team names were selected; no score/result/settlement fields were read.
- The previous diagnostic query using `league ILIKE '%serie a%'` was invalid for this schema because the stored key is `SERIE_A`; the corrected exact-key query above is the evidence. No new strict future quote exists.

### Saved-quote pagination and deterministic CI caveat

- Draft child [#1182](https://github.com/MaksimBlud/football-ai/pull/1182) is exact HEAD `e59b21aa3258270343aa907a961b663d95f202eb`, based directly on #1094 HEAD `bf9a7308bf85a7074246c60c0b523b9e68eec107`. Branch-push run [#49188824380](https://github.com/MaksimBlud/football-ai/actions/runs/49188824380) passed **105 tests** and the production `.pkl` guard. This is one push validation, not a 2/2 PR-event matrix; the PR targets its parent branch, not main.
- The same run log shows the inherited frozen-shadow workflow still installs unpinned `pytest numpy pandas scipy scikit-learn requests supabase`. Runtime-lock work already exists in open stacked PRs #1116 (frozen shadow), #1122 (shared lock on the #1119/#1120 chain), and #1172 (source/forward lock on #1119). #1182 does not inherit those locks; do not call its current run a reproducible locked-runtime validation or merge it independently. Restack/reconcile it after the selected runtime-lock parent chain is reviewed.
- #1094 remains open/non-Draft with 7/7 exact-head PR validations; #1182 is its Draft child. No saved quote or forecast is created by the pagination tests.

### Frozen-model status

The original candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with unchanged 19-feature order, 20×2 weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`. Historical stability remains FAILED; prospective outcome gate remains 0/30; no independent prospective Brier/LogLoss exists and no market-superiority claim is supported.

No target outcomes were opened by this audit. No PR was merged, main was not modified, Supabase writes/DDL and paid requests were 0, production `.pkl` unchanged, and no schedules or other agent settings were changed.

## 2026-12-14 02:55 UTC — quote-pagination regression restored and current source gate rechecked

### New exact-head test correction

- Re-read PR [#1182](https://github.com/MaksimBlud/football-ai/pull/1182) against its exact parent #1094. The pagination restack had removed the parent's regression asserting that the canonical odds writer omits caller-supplied `created_at` and `id`; this was a real test-coverage regression, not a production-code defect.
- Restored the test on the existing #1182 branch. New HEAD: `8aec7326163b8758b8a309594bb31452ce36b55d`; test file blob: `5be8022067ab674d4ec6b0da0c543c5b0fabd148`.
- Exact push run [#49201640452](https://github.com/MaksimBlud/football-ai/actions/runs/49201640452) SUCCESS: **106 tests passed** and production `.pkl` diff guard passed. This remains offline/synthetic only. The workflow still installs unpinned Python 3.11 dependencies, so it is **not** a locked-runtime proof. Existing lock work is already present in #1116/#1122/#1172; do not duplicate it or merge #1182 independently.

### Current main and pre-match data checkpoint

- Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; the main `PROJECT_CONTINUITY.md` blob is still `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` and its latest heading remains 2026-10-10. This December continuity is still only on this open PR.
- Fresh read-only Supabase query of `public.odds_snapshots` for `league='SERIE_A'` returned 625 rows / 63 event IDs; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 0 future events have a strict pre-match quote; latest strict persisted row is `2026-10-13 14:48:53.157404+00`.
- Identity-only query of `public.league_finished_results` for Serie A 2026/27 returned 143 raw fixture identities (140 canonical identities after the existing `Atalanta BC -> Atalanta` alias), from 2026-08-22 through 2026-12-07. Only date and team names were selected; no score, result, settlement or target-outcome fields were selected.
- Original Forward-Only #49180302957 and Current-Form Forward-Only #49180949036 both completed SUCCESS on main but each reported 0 saved quotes and 0 shadow forecasts. The current-form source artifact remains quarantined because main still parses the complete raw season CSV and archives raw bytes; #1143/#1144/#1154/#1156/#1181 remain the existing correction chain.

### Rights and containment

- The official Football-Data fair-use notice was rechecked in the existing #1119 rights comment: free CSV access is limited to personal/academic use and light automated retrieval no more than twice weekly; it is not cleared for commercial or AI data-training use. Main still has daily current-form source capture (10 historical CSVs plus current season) and daily free diagnostic (10 historical CSVs), so the current automated pattern is not rights-cleared.
- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open/non-Draft at exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; its 8 PR validation workflows passed. It keeps existing cron expressions but default-denies live source/quote/inference steps and scopes credentials. HUMAN-MERGE only.
- Supabase security advisory still reports RLS disabled on `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`. No DDL or writes were performed; enabling RLS without designed policies could block existing access.

### Scientific boundary

No prospective quote or forecast was created. Feature-input metadata count is not the evaluation gate: prospective outcome gate remains 0/30. No protected target outcome was read. Frozen candidate, 19 features, weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED, NO_BET and no-promotion remain unchanged. No merge, main write, Supabase write/DDL, paid request, production artifact change, schedule change or other-agent setting change was performed.


## 2026-12-14 04:00 UTC — quote-date freshness restack and exact-head validation

### New V2 correctness restack

- Created Draft child [#1183](https://github.com/MaksimBlud/football-ai/pull/1183) on the secure current-form chain, parent #1174 exact HEAD `476a8a628e383681a32bd701ddbed521d1d4124c`.
- New exact HEAD: `01781b0c531f479aaf8cacc1dfd0f244d7d735d1`; exactly 3 commits ahead, 0 behind, and 3 changed files.
- Review of #1181 found its freshness comparison used `match_date < kickoff.date()`. That can falsely require a match completed after a saved quote but before the later fixture's kickoff. #1183 uses the point-in-time date-only cutoff `match_date < quote_time.date()`; same-day rows remain excluded because the source has no reliable result-completion clock.
- Regression tests cover both sides: missing pre-quote identities block; post-quote/pre-kickoff identities do not stale the quote; missing metadata fails closed; the Supabase metadata reader selects only `match_date, home_team, away_team`.
- #1183 inherits #1156 → #1159 → #1160 → #1161 → #1162 → #1163 → #1173 → #1174, including source-job provenance, canonical-main guards, no-redirect metadata, bounded CSV/ZIP streaming, ZIP expansion limits and the Python 3.12 forward runtime lock.
- Exact-head push run [#49209028433](https://github.com/MaksimBlud/football-ai/actions/runs/49209028433): SUCCESS, 393 frozen/source tests + 52 rights/preflight tests, production `.pkl` guard PASS.
- Exact-head PR run [#49209053696](https://github.com/MaksimBlud/football-ai/actions/runs/49209053696): SUCCESS, 393 + 52 tests, `.pkl` guard PASS.
- Exact-head PR run [#49209053717](https://github.com/MaksimBlud/football-ai/actions/runs/49209053717): SUCCESS, 406 tests, `.pkl` guard PASS.
- #1181 has been marked superseded by #1183; do not merge #1181 independently. #1183 remains Draft and HUMAN-MERGE only.

### Runtime lock evidence

- PR [#1171](https://github.com/MaksimBlud/football-ai/pull/1171), HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`, remains open/non-Draft and based directly on main.
- Its exact run [#48960602276](https://github.com/MaksimBlud/football-ai/actions/runs/48960602276) installed all 48 locked package versions exactly as recorded in `requirements/v2-core-py311.lock`; `pip` and `setuptools` were the two environment-managed extras. The run's 12 core regression tests passed and the no-`.pkl` diff guard passed. This validates package-version parity for that workflow, not wheel-hash reproducibility or the Python 3.12 forward runtime.

### Fresh main and pre-match-only database checkpoint

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This addendum is on #1121 only.
- Fresh SELECT-only Serie A metadata: 143 raw fixture identities for 2026/27, 22 August–7 December; no score/result columns selected.
- Fresh SELECT-only Serie A odds aggregate: 625 rows / 63 event IDs; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; 5 fail strict persistence chronology; 0 future events have a saved quote satisfying that condition; latest strict persisted snapshot `2026-10-13 14:48:53.157404+00`.
- Latest main original-forward run remains [#49180302957](https://github.com/MaksimBlud/football-ai/actions/runs/49180302957): SUCCESS, 3,800 historical rows, 0 quotes and 0 forecasts. Latest main current-form forward remains [#49180949036](https://github.com/MaksimBlud/football-ai/actions/runs/49180949036): SUCCESS, 140 archived current-season rows, 0 quotes and 0 shadows. No later V2 scheduled run was present for the unchanged main SHA at this checkpoint.
- Main's current-form source capture still reads the full CSV through pandas, accesses `FTR`, and archives the raw response. Artifacts #16695372223 and #16704386182 remain quarantined. Existing #1143/#1144 fixes are not in main; #1183 does not claim live-source remediation or prospective proof.

### Frozen-model boundary

Original candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 features, 20×2 weights, original scaler/imputer, `active_lambda=0`, `shadow_lambda=1`. Historical stability remains FAILED; prospective outcome gate remains 0/30; no independent prospective Brier/LogLoss exists. No target outcomes were opened. No Supabase writes/DDL, paid API calls, production `.pkl` changes, merge, main change, schedule change or other-agent configuration change occurred.

### Supabase security advisory

The read-only schema audit still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No DDL or grants were changed. Remediation requires owner-reviewed policies before enabling RLS; do not apply a blanket enablement without policy design.


## 2026-12-14 04:50 UTC — all-league pre-match quote availability recheck

### Fresh main / workflow state

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main write or merge occurred.
- Fresh scheduled-run query shows the latest V2-specific main runs are still Original Forward-Only [#49180302957](https://github.com/MaksimBlud/football-ai/actions/runs/49180302957) and Current-Form Forward-Only [#49180949036](https://github.com/MaksimBlud/football-ai/actions/runs/49180949036), both SUCCESS but with zero saved quotes and zero V2 previews. The newer scheduled jobs visible in the API are unrelated results-sync/ledger workflows; their outcome data was not opened.
- Main's current-form capture implementation remains unsafe for the embargo: it parses the full raw CSV with pandas, reads `FTR` before date-prefix filtering, and writes the original raw bytes to the artifact. Exact source lines remain 123, 135, 202 and 211 in `serie_a_v2_current_form_source_capture.py`. The current-form fixes remain in the open stacked chain, not main. Do not treat the current main source artifacts as eligible V2 prospective evidence.

### Fresh all-league saved-quote metadata (read-only)

- A SELECT-only aggregate on `public.odds_snapshots` returned counts by league and no odds payload/probability, result, score, or settlement columns.
- Across all nine listed league groups, **strict future pre-match saved quotes = 0 rows and 0 events** under the predicate `commence_time_utc > now()`, `snapshot_time_utc < commence_time_utc`, and `snapshot_time_utc < created_at < commence_time_utc`.
- Serie A: 625 saved rows / 63 event IDs; latest snapshot time `2026-10-13 14:48:53.042620+00`; zero strict future pre-match rows/events.
- Other league groups also returned zero strict future pre-match rows/events. Latest recorded snapshot timestamps remain in September/October 2026; no fresh future quote stream is available for V2.
- This is an availability/provenance aggregate only. It is not a forecast sample and does not open any 2026/27 target outcomes.

### V2 branch status and scientific boundary

- [#1183](https://github.com/MaksimBlud/football-ai/pull/1183) remains Draft at exact HEAD `01781b0c531f479aaf8cacc1dfd0f244d7d735d1`; exact-head push/PR checks #49209028433, #49209053696 and #49209053717 are SUCCESS (393+52, 393+52, and 406 tests respectively; production `.pkl` guard PASS).
- [#1182](https://github.com/MaksimBlud/football-ai/pull/1182) remains Draft at `8aec7326163b8758b8a309594bb31452ce36b55d`; push run #49201640452 passed 106 tests, but its own description correctly says this is not the pinned Python 3.12 runtime proof.
- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open/non-Draft at `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; no merge has occurred. The current main source-capture workflow remains live until a human reviews/merges the root hold.
- Frozen candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 features and 20×2 weights unchanged; `active_lambda=0`, `shadow_lambda=1`; historical stability FAILED; prospective outcome gate 0/30; no independent prospective Brier/LogLoss.
- No quote values or target outcomes were selected. No source download, paid provider request, Supabase write/DDL, production `.pkl` change, schedule change, main update or merge was performed.


### Additional free-source screen — Football API complimentary tier

- Official Football API documentation states the complimentary key is limited to the current-season Premier League, 50 calls/day, 10/minute; other competitions and historical seasons require the $29/month membership. The free key is therefore not a source for the Serie A-only MARKET_ANCHOR_1X2_V2 cohort.
- Its match-stats endpoint documents shots, shots on target, possession, passes, corners, fouls, offsides, cards and xG, but the complimentary coverage boundary remains Premier League only. No account/key was created and no API request was made.
- Public terms were not treated as an affirmative commercial/AI-training licence. Since the free plan does not cover Serie A, this candidate is rejected for the current V2 source chain without spending time on an integration.
- Official evidence: https://footballapi.org/key ; https://footballapi.org/documentation ; https://footballapi.org/documentation/match-stats ; https://footballapi.org/terms .


## 2026-12-14 06:05 UTC — PitchAPI terms and schema refresh

- Existing [PitchAPI source audit PR #1151](https://github.com/MaksimBlud/football-ai/pull/1151) was refreshed against the current official terms and OpenAPI docs; it remains **Draft / HOLD** at exact HEAD `4e0a7e43e9c83f3817066b2ce26204c960a0ad59`.
- Current terms page says **Last updated 11 December 2026**. It permits commercial products and redistribution of returned data, but expressly disclaims ownership of third-party competition data, grants no exclusive rights, and does not identify upstream suppliers or their sublicensing chain. Provider-side permission therefore does not clear upstream rights for raw retention or the public prediction site.
- Free tier remains 15,000 requests/day and 600/min across 77 leagues/endpoints, limited to current + previous European seasons (2025/26 and 2026/27). This may be a current-form candidate window only; it cannot provide the six prior seasons required by the frozen historical stability protocol.
- OpenAPI still exposes generic string `MatchStatItem.key/title/home/away/format_type` fields without enumerated stat keys, and nullable `MatchSummary.status` without a final-status enum. `status=played` means kicked off, not necessarily finished. Exact corner keys, second-yellow convention, per-fixture completeness, team identity parity and all-19 feature parity remain unverified.
- Added three offline regression assertions for current terms, free-plan historical limit and generic stat-schema HOLD. Exact-head push audit [#49223979512](https://github.com/MaksimBlud/football-ai/actions/runs/49223979512) and PR audit [#49223983945](https://github.com/MaksimBlud/football-ai/actions/runs/49223983945) both SUCCESS; all six additional repository PR validations also SUCCESS (7/7 PR-event checks).
- No account/key created, no API request/sample/download, no paid plan, no The Odds API call, no Supabase operation, no protected target-outcome read, no model inference/training, no production `.pkl` change, no main change, no schedule change and no merge.
- The decision remains **HOLD**. This audit CI validates documentation and assertions only; it does not qualify PitchAPI for integration or establish V2 performance.


### Additional free-source screen — Forecast.Zone (2026-12-14)

- The public data page states that Forecast.Zone datasets are CC BY 4.0 and include Serie A club season totals from 2010/11 through 2026/27, including goals, cards, fouls, corners and shots on target. Required attribution is documented by the publisher.
- The same page explicitly describes the club files as **season-level totals and averages, never match-by-match**. The data therefore cannot reconstruct the original V2 rolling `last5`, `last10` and `venue5` features, nor can it establish per-match source-before-quote timestamps.
- Decision: **not a V2 feature source**. Do not mix season aggregates into the frozen 19-feature contract or use them as a substitute for point-in-time match records. No file was downloaded and no result data was read.
- Official evidence: https://forecast.zone/data (reviewed 2026-12-14; CC BY 4.0 terms and dataset scope are stated on the publisher page).


## Fresh main / pre-match-only recheck — 2026-12-14 10:52 UTC

This checkpoint supersedes earlier same-day metadata counts only where explicitly noted. All Supabase reads below were SELECT-only and restricted to pre-match odds metadata; no odds prices, scores, target outcomes, settlement fields or current-season raw CSV contents were selected or opened.

### Main and frozen V2

- Current `main` remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (last commit 2026-12-06 11:05:01 UTC, an accidental-test-file revert). The main `PROJECT_CONTINUITY.md` blob remains `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this checkpoint is on this documentation PR branch only.
- Frozen candidate JSON still declares artifact SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered `ALL_FOOTBALL` features, 20×2 weights, 3,799 training rows through 2026-06-30, unchanged scaler/imputer, `active_lambda=0`, `shadow_residual_lambda=1`, and `stability_gate_passed=false`.
- The live main feature-builder blob is still the exact pinned `historical_football_signal_lab.py` blob `401b3a0893371bfa4a488ec92a4a54af2678c8f7`. No candidate, feature, weight, scaler/imputer or production `.pkl` changes were made.

### Latest real main V2 runs and logs

- Original Forward-Only [run #49180302957](https://github.com/MaksimBlud/football-ai/actions/runs/49180302957), 2026-12-13 23:42 UTC: job SUCCESS; **71 tests passed**. The independent old-season source attestation verified artifact `16698320290`, parent source run `49165667636`, 10 pre-prospective CSVs / 3,800 historical matches and the source archive SHA. The actual forward step reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, 0 paid calls and 0 Supabase writes. This is a source-only success, not a forecast.
- Current-Form Forward-Only [run #49180949036](https://github.com/MaksimBlud/football-ai/actions/runs/49180949036), 2026-12-13 23:49 UTC: job SUCCESS; **53 tests passed**. Its log verified source artifact `16695372223`, SHA-256 `fb1168e4a7383fabb937ed1064990e5eff571f8787d58d31c203ac5998ba2cbf`, parent source run `49159555865` / exact main SHA, 10 old-season CSVs + 140 current-season rows, 3,940 total historical rows, and a 12,111-second source age at verification. It still reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, 0 paid calls and 0 writes.
- **Embargo warning remains binding:** current main `serie_a_v2_current_form_source_capture.py` still materializes the full CSV with pandas, reads `FTR` before date filtering, and writes the unfiltered raw response to the artifact. The current-form forward job actually downloads/verifies that artifact. Its `target_outcomes_read=false` counter is therefore not sufficient proof that protected same-day/future result tails were never parsed. Artifact `16695372223` and dependent output `16704386182` remain quarantined/unusable; neither was downloaded or opened in this recheck. The date-prefix / filtered-archive fixes in #1143/#1144 are still off main. Do not dispatch another live source/forward run while the root hold and provider-rights chain remain unresolved.

### Fresh Supabase pre-match chronology aggregate

Project status: `ACTIVE_HEALTHY`. Query source: `public.odds_snapshots`; selected only league, event identity, snapshot/persistence/kickoff timestamps and aggregate counts.

- **3,966** saved snapshots across **327** event IDs.
- **3,915** satisfy strict `snapshot_time_utc < created_at < commence_time_utc`.
- **0** future events have a strict saved pre-match quote.
- All **51** non-strict rows have `created_at >= commence_time_utc`; **0** rows have `snapshot_time_utc >= created_at`. Thus the current exclusions are late-persisted-after-kickoff rows, not snapshots whose provider timestamp follows persistence.
- Latest strict snapshot remains Serie A `2026-10-13 14:48:53.042620 UTC`; no newer strict pre-match quote is present.
- The strict chronology is necessary but not a tamper-proof receipt: privileged service-role UPDATE can mutate `created_at`, and no immutability trigger was established. #1094's ordering check must not be described as independent immutable proof. Source archive SHA + authenticated successful source-parent completion before each quote remain separate evidence requirements.

### Exact-head PR state and merge order

- #1119 remains the direct-main, non-Draft root default-deny hold at `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; exact PR-event matrix **8/8 SUCCESS**, plus exact-head push validation SUCCESS. It is still open and mergeable. It preserves cron definitions but defaults live access off, scopes credentials, gates live steps and artifact uploads. HUMAN-MERGE only.
- #1120 is its provider-rights/private-storage child at `5a38cd338f4b89db4735374835d84b6d6eaaf84b`; do not merge before #1119. Rights manifest still denies Football-Data automated capture/inference, and the repository is public.
- Direct-main non-Draft candidates: #1092 HEAD `809f21f3994c4c996ddea6fa3e3edaa4ae0c45b8` (**7/7 exact PR checks SUCCESS**); #1094 HEAD `bf9a7308bf85a7074246c60c0b523b9e68eec107` (**7/7 SUCCESS**); #1171 HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd` (**7/7 SUCCESS**). These are separate code/runtime changes; owner review and manual merge only.
- #1172 HEAD `39cf0c7140af82e46e759d756f07a3caee24a6f2` has a successful exact-branch push run #49000510883 but **no PR-event runs**; it remains Draft and a child of #1119.
- #1182 HEAD `8822afd4f1d608bd7db1d3381b7f328eb4d16d5e` has a successful exact-branch push run #49243128564 (108 tests, pinned Python 3.11.18, clean `pip check`) but **no PR-event runs**; it remains Draft and a child of #1094.
- #1183 HEAD `01781b0c531f479aaf8cacc1dfd0f244d7d735d1` has 2/2 exact-head PR workflow runs SUCCESS but remains Draft in its stacked source chain.
- No V2 scheduled main run occurred in the checked 2026-12-14 slots. Latest V2 main runs remain #49180302957 and #49180949036 above.

### Scientific status / safety

The prospective target-outcome gate remains **0/30**; historical stability remains FAILED. No independent prospective Brier/LogLoss exists. No current-season target outcome was opened by this recheck; no prediction, bet, refit, threshold selection or promotion was performed. No Supabase write/DDL, paid API call, production `.pkl` change, main update, merge, cron edit or other-agent setting change occurred.

### Supabase odds_snapshots schema integrity warning — 2026-12-14

A separate schema-only audit of the same pre-match quote table found a destructive privilege that is not visible from row-level policies alone:

- `public.odds_snapshots` has RLS enabled, but `FORCE ROW LEVEL SECURITY=false`.
- The only policy returned by `pg_policies` is bounded anon SELECT; no authenticated policy was returned.
- `authenticated` nevertheless has table-level INSERT, UPDATE, DELETE and **TRUNCATE** grants (plus SELECT/REFERENCES/TRIGGER).
- `created_at` defaults to `now()`; the table has no triggers. A privileged service-role writer can still alter the timestamp; it is not an immutable receipt.
- PostgreSQL TRUNCATE is not governed by row-level security. The authenticated TRUNCATE grant therefore remains a table-wide destructive capability even though ordinary authenticated row operations have no matching policy.

This is an owner/security remediation issue, not permission for this research task to change grants, policies, triggers or schema. No DDL or write was executed. Do not treat `created_at` as tamper-proof source-before-quote evidence; retain the independent GitHub source-artifact digest and authenticated successful source-parent completion checks.

## Fresh main / pre-match-only recheck — 2026-12-15 10:52 UTC

This checkpoint is based on fresh GitHub main, exact GitHub Actions job logs, and SELECT-only Supabase metadata. It supersedes earlier same-day counts only where explicitly stated. No odds prices, scores, target outcomes, settlement fields, or raw current-season CSV/artifact bytes were read.

### Main, continuity, and frozen original V2

- Main is still `84c9f61e0750e73d052a600b201c04a912edb5ae` (last commit 2026-12-06 11:05:01 UTC). The main `PROJECT_CONTINUITY.md` blob is still `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; its newest main entry is 2026-10-18. This new checkpoint is documentation-only on this PR branch.
- Repository API reports `private=false` / `visibility=public`. No visibility or storage setting was changed.
- Frozen candidate SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered original features, 20×2 weights, 3,799 training rows through 2026-06-30, original scaler/imputer, `active_lambda=0`, `shadow_lambda=1`. Historical stability remains FAILED; the separate prospective outcome-evaluation gate remains 0/30. No candidate/weight/feature/production artifact changed.

### Fresh main V2 workflow runs and exact job logs

- Original V2 Forward-Only [run #49466866004](https://github.com/MaksimBlud/football-ai/actions/runs/49466866004), 2026-12-15 04:55 UTC: job SUCCESS; all steps completed. Its real source attestation verified artifact `16831512902`, created by successful free-source run `49438131424`, 10 pre-prospective CSVs / 3,800 historical matches, and source ZIP SHA-256 `e48068eba05c8e80802efd691dc1f086bc3b9db2c43c7263f455c9811195986c`. Actual quote step reported `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, `supabase_writes=0`. This is a genuine historical-source attestation, not a forecast.
- Current-Form Source Capture [run #49420623933](https://github.com/MaksimBlud/football-ai/actions/runs/49420623933), 2026-12-14 23:34 UTC: job SUCCESS. Its output reported 10 historical CSVs / 3,948 historical rows, 148 current-season prior-day CSV rows, but only 140 completed identities in the feature-input metadata gate. Source artifact `16824506079`, SHA-256 `c5c57e5f4cce53bf67dacfcc05d526fc9abe4dbed3a7ced6fe415e34d0c03be5`. The 148/140 discrepancy remains unresolved; exact identity sets were not opened or compared in this recheck.
- Current-Form Forward-Only [run #49468680062](https://github.com/MaksimBlud/football-ai/actions/runs/49468680062), 2026-12-15 05:09 UTC: job SUCCESS; 53 offline tests passed. It authenticated the above source artifact and parent run, but reported `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, `paid_provider_calls=0`, and `production_or_supabase_writes=0`. The source archive was 20,099 seconds old at verification and had 148 CSV rows versus a 140-identity capture gate.
- The latest main current-form source-capture run found in the last 100 Actions runs is still #49420623933 from 2026-12-14 23:34 UTC; no newer main source-capture run was found. The latest main current-form forward run is #49468680062 above. No artificial quote or workflow dispatch was used.

### Fresh Supabase metadata-only recheck

Project `besxwboamipygwvrsblz` is ACTIVE_HEALTHY. Both queries were SELECT-only and deliberately excluded score/result/odds-value columns.

- `league_finished_results`, Serie A 2026/27: **153 rows / 153 distinct (match_date, home_team, away_team) identities**, date span 2026-08-22 through 2026-12-14; `source` missing/blank on **142/153**; `source_updated_at_utc` missing on **153/153**; latest `persisted_at_utc` 2026-12-15 09:58:18.790707 UTC. `persisted_at_utc` is not treated as a first-observed source clock or immutable receipt.
- `odds_snapshots`: **3,915** strict `snapshot_time_utc < created_at < commence_time_utc` rows across **327** events; **51** rows persisted at/after kickoff; **0** rows with snapshot time at/after persistence; **0** future strict pre-match rows / events; latest strict pre-match persistence 2026-10-13 14:48:53.157404 UTC.
- The current identity metadata has advanced beyond the 2026-12-14 23:34 source-capture observation. A new quote dated 2026-12-15 would require a source captured after the relevant prior-day fixtures became observable and an exact identity/freshness check. The old 148-row artifact is not presumed complete for a later quote. No protected outcome values were selected.

### Current source-before-quote and rights blockers

- Main `.github/workflows/serie-a-v2-forward-preview.yml` and `.github/workflows/serie-a-v2-current-form-forward-preview.yml` still expose Supabase secrets at job scope and retain unconditional `if: always()` artifact upload. The original-forward workflow also retains scheduled and manual triggers. These are current-main facts, not claims about the held PR branches.
- Root-hold [PR #1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open/non-Draft on exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; its eight PR validations succeeded. It keeps existing schedules but defaults live access off, scopes credentials, and gates live source/quote/inference and artifact uploads. HUMAN-MERGE only.
- [PR #1120](https://github.com/MaksimBlud/football-ai/pull/1120) remains the rights/private-storage child of #1119 at exact HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`; its push and PR validation succeeded. The public repository fails the private-artifact requirement.
- Updated rights evidence [PR #1186](https://github.com/MaksimBlud/football-ai/pull/1186) is Draft, exact HEAD `1067f200e52b1c8d1fd293736a3961797cc43351`, one commit ahead of #1120. Exact push run [#49475389055](https://github.com/MaksimBlud/football-ai/actions/runs/49475389055) and PR run [#49475489264](https://github.com/MaksimBlud/football-ai/actions/runs/49475489264) both SUCCESS. The 2026-12-14 Football-Data policy notes still explicitly deny automated source capture and inference; provider authorization is null. The notes are local paraphrases, not a licence.
- Quote-time identity/source restack [PR #1187](https://github.com/MaksimBlud/football-ai/pull/1187) is Draft at exact HEAD `034bf1667108db1eea7d2767289a9c0b0dcb10dc`, four commits ahead / zero behind #1180 HEAD `9fda8e7bc882dd1474aa0e734ab9be324edb0b91`. Exact push run [#49492296730](https://github.com/MaksimBlud/football-ai/actions/runs/49492296730), PR run [#49492317794](https://github.com/MaksimBlud/football-ai/actions/runs/49492317794), and Market Anchor run [#49492317826](https://github.com/MaksimBlud/football-ai/actions/runs/49492317826) all SUCCESS. This branch carries bounded transport/archive protections, capture-time exact current-form identity-set matching with manifest SHA attestations, and quote-time freshness checks before saved-quote reads. It is offline CI evidence only; no live capture or quote was used.
- #1187 does **not** contain the newer #1186 rights-evidence commit. GitHub compare #1186 HEAD...#1187 HEAD reports DIVERGED (137 ahead / 1 behind, merge base #1120). Do not merge #1187 independently or use it to authorize live access; restack only after the parent/root and rights chain is reviewed.
- Read-only odds-storage audit [PR #1184](https://github.com/MaksimBlud/football-ai/pull/1184) and current-form metadata provenance audit [PR #1185](https://github.com/MaksimBlud/football-ai/pull/1185) remain open. Their findings do not authorize any Supabase schema/grant change.

### Scientific status and safety

No new prospective quote or shadow forecast was captured. No target outcomes were read or scored. No independent prospective Brier/LogLoss exists; no superiority claim is supported. No paid provider request, Supabase write/DDL, production `.pkl` change, main update, merge, schedule change, bet, publication, refit, threshold tuning, or other-agent setting change occurred. Do not dispatch another live source/forward run while rights/private-storage authorization and the root hold remain unresolved.


### Critical current-main current-form parser correction — 2026-12-15 10:56 UTC

A fresh source-code read on the unchanged main SHA confirms that the successful 2026-12-14/15 Current-Form runs cannot be described as proof that same-day/future protected result fields were never opened:

- Main `serie_a_v2_current_form_source_capture.py` blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` calls `pd.read_csv(BytesIO(raw))` on the entire current-season response before date filtering, then reads `FTR` for the full frame. `capture_source_archive()` subsequently writes the **entire raw response** with `current_path.write_bytes(raw)` and parses it again for the source-row count.
- Main `serie_a_v2_current_form_forward_capture.py` blob `326ac1921ce901a31aa6d73e6cbddb0782071964` uses `z.read(CURRENT_FILENAME)` to read the full archived current-season CSV before validation.
- Therefore `target_outcomes_read=false` / `target_outcomes_scored=false` in the workflow summaries are not sufficient evidence of outcome-free processing. The feature-input identity gate had passed at 140, but the code still parsed same-day/future CSV result tails that are not lawful lagged inputs at capture time. The 2026-12-14 artifact `16824506079` and dependent main forward output are quarantined/unusable for prospective V2 inference/evaluation. This audit did **not** download/open either artifact or inspect any result values.
- The secure current-form source implementation inherited by #1187 is materially different: branch blob `de79cca531426fffd2ebfa30a7c9e4e8a20cff65` reads the date prefix first and never passes same-day/future row tails to `csv.reader`; it hashes the raw response but archives only filtered prior-day rows, requires exact Supabase/CSV fixture-identity set equality, and pins both identity-set digests in the manifest. Its synthetic sentinel regression proves future result tokens never reach the result parser. This is offline branch evidence only, not a live deployment or permission to capture Football-Data.
- Do not dispatch the current main current-form source/forward workflow again. Keep live access default-denied until root hold, provider rights, private artifact storage, and the secure source chain are manually reviewed in order.



## 2026-12-15 12:54 UTC — Serie A-only quote ledger, fresh main runtime, and exact merge state

### Main and frozen original candidate

- Canonical main remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (latest commit 2026-12-06 11:05:01 UTC).
- Main `PROJECT_CONTINUITY.md` remains the 2026-10-18-era blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`; this entry is on the existing research continuity branch only.
- Frozen candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: original 19 features / 20x2 weights, `active_lambda=0` market fallback, `shadow_lambda=1` research-only. Historical stability remains FAILED; prospective outcome-evaluation gate remains 0/30. No Brier/LogLoss superiority claim is supported.

### Fresh SELECT-only Supabase pre-match ledger (2026-12-15 12:54 UTC)

Queries selected only quote/event chronology metadata and current-season fixture identity/source metadata. No prices, goals, scores, result codes, settlements, predictions, or target outcomes were selected.

- `public.odds_snapshots`, **SERIE_A only**: 625 total rows; **620** satisfy strict `snapshot_time_utc < created_at < commence_time_utc`; 63 distinct events; 5 rows have `created_at >= commence_time_utc`; 0 rows have `snapshot_time_utc >= created_at`; 0 future events have a strict pre-match snapshot. Latest strict Serie A snapshot remains **2026-10-13 14:48:53.042620 UTC**.
- The often-quoted **3,915 strict snapshots / 327 events** is the cross-league total, not the original V2 Serie A cohort. The per-league aggregation confirms Serie A contributes 620 / 63. Keep V2-specific reporting scoped to Serie A.
- `public.league_finished_results`, Serie A 2026/27 identity/source metadata with `match_date < current_date`: 153 rows / 153 distinct raw fixture identities, 2026-08-22 through 2026-12-14; 142 rows lack `source`; all 153 lack `source_updated_at_utc`; latest `persisted_at_utc` is 2026-12-15 09:58:18.790707 UTC. Persistence time is not first-observed provenance.

### Fresh real main GitHub Actions evidence

- Original Forward [run #49466866004](https://github.com/MaksimBlud/football-ai/actions/runs/49466866004), main SHA above, SUCCESS. Real source attestation: artifact `16831512902`, ZIP SHA-256 `e48068eba05c8e80802efd691dc1f086bc3b9db2c43c7263f455c9811195986c`, 10 old-season CSVs / 3,800 historical matches. Forward step: `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, paid calls 0, Supabase writes 0.
- Current-Form Source Capture [run #49420623933](https://github.com/MaksimBlud/football-ai/actions/runs/49420623933), SUCCESS. It reported feature-input identity gate 140 and current-season rows 148; artifact `16824506079`, ZIP SHA-256 `c5c57e5f4cce53bf67dacfcc05d526fc9abe4dbed3a7ced6fe415e34d0c03be5`. This is not current identity parity: the fresh identity-only Supabase query now returns 153. Do not reuse the artifact for new V2 inference/evaluation.
- Current-Form Forward [run #49468680062](https://github.com/MaksimBlud/football-ai/actions/runs/49468680062), SUCCESS. It authenticated artifact `16824506079` and its parent, but the report still used the old 140-gate / 148-row manifest (source age 20,099 seconds at verification); `quotes_seen=0`, shadow forecasts 0, target outcomes read/scored false, paid calls 0, Supabase writes 0. Because its source artifact was produced by the unsafe main parser below and lacks exact parity with the current 153-identity set, this run is not prospective V2 evidence.

### Current-main code paths still require the secure branch implementation

- Main `serie_a_v2_current_form_source_capture.py` blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still calls `pd.read_csv(BytesIO(raw))` on the full current-season response before date filtering, inspects `FTR`, and archives the full raw response. The Dec-14 source artifact and dependent main forward output remain quarantined for prospective use.
- Main `serie_a_v2_current_form_forward_capture.py` blob `326ac1921ce901a31aa6d73e6cbddb0782071964` verifies the latest source artifact before quote access, but then unconditionally creates the Supabase client and calls `fetch_saved_upcoming_serie_a_quotes`; it does not first require a successful pinned quote-collector job started after source completion. A zero `quotes_seen` count is not proof that no quote-table read occurred.
- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still reads saved quotes before source discovery/parent verification.
- Secure source-first/current-form identity and post-source collector gating are present in research branch [PR #1187](https://github.com/MaksimBlud/football-ai/pull/1187), including date-prefix-only parsing, filtered prior-day archive, exact Supabase/CSV identity-set equality and SHA, and sentinel regressions. This is branch/CI evidence only; it is not live permission or live proof.

### Exact open-PR state and human-merge boundary

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), root default-deny hold, HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: **9/9** exact-head checks SUCCESS; non-Draft, base main. Keeps existing schedules but gates live access and credentials.
- [#1120](https://github.com/MaksimBlud/football-ai/pull/1120), provider-rights preflight child, HEAD `5a38cd338f4b89db4735374835d84b6d6eaaf84b`: **2/2** checks SUCCESS; remains a child of #1119.
- [#1186](https://github.com/MaksimBlud/football-ai/pull/1186), Dec-14 rights-evidence refresh, HEAD `1067f200e52b1c8d1fd293736a3961797cc43351`: **2/2** checks SUCCESS; still denies automated capture/inference pending provider-issued authorization and private storage.
- [#1187](https://github.com/MaksimBlud/football-ai/pull/1187), source freshness / secure current-form chain, HEAD `034bf1667108db1eea7d2767289a9c0b0dcb10dc`: **4/4** exact-head checks SUCCESS, but diverged from #1186 (137 ahead / 1 behind); do not merge standalone. Restack/revalidate after its rights parent is resolved.
- [#1171](https://github.com/MaksimBlud/football-ai/pull/1171), independent original-core runtime lock, HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`: **7/7** exact-head checks SUCCESS; 3 files only (core shadow workflow, exact Python 3.11.18 dependency lock, lock regression test), no candidate/weight/production artifact change. This is a separate manual-review candidate.
- [#1121](https://github.com/MaksimBlud/football-ai/pull/1121) continuity/source-rights audit branch before this entry: HEAD `4e18534a9381d5a84e3aaff8c779cbe432bf01d4`, 9/9 checks SUCCESS. This commit updates only this continuity file; new exact-head CI must finish before any merge decision.

No PR was merged and main was not changed. No Supabase write/DDL, paid API call, production `.pkl` change, target-outcome read, bet, publication, refit, threshold tuning, schedule change, or other-agent setting change was performed.

## 2026-12-15 15:50 UTC — independent original-forward artifact digest cross-check

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; no main update was made.
- Downloaded only the 1.46 KB JSON attestation artifact from Original Forward run [#49466866004](https://github.com/MaksimBlud/football-ai/actions/runs/49466866004). Its GitHub artifact ID is `16845192427`; GitHub API digest `sha256:e48068eba05c8e80802efd691dc1f086bc3b9db2c43c7263f455c9811195986c) matches the locally computed SHA-256 of that exact ZIP. The ZIP contains only `serie_a_v2_forward_source_checked.json` and `serie_a_v2_real_source_attestation.json`; no match rows or target outcomes.
- The attestation names historical source artifact `16831512902` from successful run `49438131424`, with SHA-256 `408db8cc4e5876b5843f6677bf7c6a797b859d65c87d7581ed775bbe1a0fe2e8`. A separate GitHub artifact-metadata read for `16831512902` returns the same digest. The attestation also pins source run head SHA to current main and the original frozen candidate SHA to `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- The verified historical archive represents 10 pre-prospective CSVs / 3,800 historical matches. Its attestation explicitly reports `old_season_only=true`, `protected_2026_27_results_read=false`, `quotes_read=0`, `forecasts_created=0`, and `supabase_reads=0`. The forward report separately records `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, and `supabase_writes=0`.
- This is an independently verified two-level artifact-integrity chain, **not** a source-before-quote evaluation: there were no quotes and no prospective forecasts. It does not advance the 30-event gate.
- Fresh identity-only Supabase aggregate: 153 raw Serie A 2026/27 rows collapse to 150 canonical identities under the frozen Atalanta BC alias; 10 raw/canonical identities have match dates after 2026-12-07, and all 10 lack both `source` and `source_updated_at_utc`. The current-form archive remains 148 CSV rows / 140 capture-gate identities and is not accepted for new inference. No outcome, score, price, settlement, or prediction columns were selected.
- A separate future-quote aggregate still returns zero Serie A future snapshots and zero future strict pre-match events. The last stored Serie A strict pre-match snapshot remains 2026-10-13 14:48:53 UTC.

No Supabase write/DDL, paid provider request, production `.pkl` change, model/weight/feature change, target-outcome read, inference, merge, main update, schedule change, or other-agent setting change occurred. The original V2 remains research-only: historical stability FAILED, prospective outcome gate 0/30, `active_lambda=0`, `shadow_lambda=1`.

## 2026-12-15 16:00 UTC — original-forward source-first implementation and ancestry review

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `serie_a_v2_forward_capture.py` still reads saved quotes before source discovery and parent-run verification; no workflow was dispatched.
- The original-forward source-before-quote implementation is already developed in Draft [#1098](https://github.com/MaksimBlud/football-ai/pull/1098), with dependent source-only collector / budget / pagination chain [#1099](https://github.com/MaksimBlud/football-ai/pull/1099) → [#1100](https://github.com/MaksimBlud/football-ai/pull/1100) → [#1101](https://github.com/MaksimBlud/football-ai/pull/1101). #1101 includes the source-first preflight, strict persisted-time chronology, full saved-quote pagination, shared free-source download budget, and frozen-shadow capability checks. Current exact HEAD `5ff44f87bd97ec624696f87484aded49d3160ee1` has 2/2 check-runs SUCCESS (`offline-regression`, `shadow-tests`), but the current run/check API exposes no test-count summary. The 313 source-first tests and 268 + 42 rights/shadow tests reported in comment [#7453109131](https://github.com/MaksimBlud/football-ai/pull/1101#issuecomment-7453109131) belong to superseded exact HEAD `70c63cacb372c2514122fee787ab29997275789f`; do not attribute those counts to the current HEAD.
- This is not yet merge-ready on today's root. GitHub compare results against #1101 HEAD `5ff44f87bd97ec624696f87484aded49d3160ee1`:
  - #1119 HEAD → #1101: DIVERGED, 158 ahead / 10 behind;
  - #1120 HEAD → #1101: DIVERGED, 158 ahead / 13 behind;
  - #1186 HEAD → #1101: DIVERGED, 158 ahead / 14 behind;
  - #1172 HEAD → #1101: DIVERGED, 158 ahead / 16 behind.
  All comparisons share old main base `40887ebb215730190d7a6c7a1693373ec4afcdfc`. Do not merge this source-first chain independently or use its older rights parent as current authorization.
- The separate [#1130](https://github.com/MaksimBlud/football-ai/pull/1130) is a supplemental default-deny validation branch, not a second root. Its own body confirms #1119 already gates the four active original-V2 source/forward entrypoints and covers additional recovery/shadow workflows. #1130's unique offline workflow/tests may be carried as a child after #1119; do not merge it as a competing root.
- Next engineering task: restack the existing #1098→#1101 source-first implementation and quote-reader safeguards onto the current #1119 root plus #1120/#1186 rights/private-storage chain; reconcile #1172 runtime lock, #1094 strict persisted quote time, #1096 full pagination, and exact trigger-path guards; then rerun exact-head CI. Keep live access default-denied throughout. This is a restack task, not a request to create another duplicate source-first implementation.

No changes were made to #1098–#1101, #1119, #1120, #1130, #1172, #1186 or #1187. No PR was merged; main, schedules, model, Supabase and other-agent settings were not changed.


## 2026-12-15 18:52 UTC — fresh main, source/quote, Supabase and branch-protection checkpoint

### Repository and main

- GitHub repository visibility: **public**. Default branch: `main`.
- Fresh branch API read: main is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; it is not protected (`protected=false`, `protection.enabled=false`), and required status-check enforcement is off. This is a repository-settings finding only. No branch protection, ruleset, required-check setting, workflow, schedule, or repository setting was changed.
- Root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, mergeable, exact base `84c9f61e0750e73d052a600b201c04a912edb5ae`, exact head `2ad94f559a4e43a65379d9857d7c625e6908bf6f`. Its eight PR-validation runs and separate push regression run are SUCCESS (9 workflow-run records; eight PR validation workflow names). HUMAN-MERGE only. Passing CI is not enforced by branch protection on main.
- [#1121](https://github.com/MaksimBlud/football-ai/pull/1121) is the documentation branch receiving this checkpoint; its prior exact head `39f0d947bc2274828a6c50320deb22baae56d515` had 7/7 exact-head workflow runs SUCCESS. This new documentation commit requires a fresh exact-head CI result before review.

### Fresh original-V2 runtime (main only; no new run dispatched)

Latest V2 scheduled runs found on main remain:

- [Current-Form Source Capture #49420623933](https://github.com/MaksimBlud/football-ai/actions/runs/49420623933), 2026-12-14 23:34:54 UTC: SUCCESS; 19 tests passed; candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; feature-input gate 140; current-season prior-day source rows 148; ten frozen historical CSVs / eleven source files; zero paid calls and zero Supabase writes. Artifact #16824506079 has GitHub digest `c5c57e5f4cce53bf67dacfcc05d526fc9abe4dbed3a7ced6fe415e34d0c03be5`. It remains quarantined: current main parses the full raw CSV before filtering and archives the raw bytes; do not use this artifact for inference.
- [Original Forward #49466866004](https://github.com/MaksimBlud/football-ai/actions/runs/49466866004), 2026-12-15 04:56:31 UTC: SUCCESS; 71 tests passed; 3,800 historical rows / ten old-season CSVs attested; `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, forecasts 0, no paid calls or Supabase writes.
- [Current-Form Forward #49468680062](https://github.com/MaksimBlud/football-ai/actions/runs/49468680062), 2026-12-15 05:09:54 UTC: SUCCESS; 53 tests passed; source artifact #16824506079 / SHA above and parent source job verified; `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes unread/unscored, paid calls 0, writes 0. Its source archive reports 148 current-season history rows against a 140 capture-time feature-input gate; this is not identity parity and remains quarantined.
- No later V2 scheduled run appears in the checked schedule-run list through 2026-12-15 18:52 UTC. Both source and original-forward workflows are still reported active; no manual dispatch was made.

### Fresh SELECT-only Supabase metadata (2026-12-15 18:52 UTC)

Only identity/source-clock metadata and pre-match quote chronology were selected. No goals, scores, result codes, odds prices, probabilities, settlement fields, or protected 2026/27 outcome values were selected.

- `SERIE_A / 2026-2027` in `public.league_finished_results`: 153 raw rows / 153 distinct raw fixture identities; 150 canonical identities under the already-frozen V2-local `Atalanta BC → Atalanta` alias; three alias duplicate groups; date span 2026-08-22 through 2026-12-14.
- Missing/blank `source`: 142/153. Missing `source_updated_at_utc`: 153/153. Latest `persisted_at_utc`: 2026-12-15 09:58:18.790707 UTC. The defaulted persistence clock is not immutable first-observed provenance.
- `public.odds_snapshots`, Serie A: 625 rows / 63 events; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; five are at/after kickoff; zero future events have a strict pre-match snapshot. Latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC.
- Catalog-only security check: RLS is enabled but not forced on both `league_finished_results` and `odds_snapshots`; neither has a non-internal trigger. Effective `authenticated` TRUNCATE is true on both. The policies observed are service_role SELECT/INSERT on `league_finished_results` and anon SELECT on upcoming product odds. Table privileges do not override RLS row policies, but TRUNCATE is not row-filtered. No grants, policies, triggers, DDL, or rows were changed.

### Frozen model and gates

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 original features, 20×2 weights, scaler/imputer, training fingerprint/cutoff and feature order remain unchanged. `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only. Historical stability remains FAILED. The separate prospective evaluation gate remains **0/30**; the 140/150 feature-input identity counts do not open it. No Brier/LogLoss superiority claim is available.

### Immediate safe next steps

1. Owner review / HUMAN-MERGE of #1119. Do not treat green checks as enforced branch protection.
2. Keep live source/quote/inference default-denied until provider-issued rights and private artifact storage are actually approved.
3. Restack the existing prefix-only parser / filtered archive (#1143/#1144) and quote-time identity-freshness work (#1187) onto the current root/rights/transport chain; do not merge any child standalone or duplicate the implementation.
4. Preserve source-before-quote, separate raw-response and filtered-archive SHA, canonical identity-set SHA, exact parent-run SHA, and fail-closed rights checks.
5. Do not read protected target outcomes until the preregistered 30-eligible-prospective-forecast gate is genuinely met.

No main update, PR merge, workflow dispatch, Supabase write/DDL, paid API call, production `.pkl` change, model inference, target-outcome read, schedule change, or other-agent setting change occurred in this checkpoint.


## 2026-12-15 20:57 UTC — Source-first hardening and artifact-catalog completeness

### Fresh repository and exact-head PR state

- Fresh default branch is still `84c9f61e0750e73d052a600b201c04a912edb5ae`; `PROJECT_CONTINUITY.md` on main remains the older 2026-10-18 checkpoint. Repository visibility remains public and `main.protected=false`; no repository settings were changed.
- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the open, non-Draft root hold on exact main. Its eight PR-validation workflows are SUCCESS; no merge or branch-protection change was made. A fresh runtime/Supabase evidence comment was added to #1119 at [comment 7749562287](https://github.com/MaksimBlud/football-ai/pull/1119#issuecomment-7749562287).
- [#1188](https://github.com/MaksimBlud/football-ai/pull/1188) is the Draft source-before-quote repair, exact HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`, based on #1186. Exact pull-request run [#49633246777](https://github.com/MaksimBlud/football-ai/actions/runs/49633246777) SUCCESS: 126 forward/frozen regressions + 53 rights/privacy regressions; no production `.pkl` changes.
- New child [#1189](https://github.com/MaksimBlud/football-ai/pull/1189) adds fail-closed GitHub artifact-catalog pagination to #1188. It rejects missing/invalid `total_count`, truncated page cardinality, total-count drift, duplicate IDs across pages and catalogs beyond the 300-item safety ceiling before parent-run/ZIP/quote access. Exact HEAD `4257c1288a48de80a41e2dd7c5aa57e56428dd96`, base exactly #1188 HEAD. Exact push validation [#49645390195](https://github.com/MaksimBlud/football-ai/actions/runs/49645390195) SUCCESS: 129 forward/frozen regressions + 53 rights/privacy regressions; no production `.pkl` changes. #1189 remains Draft and HUMAN-MERGE only.
- The catalog helper is offline-only. It does not grant source rights, make provider requests, read quotes, access Supabase, or authorize live inference. #1188/#1189 must remain behind the #1119 → #1120 → #1186 rights/private-storage chain.

### Fresh actual main runtime and saved pre-match quote metadata

- [Current-form Source Capture #49420623933](https://github.com/MaksimBlud/football-ai/actions/runs/49420623933) is still the latest checked successful source run (2026-12-14 23:34:54 UTC). Logs report 11 source files, 148 strictly prior-day current-season rows, 140 completed primary events for the separate feature-input gate, 0 paid calls and 0 Supabase writes. Public artifact #16824506079 has SHA-256 `c5c57e5f4cce53bf67dacfcc05d526fc9abe4dbed3a7ced6fe415e34d0c03be5`. It remains quarantined: current main still parses the full raw current-season CSV and archives raw response bytes; no protected result/stat tails were opened in this checkpoint.
- [Current-form Forward #49468680062](https://github.com/MaksimBlud/football-ai/actions/runs/49468680062) completed SUCCESS at 2026-12-15 05:09:54 UTC. Its actual job log reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, `target_outcomes_read=false`, `target_outcomes_scored=false`, 0 paid calls and 0 Supabase writes. Public artifact #16845586756 is a zero-shadow diagnostic artifact, not prospective evidence.
- Fresh SELECT-only aggregate on `public.odds_snapshots` selected only league, event identity counts and chronology timestamps. Across all leagues: 3,966 snapshots / 327 events; 3,915 strict `snapshot_time_utc < created_at < commence_time_utc` snapshots; 0 future events with a strict saved pre-match quote. Serie A: 625 snapshots / 63 events, 620 strict snapshots, 0 future events with a strict quote; latest strict snapshot remains 2026-10-13 14:48:53.042620 UTC. No odds prices, probabilities, results, scores, settlement fields or protected 2026/27 outcomes were selected.
- No live V2 run was dispatched. Existing source/forward schedules were not changed.

### Frozen model and gates

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; ordered 19 features, 20×2 weights, scaler/imputer, training fingerprint/cutoff and lambdas remain unchanged. `active_lambda=0` remains market-only; `shadow_lambda=1` remains research-only. Historical stability gate remains FAILED and prospective evaluation gate remains **0/30**. The 140-event feature-input count is not the 30-forecast evaluation gate. No V2 superiority claim is supported.

### Next safe sequence

1. Owner review/HUMAN-MERGE of #1119; do not treat green checks as enforced branch protection.
2. Keep live source/quote/inference default-denied while provider authorization is null and the repository/artifact storage remains public.
3. Continue the existing restack of #1143/#1144 and #1187 on the #1119 → #1120 → #1186 transport/rights chain; do not duplicate their parser/filter/freshness work.
4. Review #1188/#1189 as dependent offline source-before-quote hardening, not as live-access approval.
5. Only after approved source rights and private storage may real pre-match 19-feature inference resume; retain the 30-eligible-prospective-forecast gate before any target-outcome scoring.

No main update, merge, workflow dispatch, Supabase write/DDL, paid API call, production `.pkl` change, model refit, target-outcome read, schedule change or other-agent setting change occurred in this checkpoint.


## 2026-12-15 22:01 UTC — Direct current-form source-entrypoint guard and fresh runtime audit

### New V2-only child PR

- [#1190](https://github.com/MaksimBlud/football-ai/pull/1190) is a Draft child of #1189, based on exact #1189 HEAD `4257c1288a48de80a41e2dd7c5aa57e56428dd96`.
- Exact final HEAD: `91848c829a633bb45d04a351d3c0a9d86cdb274b`.
- It closes the remaining direct-call gap in `serie_a_v2_current_form_source_capture.py`: guarded public `capture_source_archive()`, `read_completed_primary_event_count()`, `validate_current_season_csv()`, and CLI `main()` now require the owner live-access flag, exact canonical repository and `refs/heads/main`, then the parent-chain source-capture rights/private-storage check before Supabase, source parsing, provider HTTP, or output creation.
- The workflow live-access flag remains `false`; this PR does not enable capture. The existing schedule is unchanged.
- Exact PR validation [#49658064658](https://github.com/MaksimBlud/football-ai/actions/runs/49658064658) SUCCESS on the final HEAD: **135 source/frozen regression tests + 53 provider-rights/privacy tests passed**; production `.pkl` diff guard passed. Earlier superseded test commits exposed two temp-directory assertion mistakes and three synthetic-forward-fixture omissions; both were corrected before the final exact-head run.
- #1190 remains Draft / HUMAN-MERGE only. It is a security guard restack, not provider authorization and not a live-data run.

### Reconfirmed defects still present on main

- The current-form source collector still calls `pd.read_csv(BytesIO(raw))`, reads `FTR`/goal fields before filtering by capture date, and writes the full unfiltered response bytes to the archive. Main code SHA for the file: `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. Actual source run [#49420623933](https://github.com/MaksimBlud/football-ai/actions/runs/49420623933) reports 148 prior-day rows and 140 feature-input identities, but that does not make the full raw CSV artifact safe. Do not use artifact #16824506079 for inference. Existing #1143/#1144 contain the prefix-only parser and filtered-archive remedy; they still need a clean restack/integration.
- Original Forward main code SHA `5db02cbd1367ed25b994b152acf371421859a014` still calls `fetch_saved_upcoming_serie_a_quotes()` before `discover_archives()` and source verification. Actual run [#49466866004](https://github.com/MaksimBlud/football-ai/actions/runs/49466866004) reports `quotes_seen=0` and `v2_diagnostic_previews_captured=0`. #1188/#1189 fix source-before-quote and complete artifact-catalog verification on the dependent branch chain; neither is merged.
- Current-form forward [#49468680062](https://github.com/MaksimBlud/football-ai/actions/runs/49468680062) verified the existing source archive but captured zero quotes and zero shadow rows; target outcomes were not read/scored.

### Fresh metadata-only Supabase check

- `public.league_finished_results` identity-only query for Serie A 2026/27 returned **153 rows / 153 unique identities**, dated 2026-08-22 through 2026-12-14. Only `match_date,home_team,away_team` were selected; no score/result/settlement fields.
- `public.odds_snapshots` returned **625 Serie A snapshots / 63 events**, **620 strict pre-match rows**, and **0 future events with a strict saved pre-match quote**. Latest strict snapshot remains **2026-10-13 14:48:53.042620 UTC**.
- The feature-input identity threshold is met; the separate prospective outcome-evaluation gate remains **0/30**. No target outcomes were opened.
- Schema-only inventory still reports RLS disabled on `public.teams`, `public.predictions`, `public.match_statistics`, `public.league_prediction_ledger`, and `public.epl_ai_market_pair_ledger`. No RLS/privilege/DDL changes were made. This is an adjacent database-security issue, not permission to change Supabase.

### Verification limits and next order

- This run's GitHub branch-protection endpoint returned 403 to the connected integration, so the prior `main.protected=false` observation was **not independently reverified** here. Do not claim current enforcement status from this run.
- Keep the order: #1119 root workflow hold → #1120/#1186 rights/private-storage preflight → #1188/#1189 original source-before-quote/catalog → #1190 direct current-form entrypoint guard; separately restack #1143/#1144 filtered archive and the latest quote-time identity-freshness work without reverting bounded transport.
- No source/quote live access, paid API, Supabase writes/DDL, model inference, target-outcome reads, production `.pkl` change, main update, merge, schedule change, or other-agent setting change occurred in this checkpoint.


## 2026-12-15 22:24 UTC — current-form forward direct-access ordering and #1191 exact-head recovery

### Current GitHub state

- Fresh default-branch commit remains `84c9f61e0750e73d052a600b201c04a912edb5ae` (message: revert accidental V2 test-file addition). No main commit or merge was made in this iteration.
- Main is public. The original source-before-quote changes below remain on dependent research branches and are not deployed.
- The main `PROJECT_CONTINUITY.md` still predates the December restack; this checkpoint is appended to the documentation-only #1121 branch, not main.

### New exact-head result — #1191

- [#1191](https://github.com/MaksimBlud/football-ai/pull/1191) remains Draft / HUMAN-MERGE, based on exact #1190 HEAD `91848c829a633bb45d04a351d3c0a9d86cdb274b`.
- Updated branch HEAD: `e46b4a90e4d595cebccb6c84b33ca57dcb912e0c`.
- The first PR run [#49661215590](https://github.com/MaksimBlud/football-ai/actions/runs/49661215590) was honestly recorded as failed: 5 tests failed and 244 passed. The failures exposed a test-harness issue and an access-ordering gap: the forward helper checked provider scopes before validating canonical repository/ref, while an autouse test fixture had replaced the owner-flag guard.
- Corrective commit sequence on the same research branch:
  - `serie_a_v2_current_form_forward_capture.py` now requires the owner flag, then exact `MaksimBlud/football-ai` and `refs/heads/main`, before provider source/inference checks or inspecting caller inputs.
  - Source metadata context tests now stub the lower-level provider check rather than replacing the complete guard under test.
  - Forward tests now stub only the lower-level workflow preflight, preserving the real owner flag check; new negative cases prove noncanonical repository/ref is rejected before provider-rights checks or input access.
- Final exact-head push run [#49662432911](https://github.com/MaksimBlud/football-ai/actions/runs/49662432911): **250 V2/source tests passed**, **53 provider-rights/private-storage tests passed**, and production `.pkl` diff guard passed.
- Final exact-head PR run [#49662446702](https://github.com/MaksimBlud/football-ai/actions/runs/49662446702): SUCCESS on the same HEAD with the same test and production-artifact guard steps.
- These are offline/synthetic tests only. They do not authorize a live current-form source capture, Supabase read, quote read, or inference.

### Parent source-first chain

- [#1188](https://github.com/MaksimBlud/football-ai/pull/1188): exact HEAD `f2d3c8904b6684aa5705648f0a69cbcd8e3956ef`, source-before-quote orchestration for original forward.
- [#1189](https://github.com/MaksimBlud/football-ai/pull/1189): exact HEAD `4257c1288a48de80a41e2dd7c5aa57e56428dd96`, complete bounded artifact catalog validation.
- [#1190](https://github.com/MaksimBlud/football-ai/pull/1190): exact HEAD `91848c829a633bb45d04a351d3c0a9d86cdb274b`, direct current-form source entrypoint guard.
- All remain open and Draft; their exact-head offline PR runs succeeded. #1191 is the filtered prior-day current-form archive restack on top of them.
- Existing #1143/#1144 parser/filter work is not duplicated; #1191 carries the restacked filtered archive implementation. Do not merge a child before its parent chain.

### Fresh read-only Supabase metadata (2026-12-15 22:21 UTC)

No score, result, settlement, or odds-price fields were selected.

- `public.odds_snapshots`, all leagues: 3,966 rows across 327 events; 3,915 rows satisfy `snapshot_time_utc < created_at < commence_time_utc`; **0 future events** have a strict pre-match quote.
- Serie A: 625 snapshots / 63 events; 620 strict pre-match snapshots; 0 future events with a strict saved quote. Latest strict persisted timestamp remains `2026-10-13 14:48:53.157404+00`.
- `public.league_finished_results`, Serie A 2026/27 identity-only aggregate: 153 rows / 153 unique fixture identities, 142 missing source values, 153 missing `source_updated_at_utc`; dates 2026-08-22 through 2026-12-14; latest `persisted_at_utc` 2026-12-15 09:58:18 UTC. Only aggregate identity/source timestamp metadata was selected; no protected outcome fields were read.
- The feature-input identity threshold is met, but it is not the prospective evaluation gate. No fresh pre-match quotes exist for a new forward capture, and the separate outcome gate remains 0/30.

### Frozen original candidate and binding limits

- Main candidate blob SHA-1: `ac1303f6b096664983fbf52443bd0a381b23ba21`; artifact SHA-256 remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 original features, 20×2 weights, 3,799 training rows; protocol blob SHA-1 `65729e9639720e67624c1481190aa22ae606f151`.
- `active_lambda=0` remains the market; `shadow_residual_lambda=1` remains research-only. Historical stability gate remains FAILED; prospective outcome gate remains 0/30. No Brier/LogLoss superiority claim is supported.
- Provider authorization remains unresolved and the repository/artifact storage are public. Keep live source capture, quote access, and inference default-denied.

### Next safe order

1. HUMAN-MERGE review of root hold #1119.
2. Review #1120/#1186 rights and private-storage preflight.
3. Review #1188 → #1189 → #1190 → #1191 in dependency order; do not merge a child before parents.
4. Keep #1143/#1144 filtered archive/source-prefix work and #1187 identity freshness aligned with the same chain without duplicating implementation.
5. Only after valid provider authorization and private storage may real pre-match frozen-19 inference resume. Retain the separate 30-eligible-prospective-forecast evaluation gate.

No merge, main change, workflow dispatch, paid API request, Supabase write/DDL, target-outcome read, production `.pkl` change, model refit, feature/weight/lambda/gate change, schedule change, or other-agent setting change occurred in this iteration.


## 2026-12-16 01:40 UTC — fresh main current-form capture/forward run; rights and raw-archive hold

### Fresh main runtime proof

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- [Current-Form Source Capture #49694404216](https://github.com/MaksimBlud/football-ai/actions/runs/49694404216) completed SUCCESS at 2026-12-16 01:38:40Z. Its log reports 150 completed-primary identity-gate events, 150 prior-day current-season rows, ten historical CSVs / eleven source files, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid calls and zero Supabase writes. It uploaded public artifact #16950853807, 444,237 bytes, ZIP SHA-256 `751545db5dda57d2aa56195ace8041bb5135a74af17ab6dccf020aa92dd40dbb`.
- [Current-Form Forward-Only #49694553596](https://github.com/MaksimBlud/football-ai/actions/runs/49694553596) completed SUCCESS at 01:39:23Z. It verified the exact source artifact digest and parent run before checking saved quotes; source age at verification was 41 seconds. It reports 3,950 old-season historical rows, 150 current-form rows, `quotes_seen=0`, `v2_current_form_shadow_captured=0`, evaluation gate closed, target evaluation outcomes unread/unscored, zero paid calls and zero writes. It uploaded forward artifact #16952453429, 445,420 bytes, ZIP SHA-256 `67470e87d537a296689c37383f652a32fcda965d762e3a88ed3f425debd13e2a`.

### Quarantine and rights correction

- Main source-capture script blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4` still uses `pd.read_csv(BytesIO(raw))`, reads the `FTR` result field during row validation, and writes the entire upstream response using `current_path.write_bytes(raw)`. The 150-event feature-input gate passed, but the separate evaluation gate still requires 30 eligible prospective forecasts. The forward log's `target_outcomes_read=false` refers to the separate evaluation reader; it does not mean the source CSV was outcome-blind.
- Neither public artifact was downloaded/opened in this checkpoint. Quarantine both; do not use them for V2 inference/evaluation. Filtered date-prefix/archive changes in #1143/#1144/#1191 are not on main.
- Current rights manifest on the #1186 chain: blob `65be51353eac45a505cc64ef25693fa7b3782c53`; `research_source_capture_permitted=false`, `research_inference_permitted=false`, `authorization=null`. The scheduled main source run executed because the default-deny root hold #1119 is not merged. This is an operational failure of the current main controls, not source authorization.

### Pre-match quote metadata only

A SELECT-only aggregate over `public.odds_snapshots` used league/event identities and timestamps. Serie A: 625 snapshots / 63 events; 620 satisfy `snapshot_time_utc < created_at < commence_time_utc`; zero future events have strict saved pre-match quotes; latest strict quote timestamp 2026-10-13 14:48:53 UTC. All queried leagues have zero future events with strict saved pre-match quotes.

### Next safe order

1. HUMAN-MERGE root hold #1119 before any further automated live source/quote workflow.
2. Keep provider rights/private-storage preflight (#1120/#1186) and direct source/quote capability guards (#1188–#1194) default-denied until written scope is resolved.
3. Integrate date-prefix-only parsing and prior-day-only archive (#1143/#1144/#1191) in dependency order; do not use the current main artifacts.
4. Keep #1195 runtime parity stacked after #1194; its exact-head offline CI is not a main deployment.
5. The separate prospective evaluation gate remains closed at 0 eligible forecasts; no Brier/LogLoss comparison or superiority claim is available.

No merge, main change, artifact download, target evaluation-outcome read, paid provider call, Supabase write/DDL, model/production change, or schedule change occurred in this checkpoint.


## 2026-12-16 02:15 UTC — latest main free-diagnostic run, root hold, and pre-match quote inventory

Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`. This checkpoint is added only to the open continuity PR branch.

### Scheduled Free Real-Quote Diagnostic — rights hold still required

- [Run #49699642994](https://github.com/MaksimBlud/football-ai/actions/runs/49699642994), created 2026-12-16 02:13:53 UTC, completed SUCCESS on exact main SHA above.
- The job log confirms job-wide `SUPABASE_URL` and `SUPABASE_KEY`; the live public-source fetch step executed and made **10 HTTP requests** to Football-Data.
- Diagnostic summary: **3,800** historical rows, **19** frozen features, **0** saved quotes, **0** diagnostic-scored rows, **0** paid-provider requests, **0** Supabase writes.
- `quotes_with_source_observed_after_quote=0` is vacuous because there were no quotes; it is not evidence of a source-before-quote sample.
- The next step uploaded **11 files including raw CSV bytes** to public artifact [#16954781401](https://github.com/MaksimBlud/football-ai/actions/runs/49699642994/artifacts/16954781401), 425,065 bytes, GitHub ZIP SHA-256 `fe09acb6415d30e48f8c0a20326a9ab37efc7ebd1edd2fdf0970a3ab517aa8f2`.
- Treat that artifact as quarantined; it is not prospective source-before-quote proof and must not be used for original V2 inference or evaluation. No protected 2026/27 target outcomes were read in this run.

The root hold [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) changes the free-diagnostic workflow itself. Exact HEAD remains `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; eight PR validations plus one push regression are **9/9 SUCCESS**. The proposed workflow keeps schedule definitions unchanged, sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, and gates live fetch/diagnostic and artifact upload. HUMAN-MERGE only; main was not changed.

### Existing direct-entrypoint fix — do not duplicate

The downstream [#1192](https://github.com/MaksimBlud/football-ai/pull/1192) already retires the standalone diagnostic CLI, requires the live-access flag, and applies separate source-capture and inference rights guards to its helpers. Its exact-head push [#49669830294](https://github.com/MaksimBlud/football-ai/actions/runs/49669830294) and PR [#49669911301](https://github.com/MaksimBlud/football-ai/actions/runs/49669911301) both SUCCESS. Do not create a duplicate direct-diagnostic guard PR.

### Supabase — pre-match quote metadata only

A fresh SELECT-only query against `public.odds_snapshots` used only pre-kickoff rows where `snapshot_time_utc < commence_time_utc` and `created_at < commence_time_utc`. It returned **3,915** snapshots across **327** events in nine leagues, with **0** future-fixture snapshots as of the query time (2026-12-16 02:54 UTC).

Latest stored pre-kickoff snapshot by league:
- Bundesliga: 2026-09-11 15:49:52 UTC
- EPL: 2026-10-09 15:25:57 UTC
- Eredivisie: 2026-09-11 15:50:20 UTC
- La Liga: 2026-09-11 15:45:28 UTC
- Ligue 1: 2026-09-11 15:49:24 UTC
- Primeira Liga: 2026-09-11 16:06:24 UTC
- RPL: 2026-09-05 15:07:55 UTC
- Serie A: 2026-10-13 14:48:53 UTC
- Turkey Super Lig: 2026-09-11 16:06:26 UTC

This is only pre-kickoff quote inventory. The `odds_snapshots` schema has no independent upstream feature-source first-observed timestamp, so this query cannot prove source-before-quote. No `league_finished_results`, score, result, settlement, or protected-outcome fields were queried.

### Current V2 stack status

- #1192–#1196 exact-head push and PR validation pairs are all SUCCESS (2/2 per head).
- #1196 HEAD: `efa1d34358feeb86af9095a93c63d3ad9b4ba141`; its 2026-12-15 official Football-Data policy refresh continues to deny automated source capture and inference; no provider-issued authorization was added.
- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19-feature order, 20×2 weights, scaler/imputer, training cutoff, `active_lambda=0`, `shadow_residual_lambda=1`, and frozen gates unchanged.
- No prospective quote, shadow forecast, Brier/LogLoss evaluation, or evidence of V2 superiority exists.

No Supabase writes/DDL, paid API requests, protected outcome reads, production `.pkl` changes, main updates, merges, or schedule changes occurred in this checkpoint.


### Current-form source parser hazard reaffirmed — 2026-12-16 01:39 UTC

- Main source-capture script blob is `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. It calls `pandas.read_csv(BytesIO(raw))`, inspects `FTR` and goal fields before filtering, and writes the full raw current-season CSV response bytes to the public artifact. The scheduled [run #49694404216](https://github.com/MaksimBlud/football-ai/actions/runs/49694404216) uploaded artifact #16950853807 (444,237 bytes; ZIP SHA-256 `751545db5dda57d2aa56195ace8041bb5135a74af17ab6dccf020aa92dd40dbb`). Do not treat `target_outcomes_scored=false` as proof that no protected result fields were parsed; quarantine this artifact for prospective inference/evaluation.
- The filtered parser already proposed in #1191 has source blob `53ee2d7399df10433a2bf0b2a2a33cc7dbcfcfaa`. It validates the preregistered outcome-read gate, parses only the date prefix for same-day/future rows, and archives only filtered prior-day rows. This remains branch-only and is not deployed on main.
- Root hold #1119 includes the current-form source workflow and gates its live capture and artifact upload without changing schedule definitions. Manual merge remains required before the next scheduled capture.



## 2026-12-16 03:45 UTC — fresh original/current-form forward runs and strict pre-match quote inventory

This checkpoint covers only the original `MARKET_ANCHOR_1X2_V2`. Main and the frozen candidate remain unchanged. No artifact ZIP bytes, odds prices, fixture scores, target outcomes, or settlement fields were opened.

### Fresh scheduled main runs — exact logs and artifact metadata

- Main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- [Original Forward-Only run #49711668642](https://github.com/MaksimBlud/football-ai/actions/runs/49711668642) completed SUCCESS at 2026-12-16 03:38:57 UTC. Its job log reports 71 offline V2/source/forward tests PASS. It verified the public source artifact from Free Real-Quote Diagnostic run #49699642994: artifact ID `16954781401`, source ZIP SHA-256 `fe09acb6415d30e48f8c0a20326a9ab37efc7ebd1edd2fdf0970a3ab517aa8f2`, 10 historical CSVs / 3,800 historical rows. The forward summary is `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `forecasts_created=0`, paid provider calls 0, Supabase writes 0. Output artifact #16960380309 is 1,455 bytes with ZIP SHA-256 `49c297602223f0b2c851b4b72084064af2d8942788919987448889c6f3d25393`. This is a verified source-attestation plus empty forward report, **not** a real V2 forecast or a source-before-quote scored observation.
- [Current-Form Forward-Only run #49712495530](https://github.com/MaksimBlud/football-ai/actions/runs/49712495530) completed SUCCESS at 2026-12-16 03:44:59 UTC. Its job log reports 53 tests PASS. It verified current-form source artifact #16950853807 against ZIP SHA-256 `751545db5dda57d2aa56195ace8041bb5135a74af17ab6dccf020aa92dd40dbb`, parent run #49694404216 and exact main SHA. The attestation reports 10 old-season CSVs / 3,950 historical rows, 150 prior-day current-season rows, source age 7,577 seconds at verification. Forward counters: `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes read/scored false, paid provider calls 0, Supabase writes 0. Output artifact #16960493155 is 445,425 bytes, ZIP SHA-256 `0a98d4cd7ed38445d3eb1a468bae1ab3df7e43b3b4d2b2d4fda024001e38c582`. It contains no admitted prospective forecast; keep it quarantined because its parent source archive on main contains the unfiltered raw current-season CSV.
- Earlier [Current-Form Source Capture #49694404216](https://github.com/MaksimBlud/football-ai/actions/runs/49694404216) completed SUCCESS at 01:38:40 UTC: 150 completed-primary metadata identities, 150 prior-day current-season rows, ten historical CSVs / eleven files, candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, zero paid calls and zero Supabase writes. Artifact #16950853807: 444,237 bytes, SHA-256 above.

### Confirmed current-main source-parser hazard — do not treat as outcome-blind

Main source-capture script blob remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`. Its `validate_current_season_csv` calls `pandas.read_csv(BytesIO(raw))`, parses `FTR` and goal fields before filtering same-day/future rows, then `capture_source_archive` writes the full raw CSV bytes and parses the full response again for row counts. Therefore `target_outcomes_scored=false` does **not** prove protected result fields were never parsed. Do not use artifacts #16950853807 or #16960493155 for V2 inference/evaluation.

The already-existing filtered-prefix implementation is in [#1191](https://github.com/MaksimBlud/football-ai/pull/1191), exact HEAD `e46b4a90e4d595cebccb6c84b33ca57dcb912e0c`, stacked on #1190. It parses only date prefixes for same-day/future tails and archives only strictly prior-day completed rows, with separate raw-response, filtered-CSV and identity-set hashes. Both exact-head checks are SUCCESS (push #49662432911; PR #49662446702). It is not in main and must not be described as a live fix.

### Fresh Supabase SELECT-only pre-match inventory

One aggregate queried only `league,event_id,snapshot_time_utc,created_at,commence_time_utc` from `public.odds_snapshots`; no odds values or outcomes were selected. Strict chronology was `snapshot_time_utc < created_at < commence_time_utc`.

| League | Snapshot rows | Distinct events | Strict pre-match rows |
|---|---:|---:|---:|
| Bundesliga | 404 | 35 | 394 |
| EPL | 1,151 | 70 | 1,135 |
| Eredivisie | 412 | 39 | 410 |
| La Liga | 806 | 52 | 798 |
| Ligue 1 | 394 | 35 | 387 |
| Primeira Liga | 9 | 9 | 9 |
| RPL | 156 | 15 | 153 |
| Serie A | 625 | 63 | 620 |
| Turkey Super Lig | 9 | 9 | 9 |
| **Total** | **3,966** | **327** | **3,915** |

There are **0 future events with a strict saved quote**. Latest strict snapshot remains Serie A, 2026-10-13 14:48:53.042620 UTC. The odds table has no independent upstream feature-source first-observed timestamp, so this inventory proves quote-row chronology only, not source-before-quote.

### Current PR / merge boundary

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains the current fresh-main workflow-level default-deny root: exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`, base main above, mergeable, non-Draft. Eight PR validation workflows plus one exact-head push run are SUCCESS (9/9). It holds all six original-V2 source/forward/recovery workflows without changing their cron expressions. **HUMAN-MERGE only.**
- [#1130](https://github.com/MaksimBlud/football-ai/pull/1130) explicitly documents that #1119 already covers its workflow-level default-deny changes; do not merge #1130 as a competing root. Its unique offline validation additions can be restacked after #1119 if still needed.
- [#1094](https://github.com/MaksimBlud/football-ai/pull/1094) is a separate direct-main quote-row chronology fix, not replaced by #1119: exact HEAD `bf9a7308bf85a7074246c60c0b523b9e68eec107`, open/non-Draft/mergeable, 7/7 PR validation runs SUCCESS. It requires `snapshot_time_utc < created_at < commence_time_utc` and `created_at <= capture_clock` in the saved-quote readers. Its audit found 51 of 3,966 rows persisted at/after kickoff, including five Serie A rows; those rows must remain excluded.
- [#1184](https://github.com/MaksimBlud/football-ai/pull/1184) is a direct-main, read-only odds-storage audit, open/non-Draft/mergeable, 7/7 CI SUCCESS. It documents RLS enabled but not forced, broad `authenticated` table privileges including TRUNCATE, and no trigger making `created_at` immutable. It is an audit only; no privilege or policy change was made.
- [#1185](https://github.com/MaksimBlud/football-ai/pull/1185) is a direct-main, read-only current-form provenance audit, open/non-Draft/mergeable, 6/6 CI SUCCESS. Its 2026-12-14 snapshot found no `source_updated_at_utc` for 143 identities and only 140 canonical identities after the existing V2-local Atalanta alias. This is dated evidence, not a fresh 2026-12-16 identity count.
- #1188–#1196 remain stacked draft PRs; exact-head push and PR checks are successful on their respective heads, but none is in main. #1195 pins four V2 live workflows to Python 3.11.18 and the existing exact lock; #1196 refreshes rights evidence but keeps source capture/inference denied.

No merge, main update, Supabase write/DDL, paid request, target-outcome read, production `.pkl` change, model/feature/weight/lambda/gate change, schedule edit, or other-agent setting change occurred in this checkpoint.


## 2026-12-16 05:57 UTC — Football API complimentary-tier candidate audit

A public-documentation-only audit was added for [Football API](https://footballapi.org/), operated by DeveloperData.net. Official terms were last updated 2026-10-21: the complimentary key is limited to the current-season Premier League, 50 calls/day and 10/minute; all other leagues, including Serie A, require membership ($29/month or $299/year). The documented match-stats endpoint includes shots, shots on target, corners, fouls, cards and xG, but that does not make the original Serie A candidate available on the free tier. Terms permit use in one's own work/apps/sites but prohibit raw-data redistribution, bulk downloads to rebuild the collection, and building a competing product. The intended Football AI inference/product scope is not expressly cleared. Documentation examples show response-level `data_as_of`, not per-record first-observed or correction timestamps; source-before-quote remains unproven.

Machine-readable decision: `research/source_rights/footballapi_org_candidate.json`, status `HOLD_NOT_APPLICABLE_TO_SERIE_A_FREE_TIER`. Static fail-closed regression: `tests/test_v2_footballapi_org_source_audit.py`, included in the original frozen V2 shadow test workflow. No account/key was created, no API request or data download occurred, no paid call or Supabase operation occurred, and no protected outcome was read. The candidate is not used for original V2 source capture, inference or training.

Evidence: [official terms](https://footballapi.org/terms), [official documentation](https://footballapi.org/documentation), [match-stats endpoint](https://footballapi.org/documentation/match-stats), [match endpoint](https://footballapi.org/documentation/match). The original candidate, 19 features, weights, scaler/imputer, lambdas and evaluation gates remain unchanged.


## Fresh V2 checkpoint — 2026-12-16 (main / runtime / pre-match-only audit)

Scope remains exclusively the original `MARKET_ANCHOR_1X2_V2`. This checkpoint records a fresh main read, current main workflow runs, SELECT-only Supabase checks, and exact open-PR state. No main update or merge was performed.

### Main and frozen candidate

- Fresh main HEAD observed in all four current scheduled V2 runs: `84c9f61e0750e73d052a600b201c04a912edb5ae`.
- Main `PROJECT_CONTINUITY.md` blob: `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (still stale; the current evidence is being recorded only in this open continuity PR).
- Frozen candidate path: `research/models/market_anchor_v2_serie_a_frozen_candidate.json`; Git blob SHA `ac1303f6b096664983fbf52443bd0a381b23ba21`.
- Frozen artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Training fingerprint SHA-256: `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.
- 3,799 training rows through `2026-06-30T23:59:59Z`; 19 ordered features; weights shape 20×2; imputer medians, scaler mean and scaler scale each have 19 entries.
- `active_lambda=0`; `shadow_residual_lambda=1`; `stability_gate_passed=false`; `research_only=true`; `automatic_promotion=false`; `opened_2026_27_outcomes_used=false`.
- No candidate, feature, weight, scaler, imputer, cutoff, or lambda change.

### Real main workflow runs and artifact metadata

All four runs below used main HEAD `84c9f61e...`. Artifact metadata and logs were read; no artifact ZIP was downloaded or opened.

| Workflow | Run / job | Artifact | Runtime result |
|---|---|---|---|
| Current-Form Source Capture | [#49844662775](https://github.com/MaksimBlud/football-ai/actions/runs/49844662775) / job `153587242418` | `17023305111`, SHA-256 `71d4f8d992edda9db36cdffb28772e090f78067e40af1c1d68676ea633c990a9`, 444,238 bytes | 150 prior-day rows reported; archive is quarantined |
| Free Real-Quote Diagnostic | [#49854535120](https://github.com/MaksimBlud/football-ai/actions/runs/49854535120) / job `153622570547` | `17026983306`, SHA-256 `1962e73039c96cb8c2541e2dad0b3de83972297f50b204b973ba7481f0f36846`, 425,066 bytes | 3,800 historical rows, 10 historical CSVs; 0 new quotes, 0 scored diagnostics |
| Original V2 Forward-Only | [#49876713202](https://github.com/MaksimBlud/football-ai/actions/runs/49876713202) / job `153701178230` | `17034954721`, SHA-256 `0eadcd875183682c7fd8f705d2828c561c30fcba9b6c9af4333c6ccdafc6df4e`, 1,455 bytes | 71 tests passed; 0 quotes, 0 previews, 0 forecasts |
| Current-Form Forward-Only | [#49878119059](https://github.com/MaksimBlud/football-ai/actions/runs/49878119059) / job `153706089614` | `17038325045`, SHA-256 `ef043afdf6504ac3f66dfcc7eccc9e1e9de9da66b36ec726e49fd8b0875dccf4`, 445,441 bytes | 53 tests passed; 0 quotes, 0 shadow rows; target-outcome counters false |

Artifact creation was inside the corresponding source/forward job windows: current-form source artifact at 16:21:23 UTC, job completed at 16:21:26; free diagnostic artifact at 17:06:21, job completed at 17:06:24; original forward artifact at 18:50:44, job completed at 18:50:46; current-form forward artifact at 18:57:48, job completed at 18:57:51.

**Critical main-code finding:** main `serie_a_v2_current_form_source_capture.py` (blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`) still reads the complete `response.content`, parses the complete CSV, and writes the full raw current-season response to the archive before a safe prior-day-only serialization step. Therefore the log counters `target_outcomes_read=false` do not prove that protected current-season rows were not parsed. The current-form source artifact `17023305111` remains quarantined and was not downloaded/opened. The new filtered-source implementation is in the open #1196/#1201 chain.

### Source-before-quote and SHA status

- Main original forward script blob `5db02cbd1367ed25b994b152acf371421859a014` fetches saved quotes before archive discovery/parent verification. Main original forward workflow blob: `48ce3b0d8e31c4cf293b94500e9c320047311467`. This ordering does not meet the required source-before-quote contract.
- Main free-diagnostic workflow blob `60bd304153e5c731ff6246c76fe2f3ace1bc0dcb`; main source script blob `fae3698769f857fbcb6c8d3ea7826eb81135fec4`.
- The current original-forward source-job attestation in #1208 pins workflow blob `e48c576b127ee0e4ae6c6b2f514bf3dbc50c7f0d` and script blob `92c793b48f1e61fc1830d1aa1665e4fc6a6869b2`; those exact blobs were verified on the #1200 parent branch. They do not match main. Thus the main-created archive cannot pass the new pinned provenance gate.
- #1208 now performs rights/source/ZIP/SHA/job preflight first and only then invokes the saved-quote callback. Its exact HEAD is `32f09dbc1d5243460092a6357e3d8e0a4b77b244`, one commit ahead of #1200 `120e1f9edf80561bc2a430037e5ec8ea4fb061b4`; push CI [#49926414959](https://github.com/MaksimBlud/football-ai/actions/runs/49926414959) succeeded (310 V2 tests + 53 rights/preflight tests, production `.pkl` guard PASS). It remains Draft; no PR-event CI is claimed.
- Main current-form source workflow blob `9722416862b42d55ff7181003353c39620f23cf2`; source script blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`; current-form forward workflow blob `6ebbcaff290a78e9ccffa4ac9a09bc0982eaff35`; forward script blob `326ac1921ce901a31aa6d73e6cbddb0782071964`.
- The #1196 chain adds exact source-job and quote-job verification, source-workflow/script blob checks, prior-day identity filtering, and default-deny rights. #1201 is now stacked directly on #1196 and includes bounded source CSV transport plus bounded GitHub metadata JSON transport.
- #1201 exact parent: #1196 HEAD `c839c41eeba95a2f8135de6aeebbe0e3b98e211c`. Current exact HEAD: `87596a11d7c6c20414dff326d89c0c2925348833`; 4 commits ahead / 0 behind; 5 files changed. Exact push CI [#49956290360](https://github.com/MaksimBlud/football-ai/actions/runs/49956290360) passed: 278 V2 tests, 53 rights/preflight tests, `pip check`, frozen-candidate and production `.pkl` guards. No PR-event run is claimed for this stacked base. It remains Draft.
- The previous exact #1201 HEAD `e36a8519...` failed run #49955872260 (253 passed, 25 failed) because synthetic source-job metadata mocks still exposed only `.json()` after the new bounded streaming requirement. Those fixtures were corrected to stream identity JSON with exact Content-Length and close semantics; the new exact HEAD then passed.
- The unique metadata-transport changes from #1205 have been ported into #1201. ZIP expansion limits were already in #1196. #1205 is explicitly marked not to be merged independently; no duplicate ZIP patch was copied.
- #1119 default-deny hold remains open, non-Draft, mergeable, not merged: HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; exact PR validation 8/8 plus push CI success. It preserves the existing schedules while setting live access false. Main remains active until HUMAN-MERGE.

### Supabase — SELECT only, pre-match/identity metadata only

All queries were read-only. No scores, outcome columns, odds prices, or settlement data were selected.

- All leagues: 3,966 odds snapshots across 327 events; 3,915 strictly pre-match rows; 51 non-strict rows; 0 future events with a strict quote. Latest strict snapshot: `2026-10-13 14:48:53.042620 UTC`.
- Serie A: 625 snapshots across 63 events; 620 strictly pre-match; 5 persisted at/after kickoff; 0 rows with snapshot time at/after persistence; 0 future events with a strict quote.
- Serie A 2026/27 identity-only metadata: 153 raw rows / 153 distinct raw identities; 150 canonical identities after the existing `Atalanta BC → Atalanta` alias (3 duplicate rows across three fixture dates). Canonical identity SHA-256: `f9deeac17db3f05a65ba3dc51c49126b3b8874e06866367d9ca3e4d3c68cd25a`. Date span 2026-08-22 to 2026-12-14; missing/blank source 142/153; missing `source_updated_at_utc` 153/153; latest persisted timestamp 2026-12-15 09:58:18.790707 UTC.
- The source-capture log count of 150 prior-day rows equals the 150 canonical metadata count, but exact identity-set SHA parity is not established because the source archive was not opened.
- `public.odds_snapshots`: RLS enabled but not forced; `authenticated` has SELECT/INSERT/UPDATE/DELETE/TRUNCATE/TRIGGER privileges; `created_at` defaults to now(); no non-internal triggers exist. Therefore `created_at` is not an immutable source-receipt attestation under the current grants. This is documented in read-only PR #1184; no policy, trigger, or DDL change was made.
- PR #1185 report/body updated with the fresh 153/150 metadata-only reconciliation. No archive download occurred.

### Scientific status and safety

- Original frozen candidate unchanged; historical stability gate remains FAILED.
- Feature-input identity count is not the independent prospective evaluation gate.
- Eligible prospective forecasts: 0/30. Brier and LogLoss are not calculated. No claim of superiority over market.
- `active_lambda=0` remains the market; `shadow_residual_lambda=1` remains research-only.
- Provider authorization remains null; live capture/inference/training remain default-denied in the research chain.
- No paid The Odds API request, no cron creation, no Supabase write/DDL, no production `.pkl` change, no target-outcome opening, no forecast, no bet, no auto-promotion, no main update, no merge, and no schedule/other-agent change.


### Free-source candidate scan — 2026-12-16

A fresh public-source check found one permissively licensed identity source and one free API candidate, but neither currently replaces a rights-cleared 19-feature Serie A source.

- **OpenFootball Italy (CC0):** `openfootball/italy` is explicitly public-domain/CC0 and contains a `2026-27/1-seriea.txt` fixture/results file for 380 matches. The file currently shows completed scores only through the September matchdays while later fixtures through December remain unscored; it contains fixtures/results, not shots on target, corners, cards, or other detailed V2 inputs. The generated `football.json` repository says it refreshes daily from upstream Football.TXT, but the upstream sources themselves are not automatically updated daily. Decision: acceptable as an independent fixture-identity reference only; not a current-form statistics source and not a substitute for source-before-quote timestamps.
  - https://github.com/openfootball/italy
  - https://github.com/openfootball/italy/blob/master/2026-27/1-seriea.txt
  - https://github.com/openfootball/football.json
- **API-Football free tier:** the public pricing page advertises $0 / 100 requests per day and lists a Statistics endpoint. However, the terms say the data is obtained from partners, prohibit resale, do not grant publication licenses, and warn that competition data may carry third-party intellectual-property/commercial restrictions. They do not clearly grant rights for storing raw data as a public model feature source or for AI training. Decision: HOLD pending explicit written rights/permission; no account, key, API call, or request was made.
  - https://www.api-football.com/pricing
  - https://www.api-football.com/terms
- **open-matchday:** its 2026/27 daily CSV claims detailed shots/cards/corners across 75 competitions, but its citation metadata uses a non-standard/other license and its disclaimer leaves upstream provider rights unresolved. Decision: HOLD; no download or artifact inspection.
  - https://github.com/oladeeayo/open-matchday
  - https://github.com/oladeeayo/open-matchday/blob/master/DISCLAIMER.md

No new provider was enabled. No data were downloaded. OpenFootball is recorded only as a CC0 fixture-identity cross-check; API-Football and open-matchday remain blocked for feature capture until rights are clear.


### Quote-receipt timestamp integrity follow-up — 2026-12-16

A further read-only PostgreSQL 17.6 check found `current_setting('track_commit_timestamp', true) = 'off'`. The database therefore cannot supply `pg_xact_commit_timestamp(xmin)` as a commit-time receipt fallback.

Together with the live catalog results above — `public.odds_snapshots` RLS enabled but not forced, authenticated UPDATE/DELETE/TRUNCATE/TRIGGER grants, `created_at DEFAULT now()`, and no non-internal triggers — this means the current Supabase row cannot independently prove its original quote-receipt time. A mutable `created_at` is not a tamper-resistant timestamp, and the current database has no commit-timestamp feature enabled to cross-check it.

The #1184 read-only audit body now records this result. No server setting, privilege, RLS policy, trigger, schema, or row was changed. Until a separately authorized append-only external quote receipt exists, the 3,915 timestamp-ordered rows are only candidate historical snapshots; they are not a complete immutable source-before-quote proof. No future quote capture or paid provider request was made.


## 2026-12-17 — Lega Serie A official match reports: written permission required

Documentation-only screen: official Terms of Use restrict the Tools to personal/non-commercial use and prohibit extraction, data mining, robots or similar collection without express written consent. The third-party serie-a-observatory README states that its MIT code license does not cover match data, which belongs to Lega Serie A, and describes report republication/corrections. No report PDF, 2026/27 data row, statistic or outcome was opened. No written authorization or upstream rights clearance exists. Candidate `LEGA_SERIE_A_OFFICIAL_MATCH_REPORTS` remains `HOLD_WRITTEN_PERMISSION_REQUIRED`; source capture, inference and training are false. A local SHA receipt would only become relevant after lawful prospective capture is explicitly authorized. Original V2 candidate, 19 features, 20×2 weights, lambdas and production files remain unchanged. See `research/LEGA_SERIE_A_MATCH_REPORTS_V2_SOURCE_AUDIT_20261217.md` and `research/source_rights/lega_serie_a_match_reports_v2_candidate.json`.


## 2026-12-17 — FootyStats API free tier is not applicable to original Serie A V2

Documentation-only screen: FootyStats' API terms/FAQ permit use in own apps and models and storage in an own database, subject to no raw-data resale/redistribution. However, the free tier is limited to one league (Premier League) and past seasons through 2025/26; Serie A and 2026/27 are not included. The broader league entitlement is paid and is not authorized. The docs describe frequent updates and post-match availability but do not document immutable per-record first-observed/correction timestamps. No account, key, API request, data download, Supabase access, or outcome read occurred. Candidate `FOOTYSTATS_SOCCER_STATS_API` remains `HOLD_NOT_APPLICABLE_TO_SERIE_A_FREE_TIER`. See `research/FOOTYSTATS_API_V2_SOURCE_AUDIT_20261217.md` and `research/source_rights/footystats_api_v2_candidate.json`.


## 2026-12-17 — original forward quote-row receipt added to #1208

The Original Forward-Only branch #1208 now records a deterministic SHA-256 over each complete saved quote row and requires `source_parent_completed < snapshot_time_utc < created_at < commence_time_utc`, with the persistence timestamp not later than the capture clock. The receipt includes quote-row creation time, strict ordering label, quote-row SHA, source-parent completion time, and the verified source artifact/job SHA provenance. Synthetic negative tests cover missing `created_at`, persistence at/before snapshot, at/after kickoff, and after the capture clock. Exact HEAD `61315a0f161813b2c048aa9c2496489aaed7b531` passed push CI #49964385794: 314 V2/source/forward tests + 53 rights/preflight tests; frozen candidate and production `.pkl` unchanged. No real quote rows were fetched in CI; this remains a research-only, default-denied path. #1094's low-level `shadow_preview` guard is overlapping defense-in-depth and should be reconciled rather than blindly merged alongside #1208.


## 2026-12-17 — Original Forward metadata transport hardening and exact-head validation

The current-main Original Forward path was rechecked against main HEAD `84c9f61e0750e73d052a600b201c04a912edb5ae`, its workflow, and the real scheduled run [#49876713202](https://github.com/MaksimBlud/football-ai/actions/runs/49876713202).

- Main workflow blob: `48ce3b0d8e31c4cf293b94500e9c320047311467`; main forward script blob: `5db02cbd1367ed25b994b152acf371421859a014`.
- The real job log reports `quotes_seen=0`, `future_quotes_checked=0`, `v2_diagnostic_previews_captured=0`, `paid_provider_calls=0`, and `supabase_writes=0`. It nevertheless executes the main script's saved-quote read before source archive discovery/parent verification. Therefore this successful no-op run is **not** source-before-quote proof. No quote rows were returned and no preview was produced.
- The source-first orchestration and exact source-job/artifact attestation remain in the open #1208 child chain; the main workflow/script are unchanged until HUMAN-MERGE.

### New child hardening — #1209

- Draft [#1209](https://github.com/MaksimBlud/football-ai/pull/1209), child of #1208, exact HEAD `ee38188f320f6e18911d413330d3c1ceccc47180`.
- Original Forward now requires an explicit non-empty `Content-Type: application/json` on every bounded GitHub metadata response. Missing, null, empty, whitespace-only and non-JSON values fail before body consumption.
- HTTP metadata must include an exact integer 200 status, exact requested response URL, and an explicitly present empty redirect history. Missing or malformed status/URL/history fails closed.
- Synthetic fixtures now model the complete HTTP response metadata. Negative tests cover all rejected media types and missing/malformed response identity.
- Exact-head push CI [#49980162276](https://github.com/MaksimBlud/football-ai/actions/runs/49980162276) completed SUCCESS: **320** original V2/source/forward regression tests, **53** rights/private-artifact preflight tests, and frozen-candidate/production-`.pkl` unchanged guard PASS.
- The first push attempt #49979921421 failed because older synthetic response fixtures omitted `status_code`, `url`, and `history`; those fixtures were corrected and the exact updated HEAD passed. No production code was relaxed to make tests pass.
- #1209 remains Draft, exact-head push CI only; no PR-event validation is claimed. It changes no feature, weight, candidate, lambda, production artifact, database, schedule, or outcome gate.

### Fresh pre-match-only Supabase SELECT

- No future-event snapshot rows were returned.
- Across strictly ordered historical pre-match snapshots, every league has **0 rows in the last 30 days**.
- Serie A remains at **620** strict rows / **63** event identities; newest strict snapshot `2026-10-13 14:48:53.042620 UTC`.
- The aggregate query selected only `league`, `event_id`, `snapshot_time_utc`, `created_at`, and `commence_time_utc`; no score, result, goals, settlement or target-outcome fields were read.
- The latest row's `created_at` is still mutable under the current database grants; SHA-256 of a retrieved row detects content changes but cannot prove the historical first-write time. No Supabase write/DDL or schema change was performed.

### Current scientific boundary

Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`, and historical stability gate FAILED. No admissible prospective cohort has been evaluated: **0/30**. No Brier/LogLoss or superiority claim is available.

No merge, main change, Supabase write/DDL, paid request, production `.pkl` change, protected outcome read, forecast, bet, promotion, schedule change or other-agent setting change occurred.


## 2026-12-17 20:55 UTC — automation run 11 checkpoint

### Fresh main and original V2 invariants

- Fresh main remains `84c9f61e0750e73d052a600b201c04a912edb5ae`; main `PROJECT_CONTINUITY.md` remains the older blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b` (top entry 2026-10-18). This checkpoint is appended only to this research PR branch; main is unchanged.
- Frozen original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows, `active_lambda=0`, `shadow_lambda=1`; historical stability gate remains FAILED. No feature, weight, scaler, imputer, threshold, candidate or production `.pkl` change.

### Current-main runtime defects and latest real runs

- Re-read main `serie_a_v2_forward_capture.py`: it still calls `fetch_saved_upcoming_serie_a_quotes(...)` before `discover_archives(...)`. The main Original Forward entrypoint therefore remains quote-first; the source-first fix is only in the open #1208/#1209 child chain.
- Re-read main `serie_a_v2_current_form_source_capture.py`: it still parses the complete raw CSV with pandas before filtering and writes the complete raw response bytes to the current-season archive. The prefix-only/filter-before-persist fix remains in the open #1191 child chain; the main artifact stays quarantined.
- Latest checked main scheduled Original Forward run [#50082451152](https://github.com/MaksimBlud/football-ai/actions/runs/50082451152): 71 tests PASS; job log reports 0 quotes, 0 future quotes, 0 diagnostic previews, 0 forecasts, 0 paid calls and 0 Supabase writes.
- Latest checked main Current-Form Forward run [#50083772382](https://github.com/MaksimBlud/football-ai/actions/runs/50083772382): 53 tests PASS; job log reports 0 quotes, 0 current-form shadow rows, target outcomes not read/scored, and 0 Supabase writes. A successful no-op/test run is not evidence of prospective model quality.

### Fresh strictly pre-match-only Supabase quote aggregate

A read-only aggregate selected only `event_id`, `snapshot_time_utc`, `created_at` and `commence_time_utc), with the strict predicate `snapshot_time_utc < created_at < commence_time_utc`:

| Metric | 2026-12-17 20:55 UTC |
|---|---:|
| Strict pre-match snapshots | 3,915 |
| Distinct events | 327 |
| Future-event strict snapshots | 0 |
| Future events with a strict snapshot | 0 |
| Latest strict snapshot time | 2026-10-13 14:48:53.042620 UTC |
| Latest strict persisted time | 2026-10-13 14:48:53.157404 UTC |

No odds values, scores, results, settlement fields or target outcomes were selected. The #1184 SELECT-only catalog audit documents that `created_at` is mutable under current table grants, no non-internal trigger enforces immutability, `track_commit_timestamp=off`, and the quote table has no per-row source-run/artifact/SHA receipt columns. Thus the chronology predicate alone is not a tamper-resistant receipt.

### Exact-head PRs available for HUMAN-MERGE

- [#1119 default-deny root hold](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: 8/8 exact-head PR validation runs SUCCESS and 1/1 exact-head push validation SUCCESS. Ready/non-Draft, mergeable, not merged. It gates live source/quote/inference/artifact steps while leaving existing schedule declarations unchanged and moving Supabase credentials from job-wide scope to gated steps.
- [#1184 odds snapshot storage integrity audit](https://github.com/MaksimBlud/football-ai/pull/1184), HEAD `159ec925211f4e8b28e5b6a0c7633fa11ce90f01`: 7/7 exact-head PR checks SUCCESS; SELECT-only catalog SQL and offline tests, no live database workflow.
- [#1185 current-form source metadata provenance audit](https://github.com/MaksimBlud/football-ai/pull/1185), HEAD `ac1a2d0cb8cd9f10a14b1bd1409156a516049e6e`: 6/6 exact-head PR checks SUCCESS; identity/provenance-only audit, no outcome columns in the documented SELECTs.
- [#1121 continuity/source-candidate refresh](https://github.com/MaksimBlud/football-ai/pull/1121) is the branch receiving this checkpoint. Its workflow diff changes PR path filters only; no `schedule` or `cron` declaration is added or modified. Its exact-head CI must be rechecked after this append.
- #1203/#1205 remain divergent (two commits each side from their common base) and touch overlapping current-form source files; do not merge them as a pair. #1208/#1209 remain Draft; their exact-head CI does not change main behavior until HUMAN-MERGE.

### Free-source status

- Big Balls remains the most promising current-season candidate: its Terms allow private response storage and internal model training/evaluation/backtesting, while raw-field redistribution is prohibited. Its OpenAPI/registry/FAQ mark `GET /v1/matches/{id}/statistics` Free and document `corner_kicks`, `yellow_cards`, `red_cards`, plus `stats_as_of`; Free history is current-season only and the route is stored/post-match. However the Serie A capability matrix still says Edge, the API attributes football data to Football-Data.org, and field-level upstream sublicense/coverage are not independently established. Existing #952 therefore remains HOLD; no account, key or API request was created.
- FootyStats Free remains Premier-League-only, not applicable to this Serie A candidate; official Lega reports still require written permission. API-Football Free advertises 100 requests/day and statistics, but its terms do not grant publication/competition rights; no account or API request was made.
- No source is yet authorized for automated capture/inference. Do not infer authorization from a free endpoint label alone.

### Scientific gate and safety

- Eligible prospective forecasts: 0/30. No Brier/LogLoss is available and no superiority over the market is claimed.
- The 30-primary-completed-event feature-input gate is distinct from the 30-eligible-prospective-forecast evaluation gate.
- No target outcomes were opened, no model inference was performed, no provider account/key or paid API request was used, no Supabase write/DDL occurred, no production `.pkl` or schedule was changed, no PR was merged, and main/other-agent settings were untouched.


## 2026-12-18 11:53 UTC — automation run 11 fresh runtime checkpoint

### Fresh main and frozen original V2

- Re-read GitHub `main`: `84c9f61e0750e73d052a600b201c04a912edb5ae`. Main `PROJECT_CONTINUITY.md` is still the older blob `2ce2b5f8a60333f3cc4a0cfdc9c27e7fbdb9741b`, last continuity entry 2026-10-18. This checkpoint is appended only to this existing research branch / PR #1121; main is unchanged.
- The branch copy of `PROJECT_CONTINUITY.md` was blob `fb6fdebe7e7b2fe5baa97e7140019204291c4698` before this append; PR #1121 HEAD was `44fca5d4a8239b7a347d60fd6efffa9a9c0815da`.
- Frozen candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`: 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_lambda=1`; historical stability gate FAILED. No model, weights, feature order, scaler, imputer, production `.pkl`, lambda or evaluation contract changed.

### Fresh scheduled Current-Form Source Capture — 18 December

- Run [#50287550518](https://github.com/MaksimBlud/football-ai/actions/runs/50287550518), job `155109198961`, main SHA above; scheduled event, completed SUCCESS at 2026-12-18T11:39:54Z.
- The job log reports 19 offline tests passed before capture. It created artifact [#17222870591](https://github.com/MaksimBlud/football-ai/actions/runs/50287550518/artifacts/17222870591), `serie-a-v2-current-form-source-capture`, 444,238 bytes, GitHub artifact digest `sha256:575dddb2a815d1f479518be5c5c9ef1d564f2e473c7c71b81d37f51f9364eb9d`.
- Log manifest summary: candidate SHA matches; 10 historical CSVs + 1 current-season CSV; 150 completed prior-day 2026/27 rows; feature-input metadata gate count 150 and passed; paid-provider calls 0; Supabase writes 0; target evaluation outcomes not scored.
- This is not a new inference result. The exact main source script blob remains `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`; it still reads `response.content`, parses the complete current-season CSV, and archives the raw response. The bounded streaming / date-prefix-only / prior-day-only serialization fix is in the open #1191/#1201 chain, not main. Do not treat this main artifact as proof that same-day/future row tails were not tokenized; keep it quarantined for any feature/inference use until the safe source implementation and rights hold are resolved.
- The feature-input gate (30 completed Serie A fixture identities) is distinct from the evaluation gate (30 eligible prospective V2 forecasts). The observed 150 metadata identities do **not** open the target-outcome evaluation gate.

### Fresh Current-Form Forward-Only run — 18 December

- Run [#50287676912](https://github.com/MaksimBlud/football-ai/actions/runs/50287676912), job `155109640513`, main SHA above; triggered by successful source workflow and completed SUCCESS at 2026-12-18T11:40:32Z.
- Artifact [#17222576235](https://github.com/MaksimBlud/football-ai/actions/runs/50287676912/artifacts/17222576235), `serie-a-v2-current-form-forward-preview`, 445,419 bytes, digest `sha256:81044dad30da9f8e810f6a53bf0e7e1c10ca5f63510500ac7914e72cdd3d927f`.
- The log verified the exact parent run `50287550518`, workflow path `.github/workflows/serie-a-v2-current-form-source-capture.yml`, main HEAD, source artifact ID `17222870591`, matching SHA, 150 current-season rows, 3,950 historical rows, source observation `2026-12-18T11:39:50.756466Z`, artifact creation `11:39:52Z`, and parent workflow completion `11:39:54Z`. The forward verifier ran after parent completion.
- Main current-form forward entrypoint performs latest-source preflight before creating the Supabase client and reading saved quotes. However, the run reports `quotes_seen=0`, `v2_current_form_shadow_captured=0`, target outcomes not read/scored, evaluation gate closed, paid calls 0 and production/Supabase writes 0. Thus there was no per-quote source-before-quote observation, no 19-feature calculation and no shadow preview. The `VERIFIED` status proves archive/parent transport checks, not provider rights, immutable upstream first-observed time, or safe main-source CSV parsing.

### Original Forward remains a separate unresolved path

- Main `serie_a_v2_forward_capture.py` blob `5db02cbd1367ed25b994b152acf371421859a014` still reads saved quotes before discovering/verifying source archives.
- The source-first orchestration, exact source-job attestation, bounded archive transport, quote-row SHA and strict `source_parent_completed < snapshot_time_utc < created_at < commence_time_utc` checks remain in Draft #1208/#1209. #1209 HEAD `ee38188f320f6e18911d413330d3c1ceccc47180` has 2 exact-head push checks SUCCESS; it is not in main and no PR-event CI is claimed.
- The filtered current-form source parser / bounded transport is in the #1191/#1201 chain. #1201 HEAD `87596a11d7c6c20414dff326d89c0c2925348833` has exact-head push check SUCCESS; it remains Draft and off main. #1211 adds a bounded-member-reader regression on its #1207 parent chain, exact HEAD `9c98545dafa04c8e66674fc5dd5bd4666af46a33`, 2 exact-head checks SUCCESS; it remains Draft.

### Fresh Supabase read-only pre-match quote metadata

One SELECT grouped only `league`, row/event counts, strict timestamp predicate, and max timestamps. No odds prices, scores, result, settlement or target-outcome columns were selected.

- All leagues: 3,966 snapshots / 327 event IDs; 3,915 rows satisfy `snapshot_time_utc < created_at < commence_time_utc`; **0 future events with a strict quote**.
- Serie A: 625 snapshots / 63 event IDs; 620 strict rows; latest strict snapshot `2026-10-13 14:48:53.042620 UTC`; latest strict persisted time `2026-10-13 14:48:53.157404 UTC`.
- This timestamp ordering remains candidate metadata only: #1184 documents mutable `created_at`, broad authenticated mutation privileges, no immutable receipt trigger, and `track_commit_timestamp=off`. A row digest does not prove original first-write time. No Supabase write/DDL occurred.

### HUMAN-MERGE and current blockers

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) remains open, non-Draft, mergeable, not merged; exact HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`; all 9 reported check runs are SUCCESS. It is the root default-deny workflow hold and still requires the owner's manual merge. Existing schedules are preserved; live source/quote/inference steps and credential scope are gated.
- [#1121](https://github.com/MaksimBlud/football-ai/pull/1121) receives this checkpoint only. Its exact-head CI must be rechecked after the append; no merge is performed.
- The previous checkpoint's statement that there were no 18 December V2 source/forward runs is superseded: fresh GitHub Actions now shows the two successful runs above.
- Source rights remain uncleared for automated Football-Data capture under the latest policy evidence. No provider request beyond the existing main workflow run was made by this audit. No new provider was enabled.

### Scientific boundary and safety

- Prospective eligible forecasts remain 0/30; Brier and LogLoss are not calculated; no superiority claim over the de-vigged market is supported.
- `active_lambda=0` remains market fallback; `shadow_lambda=1` remains research-only.
- No target-outcome evaluation read, feature calculation, inference, training/refit, threshold tuning, production `.pkl` change, paid API request, Supabase write/DDL, main update, merge, bet, publication, auto-promotion, schedule change or other-agent setting change occurred in this checkpoint.


## 2026-12-18 12:57 UTC — automation run 11 source-rights and scientific-gate checkpoint

This checkpoint covers only the original `MARKET_ANCHOR_1X2_V2`. It records a new documentation-only source candidate audit and clarifies the frozen historical stability failure. No live source was enabled.

### New free-source candidate — SoccerdataAPI legacy service

- New direct-main [#1212](https://github.com/MaksimBlud/football-ai/pull/1212), exact HEAD `7ea3bdaf03da105590c0edcf817a5047fb77c803`, adds a documentation-only audit, machine-readable rights record, seven offline unit tests, and an offline-only workflow. PR CI was queued when this checkpoint was written.
- The current website advertises a $0 plan, 75 requests/day, all leagues/countries, and up to seven years of historical data. The same site announces migration to StatPal and says existing customers may use the legacy API only until 2027-01-01.
- The API documentation is version 1.0.0, last updated 2023-10-10; it does not document a match-statistics schema proving all 19 frozen feature families or a per-record first-seen/correction history.
- The 2023-09-01 Terms of Service prohibit bots/scripts and systematic retrieval without written permission, and treat databases/content as proprietary. No written permission for automated capture, private retention, model inference, AI training or product use was found.
- Decision: `HOLD_WRITTEN_PERMISSION_SCHEMA_AND_PROVENANCE_REQUIRED`. No account/key, API request, download, source data, Supabase operation or protected outcome access occurred. This source is not integrated.

### Latest main Free Real-Quote Diagnostic

- Main run [#50296109499](https://github.com/MaksimBlud/football-ai/actions/runs/50296109499), 2026-12-18 12:33 UTC, completed SUCCESS. Artifact [#17226502395](https://github.com/MaksimBlud/football-ai/actions/runs/50296109499/artifacts/17226502395), 425,068 bytes, GitHub digest `sha256:19e4999d0bdaf45b2c24aec14e05bb9e6fb0760bd04efca1b62deef107378899`.
- The job log reports 3,800 historical rows, 0 quoted fixtures, 0 quotes seen, 0 future quotes checked, 0 V2 diagnostic previews, 0 paid calls, 0 Supabase writes, and no target-outcome evaluation read/scoring. This is a successful no-op diagnostic, not a feature calculation or model forecast.
- Latest relevant main Actions inventory still contains the 18 December source capture #50287550518, current-form forward #50287676912, and diagnostic #50296109499; no 18 December run of the separate Original Forward workflow was found.

### Confirmed source-capture embargo hazard remains on main

- Main current-form Source Capture code still reads the complete current-season CSV response, parses it through the full-row parser, and writes the unfiltered raw response into the archive. The successful main source artifact #17222870591 must remain quarantined and must not be used as proof that same-day/future row tails were not tokenized.
- The safe date-prefix-first, prior-day-only serialization and bounded streaming implementation is already in the #1191/#1201 Draft chain. Do not duplicate it or treat the main artifact's `target_outcomes_read=false` manifest field as independent proof that protected same-day/future row tails were not parsed.
- Main Original Forward still reads saved quotes before discovering/verifying source archives. Source-first orchestration and exact source-job/quote-row attestation remain in the #1188/#1208/#1209 Draft chain. No quote rows or prospective previews were available.

### Frozen historical stability gate — exact reason for FAILED

The pre-2026/27 `MARKET_ANCHOR_1X2_V1_ROBUSTNESS` report blob `96d2f462849a70276a2c27a2c0cc18ec0672b00a` confirms the unchanged preregistered V2 stability gate failure:

- Six prior walk-forward seasons were evaluated; only **2/6** had a dual Brier-and-LogLoss win, below the frozen requirement of at least four.
- Final 2025/26 OOT sample: 380 matches. Candidate-minus-market mean Brier delta `-0.0010154220`, but 95% CI high `+0.0032368771` and bootstrap probability better `68.31%`.
- Mean LogLoss delta `-0.0011567799`, but 95% CI high `+0.0060389577` and bootstrap probability better `63.17%`.
- The frozen gate requires both 95% CI upper bounds below zero and both probabilities at least 95%. Neither metric meets that uncertainty requirement, and the prior-season dual-win count also fails. This is why the gate correctly remains FAILED; no threshold or weight was changed.

These are historical pre-2026/27 robustness results, not evidence from the protected prospective cohort. The separate target-outcome evaluation gate remains 0/30.

### Fresh pre-match-only Supabase state

A read-only aggregate over `public.odds_snapshots` selected only league, event identity, and pre-match timestamps:

- Serie A: 625 snapshots, 620 satisfying `snapshot_time_utc < created_at < commence_time_utc`.
- Future events with a strict quote: 0.
- Latest strict Serie A snapshot: 2026-10-13 14:48:53 UTC.

No odds prices, scores, results, settlement fields or target-outcome columns were selected. The existing #1184 audit still documents that mutable `created_at` is not a tamper-resistant receipt.

### Exact-head PR state and merge boundary

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119), HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f`: 8/8 exact-head PR checks and 1/1 exact-head push check SUCCESS. Direct-main, non-Draft root default-deny hold; it preserves existing cron declarations while gating live steps and narrowing credential scope. HUMAN-MERGE only.
- [#1171](https://github.com/MaksimBlud/football-ai/pull/1171), HEAD `a75d8a360ee441ce58c1f0a048df2021d1c5e0fd`: 7/7 exact-head PR checks SUCCESS. Direct-main CI runtime lock for the original V2 core only; no model/weight changes.
- [#1184](https://github.com/MaksimBlud/football-ai/pull/1184): 7/7 exact-head PR checks SUCCESS; read-only odds-snapshot integrity audit.
- [#1185](https://github.com/MaksimBlud/football-ai/pull/1185): 6/6 exact-head PR checks SUCCESS; read-only source-metadata provenance audit.
- [#1121](https://github.com/MaksimBlud/football-ai/pull/1121) current HEAD `4fe3172366d1501e3bbeb9d675491b049b99324f`: 8/8 exact-head PR checks and 2/2 exact-head push audits SUCCESS, but the branch is 176 commits ahead of main and its diff is 23 files / 10,073 additions / 3,984 deletions. Do not merge this broad continuity/source-candidate bundle blindly; review or split it.
- #1212 is a new direct-main documentation-only source audit; await exact-head PR and push CI before treating it as complete.

No PR was merged; main, production `.pkl`, original weights/features/lambdas, Supabase data/schema, schedules and other-agent settings were not changed. No paid request, target-outcome opening, inference, bet, publication or auto-promotion occurred.


## 2026-12-18 13:01 UTC — follow-up: successor terms, exact PR validation, and overlapping root holds

### StatPal successor review completed

The prior checkpoint said the successor's terms and pricing had not yet been established. That statement was true at 12:57 UTC and is superseded by this follow-up:

- StatPal's homepage now advertises a 14-day trial and states that the card is charged after 14 days unless cancelled. The pricing table lists Starter at $29/month and All Sports at $129/month, while the homepage header separately says plans start at $19/month. No permanent $0 plan was found.
- StatPal's Terms of Service are effective/last updated 2025-01-22. They prohibit systematic retrieval without written permission, unauthorized automated systems/scrapers/offline readers, and use of service/data for a revenue-generating endeavor, commercial purpose, or personal benefit.
- Public coverage advertises soccer stats (shots, corners, cards) and historical matches, but exact Serie A entitlement, all-19-feature parity, and per-record first-observed/revision timestamps remain unverified.
- No account, trial, payment details, API key, API call, or data download was used. The successor is not a permissible free replacement under the evidence reviewed.
- [#1212](https://github.com/MaksimBlud/football-ai/pull/1212) now has final exact HEAD `bb1b8e18fb97b789e62ce826dec485d4ba2c736c`, 7/7 exact-head PR checks and 1/1 exact-head push check SUCCESS. It remains documentation-only and does not authorize either legacy SoccerdataAPI or StatPal.

### Existing source-rights work — do not duplicate

- [#1196](https://github.com/MaksimBlud/football-ai/pull/1196) is the existing Dec-16 Football-Data policy refresh on the current rights stack. Its fail-closed manifest denies automated capture, frozen inference, AI training, commercial use and public-product use; authorization remains null. It is Draft and stacked, with 1/1 PR and 1/1 push checks SUCCESS.
- [#1170](https://github.com/MaksimBlud/football-ai/pull/1170) already audits the soccer-dataset repackaging. It documents the repository-level CC-BY claim versus unresolved upstream Football-Data/API-Football rights and rejects its timestamps as source-before-quote proof. It is open, non-Draft, with 6/6 exact-head PR checks SUCCESS.
- Existing audits #1153 (API-Football), #1169 (Open-Matchday), #1157 (Sports Data Vault), and #1147 (Football Charts) are already open. Do not create duplicate audits for these candidates.
- The original V2 historical candidate's training source lineage includes Football-Data.co.uk data. Its current published fair-use policy excludes commercial or AI data-training projects involving automated bots/scrapers and limits the free use to personal betting/academic research with manual or light twice-weekly retrieval. This does not grant rights for the current model/product workflow. Do not add automated downloads, refit, or expand the training set from this source without written rights clearance; the frozen candidate remains untouched.

### Root live-access holds overlap

- [#1119](https://github.com/MaksimBlud/football-ai/pull/1119) and [#1130](https://github.com/MaksimBlud/football-ai/pull/1130) are both open, non-Draft, direct-main, mergeable, and each has 8/8 exact-head PR checks plus 1/1 push check SUCCESS.
- They overlap on the same four live workflows (current-form source capture, current-form forward, original forward, free quote diagnostic) and both set `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`, remove job-wide Supabase credentials, and gate live steps.
- #1119 is the newer root restack and additionally guards candidate recovery and the frozen shadow-test workflow with a large external-access hold test. #1130 has a separate dedicated live-access-hold validation workflow. These are overlapping alternatives, not two independent changes to merge blindly. HUMAN-MERGE must select/reconcile one root hold; do not merge both without a file-level conflict/redundancy review.
- #1119 remains the newer root candidate for manual review; #1130 is not a second merge instruction.

### Continuity bundle size

The updated [#1121](https://github.com/MaksimBlud/football-ai/pull/1121) head `ba42fe5e228d5fadbe7f85f6cb3658680caf0d39` has 8/8 exact-head PR checks and 2/2 exact-head push audits SUCCESS, but its diff is 177 commits ahead of main, 23 files, 10,130 additions and 3,984 deletions. It is mergeable according to GitHub but remains too broad for a blind merge; review or split the accumulated continuity/source-audit bundle first.

No source was enabled; no provider request, payment, protected-outcome read, inference, training/refit, production artifact change, Supabase write/DDL, main update, PR merge, schedule change or other-agent configuration change occurred.


## 2026-12-18 13:09 UTC — final policy-refresh CI and source-candidate validation

### Football-Data fair-use page refreshed in the existing rights stack

- [#1196](https://github.com/MaksimBlud/football-ai/pull/1196) now points to exact HEAD `df31054c86bedd6ebd01413c00db6ec8641a0b5a`, remains Draft and stacked on #1195 (not a direct-main merge candidate).
- The official contact/fair-use page was accessible on 2026-12-18 and displayed `Updated: 16/12/26`. A local paraphrase note was added at `research/source_rights/evidence/football_data_contact_fair_use_20261218.md`, SHA-256 `2ad6b37938bb926175691fe617b6617a8faaa895760eb4b2ad12c66c6434e491`. A separate report `research/MARKET_ANCHOR_V2_PROVIDER_POLICY_EVIDENCE_20261218.md` records the review.
- The manifest now pins that note and keeps all source-capture, inference, AI-training, commercial and public-product permissions false with `authorization=null`. Manifest Git blob SHA-1 is `db7868d294b1c70d454866981cb6e92662fdd88c`; `market_anchor_v2_workflow_access_preflight.py` pins the same blob.
- Fresh exact-head PR CI [#50301705062](https://github.com/MaksimBlud/football-ai/actions/runs/50301705062) and push CI [#50301698454](https://github.com/MaksimBlud/football-ai/actions/runs/50301698454) both SUCCESS; each ran 53 tests. Logs explicitly confirm the frozen candidate and production `.pkl` files are unchanged.
- The two-session-per-week limit is not authorization for the project's daily collector. No provider data was downloaded, no provider was contacted, and no paid subscription was used.

### SoccerdataAPI / StatPal candidate audit complete

- [#1212](https://github.com/MaksimBlud/football-ai/pull/1212), exact HEAD `bb1b8e18fb97b789e62ce826dec485d4ba2c736c`, has 7/7 exact-head PR checks and 1/1 push check SUCCESS. It remains a documentation-only HOLD: legacy SoccerdataAPI has no written automated-capture rights; successor StatPal has no permanent free tier and its published terms prohibit unauthorized automation and personal/commercial-benefit use.
- No account, trial, payment detail, API key, API request, or data download occurred.

### No authorization or model state change

The current Football-Data policy refresh confirms the existing source-rights HOLD. The historical candidate remains frozen; no new training/refit or inference was performed. No 2026/27 target outcomes were read, no evaluation gate was advanced, and no weights/features/lambdas/thresholds were changed. Main and Supabase remain untouched.


## 2026-12-18 13:12 UTC — exact-head closeout for source audits

- [#1212](https://github.com/MaksimBlud/football-ai/pull/1212) final exact HEAD `52fa2d3a10b8b2c66457180b4ce5195588163b38`: 7/7 PR checks and 1/1 push check SUCCESS; the dedicated offline audit ran 8 unit tests. The final report records the SoccerdataAPI pricing discrepancy (homepage headline from $14/month versus detailed $0/75-requests/day plan), legacy migration deadline, restrictive 2023 terms, and the StatPal successor's trial-only/free-plan and rights restrictions. No account, trial, payment, API request, or data download occurred.
- [#1196](https://github.com/MaksimBlud/football-ai/pull/1196) final exact HEAD `df31054c86bedd6ebd01413c00db6ec8641a0b5a`: 1/1 PR check and 1/1 push check SUCCESS, 53 tests each. The 2026-12-18 Football-Data fair-use note is SHA-256 pinned; manifest blob SHA-1 and workflow preflight agree; all usage permissions remain denied and authorization remains null.
- This is a source-rights outcome, not a model-quality result. No new source is authorized, no prospective feature calculation or inference is permitted, and no protected outcome gate is advanced.
