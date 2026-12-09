# Football Soccer API free-tier audit for original MARKET_ANCHOR_1X2_V2

Date: 2026-12-09

## Decision

**HOLD — do not integrate yet.** The provider's public terms are unusually clear that models, research, commercial applications and local storage are allowed. However, the free plan cannot backfill the current 2026/27 Serie A history needed by the frozen rolling features, and the documentation is inconsistent about whether match-level statistics are actually available on the free key.

This is an offline public-documentation review only. No account or key was created, no API request or data download was made, and no Supabase operation occurred.

## Potentially useful evidence

- The [terms of service](https://footballsoccerapi.com/terms), updated 2026-10-27, allow using API data in one's own work, applications and commercial sites. They state that match results and context fields are collected, derived and recorded by the provider. They prohibit bulk resale or redistribution of the underlying data.
- The [acceptable-use policy](https://footballsoccerapi.com/acceptable-use), updated 2026-09-05, explicitly permits models, research, commercial products and storing needed data in one's own systems. It prohibits republishing the archive in bulk as a competing feed.
- The [match-detail endpoint](https://footballsoccerapi.com/documentation/match) is labelled Free-key accessible and says each match carries team_figures, including goals context, corners, yellow cards and red cards.
- The [batch guide](https://footballsoccerapi.com/documentation/batch-requests) permits up to 50 match IDs in one request, but each ID still consumes one call.

## Free-tier limits that block current V2 recovery

The live [pricing page](https://footballsoccerapi.com/pricing), checked 2026-12-09, says the Free key provides:

- all competitions, but only yesterday as one whole UTC day;
- 50 calls/day and 60 calls/minute;
- no older seasons, today's fixtures, upcoming fixtures, prices or statistics on the free plan.

The [yesterday-results schema](https://footballsoccerapi.com/documentation/results-yesterday) exposes goals/results, positions, travel and kickoff prices, but does not list team_figures. The dedicated [match-statistics endpoint](https://footballsoccerapi.com/documentation/match-statistics) requires the Archive plan.

There is therefore a documentation conflict: match detail is marked Free and describes team_figures, while pricing says the Free plan has no statistics. We cannot assume the match-detail statistics are returned on the free key without a provider answer or an explicitly authorized test.

More importantly, even if those fields are free on match detail, the free plan only returns yesterday's matches. It cannot backfill the Serie A 2026/27 matches already played since 2026-08-22. The original V2 builder needs per-match results and statistics to reproduce its unchanged 5-match, 10-match and venue-specific rolling features. Starting a new daily archive now would not reconstruct the missing current-season history for existing teams.

## Provenance assessment

The [historical-data guide](https://footballsoccerapi.com/documentation/historical-data) says the archive rebuilds nightly and responses carry data_as_of. This is useful freshness metadata, but the reviewed docs do not provide a per-record first-observed timestamp or correction/version timestamp, nor an upstream field-level source map.

A future local collector could preserve the exact response bytes, received-at time and SHA-256 before any later quote. That would prove when this project possessed the captured snapshot and could support a project-level source-before-quote check for subsequent quotes. It would not prove when the provider first published or last corrected each individual field.

## Frozen V2 invariants

- Candidate SHA-256: a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6
- 19 original features and 20×2 weights unchanged.
- active_lambda=0; shadow_lambda=1.
- No model fit, feature change, threshold change, or promotion.
- The 30-primary-completed-forecast target-outcome gate remains closed.

No Brier/LogLoss result or V2-over-market claim is possible from this source audit.

## Evidence references

- https://footballsoccerapi.com/pricing
- https://footballsoccerapi.com/documentation/match
- https://footballsoccerapi.com/documentation/results-yesterday
- https://footballsoccerapi.com/documentation/match-statistics
- https://footballsoccerapi.com/documentation/batch-requests
- https://footballsoccerapi.com/documentation/historical-data
- https://footballsoccerapi.com/terms
- https://footballsoccerapi.com/acceptable-use

The exact evidence fields and safety declarations are recorded in research/source_rights/footballsoccerapi_free_tier_20261209.json.
