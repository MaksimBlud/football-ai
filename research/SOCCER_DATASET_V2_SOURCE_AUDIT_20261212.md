# MARKET_ANCHOR_1X2_V2 source audit — Global Football Soccer Data Lake

**Decision: HOLD — do not ingest or use for V2 inference.**  
Reviewed: 2026-12-12 UTC. Documentation-only; no dataset files or rows downloaded/opened.

## Why this candidate was worth reviewing

The publisher describes a large match-level dataset with fixtures, match statistics, odds, lineups and player tables, and labels the published dataset CC-BY-4.0. Its schema has several fields that look relevant to the frozen V2 inputs (shots on target, corners, cards, fouls, goals and match identity). The data dictionary reports 673,966 fixture rows, 283,834 match-stat rows and 213,983 odds rows.

This is a candidate-source audit only. No mapping to the original 19 features has been performed, and no data may be used to change or retrain the frozen V2 candidate.

## Blocking findings

### 1. The repository-level CC-BY claim does not clear upstream rights

The repository identifies API-Football and football-data.co.uk as its two source providers. Its own CC-BY-4.0 file is a publisher claim; the review found no provider-issued authorization showing that the publisher may sublicense the underlying provider data for automated capture, durable storage, or V2 inference.

- Football-Data's official fair-use notice limits its free CSV use to private individuals/personal betting or academic research, via manual download or at most light automated download twice per week. It explicitly excludes commercial or AI data-training products involving automated bots/scrapers.
- API-Football's official terms say it does not grant a license to publish its data in a user's products and that the user must obtain any necessary permissions from the relevant rights holders. It also prohibits resale of the provider data.

The dataset's CC-BY declaration therefore cannot be treated as proof that all underlying rights have been cleared. No provider contact, account creation or API request was made.

### 2. Its timestamps do not prove source-before-quote

The data dictionary defines `match_stats.known_at` as kickoff + 105 minutes. That is a conservative post-match availability convention, not a per-field provider first-observed timestamp. The `stats_fetched_at` field is missing for 74.0% of match-stat rows.

The `odds.known_at` field is described as known at/around kickoff (closing line), not as an exact bookmaker quote timestamp with a source receipt preceding it. Fixture `created_at` and `updated_at` are also missing on 11.8% and 10.5% of rows, respectively, and are not documented as immutable first-observed timestamps.

Consequently, this source cannot establish the required chain:

`source_observed_at < quote_observed_at < kickoff`

A local SHA of a later download would prove only the bytes downloaded, not when each source fact first became available. No source-before-quote attestation is possible from the published fields reviewed.

### 3. It is not a free, continuous capture pipeline

The documented pipeline is a one-time, re-runnable restoration process, not a scheduled service. Its `--with-ingest` path performs API-Football ingest/backfill and the quality/discovery pipeline also references Cloudbet coverage. That is not evidence of an independently authorized, free, ongoing source. The current snapshot is not a substitute for an approved live source-capture workflow.

### 4. Coverage and metadata need reconciliation

The published data dictionary reports 23.1% missing shots-on-target values, 22.7% missing corner values and 20.9% missing yellow-card values. Exact Serie A 2026/27 completeness against the frozen V2 19-feature contract was not verified.

The repository About metadata and the v1.0.0 README/metadata report different headline sizes/date ranges. The quality report is stamped 2026-07-05 while the advertised fixture date range extends into 2027. This may reflect stale repository metadata plus scheduled future fixtures, but the snapshot/version discrepancy must be reconciled before relying on its freshness.

## Evidence reviewed

- Repository README: https://github.com/v-eatpizzanot/soccer-dataset
- Hugging Face dataset card: https://huggingface.co/datasets/eatpizzanot/soccer-dataset
- Data dictionary: https://github.com/v-eatpizzanot/soccer-dataset/blob/main/docs/data_dictionary.md
- Pipeline: https://github.com/v-eatpizzanot/soccer-dataset/blob/main/docs/PIPELINE.md
- Quality report: https://github.com/v-eatpizzanot/soccer-dataset/blob/main/QUALITY_REPORT.md
- Dataset license claim: https://github.com/v-eatpizzanot/soccer-dataset/blob/main/LICENSE
- API-Football terms: https://www.api-football.com/terms
- Football-Data fair-use notice: https://football-data.co.uk/contact.php and https://football-data.co.uk/data

## Immutable documentation revision pinned — 2026-12-12 07:55:54 UTC

The upstream GitHub repository's current `main` resolved to commit
[`af71e692edbda9e4697ce1bda2e06b551f3a0052`](https://github.com/v-eatpizzanot/soccer-dataset/commit/af71e692edbda9e4697ce1bda2e06b551f3a0052),
dated **2026-07-05 07:52:32 UTC**. The following documentation blobs were fetched at that exact commit:

| File | Git blob SHA-1 |
|---|---|
| `README.md` | `7a893bb3ef14290ba99d62d3ea9ce0e2febe2c10` |
| `docs/data_dictionary.md` | `6e62c290e47b6fe0f8d25461a841ca3343668070` |
| `docs/PIPELINE.md` | `2a69242f16b7909fb6e5ebdf4fe9b2efd335c1e6` |
| `QUALITY_REPORT.md` | `806e78b0b9694951c371c452e33a81eefef72166` |
| `LICENSE` | `ed5575539ae83318a6726b0866b110a5e6b9737b` |

This pins the **documentation revision**, not the dataset bytes. No CSV/Parquet data, Hugging Face shards, or source rows were downloaded or opened. The repository snapshot and its quality report are dated 2026-07-05; the future fixture date range in its metadata is not evidence of fresh 2026/27 match-stat coverage. The dataset-content SHA, upstream rights, per-field first-observed/correction history, and source-before-quote proof therefore remain **unverified**; the HOLD decision is unchanged.

## Decision and permitted next step

Keep this candidate at **HOLD**. Reconsider only after (a) provider-issued written rights cover automated capture, storage, research inference and any intended publication; (b) an immutable upstream revision and per-record/per-field first-observed plus correction history are available; (c) strict source-before-quote receipts and SHA verification are demonstrated; and (d) exact Serie A 2026/27 coverage for the frozen 19 inputs is independently proven.

Until then: no downloads, no API calls, no feature calculations, no inference, no use of these rows in the 2026/27 evaluation cohort. Original V2 weights, contract, `active_lambda=0`, `shadow_lambda=1`, production artifacts and HUMAN-MERGE rules remain untouched.
