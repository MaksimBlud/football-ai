# Original MARKET_ANCHOR_1X2_V2 — Soccer Data free-source rights and coverage audit

**Audit date:** 2026-12-31 10:48 UTC  
**Decision:** **HOLD_NO_INTEGRATION**  
**Scope:** official public product, pricing, terms and documentation pages only. No account or API key was created; no API or odds endpoint was called; no match payload or dataset was downloaded; no Supabase access, feature calculation, inference or protected-outcome read occurred.

## Executive finding

The public evidence is internally inconsistent on whether a usable Free plan is offered. The Terms say a new account starts on Free and that the Free plan costs nothing, but the current pricing page lists only Pro, Growth and Business, and the same site's About-page FAQ explicitly answers that there is no Free plan. The pricing statement that all plans include statistics refers to the listed paid plans; it does not define Free-plan endpoint entitlements. Therefore free match-statistics access is not implied or authenticated, and no free quota or history range can be budgeted. Odds endpoints are explicitly restricted to the paid plans. Keep the source on HOLD; no account or API request was made.

Only if the provider first resolves the Free-plan contradiction in writing and confirms the exact endpoint entitlements could the documented match-stats endpoint be reconsidered for the 19-feature current-form vector. Even then, exact Serie A 2026/27 match-level coverage, field missingness, second-yellow semantics and upstream rights would require a separately authorized check. It is not a replacement for the frozen 2016/17–2025/26 training archive.

The source is **not approved** for V2 ingestion.

The frozen evaluation rule requires **30 completed primary prospective forecasts** before any target-outcome read. At this audit checkpoint, **0 eligible completed primary forecasts are recorded and the outcome-read gate is CLOSED**. The `30` value is the required threshold, not an observed event count. No protected 2026/27 outcome was read. The Terms of Service were updated 2026-12-14. They explicitly permit caching/storing data in the user's own systems and publishing derived analysis/model outputs while the account is open; after a paid plan ends, previously received data may still be used while the account remains open. The licence ends when the account is closed or the Terms end, and raw-data redistribution remains prohibited. The official 2026-12-14 research guide explicitly says machine-learning analysis is permitted and data downloaded during an active paid plan may be kept after subscription cancellation. This corrects the earlier retention/training wording, but does not establish a right to retain data after account closure or independently verify upstream provider rights. The stats endpoint still does not document per-match source-observation or per-field correction timestamps.

## Official pages reviewed

- Home and product claims: https://soccer-data.co/
- About page / Free-plan FAQ: https://soccer-data.co/about
- Pricing: https://soccer-data.co/pricing
- Terms of Service, last updated 2026-12-14: https://soccer-data.co/terms
- API documentation: https://soccer-data.co/docs
- Coverage model: https://soccer-data.co/docs/concepts/coverage
- Match-stat endpoint: https://soccer-data.co/docs/reference/matches/stats
- Separate legacy SoccerdataAPI service terms: https://www.soccerdataapi.com/terms-of-service/
- Separate legacy SoccerdataAPI migration notice: https://www.soccerdataapi.com/

The pages are mutable. This audit records URLs and the review date; it does not claim immutable upstream page-byte hashes.

## Free-plan and technical fit

| Item | Official documentation claim | V2 interpretation |
|---|---|---|
| Free-plan existence | Terms say new accounts start on Free and the Free plan costs $0; pricing lists only Pro/Growth/Business; About FAQ says “No” to a free plan | Direct contradiction; no usable Free entitlement can be inferred |
| Request allowance | No Free allowance is listed on the pricing page or established by the current public rate-limit table | Unknown; do not budget requests |
| History | Pro lists 5 years; Growth/Business list 10 years; no Free history range is defined | No Free history entitlement established |
| Statistics | Statistics endpoints are listed as available on the paid plans; Free endpoint entitlements are not defined | Do not infer Free statistics access |
| Match statistics | `GET /matches/{match_id}/stats` documents team stats, corners, yellow cards and red cards; one match ID per call | Schema relevance only; no Free access or Serie A 2026/27 field coverage proof |
| Odds | Pre-match and live odds require Pro, Growth or Business | No authorized free market anchor |
| Cache | Terms say Free live answers are normally at most 5 minutes old, but the Free-plan contradiction remains | This cache statement does not prove a usable Free entitlement; preserve headers and receipt evidence only if access is later authorized |

