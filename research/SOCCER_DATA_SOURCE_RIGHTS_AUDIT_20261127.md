# Original MARKET_ANCHOR_1X2_V2 — Soccer Data free-source rights and coverage audit

**Audit date:** 2026-12-31 10:07 UTC  
**Decision:** **HOLD_NO_INTEGRATION**  
**Scope:** official public product, pricing, terms and documentation pages only. No account or API key was created; no API or odds endpoint was called; no match payload or dataset was downloaded; no Supabase access, feature calculation, inference or protected-outcome read occurred.

## Executive finding

Soccer Data is a potentially viable free current-form source. The Terms confirm a Free plan exists, and the current pricing page says every plan has the same statistics endpoints; this implies Free-key access to match statistics, but no actual Free response has been tested. The current public pricing/rate-limit tables omit the Free daily quota and history range, so the earlier 50 requests/day and current-season-only claims are not corroborated. Odds endpoints require Pro, Growth or Business, so Free cannot supply the bookmaker-market anchor.

If Free-key match-stat access works as implied by the pricing page, the endpoint could potentially supply the full 19-feature current-form vector (goals/points, corners and cards). That remains unproven: exact Serie A 2026/27 match-level coverage, field missingness, second-yellow semantics, Free quota and history window require an owner-authorized minimal response and coverage check. It is not a replacement for the frozen 2016/17–2025/26 training archive.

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
| Price | $0/month | Free plan exists |
| Request allowance | Current public pricing/rate-limit table omits a Free daily quota; the earlier 50/day claim is not corroborated | Do not budget against 50/day or invent a quota |
| History | Free history range is not stated in the current pricing/rate-limit table | Exact season access must be checked through coverage after owner approval |
| Statistics | Pricing says every plan has the same team/player statistics endpoints; Terms say a new account starts on Free | Free statistics access is implied by the pricing wording but not authenticated by an actual response |
| Match statistics | `GET /matches/{match_id}/stats` documents team stats, corners, cards and other fields; one match ID per call | Potentially sufficient for all 19 features if free access, coverage and semantics are verified |
| Odds | Odds endpoints require Pro, Growth or Business | Free cannot supply the market anchor |
| Cache | Free data-changing answers are normally at most 5 minutes old; stale answers may be served | Preserve `X-Cache`, `X-Cache-Age`, quota headers, exact bytes and local receipt time |

The match-stat endpoint documents `corner_kicks`, `yellow_cards`, `red_cards`, shots and other team statistics. It returns 409 while a match is live and may return 404 if stats were never collected or are not yet available. A null field is explicitly not a zero. The coverage API reports `team_stats` availability and covered-event counts per competition/season. The current pricing page says every plan has the same statistics endpoints and the Terms say a new account starts on Free, which implies Free stats access; however, the public quota table omits Free and no actual Free response was tested. Therefore this is a potentially viable free source for the full 19-feature vector, but it is not certified until the owner authorizes a minimal Free-key response and exact Serie A 2026/27 coverage/field semantics are checked.

The actual Free daily quota and history window are not established by the current public tables. Do not assume a 50-request allowance or a bulk route. The documented match-stats endpoint is per match; exact Free access and rate-limit headers must be verified before any capture.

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

1. Obtain owner authorization for a minimal Free-key response test; do not create an account or key without it.
2. Confirm Free-key access to `/matches/{match_id}/stats` and the coverage endpoints, and record the actual daily quota/history from response headers and account plan; do not assume the stale 50/day figure.
3. Check Serie A 2026/27 match-level coverage for corners, yellow and red cards through the official coverage endpoint.
4. Obtain written confirmation of upstream provider identity and field-level rights.
5. Confirm the exact account-open retention boundary; do not assume retention rights after account closure.
6. Validate exact card semantics (including second-yellow treatment), null/missingness and rolling/venue feature parity before computing any frozen V2 input.
7. Implement exact-response bytes, `X-Cache`/age and quota headers, SHA-256, local UTC receipt time and strict source-before-quote chronology. No paid plan or odds request.

The current pricing page implies Free-key access to the same statistics endpoints as paid plans, but the Free quota/history and exact Serie A 2026/27 field coverage are not verified. Keep this source at **HOLD_NO_INTEGRATION** until an owner-authorized minimal response proves free access, quota, coverage and semantics. No paid odds request is authorized. Do not create an account, self-activate a plan, request a key, call the API, download data, calculate V2 features or run inference from this source.

## Actions taken

- Read only public official product, pricing, Terms and documentation pages.
- Did not create an account or API key.
- Did not call any endpoint, including the odds endpoints.
- Did not download any match data or archive.
- Did not access Supabase, read protected outcomes, calculate features or run inference.
- Did not change the frozen candidate, weights, protocol, production artifacts, workflows or schedules.
