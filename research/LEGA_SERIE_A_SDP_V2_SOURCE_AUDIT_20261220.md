# Lega Serie A SDP reverse-engineered API — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-20 UTC  
**Decision:** `HOLD_OFFICIAL_DATA_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED`  
**Scope:** public official Lega Serie A rights documents and a third-party repository's API documentation, repository licence, and README only.

## Executive decision

The Lega Serie A website's SDP JSON API appears publicly reachable without authentication according to a third-party reverse-engineering note. That is not evidence of permission to automate access, retain the returned statistics, or use them for model inference/training.

The official Lega Serie A Media Rights General Terms and Conditions (released 2023-08-02) state that, absent a separate written agreement, official data related to competitions, matches, clubs and players may only be exploited in the context and for the purposes of the licensed Rights and in combination with the Signal. The same clause says Lega Serie A reserves the right to commercialise all types of match/competition data, including metadata, data feeds and statistics, through specific separate licences.

A separate official Sports Betting and Data Rights agreement identifies “Data, Tracking Data and editorial products” among rights expressly reserved by Lega Serie A. These documents are license agreements, not a standalone public API policy; this audit does not make a legal determination that every response from the public endpoint is covered by them. However, the reviewed public API documentation contains no data licence or provider-issued permission for automated capture, private retention, internal model inference, AI training, or commercial use. The conservative decision is therefore HOLD pending written permission and an identified upstream rights chain.

## Current 2025/26–2026/27 official package evidence

A second official Lega Serie A document, a non-exclusive licence agreement for the 2025/26 and 2026/27 seasons, is directly relevant to the current season. Its reserved-rights section says Lega may create and commercialise any type of data relating to matches, competitions, clubs and players, including metadata, data feeds and statistics, and offers those data to the market separately. The same document describes a “SCOUTING DATA” package as a licensed B2B database containing player, club and event statistics and tactical-camera tracking, restricted to professional clients in the football industry.

This is a specific licence agreement for a licensee, not a public API policy and not proof that every response from the SDP endpoint is covered by that agreement. It nevertheless confirms that current-season Serie A event statistics are treated by Lega as a separately commercialised/licensed data product. No equivalent public licence or permission for the reverse-engineered endpoint was found. The source therefore remains on HOLD.

## What the third-party documentation establishes

The independent repository [football-invincibles](https://github.com/DanielTomaro13/football-invincibles) describes the source as a reverse-engineered, unauthenticated Lega Serie A “SDP” API and says the underlying statistics are Opta.

Its `SERIE_A_API.md` lists:
- competition/season discovery;
- season standings;
- season-level player statistics, paginated by player;
- season matches with team identities, provider scores, status, UTC match date, stadium and matchday.

The documented match endpoint is a fixture/result endpoint. The documented player-statistics endpoint returns player-season statistics. The reviewed documentation does **not** document a per-match team-statistics endpoint with the rolling team inputs required by the original V2 builder.

Some original V2 goal/points inputs might be derived from match scores if lawful, complete, and semantically equivalent match records were available. That does not establish the six corner-derived inputs or the required per-match card inputs. Season-level player aggregates cannot substitute for team match-by-match history without changing the original feature definitions.

The repository README says its Serie A committed snapshots cover 2005/06–2025/26 and are manually rebuilt; it does not document a current 2026/27 match-level team-statistics archive. Its September 2026 status notice says the repository's GitHub Actions refreshes were paused.

## Repository licence is not an API data licence

The third-party repository contains an MIT licence for its software and documentation. That licence is not issued by Lega Serie A or Opta and cannot grant rights to the underlying third-party statistics. The README itself calls the data pipeline's source API reverse-engineered and describes the project as independent.

No public terms for the SDP data API, data-retention licence, upstream Opta sublicensing evidence, or provider-issued permission for the intended V2 uses were found in the reviewed materials.

Unauthenticated HTTP access is a technical property, not an affirmative data-use licence.

## Source-before-quote and SHA

The reviewed API note does not document:
- per-match or per-field first-observed timestamps;
- immutable source revisions or correction history;
- a durable receipt that can be linked to a bookmaker quote;
- a provider-issued data SHA or signed source receipt.

A future, separately authorised capture could hash exact response bytes and record a project-side receipt before a quote. That would prove which bytes the project captured and when; it would not itself establish upstream rights or prove when a field first became available upstream.

No API request or data download was made for this audit.

## Binding decision and required evidence

Keep this source on HOLD. Do not call the endpoint, scrape the website, create an account, archive responses, calculate V2 features, or run inference until all of the following are available:

1. Written permission from the responsible provider/rightsholder for automated capture and private raw-response retention.
2. Written permission for internal model inference and any intended AI training or product use.
3. Identified upstream data providers and evidence that the permission covers their statistics.
4. A documented match-level schema with exact parity for every one of the original 19 V2 features, including corner and card definitions.
5. Match/field revision or capture metadata sufficient to build a project-side source receipt strictly before each later quote.
6. A separate offline adapter and regression suite proving parity with the frozen feature builder without changing feature order, definitions, weights, scaler, imputer, candidate or gates.

## Frozen V2 contract and safety record

The original candidate remains:
- candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`;
- 19 ordered features;
- 20×2 weights;
- 3,799 training rows through 2026-06-30;
- `active_lambda=0`;
- `shadow_residual_lambda=1`;
- historical stability gate FAILED;
- prospective target-outcome evaluation gate requires 30 completed primary forecasts and remains CLOSED at 0/30.

No provider request, API key, account, source-data download, Supabase access/write/DDL, protected 2026/27 outcome read, feature calculation, inference, training/refit, threshold tuning, model/weight/lambda/gate change, production `.pkl` change, schedule change, main update, or merge occurred.

This is a documentation-only HOLD audit. It does not authorise the source or change the original model.

## Official and reviewed references

- Lega Serie A, *Media Rights — General Terms and Conditions of the License Agreement*, released 2023-08-02: https://img.legaseriea.it/vimages/64ca8e48/INTERNATIONAL%20MEDIA%20RIGHTS_GENERAL%20TERMS%20AND%20CONDITIONS%20OF%20THE%20LICENSE%20AGREEMENT.pdf (clause 2.2(ii), “Official Data”).
- Lega Serie A, *Sports Betting and Data Rights — General Terms and Conditions of the License Agreement*: https://img.legaseriea.it/vimages/64cd3abd/SPORTS%20BETTING%20AND%20DATA%20RIGHTS_GENERAL%20TERMS%20AND%20CONDITIONS%20OF%20THE%20LICENSE%20AGREEMENT.pdf (clause 3.2(i), reserved “Data, Tracking Data and editorial products”).
- Third-party repository README: https://github.com/DanielTomaro13/football-invincibles
- Third-party reverse-engineered API note: https://github.com/DanielTomaro13/football-invincibles/blob/main/SERIE_A_API.md
- Third-party repository MIT software licence: https://github.com/DanielTomaro13/football-invincibles/blob/main/LICENSE
