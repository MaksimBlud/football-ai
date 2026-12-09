# OpenScores source-rights and feature-surface audit for original MARKET_ANCHOR_1X2_V2

**Audit date:** 2026-12-09 UTC  
**Decision:** `HOLD_UPSTREAM_RIGHTS_AND_INFERENCE_SCOPE_UNCLEAR`  
**Scope:** public documentation only. No account, API key, API request, source download, database access, feature calculation, or inference.

## Official documentation reviewed

- Terms of Service (last updated 2026-06-12): https://openscores.ai/terms
- FAQ: https://openscores.ai/faq
- API/MCP documentation (last updated 2026-06-12): https://openscores.ai/docs
- Changelog (last updated 2026-06-12): https://openscores.ai/changelog
- Privacy: https://openscores.ai/privacy
- Examples: https://openscores.ai/examples

## Potential technical fit

OpenScores documents a free read-only REST/MCP service, requiring signup and an API key. Its FAQ states default limits of 60 calls/minute and 2,000 calls/hour per key, subject to change. The documented competition surface includes the top five European leagues. Nine read-only tools cover leagues, seasons, fixtures, fixture detail, standings, teams and players.

The documentation describes `get_fixture` as returning a score, lineups, an event timeline and statistics. The service FAQ describes daily ingestion and explicitly says it does not currently broadcast minute-by-minute live events. The changelog describes an initial daily top-five ingest and a multi-source ingest path using Sofascore and Flashscore with cross-source deduplication.

This is a plausible technical candidate for collecting already-finished prior-match statistics and deriving the unchanged V2 rolling inputs for a later fixture. It is **not** evidence that all 19 original V2 fields are returned with matching definitions, that every Serie A 2026/27 fixture has complete statistics, or that the historical last-5/last-10/venue-5 windows can be reconstructed. The public docs reviewed do not specify a historical statistics retention window or per-fixture completeness guarantees. Current 2026/27 freshness was not independently verified.

## Rights and provenance blockers

The Terms say the API may be used in a user's own work, apps and sites, including commercial use, and that responses may be cached or transformed. They prohibit reselling or redistributing raw data as a dataset or competing API. The service is described as ingesting from public sources and disclaims warranties about accuracy, completeness and availability.

However, the public materials reviewed do not establish:

1. upstream rights or licence scope for the underlying match statistics;
2. field-level attribution identifying which upstream provider supplied each statistic;
3. a per-field first-observed timestamp or correction history;
4. explicit model-training or frozen-inference rights for the underlying third-party data;
5. an explicit indefinite raw-response retention right after a source item is corrected or removed.

The changelog names Sofascore and Flashscore as ingest sources, but does not bind individual fields or match records to an upstream source or licence. The Terms' permission to cache/transform OpenScores responses is positive evidence about the API operator's own terms, but it does not independently establish the upstream rights chain or historical provenance needed for this project.

## Source-before-quote contract

If rights and feature coverage are later established, a private project-side archive could record exact raw response bytes, canonical fixture identity, API endpoint/version, local `source_receipt_utc`, and SHA-256. Each later market observation would require:

`source_receipt_utc < quote_snapshot_utc < kickoff_utc`

This proves that the project possessed the exact archived response before the quote and kickoff. It does **not** prove when an upstream provider first observed or corrected a field. The reviewed OpenScores documentation does not currently expose those upstream timestamps.

No such archive or gate was created in this audit.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Original 19 features and original weights remain unchanged.
- `active_lambda=0` remains the market; `shadow_lambda=1` remains research-only.
- No feature substitution, new imputation, threshold tuning, refit, production artifact change, promotion or betting is permitted.
- The prospective target-outcome gate remains separate from the feature-input gate.

## Reconsideration requirements

Reconsider only after written confirmation of upstream data rights and the intended private raw retention/model-inference scope, plus a no-download schema/coverage review establishing exact original 19-feature semantics and per-fixture historical completeness. Then, and only then, can a separate source-before-quote capture design be proposed for approval.

**Until then: HOLD / no integration.**

## Safety record

Zero API calls, zero account/API-key creation, zero source downloads, zero raw-response archives, zero Supabase access or writes, zero feature calculations, zero inference, zero protected outcome reads, zero training/refit, zero production artifact changes, zero schedule changes and zero main-branch mutation.


## Additional upstream-rights review (2026-12-09)

OpenScores' own changelog names Sofascore and Flashscore in its multi-source ingest path. Their official public terms introduce a material additional rights blocker:

- **Sofascore official Terms:** https://www.sofascore.com/de/terms-and-conditions — the reviewed terms describe platform use as personal only, restrict commercial use, protect database content, and prohibit extraction/re-use of a substantial part or automated scraping/aggregation/reproduction without express consent.
- **Flashscore/Livesport official Terms:** https://www.livesport.eu/terms-of-use/en — the reviewed terms describe application information as personal use only, protect database content, and prohibit substantial database extraction/re-use and automated requests/scraping/recreation without express consent.

This does not establish that OpenScores lacks a private upstream agreement. It establishes that the public OpenScores materials reviewed do **not disclose a licence, consent or sublicensing chain from the named upstream sources** that would clear the intended use here. OpenScores' own permission for commercial use and caching its API responses cannot, by itself, prove that all upstream database rights have been cleared.

Therefore the source remains HOLD. No scraping or direct requests to Sofascore/Flashscore were made, no OpenScores API call was made, and no response bytes were downloaded. Reconsider only after OpenScores supplies written confirmation of its upstream rights for the relevant statistics, commercial internal inference use, and the intended private raw retention period.
