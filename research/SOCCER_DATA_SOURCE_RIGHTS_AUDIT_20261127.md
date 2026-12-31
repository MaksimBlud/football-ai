# Original MARKET_ANCHOR_1X2_V2 — Soccer Data free-source rights and coverage audit

**Audit date:** 2026-12-31 10:04 UTC  
**Decision:** **HOLD_NO_INTEGRATION**  
**Scope:** official public product, pricing, terms and documentation pages only. No account or API key was created; no API or odds endpoint was called; no match payload or dataset was downloaded; no Supabase access, feature calculation, inference or protected-outcome read occurred.

## Executive finding

Soccer Data is a new current-season source candidate worth recording. Its public Free plan claims 50 requests per day, all statistics endpoints and current-season-only access. The match-stat endpoint documents per-match team statistics including corner kicks, yellow cards and red cards. The product page says the Free tier does not include pre-match or live odds.

This could only be a **lagged current-form source for future Serie A fixtures**, not a replacement for the frozen 2016/17–2025/26 V2 training source. The docs say Serie A data begins in 2020/21 generally, but Free access is limited to the current season. No authenticated response was inspected, so Serie A 2026/27 field coverage and exact definitions remain unverified.

The source is **not approved** for V2 ingestion.

The frozen evaluation rule requires **30 completed primary prospective forecasts** before any target-outcome read. At this audit checkpoint, **0 eligible completed primary forecasts are recorded and the outcome-read gate is CLOSED**. The `30` value is the required threshold, not an observed event count. No protected 2026/27 outcome was read. The Terms of Service were updated 2026-12-14. They explicitly permit caching/storing data in the user's own systems and publishing derived analysis/model outputs while the account is open; after a paid plan ends, previously received data may still be used while the account remains open. The licence ends when the account is closed or the Terms end, and raw-data redistribution remains prohibited. The official 2026-12-14 research guide explicitly says machine-learning analysis is permitted and data downloaded during an active paid plan may be kept after subscription cancellation. This corrects the earlier retention/training wording, but does not establish a right to retain data after account closure or independently verify upstream provider rights. The stats endpoint still does not document per-match source-observation or per-field correction timestamps.

## Official pages reviewed

- Home and product claims: https://soccer-data.co/
- Pricing: https://soccer-data.co/pricing
- Terms of Service, last updated 2026-12-14: https://soccer-data.co/terms
- API documentation: https://soccer-data.co/docs
- Coverage model: https://soccer-data.co/docs/concepts/coverage
- Match-stat endpoint: https://soccer-data.co/docs/reference/matches/stats

The pages are mutable. This audit records URLs and the review date; it does not claim immutable upstream page-byte hashes.

## Free-plan and technical fit

| Item | Official documentation claim | V2 interpretation |
|---|---|---|
| Price | $0/month | Free key, no card |
| Request allowance | 200/day after email confirmation; 100/day before confirmation | The older 50/day claim is stale |
| Seasons | Current and previous season | Not a historical 2015+ archive |
| Free fields | Results, fixtures, tables, public model probabilities and season projections | Result-derived goals/points only; public probabilities are not the market anchor |
| Per-match statistics | Paid keys add match statistics and closing odds where available | Free has no corners/cards/statistics |
| Odds | Free key has no bookmaker odds | No market-odds substitute |
| Cache | Free key reads a 5-minute cache | Preserve exact response bytes and local receipt time |
| Match stats | Paid `/matches/{match_id}/stats` endpoint; one match ID per call | No bulk match-stats route is documented |

The paid match-stat endpoint documents `corner_kicks`, `yellow_cards`, `red_cards`, shots and other team statistics. It returns 409 while a match is live and may return 404 if stats were never collected or are not yet available. A null field is explicitly not a zero. The coverage API reports `team_stats` availability and covered-event counts per competition/season, but that does not prove every required field is present or semantically identical for each Serie A 2026/27 match. The Free key does not include per-match statistics. At most 9 of the frozen 19 V2 inputs are potentially derivable from Free results (points/goals); 10 corner/card inputs are unavailable, so no complete frozen V2 vector can be built from Free data.

