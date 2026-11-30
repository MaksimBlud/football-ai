# 5DollarFootballAPI — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-11-30  
**Decision:** `HOLD_CONFLICTING_FREE_ENTITLEMENT_AND_QUOTE_TIMESTAMP`  
**Scope:** documentation-only, offline audit. Original frozen V2 only.

## Executive finding

5DollarFootballAPI is a stronger candidate than several previously reviewed sources because its October 2026 Terms explicitly permit use of API data in models and internal tools and allow caching. Its public Serie A page also advertises Serie A fixtures, statistics and odds in the free tier.

It is **not admitted for integration**. The official documentation conflicts on whether the full Serie A fixture/statistics surface is actually Free or Pro, and the Free/Pro quote endpoint does not document a timestamp for the current pre-match 1X2 price. The timestamped odds-tick history is Ultra-only. No API key, account, provider call or data download was used to resolve these conflicts.

## 1. Rights — positive, with limits

The Terms of Service were last updated October 2026. They permit use of data in commercial products, websites, apps, models and internal tools, and permit caching API responses. They prohibit reselling or redistributing raw responses as a competing feed. Free and Community Access require visible linked attribution when provider data is displayed in a public-facing product; private/internal use does not require attribution.

The reviewed public pages do not establish an upstream source-by-source provenance chain or per-field correction history. This does not negate the provider's stated licence, but it leaves upstream provenance and data-correction semantics unverified.

## 2. Free-plan limits and entitlement conflict

The generic API documentation states:
- Free: 60 requests/hour, capped at 20 requests/minute;
- Free history window: last 3 months of results and odds;
- Community Access: $0, 300 requests/hour, capped at 20/minute, and 12 months of history;
- Community Access eligibility is self-attested and limited to stated categories. User eligibility is not assumed.
- Batch odds expansion on fixture lists is not included in Free/Community; a per-fixture odds endpoint is documented.

The dedicated Serie A page says Serie A is included in Free and reports 4,813 fixtures since 2014, 381 finished matches in the last 12 months and 100% corner-line coverage.

The separate data-quality page is explicitly presented under Pro/Ultra and labels **Italy Serie A as Pro**. It reports 384 finished matches in the last 12 months and 100% coverage for corners, cards, odds and corner lines. The 381 vs 384 count difference may be page-refresh timing, but the Free-vs-Pro entitlement conflict is material.

No authenticated Free response was reviewed. Therefore no Free Serie A access is assumed.

## 3. Compatibility with the frozen 19-feature contract

The documented finished-fixture response includes full-time goals, corners and yellow/red cards. The event timeline also lists goals, corners and yellow/red cards. These are the source families needed to construct the original V2 rolling inputs: points, goals for/against, corners for/against, yellow cards and red cards.

This is only schema-level compatibility. It does **not** prove:
- Free-plan access to all these fields for finished Serie A fixtures;
- per-fixture/per-field completeness in 2026/27;
- exact semantic parity with the frozen 19-feature builder;
- sufficient rolling history for every team and venue.

The candidate is already frozen; this audit does not propose retraining, feature substitution, new imputation or weight changes. The generic Free history window is three months. That may be enough for the model's recent rolling windows once a season is mature, but it is not proven for every team/fixture and cannot reconstruct the candidate's historical training dataset.

## 4. Exact frozen 19-feature schema mapping

The main-branch candidate contains these exact 19 ordered names (no additions or substitutions):

`diff_points_5`, `diff_points_10`, `diff_points_venue5`, `diff_goals_for_5`, `diff_goals_for_10`, `diff_goals_against_5`, `diff_goals_against_10`, `diff_corners_for_5`, `diff_corners_for_10`, `diff_corners_against_5`, `diff_corners_against_10`, `diff_yellow_5`, `diff_yellow_10`, `diff_red_5`, `diff_red_10`, `diff_goals_for_venue5`, `diff_goals_against_venue5`, `diff_corners_for_venue5`, `diff_corners_against_venue5`

