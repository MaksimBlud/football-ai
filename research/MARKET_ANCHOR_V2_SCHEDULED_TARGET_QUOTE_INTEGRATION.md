# MARKET_ANCHOR_1X2_V2: scheduled target quote provenance integration

Research-only manual path; this does not change the frozen V2 model, weights,
feature order, medians, scaler, production artifacts, Supabase, or active lambda.

## Required order

1. Re-verify the owner-only private historical source bundle and its exact manifest SHA.
2. Fetch and verify the owner-authored, unedited GitHub source-bundle time witness.
3. Re-parse the exact pinned official Lega Serie A PDF and require the canonical
   schedule receipt to match that PDF byte-for-byte by SHA and parsed fixture table.
4. Fetch and verify the owner-authored, unedited schedule/source binding comment.
5. Require source witness < schedule witness < local quote request/response < kickoff.
6. Make one explicit manual StrikerAPI get_line_movement request through the
   existing private target-quote client.
7. Require the actual provider response's game ID, team IDs, home/away names,
   and kickoff to match the witnessed source fixture and official schedule.
8. Require every provider quote snapshot to follow the schedule witness and
   precede kickoff.
9. Re-verify the private quote bundle, publish only its manifest SHA and fixture
   identity as a GitHub quote witness, then verify:
   source witness < schedule witness < every quote snapshot <= quote witness < kickoff.

## Outcome and privacy controls

- Only the exact scheduled response placeholders game.result = null,
  game.home.score = null, and game.away.score = null are admitted.
- Any non-null target outcome or any other outcome-shaped key is rejected.
- Provider home/away names are projected from the documented get_line_movement
  response and compared to the official schedule; names are not caller-only metadata.
- Raw historical source and quote response bytes remain in owner-only local
  directories outside the repository and GITHUB_WORKSPACE.
- No raw source, odds, API key, or quote payload is uploaded or posted.
- GitHub comments contain only SHA-256 values and fixture identity.
- No workflow invokes this capture function; the workflow added here runs only
  offline unit tests and has no schedule, secrets, or provider credentials.
- quote_receipt_eligible_for_evaluation remains false. Local HTTP clock offset
  is not independently attested and no model evaluation is performed.


## Provider plan and rights constraints (checked 2026-12-24)

- Official get_line_movement documentation: 10 credits per target match; the free plan includes 500 credits/month (50 such calls) and the latest two seasons. Each snapshot exposes captured_at and the game object exposes the provider's game ID, team IDs and names. See https://strikerapi.com/docs/get-line-movement.
- Official get_game documentation: 5 credits per match; game_ids accepts up to 10 matches in one request, but each match still costs the same 5 credits. The free plan therefore covers at most 100 matches/month and only the latest two seasons. See https://strikerapi.com/docs/get-game.
- Usage rights allow storing pulled data and using it internally for research, backtesting and training while the account remains open. Raw odds/lines cannot be redistributed as a bulk feed, export, file or dataset. See https://strikerapi.com/docs/usage-rights.
- A strict pre-scheduled-kickoff cut uses captured_at < scheduled kickoff. Do not rely on is_pregame alone: the provider documents that delayed real starts can leave a line marked pregame after the scheduled start. This implementation deliberately uses the stricter captured_at cutoff.
- Thirty prospective quote captures would use 300 of the 500 monthly credits, leaving 200 credits for up to 40 historical get_game matches. A complete 3,799-match historical rebuild through get_game would cost 18,995 credits, approximately 38 monthly free allowances before any prospective quotes; it is not a viable one-month free backfill. The frozen training candidate is therefore not to be rebuilt from this plan.
- No StrikerAPI calls are made by this module or its CI workflow. The module is manual-only; actual credit use remains zero until a separately authorized manual capture.
