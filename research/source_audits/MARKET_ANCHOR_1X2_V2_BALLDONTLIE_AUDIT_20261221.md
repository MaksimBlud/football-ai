# BALLDONTLIE Serie A API — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-21 UTC  
**Decision:** `HOLD_FREE_TIER_HAS_NO_MATCH_OR_TEAM_MATCH_STATS`  
**Scope:** official public API documentation, tier matrix and terms only. No account, API key, trial, endpoint request, data row, dataset download, Supabase access, model inference, training or outcome read was performed.

## Potential relevance

The official Serie A API documentation advertises data from 2010 to current and supports a free account/API key. This initially looks relevant to the frozen V2 history requirement.

## Free-tier coverage: not sufficient

The official tier matrix states that Free includes teams, rosters, players and standings, but excludes:

- matches;
- match events;
- match lineups;
- player match statistics;
- team match statistics;
- betting odds and player props.

The frozen V2 feature builder needs ordered match-level history to derive rolling 5/10-match and venue-specific 5-match differences in points, goals, corners and cards. A standings snapshot cannot reconstruct that sequence. The Free plan therefore cannot produce the original 19-feature input vector or a valid match-level historical archive.

The documentation lists the missing match and event endpoints under ALL-STAR/GOAT, and team/player match statistics under GOAT. GOAT is advertised at **US$39.99 per month per league**. Its seven-day trial requires a payment method; no trial was started. No paid plan or trial is authorized for this project.

Free tier rate limit is documented as **5 requests/minute**. This limit does not overcome the missing endpoint entitlements.

## Rights

The provider's Terms of Service, last updated 2026-12-20:

- Section 6 permits lawful personal/commercial use of data lawfully obtained, including storage, archiving, derivative works, AI, model training, evaluation and backtesting.
- Section 6 permissions apply only to data available through the user's plan.
- Sections 1 and 11 say the provider aggregates data from third-party sources, is not the original producer or an official/league-authorized feed, and cannot grant permissions on behalf of leagues, teams or other third parties.
- Section 8 provides best-effort data with no guarantee of origin, accuracy, completeness, consistency or suitability.

The vendor's own terms are broad for data it can lawfully license, but do not establish upstream rights for every underlying Serie A match/stat field. That question remains unresolved. This audit does not treat the vendor's AI-use clause as proof of league-level rights.

## Point-in-time provenance

The API documentation says match data is updated in real time for in-progress matches. It provides examples of `updated_at` for injury/odds records and `captured_at` for injury snapshots, but the reviewed match/team-stat documentation does not establish immutable per-match/per-field first-seen receipts, a correction history, or a complete source-before-quote audit trail for the required match statistics.

Even if a future plan exposed the required endpoints, a separately validated point-in-time capture contract would still be required before any V2 use.

## Decision and permitted next step

`HOLD_FREE_TIER_HAS_NO_MATCH_OR_TEAM_MATCH_STATS`

- Do not create an account or API key for this project on the basis of the Free plan.
- Do not start the payment-method-backed trial or subscribe to GOAT.
- Do not integrate, archive, calculate V2 features, or infer from this source.
- Reconsider only if the user separately authorizes paid access and upstream rights/provenance are independently resolved; neither is granted here.

This is a documentation-only negative source audit, not a model experiment and not evidence about V2 predictive quality.

## Sources

1. Official Serie A API tier matrix, endpoint documentation, rate limits and data coverage: https://seriea.balldontlie.io/
2. Official BALLDONTLIE Terms of Service (last updated 2026-12-20), especially Sections 1, 6, 8 and 11: https://www.balldontlie.io/terms

## Frozen V2 invariants checked

- Candidate artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
- Original ordered features: 19.
- Weight matrix: 20 x 2.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains failed.
- No automatic promotion; no betting; research only.

No candidate, protocol, production `.pkl`, feature definition, weight, lambda, threshold, schedule, main branch, other agent, Supabase object or protected 2026/27 outcome was changed or accessed.
