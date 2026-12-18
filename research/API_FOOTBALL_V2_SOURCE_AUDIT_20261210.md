# API-Football (API-SPORTS) — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Initial review:** 2026-12-10 06:53 UTC  
**Superseding review:** 2026-12-18 08:48 UTC  
**Decision:** HOLD_FREE_PLAN_EXCLUDES_CURRENT_AND_PREVIOUS_SERIE_A_SEASONS_AND_RIGHTS_UNRESOLVED  
**Scope:** official pricing, coverage, documentation and terms only. No account/key was created; no API request or dataset download was performed.

## Potential technical fit

The official API-Football pricing page lists the Free plan at **100 requests/day** and includes the fixtures, statistics, events and related endpoints. The official API-SPORTS rate-limit article documents **10 requests/minute** for Free.

The current coverage page, last updated **2026-12-09**, lists Italy / Serie A. The pricing page says Free plans are season-limited. The official guide published **2026-10-26** now resolves the relevant window: Free covers seasons from `Year-4` through `Year-2`, which in 2026 means season start-years **2022, 2023 and 2024**. Thus neither Serie A 2025/26 nor 2026/27 is within the documented Free window. The fact that Statistics appears in the Free endpoint list does not override the season restriction. No dashboard login or API request was made.

The official v3 documentation describes:
- fixture records with stable fixture IDs, kickoff, status and goals;
- per-fixture statistics including corner kicks, yellow cards and red cards;
- fixture-detail responses with embedded events, lineups, statistics and players;
- a multi-fixture fixtures?ids=... query supporting up to 20 fixture IDs;
- a leagues coverage object that can report whether fixture statistics are available, while explicitly warning that a TRUE coverage flag does not guarantee 100% data availability.

The original frozen V2 candidate uses exactly 19 features:
- points differential over last 5, last 10 and venue last 5;
- goals for/against over last 5, last 10 and venue last 5;
- corners for/against over last 5, last 10 and venue last 5;
- yellow/red cards over last 5 and last 10.

Goals and points can be derived from completed fixture scores; corners and cards are documented fixture-stat fields. This is a plausible schema match, **not** proof of complete 2026/27 Serie A coverage or exact parity with the original feature builder. The API has not been queried and no match rows have been inspected.

### Request-budget feasibility (estimate only)

If the fixture-list endpoint returns the season's fixture IDs and the documented 20-ID detail batching returns the same embedded statistics as a single-fixture detail response, then a 100-fixture history would require approximately five detail batches plus fixture discovery. This is comfortably below 100 requests/day in principle.

This is only a request-count estimate. It is not a measured response, entitlement check, field-completeness result, or authorization to call the API. Respect the 10 requests/minute limit and do not spend any quota without separate owner permission.

## Rights and storage gate

The current official terms:
- prohibit resale of provider data;
- say the provider supplies data for projects such as applications and websites;
- also say the provider does **not** provide a licence for use and publication of data in user-created applications, websites or other products, and that required publication permission must be obtained from the competent rights holders;
- state that some sports data may be subject to third-party rights held by leagues, federations or event organizers;
- do not expressly grant internal AI/ML training, model-inference, durable caching/retention, or raw-data redistribution rights.

These statements do not establish that private, internal research use of this feed is authorized for this project. The terms also do not clear third-party competition rights. Do not infer permission from the fact that an endpoint is available on a Free plan.

**Decision: HOLD.** Before reconsideration, obtain written provider confirmation covering:
1. Free-plan access to Italy Serie A for season 2026/27 and the exact required statistics;
2. internal research and use of derived data in the frozen V2 model;
3. private storage, caching and retention of raw responses and derived features;
4. whether any league/federation/event-organizer permission is additionally required;
5. whether the provider permits the planned source-before-quote archival workflow.

No public raw-data artifact should be created unless publication/redistribution rights are explicitly established. Any eventual capture must use private storage, record request-start and response-received UTC timestamps, exact non-secret request parameters, raw-response byte length and SHA-256, code SHA, and must finish strictly before the corresponding bookmaker quote. The local receipt timestamp plus raw-response digest would prove what the project possessed before the quote; it would **not** prove the provider's first-publication time or historical correction chronology, which are not documented in the reviewed pages.

## Binding V2 invariants

The candidate remains the unchanged original:
- candidate SHA-256: a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6;
- 19 frozen features and 20×2 weights;
- original scaler/imputer and training fingerprint;
- active_lambda=0 market fallback;
- shadow_residual_lambda=1 research only;
- historical stability gate remains FAILED;
- prospective evaluation outcome gate remains separate and closed until its preregistered 30-primary-completed-event condition is met;
- no betting, NO_BET, no automatic promotion.

No legacy XGBoost model, refit, threshold tuning, production .pkl change, paid odds request, Supabase write/DDL, protected 2026/27 outcome read, workflow schedule change, or main-branch update is introduced.

## Official documentation reviewed

- [Pricing — Free plan and endpoint list](https://www.api-football.com/pricing)
- [Coverage — Italy / Serie A; last update 2026-12-09](https://www.api-football.com/coverage)
- [API v3 documentation — fixture, statistics, multi-ID and coverage semantics](https://www.api-football.com/documentation-v3)
- [Terms of service — data use, resale and third-party rights](https://www.api-football.com/terms)
- [API-SPORTS rate limits — Free 10 requests/minute, 2026-06-12](https://www.api-football.com/news/post/how-ratelimit-works)
- [API-Football getting-started guide — fixture details and multi-ID batching](https://www.api-football.com/news/post/how-to-get-started-with-api-football)


## Superseding official Free-season evidence — 2026-12-18

The official guide [How to get all data from a league with API-Football](https://www.api-football.com/news/post/how-to-get-all-data-from-a-league-with-api-football), published **2026-10-26**, explicitly states that Free access covers seasons from `Year-4` through `Year-2` and that, in 2026, these are **2022, 2023 and 2024**. Its example 2021 season is explicitly unavailable on Free. This is stronger than the prior public-coverage-only evidence and rules out the two seasons needed for current-form Serie A V2 work: **2025/26 and 2026/27**.

The pricing page still lists Statistics among Free endpoints, but that is endpoint breadth, not season entitlement. The current-season coverage page listing Serie A does not grant Free access to those seasons. The audit therefore changes the prior `UNVERIFIED` conclusion to `NOT_INCLUDED_BY_DOCUMENTED_YEAR_WINDOW` for both 2025/26 and 2026/27.

No API key, account, API request, quota, dataset download, match row, feature calculation, inference, Supabase operation, or protected 2026/27 outcome read was performed. The source remains **HOLD**; no integration is allowed. The terms and upstream-rights blockers are unchanged.
