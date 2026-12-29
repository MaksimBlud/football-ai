# MARKET_ANCHOR_1X2_V2 — StrikerAPI runtime rights gate

**Review date:** 2026-12-29  
**Scope:** offline code and regression tests only. No provider request, API key, credit use, target-outcome read, Supabase write/DDL, model inference, or production artifact change.

## Why this change exists

The current StrikerAPI candidate rights manifest is in open Draft PR #1149, not in the base branch used by the manual capture clients. Its exact Git blob SHA is:

`e501d4169d171a5054206998f2c7d3cbab36e43e`

The manifest currently records:

- `decision=HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED`;
- `source_capture_allowed=false`;
- `frozen_inference_allowed=false`;
- `project_model_training_allowed=false`;
- `license.project_specific_upstream_rights_clearance=false`;
- `source_time.get_line_at_time_prices_contract_consistent=false`;
- `source_time.get_line_at_time_live_response_verified=false`;
- incomplete per-fixture and card-semantics evidence.

Provider terms alone do not prove upstream rights for the underlying datasets. The source manifest also does not authorize an API request merely because a caller supplies an API key.

## Runtime enforcement

The new `serie_a_v2_strikerapi_rights_gate.py`:

1. Reads only the exact tracked candidate path; a missing file denies the call.
2. Rejects symlinks, non-regular files, oversized files, malformed UTF-8/JSON, duplicate keys and non-finite JSON values.
3. Verifies the Git blob SHA-1 against the reviewed candidate SHA before interpreting the manifest.
4. Requires an explicit `ALLOW_SOURCE_ONLY` or `ALLOW` decision, `source_capture_allowed=true`, project-specific upstream rights clearance, the provider research/storage terms, strict source-before-quote receipt/SHA requirements, and no paid plan/top-up authorization.
5. Restricts source capture to the manifest's exact `POST /v1/get_game` and `POST /v1/list_games` endpoint declarations.
6. Restricts quote capture to `POST /v1/get_line_at_time` only, and only after full frozen-inference/training permission, 19-feature completeness/card semantics, and a consistent/live-verified point-in-time quote contract.
7. Rejects the older `POST /v1/get_line_movement` client because it is not the selected, documented quote endpoint in the current candidate.

The gate is invoked at the start of each direct StrikerAPI capture entry point:

- `serie_a_v2_strikerapi_private_capture.py` — `get_game`;
- `serie_a_v2_strikerapi_list_games_capture.py` — `list_games`;
- `serie_a_v2_strikerapi_at_time_quote_capture.py` — `get_line_at_time`;
- `serie_a_v2_strikerapi_target_quote_capture.py` — legacy `get_line_movement`, intentionally denied.

The GitHub witness publisher is not gated by this provider-rights check because its POST is to GitHub, not StrikerAPI. It remains separate from provider data capture.

## Current effective decision

The manifest is absent from the #1302 base branch, so all four StrikerAPI clients deny before any provider `session.post()`. If the exact manifest later appears, its pinned SHA must match and its current HOLD/false flags still deny. A future rights-evidence update changes the blob SHA and therefore requires a separately reviewed code update to the pin.

This is not a provider approval, source capture, free-credit balance proof, or permission to infer. It deliberately does not enable any request.

## Regression coverage

The new offline tests cover:

- Git blob SHA calculation and exact pin mismatch;
- duplicate-key and non-finite JSON rejection;
- source-only permission versus quote permission;
- upstream-rights and paid-plan/top-up denial;
- exact endpoint allowlisting;
- point-in-time quote contract and 19-feature completeness requirements;
- current HOLD/missing-manifest denial;
- all four direct provider clients failing before any HTTP POST.

Existing success-path client tests use an explicit synthetic test-only authorization patch. The new gate tests do not patch the production gate and prove that the real default path is denied. No API credentials or network calls are used.

## Immutable model boundary

No edits are made to the original `MARKET_ANCHOR_1X2_V2` JSON candidate, 19-feature order, imputer, scaler, weights, `active_lambda=0`, `shadow_lambda=1`, or any production `.pkl`. This branch is stacked on PR #1302 and is not a merge to main. HUMAN-MERGE remains required.

