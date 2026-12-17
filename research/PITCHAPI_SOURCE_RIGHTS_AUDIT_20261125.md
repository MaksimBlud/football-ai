# Original MARKET_ANCHOR_1X2_V2 — PitchAPI source-rights and field-coverage audit

**Original review:** 2026-11-25 UTC  
**Superseding official review:** 2026-12-05 05:56 UTC  
**Decision:** **HOLD — provider terms are now publicly permissive, but upstream rights and exact frozen-feature parity remain unverified.**  
**Scope:** official PitchAPI terms, pricing, Serie A page, REST documentation, OpenAPI and official MCP documentation only. No account or API key was created; no API or odds endpoint was called; no response, match payload or dataset was downloaded; no Supabase access or protected-outcome read occurred.

## Executive finding

PitchAPI is now a stronger *research-only source candidate* than the 2026-11-28 audit recorded:

- The official Terms of Use, last updated 2026-11-29, say the API may be used for commercial products, internal tools, research, publishing and redistribution, with no field-of-use or derivative-work restriction.
- The official Serie A page identifies Serie A 2026/2027 as current and lists six seasons in the archive.
- The Free REST plan covers the current season and the previous season (2026/2027 and 2025/2026 for Serie A), all 77 leagues and every data endpoint, with 15,000 requests/day, 600 requests/minute and 60 live-snapshot requests/minute. The older archive back to 2021 is Pro; it is not part of the Free entitlement.
- Official documentation now confirms that match-level team statistics include corners and cards at a high level. The match-statistics endpoint returns team totals per half and for the full match; values are display strings accompanied by `format_type`.

These updates supersede the earlier claims that no official service Terms were located and that corners were not mentioned anywhere in the official documentation.

**Decision remains HOLD.** The Terms expressly say PitchAPI does not claim ownership of third-party competition data and that nothing grants exclusive rights to that data. The upstream provider identities and their rights are not disclosed. The public docs also do not publish stable exact statistic keys/definitions or per-fixture Serie A 2026/27 completeness. Therefore the permissive PitchAPI terms alone do not establish the upstream rights chain or prove the unchanged 19-feature vector is complete and semantically equivalent to the frozen training source.

## Superseding official evidence — 2026-12-17

**Rechecked:** official Terms, pricing, API reference, Matches API, Events API, OpenAPI 3.1 and changelog on 2026-12-17. Documentation only: no account/key, API call, response download, Supabase access, feature calculation or inference.

### What changed or was reconfirmed

- The Terms page now reports **Last updated: 11 December 2026**. It permits research, internal tools, commercial products, publishing and redistribution of returned API data, but still says PitchAPI claims no ownership of third-party competition data. Upstream identities and licences remain undisclosed.
- The Free REST plan still covers all 77 leagues and endpoints for the current and previous season (Serie A 2026/27 and 2025/26), with 15,000 requests/day and 600 requests/minute. The archive before those seasons is Pro; bulk exports are Data-plan functionality.
- The current OpenAPI 3.1 `MatchStats` response is a list of periods and generic `MatchStatItem` values. `key` and `title` are unconstrained strings; there is no enum or published stable key catalogue. The OpenAPI contains no literal corner field name. The Events schema's `event_type` is also an unconstrained string; the Events documentation enumerates goals, yellow/red cards, substitutions and penalties, not corner events.
- The frozen V2 candidate requires **six corner-derived inputs**: `diff_corners_for_5`, `diff_corners_for_10`, `diff_corners_against_5`, `diff_corners_against_10`, `diff_corners_for_venue5` and `diff_corners_against_venue5`. High-level claims that match statistics include corners do not establish the exact REST keys, counting definitions, home/away semantics or fixture-level completeness needed to reproduce these inputs unchanged.
- The documented `fetched_at`/freshness fields belong to live snapshots. Export `updated_at` is a change signal for Data-plan incremental exports, not a historical per-match first-observed or per-field correction receipt. The public docs still do not provide historical first-observed or correction timestamps for stored match statistics.

### Binding decision

**HOLD — no integration.** The current and previous seasons may be enough in principle for prospective lagged inputs without refitting the frozen candidate, but exact 19-feature parity is not documented, upstream rights are not cleared, and no project-side immutable capture has been authorized or implemented. A future local capture could prove that the exact response bytes were received before a later quote only if receipt UTC, fixture/endpoint identity, workflow run/commit and SHA-256 are persisted before quote access and kickoff. It would not prove the provider's upstream first-observed time or correction history.

