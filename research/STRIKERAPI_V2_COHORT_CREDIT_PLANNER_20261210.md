# StrikerAPI cohort credit planner — original MARKET_ANCHOR_1X2_V2

Date: 2026-12-10  
Decision: **OFFLINE PLANNING ONLY — provider remains HOLD.**

This companion utility extends the documentation-only source audit in PR #1149. It does not authorize an account, API key, request, capture, feature calculation, inference, or model use.

## Why this planner exists

The original frozen candidate requires exactly 19 features. The unchanged feature builder uses the previous 10 league matches overall and the previous 5 matches at the target venue for each team. A single prior match can contribute to both teams' histories and to several target fixtures, so the required match-detail IDs must be deduplicated before estimating credits.

The planner computes that union from fixture identity metadata only. It never accepts scores, results, odds, statistics, or settlement fields. Its target fixture date is supplied separately from UTC kickoff so the original date semantics are not inferred from a UTC date boundary.

## Published StrikerAPI costs used by the estimate

Official documentation reviewed on 2026-12-10:

- Plans and endpoint reference: https://strikerapi.com/docs — 500 free credits each month; no card; get_data_status 1 credit; list_games 2 credits; get_game 5 credits; get_events 10 credits; get_team_stats 5 credits.
- get_game: https://strikerapi.com/docs/get-game — one match detail per call, with score, team/player box scores, key events and sportsbook lines.
- get_events: https://strikerapi.com/docs/get-events — separate event endpoint, 10 credits per call.
- get_team_stats: https://strikerapi.com/docs/get-team-stats — season/team aggregate averages; not a substitute for the original rolling 5/10 match and venue-specific feature construction.
- Usage rights: https://strikerapi.com/docs/usage-rights and data timing and rights: https://strikerapi.com/docs/timing-and-rights — storage and model training are described as allowed while an account is open, but upstream source lists and full stat/event revision history are not supplied. A separate score/status-only revision endpoint is documented (see below).

The planner includes one get_data_status freshness preflight (1 credit) per capture. The OpenAPI schema sets list_games.limit to a default of 50 and a maximum of 200; the planner now explicitly assumes the maximum 200-row page and 2 credits per page. It estimates one get_game call (5 credits) per unique prior match. It does not call get_events, get_team_stats, get_odds, or any market endpoint. It never consumes the odds object returned alongside get_game data; the model's market anchor remains the existing market with active_lambda=0.

## Exact planner behavior

Inputs are limited to:

- target event ID, home/away team, Serie A label, source-local target match date, quote snapshot UTC and kickoff UTC;
- prior match ID, date, home/away team, Serie A label and finished status;
- planned source receipt UTC;
- count of list_games match metadata rows used to resolve IDs.

It calculates, for each target:

1. last 10 completed Serie A matches for each team;
2. last 5 completed home matches for the target home team;
3. last 5 completed away matches for the target away team;
4. the unique match-ID union across both teams and all target fixtures.

It excludes unfinished rows and same-day-or-later history relative to the planned source receipt. Same-day team fixtures fail closed because this metadata-only input has no exact final-whistle timestamp. Duplicate same-day team histories and conflicting match IDs also fail closed.

The timestamp check is strictly:

planned_source_received_at_utc < quote_snapshot_utc < kickoff_utc

The output is a gross estimate before retries. It counts one data-status preflight, every required unique get_game match once, and list_games page costs. For a synthetic 19-match union with one list page at limit=200, the estimate is 98 credits (1 + 2 + 95); this is not a real cohort measurement. It does not subtract previously archived matches, because this planner cannot independently verify their archive bytes or GitHub artifact metadata. A future incremental planner may count cached matches only after the actual source archive SHA and parent workflow have been independently verified.

## Optional final-score/status revision audit

