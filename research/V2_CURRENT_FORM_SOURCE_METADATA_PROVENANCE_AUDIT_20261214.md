# Original MARKET_ANCHOR_1X2_V2 — current-form source metadata audit

**Audit date:** 2026-12-14  
**Scope:** read-only provenance and table-security metadata for the current-form feature-input identity gate.  
**Decision:** HOLD for use of Supabase timestamps as first-observed provenance. This does not invalidate the separate GitHub source-archive SHA/run attestation.

## Data minimization

The live data query selected only:

- `match_date`
- `home_team`
- `away_team`
- `source`
- `source_updated_at_utc`
- `persisted_at_utc`

It did not select `home_goals`, `away_goals`, `result`, score, odds, probability, or settlement fields. No protected target outcome was opened or evaluated.

## Read-only findings

For `public.league_finished_results`, `league='SERIE_A'`, `season='2026-2027'`:

| Field | Observed value |
|---|---:|
| Identity rows | 143 |
| Distinct (date, home, away) identities | 143 |
| Earliest match date | 2026-08-22 |
| Latest match date | 2026-12-07 |
| Missing/blank `source` | 132 / 143 |
| Missing `source_updated_at_utc` | 143 / 143 |
| Earliest `persisted_at_utc` | 2026-08-29 09:00:44.281441 UTC |
| Latest `persisted_at_utc` | 2026-12-08 01:49:17.161745 UTC |

The successful main source-capture run #49159555865 reported 140 completed prior-day current-season rows and created artifact #16695372223 at 2026-12-13 20:27:10 UTC (ZIP SHA-256 `fb1168e4a7383fabb937ed1064990e5eff571f8787d58d31c203ac5998ba2cbf`). The archive was not downloaded or opened in this audit. The 140-versus-143 difference is an unresolved identity-set discrepancy; it is not evidence that any particular row is missing, and this audit does not inspect protected outcomes to resolve it.

All 143 current-season rows have NULL `source_updated_at_utc`; 132 have no nonblank `source`. These columns therefore cannot independently establish upstream first-observed time or provider lineage for this cohort.

`persisted_at_utc` has a database default of `timezone('utc', now())`, but no non-internal table trigger was found. A default records a value on insert; it does not make the value immutable. The table grants also include UPDATE for `service_role`. Do not treat the current value as an immutable first-persistence attestation.

## Table access controls

- RLS is enabled; FORCE RLS is disabled.
- Effective table-level grants for both `anon` and `authenticated` include SELECT, INSERT, UPDATE, DELETE, TRUNCATE and TRIGGER.
- The discovered row policies are limited to `service_role` SELECT and INSERT.
- RLS may deny row operations to roles without a matching policy even when a table grant exists. This audit does not claim that anon/authenticated can read or mutate rows through PostgREST.
- TRUNCATE is not governed by row-level policies; the table-level TRUNCATE grant is a material over-grant requiring owner review.
- No non-internal trigger was found to enforce immutable source timestamps.

## Interpretation for V2

1. Keep the existing source-before-quote contract: a source artifact must be created by an authenticated successful source job before the quote, and its exact bytes must pass SHA verification.
2. Do not use `persisted_at_utc` as proof that a row first existed before a quote.
3. Keep the current-form quote-time identity check fail-closed. It must compare only date/team identity metadata strictly before the quote's UTC date and must not read target outcomes.
4. The GitHub archive's run ID, completion clock, artifact ID, raw-response digest and filtered-archive digest are separate provenance evidence. This audit does not replace them.
5. The 30-primary-completed-event feature-input gate is not the separate 30-eligible-prospective-forecast evaluation gate. The separate prospective evaluation gate remains closed.

## Safety and remediation boundary

This is a documentation and offline-test PR only.

- No Supabase writes or DDL.
- No grants, policies, triggers, or table rows changed.
- No provider request or paid API.
- No source artifact downloaded.
- No protected 2026/27 outcome read or score.
- No model inference, training, refit, threshold tuning, or promotion.
- No candidate, 19-feature contract, weights, scaler, imputer, lambda, production `.pkl`, schedule, or main change.

Any privilege remediation must be separately reviewed by the database owner with the site's required access paths and policies understood first. Do not run ad hoc GRANT/REVOKE or RLS changes from this audit.
