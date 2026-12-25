# Live Football API — original MARKET_ANCHOR_1X2_V2 source candidate audit

**Review date:** 2026-12-09  
**Decision:** `HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED`  
**Scope:** documentation-only review for the unchanged original `MARKET_ANCHOR_1X2_V2`.

## Executive result

Live Football API is a materially more promising free candidate than score-only feeds. Its official documentation advertises a 500-credit starter balance without a card, a Serie A endpoint/page for 2026/27, a fixture/results endpoint, and a free per-match endpoint that documents corner totals plus goal/card event timelines. On paper, those fields could cover the three groups of the frozen 19-feature contract:

- 9 points/goals features from prior match results;
- 6 corners-for/against features from team totals;
- 4 yellow/red-card features from match events.

That is **potential coverage, not verified parity**. The public documentation does not establish per-fixture historical Serie A statistics completeness, the exact second-yellow counting convention needed to match the frozen training source, or a provider-issued upstream rights chain. No API account or key was created, and no API request or match-data download was made.

The provider's Terms of Service grant use, storage, commercial exploitation, resale and redistribution of API data while the account remains active. They also impose a material retention condition: the licence terminates after 12 consecutive months without an active subscription, payment or successful API request, and stored API data must then be deleted or irreversibly anonymised within 30 days (subject to the stated legal-retention exception). The Terms mention outages at third-party upstream data providers but do not identify those providers or document the upstream rights chain. AI-model-training permission is not expressly addressed.

**Conclusion:** retain as a candidate for written rights clarification and a later minimal free-tier coverage test; do not integrate, capture, calculate features, or infer yet.

## Official documentation reviewed

- API documentation: https://www.live-football-api.com/docs
- Terms of Service, version 2.2, effective 2026-12-05: https://www.live-football-api.com/terms
- Pricing: https://www.live-football-api.com/pricing
- Serie A product/coverage page: https://www.live-football-api.com/serie-a-api

The API docs state that new accounts receive 500 credits and that `GET /league_fixtures` and `GET /live_match_details` each cost one credit. The separate `GET /match_stats_pro` endpoint costs five credits and is marked PRO. The free basic `live_match_details` example documents possession, shots, shots on target and corners, while its event timeline documents goals, yellow cards, red cards and substitutions. The Serie A page advertises current-season coverage; this audit does not treat its public page counters or any search snippet as a verified fixture sample.

No live or historical Serie A match page, API response, score, event, or result was fetched for this audit.

## Frozen 19-feature mapping — potential only

| Frozen feature group | Count | Documented surface | Remaining proof |
|---|---:|---|---|
| Points, goals for/against, home/away form | 9 | `/league_fixtures` exposes played-match status and scores; `/team_matches` documents past results and upcoming fixtures | Exact Serie A fixture identity/coverage, stable final-score semantics, and historical completeness |
| Corners for/against | 6 | `/live_match_details` example exposes `stats[type=corners].home/away` | Historical finished-match availability and per-fixture non-null coverage |
| Yellow/red cards | 4 | `/live_match_details` event types include `yellow_card` and `red_card` with a team side | Second-yellow convention and whether event timelines are complete and consistent with the frozen source's `HY/HR` counts |

The mapping does not authorise changing the feature order, imputers, scaler, weights, training recipe, or missing-value policy. A missing or differently defined source field cannot be silently replaced with zero or a new proxy.

## Rights and retention

The Terms say API data may be used in the customer's own applications, including products that resell or redistribute the data. The grant includes storage and commercial use while the account is active. The same Terms define an account as active while a subscription is active and, in any case, for 12 months after the last payment or last successful API request, whichever is later. After 12 consecutive months without an active subscription, payment or successful API request, the licence terminates; stored API data must be deleted or irreversibly anonymised within 30 days, except where retention is required by law.

The Terms also refer to third-party upstream data providers in their service-availability exclusions. The reviewed public Terms and documentation do not identify those upstream providers or provide evidence that the operator can sublicense all underlying competition statistics for the intended use. The published licence is therefore not treated as proof of the complete upstream chain. The Terms do not expressly discuss AI model training; the current V2 task is frozen inference only, not refitting.

## Credential-handling risk

The documentation instructs clients to pass `api_key` as a query parameter in the request URL. That is a separate operational risk: raw request URLs can be copied into HTTP debug logs, exception traces, proxy logs or workflow output. If a later free-tier test is approved, the key must come only from a secret store, request URLs must be redacted before logging, and the raw URL must never enter source archives, manifests or artifacts. No key was created or used in this audit.

## Required source-before-quote archive contract

If and only if written rights and feature parity are later cleared, each response used for a future fixture must be archived as exact raw bytes in private storage with:

1. provider, endpoint, league, match identifier and request parameters (never the API key);
2. local `received_at_utc`, plus the provider's `timestamp` and `last_updated` fields where present;
3. SHA-256 of the exact raw response bytes;
4. successful source-workflow run ID, exact code commit SHA, run completion time and GitHub artifact ID/digest/creation time;
5. the linked market quote identity and its provider snapshot time.

Admission must require the source run and artifact to be complete before the quote snapshot, and the quote snapshot to be strictly before kickoff. The local receipt time must not be later than artifact creation. Provider `last_updated` is not a first-observed timestamp and cannot replace the local receipt clock. A later provider correction must create a new immutable archive version, never overwrite the response previously used for a quote.

No archive was created in this audit. No source-before-quote claim is made.

## Free-credit arithmetic — planning only

