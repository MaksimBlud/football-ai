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
