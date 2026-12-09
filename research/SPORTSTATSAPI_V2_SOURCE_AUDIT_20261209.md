# SportStatsAPI source-rights and feature-surface audit for original MARKET_ANCHOR_1X2_V2

**Audit date:** 2026-12-09 UTC  
**Decision:** `HOLD_NO_FREE_MATCH_STATISTICS_AND_UPSTREAM_RIGHTS_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED`  
**Scope:** public documentation only. No account, API key, API request, source download, database access, feature calculation, or inference.

## Official documentation reviewed

- Terms of Service (published 2026-11-11): https://sportstatsapi.com/legal/terms/
- Soccer coverage: https://sportstatsapi.com/docs/coverage/soccer/
- Pricing: https://sportstatsapi.com/pricing/?plan=sport&sport=soccer
- Free-plan FAQ: https://sportstatsapi.com/faq/
- Match-statistics endpoint: https://sportstatsapi.com/docs/api/soccer-matches-id-stats/
- Match-list endpoint: https://sportstatsapi.com/docs/api/soccer-matches/

## Terms-version and private-research note

The Terms page header says it was published on 2026-11-11, while the page identifies the current text as version 2026-12-11 and says the change applies to existing accounts from 11 December 2026. The version label is therefore future-dated relative to this 2026-12-09 audit; no account was created and no account-specific applicability is assumed. The key Free-plan/statistics restriction is independently stated on the API documentation pages.

The provider FAQ says private model or own-bets analysis is allowed on the Free plan. That is consistent with the Free plan's non-commercial scope, but it does not grant access to the detailed match-statistics endpoint, which remains explicitly paid-only.

## Technical fit

SportStatsAPI documents Serie A under competition code `l4b`. Its coverage page lists match history from 20 August 2016 and box scores from April 2026. That is a potentially relevant paid data surface, but it does not make the required statistics available on the free plan.

The official match-statistics endpoint explicitly says **Not on Free** and states that a Free key receives HTTP `403 PLAN_REQUIRED`. The endpoint is paid-plan-only. The Free plan's basic match details are limited to score, period scores, goals and venue; match/team/referee statistics, line-ups, player statistics and box scores are not included. Therefore the Free plan does not supply the corner/card/statistical inputs needed to reconstruct the original 19-feature V2 vector.

The Free plan currently advertises 100 requests per day and 5 per minute. From 2027-01-01, its daily limit falls to 30 requests for the whole account, the match window becomes three days back through three days ahead, live scores are removed, and only one sample match per sport is available in full. Those limits further reduce its value as a long-lived source archive.

Paid access is excluded by the user's no-paid-data constraint. No trial, account, key or pay-per-call route was used.

## Rights and storage

The Terms say the data may be used to build predictions, statistical models and AI-assisted applications. Commercial use is available on a paid plan or pay-per-call; the Free API plan is explicitly non-commercial and requires a visible SportStatsAPI credit link.

The Terms permit caching API answers and keeping a historical database of factual sports records, without a fixed deletion deadline, **subject to law and the rights of others**. They also prohibit reselling or redistributing raw API answers as a data feed or database product.

The provider states that it aggregates data from public sources, openly licensed datasets and commercial providers. The identities of commercial suppliers and the supplier agreements are confidential; a standard plan does not include supplier agreements or sublicence certificates. The Terms explicitly say that the provider can grant only the rights it has and that storage permission does not make the user the owner of third-party rights.

Accordingly, the reviewed public terms do not establish the upstream rights chain for every Serie A match-stat field needed by this project. A paid plan would not, by itself, resolve that gap—and paid access is not permitted here in any case.

## Point-in-time provenance

The Terms acknowledge that results and statistics may be corrected long after first publication. The reviewed documentation does not define a per-field first-observed timestamp or a per-field correction history.

A future private archive could record exact response bytes, endpoint/version, canonical fixture identity, local `source_receipt_utc`, and SHA-256. That would prove when this project possessed the bytes, but not when an upstream source first published or corrected a statistic. Any later quote would still require:

`source_receipt_utc < quote_snapshot_utc < kickoff_utc`

This local ordering is necessary, but it does not replace the missing upstream provenance and rights evidence.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Original 19 features, weights, scaler and imputer remain unchanged.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only.
- No source substitution, new imputation, refit, threshold tuning, production artifact change, promotion or betting is permitted.
- The prospective target-outcome gate remains separate and requires 30 eligible completed primary-cohort forecasts before any target outcome is read.

## Decision and reconsideration requirements

**HOLD / no integration.** The free plan cannot return the detailed match statistics required by the frozen feature contract. The relevant endpoint is paid-only, which is outside the user's constraint. Upstream supplier rights and field-level first-observed/correction provenance are also not established by the public materials reviewed.

Reconsider only if a future free plan includes the required statistics, the provider supplies sufficient written upstream-rights and model-use scope, and a no-download schema/coverage review establishes exact original 19-feature semantics and per-fixture completeness. Then a separate source-before-quote design may be reviewed.

## Safety record

Zero API calls, zero account/API-key creation, zero source downloads, zero raw-response archives, zero Supabase access or writes, zero feature calculations, zero inference, zero protected outcome reads, zero training/refit, zero production artifact changes, zero schedule changes and zero main-branch mutation.
