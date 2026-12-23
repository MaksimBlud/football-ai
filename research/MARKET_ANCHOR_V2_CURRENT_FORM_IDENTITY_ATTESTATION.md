# Original V2 current-form fixture identity attestation

## Purpose

The current-form source gate previously recorded only a count of completed Serie A fixture identities. A count alone cannot prove that the current-season Football-Data CSV contains the same fixtures that opened the feature-input gate. Equal counts can describe different fixture sets.

This change upgrades the source manifest to schema V2. It hashes canonical fixture identities without reading score, result, settlement, or odds fields from Supabase.

## Identity contract

A fixture identity is the UTF-8 JSON array:

`[YYYY-MM-DD, canonical_home_team, canonical_away_team]`

Its SHA-256 is one member hash. The sorted unique member hashes are themselves hashed as newline-separated lowercase hexadecimal values.

The Supabase feature-input gate continues to select exactly:

`match_date,home_team,away_team`

It does not select goal, result, score, or settlement columns. The gate stores the member hashes and aggregate hash in the source manifest.

After the current-season CSV passes the existing date, completeness, score-consistency and duplicate checks, the capture computes identity hashes from only `Date`, `HomeTeam`, and `AwayTeam`. It fails closed unless every fixture identity seen by the metadata gate is present in the source CSV. Additional valid source rows are allowed; the gate is a minimum primary-event attestation, not a claim that the Supabase table is a complete catalog.

The forward verifier independently recomputes the CSV identity set from the archived bytes, checks the aggregate SHA, and proves the gate identity set is a subset of the source identity set. A changed, omitted, duplicated or mismatched fixture identity blocks the archive before feature construction.

## Scope and safeguards

- Original `MARKET_ANCHOR_1X2_V2` candidate, 19 feature order, weights, scaler, medians and training fingerprint are unchanged.
- `active_lambda=0` remains the de-vigged market; `shadow_residual_lambda=1` remains research-only.
- No odds, prices, target outcome or settlement fields are selected by the feature-input gate.
- No target outcomes are read or scored by source capture or forward capture.
- No provider request, paid credit, cron change, Supabase write/DDL, production artifact change, bet or promotion is introduced.
- Old V1 source artifacts are intentionally rejected by the V2 forward verifier; they lack the identity attestation and cannot be silently grandfathered.

## Verification

The dedicated workflow runs synthetic positive and negative tests for identity hashing, alias normalization, missing gate fixtures, archive SHA, exact checkout SHA, original feature-builder blob and frozen candidate SHA. It performs no network or Supabase access.
