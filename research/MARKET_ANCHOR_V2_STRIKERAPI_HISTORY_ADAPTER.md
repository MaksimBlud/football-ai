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
- Team names come from a separate team-ID-to-name mapping supplied by the
  identity-only planning step.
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
