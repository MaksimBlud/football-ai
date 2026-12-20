# Original MARKET_ANCHOR_1X2_V2 — 11footy dataset source audit

**Review date:** 2026-12-20 UTC  
**Decision:** `HOLD_NO_INTEGRATION`  
**Scope:** source-rights, point-in-time provenance and schema feasibility only. This is not a model-quality experiment.

## Executive finding

11footy is a plausible *schema-level* source candidate for several original V2 inputs: its public VDF schema includes match goals, team corners, yellow/red cards and match records from which points can be derived. It covers the five major European leagues, including Serie A.

It is **not currently admissible** for original V2 collection or inference. The public dataset is licensed CC BY-NC 4.0; the upstream providers and their reuse permissions are not identified in VDF; the format exposes a release-level `built_at` but no row-level first-seen or per-field source-observed clock; and the latest public release found is dated 2026-11-11. Exact 19-feature completeness has not been measured. No data bytes were downloaded.

This audit therefore adds no source integration and no V2 inference.

## Evidence checked

### 1. License and rights

The repository README states that the dataset is free for non-commercial use under CC BY-NC 4.0 and requires attribution. The checked-in LICENSE says the dataset may be shared/adapted for non-commercial purposes and may not be used for commercial purposes.

The VDF 1 documentation explicitly says there are no provider names and no column identifying where a row came from. This prevents a reliable field-level upstream-rights map from being built from the published schema alone.

Public repository issues #2, #3, #4 and #5 ask the maintainer about upstream sources, redistribution rights, automated updates, private storage and AI-assisted modelling. At this review, these issues remained open and no maintainer response was present in their comment lists. In particular, issue #3 asks whether upstream sources permit redistribution under CC BY-NC 4.0; issue #5 asks whether permanent storage and automated updates are permitted under original providers' terms.

A downstream CC BY-NC notice does not itself establish that every upstream match/statistics source granted the dataset publisher those rights. No provider-issued authorization was located.

### 2. Release freshness and integrity

The GitHub Releases API returned one public release at review time:

- tag: `11footy-2026-11-10`;
- published: `2026-11-11T00:13:37Z`;
- latest repository main commit: `37db9c77c4509b9dcf4915b60b058cdeb1a6a772`, committed `2026-11-10T22:08:24Z`;
- release assets: 41.

The Italy Serie A release assets advertise these SHA-256 digests:

- `italy.serie-a.csv.zip`: `58f473c1eba5bd7c291a6380dadd3aba8ae67a47d17b92828e6f9b5a3b50b0c6`;
- `italy.serie-a.db.xz`: `bf9179e4ecb44afeea7c434c938730cf5aa714d17286996bafb4ddbe2fcfb09a`.

The release also contains `SHA256SUMS` and `SHA256SUMS.sig`. This is a useful release-integrity mechanism, but the README/VDF reviewed here do not document the signing-key fingerprint. No asset was downloaded or independently rehashed in this audit.

The repository describes a rebuild after each round, but no second public release was found by 2026-12-20. Therefore the published release metadata does not establish a current 2026/27 update stream after 2026-11-11.

### 3. Potential parity with the frozen 19 inputs

The unchanged candidate has these 19 ordered inputs:

`diff_points_5`, `diff_points_10`, `diff_points_venue5`, `diff_goals_for_5`, `diff_goals_for_10`, `diff_goals_against_5`, `diff_goals_against_10`, `diff_corners_for_5`, `diff_corners_for_10`, `diff_corners_against_5`, `diff_corners_against_10`, `diff_yellow_5`, `diff_yellow_10`, `diff_red_5`, `diff_red_10`, `diff_goals_for_venue5`, `diff_goals_against_venue5`, `diff_corners_for_venue5`, `diff_corners_against_venue5`.

The public schema has:
- match goals in `matches`;
- team match corners and yellow/red cards in `match_team_statistics`;
- match identities and status in `matches`;
- match outcomes from which 3/1/0 points can be derived.

That means the *types* of all 19 feature families appear potentially representable. It does **not** prove exact coverage, consistency of the `report` versus `feed` statistics layers, completeness for every prior fixture, or bit-for-bit parity with the frozen V2 feature builder. The dataset itself documents that `report` and `feed` layers can disagree and that missing values are NULL, not zero.

No data was downloaded to measure coverage. No candidate values were generated.

### 4. Source-before-quote assessment

The dataset has a release-level `built_at` timestamp and release asset SHA-256 values. A pinned release published before a future quote could prove that the *release snapshot* existed before that quote.

However, the schema does not expose a row-level first-seen time or per-field source-observed/correction timestamp, and upstream providers are unnamed. The release clock cannot establish when each underlying statistic first became available or whether a later release silently corrected it. It is therefore insufficient for the project's strict field-level source-before-quote attestation.

## Decision and required evidence to reconsider

Keep `11FOOTY_DATASET` on HOLD. Do not download, automate, archive, calculate V2 features from it, or use it for inference unless all of the following are independently resolved:

1. written upstream-source and reuse permission covering the intended private research/inference and any future product use;
2. a documented signing-key fingerprint and reproducible verification of a future release's signature and asset digests;
3. a release/update cadence that actually covers the required 2026/27 pre-match history;
4. sufficient point-in-time evidence for each input value, not just a release build timestamp;
5. exact per-fixture coverage and feature-builder parity for the frozen 19 inputs, without changing their definitions or weights.

No source integration, Supabase operation, paid request, target-outcome access, model inference, training/refit, production artifact change, schedule change or merge is proposed by this audit.

## Primary references

- Repository README: https://github.com/fm-devlab/11footy-dataset
- VDF 1 format: https://github.com/fm-devlab/11footy-dataset/blob/main/docs/VESTA_DATA_FORMAT.md
- License: https://github.com/fm-devlab/11footy-dataset/blob/main/LICENSE
- Release: https://github.com/fm-devlab/11footy-dataset/releases/tag/11footy-2026-11-10
- CC BY-NC 4.0 legal code: https://creativecommons.org/licenses/by-nc/4.0/legalcode
- Upstream-source and rights question: https://github.com/fm-devlab/11footy-dataset/issues/3
- Storage/automated-update permission question: https://github.com/fm-devlab/11footy-dataset/issues/5
- Fixture/result provenance question: https://github.com/fm-devlab/11footy-dataset/issues/2
- Personal-prediction license question: https://github.com/fm-devlab/11footy-dataset/issues/4
