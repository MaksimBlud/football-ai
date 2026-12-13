# 11footy dataset source audit — 2026-12-13

## Verdict

**HOLD for the original MARKET_ANCHOR_1X2_V2 current-form pipeline.** 11footy is a genuinely new candidate and its published schema appears to cover all 19 frozen V2 feature families, but it is not approved for live capture or current-form inference in this project yet.

## Primary evidence inspected

- Repository: https://github.com/fm-devlab/11footy-dataset
- Exact repository HEAD inspected: `37db9c77c4509b9dcf4915b60b058cdeb1a6a772`, committed 2026-11-10 22:08:24 UTC.
- Latest release: `11footy-2026-11-10`, published 2026-11-11 00:13:37 UTC.
- Only one public release was returned by the releases endpoint.
- Latest repository push: 2026-11-11 00:13:37 UTC.
- Release contains `italy.serie-a.csv.zip` and `italy.serie-a.db.xz`; the CSV ZIP asset is 37,458,938 bytes and the DB archive is 35,841,640 bytes.
- The release includes `SHA256SUMS` and `SHA256SUMS.sig`.
- README and CONTRIBUTING state CC BY-NC 4.0, non-commercial use only, attribution to `11footy`, and indication of changes.
- The README says releases are rebuilt after each round, but the inspected changelog contains only the first public release under “Unreleased”; no later release was found.

## Frozen 19-feature schema compatibility

The published VDF 1 schema documents:
- `matches`: kickoff_utc, status, home/away team IDs, home/away goals and matchday;
- `match_team_statistics`: corners, yellow_cards and red_cards, with separate `report` and `feed` layers;
- `standings`: points after matchday;
- `format_version.built_at`: release build time.

The README specifies that the league `report` layer is preferred where available; `feed` and `report` must not be summed. On schema alone, goals, points, corners, yellow cards, red cards and home/away venue history appear derivable without changing the original V2 feature contract. This is **schema compatibility only**: no dataset asset was downloaded, no rows were parsed, and no numerical V2 feature calculation was performed.

## Source-before-quote and integrity

The documented release-level `built_at` plus an immutable release tag and SHA manifest could support a strict source-before-quote test: the verified release build must precede the saved quote time, and only matches with kickoff before that build and a completed status may enter lagged features.

However:
1. the actual `built_at` row was not read;
2. the README/VDF says no provider names are recorded in the dataset, so upstream provenance is not transparent;
3. a signature asset exists, but no public verification key was found in the README, SECURITY.md, CONTRIBUTING.md or repository root inspected;
4. the signature was not verified.

Therefore no source-before-quote attestation is claimed.

## Freshness

As of 2026-12-13, the latest release is 32 calendar days old. The source claims rebuilds after each round, but only one public release exists and the changelog has no subsequent release entry. It cannot be treated as a current 2026/27 rolling-form feed through 2026-12-13.

## Rights boundary

CC BY-NC 4.0 is non-commercial only. This audit does not assume that a public prediction website or any future monetized use is non-commercial. Any use would require attribution to 11footy, indication of modifications, and a documented non-commercial research purpose; upstream source lineage remains unresolved. No data capture, inference, training, public product use or redistribution is approved by this audit.

## Data-access boundary

No release asset was downloaded. No 2026/27 scores, goals, results, settlements or target outcomes were opened. No Supabase operation was performed. No paid provider was called. The original V2 candidate, 19 features, weights, scaler, imputer and lambda values were not touched.
