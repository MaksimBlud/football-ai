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

## 2026-12-25 — SHA-bound list_games schedule witness

The at-time capture path now has a second, manual-only entrypoint:
capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(...).

Before the quote client can run, this entrypoint:

1. Re-verifies the private source bundle and its exact manifest SHA.
2. Re-fetches the owner-authored SOURCE_BUNDLE GitHub witness by comment ID and verifies its repository, issue, manifest SHA and target fixture.
3. Accepts only canonical list_games request bytes for Serie A, season 2026, league stage, scheduled status, and a bounded page/offset.
4. Strictly parses the exact REST {"data": ...} response bytes, rejects duplicate JSON keys/non-finite values, and passes the page through the existing outcome-blind scheduled-fixture projection.
5. Requires the source witness target game/team IDs and kickoff to match exactly one projected fixture.
6. Re-fetches and verifies an owner-authored schedule witness comment that binds request SHA, response SHA, caller-observed time explicitly marked as untrusted metadata, fixture identity and the exact source-witness ID/digest.
7. Uses only GitHub comment server time for the attested order: source witness < schedule witness < requested quote time < kickoff. The comment proves the exact raw schedule bytes were in hand no later than its server-created timestamp; it does not authenticate the caller's claimed response-received clock.
8. Re-projects the scheduled fixture at the GitHub server timestamp, then calls the existing at-time capture wrapper. Every returned provider at_time.captured_at must be strictly after the schedule witness and no later than the requested quote time.

The schedule witness comment contains only hashes, request filters and fixture identity. It does not contain raw response bytes, team statistics, odds, prices, API keys or target outcomes. The raw request/response bytes remain caller-owned/private.

The post-capture order check is deliberately fail-closed. If a provider captured_at does not postdate the schedule witness, the private quote bundle remains retained for audit but the wrapper raises and does not mark the receipt evaluation-eligible.

The generic three-witness verifier can subsequently prove:
SOURCE_BUNDLE server time < SCHEDULE_RESPONSE server time < every provider quote capture <= QUOTE_BUNDLE server time < kickoff.

This does not open the 30-primary-completed-event gate. The returned receipt remains quote_receipt_eligible_for_evaluation=false, and no target outcome is read.

No live StrikerAPI call, GitHub comment publication, Supabase write/DDL, cron change, frozen-candidate change, production .pkl change, or workflow schedule change is performed by CI.


### Timestamp qualification

The caller-supplied `schedule_response_received_at_utc` is retained only as diagnostic metadata and is explicitly marked `client_observation_is_server_attested=false`. It must not be cited as independent server time. The trusted proof is the owner-authored, unedited GitHub schedule-witness comment's `created_at`, which is checked to be after the source-witness comment and before every provider quote capture and kickoff. The schedule response is re-projected at that trusted GitHub time so a fixture that has already kicked off cannot pass merely because a caller supplied an earlier local timestamp. No claim is made that the HTTP response itself was first fetched after the source witness; the evidence chain proves source witness before the schedule witness and quote capture.


## 2026-12-25 — post-capture quote-bundle server-time witness

The schedule-witnessed manual capture now completes the third server-time anchor after the private at-time quote bundle is written:

1. Re-run verify_private_at_time_quote_bundle and recompute the exact quote manifest and validated-projection SHA-256 values.
2. Check that the quote manifest source-archive SHA is the exact deterministic archive derived from the previously witnessed private source bundle, and that fixture IDs/kickoff match the source and outcome-blind schedule witnesses.
3. Re-fetch the owner-authored source and schedule comments after capture and again after quote-comment publication; reject edits, wrong authors, wrong issues, changed payloads or mismatched comment IDs.
4. Publish a QUOTE_BUNDLE comment containing only the quote manifest SHA, source-archive SHA, source/schedule witness IDs and payload digests, and public fixture identity. No prices, source statistics, raw response bytes, API keys or target outcomes are posted.
5. Re-fetch the quote comment, verify it is unedited and owner-authored, then prove:
   source witness server time < schedule witness server time < every provider at_time.captured_at <= quote witness server time < kickoff.

The private quote bundle is re-verified before the comment is created. If the witness fails, the local bundle is retained for audit but the wrapper raises and the receipt remains evaluation-ineligible. quote_receipt_eligible_for_evaluation remains false even when all three timestamps and hashes pass. CI uses synthetic comments and fake quote bundles only; it creates no real comments, makes no StrikerAPI call, spends no credits and performs no Supabase operation.


