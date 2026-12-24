# Original MARKET_ANCHOR_1X2_V2 — live feature-input gate alias audit

**Observed:** 2026-12-24 06:49 UTC  
**Scope:** metadata-only, read-only Supabase audit for the existing Serie A current-form *feature-input* gate. This is not the separate prospective outcome-evaluation gate.

## Exact metadata result

The query read only `match_date, home_team, away_team` from `public.league_finished_results`, filtered to `league='SERIE_A'` and `season='2026-2027'`. No goals, scores, result, settlement, odds, or target-outcome fields were selected.

- Raw rows: **163**
- Unique fixture keys before V2 alias normalization: **163**
- Unique fixture keys after the existing V2-only `Atalanta BC → Atalanta` normalization: **160**
- Canonical collisions: exactly three pairs:
  - 2026-08-23: Atalanta–Sassuolo / Atalanta BC–Sassuolo
  - 2026-08-31: Atalanta–Bologna / Atalanta BC–Bologna
  - 2026-09-05: Roma–Atalanta / Roma–Atalanta BC

No duplicate rows remain after canonicalization. The existing `count_unique_completed_primary_events` already applies this alias before counting; this PR adds a regression for the exact three-collision shape so future refactors cannot inflate the gate from 160 to 163.

The existing feature-input minimum is 30, so the canonical metadata count is 160 and the feature-input gate count is above its minimum. This does **not** open the separate target-outcome evaluation gate, which remains **0/30**.

As an independent public consistency check, StrikerAPI's Serie A coverage page, updated 2026-12-22, reports 160 finished 2026/27 matches: https://strikerapi.com/serie-a. This is corroboration, not a substitute for the Supabase query or a live provider request.

## Change and limits

- Test-only protection for the already-existing canonicalization; no runtime behavior change.
- No changes to the frozen 19-feature contract, medians, 20×2 weights, candidate SHA, `active_lambda=0`, `shadow_lambda=1`, model code, or production artifacts.
- No target outcomes were read. The query did not select score/result columns.
- No Football-Data or StrikerAPI request, API key use, credit spend, quote capture, Supabase write/DDL, cron/schedule change, or artifact upload.
- This metadata regression does not authorize or re-enable the quarantined public Football-Data source-capture workflow. Root default-deny/HUMAN-MERGE controls remain separate.
