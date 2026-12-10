# FootyStats API — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review time:** 2026-12-10 03:56 UTC  
**Decision:** `HOLD_NO_FREE_CURRENT_SERIE_A_ACCESS_AND_NO_PROJECT_SUBSCRIPTION`  
**Scope:** official API overview, match schema, FAQ, and terms only. No account/key was created; no API call or data-row inspection was performed.

## Potential technical fit

The official `/league-matches` endpoint documents match IDs, kickoff timestamps, completion statuses, goals, corners, yellow/red cards, shots, shots on target, shots off target, fouls, possession and 1X2 odds. It documents status values `complete`, `suspended`, `canceled`, and `incomplete`. Its `max_time` parameter is described as an as-of cutoff for league/team statistics.

This is a plausible raw-stat schema for some ingredients of the unchanged V2 19-feature vector. It is not proof of complete Serie A coverage or exact parity with the original feature builder. The FAQ explicitly says data availability varies by league. The docs reviewed do not identify per-record first-observed timestamps or correction/revision timestamps. A client-side receipt time and response SHA could prove custody before a later quote, but cannot independently establish upstream first-publication or correction chronology.

The FAQ says match statistics are usually available within about 20 minutes after full-time. This is a provider estimate, not a per-record completeness guarantee.

## Free-tier and price gate

The official API overview describes the Free package as:
- Premier League only, old seasons;
- 180 requests/hour;
- limited API endpoints.

The current 2026/27 Serie A competition is not included in that Free package. The published Hobby package is £29.99/month, includes up to 50 leagues and 1,800 requests/hour. No project subscription or fresh paid-use authorization exists, so the paid path is not available for this task.

The public example key is described as a way to test several endpoints without an account. It is not documented as ongoing free Serie A access. No example-key request was made.

## API terms and storage

The API FAQ states that customers may store API data in their own database, retain data after subscription cancellation, and use API data with ChatGPT, AI/ML models and prediction systems. It prohibits resale or redistribution of raw API data. The separate website terms prohibit automated scraping of the website but expressly exclude the API service from that site-scraping prohibition.

This distinction is important: the API terms are potentially compatible with model research for an authorized API subscriber, but they do not grant current Serie A access on the Free package, do not authorize a public raw-data artifact, and do not supply a project subscription or key. Any future API use would require the relevant paid plan or explicit provider authorization, private storage, and a separate point-in-time provenance test.

## Decision

Keep FootyStats on HOLD for this project. It is not a free current-season Serie A source. Do not use the example key as a workaround, create an account, make API requests, subscribe, or archive raw API data publicly.

Before reconsideration, independently establish:
1. an owner-authorized plan that includes Serie A 2026/27;
2. API credentials and usage scope issued for this project;
3. private storage that prevents raw-data redistribution;
4. per-fixture completeness and exact parity with the frozen original 19-feature builder;
5. reliable source receipt timestamps, response SHA-256, and source-before-quote evidence;
6. correction/revision semantics or a documented limitation that the frozen protocol can tolerate without backfilling.

No frozen candidate, feature, weight, scaler, imputer, lambda, evaluation gate, production artifact, workflow schedule, or main branch was changed.

## Official documentation reviewed

- [API overview and Free/Hobby package comparison](https://footystats.org/api)
- [League Matches endpoint and documented match fields](https://footystats.org/api/documentations/match-schedule-and-stats)
- [API FAQ — data coverage, storage, AI use and raw redistribution](https://footystats.org/api/documentations/faq)
- [Terms and Conditions — API exception to site scraping restrictions](https://footystats.org/terms-and-conditions)
