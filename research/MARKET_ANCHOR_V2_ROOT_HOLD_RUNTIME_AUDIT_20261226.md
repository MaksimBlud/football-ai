# Original MARKET_ANCHOR_1X2_V2 — fresh-main runtime and source-safety audit

**Observed:** 2026-12-26 20:21 UTC  
**Main:** `84c9f61e0750e73d052a600b201c04a912edb5ae`  
**Scope:** identity/time metadata, workflow definitions, and diagnostic JSON only. No target score/result fields were selected from Supabase; no raw source CSV or quote payload was opened.

## 1. Main still runs the live source path

Current-main workflow blob:
- `.github/workflows/serie-a-v2-current-form-source-capture.yml`
- Git blob `9722416862b42d55ff7181003353c39620f23cf2`

It still has the daily `50 5 * * *` schedule, job-wide `SUPABASE_URL` / `SUPABASE_KEY`, an unguarded current-form capture step, and an `always()` upload of the raw source directory.

Current-main script blob:
- `serie_a_v2_current_form_source_capture.py`
- Git blob `9f48a4a6e78d5d7ffa193ec6f24b394162f36ab4`

The current CSV parser calls `pd.read_csv(BytesIO(raw), low_memory=False)` before filtering by date, then parses FTHG/FTAG/FTR and card/corner columns for the full file. It calls `pd.read_csv` again to count all rows. Thus the successful main source-capture run is **not** proof that same-day/future result tails were never tokenized. The report's 160 prior-day rows are feature-source rows only; they are not prospective forecasts and do not open the target-outcome evaluation gate.

The safe filtered parser exists in Draft [PR #1191](https://github.com/MaksimBlud/football-ai/pull/1191), exact HEAD `dfb15413a07354ec598ddb861789f5f8c2d23f41`. It reads only date/team prefixes for embargoed rows, fully parses only eligible prior-day rows after the 30-primary-event feature-input gate, and archives filtered rows rather than the raw upstream response. Its recorded exact-head runs passed 250 V2/source/forward tests plus 53 provider-rights/private-archive tests. It is not on main and remains stacked on the rights/source-first chain.

## 2. Fresh actual main workflow runs

### Current-form source capture

[Run #51944383189](https://github.com/MaksimBlud/football-ai/actions/runs/51944383189) — SUCCESS.

- Source artifact: `17911081126`
- GitHub artifact SHA-256: `a4c2b98fb88ff740579a1360b990e791283ec9ac04d24974e557454106c2cfe5`
- Size: 445,438 bytes
- 10 historical CSVs plus current-season `I1.csv`
- Reported feature-input gate: 160 canonical completed primary fixtures
- Reported prior-day current-season rows: 160
- Candidate SHA: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`

This run executed the unsafe full-file parser described above. Its artifact is not accepted as outcome-blind source evidence for same-day/future tails.

### Current-form forward-only preview

[Run #51964213702](https://github.com/MaksimBlud/football-ai/actions/runs/51964213702) — SUCCESS.

- Diagnostic artifact: `17918052769`
- Artifact SHA-256: `2f0a97a37f4194952a14d821f39288ff0dc842535474ad1f05c2076cef25ba4c`
- Verified source artifact: `17911081126`, SHA above
- Authenticated source parent: run `51944383189`, exact main SHA above, completed `2026-12-26T11:59:19Z)
- Source artifact created `2026-12-26T11:59:16Z`
- Verified source observation: `2026-12-26T11:59:14.567445Z`
- Historical rows: 3,960; current-season lagged rows: 160
- At verification, source age: 10,563 seconds
- `quotes_seen=0`; `v2_current_form_shadow_captured=0`
- `target_outcomes_read=false`; `target_outcomes_scored=false`
- No writes, paid calls, refit, selection or publication

This proves the forward reader verifies the existing source artifact and correctly produces no preview without a saved quote. It does not prove a real V2 inference.

### Original old-season forward

[Run #51963701775](https://github.com/MaksimBlud/football-ai/actions/runs/51963701775) — SUCCESS.

- Diagnostic artifact: `17916914905`
- Artifact SHA-256: `8c2053d5d5e1832975fabc00b3c4f3e62b43e670a1e7705315c1901ffbd35a2f`
- Verified parent source artifact: `17912414078`
- Parent source SHA-256: `81f314178b9613634697f61e136949db16896ba1019f16169f0322e4f092480c`
- 10 historical source files / 3,800 historical results
- `quotes_seen=0`; `future_quotes_checked=0`; `v2_diagnostic_previews_captured=0`
- Target outcomes not read; no paid calls or Supabase writes

## 3. Read-only Supabase metadata

Project read was SELECT-only. The odds query selected only league, event identity, snapshot time and kickoff time, with the strict predicate `snapshot_time_utc < commence_time_utc`; no prices or results were selected.

- 3,915 strictly pre-match snapshot rows across 9 leagues
- 327 unique events
- 0 future events with a saved pre-match snapshot
- 0 future snapshots in the last 7 days
- Latest Serie A pre-match snapshot: `2026-10-13T14:48:53.042620Z`
- `public.league_h2h_bookmaker_snapshots` remains empty

The current-form feature-input gate was independently rechecked using only `match_date, home_team, away_team` for Serie A 2026/27:

- 163 raw metadata rows
- 160 unique canonical fixture identities
- 0 incomplete identities
- Date range: 2026-08-22 through 2026-12-20
- No identity rows were persisted after the source parent completed at `2026-12-26T11:59:19Z`

The three canonical duplicate fixture identities are alias variants involving `Atalanta` / `Atalanta BC` (Atalanta–Sassuolo on 23 Aug, Atalanta–Bologna on 31 Aug, AS Roma–Atalanta on 5 Sep). After the existing V2-local alias canonicalization, the unique count is exactly 160, matching the source-capture report. This is an identity-only finding, not a read of scores or results.

## 4. Root default-deny hold

This PR's exact base is current main `84c9f61e0750e73d052a600b201c04a912edb5ae`; root-hold HEAD before this note is `2ad94f559a4e43a65379d9857d7c625e6908bf6f`.

The root hold:
- sets `MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=false`;
- removes Supabase credentials from job-wide environments;
- gates all live source/quote/inference steps and artifact uploads;
- pins the existing GitHub Actions;
- preserves the existing cron expressions byte-for-byte.

The six source/forward/recovery workflow holds are required because the current main workflows remain capable of live capture. The root hold does not retroactively delete already-created artifacts.

Existing root-hold validation on HEAD `2ad94f559a4e43a65379d9857d7c625e6908bf6f` is from 6 Dec 2026 (8 PR checks and one push check, all successful); it is not fresh validation for this 26 Dec review. This note is intended to accompany a new exact-head CI run. HUMAN-MERGE only.

## 5. Frozen-model boundary

- Original candidate SHA: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
- Original 19 features, weights, scaler, medians and feature order unchanged
- `active_lambda=0` remains the market fallback
- `shadow_lambda=1` remains research-only
- 0 eligible prospective forecasts toward the 30-forecast target-outcome evaluation gate
- No Brier/LogLoss comparison is currently admissible

No provider request/credit, The Odds API call, Supabase write/DDL, production `.pkl` change, target-outcome read, model inference, merge, cron change or other-agent change was performed in this audit.
