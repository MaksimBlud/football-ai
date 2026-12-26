# Original MARKET_ANCHOR_1X2_V2 — duplicate-team same-day input hazard audit

**Audit date:** 2026-12-26  
**Scope:** static review of the pinned original feature builder and current date-only as-of manifest; a one-off audit of the already-existing GitHub Actions historical source artifact; and synthetic regression fixtures. No new Football-Data request was made.  
**Decision:** the duplicate-team/same-date hazard is a valid defensive guard, but **no same-day leakage was found in the exact ten historical CSV byte streams pinned by the frozen candidate reference**. The 19-feature sequential replay and same-day-batched replay matched on all 3,800 source rows. The original 3,799-row training fingerprint was also reproduced exactly without fitting/refitting the model; no model or feature code is changed.

## Finding

The original builder source pinned by the V2 as-of adapter is:

- `historical_football_signal_lab.py`, Git blob SHA `401b3a0893371bfa4a488ec92a4a54af2678c8f7`.
- Its `build_point_in_time_features()` parses the date-only `Date` field, sorts by `match_date` with a stable sort, computes a row's features from the current per-team deques, and immediately appends that row's completed result/statistics to the deques before processing the next row.
- It does not group same-calendar-day fixtures or embargo all rows from the target's calendar date. When a team appears in two fixtures on the same date, the second row can consume the first row's result. The order is the source-file order among equal dates, not a proven kickoff order.

The current prospective as-of adapter is:

- `serie_a_v2_asof_feature_manifest.py`, Git blob SHA `06393c494e454149e679b2a0826c194de94ed3f5`.
- Its `_stats_asof()` keeps only rows with `_match_date < quote_date`; `build_manifest()` sets the feature-history cutoff to UTC midnight on the quote's calendar date.
- Therefore every same-day historical row is excluded from prospective features, regardless of its position in the source file.

These are not equivalent for malformed or duplicate same-day inputs. In a valid league fixture list, a team should appear at most once per calendar date; if that invariant holds in the frozen training input, this edge case does not demonstrate a real-match training/serving mismatch.

## Synthetic reproduction

The new offline regression uses only invented fixtures and values. It deliberately creates an **invalid same-day double-booking** for one team to exercise the edge case. It creates:

1. A prior-day win for Beta.
2. A same-day win for Alpha.
3. A same-day target fixture Alpha–Beta.

If the same-day Alpha win appears before the target in the date-only source order, the original sequential builder reports `diff_points_5 = 0` for Alpha–Beta. If the two same-day rows are reversed, the same feature becomes missing. The as-of manifest excludes the same-day Alpha result in both orderings and therefore remains invariant.

This demonstrates that malformed same-team/same-date rows can make the original builder order-dependent, while the prospective adapter embargoes that date. It is **not** evidence that valid Serie A fixtures leak same-day results, and it does **not** quantify how many real historical rows are affected.

## One-off exact-source archive audit — 2026-12-26