## 2026-12-26 — one target-bound source bundle for V2 history and quote witness

The server-witness branch is extended with the original V2 history adapter and frozen feature-manifest bridge. The batch source validator records the same target game ID, ordered home/away team IDs and kickoff on every historical source receipt. The feature builder rechecks those target identity fields against the outcome-blind scheduled fixture before constructing the original 19-feature manifest. The at-time quote client reads the same verified private source bundle and independently requires those target identity fields before any quote request.

The offline integration regression passes one synthetic private bundle through both the frozen feature-manifest builder and the existing target-quote source verifier, then compares the derived target fixture identity. The history adapter still uses only prior goals/corners and identity; unverified yellow/red-card semantics remain excluded, leaving the four original frozen card features missing for the original frozen imputer. The 19-feature order, candidate SHA, medians, scaler, weights and lambda values are unchanged.

This closes the bundle-schema mismatch between the feature and quote branches. It does not resolve the provider at_time prices representation/source-priority contract, does not execute a real quote request or inference, and does not open the 30-primary-completed-event evaluation gate. All tests are offline and synthetic. No API calls/credits, GitHub comments, Supabase operations, target-outcome reads, production artifacts, schedules or main changes.


### 2026-12-31 — zero-extra-call opaque card-event diagnostic

The current `get_game` reference documents a `key_events` array with `type`, `team_id`, `minute` and `added_minute`, and its example contains a `yellow-card` event. The same 5-credit `get_game` call can request up to 10 match IDs; the docs do **not** enumerate or define `red-card` / `second-yellow-card` semantics or guarantee complete Serie A card-event coverage. See the [get_game response example and limits](https://strikerapi.com/docs/get-game).

The offline prequote validator now preserves only opaque card-like event type counts and minute metadata in a separate `provider_card_event_diagnostics` projection. It drops player names, text and outcome fields, and marks `semantics_equivalent_to_football_data=false` and `feature_input_used=false`. Missing `key_events` is reported as missing, not as zero cards. The model-facing `yellow_cards/red_cards` remain null, so the four frozen card-derived V2 inputs still go through the original imputer and remain blocked from compatibility claims.

This diagnostic is derived from the same raw `get_game` response and does not add a `get_events` call or spend credits. No credit saving is booked and no card mapping is approved until an authorized real same-match sample proves event coverage and the exact second-yellow/red counting convention. The new tests use synthetic fixtures only; no provider call, API key, account access, credit spend, Supabase operation or target-outcome read occurred.


## 2027-01-01 — fail-closed rights gate on every direct provider capture entrypoint

The three direct provider POST clients in this branch now call the SHA-pinned StrikerAPI rights gate before API-key validation, source-bundle access, or HTTP session use:

- `serie_a_v2_strikerapi_private_capture.py` — `POST /v1/get_game` source capture;
- `serie_a_v2_strikerapi_target_quote_capture.py` — legacy `POST /v1/get_line_movement`, which is not the selected quote endpoint and is rejected;
- `serie_a_v2_strikerapi_at_time_quote_capture.py` — `POST /v1/get_line_at_time` quote capture.

The branch carries the exact SHA-pinned candidate manifest blob `e501d4169d171a5054206998f2c7d3cbab36e43e`. Its current decision remains HOLD, with source capture, frozen inference and project model training all false and project-specific upstream rights clearance unproven. Therefore every provider POST remains denied. The manifest is not a permission grant; it is the explicit evidence the runtime gate reads and rejects.

Offline regression tests verify the manifest's Git blob SHA, prove source and quote gates reject the current HOLD, exercise all three clients with a counting fake session and assert zero HTTP POSTs, reject the legacy `get_line_movement` endpoint under a synthetic otherwise-allowed manifest, and inventory the direct POST entrypoints. Existing client tests patch only the gate function in their synthetic fixtures so their previous validator coverage remains offline.

No API key, account, provider call, estimate-only call, credit spend, quote capture, feature inference, Supabase operation, target-outcome read, production artifact change, schedule change or main update occurred. The gate remains fail-closed until rights, 19-feature completeness/card semantics and the point-in-time quote contract are independently cleared.
