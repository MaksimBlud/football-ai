# Original MARKET_ANCHOR_1X2_V2 — schedule witness semantic guard

Date: 2026-12-30

## Finding

The schedule-first witness-chain verifier previously authenticated exact schedule request/response bytes with SHA-256 and checked owner-witness references and server chronology. It did not independently parse the schedule response. Therefore a correctly hashed response could still contain a non-zero completed-match summary, non-null result/score, or sportsbook/model fields while the witness payload asserted `target_outcomes_read=false`.

This was a semantic-evidence gap, not a SHA mismatch.

## Guard added

The offline verifier now:

1. Requires the exact canonical Serie A 2026/27 `list_games` scheduled request shape, one UTC date equal to the witnessed kickoff date, bounded limit/offset, and an optional team filter consistent with the target.
2. Parses the exact response bytes only after SHA verification.
3. Reuses `project_scheduled_fixture_response` from the existing V2 credit-plan module, which rejects completed-match summaries, non-null outcome placeholders, market fields, undocumented response fields, and malformed scheduled rows.
4. Requires the witnessed target fixture to appear exactly once and match the schedule witness's game ID, home/away IDs, and kickoff.
5. Keeps the evaluation gate closed and never reads target outcomes or runs inference.

## Scope

Offline regression tests only. No StrikerAPI or The Odds API request, no credit spend, no Supabase access/write/DDL, no workflow schedule, no production model artifact, no original V2 feature/weight/lambda change, no target-outcome read, no inference, no bet, and no merge.

The parent schedule capture chain remains manual-only and source-first until a separately reviewed schedule-first runtime adapter is implemented. This guard validates raw schedule semantics; it does not claim that runtime integration is complete.
