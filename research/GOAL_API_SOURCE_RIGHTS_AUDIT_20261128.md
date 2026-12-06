# Original MARKET_ANCHOR_1X2_V2 — GOAL API Free source eligibility audit

**Audit date:** 2026-11-28 UTC  
**Decision:** **HOLD_INCOMPLETE_FEATURE_COVERAGE_AND_UPSTREAM_RIGHTS**  
**Scope:** public official product, pricing, Terms, coverage and OpenAPI pages only. No account or API key was created; no API endpoint was called; no match payload or dataset was downloaded; no Supabase access, feature calculation, inference, training or protected-outcome read occurred.

## Executive finding

GOAL API advertises a Free plan without a credit card and says the same endpoints are available on Free with a lower daily allowance. The public pricing page did not expose a numeric Free quota at review time. The OpenAPI description says odds and predictions require a paid plan.

The official Serie A coverage page reports **4,736 matches (2005–2027), 4,476 finished, 260 upcoming, and match statistics for 1,521 matches**. That is approximately **34.0% of the finished-match count**. The page does not provide a per-season or per-field breakdown, so current 2026/27 statistics completeness cannot be inferred. A same-day fresh re-read changed the displayed counts from 4,475 finished / 1,520 with statistics to 4,476 finished / 1,521 with statistics; the page exposes no publication/version timestamp, so its counts are mutable rather than an immutable coverage snapshot.

The documented `GET /fixtures/{id}/statistics` response uses a generic `MatchStatistics` schema: `hasStatistics` plus first-half/full-time/second-half arrays of rows containing string fields `type`, `home`, and `away`. The OpenAPI does not enumerate statistic-type values or document `corner_kicks` / `shots_on_target`. It therefore does not establish semantic coverage for the original V2 feature vector. In particular, six frozen features are corner-derived.

The Terms state that GOAL API licenses data from third-party providers but grants **no licence or representation as to intellectual-property rights in the underlying sports data**; the user is responsible for obtaining required authorizations. The Terms also do not explicitly grant internal ML training/inference or private raw-archive retention. Raw-feed redistribution is prohibited, and additional rights may be required for betting platforms.

**This source is not approved for V2 ingestion.** No provider/API access or paid odds use is authorized by this audit.

## Official pages reviewed

- Product and Free-plan claims: https://goal-api.com/
- Pricing: https://goal-api.com/pricing
- Terms of Service (page says last updated November 2026): https://goal-api.com/terms
- API documentation: https://goal-api.com/documentation
- Global coverage: https://goal-api.com/coverage
- Serie A coverage: https://goal-api.com/coverage/italy-serie-a-api
- OpenAPI specification: https://goal-api.com/openapi.json

These pages are mutable. This audit records URLs and the review date; it does not claim immutable upstream page-byte hashes.

## Free-plan and technical fit

| Item | Public documentation | V2 interpretation |
|---|---|---|
| Free plan | Available, no credit card | A free tier exists |
| Endpoint access | Same endpoints as paid are claimed, with lower daily allowance | Exact request budget is unknown |
| Numeric daily quota | Not rendered on the public pricing page at review | Do not assume a quota |
| Odds / predictions | OpenAPI says paid plan required | Do not use; no paid calls |
| WebSocket | Free plan allows 0 concurrent match subscriptions | Not needed for this research |
| Serie A history | 2005–2027 fixtures/results | History alone does not establish statistics coverage |
| Serie A match statistics | 1,520 of 4,476 finished matches | About 34.0% overall; season/field coverage unknown |
| Statistic schema | Generic string rows: `type`, `home`, `away` | No documented field-level semantic mapping |

The coverage page also reports 4,731 matches with lineups and 3,713 with goals/cards/substitutions events. Those are separate coverage counters; they do not prove complete team-level match statistics for the 19 V2 features.

## Frozen V2 feature coverage

The exact main candidate has 19 ordered inputs:

