# MARKET_ANCHOR_1X2_V2 — filtered current-form source archive

Date: 2026-12-09

## Finding

The current-form source capture downloaded the current-season Football-Data CSV, correctly parsed only prior-day completed rows for the lagged feature frame, but wrote the **entire upstream response** to the GitHub Actions source artifact. The raw CSV can contain same-day and future fixture result/stat columns. The forward reader then verified and downloaded that artifact. A date-prefix parser alone therefore did not prevent protected same-day/future result fields from being retained in the public artifact.

This is a data-minimization and outcome-embargo defect even though the feature frame excluded those rows.

## Change

- Keep the exact SHA-256 and byte length of the upstream response as source-response provenance.
- Serialize only the already validated, strictly prior-day completed rows in the current-season CSV stored in the artifact.
- Record distinct raw-response and archived-filtered-CSV SHA-256 values.
- Record explicit booleans that the raw response and same-day/future result fields are not archived.
- Record the raw response row accounting separately from the safe archive row count.
- Require the forward reader to verify the distinct hashes, exact row accounting, privacy flags, and COMPLETED_PRIOR_DAY_ROWS_ONLY policy.
- Require the archived current-season CSV to contain only completed prior-day rows; any same-day, future, incomplete, or otherwise excluded row in the artifact fails closed.
- Add a synthetic future-result sentinel that is present in the upstream response but absent from the source artifact, plus a negative forward-reader test that rejects a reintroduced future row even after the ZIP and CSV digests are recomputed.

The raw response is downloaded and hashed in memory because the public source exposes a season-wide CSV; its result/stat tails are not parsed for same-day/future rows and the raw bytes are not archived. The only current-season rows retained in the artifact are the validated prior-day rows used as lagged feature inputs.

## Frozen invariants

The original candidate SHA a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6, original 19-feature order, 20×2 weights, scaler/imputer, training fingerprint/cutoff, active_lambda=0, shadow_lambda=1, market fallback, feature-input gate, separate 30-eligible-prospective-forecast outcome gate, and NO_BET policy are unchanged.

No legacy XGBoost model, refit, threshold tuning, promotion, production .pkl change, paid odds request, Supabase write/DDL, or protected target-outcome evaluation is introduced.

## Validation

Synthetic/offline tests cover:
- future/same-day result sentinel tails never reach the CSV field parser;
- the raw response digest is distinct from the filtered archived CSV digest when excluded rows exist;
- the artifact contains only prior-day completed rows;
- the forward reader rejects an archived same-day/future row even if the ZIP and CSV SHA-256 values are recomputed;
- the forward reader pins the exact source capture script Git blob SHA.

Live source capture remains default-denied pending provider rights and private artifact storage. The new code has not been run against live source data. No claim of prospective V2 accuracy or superiority over the market is made.
