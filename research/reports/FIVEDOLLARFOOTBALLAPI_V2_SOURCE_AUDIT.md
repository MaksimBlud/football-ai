# 5DollarFootballAPI — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-03  
**Decision:** `HOLD_UNVERIFIED_FREE_STATISTICS_AND_CURRENT_QUOTE_TIMESTAMP`  
**Scope:** documentation-only, offline audit. Original frozen V2 only.

## Executive finding

5DollarFootballAPI is now the strongest no-cost candidate identified for the current Serie A forward-only V2 cohort. Its current pricing page explicitly includes Serie A in the Free top-five league set, provides three months of results, and includes all Bet365 odds markets. The dedicated Serie A page explicitly says that fixtures, statistics and full odds are included in Free. The October 2026 Terms allow use in models and internal tools and permit caching API responses.

This improves the previous assessment: **Serie A itself is documented as part of Free**, so the old blanket "Free-vs-Pro Serie A entitlement conflict" is too broad. However, the public 13-season data-quality page is labelled Pro and Ultra, and no authenticated Free response has demonstrated the required finished-match goals/corners/cards fields and per-team rolling-window completeness. The Free quote endpoint also lacks a documented timestamp/freshness semantic for the current/latest pre-match 1X2 price. The tick-history endpoint with `recorded_at` is Ultra-only.

Decision remains HOLD. No authenticated Free response was reviewed. No account/key was created, no provider API was called, and no data was downloaded.

## 1. Rights — positive for internal models and caching

The Terms page says it was last updated October 2026. Section 4 permits use of data in the user's own products, explicitly including **models and internal tools**, and permits caching API responses. It prohibits resale or redistribution of raw data as a competing feed. Free and Community Access require linked attribution when data is displayed in a public-facing product; private/internal use does not require attribution.

The Terms describe sports data as provided "as is" and do not provide a source-by-source upstream provenance chain or per-field correction history. The provider's stated usage permission is useful, but upstream rights/provenance and source correction semantics remain unverified.

Official Terms: https://5dollarfootballapi.com/terms

## 2. Current no-cost plan scope

The official pricing page currently states:

| Plan | Price | History | Rate / scope |
|---|---:|---:|---|
| Free | $0 | 3 months of results | Top five leagues including Serie A; 60 requests/hour, max 20/min; all Bet365 odds markets |
| Community Access | $0 | 12 months of results and odds | Top five plus one country pack; 300 requests/hour, max 20/min; self-attested eligibility |
| Pro | $5/month | 12 months | 130+ competitions; 10 requests/min; batch fixture-list odds |
| Ultra | paid | Full supported history | All leagues, 20 bookmakers and full odds tick history |

The dedicated Serie A page also says that fixtures, statistics and full odds are included in Free. Thus Serie A top-five inclusion is documented. Community Access may offer a longer history window, but no eligibility or activation is assumed.

Official pricing and coverage:
- https://5dollarfootballapi.com/pricing
- https://5dollarfootballapi.com/serie-a-api
- https://5dollarfootballapi.com/docs/changelog
- https://5dollarfootballapi.com/docs/education

## 3. Current-season completeness — promising, not Free-authenticated

The dedicated Serie A page reports 4,813 fixtures on record since 2014, 381 finished matches in the last 12 months, and 100% corner-line coverage.

The separate data-quality page is labelled **Pro and Ultra**. It reports 384 finished matches in the last 12 months and for 2026/27 (2026-08-23 through 2026-11-30):

- 127 fixtures, 130 finished;
- 100% corners and half-time corners;
- 100% corner-line coverage and odds;
- 100% events, live stats and cards.

The data-quality page said it had been recounted about two hours before this review; it exposes no exact publication timestamp. The 381 vs 384 count difference is therefore treated as a dynamic page-count difference, not as evidence that Serie A is excluded from Free.

The remaining issue is narrower: public marketing/docs say Free includes Serie A and the dedicated page says statistics are included, but the per-season completeness table is labelled Pro/Ultra. No authenticated Free response has verified the exact finished-fixture fields or all 19-feature rolling coverage. Do not treat the 130/130 figure as a Free-plan coverage proof.

## 4. Compatibility with the frozen 19-feature contract

The documented finished-fixture response includes:
- full-time goals for/against;
- full-time corners for/against;
- yellow and red cards;
- team IDs and names;
- UTC kickoff and explicit `finished` status.

Points can be derived from final scores. At schema level, these fields can map to the five required feature families and all 19 original feature names, including last-5, last-10 and venue-specific windows.

The Free history window is three months. As of 2026-12-03 that may be enough for a mature 2026/27 rolling cohort, but it does not reproduce the original 2014–2026 training archive and does not prove that every club has ten recent matches plus five same-venue matches within the Free window. The Community 12-month plan could widen that window, but eligibility is not assumed.

No feature substitution, new imputation, new threshold, refit or weight change is proposed.

## 5. Quote timing — still a hard blocker

The documented Free per-fixture endpoint is `GET /v1/fixtures/{id}/odds`. The 1X2 opening price has an `opened_at` timestamp. The response carries opening, closing and in-play values, but the docs do not provide a timestamp or freshness contract for the current/latest pre-match price.

The separate `GET /v1/fixtures/{id}/odds/history` endpoint returns per-tick `recorded_at` values, but the docs explicitly require **Ultra**; Free and Pro keys receive `403 insufficient_plan`. This endpoint is not an allowed solution under the no-paid-source requirement.

Therefore no current pre-match quote is admissible from the reviewed Free contract. Do not relabel `opened_at` as the observation time of a later/current quote, and do not treat an untimestamped `closing` field as a verified current quote.

