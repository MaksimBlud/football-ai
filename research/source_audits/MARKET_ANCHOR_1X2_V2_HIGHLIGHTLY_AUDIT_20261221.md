# Highlightly Football API — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-21 UTC  
**Decision:** `HOLD_TERMS_SCOPE_AND_FIELD_PROVENANCE_UNVERIFIED`  
**Scope:** official public Highlightly Football API, documentation, pricing and terms pages only. No account, API key, endpoint request, sample response, match row, download, Supabase access, model inference, training or outcome read was performed.

## Potential relevance

The official Football API page advertises a Basic plan at $0/month, 100 requests/day, no credit card, all leagues, full match lists, lineups, live events and match statistics. It explicitly lists Serie A among covered competitions and markets match statistics including corners, fouls, cards, possession and shots.

The documentation exposes:
- `GET /matches`, with league and season query parameters and pagination;
- `GET /matches/{id}` for detailed match information;
- `GET /statistics/{matchId}` for one match's team statistics.

The match-list route returns general fixture information only; detailed statistics require a separate match-ID request. The documented match-statistics response contains generic `displayName` / `value` pairs rather than a fixed enumerated field schema. The match-detail documentation also warns that detailed coverage varies by league and that statistics may be empty depending on coverage.

At the advertised 100-request/day quota, a one-request-per-match statistics backfill of 150 completed matches would require at least two quota days, before any match-list pagination or retries. This is a lower-bound planning calculation, not a measured API result. No quota was used.

## Frozen V2 feature parity: promising, not proven

The original candidate requires exactly 19 ordered features. Six are corner-derived:
- `diff_corners_for_5`
- `diff_corners_for_10`
- `diff_corners_against_5`
- `diff_corners_against_10`
- `diff_corners_for_venue5`
- `diff_corners_against_venue5`

Highlightly's marketing page names corners, goals/score context, cards, shots and possession. However:
- the match-statistics schema does not enumerate stable canonical names for corners, yellow cards, red cards or the other required statistics; it exposes generic `displayName` and numeric `value`;
- the detailed match documentation says coverage varies by league and match;
- no public Serie A 2026/27 per-fixture/per-field completeness matrix was found;
- the public docs do not establish the historical depth and availability of all match statistics needed for the rolling 5/10 and venue-specific 5-match inputs.

Therefore the advertised surface is more promising than providers whose free plans omit match statistics, but it does **not** prove that the original 19-feature vector can be built for every eligible Serie A fixture. No field substitution, fabricated values, zero fill, feature removal or model change is allowed.

## Rights and intended-use blocker

The official Terms are dated 2026-11-03. Section 6.1 says users may store service data and use it to build and operate their own applications, websites and products, while prohibiting supplying raw or transformed data to third parties as a data service/feed without written permission. Section 6.2 prohibits systematic extraction/reuse of a substantial part of the provider's database to create a competing service.

However, Section 7 expressly prohibits using the service/data to operate, facilitate or support a gambling, betting, wagering, lottery or gaming operation. The terms do not explicitly define whether an independent, research-only football probability model with no betting execution or wagering is inside or outside that prohibition. They also do not explicitly grant AI/ML training rights or identify the upstream rights chain for each competition/stat field.

This audit does not make a legal determination. Written clarification is required before any account, API request, archive, inference or model-training use. The user's no-bets constraint does not by itself resolve the provider's broader "support a betting operation" wording.

## Point-in-time provenance

The statistics endpoint documents a five-minute refresh interval. The reviewed public documentation does not provide:
- immutable per-match or per-field first-seen receipts;
- per-field source timestamps;
- correction/version history;
- a provider-issued historical snapshot receipt;
- guaranteed per-season/per-field completeness.

A local retrieval timestamp plus SHA-256 of the exact response could prove when this project captured its copy. If rights were later cleared, a separate source workflow could archive the response and finish before any quote read, with parent-run and artifact SHA verification. That would establish project-level source-before-quote for the captured bytes, but would not prove the provider's earlier first-seen time or correction history.

No source-before-quote claim is made for this provider because no API response was requested or captured.

## Decision and permitted next step

`HOLD_TERMS_SCOPE_AND_FIELD_PROVENANCE_UNVERIFIED`

- Do not create an account or API key in this audit.
- Do not call the API, use a free quota, request a paid plan or trial, or download match data.
- Do not integrate the provider until written clarification covers research/model use under Section 7 and AI/ML retention/training rights.
- Require a real Serie A 2026/27 per-fixture field-coverage proof for the complete original 19-feature contract.
- If permission is later established, use only a bounded free-tier collector with response-byte SHA, local UTC receipt, exact match identity, source job/run SHA, and a source archive completed before the saved quote. Never use provider odds; market baseline remains the project's independently saved de-vigged market.
- Keep the original candidate, feature order, weights, scaler/imputer, lambdas, thresholds and gates unchanged.

## Official sources

1. [Highlightly Football API and Basic plan](https://highlightly.net/football-api/)
2. [Highlightly Football API documentation](https://highlightly.net/football-api/documentation/)
3. [Matches endpoint and season parameter](https://highlightly.net/football-api/documentation/matches/)
4. [Match statistics endpoint](https://highlightly.net/football-api/documentation/statistics/)
5. [Pagination and plan limits](https://highlightly.net/football-api/documentation/getting-started/pagination/)
6. [Terms and Conditions, last updated 2026-11-03](https://highlightly.net/terms/)

## Frozen V2 invariants checked

- Candidate artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
- Original ordered features: 19.
- Weight matrix: 20 x 2.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains failed.
- Automatic promotion and betting remain disabled.
- The 30-primary-completed-event outcome-read gate and the separate prospective evaluation requirements remain unchanged.

This is a documentation-only negative source audit, not a model experiment and not evidence about V2 predictive quality. No candidate, protocol, production `.pkl`, feature definition, weight, lambda, threshold, schedule, main branch, other agent, Supabase object or protected 2026/27 outcome was changed or accessed.
