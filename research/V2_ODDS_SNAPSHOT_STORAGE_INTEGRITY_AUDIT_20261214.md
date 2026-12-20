# MARKET_ANCHOR_1X2_V2 — odds snapshot storage integrity audit

Date: 2026-12-14  
Scope: read-only metadata and strict pre-match aggregates for `public.odds_snapshots`.  
No odds prices, fixture outcomes, scores, settlement fields, or protected 2026/27 outcome values were selected.

## Why this audit exists

The original V2 prospective quote reader depends on a trustworthy chronology:

`snapshot_time_utc < created_at < commence_time_utc`

That predicate is necessary but does not, by itself, prove that the persisted timestamp is immutable or that the table is protected from destructive table-level privileges.

The reproducible SQL in `research/sql/v2_odds_snapshot_integrity_audit.sql` reads catalog metadata only. It contains SELECT statements only and is intentionally not wired to a scheduled workflow or database credentials.

## Fresh read-only findings (2026-12-14)

### Pre-match quote availability

A strict aggregate over rows satisfying the chronology predicate returned:

| Metric | Observed |
|---|---:|
| Strict pre-match snapshots | 3,915 |
| Distinct events represented | 327 |
| Future events with any saved snapshot | 0 |
| Latest strict snapshot | 2026-10-13 14:48:53.042620 UTC |

The separate future-only query returned zero rows and zero events. Therefore there is no currently saved future quote from which to produce a new prospective V2 capture.

### RLS and effective privileges

Catalog checks returned:

| Property | Result |
|---|---|
| RLS enabled | true |
| FORCE RLS | false |
| `anon` effective SELECT | false |
| `authenticated` effective SELECT | true |
| `authenticated` effective INSERT | true |
| `authenticated` effective UPDATE | true |
| `authenticated` effective DELETE | true |
| `authenticated` effective TRUNCATE | true |
| `authenticated` effective TRIGGER | true |

The only row-level policy found was `anon reads upcoming product odds`, a SELECT policy scoped to `anon`. No `authenticated` policy was found.

Important distinction: RLS controls row access; it does not constrain the table-level TRUNCATE privilege. The effective `authenticated_truncate=true` result is therefore a real over-grant that deserves owner review. This audit does **not** prove that an attacker currently has a working PostgREST route to execute TRUNCATE; it proves the database role has the table privilege.

### Timestamp immutability and provenance

- No non-internal trigger was found on `public.odds_snapshots`.
- `created_at` has a `now()` default, but no trigger enforcing immutability was found.
- The table schema has no per-row `source_run_id`, `source_artifact_id`, or `source_sha256` columns. Source-before-quote proof currently has to be independently linked through the V2 source archive/attestation artifacts; the quote row alone does not carry that link.

## Interpretation

The strict chronology filter is useful and the existing 3,915 rows satisfy it, but the table is not independently demonstrated to be an append-only, provenance-complete research ledger.

The most direct privilege concern is `authenticated` having TRUNCATE despite RLS being enabled. The absence of an immutability trigger means privileged updates could also rewrite chronology metadata. Neither issue is repaired by changing the model or by changing its frozen feature contract.

## Safety and required human boundary

- This PR adds only a read-only SQL audit and offline tests.
- No Supabase writes, DDL, grants, policies, triggers, or data changes were executed.
- No odds values or protected outcomes were read.
- No paid provider request was made.
- No production model artifact or frozen V2 parameter was changed.

Do not apply a blanket RLS migration: RLS is already enabled. Any future privilege remediation must be owner-reviewed against the actual API/workflow access contract and performed as a separately authorized migration. This research branch intentionally does not propose or execute a grant change.


## 2026-12-20 fresh SELECT-only confirmation

The same metadata-only audit was rerun against the live project on 2026-12-20. The quote-table query selected only event identity and chronology columns (event_id, snapshot_time_utc, created_at, commence_time_utc) and returned aggregates; no odds prices, probabilities, scores, results, settlement fields, or protected 2026/27 target outcomes were selected.

For public.odds_snapshots, league=SERIE_A:

| Metric | 2026-12-20 observation |
|---|---:|
| Stored rows | 625 |
| Distinct events | 63 |
| Strict snapshot_time_utc < created_at < commence_time_utc rows | 620 |
| snapshot_time_utc >= commence_time_utc rows | 5 |
| created_at >= commence_time_utc rows | 5 |
| created_at <= snapshot_time_utc rows | 0 |
| created_at > audit clock rows | 0 |
| Future events with a strict pre-kickoff quote | 0 |
| Latest strict quote created_at | 2026-10-13 14:48:53.157404 UTC |

The five rejected rows overlap exactly with both snapshot-at/after-kickoff and persistence-at/after-kickoff predicates. They are excluded from the strict pre-match cohort. No new future quote is available for original V2 forward capture.

### Current access-control recheck

- RLS remains enabled and FORCE RLS remains disabled.
- authenticated still has effective SELECT, INSERT, UPDATE, DELETE, TRUNCATE and TRIGGER privileges on odds_snapshots.
- anon still has no effective SELECT table privilege on odds_snapshots. The discovered anon reads upcoming product odds row policy does not itself grant a table privilege.
- No non-internal trigger exists on odds_snapshots.
- created_at remains NOT NULL with a now() default; this default is not an immutability guarantee.
- The full column inventory still has no per-row source_run_id, source_artifact_id or source_sha256 receipt.

This is a fresh confirmation of the previously documented storage-integrity concern, not proof that a PostgREST path can execute TRUNCATE and not a claim that any row was altered. It reinforces that created_at must not be treated as an immutable timestamp. Source-before-quote evidence must continue to be established by the separately verified source workflow/artifact and quote-row SHA, while the database privilege and timestamp-remediation question remains owner-reviewed.

**Safety:** SELECT-only; no Supabase writes or DDL; no grants, policies, triggers or rows changed; no odds values or protected outcomes read; no paid provider calls; no production .pkl, candidate, V2 features/weights/lambdas, schedule or main change.


## 2026-12-20 role-bypass clarification — SELECT-only catalog recheck

A follow-up catalog-only query distinguishes table SQL grants from effective row access under RLS:

| Role | BYPASSRLS | UPDATE / DELETE / TRUNCATE table privileges |
|---|---:|---|
| `anon` | false | false / false / false |
| `authenticated` | false | true / true / true |
| `service_role` | true | true / true / true |
| `postgres` (table owner) | true | true / true / true |

The only policy on `public.odds_snapshots` is the `anon reads upcoming product odds` SELECT policy. No `authenticated` policy exists. Therefore, the `authenticated` SQL grants must **not** be described as proof that an ordinary authenticated PostgREST request can update/delete rows: RLS still has no applicable authenticated write policy. `TRUNCATE` is not constrained by row-level policies, so the table-level TRUNCATE grant remains a privilege over-grant, but this catalog query does not prove a PostgREST route can execute it.

The `service_role` and table-owner `postgres` roles bypass RLS and have UPDATE/DELETE/TRUNCATE. A privileged service-role/table-owner path can therefore rewrite `created_at`; no non-internal timestamp trigger exists and `track_commit_timestamp=off`. The GitHub secret named `SUPABASE_KEY` is not inspectable here, so this audit does not claim which database role that secret represents.

No row was changed, and there is no evidence that any historical quote row was altered. The correct conclusion is narrower: `created_at` is not database-enforced immutable against privileged roles; ordinary authenticated row-level write access was not demonstrated. Remediation remains owner-reviewed; no grants, policies, triggers, DDL or data were changed.
