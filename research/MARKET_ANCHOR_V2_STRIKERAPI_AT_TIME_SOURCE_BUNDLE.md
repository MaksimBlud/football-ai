# MARKET_ANCHOR_1X2_V2 — at-time quote bound to a verified source bundle

Status: manual-only integration hardening; offline CI only. No live StrikerAPI request or credit spend occurred.

## Purpose

The low-level \`get_line_at_time\` client validates exact request/response bytes and a source archive SHA, but its direct API accepts a caller-supplied source timestamp and arbitrary source bytes. This child adds a safer supported entrypoint that starts from the already verified private \`get_game\` source bundle.

## Required order

1. Re-run \`verify_private_capture_bundle\` through the existing private target-quote source verifier.
2. Re-read the validated projection and bind it to the verifier's SHA.
3. Derive target game ID, target team IDs, target kickoff and requested quote time from the verified source receipt.
4. Require every source row in the bundle to refer to the same target fixture and quote time.
5. Require every provider update <= its capture time < the requested quote time < target kickoff.
6. Build a deterministic ZIP containing the exact four source-bundle members and re-verify the source bundle before any quote request.
7. Only then call the low-level \`get_line_at_time\` client. Its validator requires the source archive SHA and capture time to precede every included bookmaker \`at_time.captured_at\`.

The ZIP is retained only inside the owner-only private quote bundle. Its SHA is recorded in the quote manifest. The raw quote response remains private; later closing and derived fields are excluded from the validated projection.

## What this proves

- The quote client no longer needs a caller-supplied source capture timestamp on the supported wrapper path.
- The source bundle's manifest/request/response/validated bytes are copied into a deterministic archive and SHA-bound.
- All source receipts are checked for consistent target game/team IDs, quote time and kickoff before the at-time request.
- A source verification or digest change fails before the quote client is called.

## What remains unproven

- The source receipt's target IDs and local capture clock originate from the upstream manual source-capture workflow; this wrapper does not independently authenticate the provider's clock or official fixture schedule.
- Expected home/away abbreviations remain explicit caller inputs. They must be matched to a separately checked outcome-blind fixture witness before evaluation use.
- The at-time quote response's bookmaker capture timestamps are provider supplied; the wrapper checks their order but does not independently authenticate the provider clock.
- The four card-derived V2 features remain blocked because their source semantics are not proven equivalent to the original training source.
- Every receipt remains research-only, NO_BET and ineligible for the frozen prospective evaluation cohort.

## Safety

No The Odds API request, no Supabase access/write/DDL, no target-outcome read, no production inference, no cron, no GitHub artifact upload, no API key in files, no candidate/feature/weight/lambda/gate change, and no production \`.pkl\` change. All CI tests use synthetic local bytes and fake capture functions.

HUMAN-MERGE only. This branch is stacked on PR #1252 and must not be merged independently.


## 2026-12-25 — enforce the 24-hour source freshness bound

The credit planner's frozen per-batch contract requires the newest historical source capture to be no more than 24 hours old at the requested quote time. The initial at-time client enforced only strict ordering (source before quote) and did not enforce this maximum age. That allowed a stale but chronologically earlier source bundle to reach the quote endpoint.

The source-bundle wrapper now rejects a verified bundle whose latest source capture is older than 24 hours at the requested quote time, before invoking the quote client. The low-level client repeats the same guard before its network request, and the offline response validator repeats it again. Exactly 24 hours is accepted; 24 hours plus one second is rejected. Regression tests cover the boundary, pre-network denial, and stale verified-bundle denial.

This is a fixed source-integrity/freshness contract, not a feature or outcome threshold. It does not change the frozen V2 candidate, 19 features, weights, medians, scaler, lambda settings, production artifacts, evaluation gates, cron, or Supabase. All CI tests use synthetic local bytes and fake capture functions; no provider request or credit is used.


## 2026-12-25 — outcome-blind fixture identity binding

The at-time source-bundle wrapper no longer accepts caller-supplied home/away abbreviations. It derives the target game ID, team IDs and kickoff from the re-verified private source receipt, then requires one exact fixture projection from `project_scheduled_fixture_response()`. The pure `bind_at_time_quote_fixture_identity()` helper compares game ID, ordered home/away team IDs and kickoff, and derives the abbreviations from the outcome-blind `list_games` projection.

The canonical identity payload and its SHA-256 are retained in the private quote manifest and validated projection. Offline bundle verification recomputes the identity payload digest and checks that the bound game, abbreviations and kickoff match the at-time quote. A mismatch fails before the provider request.

This bridge is not a schedule witness: the caller must still authenticate the exact raw `list_games` response bytes, their SHA and a server-time witness. The wrapper reports `schedule_witness_authenticated=false`; the quote remains evaluation-ineligible and cannot count toward the 30-primary-event gate. No API request, key use, credit spend, Supabase operation, outcome read, model inference, training, production artifact, frozen feature/weight/lambda or schedule was changed.
