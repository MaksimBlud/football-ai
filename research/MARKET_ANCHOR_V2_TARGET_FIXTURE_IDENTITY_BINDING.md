# Original V2 — target fixture identity binding

Status: offline-only regression hardening; no live API call or forecast.

## Gap closed

The prior source receipt bound a prior-match statistics capture to a caller-supplied target kickoff, but did not carry the target fixture's game ID and home/away team IDs. The target quote validator independently checked the quote response against a target fixture, yet only compared the source receipt's kickoff to that target. Two different fixtures sharing a kickoff timestamp could therefore reuse the same source receipt.

This change adds three required target identity fields to every source receipt:

- `target_game_id`
- `target_home_team_id`
- `target_away_team_id`

The quote receipt validator now requires exact equality for all three fields, in addition to the existing strict kickoff equality. The source batch validator requires the fields for every requested historical source game, and the private capture manifest preserves them through the existing canonical validation projection.

## What this proves — and does not prove

It prevents a verified source receipt created for one supplied target fixture identity from being reused for another fixture merely because kickoff timestamps match.

The target fixture metadata is still supplied by the caller; this change does not independently authenticate the schedule record or provider fixture mapping. A future capture client must obtain that identity from a separately checked schedule source and retain its own request/response SHA and timestamps.

This does not authenticate the quote HTTP exchange, select a bookmaker, calculate market consensus, emit a 19-feature vector, or make any receipt evaluation-eligible. The four card-derived V2 features remain blocked as `BLOCKED_UNVERIFIED_CARD_SEMANTICS`.

## Safety

- Offline synthetic regressions only.
- No StrikerAPI or The Odds API request, key, credit or network call.
- No Supabase access, writes or DDL.
- No target-outcome read, inference, training or promotion.
- No change to the original 19 feature definitions, 20x2 weights, candidate SHA, `active_lambda=0`, `shadow_lambda=1`, stability gate or 30-event evaluation gate.
- No production `.pkl`, workflow schedule or other-agent setting change.
- HUMAN-MERGE only; this PR is stacked on #1250 and its ancestors.
