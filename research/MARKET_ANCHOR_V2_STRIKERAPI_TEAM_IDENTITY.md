# Original MARKET_ANCHOR_1X2_V2 — StrikerAPI team-identity manifest

## Purpose

This is an offline, fail-closed validator for the identity-only StrikerAPI
`list_teams` response. It produces the `team_names_by_id` mapping needed by
the separate StrikerAPI history-row adapter without accepting a caller-created
unverified dictionary.

It does not call the provider, read Supabase, write files, read match results,
load model weights, calculate features, infer, or produce forecasts.

## Provider contract

The official [`list_teams` documentation](https://strikerapi.com/docs/list-teams)
describes a static-reference response with `season`, `teams[]`,
`team_id`, `abbrev`, `name`, and `count`. It documents 1 credit per call,
included in the free plan, and a 20-team response example. The request must
explicitly contain `league=seriea` and the season-start year. The endpoint
does not require or return match outcomes, scores, odds or match statistics.

Two season identity catalogs (2025 and 2026) cost 2 credits total. This is an
additional identity-only allowance; it does not authorize any historical
`get_game` or target quote request.

## Validation

- Hash the exact request and response bytes before parsing.
- Require POST `/v1/list_teams`, an exact request body containing only
  `league` and `season`, and explicit `league=seriea`.
- Require the response season to match the request and exactly 20 unique
  team IDs, abbreviations and canonical team names.
- Reject duplicate JSON keys, non-finite JSON constants, malformed clocks,
  mismatched hashes, unexpected outcome/odds fields and unknown season scope.
- Canonicalize names using the existing Serie A runtime aliases and the exact
  V2 `Atalanta BC -> Atalanta` alias. A regression test compares this local
  alias literal with the existing as-of feature manifest.
- Emit only team IDs, provider names, canonical names, timestamps and SHA
  receipts. No raw provider response is emitted or stored by this module.
- Verify the manifest digest and require every source-row team ID to exist.
- Merge 2025/2026 identity maps only when a repeated provider team ID keeps the
  same canonical club identity.

The caller must bind method, path and timestamps to the actual HTTP exchange
and retain raw request/response bytes in a private location. The validator
checks declared metadata and exact bytes; it does not independently authenticate
a provider clock or network session.

## Integration boundary

The resulting `team_names_by_id` map is intended for the pure
`build_strikerapi_history_frame` adapter in PR #1249. The identity manifest
SHA must be retained beside the private source-bundle manifest. The adapter
integration is a separate step; this PR does not change the adapter, the
frozen 19-feature contract, original medians, weights, scaler, candidate SHA,
`active_lambda=0`, or `shadow_lambda=1`.

Synthetic tests only. No StrikerAPI key, API request, credit spend, Supabase
operation, public artifact, schedule, cron, The Odds API call, production
artifact change, protected target outcome read, betting or promotion.
