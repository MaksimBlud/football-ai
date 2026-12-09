# 11footy dataset — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review date:** 2026-12-09 UTC  
**Decision:** `HOLD_RESEARCH_ONLY_NOT_INTEGRABLE`  
**Scope:** public repository documentation, licence, schema, release metadata and commit metadata only. No dataset asset or outcome-bearing row was downloaded or opened.

## Why this candidate was examined

The public [11footy dataset](https://github.com/fm-devlab/11footy-dataset) documents top-five European league coverage and team match statistics. Its schema has plausible raw ingredients for the unchanged V2 19-feature vector:

- `matches.home_goals` / `matches.away_goals` for goals for/against and derived points;
- `match_team_statistics.corners` for corner counts;
- `match_team_statistics.yellow_cards` and `red_cards` for card counts;
- home/away roles and match dates for venue-specific rolling windows.

This is **schema-level possibility only**. No fixture-level completeness, season coverage, exact original feature-builder parity, or historical row quality was checked.

## Provenance and release evidence

- Repository main commit: `37db9c77c4509b9dcf4915b60b058cdeb1a6a772`, dated 2026-11-10 22:08:24 UTC.
- Latest GitHub release found: [`11footy-2026-11-10`](https://github.com/fm-devlab/11footy-dataset/releases/tag/11footy-2026-11-10), published 2026-11-11 00:13:37 UTC.
- GitHub returned no later main commit or release as of this review; freshness for current-season capture is therefore unproven.
- The README documents a release-level `format_version.built_at`, `SHA256SUMS`, and `SHA256SUMS.sig`. The latest release metadata lists both checksum and signature assets. Neither asset was downloaded or verified.
- The Vesta data-format document explicitly states: **“No provider names. No column says where a row came from.”**
- No per-match first-observed or correction timestamp is documented. A release build timestamp could attest that a whole immutable archive existed before a later quote, but it does not prove when each underlying field first became available or which upstream provider supplied it.

## Licence and rights

The dataset's checked-in `LICENSE` is CC BY-NC 4.0. It requires attribution to “11footy” and restricts use to non-commercial purposes. The intended project use has not been established as non-commercial, and the dataset does not identify its upstream providers in the documented format. No provider-issued upstream authorization for automated capture, frozen inference, AI training, or public artifact storage was found.

The dataset licence alone is not treated as proof that all upstream source rights or the project's intended use are cleared.

## Decision and boundary

Keep this candidate on HOLD. Do not download its data files, use its 2026/27 results as features, calculate the frozen V2 vector, or run inference until all of the following are independently resolved:

1. the project's non-commercial/commercial use scope is documented against CC BY-NC 4.0;
2. upstream source provenance and applicable rights are established;
3. release freshness and update cadence are demonstrated for the target fixtures;
4. a private, immutable release archive with verified SHA/signature is available before each quote;
5. the source-before-quote contract is validated without reading protected target outcomes.

No original V2 feature, weight, scaler, imputer, lambda, candidate, stability gate, or prospective evaluation gate is changed. The frozen candidate remains SHA-256 `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, `active_lambda=0`, `shadow_lambda=1` research-only.

## Evidence references

- [Dataset README](https://github.com/fm-devlab/11footy-dataset/blob/main/README.md)
- [Dataset LICENSE](https://github.com/fm-devlab/11footy-dataset/blob/main/LICENSE)
- [Vesta data format](https://github.com/fm-devlab/11footy-dataset/blob/main/docs/VESTA_DATA_FORMAT.md)
- [Latest release](https://github.com/fm-devlab/11footy-dataset/releases/tag/11footy-2026-11-10)