No API key, account, API request, data download, source archive, Supabase operation, protected 2026/27 outcome read, feature calculation, inference, refit, production change or schedule change was performed. Keep the existing default-deny V2 hold in force.

## Superseding official evidence — 2026-12-05

Official pages reviewed:

- Terms of Use (last updated 2026-11-29): https://pitchapi.dev/terms
- Pricing and plan limits: https://pitchapi.dev/pricing
- API reference / plans: https://pitchapi.dev/docs
- Serie A (Italy) coverage: https://pitchapi.dev/leagues/serie-a-italy
- Match/team statistics endpoint: https://pitchapi.dev/docs/matches
- Official MCP tool catalogue (field-family description): https://pitchapi.dev/docs/mcp
- OpenAPI 3.1 schema: https://pitchapi.dev/openapi.json
- Python SDK metadata: https://pypi.org/project/pitchapi/

### Provider terms

The current Terms say the provider permits use for commercial products, internal tools, research, publishing and redistribution, with no field-of-use restriction and no restriction on derivative works. This is materially more permissive than the earlier pricing-only evidence.

The same Terms say the provider compiles and derives the data itself, but does **not** claim ownership of third-party competition data that may be included. It imposes no restrictions of its own on use of returned data, but this is not a representation that all underlying competition/event data is licensed for every downstream use. The provider does not identify those upstream providers or publish their licences in the reviewed pages.

The pricing page positions Free for side projects, research and evaluation, and Pro (€4.99/month) for products and daily pipelines. The Terms are broader than that plan-positioning language; no commercial production use is proposed here. This audit considers only a possible personal/research-only Free REST use, subject to upstream rights and explicit owner authorization.

### Free season depth and request limits

For Serie A, the official league page says the current season is 2026/2027 and lists six seasons in the catalogue. The general plan documentation says Free reads only the current season and the one before it; older seasons require Pro. Therefore:

- Free Serie A seasons: 2026/2027 and 2025/2026.
- Pro archive: back to 2021.
- Free quota: 15,000 requests/day; 600 requests/minute sustained; 60 requests/minute for the live snapshot.
- The REST data endpoints are available to a Free key. The separate MCP server is Pro/Data and is not required or proposed.

The Free plan does **not** provide the full 2016/17–2025/26 historical window used to fit the frozen candidate. That does not by itself prevent prospective lagged-feature calculation from recent Serie A history, but it does prevent a full historical replay from this Free plan. The frozen candidate must not be refit or reconstructed from a shorter history.

### Match statistics and frozen-feature families

The official Serie A page documents a match/team statistics endpoint. The official MCP documentation describes the match box score as including possession, shots, corners, fouls, cards and duels. The REST match-statistics documentation says values are returned per half and for the full match as display strings, with `format_type` describing parsing.

The official match summary exposes the score and match status; the event documentation exposes yellow-card and red-card events. This establishes high-level availability of the statistic families relevant to the frozen candidate, including corners. It does **not** establish:

- a stable, explicitly enumerated REST key for each required corner/yellow/red field;
- exact provider definitions and counting conventions matching the original Football-Data feature builder;
- non-null coverage for every required field on every Serie A 2026/27 fixture;
- the same completeness for the prior-season fixtures needed to seed rolling 5/10-match history.

Do not infer missing values as zero, substitute a different statistic, change the 19-feature order, or mix providers to fill missing fields.

### Source-before-quote and immutable capture

The provider says finished matches are added within a few hours of the final whistle. The API exposes UTC match times and a live-snapshot freshness block, but the reviewed docs do not publish a historical per-match first-observed timestamp or a per-field correction timestamp for stored match statistics.

A local, immutable capture could still establish the required project-side chronology: exact response bytes, local receipt time in UTC, source endpoint/fixture identity, workflow completion time and SHA-256 must all be recorded before any later saved quote is read. That would prove the project possessed the exact source snapshot before the quote; it would not prove when the provider first received the upstream data or whether the provider later corrected it. This capture design has **not** been implemented or authorized.

## Superseding official evidence — 2026-12-08

Additional official pages reviewed:

- Terms: https://pitchapi.dev/terms (last updated 2026-11-29).
- Compare / licensing scope: https://pitchapi.dev/compare.
- Free plan: https://pitchapi.dev/free-football-api.
- Match statistics REST documentation: https://pitchapi.dev/docs/matches.
- OpenAPI 3.1 schema: https://pitchapi.dev/openapi.json.

