# SoccerdataAPI — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-18 UTC  
**Decision:** `HOLD_WRITTEN_PERMISSION_SCHEMA_AND_PROVENANCE_REQUIRED`

## Scope and method

This was a documentation-only review of the public SoccerdataAPI website, its pricing/coverage claims, API documentation, and terms of service. No account or API key was created, no API request or data download was made, and no Supabase data or match outcome was accessed.

The candidate is considered only as a possible free Serie A source for lagged inputs to the unchanged original `MARKET_ANCHOR_1X2_V2` 19-feature contract. This audit does not authorize capture, inference, training, or use of any data.

## Public free-plan claims

The detailed pricing table advertises a $0 plan with 75 requests/day, all leagues and countries, live scores/statistics, and historical data up to seven years, and the FAQ says no card is required. However, the homepage hero simultaneously says plans start at $14/month. This is an internal pricing-page inconsistency; the $0 detailed-plan claim is not evidence of durable new-customer access or rights to automate. These remain marketing-level claims, not verified Serie A match-statistics entitlements or a measured coverage result.

The public API documentation is version 1.0.0 and says it was last updated on 2023-10-10. It documents fixture/match retrieval and example result fields, but the reviewed documentation does not specify a match-statistics response schema proving all fields needed by the frozen 19-feature builder. It does not establish exact Serie A 2026/27 availability, per-match completeness, or historical statistics coverage for the advertised seven-year period.

The homepage and coverage page now state that SoccerdataAPI has moved to StatPal and that existing customers may continue using the legacy API until 2027-01-01. The successor StatPal service has been separately reviewed below; its published terms and pricing do not provide a permanent free, authorized replacement. A service transition shortly before the stated legacy-access date is an additional continuity risk for any proposed daily source archive.

## Rights and automated collection

The published Terms of Service are dated 2023-09-01. They state that:
- systematic retrieval to create or compile a collection/database/directory requires written permission;
- bots and scripts are prohibited under the user obligations;
- databases and other content are treated as proprietary intellectual property;
- copying, aggregating, republishing, distributing, selling, licensing, or commercial exploitation of the intellectual property requires express prior written permission.

No written permission was found for automated capture, private raw-response retention, internal model inference, AI training, or product use. The public terms do not establish upstream rights for individual match-statistic fields. A free-price label does not override these restrictions.

Accordingly, do not create an account/key, automate requests, download or retain match data, or use this source for V2 until the provider supplies written permission covering the intended activities and the successor service's terms are reviewed.

## Source-before-quote and feature compatibility

The website's general statement that live scores update quickly is not a per-record first-observed timestamp. The reviewed documentation does not specify:
- per-match or per-field first-observed times;
- immutable source revisions or a correction history;
- a field-level upstream lineage schedule;
- a durable, immutable receipt that can be joined strictly before each saved bookmaker quote.

A project-side SHA-256 and receipt time could identify bytes lawfully received by the project, but would not prove when a field first became available upstream or whether a later response silently corrected it. Therefore source-before-quote is not established.

The public plan claims all leagues and up to seven years of historical data, but the exact free entitlement for Serie A match statistics and complete parity with all 19 frozen V2 inputs are unverified. No fixture-level or field-level data was accessed to test coverage.

## Successor service — StatPal is not an admissible free replacement

The successor StatPal site advertises a 14-day free trial, but says the card will be charged after the trial unless cancelled. Its pricing page lists a Starter plan at $29/month and an all-sports plan at $129/month, while the page header separately says plans start at $19/month. No permanent $0 plan was found. The site advertises soccer match statistics (including shots, corners and cards) and historical matches, but the exact Serie A entitlement and parity with all 19 frozen V2 inputs remain unverified.

StatPal's Terms of Service (effective/last updated 2025-01-22) prohibit systematic data retrieval without written permission, unauthorized automated systems/scrapers/offline readers, and use of the service/data for a revenue-generating endeavor, commercial purpose, or personal benefit. No written permission was obtained. A trial is not a durable free tier and must not be used as a workaround for the rights restrictions.

Decision for the successor: `HOLD_NO_PERMANENT_FREE_TIER_AND_WRITTEN_PERMISSION_REQUIRED`. Do not register, use the trial, enter payment details, request a key, or make API calls. The public documentation/marketing claims are not evidence of permission or point-in-time provenance.

## Decision and next admissible step

Keep `SOCCERDATAAPI_LEGACY_FREE_TIER` on HOLD. Reconsider only if a provider supplies written permission for automated capture, private retention, internal inference and any intended AI training/product use; offers a durable no-charge Serie A statistics entitlement (not a time-limited trial); documents full parity with the frozen 19 inputs; and provides per-record provenance/revision evidence sufficient for source-before-quote.

If those conditions are ever satisfied, a separate preregistered source adapter must first save exact authorized response bytes, immutable receipt metadata, and SHA-256 before any quote read. The adapter must then prove parity with the original 19-feature builder without changing feature order, weights, scaler, imputer, candidate, or gates.

The original candidate remains `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, with 19 ordered features, 20×2 weights, 3,799 training rows through 2026-06-30, `active_lambda=0`, `shadow_residual_lambda=1`, and the historical stability gate failed. The separate target-outcome evaluation gate remains at 30 completed eligible prospective forecasts; this audit neither reads nor advances it.

## Safety record

No account/key, API request, source-data download, Supabase access/write/DDL, protected 2026/27 target-outcome read, feature calculation, inference, training/refit, threshold tuning, model/weight/lambda/gate change, production `.pkl` change, schedule change, main update, or merge occurred.

## Official sources reviewed

- Homepage and current plan / migration notice: https://www.soccerdataapi.com/
- API documentation (version 1.0.0; last updated 2023-10-10): https://www.soccerdataapi.com/docs/
- Coverage page and migration notice: https://www.soccerdataapi.com/coverage/
- Terms of Service (effective/last updated 2023-09-01): https://www.soccerdataapi.com/terms-of-service/
- StatPal successor homepage, trial and pricing claims: https://statpal.io/
- StatPal Terms of Service (effective/last updated 2025-01-22): https://statpal.io/tos/
- StatPal API quick start: https://statpal.io/quick-start-tutorial/
- StatPal soccer coverage: https://statpal.io/coverage/
