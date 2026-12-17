# Football Soccer API free-tier audit — original MARKET_ANCHOR_1X2_V2

**Review:** 2026-12-17 UTC. **Decision: HOLD — do not integrate or use for V2 inference.**

This is a documentation-only screen of [Football Soccer API](https://footballsoccerapi.com) as a possible free Serie A 2026/27 lagged-statistics source. No account or API key was created, no API request or data download was made, and no Supabase data or match outcomes were accessed.

## What initially looked useful

The [match-detail documentation](https://footballsoccerapi.com/documentation/match) says the endpoint works with a Free key for yesterday's matches. It describes stable match IDs, UTC kickoff, match status, a global `meta.data_as_of` field, and `team_figures` with xG, shots, shots on target, corners, fouls, yellow/red cards and possession. Those fields superficially overlap several original V2 feature families.

## Controlling free-plan limitation

The current [pricing page](https://footballsoccerapi.com/pricing) is explicit: Free reaches yesterday only, 50 calls/day and 60/minute, and excludes **statistics, prices and older seasons**. The paid Archive plan is where all statistics, standings, form and head-to-head endpoints are available. The [20 October 2026 changelog](https://footballsoccerapi.com/documentation/changelog) records that the free-key trial for today/upcoming data ended and the key reverted to yesterday-only.

There is therefore a material documentation conflict: the match-detail endpoint page labels the endpoint Free and describes team statistics, while the current plan page excludes statistics from Free. Without written provider clarification or a tested authorized entitlement, the project must follow the stricter pricing statement. No API call was made to probe or bypass this plan boundary.

The Free window also cannot recover the already elapsed August–December 2026/27 rolling history. A daily yesterday-only result feed is not a backfill for the 2026/27 season. The complete 19-feature per-fixture coverage is not established.

## Rights: promising, but not sufficient to admit the source

The provider's [Terms of Service](https://footballsoccerapi.com/terms), last updated 2026-10-27, permit use of API responses in one's own work, apps and sites, including commercial ones, but prohibit bulk resale, redistribution, republication, rebuilding the archive, or a competing feed.

The [Acceptable Use Policy](https://footballsoccerapi.com/acceptable-use), last updated 2026-09-05, explicitly permits models, research and storage in one's own systems, including retaining stored data after cancellation. It also prohibits bulk competing-feed redistribution and requires lawful use without infringing third-party rights.

These terms are materially more permissive for model research than several previously screened sources. However, the documentation does not map upstream rights or per-field lineage for the match-statistics values. The terms say the provider collects, derives and records results, prices and context, but no independently verifiable upstream field-level rights schedule was found in the reviewed pages.

## Source-before-quote is not established

The API documents `meta.data_as_of` as the time when the data behind a response was last brought up to date. That is a global rebuild/update timestamp, not a per-match or per-field first-observed timestamp. The reviewed documentation does not describe immutable source revisions, correction history, or a per-record first-seen receipt.

A later nightly rebuild can therefore return a corrected historical value without the reviewed docs exposing when that exact value first became available. A current response timestamp and a downloaded-file SHA would prove only the bytes observed at capture time; they would not prove that each feature value was available before a historical bookmaker quote.

## Decision and next admissible step

Decision: `HOLD_FREE_PLAN_EXCLUDES_REQUIRED_STATISTICS_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED`.

Reconsider only if the provider clarifies in writing that the Free plan includes the required Serie A match-statistics endpoint and documents:
1. per-match/per-field first-observed or revision timestamps suitable for a strict source-before-quote join;
2. coverage of the exact 19 frozen feature families for the required Serie A matches;
3. the upstream data-rights and retention basis for those fields.

Do not create an account/key, make API requests, pay for Archive/Live, scrape the site, or integrate this source under this audit. Even if later admitted, capture must remain a lagged-input-only pipeline with immutable raw-response and normalized-record SHA receipts, exact UTC timestamps, and a source completion strictly before each quote. The original 30-prospective-forecast target-outcome gate remains separate and closed.

## Frozen original V2 invariants

The audit pins the unchanged candidate artifact SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, failed stability gate and no automatic promotion. It does not change model code, features, weights, scaler, imputer, thresholds, production `.pkl`, schedules, or the preregistered evaluation gate.

No source data, API key, account, API request, Supabase operation, inference, training, target-outcome read, or production write was performed.