The documented finished-fixture response exposes `goals.home/away`, `corners.home/away`, `cards.home/away.yellow/red`, team IDs/names, `kickoff_utc` and an explicit `finished` status. Points can be derived from the final score. This is a plausible schema-level mapping for all 19 frozen features, including venue-filtered rolling windows.

The frozen candidate file itself has Git blob SHA-1 `ac1303f6b096664983fbf52443bd0a381b23ba21`. Its original feature builder `historical_football_signal_lab.py` has Git blob SHA-1 `401b3a0893371bfa4a488ec92a4a54af2678c8f7`, matching the unchanged pin in `serie_a_v2_asof_feature_manifest.py`. The offline test recomputes both Git blob hashes from the checked-out bytes; it does not refit or execute the candidate.

This is **not** a Free-plan coverage proof. The provider's separate live-statistics endpoint is described as live match statistics; the candidate's 19 features do not require shots/possession. The mapping remains unverified against authenticated Free responses, per-fixture completeness, exact team identity/alias behavior and the frozen builder's numeric parity. No feature or weight is changed.

## 5. Quote timing — blocking issue

The docs show `opened_at` for the **opening** Bet365 1X2 price. The separate odds-history endpoint returns `recorded_at` for individual ticks, but the docs explicitly say that endpoint requires Ultra; Free and Pro receive `403 insufficient_plan`.

The reviewed Free/Pro fixture-odds response does not document a timestamp for the current/latest pre-match price. A client can record its own response-received time, but that alone does not establish that the returned field is the current pre-match quote rather than an opening/closing value or a stale cached value.

No quote is accepted for V2 until the exact pre-kickoff price field and its timing semantics are demonstrated with a permitted no-cost response.

## 6. Safe source-before-quote design (not activated)

If the entitlement and quote contract are resolved, the safe design is:

1. Request only completed historical fixtures and required statistics.
2. Persist the exact raw response privately.
3. Record client request-start and response-received UTC timestamps, provider fixture IDs, code SHA and raw-body SHA-256.
4. Verify the raw-body SHA and source archive before making any odds request.
5. Only then request one upcoming fixture's 1X2 quote; record response-received UTC time and raw-body SHA.
6. Require strict chronology `source_response_received_at < quote_response_received_at < kickoff`.
7. Reject missing, stale, ambiguous or non-pre-match prices. Never use Ultra-only tick history or any paid endpoint.
8. Keep raw responses private; do not publish or redistribute them.

Client receipt time proves when this project received the bytes, not when the provider first observed or last corrected each field. That limitation must remain explicit.

## 7. Frozen-model and safety invariants

- Original candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 20×2 weights.
- `active_lambda=0`; `shadow_lambda=1`.
- Historical stability gate remains FAILED.
- Prospective outcome-read gate remains CLOSED.
- No provider API call, account/key creation, data download, Supabase access/write/DDL, protected 2026/27 target-outcome read, inference, training/refit, weight/feature/threshold change, production `.pkl` change, schedule change or promotion.

## 8. Trust-center timing limitation

The provider's Trust Center reports live-stat age from its own database and measures event-capture delay against the feed's own event minute. It explicitly does not claim an independent end-to-end clock for that probe. This is useful operational monitoring, but it does not provide a per-fixture first-observed timestamp or a per-field correction history for completed-match statistics. It therefore does not close the source-observation gap above.

The generic API history paragraph says Free has three months and Pro has twelve months; the separate Community Access page advertises twelve months for that distinct $0 plan. The audit records those as separate plan claims and does not assume Community eligibility.

## Decision

**HOLD — do not integrate or schedule capture.** Reconsider only after the Free Serie A entitlement, finished-fixture field coverage, current pre-match 1X2 field/timestamp and acceptable private source-before-quote receipt/SHA protocol are demonstrated without a paid plan or protected-outcome access.