Official endpoint documentation:
- https://5dollarfootballapi.com/docs/fixture
- https://5dollarfootballapi.com/docs/odds
- https://5dollarfootballapi.com/docs/odds-history

### Compatibility with the frozen V2 market anchor

A read-only audit of the existing main-branch quote collector narrows the timestamp issue but exposes a more important compatibility constraint:

- `save_serie_a_odds_snapshot.py` obtains the Odds API response first, then sets `snapshot_time_utc` from the local UTC clock after the response returns. This is project receipt-time, not the bookmaker's first-observed time.
- `the_odds_service.aggregate_event_h2h()` averages home/draw/away prices across all available bookmakers with a complete H2H market and persists `bookmakers_count`. This is the existing market baseline used by the frozen V2 path.
- 5Dollar Free exposes Bet365 only; other bookmakers require Ultra. Therefore a Free Bet365 quote is **not interchangeable** with the existing multi-book average. Replacing it would change the market anchor and invalidate the frozen comparison contract.

A 5Dollar response could be assigned a local response-received timestamp and raw-body SHA after a source archive has completed, which can prove this project's source-before-quote observation order. It still would not prove the provider's last price-update time or quote freshness. More importantly, it cannot replace the existing multi-book market quote under the frozen V2 contract.

If authenticated Free responses later verify all required finished-match statistics and rolling-window coverage, 5Dollar may be considered only as a **feature-source candidate**. The market anchor must remain the existing multi-book quote source. No future admissible multi-book quotes are currently present in Supabase, so this does not enable a forecast today.

## 6. Safe source-before-quote design (not activated)

If the Free field contract and quote semantics are resolved, the safe no-cron design would be a manually authorized, sequential, one-fixture capture:

1. Request only completed fixtures and required statistics.
2. Record request-start and response-received UTC times, exact fixture IDs, code SHA and raw-body SHA-256.
3. Persist raw source bytes in private storage and verify their SHA before any odds request.
4. Only then request one upcoming fixture's permitted pre-match quote.
5. Record the quote request-start/response-received times and raw-body SHA.
6. Require strict local chronology `source_response_received_at < quote_response_received_at < kickoff`.
7. Reject missing, stale, ambiguous or non-pre-match prices. Never use Ultra-only tick history or any paid endpoint.
8. Keep raw responses private; do not redistribute them.

Client receipt time proves when this project received bytes, not when the provider first observed or last corrected each field. That distinction must remain explicit.

## 7. Frozen-model and safety invariants

- Original candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 20×2 weights.
- `active_lambda=0`; `shadow_lambda=1`.
- Historical stability gate remains FAILED.
- Preregistered 30-primary-completed-event target-outcome gate remains CLOSED.
- No provider API call, account/key creation, data download, Supabase access/write/DDL, protected 2026/27 target-outcome read, inference, training/refit, feature/weight/threshold change, production `.pkl` change, schedule change or promotion.

## Decision

**HOLD — do not integrate or schedule capture yet.** The source is promising and Free top-five Serie A inclusion is documented, but exact Free finished-statistics coverage and current pre-match quote timestamp/freshness must be demonstrated without a paid plan. Only then can a private source-before-quote SHA-verified capture be considered.


## 8. Official documentation recheck — 2026-12-03

The current official pages still conflict on whether full-match statistics are included in the $0 Free plan. This recheck is documentation-only; no account/key, API request, fixture response, odds response, download or Supabase access was performed.

- The [pricing page](https://5dollarfootballapi.com/pricing) lists Free top-five leagues (including Serie A), Bet365 odds, live scores, fixtures, standings and the last three months of results. Its Free feature list does **not** list match statistics.
- The [dedicated Serie A page](https://5dollarfootballapi.com/serie-a-api) still explicitly says that full statistics and odds are included in Free. It reports 381 finished matches in the last 12 months and 100% corner-line coverage.
- The [Serie A data-quality page](https://5dollarfootballapi.com/docs/data-quality/3405541143) is labelled **Pro and Ultra**. Its 2026/27 row reports 130/130 finished fixtures and 100% coverage for corners, half-time corners, corner lines, odds, events, live statistics and cards. The page says it was recounted eight hours before retrieval; no exact publication timestamp is exposed.
- The [fixture detail documentation](https://5dollarfootballapi.com/docs/fixture) shows full-time goals, corners and cards in the fixture response. The [fixture events endpoint](https://5dollarfootballapi.com/docs/events) documents goals, corners, yellow cards and red cards. Neither page specifies Free-plan entitlement for those fields.
- The separate [fixture statistics endpoint](https://5dollarfootballapi.com/docs/statistics) describes live attacks, shots and possession; it is not itself a documented substitute for the full-time goals/corners/cards needed by the frozen 19-feature vector.
- The [Corner Stats product page](https://5dollarfootballapi.com/football/corner-stats-api) describes full-time and half-time corners and timestamped corner events, with the product advertised “From $5/mo”.

The three official surfaces therefore remain contradictory: Free pricing does not list match statistics; the dedicated Serie A page says they are Free; and the detailed data-quality page is labelled Pro and Ultra. The endpoint examples do not resolve the entitlement. The current 130/130 completeness figures are not proof that a Free key can retrieve those fields.

**Decision remains HOLD.** Do not create a key, call the API, capture data, or infer Free entitlement from the marketing page. The no-cost source is not cleared for the original V2 feature archive until the provider's plan entitlement is documented consistently or an already-authorized Free response can be reviewed. No paid plan or endpoint is proposed.

The original candidate SHA, 19-feature order, 20×2 weights, scaler/imputer, active_lambda=0, shadow_lambda=1, failed historical stability gate and closed 30-primary-completed-event outcome gate remain unchanged.