The match-stat endpoint documents `corner_kicks`, `yellow_cards`, `red_cards`, shots and other team statistics. It returns 409 while a match is live and may return 404 if stats were never collected or are not yet available. A null field is explicitly not a zero. The coverage API reports `team_stats` availability and covered-event counts per competition/season. These are endpoint-level capabilities, not proof that the disputed Free plan can call them. The pricing page's listed plans are paid; its “all plans” wording cannot resolve the About FAQ's explicit “No” free-plan answer. No Free response, quota, history range or Free entitlement is authenticated. This source is not a free-source candidate unless the provider resolves the contradiction in writing.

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

## Provider identity and domain separation

Do not conflate this `soccer-data.co` service with the separate legacy `soccerdataapi.com` domain:

- `soccerdataapi.com` identifies Sports API LLC / Soccerdata API in its own Terms, effective and last updated 1 September 2023.
- Its current homepage says SoccerdataAPI has moved to StatPal and that existing customers can use the old API only until **1 January 2027**.
- That legacy site's Free-plan claims (75 requests/day and historical data up to seven years) belong to its own product page and do not establish any Free quota, feature entitlement or licence for `soccer-data.co`.
- No reviewed official page establishes that the two domains share the same legal operator, upstream contracts, API keys, datasets or licence. Treat them as separate services unless the providers document the relationship.

The legacy service's Terms also prohibit systematic retrieval/collection and unauthorized automated use. Its migration banner is not permission to move data, credentials or rights to another provider. No legacy API request was made.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exactly 19 ordered features; 20×2 weight matrix.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains FAILED.
- Separate prospective outcome-read gate remains 30 completed primary Serie A forecasts; no outcomes are opened by this audit.
- No refit, feature selection, threshold tuning, production promotion, betting or legacy XGBoost work.

## Requirements before reconsideration

1. Obtain written clarification of the Terms/pricing/FAQ Free-plan contradiction and a precise Free endpoint/feature/quota/history matrix before any account or key is created.
2. Only after that clarification and owner authorization, test the minimum permitted Free response and record actual plan, quota headers and coverage; do not assume a quota or historical range.
3. Check Serie A 2026/27 match-level coverage for corners, yellow and red cards through the official coverage endpoint.
4. Obtain written confirmation of upstream provider identity and field-level rights.
5. Confirm the exact account-open retention boundary; do not assume retention rights after account closure.
6. Validate exact card semantics (including second-yellow treatment), null/missingness and rolling/venue feature parity before computing any frozen V2 input.
7. If access is eventually approved, preserve exact response bytes, cache/age and quota headers, SHA-256, local UTC receipt time and strict source-before-quote chronology. No paid plan or odds request.

The current public pages do not establish a usable Free statistics entitlement: the Terms say a Free plan exists, while pricing omits it and the About FAQ says there is no Free plan. The separate `soccerdataapi.com` → StatPal migration is not evidence for this service. Keep this source at **HOLD_NO_INTEGRATION** until the provider resolves the contradiction in writing and an owner-authorized minimal response proves the exact plan, quota, coverage and semantics. No paid plan or odds request is authorized. Do not create an account, self-activate a plan, request a key, call the API, download data, calculate V2 features or run inference from this source.

## Actions taken

- Read only public official product, pricing, Terms and documentation pages.
- Did not create an account or API key.
- Did not call any endpoint, including the odds endpoints.
- Did not download any match data or archive.
- Did not access Supabase, read protected outcomes, calculate features or run inference.
- Did not change the frozen candidate, weights, protocol, production artifacts, workflows or schedules.


## 2026-12-31 10:48 UTC correction — Free-plan contradiction and provider separation

A fresh same-day recheck found a material contradiction missed in the 10:07 UTC draft:

- The `soccer-data.co` Terms say new accounts start on Free and that Free costs nothing.
- Its current pricing page lists only Pro ($19/month), Growth ($70/month) and Business ($120/month); it says statistics endpoints are available on every listed plan and odds require paid plans.
- Its About-page FAQ explicitly answers “Is there a free plan?” with “No”.
- Therefore the Terms' generic Free-plan wording does not establish an operational Free statistics entitlement, quota, history range or endpoint access. The earlier statement that Free stats access was implied by pricing is withdrawn.

A separate `soccerdataapi.com` page still advertises 75 requests/day and historical data, but it identifies a different domain and its own 2023 Terms. Its current banner says the service moved to StatPal and existing accounts may use the old API only until 1 January 2027. Those claims must not be copied into the `soccer-data.co` manifest.

The previous manifest also contained unrelated fields matching the separate Football Charts audit (100/200 requests, current-and-previous seasons, public model probabilities, and paid match-stat add-ons). These were cross-provider contamination, not evidence about `soccer-data.co`. They have been removed and regression-pinned. No source account, key, API call, data download, feature calculation, inference, protected-outcome read or Supabase access occurred.
