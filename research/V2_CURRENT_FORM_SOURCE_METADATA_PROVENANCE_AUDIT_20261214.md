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



## 2026-12-16 fresh SELECT-only follow-up

**Scope:** repeat only the current-season fixture-identity/source-clock aggregate on live Supabase. No score, result, odds, probability, or settlement columns were selected. The current source ZIP was not downloaded or opened in this follow-up because main's current source-capture implementation still archives the unfiltered raw response; its SHA and parent timing alone do not prove the prior-day-only archive policy.

For `public.league_finished_results`, `league='SERIE_A'`, `season='2026-2027'`:

| Field | 2026-12-16 observation |
|---|---:|
| Raw identity rows | 153 |
| Distinct raw (date, home, away) identities | 153 |
| Canonical unique fixture identities after the existing V2-local Atalanta alias | 150 |
| Alias duplicate rows | 3 |
| Earliest match date | 2026-08-22 |
| Latest match date | 2026-12-14 |
| Missing/blank source | 142 / 153 |
| Missing source_updated_at_utc | 153 / 153 |
| Earliest persisted_at_utc | 2026-08-29 09:00:44.281441 UTC |
| Latest persisted_at_utc | 2026-12-15 09:58:18.790707 UTC |
| SHA-256 of sorted canonical identity payload | `f9deeac17db3f05a65ba3dc51c49126b3b8874e06866367d9ca3e4d3c68cd25a` |

The 150 canonical identity count is a fresh **feature-input identity count only**. It is not a source archive parity proof, does not establish provider first-observed clocks, and does not open the separate 30-eligible-prospective-forecast evaluation gate.

