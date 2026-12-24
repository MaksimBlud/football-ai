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
