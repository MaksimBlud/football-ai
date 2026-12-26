# MARKET_ANCHOR_1X2_V2 — StrikerAPI at-time 1X2 quote capture

## Purpose

This is a manual-only, offline-tested capture path for a prospective 1X2 market snapshot. It does not change the frozen model, create a forecast, read a target outcome, place a bet, or publish a product prediction.

The endpoint is StrikerAPI `POST /v1/get_line_at_time`, with `league=seriea`, `market=moneyline`, a known `game_id`, and an explicit timezone-aware `at` timestamp.

Official references:

- https://strikerapi.com/docs/get-line-at-time
- https://strikerapi.com/pricing

The current documentation lists 5 credits per call, inclusion on the free plan, a two-season free history window, and 500 free credits per month. At 5 credits per call, that is at most 100 at-time quote calls per monthly allowance if no credits are spent elsewhere. Monthly credits do not stack. No API call was made while developing or testing this code.

## Why the response must be filtered

The REST response contains both:

- `books[].at_time`: the last stored bookmaker capture at or before the requested `at` time;
- `books[].closing`: a later capture, which can occur after the requested time and may occur after kickoff;
- `line_change` and `implied_probability_change`: values derived from the later closing line.

Only `bookmaker` and `at_time` are admitted into the validated projection. The raw response is retained only inside the owner-only private bundle. Closing prices, line changes, implied-probability changes and same-capture flags are never copied into the projection.

The endpoint's `at_time.captured_at` is the actual bookmaker quote timestamp. The API request time is not a substitute for that timestamp. The returned home and away abbreviations are checked against the preregistered fixture identity; a swapped or mismatched fixture is rejected.

## Strict temporal contract

For every included bookmaker:

1. The source archive bytes are supplied from a separately authenticated parent source bundle.
2. The source archive SHA-256 is checked **before** the quote request is sent.
3. `source_archive_captured_at_utc < books[].at_time.captured_at`.
4. `books[].at_time.captured_at <= requested_time < target_kickoff`.
5. The quote request starts at or after requested time and the response is received before kickoff.
6. The response's game ID, market, requested time, scheduled kickoff, home abbreviation and away abbreviation must match the preregistered fixture in exact home/away order.
7. The API-reported `minutes_before_time` must agree with the difference between requested time and `at_time.captured_at`, to the documented one-decimal precision.

The source-before-quote test is against each bookmaker's actual `at_time.captured_at`, not merely the time at which the API request was sent. If even one returned book fails the strict contract, the whole response is rejected; no selective bookmaker filtering is performed.

## Private capture and SHA

`capture_strikerapi_at_time_market_quote` requires the caller to supply an explicit API key, HTTP session, exact source archive bytes, expected source SHA-256, source capture time, target kickoff, expected home/away abbreviations and private directory. It makes no call unless explicitly invoked.

The bundle is stored outside the repository and `GITHUB_WORKSPACE`, owner-only, write-once and read-only after verification. It contains exact request bytes, exact raw response bytes, the exact source archive bytes, the validated projection and a canonical manifest with SHA-256 digests. The API key is not persisted. No raw bundle is uploaded to GitHub Actions artifacts or Supabase.

The caller must authenticate the source archive's parent run/manifest before invoking this function. This module re-hashes the supplied bytes and checks the supplied capture time, but it does not replace parent-run authentication.

## Evaluation boundary

The validated projection is market evidence only:

- `target_outcomes_read=false`
- `evaluation_gate_open=false`
- `eligible_for_frozen_prospective_cohort=false`
- `product_publishable=false`
- `no_bet=true`

It does not run the 19-feature builder or change `active_lambda=0`, `shadow_residual_lambda=1`, any frozen weight, median or scaler. The preregistered 30-primary-completed-event evaluation gate remains closed.

## CI

The existing workflow `.github/workflows/serie-a-v2-strikerapi-private-capture-validation.yml` also runs this validator's offline tests and exact-head / frozen-artifact guards. It installs pinned Python test dependencies from PyPI, but makes no StrikerAPI/provider API call, uses no API key or secret, and has no schedule.

## 2026-12-26 — OpenAPI response-shape conflict for at_time.prices

- The current endpoint page documents books[].at_time.prices as a string (response-fields section and example): https://strikerapi.com/docs/get-line-at-time
- The provider's current OpenAPI 3.1 response schema for the same endpoint declares books[].at_time.prices as an object whose values are numeric: https://mcp.strikerapi.com/openapi.json (the /v1/get_line_at_time response schema).
- These are incompatible wire shapes. The current private validator deliberately accepts only a non-empty string and preserves it as prices_raw; it does not parse, convert or feed these values to the frozen market baseline. An object-shaped response is rejected. A new regression, test_openapi_numeric_object_prices_are_rejected_until_provider_contract_is_resolved, locks in that fail-closed behavior.
- Do not infer decimal/American encoding from example values, do not add a permissive dual-shape parser, and do not enable live capture until the provider confirms the canonical response shape and the numeric price convention. The source-priority bridge (Bet365 → Pinnacle → compatible Avg) remains a separate unresolved requirement.
- This is a documentation/schema contract blocker, not evidence that the endpoint is unavailable. No provider request, API key use, credit spend, Supabase operation, target-outcome read, model inference, weight/feature change, or production artifact change occurred.
