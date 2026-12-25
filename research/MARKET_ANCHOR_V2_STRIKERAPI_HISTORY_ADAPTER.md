# Original V2 — StrikerAPI history-row adapter

## Purpose

This pure adapter converts the sanitized, already-validated output of the
StrikerAPI `get_game` prequote validator into the date-only historical row
shape consumed by the original `historical_football_signal_lab.py` builder.

It does not call StrikerAPI, inspect Supabase, write files, load model weights,
run inference, or produce forecasts.

## Mapping

- Historical goals and corners are required non-negative integer counts.
- `FTR` and points are derived from the two validated historical goal counts;
  provider game-level result/score fields are not consumed by this adapter.
- Team names come from `game.home.name` and `game.away.name` in the exact
  get_game response bytes already verified by the upstream SHA receipt. The
  validator preserves these names in its sanitized projection.
- The adapter canonicalizes provider names with the same existing Serie A
  runtime aliases and V2 Atalanta alias. An optional team-ID-to-name mapping
  may be supplied as a cross-check; any mismatch fails closed.
- Provider card values are never read. `HY`, `AY`, `HR`, and `AR` are emitted
  as missing values, because second-yellow and red-card counting semantics have
  not been shown equivalent to the original Football-Data definitions.
- The original V2 builder can therefore compute the 15 goals/points/corners
  features while the four card-derived features remain missing for the
  unchanged frozen median imputer. This adapter does not change those medians,
  weights, feature order, or lambda values.

## Required upstream receipt

Input must be the sanitized projection from the offline StrikerAPI prequote
validator. The adapter checks the receipt provider, Serie A request scope,
source-before-quote flags, SHA-256 syntax, provider-update/capture/quote/kickoff
chronology, game identity, and date-only prior-day rule.
It also independently rechecks the sanitized match `stage` and
`competition` fields (`Regular Season` and `Italian Serie A`, case-insensitive).
This prevents
a later adapter caller or altered projection from silently admitting a cup or
non-Serie-A row even if it carries otherwise valid receipt metadata.

It does not re-hash the raw HTTP bytes; that remains the upstream validator and
private capture client's responsibility. A syntactically valid digest is not
proof that the raw response bytes were independently verified.

## Safety and limitations

- Historical match kickoff and date must be strictly before the target quote.
- Source capture must precede the quote, and the quote must precede target
  kickoff.
- Same-team same-day history is rejected because the frozen V2 contract uses
  date-only ordering and cannot disambiguate those fixtures.
- Raw odds, player rows, key events, target result, and provider card counts are
  not emitted.
- The adapter only creates source rows. It does not set the prospective
  evaluation gate, does not make a prediction, and does not make any match
  eligible for product publication.
- Tests use synthetic in-memory projections only. No real StrikerAPI request
  or provider response has been made or validated in this PR.


## Integration dependency

The adapter deliberately emits missing HY/AY/HR/AR columns. On current main,
the as-of feature manifest remains strict by default and rejects missing card
values. The separate explicit opt-in in PR #1248
(`ignore_unverified_card_stats=True`) is required before passing this output
through that manifest. This PR does not weaken the strict default or bypass
that separate review.


## 2026-12-23 — Exact original 19-feature manifest and shadow integration

The StrikerAPI adapter branch is now stacked on the explicit card-stat policy branch
`research/v2-ignore-unverified-card-stats-20261223-run11` (PR #1248). Its new
offline integration regression passes validated synthetic StrikerAPI history rows
through the adapter, the unchanged original as-of 19-feature manifest with
`ignore_unverified_card_stats=True`, and the frozen shadow preview.

The test proves:
- the strict manifest default still rejects the adapter's missing card values;
- the explicit opt-in discards all provider card fields and leaves exactly the
  four original yellow/red features missing;
- the other 15 original V2 features are observed from synthetic prior-match rows;
- the manifest retains the exact frozen candidate SHA and original feature order;
- the original frozen imputer supplies the stored medians and the shadow path
  preserves `active_lambda=0`, market identity, `NO_BET`, and all publication/
  prospective-evaluation holds.

This is synthetic offline integration only. It does not authenticate a live
provider clock, independently verify a target fixture schedule, create a
prospective forecast, or establish that the model beats the market. No API key,
StrikerAPI request, Supabase access, paid call, or production artifact is used.


## 2026-12-24 — Source-bound team identity

The upstream prequote validator in PR #1247 now preserves the provider's
`game.home.name` and `game.away.name` fields alongside the validated team IDs.
Those names are part of the exact raw `get_game` response whose SHA-256 is
recorded in the private capture receipt. This removes the prior need to trust an
unbound external name dictionary as the sole source of `HomeTeam`/`AwayTeam`.

The adapter uses the source-bound names and the existing V2/Serie A aliases.
If an identity-only planning map is supplied, it is used only as a consistency
check against those source-bound names. It cannot override the names in the
hashed provider response. No list_teams endpoint is used because its current
official documentation does not document a Serie A league selector.

Synthetic tests only. No live provider response, API key, credit spend,
Supabase operation, model change, or prospective evaluation.


## 2026-12-25 — Adapter competition/stage recheck

The adapter now independently validates the sanitized `match.stage` and `match.competition` fields before creating original V2 history rows. Only `Regular Season` / `Italian Serie A` are accepted (case-insensitive); missing values, cup stages and other competitions fail closed. Final-status validation is performed upstream before this sanitized projection is emitted. Offline tests cover both rejection and case-insensitive valid values. This does not change the original 19-feature contract, medians, weights, lambda values, or any production artifact. No provider request, quote read, Supabase operation or inference occurred.


The upstream prequote validator separately requires `game.status=final` before it emits a sanitized projection. It intentionally does not carry the status field into the adapter projection, so this adapter does not invent or require an absent field; its own independent checks cover the preserved stage and competition values.


## 2026-12-25 — Actual validator-to-adapter integration

The integrated source branch runs the exact offline validate_strikerapi_prequote_snapshot
function on canonical synthetic raw JSON bytes, verifies the raw SHA-256 and
source/capture/quote/kickoff chronology, and passes that validator's actual
sanitized projection directly into build_strikerapi_history_frame. The
regression asserts the same source hash, team identity, historical goals,
corners and deliberately missing card fields survive the boundary without a
hand-constructed projection. This closes the previous test gap between the
separate validator and adapter contracts. Existing manifest tests continue
to prove that the four unverified card features use only the unchanged frozen
median imputer and that the original 19-feature order and candidate SHA remain
unchanged. All tests are offline and synthetic; no provider request or credit
spend occurred.
