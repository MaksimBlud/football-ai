# 5DollarFootballAPI — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-01  
**Decision:** `HOLD_CONFLICTING_FREE_ENTITLEMENT_AND_QUOTE_TIMESTAMP`  
**Scope:** documentation-only, offline audit. Original frozen V2 only.

## Executive finding

5DollarFootballAPI remains the strongest no-cost candidate found so far for the *shape* of the original V2 inputs: the documented fixture response includes finished goals, corners, yellow/red cards, team IDs/names and UTC kickoff. Its October 2026 Terms expressly permit use in models and internal tools and allow caching API responses.

The 2026-12-01 official recheck did **not** clear the source for integration. It confirmed the key entitlement contradiction and exposed a stronger plan-boundary distinction:

- The dedicated Serie A page says the competition is included in Free.
- The separate data-quality page labels Italy Serie A **Pro and Ultra**.
- That data-quality page now reports 127/127 finished 2026/27 fixtures through 2026-11-30 with 100% coverage for corners, half-time corners, corner lines, odds, events, live stats and cards — but under the Pro/Ultra access label.
- The generic docs state Free history is 3 months, Pro is 12 months and Ultra is all history. Community Access is separately $0 with 12 months and 300 requests/hour, but eligibility is self-attested and is not assumed.
- The free per-fixture odds endpoint is documented, but only the **opening** 1X2 price has an `opened_at` field. The endpoint does not document a timestamp/freshness semantic for the current/latest pre-match price.
- The per-tick odds-history endpoint exposes `recorded_at`, but requires **Ultra**; Free and Pro receive `403 insufficient_plan`.

No authenticated Free response was reviewed. No account/key was created, no provider API was called, and no data was downloaded. The source remains HOLD.

## 1. Rights — positive for internal models, with upstream limitation

The Terms page says it was last updated October 2026. Section 4 permits use of data in the user's own products, explicitly including **models and internal tools**, and permits caching API responses. It prohibits resale or redistribution of raw data as a competing feed. Free and Community Access require linked attribution when data is displayed in a public-facing product; private/internal use does not require attribution.

The Terms describe sports data as provided "as is" and do not provide a source-by-source upstream provenance chain or per-field correction history. The provider's stated usage permission is useful, but upstream rights/provenance and source correction semantics remain unverified.

Official Terms: https://5dollarfootballapi.com/terms

## 2. Current plan limits and the unresolved Serie A entitlement

The current API docs state:

| Plan | Price | History | Rate |
|---|---:|---:|---:|
| Free | $0 | 3 months | 60 requests/hour; 20/minute cap |
| Community Access | $0 | 12 months | 300 requests/hour; 20/minute cap |
| Pro | $5/month | 12 months | 10 requests/minute |
| Ultra | paid | all supported history | full tick history |

Community Access is separately documented as self-attested for specified education/research/developer circumstances. No eligibility or activation is assumed for this user.

The dedicated Serie A page currently says the league is included in Free, lists 4,813 fixtures since 2014, 381 finished matches in the last 12 months, and 100% corner-line coverage.

The data-quality page currently labels Italy Serie A **Pro and Ultra**, lists 384 finished matches in the last 12 months, and reports for 2026/27 (2026-08-23 through 2026-11-30):

- 127 fixtures, 127 finished;
- 100% corners and half-time corners;
- 100% corner-line coverage and odds;
- 100% events, live stats and cards.

The pages expose no immutable publication timestamp; the data-quality page said it had been recounted about two hours before this review. The 381 vs 384 count difference may be refresh timing, but the Free-vs-Pro/Ultra entitlement conflict is material. The current-season coverage figures are **not** proof that a Free key can retrieve those rows.

Official pages:
- https://5dollarfootballapi.com/serie-a-api
- https://5dollarfootballapi.com/docs/data-quality/3405541143
- https://5dollarfootballapi.com/docs
- https://5dollarfootballapi.com/docs/changelog
- https://5dollarfootballapi.com/docs/education

## 3. Compatibility with the frozen 19-feature contract

The documented finished-fixture response includes:
- full-time goals for/against;
- full-time corners for/against;
- yellow and red cards;
- team IDs and names;
- UTC kickoff and explicit `finished` status.

Points can be derived from final scores. At schema level, these fields can map to the five required feature families and all 19 original feature names, including the last-5, last-10 and venue-specific windows.

The public data-quality page's 127/127 current-season coverage is promising, but its plan label is Pro/Ultra. It does **not** establish Free-plan access, exact per-fixture completeness for a Free key, team-alias parity, or exact numeric parity with the frozen builder. The Free history window is only three months; Community's 12 months may be enough for the current rolling windows, but user eligibility is not assumed and the public plan conflict remains unresolved.

No feature substitution, new imputation, threshold change, or weight change is proposed.

## 4. Quote timing — still a hard blocker

The documented Free per-fixture endpoint is `GET /v1/fixtures/{id}/odds`. Its 1X2 opening price has `opened_at`, but the docs do not provide a timestamp or freshness contract for the current/latest pre-match price.

The separate `GET /v1/fixtures/{id}/odds/history` endpoint returns per-tick `recorded_at` values, but the docs explicitly require **Ultra**; Free and Pro keys receive `403 insufficient_plan`. This endpoint is not an allowed solution under the no-paid-source requirement.

Therefore no current pre-match quote is admissible from the reviewed Free contract. Do not relabel `opened_at` as the observation time of a later/current quote, and do not treat an untimestamped `closing` field as a verified current quote.

## 5. Safe source-before-quote design (not activated)

If the Free Serie A entitlement and quote contract are resolved, the safe no-cron design would be a manually authorized, sequential, one-fixture capture:

1. Request only completed fixtures and required statistics.
2. Record request-start and response-received UTC times, exact fixture IDs, code SHA and raw-body SHA-256.
3. Persist raw source bytes in private storage and verify their SHA before any odds request.
4. Only then request one upcoming fixture's permitted pre-match quote.
5. Record the quote request-start/response-received times and raw-body SHA.
6. Require strict local chronology `source_response_received_at < quote_response_received_at < kickoff`.
7. Reject missing, stale, ambiguous or non-pre-match prices. Never use Ultra-only tick history or any paid endpoint.
8. Keep raw responses private; do not redistribute them.

Client receipt time proves when this project received bytes, not when the provider first observed or last corrected each field. That distinction must remain explicit.

## 6. Frozen-model and safety invariants

- Original candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 20×2 weights.
- `active_lambda=0`; `shadow_lambda=1`.
- Historical stability gate remains FAILED.
- Preregistered 30-primary-completed-event target-outcome gate remains CLOSED.
- No provider API call, account/key creation, data download, Supabase access/write/DDL, protected 2026/27 target-outcome read, inference, training/refit, feature/weight/threshold change, production `.pkl` change, schedule change or promotion.

## Decision

**HOLD — do not integrate or schedule capture.** Reconsider only after the Free-vs-Pro/Ultra Serie A entitlement, Free finished-fixture access, current pre-match 1X2 timestamp/freshness contract, and acceptable private source-before-quote receipt/SHA protocol are demonstrated without a paid plan or protected-outcome access.