The 50-request daily allowance and per-match endpoint may require several days to collect enough historical current-season fixtures for all rolling/venue windows. Do not assume a bulk route or silently fill missing match statistics.

## Rights and retention

The Terms of Service (last updated 14 December 2026) say the data belongs to Soccer Data or its licensed providers. While the account is open and the plan is active, users may call the API within limits, cache/store responses in their own systems, show data in their own websites/apps/services, and publish their own analysis including model outputs. When a paid plan ends, the account and keys remain and previously received data may continue to be used while the account stays open. When the account closes or the Terms end, the licence ends. Raw-data resale, sublicensing and redistribution are prohibited.

The official 14 December 2026 research guide explicitly describes machine-learning analysis and says data received during a paid subscription can be retained and analysed after the subscription ends. This is stronger than the 27 November audit's earlier reading. The Terms themselves mention derived model outputs but do not use the exact phrase "model training"; the guide is an official provider publication, not a separate signed project-specific licence.

The public terms still do not identify the upstream data providers or prove their rights for every field. The provider warns that scores, events and statistics can arrive late, change after an event or be wrong. Account closure ends the licence; retention after paid-plan cancellation while the account remains open is different from retention after account termination.

## Source-before-quote and SHA

The match-stats endpoint documentation does not expose a source-observation timestamp or per-field correction timestamp. The Free plan's five-minute cache is not a provenance timestamp.

If the owner later authorizes a minimal Free-tier test, the capture must:
1. preserve the exact response bytes privately;
2. record the match ID, endpoint, API/schema version and request identifier if supplied;
3. record local timezone-aware UTC receipt time immediately after the successful response;
4. calculate SHA-256 over the exact raw response bytes;
5. prove the source receipt and successful source-capture run completed strictly before the target quote's snapshot/persistence time and kickoff;
6. reject missing fields rather than substituting zero or silently changing frozen V2 imputation semantics.

That would prove the exact bytes were in this project's possession before the quote. It would not reconstruct the provider's upstream first-seen or correction history. No such capture has been performed.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exactly 19 ordered features; 20×2 weight matrix.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains FAILED.
- Separate prospective outcome-read gate remains 30 completed primary Serie A forecasts; no outcomes are opened by this audit.
- No refit, feature selection, threshold tuning, production promotion, betting or legacy XGBoost work.

## Requirements before reconsideration

1. Do not treat the Free key as a complete V2 statistics source: it has no per-match team stats, corners or cards.
2. If a paid statistics source is ever considered, obtain explicit owner authorization first and authenticate Serie A 2026/27 per-match coverage before any request; no paid plan is authorized by this audit.
3. Obtain written confirmation of upstream provider identity and field-level rights.
4. Confirm the exact account-open retention boundary; do not assume retention rights after account closure.
5. Only after explicit owner approval, run a minimal authorized response test proving exact field semantics and missingness.
6. Perform a match-level coverage audit before feature calculation.
7. Implement exact-response bytes, SHA-256, local UTC receipt time and strict source-before-quote chronology; no paid odds request.

The Free key is now documented as 200 requests/day (100 before email confirmation), current plus previous season, with no per-match statistics or bookmaker odds. It cannot provide all 19 frozen inputs. Keep this source at **HOLD_NO_INTEGRATION**; any paid-statistics path requires separate owner authorization and exact Serie A 2026/27 coverage proof. Do not create an account, self-activate a plan, request a key, call the API, download data, calculate V2 features or run inference from this source.

## Actions taken

- Read only public official product, pricing, Terms and documentation pages.
- Did not create an account or API key.
- Did not call any endpoint, including the odds endpoints.
- Did not download any match data or archive.
- Did not access Supabase, read protected outcomes, calculate features or run inference.
- Did not change the frozen candidate, weights, protocol, production artifacts, workflows or schedules.