## Current public documentation refresh — 2026-12-29

The public StrikerAPI documentation was searched again during this run:

- The usage-rights page says research, backtesting, storage while the account is open, and training one's own models are permitted on every plan. It separately prohibits passing the data on as a standalone dataset/feed/file/API and prohibits raw/bulk odds redistribution. It also says StrikerAPI does not publish an upstream source list per dataset and does not grant league rights or marks. See https://strikerapi.com/docs/usage-rights.
- The current `get_line_at_time` page lists 5 credits per call and shows `books[].at_time.prices` as a string. It also returns closing and derived fields; the existing V2 projection must continue discarding those fields. See https://strikerapi.com/docs/get-line-at-time.
- The current `get_line_movement` page lists 10 credits per call and its response example contains completed-game status, score and result fields in addition to movement data. See https://strikerapi.com/docs/get-line-movement.

The current OpenAPI 3.1 document was retrieved from the official documentation link. This confirms a real schema/example mismatch: the docs page's response example and field table show `books[].at_time.prices` as a string, while the OpenAPI response schema declares it as an object of numeric/null values; the OpenAPI example itself serializes it as a string. No live wire response was obtained. The #1149 candidate therefore correctly remains unchanged: `get_line_at_time_prices_contract_consistent=false` and `get_line_at_time_live_response_verified=false`. The runtime gate continues to deny quote capture.

The legacy `get_line_movement` endpoint is denied regardless: current docs/OpenAPI charge 10 credits and the response includes the match's status, score and result, so it is not an outcome-blind target-quote source. `get_line_at_time` is 5 credits and its at-time object includes `captured_at` and `minutes_before_time`; the response also contains a closing section, which the V2 projection must ignore. The data-timing page says old imported final lines can have `captured_at=null` and must not be treated as point-in-time prices; a strict cut requires positive `minutes_before_scheduled_start`. It also says source corrections overwrite the current record and no prior revision is retained for most data, reinforcing the need to preserve exact response bytes, local receipt time and SHA before any quote. See https://strikerapi.com/docs/timing-and-rights and the linked current OpenAPI document.

No StrikerAPI request, estimate-only call, API-key operation or credit spend was performed. These public docs are evidence for the audit only; they do not override the candidate's explicit HOLD decision or its missing project-specific upstream-rights clearance.

The current docs advertise 500 free credits per month and no card, but the reviewed candidate's detailed free-plan evidence says the top-up is a conditional total-balance target after the signup anniversary (verified email, no active/past-due paid subscription, and only if the total balance is below 500); it is not a guaranteed fresh 500-credit grant on each UTC month boundary. No account balance or plan was inspected. The runtime rights gate is not a live balance meter, so this PR must not be interpreted as permission to spend credits.

A rights nuance: the current provider terms explicitly permit storing, deriving, researching, backtesting, training one's own models, and showing individual odds in one's own app on every plan. They prohibit re-serving the data as a standalone dataset/feed/file/API and prohibit raw/bulk odds redistribution; they do not grant league marks/rights and do not publish a source list per dataset. Therefore the current project HOLD is **not** a claim that StrikerAPI categorically forbids private model training. It is the candidate's unresolved source-lineage/upstream-clearance, per-fixture completeness, card-semantics and point-in-time contract state. This PR preserves that explicit project HOLD rather than weakening it.


## Follow-up regression — closed provider-client inventory

The exact-head rights-gate suite now also scans every root-level
`serie_a_v2_strikerapi_*.py` module for the StrikerAPI provider URL and parses
each direct `.post()` call with Python AST. It requires the complete provider
client set to remain exactly the four reviewed capture modules and requires the
correct source/quote rights-gate call to occur earlier in the same function
before every provider POST. GitHub schedule-witness POSTs are not classified as
StrikerAPI because they target GitHub, not the provider host.

This is an offline static regression only: no network call, manifest change,
candidate/weight change, schedule change, or live inference. The test is included
in the existing exact-head workflow. Re-run exact-head push and PR CI before
manual review.
