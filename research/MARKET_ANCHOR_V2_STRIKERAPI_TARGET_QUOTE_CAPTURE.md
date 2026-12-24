# MARKET_ANCHOR_1X2_V2 — private target quote capture

## Scope

This manual-only client connects an already verified private StrikerAPI get_game
source bundle to a later get_line_movement request for the same target fixture.
It is research plumbing only. It does not call The Odds API, Supabase, the V2
feature builder or production inference.

## Ordering and identity

1. Re-run verify_private_capture_bundle on the source bundle.
2. Re-read the validated projection and check its SHA against the verified digest.
3. Derive target game/team IDs and kickoff only from that verified source receipt.
4. Require source capture < local quote-request start < local response receipt < kickoff.
5. Verify the actual prepared POST request, exact endpoint, request body, API-key
   header, HTTP 200, no redirects, JSON content type, identity encoding and bounded
   response bytes.
6. Validate the response target game ID, home/away IDs, kickoff, scheduled status,
   bookmaker captured_at values and complete 1X2 prices.
7. Save exact request/response bytes and a sanitized receipt in a write-once,
   owner-only local directory outside the repository and GITHUB_WORKSPACE.

The raw target quote response is never uploaded, committed, sent to Supabase or
written to a GitHub Actions artifact. The API key is never persisted.

## Scheduled response null placeholders

The current StrikerAPI OpenAPI examples for scheduled fixtures show
`game.result: null`, `game.home.score: null`, and `game.away.score: null`.
The quote receipt first requires `game.status == "scheduled"`, then permits
only those three exact JSON-null placeholders. Any non-null value, any
`outcome` object, any alternate score field, or any outcome-shaped field
inside bookmaker movement remains rejected. This is schema compatibility,
not target-outcome use; the receipt still records
`target_outcome_fields_used=false` and
`quote_receipt_eligible_for_evaluation=false`.

References: [StrikerAPI get_line_movement](https://strikerapi.com/docs/get-line-movement)
and [StrikerAPI OpenAPI examples](https://mcp.strikerapi.com/openapi.json).

## Scientific and operational limits

- No live API request has been made and no provider compatibility claim is implied.
- The local UTC clock and its offset are not independently authenticated. A
  monotonic duration is recorded only as a local ordering diagnostic.
- Target fixture metadata in the source receipt is still caller-originated;
  matching the provider response detects mismatch but does not independently
  authenticate the fixture schedule.
- The upstream source validator still reports four card features as
  BLOCKED_UNVERIFIED_CARD_SEMANTICS. This client cannot make the frozen 19-feature
  vector eligible and does not invoke the V2 builder.
- Every receipt remains quote_receipt_eligible_for_evaluation=false.
- No workflow, cron, Supabase operation, paid request or production path invokes
  this client. An owner must explicitly supply an API key, HTTP session and private
  directory to call it manually.

The original MARKET_ANCHOR_1X2_V2 candidate SHA, 19-feature contract, 20x2
weights, active_lambda=0, shadow_lambda=1, frozen gates and production artifacts
are unchanged. No target outcomes are read.
