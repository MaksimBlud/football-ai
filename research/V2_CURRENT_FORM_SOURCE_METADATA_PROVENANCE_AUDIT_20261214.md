# Original MARKET_ANCHOR_1X2_V2 — current-form source metadata audit

**Audit date:** 2026-12-14  
**Scope:** read-only provenance and table-security metadata for the current-form feature-input identity gate.  
**Decision:** HOLD for use of Supabase timestamps as first-observed provenance. This does not invalidate the separate GitHub source-archive SHA/run attestation.

## Data minimization

The live data queries selected only:

- match_date
- home_team
- away_team
- source
- source_updated_at_utc
- persisted_at_utc

They did not select home_goals, away_goals, result, score, odds, probability, or settlement fields. The downloaded source artifact was inspected only for its ZIP/CSV hashes, header, and the fixture-identity prefix (date, home team, away team). No result/statistic tail fields were read from the 2026/27 CSV.

## Read-only findings

For public.league_finished_results, league='SERIE_A', season='2026-2027':

| Field | Observed value |
|---|---:|
| Raw identity rows | 143 |
| Distinct raw (date, home, away) identities | 143 |
| Canonical unique fixture identities | 140 |
| Duplicate rows after V2-local alias normalization | 3 |
| Earliest match date | 2026-08-22 |
| Latest match date | 2026-12-07 |
| Missing/blank source | 132 / 143 |
| Missing source_updated_at_utc | 143 / 143 |
| Earliest persisted_at_utc | 2026-08-29 09:00:44.281441 UTC |
| Latest persisted_at_utc | 2026-12-08 01:49:17.161745 UTC |

### Exact 140/140 source identity reconciliation

The successful main source-capture run #49159555865 reported 140 completed prior-day current-season rows. Its source artifact was independently downloaded and checked:

- Parent run #49159555865 succeeded on main SHA 84c9f61e0750e73d052a600b201c04a912edb5ae and completed at 2026-12-13 20:27:14 UTC.
- Artifact ID: 16695372223.
- GitHub Actions ZIP SHA-256: fb1168e4a7383fabb937ed1064990e5eff571f8787d58d31c203ac5998ba2cbf. The downloaded bytes match this digest.
- Embedded serie_a_2627.csv SHA-256: 5b6b35cdbb1b376daa0f4937222c48970c05adf14637349553e0142db1f67d6e. The embedded bytes match the source manifest.
- Source observation time: 2026-12-13 20:27:08.439934 UTC; artifact creation followed at 20:27:10 UTC.
- The source CSV has 140 prior-day fixture identities spanning 2026-08-22 through 2026-12-07.

The raw Supabase count of 143 includes three duplicate identity rows caused by the V2-local alias Atalanta BC -> Atalanta:

- 2026-08-23: Atalanta–Sassuolo;
- 2026-08-31: Atalanta–Bologna;
- 2026-09-05: AS Roma–Atalanta.

After applying this existing V2-only alias, Supabase has 140 unique fixture identities. The SHA-256 of the sorted canonical identity payload is exactly equal on both sides:

| Source | Canonical identity count | SHA-256 |
|---|---:|---|
| Archived Football-Data CSV identity prefix | 140 | 075b15c8d5b24a0284c65d0e70dcea1e228deee5e2afc367827167520e5b45a1 |
| Supabase identity-only query | 140 | 075b15c8d5b24a0284c65d0e70dcea1e228deee5e2afc367827167520e5b45a1 |

This resolves the earlier 140-versus-143 discrepancy: it is alias duplication, not a missing source-fixture set. The comparison used only fixture identity metadata; it did not inspect goals, scores, result codes, odds, settlement fields, or target-outcome correctness.

The feature-input gate recorded by the source run was 140 completed primary events, above the preregistered minimum of 30. This is only the lagged-feature input gate. It does not open the separate 30-eligible-prospective-forecast evaluation gate.

### Source-clock limitation

All 143 raw current-season metadata rows have NULL source_updated_at_utc; 132 have no nonblank source. These columns therefore cannot independently establish upstream first-observed time or provider lineage for this cohort.

persisted_at_utc has a database default of timezone('utc', now()), but no non-internal table trigger was found. A default records a value on insert; it does not make the value immutable. The table grants also include UPDATE for service_role. Do not treat the current value as an immutable first-persistence attestation.

## Table access controls

- RLS is enabled; FORCE RLS is disabled.
- Effective table-level grants for both anon and authenticated include SELECT, INSERT, UPDATE, DELETE, TRUNCATE and TRIGGER.
- The discovered row policies are limited to service_role SELECT and INSERT.
- RLS may deny row operations to roles without a matching policy even when a table grant exists. This audit does not claim that anon/authenticated can read or mutate rows through PostgREST.
- TRUNCATE is not governed by row-level policies; the table-level TRUNCATE grant is a material over-grant requiring owner review.
- No non-internal trigger was found to enforce immutable source timestamps.

## Interpretation for V2

1. Keep the existing source-before-quote contract: a source artifact must be created by an authenticated successful source job before the quote, and its exact bytes must pass SHA verification.
2. Do not use persisted_at_utc as proof that a row first existed before a quote.
3. Keep the current-form quote-time identity check fail-closed. It must compare only date/team identity metadata strictly before the quote's UTC date and must not read target outcomes.
4. The GitHub archive's run ID, completion clock, artifact ID, raw-response digest and filtered-archive digest are separate provenance evidence. This audit does not replace them.
5. The 30-primary-completed-event feature-input gate is not the separate 30-eligible-prospective-forecast evaluation gate. The separate prospective evaluation gate remains closed.

## Remaining source and storage blockers

The identity reconciliation does not establish provider-issued rights for automated capture, inference, AI training, or public artifact storage. It also does not make the current main source archive privacy-safe: main still stores the full raw current-season CSV response. The existing prefix-only parser and filtered-archive fixes in the Draft source chain (#1143/#1144) remain necessary before the artifact can be treated as containing only admissible lagged rows. The live source/quote workflows should remain default-denied until provider rights and private artifact storage are owner-cleared.

## Safety and remediation boundary

This is a documentation, SELECT-only audit, and offline-test PR.

- No Supabase writes or DDL.
- No grants, policies, triggers, or table rows changed.
- No provider request or paid API.
- One existing GitHub Actions source artifact was downloaded; only its ZIP/CSV SHA, manifest, header, and fixture-identity prefix were inspected.
- No protected 2026/27 outcome was read or scored; no goal, score, result, odds, or settlement field was inspected.
- No model inference, training, refit, threshold tuning, or promotion.
- No candidate, 19-feature contract, weights, scaler, imputer, lambda, production .pkl, schedule, or main change.

Any privilege remediation must be separately reviewed by the database owner with the site's required access paths and policies understood first. Do not run ad hoc GRANT/REVOKE or RLS changes from this audit.
