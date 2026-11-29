# Original MARKET_ANCHOR_1X2_V2 — API-Football free-tier source audit

**Review date:** 2026-11-29  
**Decision:** `HOLD_INCOMPLETE_SEASON_COVERAGE_AND_UPSTREAM_RIGHTS`  
**Scope:** official public documentation only. No account, key, API call, data download, Supabase access, feature calculation, inference, training, or outcome read.

## What looks promising

The official pricing page advertises a $0 Free plan with 100 requests/day and lists the Statistics endpoint among included endpoint categories. It also says Free plans are limited in the seasons available. The provider's rate-limit guide states 10 requests/minute for the Free plan.

The official fixture-statistics documentation lists shots on goal, corners, yellow cards, and red cards. These overlap important source fields for the frozen V2 feature builder. The API also documents season-specific coverage metadata and warns that availability can vary by competition and season; a positive coverage flag does not guarantee every fixture has every statistic.

The public coverage page, last updated 2026-11-28, lists Italy / Serie A. It does not authenticate, in the reviewed page output, exact 2026/27 per-match field completeness or the historical season entitlement required to reproduce the frozen training window.

## Why integration is held

### 1. Exact frozen feature coverage is not proven

The original candidate has 19 ordered inputs, including six corner-derived features. Although the API documentation names corner kicks and card fields, no authenticated per-season Serie A response or field-completeness evidence was obtained. The Free plan's historical-season restriction is not specified sufficiently to establish access to the original 2016/17–2025/26 training window.

No substitute features, altered feature order, or changed imputation are allowed.

### 2. Upstream rights are not cleared

The Terms say the data is obtained from partners, prohibit resale of the data, do not grant the user a licence to publish/use underlying data in products, and place responsibility for obtaining required third-party authorizations on the user. They also warn that some sports data may be subject to third-party intellectual-property or commercial restrictions.

The reviewed Terms do not expressly grant internal ML training, internal inference, or private raw-response archive-retention rights. No rights inference is made from the existence of a free API key.

### 3. Source-before-quote provenance is not documented

The reviewed public documentation does not establish:
- upstream first-observed timestamp for each fixture/statistic;
- per-field correction/update timestamps;
- immutable historical response versions.

Therefore the required source-before-quote order cannot be independently established from published metadata alone. A local retrieval timestamp and SHA would prove what bytes were downloaded and when, but would not prove when the provider first observed or later corrected an underlying statistic.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
- 19 original features; 20×2 original weight matrix.
- `active_lambda=0`: exact de-vigged market fallback.
- `shadow_residual_lambda=1`: research-only.
- Historical stability gate remains FAILED.
- No target-outcome reads until 30 eligible prospective primary Serie A forecasts have completed.
- No refit, threshold tuning, promotion, betting, or production artifact change.

## Required evidence before reconsideration

1. Written permission that explicitly covers internal ML training/inference and private raw-data retention for the intended use.
2. Free-plan confirmation for the needed Serie A seasons and an exact per-season coverage matrix for all 19 original inputs.
3. Per-fixture evidence of field completeness and correction history.
4. A provider-supported first-observed or version timestamp that can be compared with the saved quote time.
5. Only after the above, a separately authorized minimal free-plan feasibility test; no paid plan or odds endpoint.

## Official sources reviewed

- Pricing: https://www.api-football.com/pricing/
- Documentation: https://www.api-football.com/documentation-v3
- Coverage (last update shown 2026-11-28): https://www.api-football.com/coverage
- Terms (last update shown 2025-05-21): https://www.api-football.com/terms
- Free-plan rate limits (2026-06-12): https://www.api-football.com/news/post/how-ratelimit-works

This is a provider-rights feasibility audit, not a model-quality result and not authorization to integrate the source.