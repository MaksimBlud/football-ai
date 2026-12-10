# PitchAPI free-tier audit — original MARKET_ANCHOR_1X2_V2

Date: 2026-12-10. Decision: **HOLD**. This is a promising free coverage window, not an approved source.

## Why it is worth screening

Official pricing/docs state that Free is €0, needs no card and does not expire; it allows 15,000 requests/day and 600/min across 77 leagues and all data endpoints. For European competitions the current and previous seasons are 2025/26 and 2026/27. Older archive, bulk exports, webhooks and live streaming are paid. This window could supply the two seasons needed for current rolling inputs without a paid plan.

Official evidence:
- [Pricing](https://pitchapi.dev/pricing)
- [Free tier](https://pitchapi.dev/free-football-api)
- [Leagues/season access](https://pitchapi.dev/docs/leagues)
- [Match summary/stats](https://pitchapi.dev/docs/matches)
- [Events](https://pitchapi.dev/docs/events)
- [OpenAPI 3.1](https://pitchapi.dev/openapi.json)
- [Terms](https://pitchapi.dev/terms)
- [Data origin](https://pitchapi.dev/about)

## Frozen 19-feature mapping

The original order is recorded in the JSON manifest and tested unchanged. Match listings expose teams, score, status and UTC kickoff. However, the documented `status=played` filter means a match has kicked off, not necessarily that it has finished. `MatchSummary.status` is an unconstrained nullable string; final-status values are not enumerated, and non-null scores may still be live. Points and goals are therefore only potential inputs pending confirmation of final-status and full-time-score semantics.

The events page documents `yellowcard` and `redcard` with `team_id`; redcard includes a straight red or second yellow. It does not specify whether a second-yellow dismissal also emits a separate yellowcard event, so the frozen yellow/red convention is not matched.

The match-stats endpoint returns generic periods/groups/items. OpenAPI defines `key`, `title`, `home`, `away` and `format_type`, but does not enumerate a required corners key or guarantee one for every match. All six corner inputs remain unverified. Per-fixture completeness and team-identity parity are also unverified. Thus all 19 inputs are **not** confirmed.

## Rights and provenance blockers

The terms (updated 2026-11-29) permit commercial products, research, publishing and redistribution of returned data. The same terms expressly say PitchAPI claims no ownership over third-party competition data and grants no exclusive rights. The About page says matches come from a competition event feed but does not name upstream suppliers or document sublicensing. This does not establish upstream rights for raw retention and the intended public prediction-site use. The provider also says it is not a licensed feed for broadcast or betting integration; this project authorizes no betting use.

Docs expose `fetched_at` for live snapshots, not per-record first-observed or correction timestamps for historical statistics. A future collector could prove project custody before a later quote by privately persisting exact response bytes, UTC receipt time, endpoint/parameters, response status/headers, byte length and SHA-256. That would not prove when the provider first published or corrected each field.

## Required before integration

1. Written clarification of upstream event-feed suppliers and rights for research, model-derived features, raw retention and the intended public prediction site.
2. Confirmation of final-status values and settled full-time-score semantics.
3. Exact corner stat keys and home/away meanings.
4. Second-yellow counting rules and parity with the original Football-Data card convention.
5. An authorized free-key-only Serie A 2025/26 + 2026/27 sample; private raw-byte capture with receipt time/SHA before parsing; then fixture, completeness, null-vs-zero and source-before-quote validation.
6. Exact 19-feature regression parity against the frozen original builder before any shadow inference.

## Safety invariants

- Frozen candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 20×2 weights; `active_lambda=0`; `shadow_lambda=1`.
- No refit, threshold/feature/weight/scaler/imputer change, production `.pkl` change, promotion or betting action.
- No account/key, API request, download, paid plan, The Odds API call, Supabase operation or protected target-outcome read was performed.
- The 30-primary-completed-event gate remains closed. HUMAN-MERGE only; no main or schedule change.

Offline tests validate only this audit record. They do not qualify PitchAPI for integration, prove completeness or show that V2 beats the market.
