# MARKET_ANCHOR_1X2_V2 — GitHub server-time witnesses

## Purpose

The local capture clients deliberately mark their wall-clock timestamps unverified. This helper adds an independent GitHub server-time anchor without uploading source statistics, quote bytes, prices, API keys, or target outcomes.

It is a separate provenance layer. It does not change the frozen V2 candidate, 19 features, medians, weights, lambdas, production artifacts, or either frozen gate.

## Manual sequence

1. Run the existing private source-bundle verifier (verify_private_capture_bundle) and hash the exact manifest.json bytes with sha256_file.
2. Publish a SOURCE_BUNDLE witness with create_github_timestamp_witness. The public GitHub comment contains only the source manifest SHA-256 and public target fixture identity.
3. Verify the returned comment with verify_witness_comment. Keep the returned comment_id, created_at_utc, and payload_sha256.
4. Run the existing private quote-bundle verifier (verify_private_target_quote_bundle) and hash its exact manifest.json.
5. Publish a QUOTE_BUNDLE witness. It binds the exact source witness comment ID and payload digest, plus the quote manifest SHA-256 and same fixture identity.
6. Verify both comments, then call verify_source_quote_timestamp_order with the admitted provider captured_at_utc values and target kickoff.

publish_bundle_witness is a convenience wrapper that calls a supplied private-bundle verifier before hashing and publishing a manifest witness. It does not select or run a provider endpoint.

## What the proof means

The verifier requires:

GitHub source-comment created_at < every provider quote captured_at <= GitHub quote-comment created_at < scheduled kickoff

GitHub's server timestamps anchor when the exact manifest digests were publicly committed. The source and quote comments must be by the repository owner, belong to the same issue, remain unedited (updated_at == created_at), and contain canonical exact-field JSON. Duplicate JSON keys, non-finite constants, edited comments, wrong issue/author, mismatched bundle SHA, fixture mismatch, and out-of-window quote timestamps fail closed.

The comment body contains no raw response, team statistics, odds, prices, scores, or outcomes. The GitHub token is passed only in the HTTP Authorization header and is never placed in the comment or receipt.

## Limits — evaluation remains closed

- Provider captured_at_utc remains a provider assertion; this helper does not independently certify the bookmaker or provider clock.
- It does not independently authenticate the official target fixture schedule.
- It does not authenticate the local HTTP client's wall clock or monotonic clock.
- It does not read target outcomes or open the preregistered 30-primary-completed-event evaluation gate.
- quote_receipt_eligible_for_evaluation remains false, even when the timestamp order proof passes.
- The existing quote receipt remains research-only; no inference, Brier/LogLoss scoring, market-comparison claim, or promotion is enabled.

## Runtime and safety

The helper is opt-in. Importing it performs no network request. Only an explicit call to create_github_timestamp_witness or publish_bundle_witness writes a GitHub issue/PR comment. The validation workflow uses synthetic comments and performs no live network calls, StrikerAPI calls, paid API calls, Supabase reads/writes, or cron changes.


## Private-bundle integration

The bundle-level verifier is verify_private_bundle_time_witnesses. It re-runs the existing source and quote private-bundle verifiers, checks that the quote manifest points to the exact supplied source bundle and same target fixture, recomputes both manifest SHA-256 values, validates the owner-authored GitHub comments, and checks the provider snapshot times against the two GitHub server timestamps. It returns only hashes, timestamps and proof flags; it never returns odds or source statistics. The caller must pass the verified private bundle paths and the two GitHub comment JSON objects. Evaluation eligibility remains false.