```text
diff_points_5
diff_points_10
diff_points_venue5
diff_goals_for_5
diff_goals_for_10
diff_goals_against_5
diff_goals_against_10
diff_corners_for_5
diff_corners_for_10
diff_corners_against_5
diff_corners_against_10
diff_yellow_5
diff_yellow_10
diff_red_5
diff_red_10
diff_goals_for_venue5
diff_goals_against_venue5
diff_corners_for_venue5
diff_corners_against_venue5
```

Six of the 19 features are corner-derived. The GOAL API OpenAPI schema does not enumerate the statistic row types and does not document corners or shots-on-target. Event endpoints for goals/cards do not establish the exact team-level historical counts, venue splits, rolling windows or frozen semantics. Do not substitute another field, silently infer zero, alter imputation, or change the feature contract.

## Rights and retention

The Terms say the service's football data is licensed from third-party providers. However, the Terms expressly state that GOAL API grants no licence and makes no representation as to intellectual-property rights in the underlying sports data; some data may be subject to rights held by leagues, federations, clubs and event organizers; and the user is responsible for obtaining authorizations required for use or publication. They grant no commercial rights over competitions and warn that betting platforms may require additional licences. Raw-data resale, sublicensing and standalone redistribution are prohibited.

The reviewed Terms do not explicitly settle:
- internal machine-learning training;
- internal frozen-model inference;
- private raw-response retention after account or plan termination;
- upstream provider identities and field-level sublicensing rights for this project.

A generic right to incorporate API responses into an application is not treated here as sufficient proof of every upstream sports-data right or of the project's intended ML use. Written clarification would be required before integration.

## Source-before-quote and SHA

The public OpenAPI exposes a response `source` value of `cache` or `database` and fixture record timestamps such as `updatedAt`, but it does not document a source first-observed timestamp or per-field correction timestamp. A mutable fixture `updatedAt` is not proof of when an upstream provider first observed a statistic.

If the owner later authorizes a minimal test, the capture would need to preserve exact raw response bytes privately, record endpoint/fixture/schema identity, record local timezone-aware UTC receipt time, calculate SHA-256 over the exact bytes, and prove that the successful source-capture run finished strictly before the target quote snapshot/persistence time and kickoff. That would prove local possession chronology, not reconstruct upstream first-seen or correction history.

No such capture has been performed.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exactly 19 ordered features; 20×2 weight matrix.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains FAILED.
- Separate prospective outcome-read gate remains 30 primary completed events; 0 eligible primary completed events are admitted to the prospective cohort at this audit checkpoint, so the gate is CLOSED. The value 30 is the required threshold, not an observed event count.
- No refit, feature selection, threshold tuning, production promotion, betting or legacy XGBoost work.

## Requirements before reconsideration

1. Written clarification of the Free quota and permitted request pattern.
2. Written confirmation of internal V2 inference and research/training use.
3. Written confirmation of upstream provider identity and rights for each required field.
4. Written clarification of private raw-response retention, including after account/plan termination.
5. Authenticated Serie A 2026/27 per-fixture and per-field coverage evidence, obtained only after owner authorization.
6. Exact statistic names/definitions and mapping for every frozen V2 feature, including all six corner-derived features.
7. A source-capture protocol recording exact bytes, SHA-256, local UTC receipt time and strict source-before-quote chronology.

Until every requirement is established, keep this source at **HOLD_INCOMPLETE_FEATURE_COVERAGE_AND_UPSTREAM_RIGHTS**. Do not create an account, request a key, call the API, use the odds/predictions endpoints, download data, calculate V2 features or run inference from this source.

## Actions taken

- Read only public official product, pricing, Terms, coverage and OpenAPI pages.
- Did not create an account or API key.
- Did not call any endpoint, including statistics, odds or prediction endpoints.
- Did not download match data or create an archive.
- Did not access Supabase, read protected outcomes, calculate features, run inference or train.
- Did not change the frozen candidate, weights, protocol, production artifacts, workflows or schedules.
