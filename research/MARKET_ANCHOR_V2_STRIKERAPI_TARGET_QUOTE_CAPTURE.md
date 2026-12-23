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


## Transport metadata fail-closed hardening

The HTTP capture client now requires `response.url` to be present as a string
and exactly equal to the fixed StrikerAPI endpoint. It also requires
`response.history` to be an explicit empty list or tuple. Missing URL/history,
a null history, or a non-sequence history is rejected before the response body
is parsed or persisted. This is defense-in-depth around the prepared-request,
HTTP 200 and no-redirect checks; it does not change the unverified local-clock
status or evaluation eligibility.

Offline regressions cover missing URL, missing history, malformed history,
redirects, and cleanup of the reserved private bundle on rejection.


The same fail-closed transport rule now applies to the historical source
capture client: `response.url` must be present and exactly equal to the fixed
StrikerAPI endpoint, and `response.history` must be an explicit empty list or
tuple. Missing or malformed response metadata is rejected before the raw body
is parsed or persisted. The target-quote validation workflow now runs both
source-capture and target-quote transport regression suites on the exact PR
head.


## Scheduled response placeholders — 2026-12-23

The public StrikerAPI `get_schedule` example represents a scheduled fixture with
`home.score=null`, `away.score=null`, and `result=null`. The quote receipt
validator now accepts only these explicit JSON-null placeholders for forbidden
outcome keys. Any non-null value remains a hard rejection, including numeric zero,
an empty string, or a nested object. No outcome field is copied into the market
receipt or feature projection.

This is a schema-compatibility allowance, not permission to read a result. The
scheduled status, target identity, kickoff, source-before-quote chronology, and
per-bookmaker pre-kickoff `captured_at` checks remain mandatory. Offline tests
cover null placeholders, non-null result/score rejection, and no persistence of
a rejected target response.

Public schema reference: StrikerAPI `get_schedule` documents the null score and
result placeholders for scheduled fixtures:
https://strikerapi.com/docs/get-schedule
