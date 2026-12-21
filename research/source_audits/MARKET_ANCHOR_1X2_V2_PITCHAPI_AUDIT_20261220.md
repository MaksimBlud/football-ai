# PitchAPI — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review date:** 2026-12-20 UTC  
**Decision:** `HOLD_UPSTREAM_RIGHTS_AND_FEATURE_PARITY_UNVERIFIED`  
**Scope:** public provider documentation, pricing, OpenAPI schema and terms only. No account, API key, API request, sample response, match row, dataset download or provider contact was used.

## Why this candidate is worth screening

PitchAPI is a newly discovered free-tier candidate with materially better documented Serie A season coverage than the previously screened free APIs:

- Free tier: €0, no card, 15,000 requests/day, 600/minute.
- The free tier reaches all 77 listed competitions and all 44 REST endpoints.
- The free season window is the current and previous season. For the December 2026 review this is 2026/27 and 2025/26.
- The public Serie A page lists both 2025/26 and 2026/27 and describes 2,281 matches across six seasons (2021/22–2026/27). **The older seasons are not free**; the free entitlement is only the current and previous season.

This is a plausible *current-form input* candidate, not a replacement for the frozen training artifact. The original feature builder uses 5-match, 10-match and venue-specific 5-match rolling summaries, with a history deque capped at 30 matches. Two complete recent Serie A seasons may be enough for many returning clubs' inference windows, but this has not been tested for every club or promoted-team cold starts. No training/refit or feature calculation was performed.

## Potential feature coverage — not yet proven

The unchanged original feature builder consumes:
- match date and home/away team identity;
- full-time home/away goals and result (points are derived from the score);
- home/away corners;
- home/away yellow cards;
- home/away red cards.

The PitchAPI documentation describes:
- match summaries with team identity, kickoff, status and home/away scores;
- a team-level match-stat endpoint;
- a Serie A box score with team totals including shots, corners, fouls and cards.

However, the public OpenAPI schema for `MatchStatItem` exposes only generic `key`, `title`, `home`, `away` and `format_type` fields. It does **not** enumerate the exact keys or guarantee per-match availability for corners, yellow cards and red cards. Therefore exact mapping to the existing frozen V2 source columns (`HC`, `AC`, `HY`, `AY`, `HR`, `AR`) is **unverified**. Do not write an adapter or calculate V2 features until a documented sample/schema or an explicitly authorized free-tier read establishes exact field names, units, null semantics and coverage.

## Point-in-time provenance and SHA

PitchAPI documents match-level records and an `updated_at` field on export rows, but the public `MatchStatItem` schema does not expose a per-field first-observed timestamp, source-publication timestamp or immutable correction history. A local receipt timestamp plus SHA-256 of the exact response bytes could prove that *our captured response* existed before a later bookmaker quote; it would not prove when the upstream source first published each field.

If the source is later cleared and an API read is explicitly authorized, the minimum research-only receipt must preserve:
- exact provider match ID and canonical fixture identity;
- exact raw response bytes in a private, access-controlled store (never a public GitHub artifact);
- local `source_received_at_utc`, response SHA-256 and schema/version metadata;
- the exact pre-match quote receipt timestamp and quote-response SHA-256;
- a strict `source_received_at_utc < quote_created_at_utc < kickoff_utc` check.

No API call or source archive was created in this audit.

## Rights and usage boundary

The current PitchAPI Terms (last updated 2026-12-11) grant a limited licence to access, use, store and display Stat/Data returned by the API, including in commercial products, and permit redistribution of returned data. They also say the provider compiles data from third-party competition sources, claims no ownership over those underlying data, and grants no exclusive rights. The public product page says PitchAPI is not a licensed feed for broadcast or betting integration.

For this project:
- no betting, wagering or odds integration is authorized;
- the intended use here is isolated research on the original frozen V2;
- the provider's own terms do not establish the upstream competition-data permissions or the provider's authority to grant all requested downstream uses.

Accordingly the repository source-rights state must remain `authorization=null`. Do not create a key, call the API, capture data, train, infer or publish from this candidate until upstream rights and the exact permitted internal research use are confirmed.

## Decision

**HOLD — promising free current-form candidate, not approved for integration.**

Reconsider only after all of the following are satisfied:
1. written or otherwise authoritative confirmation that the provider may supply the relevant Serie A team statistics for the project's private research use, and that no upstream restriction blocks that use;
2. exact documented response keys and null/zero semantics for goals, corners, yellow cards and red cards;
3. a no-outcome, metadata-only coverage check proving 2025/26 and 2026/27 fixture completeness and team-identity mapping;
4. an owner-authorized free-tier API read, with a private raw-response receipt, SHA-256 and local source-before-quote timestamp;
5. regression parity against the unchanged 19-feature builder, without modifying candidate weights or feature order.

The provider's lack of a licensed betting feed is a hard exclusion for any betting-integrated use. This audit does not authorize such use.

## Other candidate screened

Statpad's free REST plan includes Serie A and versioned correction journals, but its own Serie A page says collection began in November 2026 and it does not backfill earlier matches. That leaves no 2025/26 Serie A match-level history in its archive, so it cannot independently provide the prior-season rolling inputs needed for the current V2 cohort. It is not a replacement source under the current requirements.

## Frozen-model and safety invariants

- Model: `MARKET_ANCHOR_1X2_V2` only.
- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 20×2 weights.
- `active_lambda=0`; `shadow_residual_lambda=1`.
- Historical stability gate remains FAILED; automatic promotion remains false.
- No changes to the candidate, weights, feature order, scaler/imputer, production `.pkl`, Supabase, schedules, other agents or main.
- No paid request, The Odds API request, cron, outcome read, model inference, training/refit, threshold tuning or bet.

## Official documentation reviewed

- https://pitchapi.dev/pricing
- https://pitchapi.dev/free-football-api
- https://pitchapi.dev/leagues/serie-a-italy
- https://pitchapi.dev/docs/matches
- https://pitchapi.dev/docs/metrics
- https://pitchapi.dev/docs/mcp
- https://pitchapi.dev/openapi.json
- https://pitchapi.dev/terms
- https://statpad.dev/serie-a-api/
- https://statpad.dev/docs/coverage
- https://statpad.dev/terms/
