# MARKET_ANCHOR_1X2_V2 — OpenPlay historical source audit

**Reviewed:** 2026-12-31  
**Decision:** `HOLD_UPSTREAM_RIGHTS_CHAIN_AND_2026_27_COVERAGE_UNVERIFIED`  
**Scope:** original `MARKET_ANCHOR_1X2_V2` only. Documentation and offline contract tests; no source integration.

## Executive finding

OpenPlay is a potentially useful **historical** statistics archive. Its publisher documents a CC-BY 4.0 data release, a Serie A 2014/15–2025/26 archive with 4,549 matches carrying event data out of 4,561 matches played (99.74%), and a team-per-match statistics table with goals, corners and card fields. The README explicitly says the snapshot is not a live feed and does not include 2026/27.

The release is **not qualified** for V2 ingestion. A fresh read of the repository's LICENSE identifies the underlying match-event source as public match pages on WhoScored.com showing data from the Opta feed (Stats Perform), and states that OpenPlay is not affiliated with or endorsed by them. The maintainer explicitly declares CC-BY 4.0 and claims reuse/adaptation for any purpose, including commercial, with attribution. This identifies the upstream source and clarifies the maintainer's license claim, but it does not independently verify the maintainer's authority over the underlying third-party feed or confirm rights-holder permission. The inspected README repository (`lmmaster/openplay`) still differs from the Python reader's default repository (`nlbair/openplay`); no release assets are discoverable; the release bytes and checksums have not been downloaded or verified; exact card mapping to the original Football-Data `HY/AY/HR/AR` convention is unproven; and there is no 2026/27 feed.

Decision remains HOLD. No dataset asset was downloaded, no API or provider was contacted, and no model-facing feature was calculated. No Supabase access was performed for this OpenPlay candidate; a separate project audit used five read-only pre-match timestamp/calendar queries plus one schema-metadata query and selected no odds values or outcomes.

## Public evidence reviewed

