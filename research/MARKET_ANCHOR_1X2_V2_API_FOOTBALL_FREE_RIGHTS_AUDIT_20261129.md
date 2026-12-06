# Original MARKET_ANCHOR_1X2_V2 — API-Football free-tier source audit

**Review date:** 2026-12-05  
**Decision:** `HOLD_INCOMPLETE_SEASON_COVERAGE_AND_UPSTREAM_RIGHTS`  
**Scope:** official public documentation only. No account, key, API call, data download, Supabase access, feature calculation, inference, training, or outcome read.

## What looks promising

The official pricing page advertises a $0 Free plan with 100 requests/day and lists the Statistics endpoint among included endpoint categories. It also says Free plans are limited in the seasons available. The provider's rate-limit guide, published 2026-06-12, states 10 requests/minute for the Free plan.

The official fixture-statistics documentation lists shots on goal, shots off goal, total shots, corner kicks, yellow cards, and red cards. These overlap important source fields for the frozen V2 feature builder. The API also documents season-specific coverage metadata and warns that availability can vary by competition and season; a positive coverage flag does not guarantee every fixture has every statistic.

The public coverage page now shows **Last-Update 2026-12-05** and lists Italy / Serie A. This is only competition-level listing evidence: it does not authenticate exact 2026/27 per-match field completeness or the historical season entitlement required to reproduce the frozen training window.

The pricing page also lists pre-match odds among Free endpoint categories. **This audit does not authorize or use that endpoint.** API-Football is considered only as a possible lagged match-statistics source; the existing multi-book market anchor remains unchanged.

## Why integration is held

### 1. Exact frozen feature coverage is not proven

The original candidate has 19 ordered inputs, including six corner-derived features. Although the API documentation names corner kicks and card fields, no authenticated per-season Serie A response or field-completeness evidence was obtained. The Free plan's historical-season restriction is not specified sufficiently to establish access to the original 2016/17–2025/26 training window.

No substitute features, altered feature order, or changed imputation are allowed.

### 2. Betting-related data rights require clarification

The Terms were rechecked on 2026-12-05; the page still states **Last updated: 2025-05-21**. They say the data is obtained from partners, prohibit resale, do not grant the user an underlying-data licence for use/publication in products, and place responsibility for necessary third-party authorizations on the user.

More specifically, the Terms state that use of data for **betting platforms** may require additional licences from relevant rights holders. This project is a betting-related 1X2 market-comparison research project. This is not treated as a categorical provider ban, but it is a direct unresolved licensing condition. No written permission from API-Football or relevant rights holders is available.

The reviewed Terms do not expressly grant internal ML training, internal inference, or private raw-response archive-retention rights. No rights inference is made from the existence of a free API key.

### 3. Source-before-quote provenance is not documented

The reviewed public documentation does not establish:
- upstream first-observed timestamp for each fixture/statistic;
- per-field correction/update timestamps;
- immutable historical response versions.

Therefore the required source-before-quote order cannot be independently established from published metadata alone. A local retrieval timestamp and SHA would prove what bytes were downloaded and when, but would not prove when the provider first observed or later corrected an underlying statistic.

### 4. Free-tier coverage is not authenticated for the frozen window

The pricing page says Free access is limited by seasons but does not specify the exact historical seasons available. The public coverage page lists Serie A but does not prove that the free plan exposes all 19 feature semantics for every required 2026/27 fixture or the original 2016/17–2025/26 training window.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
- 19 original features; 20×2 original weight matrix.
- `active_lambda=0`: exact de-vigged market fallback.
- `shadow_residual_lambda=1`: research-only.
- Historical stability gate remains FAILED.
- No target-outcome reads until 30 eligible prospective primary Serie A forecasts have completed.
- No refit, threshold tuning, promotion, betting, or production artifact change.

## Required evidence before reconsideration

1. Written permission that explicitly covers the intended betting-related research use, internal ML training/inference, and private raw-data retention.
2. Confirmation from relevant rights holders or a clear provider representation that the required competition data may be used for this purpose.
3. Free-plan confirmation for the needed Serie A seasons and an exact per-season coverage matrix for all 19 original inputs.
4. Per-fixture evidence of field completeness and correction history.
5. A provider-supported first-observed or version timestamp that can be compared with the saved quote time.
6. Only after the above, a separately authorized minimal free-plan statistics-only feasibility test; no paid plan and no API-Football odds endpoint.

## Official sources reviewed

- Pricing: https://www.api-football.com/pricing/ — Free $0 / 100 requests per day; seasons limited; Statistics and Pre-Match Odds endpoint categories listed.
- Documentation: https://www.api-football.com/documentation-v3 — fixture statistics field list and season/competition coverage caveats.
- Coverage: https://www.api-football.com/coverage — Last-Update 2026-12-05; Italy / Serie A listed.
- Terms: https://www.api-football.com/terms — last updated 2025-05-21; third-party rights and possible additional betting-platform licences.
- Free-plan rate limits: https://www.api-football.com/news/post/how-ratelimit-works — published 2026-06-12; 10 requests per minute.

This is a provider-rights feasibility audit, not a model-quality result and not authorization to integrate the source.