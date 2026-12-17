# FootyStats API — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review time:** 2026-12-17 02:56 UTC  
**Decision:** `HOLD_NOT_APPLICABLE_TO_SERIE_A_FREE_TIER`  
**Scope:** public API documentation, FAQ, pricing and API terms only. No account, key, API call, dataset row, or match data was accessed.

## Technical and rights fit

FootyStats documents match/team statistics including goals, corners, cards, shots, shots on target, possession, xG and offsides. Its API FAQ says the API can be used in the user's own apps/sites, data may be stored in an own database, and data may be used with AI/ML and prediction systems. Raw data resale or redistribution is prohibited. The API service is the permitted automated access route; automated scraping of the website itself is not permitted.

This is a comparatively clear API-use position, but the entitlement is decisive:

- Free: one league only — **Premier League**, past seasons up to **2025/26**.
- Free request allowance: 180 requests/hour; API endpoints are limited.
- The public example key is documented for sample Premier League data.
- Serie A is not included in the free plan. Access to the broader league catalogue requires a paid package.

Paid packages are outside the current user authorization. No subscription, account, API key, test key, or API request was used.

## Point-in-time provenance

The documentation describes database refresh approximately every 20 minutes and says match statistics are usually available within 20 minutes after full time. It does not document per-record first-observed timestamps, field-level correction history, or immutable release hashes. A local receipt SHA could identify bytes lawfully received at a future observation time, but would not prove upstream first publication or correction history.

## Original V2 compatibility

The original candidate is Serie A-specific. The free plan's Premier League-only historical scope does not provide Serie A 2026/27 lagged features. No feature mapping or inference was attempted.

The unchanged original V2 invariants remain:

- candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`;
- 19 frozen features; 20×2 weights;
- `active_lambda=0`;
- `shadow_residual_lambda=1`;
- historical stability gate FAILED;
- no automatic promotion.

## Decision

**Do not use this as a source for the original Serie A V2 under the current free-only constraint.** Reconsider only if the provider explicitly grants a free Serie A 2026/27 entitlement and the per-record provenance gap is solved. Do not buy a paid package or call the API without new explicit authorization.

## Evidence boundary

Documentation-only review. No account/key/API call, data download, Supabase access/write/DDL, paid request, protected 2026/27 outcome read, model inference, training, production change or main update occurred.

## Official pages reviewed

- [FootyStats API plans and free tier](https://footystats.org/api)
- [API FAQ: data coverage, storage, AI/ML and model use](https://footystats.org/api/documentations/faq)
- [API Terms of Use & Legal](https://footystats.org/api/documentations/terms-of-use-and-legal)
- [API endpoint testing documentation](https://footystats.org/api/documentations/try-all-endpoints)

