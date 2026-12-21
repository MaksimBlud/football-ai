# SportAPI.ai — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-21 UTC  
**Decision:** `HOLD_MISSING_CORNERS_AND_POINT_IN_TIME_RIGHTS_EVIDENCE`  
**Scope:** official public football API, pricing and terms pages only. No account, API key, endpoint request, sample, match row, download, Supabase access, model inference, training or outcome read was performed.

## Potential relevance

SportAPI.ai advertises a free plan with 1,000 requests/day and 7,000/month, one API key, all endpoints and all leagues. Its coverage page lists Serie A among 147 leagues/cups. The documentation describes fixtures/results, standings, match events, lineups and per-match team statistics.

This is a more relevant free-tier candidate than providers whose free plans exclude match-level statistics.

## Frozen V2 feature coverage: incomplete

The original V2 candidate has 19 fixed features. SportAPI's documented team-match-stat fields are shots, shots on target, fouls, passes, pass accuracy, tackles and saves; the page also lists yellow cards. Match events include goals, assists, yellow/red cards and substitutions. Fixtures/results and standings provide match scores and points context.

However, the reviewed official documentation does **not** list corners in the team match-stat endpoint or match-event endpoint. The original V2 contract contains six corner-derived features:

- `diff_corners_for_5`
- `diff_corners_for_10`
- `diff_corners_against_5`
- `diff_corners_against_10`
- `diff_corners_for_venue5`
- `diff_corners_against_venue5`

Those features cannot be fabricated, imputed as zero, replaced by shots, or removed without changing the frozen contract. A separate corners provider would require its own rights, event identity, timestamp and source-before-quote proof. Therefore this provider alone cannot produce the original 19-feature vector.

The vendor also says detailed coverage depends on the underlying source and that some competitions may have only score/status/goals. The public page lists Serie A but does not publish a per-season/per-field completeness matrix proving full 2026/27 Serie A match-stat coverage.

## Rights

The official Terms of Use (last updated 2026-11-27) permit use of data in the user's own websites, apps, analysis and products. They prohibit reselling, sublicensing or redistributing raw data as a competing feed/API.

The terms say the provider collects sports data from public sources, but do not identify a per-field upstream rights chain or explicitly address AI model training. The service is not affiliated with or endorsed by leagues/clubs, and the terms provide no warranty of data accuracy or completeness.

This is not sufficient to conclude that all underlying match statistics are cleared for this project's long-term archive and model-training use. No legal inference is made beyond the published terms.

## Point-in-time provenance

The API page says live scores refresh every minute and lineups/cards/player statistics may be added within about an hour after the final whistle. The reviewed documentation does not establish immutable per-match/per-field first-seen timestamps, a correction history, or a source-issued snapshot receipt for the required statistics.

A local retrieval timestamp and SHA could prove when this project captured a response, but would not by itself prove when each provider field first became available or whether it was later corrected. A separate source-before-quote contract and historical completeness test would be required.

## Decision and permitted next step

`HOLD_MISSING_CORNERS_AND_POINT_IN_TIME_RIGHTS_EVIDENCE`

- Do not integrate or call the API for this project in this audit.
- Do not create an account or API key in this run.
- Do not pay for a plan or request a paid trial.
- Do not substitute any field, alter the 19-feature contract, or use imputation to conceal missing corners.
- Reconsider only if the provider documents the required corners fields, Serie A season-level completeness, point-in-time/correction provenance and sufficient rights for the intended archive/model use.

The advertised free quota is a potentially useful operational limit, but does not solve the feature or provenance blockers.

## Sources

1. Official football API coverage and field documentation: https://sportapi.ai/football-api
2. Official pricing and plan limits: https://sportapi.ai/pricing
3. Official Terms of Use (last updated 2026-11-27): https://sportapi.ai/terms

## Frozen V2 invariants checked

- Candidate artifact SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
- Original ordered features: 19.
- Weight matrix: 20 x 2.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains failed.
- Automatic promotion and betting remain disabled.

This is a documentation-only negative source audit, not a model experiment or evidence about V2 predictive quality.

No candidate, protocol, production `.pkl`, feature definition, weight, lambda, threshold, schedule, main branch, other agent, Supabase object or protected 2026/27 outcome was changed or accessed.
