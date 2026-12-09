# MARKET_ANCHOR_1X2_V2 current-form date-prefix parser hardening

Date: 2026-12-09

## Finding

The current-form CSV validator on the current source-first branch preserved exact date/count tokens, but still used a full-file `pandas.read_csv` before filtering same-day and future rows. The source-capture manifest also reparsed the complete CSV with pandas solely to count rows. This meant future/same-day result and statistic columns were still materialized by the parser, despite never being admitted to the lagged feature frame.

## Change

- Parse the header once and require `Date` to be first or second after the optional `Div` field.
- Scan only the CSV field prefix through `Date` for every nonblank physical row.
- For same-day and future-dated rows, stop at the delimiter after `Date`; do not pass the remaining row tail to `csv.reader`, pandas, or the feature frame.
- Fully parse only prior-day rows, preserving the existing strict `DD/MM/YYYY` date token, canonical nonnegative integer count, H/D/A result-goal consistency, team alias, and fixture-identity checks.
- Count source rows in the same streaming pass; remove the second whole-file pandas parse.
- Preserve the original raw bytes unchanged for SHA/provenance. This is not permission to read or use protected target outcomes.
- Record parser mode, tail-tokenization status, completed/excluded/total row counts, and make the forward reader verify those attestations against the exact source-script Git blob SHA.

## Frozen invariants

The original candidate SHA, 19-feature order, 20x2 weights, scaler/imputer, training fingerprint/cutoff, `active_lambda=0`, `shadow_lambda=1`, market fallback, preregistered 30-primary-completed-forecast outcome gate, and NO_BET policy are unchanged. No model fit, selection, threshold tuning, or promotion is introduced.

## Validation scope

Synthetic/offline regression only. Tests prove that future and same-day sentinel outcome tails never reach `csv.reader`, the optional `Div,Date` header remains supported, reordered headers fail closed, exact integer/date validation remains active, and source row counts are produced without a second pandas parse.

No provider request/download, Supabase read/write/DDL, saved quote read, target-outcome read, inference, training/refit, production `.pkl` change, main update, merge, schedule change, publication, or bet is performed by this change. Provider rights and private artifact storage remain unresolved; all live workflows must remain default-denied.
