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