### Data-use scope and licensed-feed limitation

The Terms still permit commercial products, internal tools, research, publishing and redistribution of API responses. However, the same Terms expressly disclaim ownership of third-party competition data and do not identify upstream providers or their licences. The provider's own comparison page separately states that PitchAPI is **not a licensed feed for broadcast or betting integration** and does not resell another party's proprietary dataset. This does not negate the provider's general API-use terms, but it means those terms are not proof that the underlying competition/event data is cleared for every downstream use. For this project, upstream rights remain a hard HOLD; no betting integration is proposed or authorized.

### Exact REST schema finding

The official REST docs describe `GET /v1/matches/{id}/stats` as team totals per half and for the full match, with display-string values and a `format_type`. The OpenAPI schema contains a `MatchStats` response shape, but each `MatchStatItem.key` and `title` is an unconstrained string: no enum or documented stable key catalogue is supplied. The OpenAPI document contains no literal `corner` field name. Thus the existence of a generic team-statistics response is documented, but exact corner/yellow/red key names, counting definitions and semantic parity with the frozen feature builder are not established. Do not infer key names from labels or silently map a different statistic.

### Free-tier scope and capture chronology

The official Free REST plan remains non-expiring and no-card, with 15,000 requests/day across the current and previous season (Serie A 2026/2027 and 2025/2026). It does not include the older archive, bulk exports, webhooks or live push. This may be enough in volume for a narrowly bounded prospective capture, but it does not reproduce the full historical window used to fit the frozen candidate.

The provider's public docs still do not supply a historical per-match first-observed timestamp or per-field correction history for stored team statistics. An immutable local archive could prove project-side source-before-quote only if exact response bytes, fixture/endpoint identity, receipt UTC, workflow commit/run identity and SHA-256 were captured before the later quote read and kickoff. That mechanism has not been authorized or implemented, and it would not prove when the upstream provider first received or corrected a statistic.

**Decision remains HOLD:** upstream rights are not established; exact statistic keys/definitions and per-fixture Serie A completeness are unverified; source-before-quote is not yet proven. No API key, account, API request, data download, feature calculation or inference is authorized.

## Frozen 19-feature compatibility

The original candidate remains unchanged and requires 19 ordered inputs, including six corner-derived features:

- `diff_corners_for_5`
- `diff_corners_for_10`
- `diff_corners_against_5`
- `diff_corners_against_10`
- `diff_corners_for_venue5`
- `diff_corners_against_venue5`

The provider's current docs now mention corners and cards in team match statistics, so the earlier blanket statement that corners were undocumented is superseded. However, the docs do not enumerate stable keys or definitions and do not publish per-fixture completeness. Exact frozen 19-feature parity therefore remains **unverified**.

No feature calculation, adapter, inference or source capture is authorized by this audit.

## Requirements before reconsideration

1. Obtain written evidence identifying the upstream data providers and confirming the relevant upstream rights for private raw-response retention and internal research/model inference.
2. Confirm the Free plan's permitted scope for the intended personal/research workflow; do not infer a production/daily-pipeline entitlement from the broad Terms alone.
3. Obtain a real, owner-authorized Free REST response before any adapter is approved, then verify exact stable statistic keys, numeric parsing, definitions and home/away orientation against the original feature builder.
4. Establish per-fixture/per-field completeness and missingness for Serie A 2025/2026 and 2026/2027 without changing the frozen feature contract.
5. Implement an immutable local source archive with response bytes, endpoint, provider fixture ID, canonical fixture identity, source receipt UTC, workflow run/commit identity and SHA-256. Prove this archive is completed before each quote read and before kickoff.
6. Keep the existing root live-access hold in force until provider rights, private storage and owner authorization are all satisfied.

Until these requirements are independently established, keep PitchAPI at HOLD. Do not create an account, request a key, call the API, fetch odds, download data, calculate V2 features or run inference from PitchAPI.

## Frozen V2 invariants

The original candidate remains unchanged: SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 19 ordered features, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, historical stability gate FAILED, prospective evaluation gate CLOSED. This audit does not alter model code, features, weights, thresholds, production artifacts or the 30-event gate.

## Actions not performed

- No PitchAPI account or API key.
- No PitchAPI API request, odds request, source response or data download.
- No Supabase access, writes or DDL for this source audit.
- No protected 2026/27 outcome reads.
- No feature calculation, inference, refit or model evaluation.
- No production `.pkl` changes, merge, main update, promotion, schedule change or other-agent setting change.