The provider now documents [`get_game_revisions`](https://strikerapi.com/docs/get-game-revisions): 2 credits per game ID, included in the free plan, with empty responses refunded. It reports only changes to a finished game's final score or status, with old/new values and `revised_at`; the log began in December 2026 and `revised_at` is when the provider saw the change, not when the league made it. It does not version corners, yellow/red cards, team box scores or event arrays. The planner accepts an optional `revision_audit_match_count` and estimates its **gross** 2-credit-per-call cost; the default is zero and no revision call is made. Do not query protected 2026/27 target outcomes before the preregistered gate. This endpoint is a partial score/points audit only, not a full source immutability proof.

## Important limits

- source_before_quote_proof_status is always PLAN_ONLY_NOT_ATTESTED.
- The planner does not verify response bytes, archive SHA-256 contents, GitHub artifact digest, parent workflow completion, provider rights, or per-fixture statistics completeness.
- The published 500-credit allowance is not a read of an account balance and does not guarantee that credits are available. With one list page at limit=200 and one data-status preflight, the published allowance leaves room for at most 99 get_game calls before retries.
- No retry allowance is included.
- The get_game endpoint returns sportsbook lines as part of its documented response; those lines are not used. They must not replace the existing de-vigged market anchor.
- The provider still does not disclose upstream dataset sources or full stat/event revision history. The score/status-only revision endpoint is incomplete and does not resolve source rights, per-fixture completeness or card semantics. Its terms and current source audit remain HOLD pending written clarification and field-level proof.
- No API account/key or requests; no paid calls; no Supabase reads/writes; no target-outcome reads; no feature calculation or model inference; no production .pkl change.

## Frozen V2 invariants

- Candidate SHA-256: a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6.
- 19 ordered features; 20×2 weights; unchanged scaler/imputer.
- active_lambda=0; shadow_lambda=1 research-only.
- Historical stability remains FAILED.
- The preregistered 30-primary-completed-forecast outcome gate remains CLOSED.
- No refit, threshold tuning, feature substitution, promotion, or betting.

The planner is a credit-estimation aid only. It does not make StrikerAPI an approved source and does not create prospective evidence.


## 18 December 2026 — current Matchday 16 budget refresh

The official Lega Serie A schedule lists eight remaining Matchday 16 fixtures on 19–20 December 2026. A read-only Supabase query used only `match_date, home_team, away_team` from `public.league_finished_results` for season 2026–27: 153 raw identity rows, 150 canonical fixture identities after `Atalanta BC` alias normalization and deduplication. No score, result, odds, settlement or protected target-outcome field was selected.

For the eight scheduled target fixtures, the union of each of the 16 teams' last 10 completed league matches overall plus its last 5 at the target venue is 100 unique history matches. The conditional gross estimate is:

- 100 `get_game` calls × 5 = 500 credits;
- one `list_games` page at the OpenAPI maximum `limit=200` = 2 credits;
- one `get_data_status` freshness preflight = 1 credit;
- total 503 credits, 3 above the published 500-credit free allowance (502 if the status preflight is omitted).

The first seven fixtures in schedule order require 93 unique history matches and 468 credits including list_games and status. The eighth fixture, Atalanta–Napoli, raises the full cohort to 503. This does not authorize silently omitting a fixture; it shows that the whole eight-match round does not fit the free budget as currently specified.

The estimate assumes no more than 200 provider list_games rows and does not verify provider match IDs, per-fixture completeness, upstream rights or card semantics. The identity table has no provider match-ID column. No StrikerAPI account/key/API call was made; no paid credits were used; no source archive, feature calculation, inference, Supabase write or target-outcome read occurred. The provider remains HOLD. This example is not the preregistered 30-primary-event cohort.


## 22 December 2026 — current public coverage and full-backfill upper bound

The official Serie A coverage page was rechecked on 2026-12-22 and reports 160 matches and 14,775 events for 2026/27. This is a public page snapshot, not an API response, match-ID reconciliation or completeness proof.

At the documented endpoint rates, the full 160-match detail upper bound is 160 × 5 = 800 `get_game` credits, plus one `list_games(limit=200)` page (2 credits) and one `get_data_status` preflight (1 credit), for **803 total**. The published free allowance is 500 credits/month, so this is 303 over budget and needs at least two monthly allowance periods before retries or other usage. At most 99 match details fit after the list/status calls in one 500-credit period; the remaining 61 would be deferred.

This estimate is not an exact target-window union and does not authorize silently truncating a cohort. The 18 December Matchday 16 eight-fixture / 100-history-match estimate remains historical and is stale after those kickoffs; no outcomes were read. The provider remains HOLD for upstream-rights, per-fixture completeness, null-rate, card semantics and source-timestamp reasons. No API key, account, request, download, paid top-up, feature calculation, inference, odds use, Supabase write or target-outcome read occurred.

Official references: [Serie A coverage](https://strikerapi.com/serie-a), [get_game](https://strikerapi.com/docs/get-game), [list_games](https://strikerapi.com/docs/list-games), [get_data_status](https://strikerapi.com/docs/get-data-status), [usage rights](https://strikerapi.com/docs/usage-rights), [data timing and rights](https://strikerapi.com/docs/timing-and-rights).
