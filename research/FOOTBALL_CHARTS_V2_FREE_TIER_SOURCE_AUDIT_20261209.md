# Football Charts — original MARKET_ANCHOR_1X2_V2 free-tier source audit

**Review time:** 2026-12-31 09:50 UTC  
**Decision:** `HOLD_INSUFFICIENT_FREE_FEATURE_COVERAGE`  
**Scope:** official developer, terms-of-sale and open-dataset documentation only. No account/key, API call, data download, CSV row, Supabase query, feature calculation, inference or target-outcome read.

## Candidate summary

Football Charts is a potentially useful free source for fixtures, results, half-time/full-time scores, goal minutes, league tables and team form. Its free key is documented as 200 requests/day after email confirmation (100 before confirmation), covering the current and previous season. The free tier is for personal analysis, research, learning and private projects, with attribution. Raw API responses and substantial extracts may not be redistributed.

The official API plan page explicitly places **per-match team statistics** (including shots, corners, cards, possession and available xG) on the paid Personal tier, not the free tier. Personal is €19/month. A public app, website, bot or channel used by other people requires the Commercial tier at €39/month, even if the app itself is free. Both paid options are outside the user's authorization.

Official sources:
- [Developer/API coverage and plan comparison](https://www.football-charts.com/developers)
- [Terms of Sale, last updated 29 December 2026](https://www.football-charts.com/terms)
- [Open dataset, CC BY 4.0](https://www.football-charts.com/dataset)
- [Match statistics and league-by-league coverage](https://www.football-charts.com/match-statistics)

## Mapping to the unchanged 19-feature V2 contract

The original candidate is still SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 ordered features and a 20×2 weight matrix.

From free per-match results and scores, up to **9/19** inputs are potentially derivable:
- points difference over 5, 10 and venue-specific 5 matches;
- goals-for and goals-against differences over 5, 10 and venue-specific 5 matches.

The following **10/19** require per-match statistics that the free tier does not provide:
- corners-for and corners-against over 5 and 10 matches;
- yellow cards over 5 and 10 matches;
- red cards over 5 and 10 matches;
- venue-specific corners-for and corners-against over 5 matches.

This is schema-level mapping only. No row-level coverage or feature-builder parity was tested. No partial vector was calculated and no frozen imputer was used to disguise unavailable source fields.

## Current official Serie A statistics coverage — 2026-12-31

The current match-statistics coverage page lists Italy Serie A (`italy1`) match statistics from 2015/16 through **2022/23**, with statistics on 3,959 of 3,960 listed matches. It does not document 2025/26 or 2026/27 per-match Serie A statistics. The paid Personal plan therefore cannot be assumed to provide current-season Serie A inputs merely because it unlocks match-statistics endpoints.

The same page lists 17 per-team fields, including corners, yellow cards and red cards. Across all leagues, the red-card field is present on only 46,309 of 178,378 matches from 2020 onward (about 26%); a null is explicitly “not recorded”, not zero. This reinforces the need for field-level coverage and exact frozen-feature semantics rather than treating a paid-plan label as complete 19-feature coverage.

No API request, account/key creation, data download or row-level coverage inspection was performed. These are published coverage-table claims only.

## Open dataset

The separately published CC BY 4.0 dataset documents 76,991 matches across 92 leagues from February 2023 through July 2026. Its listed columns cover dates, teams, half-time/full-time scores, results and goal minutes. It does **not** document per-match shots, corners or cards, and it does not include 2026/27. It therefore cannot supply the missing ten features or current-season prospective statistics.

## Point-in-time provenance

The API documentation says results/tables are refreshed daily at approximately 06:00 UTC. The reviewed public pages do not document per-record first-observed or correction timestamps, nor a field-level upstream-provider mapping.

A future project-side receipt timestamp plus SHA-256 of a permitted response could prove that the exact response was in project custody before a later quote. That would not by itself establish upstream first-publication/correction history. No response was fetched, no SHA was generated for source data, and no source-before-quote runtime proof exists.

The Terms of Sale were updated on 29 December 2026. They now explicitly allow the free key for personal research/private projects, local storage in the user's own database with no time limit, training private models and combining with other data. They prohibit publishing or sharing raw API responses or substantial extracts and provide no guarantee for third-party source restrictions. This supersedes the earlier 9 November 2026 statement that private-retention duration was unspecified. These general terms do not independently verify upstream rights, per-record first-seen/correction timestamps or source-before-quote runtime provenance. Public apps/sites/bots used by others still require the paid Commercial plan.

## Decision

**HOLD — do not integrate this as the original V2 source.** The free tier cannot provide ten of the frozen nineteen features. The paid tier is not authorized, and the published Serie A match-statistics coverage currently ends at 2022/23 rather than the 2025/26 or 2026/27 seasons needed for current-form capture. The public open dataset is historical results/goal timing only and ends in July 2026. The source may be reconsidered only if a zero-cost, rights-compatible route supplies the missing match-level statistics and permits private source-before-quote archival with verifiable SHA evidence.

## Frozen and safety boundaries

- Original `MARKET_ANCHOR_1X2_V2` only; no legacy XGBoost.
- Original 19 features, 20×2 weights, scaler/imputer and candidate SHA unchanged.
- `active_lambda=0`; `shadow_lambda=1` research-only.
- No paid request, key creation, API call, dataset download or Supabase access.
- No protected 2026/27 target outcomes read; prospective evaluation remains closed until the preregistered 30-primary-completed-event gate.
- No model fit, threshold tuning, promotion, production `.pkl` change, main update or merge.
