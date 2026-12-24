# MARKET_ANCHOR_1X2_V2 — official schedule to source-witness binding

## Purpose

This research-only sidecar binds the exact official Serie A schedule receipt bytes and the exact official PDF SHA-256 to the already verified private V2 source-bundle manifest SHA-256. It does not modify the immutable source bundle. Instead, it posts a separate owner-authored GitHub issue comment that references the exact source-witness comment ID and payload digest.

The sidecar is deliberately separate from the frozen MARKET_ANCHOR_1X2_V2 candidate. It does not change the 19 features, medians, weights, active_lambda=0, shadow_lambda=1, production artifacts, or either frozen gate.

## Required sequence

1. Download the pinned official Lega Serie A PDF with the bounded, no-redirect downloader and run build_schedule_receipt from research/serie_a_v2_official_schedule_receipt.py. The parser must verify the exact PDF bytes, the pinned PDF SHA-256, and the target fixture.
2. Run the existing private source-bundle verifier. The source bundle must already have an owner-only private location and exact request/response/manifest digests.
3. Re-read and verify the owner-authored SOURCE_BUNDLE GitHub timestamp witness with verify_witness_comment from serie_a_v2_github_timestamp_witness.py.
4. Call create_schedule_source_binding_witness with the exact receipt JSON bytes, the same exact PDF bytes, the verified source-witness result, and provider fixture identity. It posts only hashes and fixture identity, then re-reads the GitHub comment to obtain the server timestamp.
5. After a separately authorized quote capture, verify the QUOTE_BUNDLE witness using the existing witness module. Then call verify_schedule_source_quote_order with the source, schedule, and quote witness results plus only the quote captured_at_utc values.

The required order is:

source GitHub witness < schedule-binding GitHub witness < every provider quote captured_at <= quote GitHub witness < target kickoff

The schedule binding also proves that the exact receipt SHA and official PDF SHA are attached to the exact source bundle manifest SHA. The schedule fixture's home/away names and kickoff must match the provider fixture identity in the source witness.

## What is and is not proven

- The PDF SHA is rechecked against the exact supplied PDF bytes and the pinned official PDF SHA.
- The receipt JSON bytes are SHA-256 hashed exactly; duplicate keys, NaN, Infinity, non-UTF-8 bytes, and non-canonical witness JSON are rejected.
- The schedule-binding GitHub comment must be authored by the repository owner, belong to the exact issue, remain unedited, and be re-read from GitHub.
- The source witness and quote witness must reference the same exact source bundle witness and target fixture.
- The verifier only receives quote timestamps; it does not read or return odds, prices, statistics, scores, or outcomes.
- The receipt's own server_time_attested and schedule_receipt_eligible_for_quote flags must remain false. The new GitHub sidecar adds an independent timestamp; it does not rewrite the original receipt.
- quote_receipt_eligible_for_evaluation remains false even after the time-order proof passes. The preregistered 30-primary-completed-event gate is not opened by this module.

## Network and data safety

Importing this module and running its validators make no network calls. Only an explicit call to create_schedule_source_binding_witness uses the caller-supplied session and GitHub token. The GitHub comment contains only hashes, IDs, and fixture identity. It never contains raw PDF bytes, raw source statistics, quote bytes, prices, API keys, or target outcomes.

CI uses synthetic receipt bytes, synthetic witness comments, and a fake HTTP session. It performs no StrikerAPI request, no paid API call, no Supabase read/write, no artifact upload, and no cron or workflow-schedule change.

This is an additional provenance layer, not a live quote capture and not a model-quality result.
