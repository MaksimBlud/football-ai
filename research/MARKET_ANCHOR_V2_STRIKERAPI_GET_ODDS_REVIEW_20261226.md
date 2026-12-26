# MARKET_ANCHOR_1X2_V2 — StrikerAPI get_odds pre-match parser (2026-12-26)

## Purpose and status

This is an isolated, offline parser for the StrikerAPI REST get_odds response. It is not a live collector and is not wired into model inference.

The parser accepts only a scheduled fixture and a source-bundle attestation produced by the existing V2 source/schedule/quote witness verifier. It selects a valid closing 1X2 triple in the original source order where a supported source exists:

1. Bet365
2. Pinnacle
3. Avg — deliberately unsupported by this adapter

It never synthesizes Avg from other bookmakers, never uses an average of books, and never promotes this provider's quotes to the original market anchor.

Every returned object has:

- market_anchor_available = false
- source_compatibility_status = UNVERIFIED
- target_outcomes_read = false
- shadow_inference_executed = false
- no_bet = true

No probabilities, forecasts, Brier scores, LogLoss values, or production changes are produced.

## Why test get_odds separately from get_line_at_time

The current get_line_at_time documentation and OpenAPI disagree about the type of the prices field. The existing V2 at-time adapter therefore keeps that raw field private and refuses to treat it as an anchor.

The get_odds endpoint exposes bookmaker-specific numeric American prices and a provider capture timestamp in its OpenAPI contract. The endpoint documentation says captured_at may be null when a line is loaded after the scheduled start; this parser rejects null timestamps and requires a strict pre-kickoff timestamp.

The parser additionally requires minutes_before_scheduled_start > 0 and checks that it agrees with the timestamp-derived interval within 0.25 minutes. If either timestamp field is absent or inconsistent, the row is rejected. It rejects duplicate JSON keys, non-canonical manifests, mismatched request/response/source SHA values, endpoint substitution, and any quote witness that does not bind the exact manifest bytes.

Official documentation:
- [get_odds endpoint](https://strikerapi.com/docs)
- [OpenAPI schema](https://mcp.strikerapi.com/openapi.json)
- [Pricing and free plan](https://strikerapi.com/pricing)
- [Usage rights](https://strikerapi.com/docs/usage-rights)
- [Serie A data coverage](https://strikerapi.com/serie-a)

## Source-before-quote and SHA contract

The parser requires the existing authenticated source_bundle_attestation from the V2 witness flow. It fails closed unless all of the following are true:

- source witness authenticated;
- schedule witness authenticated;
- quote witness authenticated;
- source witness server time precedes schedule witness server time;
- schedule witness server time precedes every quote capture;
- each selected bookmaker captured_at is after the schedule witness and no later than the quote witness;
- quote witness is before the scheduled kickoff;
- the selected captured_at is strictly before kickoff;
- source archive SHA, witness payload SHAs and quote bundle manifest SHA are valid lowercase SHA-256 digests;
- evaluation eligibility remains false and target outcomes remain unread.

The parser does not fetch or authenticate GitHub comments and does not call StrikerAPI. It accepts raw request, response, source-archive and manifest bytes, hashes all four itself, checks the exact `POST /v1/get_odds` endpoint and canonical manifest, and requires the full quote-witness payload whose SHA binds that manifest and source archive. A generic `get_line_at_time` bundle or attestation cannot be reused. The caller must still supply the authenticated source/schedule/quote attestation returned by the existing GitHub witness verifier; the parser independently checks its payload digest and manifest/source bindings.

The public witness projection contains only source IDs, timestamps, SHA values, selected provider and gate metadata. It does not contain raw bookmaker prices, decimal odds, close_prob or outcome fields. Raw request/response bytes, source archive and manifest must remain in private storage; do not upload them to public GitHub Actions artifacts or write them to Supabase. The `get_odds` endpoint also returns outcomes for finished fixtures, so this parser accepts only `status=scheduled` and never accesses score/result/outcome fields.

## Original market source compatibility

The original historical code uses Bet365, then Pinnacle, then Avg. This parser preserves the first two source priorities and deliberately refuses the Avg fallback because an individual-book response is not equivalent to the original AvgH/AvgD/AvgA fields.

Only home_ml_close, draw_ml_close and away_ml_close are selected. Opening prices and provider-supplied close_prob are ignored. American prices are converted to decimal odds only in the private result for audit. The parser does not de-vig or calculate probabilities. No private-bundle writer, live collector or inference integration is added here; without an endpoint-specific bundle and quote witness, the parser fails closed.

Even when Bet365 or Pinnacle is present, the result remains UNVERIFIED. A paired historical source-equivalence audit against the original training market is still required before any quote can be used as the active market baseline. Until then, active_lambda=0 remains the original market implementation and shadow_lambda=1 remains research-only.

## Free-plan feasibility and limitations

The provider's current usage-rights page says that storing data and using it for research/backtesting/model training is permitted on every plan, including free, while raw odds must not be redistributed. The account must remain active while the data are used. This is materially different from the current Football-Data.co.uk automated AI-training restriction.

The published free plan provides 500 credits per month and access to the latest two seasons. The game-specific get_odds endpoint is listed at 5 credits per call; get_game is 5 credits per match and get_events is 10 credits per match. A game-specific get_odds capture therefore has a ceiling of 100 calls per free monthly allowance before any source-statistics calls. No paid top-up is assumed.

The current Serie A coverage page lists 160 matches for 2026/27 and 380 for 2025/26. Those two seasons are potentially sufficient for a rolling 30-match input window, but no live coverage or field-completeness test was run here.

The original 19-feature history adapter still has four card-derived inputs that remain on the frozen imputer. The get_game prose schema enumerates yellow_cards but does not formally enumerate red_cards; although examples and the card-events endpoint show card data, the exact red-card/second-yellow event semantics are not documented well enough to replace the imputer. This PR does not change those features.

## Tests

The offline tests use synthetic scheduled fixtures only. They cover:

- Bet365-before-Pinnacle source priority;
- no Avg or arbitrary-book fallback;
- strict source/schedule/quote/kickoff chronology;
- captured_at and minutes-before-start consistency;
- exact fixture identity;
- duplicate provider rejection;
- missing, non-finite, zero or incomplete prices;
- American-to-decimal conversion;
- redaction of raw prices from the public witness;
- refusal to read result, score or outcome fields;
- raw response/source archive SHA binding to the canonical get_odds manifest;
- quote-witness payload binding to the exact manifest SHA;
- endpoint substitution, duplicate JSON key and request-identity rejection;
- closed evaluation gate and no inference.

No StrikerAPI request, API key, credit, Supabase write/DDL, The Odds API request, production .pkl change, cron change, main merge or target-outcome read occurred while preparing this parser.


## Upstream provenance limitation — rechecked 2026-12-26

The provider's current [usage-rights page](https://strikerapi.com/docs/usage-rights) says it combines public sources and archives but does not publish a source list per dataset; it also describes the data as best-effort, potentially wrong, late, incomplete, duplicated or changed after the fact, with no revision history. Therefore the private SHA/witness chain proves which bytes were captured and when the bundle was attested; it does **not** prove the upstream source identity, completeness or correctness. Keep `source_compatibility_status=UNVERIFIED`, do not equate this provider's Bet365/Pinnacle rows with the original training source, and do not claim model superiority from this parser.

The same page permits storage, research, backtesting, model training and individual odds display in the user's own app/dashboard on every plan, including free, while prohibiting redistribution of raw odds as a bulk feed/export. The project keeps raw captures private regardless. An account must remain active while a product is served from the stored data.
