# StrikerAPI get_line_at_time OpenAPI contract check — 2026-12-29

Scope: public documentation only. No account login, API request, key use, data download, credit spend, Supabase operation, feature calculation, inference, training, or target-outcome read occurred.

Reviewed:
- OpenAPI 3.1: https://mcp.strikerapi.com/openapi.json
- Endpoint guide: https://strikerapi.com/docs/get-line-at-time
- Timing semantics: https://strikerapi.com/docs/timing-and-rights

The OpenAPI response schema declares `books[].at_time.prices` as an object whose values are numbers or null. The OpenAPI response example renders `at_time.prices` as the string `"{...}"`; the endpoint guide's example also renders it as a string. This is an unresolved schema/example mismatch. No live response was requested, so neither representation is verified. A parser must fail closed rather than silently accepting either.

The OpenAPI schema requires `at_time.captured_at` and exposes `game.scheduled_start` as nullable. `minutes_before_time` is relative to the requested `at` moment, not directly to scheduled kickoff. For a strict pre-kickoff quote, require both timestamps and compare `captured_at < game.scheduled_start` in UTC. Do not use `is_pregame` or `minutes_before_time` as a substitute. Exclude the separate `closing` block from the as-of quote.

This contract mismatch does not authorize quote capture or alter the frozen V2 market anchor. Keep the StrikerAPI candidate HOLD until the response schema is clarified, a real response is safely verified, and the original Bet365/Pinnacle/Avg anchor parity is established.

No raw odds, source data, match scores, results, settlement, or protected 2026/27 outcomes are included in this note.