1. [OpenPlay README](https://github.com/lmmaster/openplay) describes release v0.1.0 as a snapshot through 2025/26, not a live feed, and says 2026/27 is not included. It declares the data CC-BY 4.0 with attribution to `openplay (Noah Bair)`.
2. The README's Serie A coverage row reports 4,561 matches played and 4,549 with event data (99.74%).
3. [OpenPlay data dictionary](https://github.com/lmmaster/openplay/blob/main/DATA_DICTIONARY.md) documents `team_match_stats` fields including `goals_for`, `goals_against`, `corners_taken`, `yellow_cards`, `second_yellows`, and `red_cards`. It distinguishes `report` and `feed` layers and says `report` is the default for leagues.
4. The data dictionary says `matches` includes a source-page `url` and `scraped_at`; it does not document per-field first-seen timestamps or correction history. The README also warns that event-derived statistics can differ slightly from figures published elsewhere.
5. The README says release files have SHA-256 checksums. No asset was downloaded, so no local digest verification is claimed.
6. The [openplay-py reader](https://github.com/nlbair/openplay-py/blob/main/src/openplay/_data.py) defaults to `nlbair/openplay` and tag `data-v0.1.0`, while the inspected public README and LICENSE are under `lmmaster/openplay`. The canonical release location must be confirmed before retrieval.
7. The [OpenPlay LICENSE](https://github.com/lmmaster/openplay/blob/main/LICENSE) explicitly identifies the underlying source as public match pages on WhoScored.com showing data from the Opta feed (Stats Perform), says OpenPlay is not affiliated with or endorsed by them, and declares CC-BY 4.0 reuse including commercial use with attribution. The license text also invites rights holders to request removal. The upstream identity is therefore named; the complete rights chain and any separate rights-holder authorization remain unverified.



## Reader/release identity check

The Python reader source sets `DATA_REPO` to `nlbair/openplay` by default and requests release tag `data-v0.1.0`. A fresh GitHub repository API lookup for `nlbair/openplay` returned HTTP 404. The inspected README repository `lmmaster/openplay` exists (default branch `main`), but GitHub repository metadata reports license SPDX `NOASSERTION` while its README declares CC-BY 4.0. This metadata mismatch does not disprove the README license, but the default reader path is not resolvable and the canonical release/rights relationship needs maintainer clarification. No `OPENPLAY_REPO` override was set and no release endpoint or asset was requested.


## Release endpoint availability check

The Python reader expects release tag `data-v0.1.0`. A metadata-only GitHub API lookup of `lmmaster/openplay` for that tag returned HTTP 404, and the repository's releases list returned an empty array. Thus the default reader repository is 404 and the inspected README repository has no discoverable release at the reader's expected tag. The README's claim that data files are separate GitHub release downloads is not currently reproducible through the documented reader path. No release asset URL was requested and no dataset bytes were downloaded. A maintainer must provide the canonical release repository/tag and confirm rights before any retrieval.

## Data-integrity reconciliation required before use

The README's all-competition coverage table reports 26,575 matches played and 26,536 with event data (39 gaps). The release file list reports 26,547 rows in `matches.parquet` and 53,094 rows in `team_match_stats.parquet` (two team rows per match-table row). This implies 28 fewer match-table rows than matches played and 11 more match-table rows than event-covered matches. That may reflect match metadata without full event coverage, but the release documentation does not reconcile these denominators. Do not assume the 11 rows have complete feature statistics; reconcile the coverage, match and team-stat rows before any feature ingestion.

The data dictionary says `known_gaps.csv` includes `home_score` and `away_score` columns. That file was not downloaded or opened. No scores, results or target outcomes were inspected.

## Compatibility with the frozen 19-feature contract

The original feature families are rolling 5-match, 10-match and venue-specific 5-match differences in points, goals for/against, corners for/against, yellow cards and red cards. The official [Football-Data notes](https://football-data.co.uk/notes.txt) state that for European games the initial yellow in a second-yellow dismissal is included as a yellow (plus red). OpenPlay separates `yellow_cards`, `second_yellows`, and `red_cards`; its dictionary does not explicitly define their exact mapping to the Football-Data `HY/AY/HR/AR` convention.

| V2 input family | OpenPlay documented field(s) | Qualification |
|---|---|---|
| Points | Could be derived from prior match goals/results | Candidate mapping only; parity not tested |
| Goals for/against | `goals_for`, `goals_against` | Candidate mapping only |
| Corners for/against | `corners_taken` by team and side | Candidate mapping only |
| Yellow cards | `yellow_cards`, `second_yellows` | Candidate `yellow_cards` mapping; exact parity unverified |
| Red cards | `red_cards`, `second_yellows` | Candidate `red_cards + second_yellows` mapping; exact parity unverified |

The existence of fields with similar names is not proof of parity. In particular, do not infer how second-yellow dismissals contribute to the original `HY/AY/HR/AR` fields. No card field is mapped to V2. No missing value is replaced with zero, and no imputer, feature order, weight or threshold is changed.

## Point-in-time and source-before-quote

A static historical archive could potentially be locally archived and SHA-pinned before a later target quote. That would prove the project's receipt ordering only after the canonical release and exact bytes are verified. The published `scraped_at` is not a per-field immutable first-seen receipt, and the documentation does not establish a correction feed. No source-before-quote evidence exists for this project.

The lack of 2026/27 data means OpenPlay cannot independently supply the current-season match history as the season progresses. It can only be considered as a historical candidate after the gates below are met.

## Required gates before any integration

1. Confirm the canonical release repository/tag and the publisher's authority to license the underlying WhoScored/Opta-derived data, including rights-holder permission or written clarification of the rights chain and permitted internal research/retention use.
2. Retrieve only the minimum required historical release assets after that clarification; verify each file's advertised size and SHA-256 before parsing.
3. Reconcile release match counts, missing fixtures and data-issue exclusions.
4. On overlapping historical Serie A fixtures, perform a read-only paired parity audit against the original feature source. Establish exact goals, points, corners and card conventions; do not change the frozen contract to fit the candidate.
5. Demonstrate that the historical archive can be captured, hashed and attested before a target quote, and identify a separately qualified source for 2026/27 current-season matches.
6. Keep all inference in shadow mode until the existing preregistered 30-primary-completed-event outcome-read gate is satisfied.

## Frozen invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- 19 original ordered features and 20×2 weights unchanged.
- `active_lambda=0` remains the market; `shadow_residual_lambda=1` remains research-only.
- Historical stability gate remains failed.
- Prospective outcome-read gate remains closed at 0/30.
- No inference, training/refit, betting, publication, promotion or claim of superiority.

## Actions not performed

No dataset download, provider/API call, credential use, OpenPlay-candidate Supabase read, Supabase write/DDL, protected 2026/27 target-outcome read, model inference, training/refit, candidate/protocol change, production `.pkl` change, schedule change, main update or merge. Separate project monitoring used five read-only pre-match timestamp/calendar queries plus one schema-metadata query.