The published price is 1 credit for a fixture-list request and 1 credit for a basic match-details request; the advanced `match_stats_pro` endpoint is premium at 5 credits. A future coverage test could therefore budget one fixture-list request plus one basic details request per candidate match, subject to the 500-credit starter balance. This is only arithmetic from the published schedule, not evidence that the endpoint returns complete historical Serie A stats. No credits were consumed.

## Explicit non-actions and frozen invariants

- No account/key creation, API request, webhook, download, paid plan, or paid request.
- No The Odds API request.
- No Supabase access, write, or DDL.
- No target-outcome read, 2026/27 result inspection, feature calculation, inference, training, or evaluation.
- No schedule/cron creation or change.
- No production `.pkl`, main branch, candidate artifact, feature contract, weight, scaler, imputer, or lambda change.
- Original candidate SHA remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`; 19 ordered features; 20×2 weights; 3,799 training rows through 2026-06-30; `active_lambda=0`; `shadow_lambda=1`; historical stability gate FAILED; prospective completed-primary-event outcome gate CLOSED at 0/30.

**Next permitted step:** obtain written clarification of upstream data rights, AI-inference scope, long-term archive retention and second-yellow/card definitions. Only after that, use a small, free-tier, predeclared coverage check that records exact response bytes, receipt timestamps and SHA. Do not query protected 2026/27 target outcomes.


## 22 December 2026 — official documentation refresh

The official documentation and terms were re-opened on 2026-12-22. This is a public-documentation review only; no account, key, API request, webhook, match page, data download, or fixture/result row was accessed.

### New evidence

- The official API docs still state **500 free credits for a new account**, one credit each for `GET /league_fixtures`, `GET /team_matches`, and `GET /live_match_details`; credits do not expire. This is a one-time new-account grant, not a monthly allowance. The premium `GET /match_stats_pro` remains 5 credits and is excluded from this candidate.
- The historical-data guide was updated **2026-12-22**. It documents historical fixture/result lookup through `/team_matches` with a `season` parameter and an `available_seasons` list. The Serie A page lists the current 2026/27 season plus 96 past seasons. This establishes historical fixture lookup only; it does **not** establish that `/live_match_details` returns complete historical match statistics for those fixture IDs.
- The `/live_match_details` event schema now explicitly documents optional `detail.is_second_yellow` / `detail.is_penalty` flags. This narrows the prior card-field uncertainty, but the documentation still does not specify whether a second-yellow dismissal is represented as a separate `yellow_card` event, a `red_card` event, or both, nor how the resulting counts correspond to the frozen Football-Data `HY/HR` fields. The exact four card features therefore remain **unverified**.
- The Terms of Service are version 2.2, effective **2026-12-05**. They license use/storage/redistribution of API data in the customer's applications while the account remains active, but the licence ends after 12 consecutive months without an active subscription, payment, or successful API request; stored API data must then be deleted or irreversibly anonymised within 30 days. The terms also state that the provider does not warrant completeness, accuracy or timeliness, and they refer to third-party upstream data providers without identifying them.
- The provider's public Serie A page advertises 2026/27 coverage. The 500-credit grant would be arithmetically sufficient for a small predeclared coverage sample; a purely illustrative 160 match-detail calls plus one fixture list and 20 team-history calls would total 181 credits. This is not a measured cohort or a completeness claim, and it does not authorize an API call.

### Updated decision

**HOLD remains unchanged.** The new second-yellow flag is not an exact HY/HR parity proof; historical fixture availability is not historical match-stat availability; no per-fixture completeness/null-rate evidence exists; upstream source identities/rights are not disclosed; and the terms do not warrant data completeness/accuracy/timeliness. No API account/key, request, download, feature calculation, inference, paid request, Supabase operation, or target-outcome read occurred. Do not use the premium endpoint or the API's match prices/odds. Preserve the frozen 19-feature order, weights, scaler/imputer, `active_lambda=0`, and research-only `shadow_lambda=1`.

Official references reviewed: [API docs](https://www.live-football-api.com/docs), [Serie A page](https://www.live-football-api.com/serie-a-api), [historical archive guide](https://www.live-football-api.com/blog/access-historical-football-data-archive-api), [pricing](https://www.live-football-api.com/pricing), [Terms v2.2](https://www.live-football-api.com/terms).


### Historical match-ID linkage clarification — 2026-12-22

The current endpoint reference is more restrictive than the earlier high-level historical-coverage description:

- `GET /live_match_details` explicitly documents its required `match_id` as **“Match ID from /matches”** and describes the endpoint as returning **real-time** event timeline and match statistics. `GET /matches` is a date-based current match list.
- `GET /team_matches` documents historical season fixtures/results and returns match IDs, but the public docs do not state that those historical IDs are accepted by `/live_match_details`, nor do they document a historical-statistics endpoint for those IDs.
- Therefore historical fixture/result coverage across seasons is **not** evidence of historical corners/cards/statistics coverage. The 19-feature V2 current-form pipeline needs historical per-match corners and card data; until the provider confirms the ID linkage and demonstrates complete historical match details, this source cannot supply the required lagged feature matrix.
- This is a hard HOLD, not a reason to test by spending credits. No API key/account/request, no fixture ID, no match-detail call, no download and no data extraction were performed. The source remains `source_capture_allowed=false` and `frozen_inference_allowed=false`.

Official docs: [GET /matches and GET /live_match_details](https://www.live-football-api.com/docs#live-match-details), [GET /team_matches](https://www.live-football-api.com/docs#team-matches), [GET /league_fixtures](https://www.live-football-api.com/docs#league-fixtures).