The audit read the already-existing GitHub Actions artifact **17912414078** from run [#51950476876](https://github.com/MaksimBlud/football-ai/actions/runs/51950476876), not the provider directly. The artifact ZIP SHA-256 is `81f314178b9613634697f61e136949db16896ba1019f16169f0322e4f092480c`; it was created on 2026-12-26 at 12:54:08 UTC. Its diagnostic manifest reports 3,800 historical rows, ten old-season CSVs, and explicitly records `2026_27_public_results_downloaded=false`.

All ten CSV SHA-256 values match the ten corresponding entries in the frozen training reference `experiments/market_anchor_v2_saved_cohort_replay_report.json` (Git blob `4e02fe7b970d0ea56227e78737385d5038d07242`). The reference pins the unchanged candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, 3,799 training rows and training fingerprint `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`.

| Season | Rows | CSV SHA-256 |
|---|---:|---|
| 2016-17 | 380 | `39eb2bc1812897e01c280b711b3b8f5c15d3dee111aa09fbdf2e4abd7404bca3` |
| 2017-18 | 380 | `664a8874d3a33923036120c4162e72f13887e0897b51effe27f89969c79c335d` |
| 2018-19 | 380 | `2baea8a1fb31096960b5f5797d31dbb6b454eb41b00845e6b0b79feb82a0e3d0` |
| 2019-20 | 380 | `f33233e0c428ebe4f7cb854c4a504e0b59c4e009ee8b679269486e26afdc575b` |
| 2020-21 | 380 | `c09196fa18877547442807d375317299947abdd6d51a5e0df044cc6026e13f36` |
| 2021-22 | 380 | `6a9555d5a90e652a883fd2862a52545c06e264016cd770347c067a6d7c993170` |
| 2022-23 | 380 | `9960837f37a97ae700f876c87b85a8b7a2f5a5d05a53077830c21b9db8880c45` |
| 2023-24 | 380 | `343a89db026fe4204ebeabd663cdfee8d02a45457828fc1cb63fa630ca170723` |
| 2024-25 | 380 | `79d87a5b18771e066ac7419b7876bfd9771a68ca117a9712375d6bc9685abee3` |
| 2025-26 | 380 | `709ae279617d16af226312bcceac941e71241745ddaf950bdac2b83afad4fcbb` |

Across these exact source bytes:

- 3,800 rows; 380 per season.
- All required columns are present and non-null: `Date, HomeTeam, AwayTeam, FTHG, FTAG, FTR, HC, AC, HY, AY, HR, AR`.
- 0 duplicate `(season, date, home, away)` fixture identities.
- 0 teams appearing in more than one fixture on the same date within a season.
- A replay of the pinned original builder's 30-match deque / `TeamMatch` / `_snapshot` semantics was compared with a date-batched replay that computes every fixture on a date before appending any result from that date. Across `3,800 × 19 = 72,200` feature cells, **0 mismatches** were observed at absolute tolerance `1e-12`.

Because all ten historical CSV hashes match the frozen reference, the same-day uniqueness audit covers the exact historical source files pinned for the candidate's training input. The recovery script concatenates the ten files in the frozen season order and calls the pinned original builder once; the audit repeated that concatenated input order. Across all 3,800 rows globally (not merely within each season), there are 0 duplicate fixture identities and 0 same-date team reuses. The sequential and date-batched no-same-day-update replays match across all 72,200 feature cells.

The training frame was then reconstructed without fitting the model: the exact original builder, season-key merge, V1 `_prepare` filtering and V2 `_training_fingerprint` canonicalization were applied. Result: **3,799 rows** and SHA-256 `f27ab985ae90bb8e94ba8d548847695888c232f43b3e9be93074f39e1a7a5098`, an exact match to the frozen candidate reference. The one excluded raw fixture is Torino–Fiorentina on 2022-01-10 because no valid 1X2 market triplet is available; this is the expected market-availability filter, not an outcome-based exclusion. No optimizer, `fit_residual_model`, model fitting, weight generation or candidate write was run.

This closes the narrow question raised by this PR: the original stable-sort sequential update cannot leak one same-day fixture into another for these exact training-source files, because no team has two fixtures on one date. The prospective as-of adapter's stricter whole-day embargo is therefore feature-equivalent on these exact frozen training source bytes for all 19 football features.

## What is and is not established

- **Established:** the two checked code paths apply different same-day rules; the synthetic test reproduces order dependence in the original sequential builder and same-day invariance in the as-of manifest.
- **Established for the exact frozen training inputs:** all ten historical CSV hashes match the candidate reference; the 3,800 concatenated rows have no same-day team reuse or duplicate fixture identity; sequential and date-batched 19-feature values match across 72,200 cells; the 3,799-row training fingerprint is reproduced exactly without fitting the model.
- **Still not established:** any prospective forecast quality or superiority over the market. No independent prospective Brier/LogLoss evaluation was performed and no 2026/27 target outcome was read.
- **Consequence:** verify the frozen training input's fixture identities and same-team/date uniqueness before making a strict parity claim. If the uniqueness invariant holds, this synthetic edge case does not imply a real-match mismatch. The existing Draft [#1131](https://github.com/MaksimBlud/football-ai/pull/1131) adds a fail-closed same-day team-reuse guard to the prospective adapter; this audit complements that guard by documenting the original builder's behavior. No refit or candidate change is proposed.

## Required invariant

Keep the original candidate SHA `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`, its 19-feature order, weights, scaler/imputer, training fingerprint, `active_lambda=0`, and `shadow_lambda=1` unchanged. Do not patch the original builder or retrain in this audit. Any future resolution must preserve the frozen contract and be separately reviewed; no post-hoc threshold or weight adjustment is permitted.

The 30-primary-completed-event feature-input gate and the separate 30-eligible-prospective-forecast target-outcome evaluation gate remain distinct. This audit opens neither gate and reads no protected outcomes.

## Safety

- One pre-existing historical artifact was downloaded from GitHub Actions and its ten 2016/17–2025/26 CSVs were read for this one-off audit; no new Football-Data HTTP request was made. The training feature frame/fingerprint was reconstructed, but no optimizer, fit/refit, inference or candidate write was run. No 2026/27 target outcome was read.
- No Supabase access, writes, or DDL.
- No provider/API request or credit spend. This audit does not authorize future automated Football-Data capture; the current provider-rights preflight remains fail-closed.
- No production `.pkl`, candidate, feature, weight, scaler, imputer, lambda, threshold, or protocol change.
- No training/refit, inference, evaluation, betting, publication, or promotion.
- No main update, merge, cron change, or other-agent setting change.
- Draft / HUMAN-MERGE only.
