# SportsAPI.app free-tier rights and feature-surface audit — 2026-12-08

## Decision

**HOLD — no integration, account, key, request, capture, feature calculation, or inference is authorized by this audit.**

This audit concerns **SportsAPI at `sportsapi.app` / `api.sportsapi.app`**, operated by 456MEDYA LTD. It is a different provider and legal entity from **SportAPI.ai** (`sportapi.ai`), which was already audited separately in PR #995. Do not merge their terms, endpoints, quotas, or rights.

## Official documentation reviewed

- Terms of Service, last updated **2026-12-08**: https://sportsapi.app/terms
- Pricing: https://sportsapi.app/pricing
- Rate limits and plan history: https://sportsapi.app/docs/limits
- Match statistics: https://sportsapi.app/docs/fixtures/statistics
- Match events: https://sportsapi.app/docs/fixtures/events
- Data freshness: https://sportsapi.app/docs/freshness
- Error codes: https://sportsapi.app/docs/errors
- Data reference: https://sportsapi.app/docs/reference

No account or API key was created. No API endpoint, playground, MCP server, or live demo was called.

## What appears technically useful

The official reference documents a football match-statistics vocabulary that includes:

- `cornerKicks`;
- `yellowCards`;
- `redCards`.

The team-statistics reference also lists `cornerKicksAgainst`, `yellowCardsAgainst`, and `redCardsAgainst`. The events schema includes a card event with `detail: secondYellow`.

This overlaps with the original V2 corner/card feature families. The frozen candidate has 19 features, including six corner-derived features, two yellow-card features and two red-card features. This is only schema-level overlap: it is **not** proof that every Serie A 2026/27 fixture returns every required statistic or that the provider's definitions exactly match the frozen Football-Data-derived feature contract.

The match-statistics endpoint is documented as available on all plans, but its coverage is graded like lineups; the documentation says lower-tier fixtures may contain only cards. No per-fixture Serie A 2026/27 completeness report was established.

## Blocking rights and retention conditions

The provider's Terms state:

1. The Free plan is for evaluation, testing and development only, and is **not for commercial use**.
2. Serving data on a live or public website/app/service, or to customers/users, is defined as commercial use even if the service is free.
3. Section 4 permits use and storage in one project while an active subscription exists, but describes that subscription as a paid plan or free trial. It does not clearly grant the same private raw-storage right to a Free-plan account.
4. The right to use and store data ends with the subscription. No post-termination retention right is established.
5. The provider says sports data comes from third-party sources and may be late, incomplete, wrong, or corrected afterwards. The reviewed public terms do not identify the upstream providers or establish field-level upstream licences.

Accordingly, Free-plan private raw retention and internal ML training/inference rights are **not assumed**. Written clarification would be required before any capture or use. The Free plan is not suitable for a public/commercial Football AI product.

## Coverage and historical-window blocker

The published Free plan is 500 requests/day, 10 requests/minute and **seven days of history**.

**Important: this is a three-day trial, not a permanent free tier.** The official pricing page labels Free as a 3-day trial, and the error reference says that after it ends every API key receives HTTP `402 free_trial_ended` on every route until a paid plan is purchased. Therefore the 500/day allowance is only available during the trial; there is no continuing free request quota. This is an independent blocker for durable zero-cost capture, in addition to the non-commercial, retention, history and upstream-provenance restrictions. Sources: https://sportsapi.app/pricing and https://sportsapi.app/docs/errors. This cannot backfill the existing 2026/27 season's already completed matches or reconstruct the original last-5/last-10 rolling windows now. Accumulating future match archives from scratch would take multiple rounds and still would not resolve the Free-plan rights/retention restrictions or per-fixture completeness.

The provider's betting-odds endpoints are Business-tier; this audit does not request or use odds. The original V2 market anchor remains the existing de-vigged market with `active_lambda=0`; `shadow_residual_lambda=1` remains research-only.

## Source-before-quote and SHA

The documentation describes statistics/events as refreshed while matches are live and settled after full time, but the reviewed material does not document a per-field first-observed timestamp or correction history. The provider warns that data can be corrected afterwards.

A future private archive could establish project-side chronology with a trusted UTC receipt time and SHA-256 of exact response bytes, requiring:

`source_receipt_utc < quote_snapshot_utc < kickoff_utc`

That would prove when the project possessed the exact bytes, not when the upstream source first observed or corrected a field. No archive is available or authorized under this audit.

## Frozen-model invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Original 19 features and 20×2 weights remain unchanged.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains FAILED.
- The preregistered 30-primary-completed-forecast outcome gate remains closed.
- No feature substitution, alternate imputation, threshold tuning, refit, production `.pkl` change, promotion, or betting is permitted.

## Reconsideration requirements

Reconsider only after all of the following are established in writing and independently verified:

1. Free-plan permission for private raw-response retention and the intended internal ML/inference use, including how long those rights survive.
2. A usable upstream source/rights chain for the football fields.
3. Per-fixture Serie A coverage sufficient for all 19 original features, with exact field definitions and missingness behavior.
4. A private archive with immutable raw bytes, UTC receipt times, SHA-256, canonical fixture identity and a source-before-quote check.
5. Enough captured history to compute the original 5/10-match and venue-5 features without changing the contract.

Until then: **HOLD / no integration**.

## Safety record

Documentation and offline tests only. Zero API calls, zero source downloads, zero paid requests, zero Supabase access/writes/DDL, zero feature calculations, zero inference, zero protected outcome reads, zero training/refit, zero production artifact changes, zero schedule changes, and no main-branch mutation or merge.