The contemporaneous main source run [#49844662775](https://github.com/MaksimBlud/football-ai/actions/runs/49844662775) reported 150 prior-day current-season rows and uploaded artifact `17023305111` (ZIP SHA-256 `71d4f8d992edda9db36cdffb28772e090f78067e40af1c1d68676ea633c990a9`). The subsequent main forward run [#49878119059](https://github.com/MaksimBlud/football-ai/actions/runs/49878119059) verified the parent run and artifact digest, but captured **0** quotes and **0** V2 shadow rows, and read/scored **0** target outcomes. Because main's source capture writes the raw response bytes before prior-day filtering, the artifact remains quarantined and was not inspected here.

The original 2026-12-14 identity reconciliation (140 canonical identities) remains historical evidence for that earlier capture. It must not be silently carried forward as the current count. This follow-up confirms 150 canonical identities on 2026-12-16, while the independent provider/source-clock deficiency remains: 142/153 source names missing and 153/153 source update clocks missing.

**Safety:** SELECT-only; no Supabase writes/DDL; no artifact download; no protected outcomes read; no model inference, training, refit, threshold tuning, or promotion; no production `.pkl`, main, schedule, or agent-setting changes.


## 2026-12-26 fresh SELECT-only follow-up

**Scope:** repeat only the current-season fixture-identity and source-clock aggregate on live Supabase. The query selected `match_date`, `home_team`, `away_team`, `source`, `source_updated_at_utc`, and `persisted_at_utc`; it did not select scores, goals, result codes, odds, probabilities, settlement fields, or target outcomes. No source artifact bytes were downloaded or opened.

For `public.league_finished_results`, `league='SERIE_A'`, `season='2026-2027'`:

| Field | 2026-12-26 observation |
|---|---:|
| Raw identity rows | 163 |
| Distinct raw (date, home, away) identities | 163 |
| Canonical unique fixture identities after the existing V2-local Atalanta alias | 160 |
| Alias duplicate rows | 3 |
| Earliest match date | 2026-08-22 |
| Latest match date | 2026-12-20 |
| Missing/blank source | 152 / 163 |
| Missing source_updated_at_utc | 163 / 163 |
| Earliest persisted_at_utc | 2026-08-29 09:00:44.281441 UTC |
| Latest persisted_at_utc | 2026-12-22 06:31:35.723006 UTC |
| SHA-256 of sorted canonical identity payload | `50e789773e7872d9288ab2c205aae9ba70fa0eb6df77cdd660c2fc9b8e23b6da` |

The 160 canonical identity count is a metadata-only count. It is **not** an identity-set parity proof against the current source artifact: matching row counts do not prove matching fixture identities, and the artifact was deliberately not downloaded or opened.

### Contemporaneous main source capture — metadata only

[Current-Form Source Capture run #51944383189](https://github.com/MaksimBlud/football-ai/actions/runs/51944383189) completed successfully on main SHA `84c9f61e0750e73d052a600b201c04a912edb5ae` at 2026-12-26 11:59:19 UTC. Its log reports 160 completed primary events, 160 strictly prior-day current-season rows, `feature_source_gate_passed=true`, 10 historical files, 11 files total, zero paid provider calls, zero Supabase writes, and `target_outcomes_scored=false`.

It uploaded public GitHub Actions artifact `17911081126` (445,438 bytes; created 2026-12-26 11:59:16 UTC; SHA-256 `a4c2b98fb88ff740579a1360b990e791283ec9ac04d24974e557454106c2cfe5`). The artifact metadata was checked, but its bytes were not downloaded or opened. The 160-row count matches the 160 canonical metadata count numerically only; no SHA or identity-set equality is claimed.

The main source-capture implementation still archives the raw upstream current-season response before its in-memory feature filtering. Therefore this public artifact remains quarantined from identity-set reconciliation and model use until the filtered-archive/privacy repair is on the accepted rights chain. The existing Draft filtered-source restack [#1191](https://github.com/MaksimBlud/football-ai/pull/1191) (exact HEAD `dfb15413a07354ec598ddb861789f5f8c2d23f41`) has both exact-head push run [#50445931827](https://github.com/MaksimBlud/football-ai/actions/runs/50445931827) and PR run [#50445934213](https://github.com/MaksimBlud/football-ai/actions/runs/50445934213) successful; it remains Draft and stacked on the rights/source-first chain.

The feature-input gate has 160 completed primary events, above its preregistered minimum of 30. This permits only the predeclared strictly prior-day rows as lagged feature inputs. It does **not** open the separate 30-eligible-prospective-forecast target-outcome evaluation gate, which remains closed. No target outcomes were read or scored in this audit.

**Safety:** SELECT-only; no Supabase writes/DDL; no artifact download/open; no protected target-outcome read; no inference, training/refit, threshold tuning, promotion, production `.pkl`, candidate/feature/weight/lambda/protocol change, main update, merge, schedule change, or other-agent change.


## 2026-12-26 23:02 UTC — fresh identity, source-clock and access-control recheck

This refresh re-ran the existing six-statement audit SQL through read-only Supabase queries. It selected only fixture identity/source-clock metadata and PostgreSQL catalog/security metadata. It did not select scores, goals, result codes, odds, probabilities or settlement fields, and performed no writes or DDL.

### Current 2026/27 Serie A identity and source-clock metadata

| Field | Current value |
|---|---:|
| Raw identity rows | 163 |
| Distinct raw (date, home, away) identities | 163 |
| Canonical unique fixture identities | 160 |
| Alias duplicate rows / groups | 3 / 3 |
| Canonical identity SHA-256 | `50e789773e7872d9288ab2c205aae9ba70fa0eb6df77cdd660c2fc9b8e23b6da` |
| First / latest match date | 2026-08-22 / 2026-12-20 |
| Missing or blank `source` | 152 / 163 |
| Missing `source_updated_at_utc` | 163 / 163 |
| First `persisted_at_utc` | 2026-08-29 09:00:44.281441 UTC |
| Latest `persisted_at_utc` | 2026-12-22 06:31:35.723006 UTC |

The three canonical duplicate groups are the same V2-local alias issue (`Atalanta BC → Atalanta`), on 2026-08-23 vs Sassuolo, 2026-08-31 vs Bologna, and 2026-09-05 against AS Roma. The source-capture gate reports 160 canonical identities, matching the current metadata audit. These are fixture identities only; no result values were selected.

The source metadata remains inadequate as first-observed provenance: 152 rows have missing/blank source name and all 163 lack `source_updated_at_utc`. `persisted_at_utc` is populated by a column default (`timezone('utc', now())`) but there is no non-internal trigger enforcing immutability. It must not be treated as source-first evidence.

### Current access-control result for `public.league_finished_results`

| Control | Result |
|---|---|
| RLS enabled | true |
| RLS forced | false |
| `anon` table-level privileges | SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER, REFERENCES |
| `authenticated` table-level privileges | SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER, REFERENCES |
| Row policies | service_role INSERT and SELECT only |
| Non-internal triggers | 0 |

**Security blocker:** table-level TRUNCATE privilege is not governed by row-level policies. The catalog query reports it for both `anon` and `authenticated`; therefore the absence of anon/authenticated row policies does not neutralize the TRUNCATE grant. This is a high-severity access-control finding for the feature-input source table. No grant, policy, RLS or trigger was changed; remediation is explicitly outside this research-only PR.

Supabase Security Advisor separately continues to report five public tables with RLS disabled: `teams`, `predictions`, `match_statistics`, `league_prediction_ledger`, and `epl_ai_market_pair_ledger`.

### Gate interpretation

The source-capture workflow reads only `match_date,home_team,away_team` from this table for the 30-primary-completed-event feature-input gate. The fresh canonical metadata count is 160, so that feature-input gate is satisfied. This is not the prospective evaluation gate: there are still 0 eligible completed prospective forecasts, and no target outcomes were read or scored for evaluation. The 160 identities must not be counted as forecasts.

No Supabase write/DDL, API request, provider-credit spend, source-artifact download, protected target-outcome read, inference, training/refit, model/feature/weight change, production `.pkl` change, main update, merge, promotion or bet occurred in this refresh.
