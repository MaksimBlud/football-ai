# API-Football free-plan source audit for original MARKET_ANCHOR_1X2_V2

**Review date:** 2026-12-22 UTC  
**Decision:** `HOLD_FREE_SEASON_WINDOW_AND_RIGHTS_PROVENANCE_UNVERIFIED`  
**Scope:** official public API-Football pricing, documentation, coverage guide and Terms only. No account, API key, endpoint request, sample response, match row, download, Supabase access, model inference, training or outcome read was performed.

## Potential relevance

The official pricing page advertises a $0 Free plan with 100 requests per day, no credit card, and all endpoint families, including fixtures, events, pre-match odds and statistics. It also explicitly warns that free plans are limited by available seasons.

The official API-Football guide dated **2026-10-26** states that Free access covers seasons from Year-4 through Year-2; for calendar year 2026, the article identifies 2022, 2023 and 2024. The current pricing page still says the free season range is limited but does not publish a newer exact range. Therefore this audit treats 2025/26 and 2026/27 access as **not documented for Free**, and requires a current official confirmation before reconsideration. No account was created to test plan entitlements.

This is a decisive operational limitation for the current V2 task: the source cannot presently be relied on for the 2026/27 current-form feature history or for the 2025/26 boundary season needed to seed early 2026/27 rolling windows. The free daily request allowance does not compensate for an unavailable season.

## Match-stat fields and original 19-feature parity

The official `/fixtures` route provides fixture identity, date, teams, status and score. The official `/fixtures/statistics` route documents per-fixture statistics including:

- Corner Kicks;
- Yellow Cards;
- Red Cards;
- shots, fouls, possession, saves and passing.

The frozen candidate needs exactly these 19 ordered inputs:

1. `diff_points_5`
2. `diff_points_10`
3. `diff_points_venue5`
4. `diff_goals_for_5`
5. `diff_goals_for_10`
6. `diff_goals_against_5`
7. `diff_goals_against_10`
8. `diff_corners_for_5`
9. `diff_corners_for_10`
10. `diff_corners_against_5`
11. `diff_corners_against_10`
12. `diff_yellow_5`
13. `diff_yellow_10`
14. `diff_red_5`
15. `diff_red_10`
16. `diff_goals_for_venue5`
17. `diff_goals_against_venue5`
18. `diff_corners_for_venue5`
19. `diff_corners_against_venue5`

Points can in principle be derived from a prior completed fixture result using the original 3/1/0 rule. Goals come from the fixture score; corners and cards come from the per-fixture statistics endpoint. This is a plausible field-family mapping, not a feature-parity proof.

The provider's own guide says a season coverage flag set to true does **not** guarantee the data is available for every fixture; fields may be missing or null. No public Serie A 2026/27 per-fixture completeness matrix, null-rate report, or exact second-yellow/red-card counting convention was found. The frozen Football-Data `HY/HR` semantics therefore cannot be assumed identical to API-Football's generic Yellow Cards / Red Cards fields.

No zero-fill, median imputation to conceal missing source fields, feature substitution, feature deletion, threshold change or model modification is permitted.

## Free request budget and fixture batching

- Free allowance: 100 requests per day.
- The current documentation lists a `fixtures?ids=` parameter that can return details for up to 20 fixture IDs in one request, including events, lineups, statistics and player statistics.
- The 2026-10-26 guide says to use that parameter **if the plan supports it**. The public pricing page says Free includes all endpoint families but does not explicitly confirm this parameter entitlement. Therefore Free-plan batching remains **unverified**.
- Conditional planning for 160 fixtures: **8 detail calls** if 20-ID batching is available; **160 detail calls** if it is not, before the fixture-list request, pagination, retries or freshness checks.

These are documentation-based scenarios, not measured calls. No account, API key, request or quota was used. The free season window documented on 2026-10-26 still excludes the current 2026/27 season, so batching does not remove the primary current-form blocker.

The API also exposes pre-match odds on the Free plan. **Those odds must not be used by this project**: the original V2 market anchor remains the independently saved/de-vigged project market with `active_lambda=0`; `shadow_lambda=1` is research-only. The provider odds object/endpoint must be excluded from any future V2 feature adapter and archive.

## Point-in-time provenance

The statistics documentation describes an update frequency of about one minute, but the Terms state that published update frequencies are indicative and not guaranteed. The reviewed public documentation does not establish:

- provider-issued immutable per-match or per-field first-seen receipts;
- per-field source timestamps;
- immutable statistics revision IDs or correction history;
- a provider-issued historical snapshot receipt.

A future, separately authorized local capture could record exact response bytes, UTC receive time, canonical fixture identity, source job/run SHA and response SHA-256, then enforce:

`source_received_at_utc < quote_created_at_utc < kickoff_utc`

That would prove when this project captured the exact bytes, not when the provider first observed each field or whether the provider later corrected it. No source-before-quote claim is made for this provider.

## Rights and intended-use blocker

The official Terms say data is obtained from partners, prohibit resale without permission, disclaim accuracy/completeness, and warn that some sports data may be subject to third-party intellectual-property or commercial restrictions. They say the provider does not grant commercial rights on competitions and that additional rights may be required for betting platforms, television, fantasy sports or mass-media distribution.

The reviewed Terms do not explicitly grant AI/ML training rights or a durable private raw-data archive licence for this project. They also do not identify the upstream rights chain for each competition and statistic. The intended research-only probability work is not automatically classified as a betting platform by this audit; no legal conclusion is made. Written clarification is required before account creation, automated capture, retention, inference or model-training use.

## Decision and permitted next step

`HOLD_FREE_SEASON_WINDOW_AND_RIGHTS_PROVENANCE_UNVERIFIED`

- Do not create an account or API key in this audit.
- Do not call the API, use the free quota, request a paid plan or trial, or download match data.
- Do not integrate the provider for 2026/27 unless the provider's current Free season entitlement is explicitly documented to include the required season.
- Require written clarification for private storage, internal model inference/training and upstream competition/statistic rights.
- Require a Serie A per-fixture field-completeness proof and exact HY/HR card-semantics mapping.
- If permission is later established, archive only allowlisted non-odds fields with local UTC receipt, exact response SHA-256, canonical fixture identity, and source-before-quote verification. Never substitute provider odds for the original market anchor.
- Keep the original candidate, feature order, weights, scaler/imputer, lambdas, thresholds and gates unchanged.

## Official sources reviewed

1. [API-Football pricing and Free plan](https://www.api-football.com/pricing)
2. [Official API-Football guide, 2026-10-26: free season window](https://www.api-football.com/news/post/how-to-get-all-data-from-a-league-with-api-football)
3. [API-Football v3 documentation: fixture statistics](https://www.api-football.com/documentation_v3)
4. [API-Football Terms of Service](https://www.api-football.com/terms)

This is a documentation-only negative source audit, not a model experiment and not evidence about V2 predictive quality.
