# PitchAPI free-tier audit — original MARKET_ANCHOR_1X2_V2

Initial screen: 2026-12-10. Fresh official-docs review: 2026-12-14. Decision: **HOLD**. This remains a candidate for a controlled sample, not an approved source.

## Current free-plan window

The official documentation currently describes a €0 Free plan with no card and no expiry, 15,000 requests per UTC day and 600 per minute, across 77 leagues and all data endpoints. For European competitions, Free covers the current and previous seasons: 2025/26 and 2026/27. Older seasons and bulk exports are paid. The API requires an `X-API-KEY` on every request.

This window may be useful for current rolling features, but it does **not** provide the six prior seasons required by the frozen historical stability protocol. It cannot replace the original historical training/stability archive. No claim is made that the two-season window is complete for every Serie A club or fixture.

Official evidence:
- [Pricing](https://pitchapi.dev/pricing)
- [Free tier](https://pitchapi.dev/free-football-api)
- [Overview and plans/coverage](https://pitchapi.dev/docs)
- [Leagues/season access](https://pitchapi.dev/docs/leagues)
- [Match summary/stats](https://pitchapi.dev/docs/matches)
- [Events](https://pitchapi.dev/docs/events)
- [OpenAPI 3.1](https://pitchapi.dev/openapi.json)
- [Terms — updated 11 December 2026](https://pitchapi.dev/terms)
- [Data origin](https://pitchapi.dev/about)

## Fresh terms review — 2026-12-14

The current terms page says the provider permits commercial products, internal tools, research, publishing and redistribution of returned data, with or without attribution. That is a permissive statement about PitchAPI's own restrictions.

The same current terms expressly say PitchAPI claims **no ownership** over third-party competition data, imposes no restrictions of its own on use of returned data, and grants no exclusive rights. The About page says matches are ingested from a competition event feed, but does not name the upstream suppliers or document their rights/sublicensing chain. The terms also provide no warranty that the service, fields or leagues will remain available.

Therefore the updated terms do not resolve upstream rights for retaining raw match data, deriving model features, or using the data in the intended public prediction site. Decision remains **HOLD** pending written upstream-rights clarification. This is a provenance/legal-risk screen, not a legal opinion.

## Frozen 19-feature mapping and API contract

The original 19-feature order is recorded in the JSON manifest and regression-tested unchanged.

Potential inputs:
- Match listings provide team identities, kickoff time, status and score fields.
- The docs define `status=played` as a match that has kicked off, not necessarily a match that has finished.
- `MatchSummary.status` is nullable string data with no enumerated final-status values in the OpenAPI schema. A non-null score can therefore be a live score. Goals and points must not be derived until settled full-time semantics and the exact final status are confirmed.
- The match-stats endpoint returns team statistics by period and match. Values are display strings parsed using `format_type`.
- OpenAPI's `MatchStatItem` contains generic string fields `key`, `title`, `home`, `away`, and `format_type`; the key is not an enum. The schema does not guarantee a corners key or per-fixture completeness.
- The events docs describe `yellowcard` and `redcard`; redcard includes a straight red or second yellow. The docs do not establish whether a second-yellow dismissal also emits a separate yellowcard event. The frozen yellow/red convention therefore remains unverified.

Consequently:
- 9 goal/points features are only potential inputs pending final-status and full-time-score semantics.
- 4 yellow/red features remain unverified.
- 6 corner features remain unverified.
- Per-fixture completeness, null-versus-zero handling, team identity parity, and all-19 parity against the original builder remain unverified.

No live response was obtained, so no actual Serie A sample, match-stat key list, coverage percentage or fixture-level parity is claimed.

## Source-before-quote and SHA

A future authorized collector could prove project custody before a later quote by retaining exact response bytes, endpoint and parameters, HTTP status/headers, UTC receipt time, byte length and SHA-256 in a private immutable artifact. The quote gate would require the source job to finish strictly before the saved quote time.

That would prove when this project received and preserved the response. It would **not** prove when PitchAPI or its upstream supplier first published a field, or when that field was later corrected: no per-record first-observed or revision timestamp is documented for historical match statistics.

## Required before any integration

1. Written clarification of the upstream event-feed suppliers and their rights for raw retention, model-derived features, research, commercial use and the intended public prediction site.
2. An authorized free-key-only sample for Serie A 2025/26 and 2026/27; the exact key/plan and actual response must be verified before any source is admitted.
3. Enumerated final-status values and confirmation that scores are settled full-time values only after a final status.
4. Exact corners stat keys, home/away meanings, per-match availability and null-versus-zero semantics.
5. Confirmation of second-yellow counting and parity with the original frozen card convention.
6. Stable fixture/team identity mapping and exact per-fixture coverage report.
7. Raw-response receipt timestamp/SHA capture before each later quote, plus exact 19-feature regression parity against the frozen original builder.

## Safety invariants

- Frozen candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 ordered features; 20×2 weights; `active_lambda=0`; `shadow_lambda=1`.
- No refit, threshold/feature/weight/scaler/imputer change, production `.pkl` change, promotion or betting action.
- No account/key created, no API request or download, no paid plan, no The Odds API call, no Supabase operation and no protected target-outcome read.
- The 30-primary-completed-event gate remains closed. HUMAN-MERGE only; no main or schedule change.

Offline tests validate only this audit record. They do not qualify PitchAPI for integration, prove completeness or rights, establish source-before-quote runtime evidence, or show that V2 beats the market.
