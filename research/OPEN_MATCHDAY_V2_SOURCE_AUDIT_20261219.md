# open-matchday — original MARKET_ANCHOR_1X2_V2 source audit

**Review date:** 2026-12-19 UTC  
**Decision:** `HOLD_NONCOMMERCIAL_COMPILATION_UPSTREAM_RIGHTS_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED`

## Scope

This is a documentation and repository-metadata audit of [open-matchday](https://github.com/oladeeayo/open-matchday) as a possible free 2026/27 lagged-statistics source for the unchanged original `MARKET_ANCHOR_1X2_V2` 19-feature contract. No provider API request, account, key, or paid call was made for this candidate audit. No Supabase source-candidate read was made; the automation separately performed a read-only aggregate on the project's pre-match odds ledger, without selecting odds values or outcomes. No provider rows were used for feature calculation, inference, training, or metrics.

**Evaluation hygiene incident:** during repository path verification, a result-bearing 2026/27 CSV was inadvertently opened. Its rows and values are excluded from this audit and must not be used in any V2 feature, prediction, cohort, or evaluation work. Treat this automation's exposure to that external result file as a blinding incident; do not claim that this automation remained outcome-blind. This audit relies only on the repository documentation and aggregate build metadata listed below.

## What appears useful

The README advertises 2026/27 data for 75 competitions, including Serie A, with results, fixtures, shots, shots on target, fouls, cards, corners and goal minutes. The README says the data is refreshed daily and has no API key or paid feed. It lists Serie A inputs as fixturedownload, ESPN and football-data.co.uk, and says FotMob supplies top-10 corner totals and half splits.

The current `build_summary.json` metadata says:
- generated at `2026-12-18T04:47:19Z`;
- Serie A has 150 result rows and 230 fixture rows;
- latest Serie A match date is `2026-12-14`;
- a warning says FotMob was blocked earlier in the run and a cache was used.

This metadata is not evidence that the frozen 19 features are complete for each fixture. The README itself estimates shots/fouls/cards and corner totals at roughly 19% of result rows overall. The build summary has no per-feature or per-fixture completeness counts.

## License and upstream rights

The repository has no OSI-approved license file. `CITATION.cff` declares `license: other` and points to `DISCLAIMER.md`. The README and disclaimer grant only informational, non-commercial use with attribution; they prohibit selling, sublicensing, charging for access, or presenting the data as a commercial feed.

The disclaimer states that upstream provider terms continue to apply and are not overridden by this compilation. It describes football-data.co.uk and ESPN as personal/non-commercial sources. It names fixturedownload, OpenLigaDB, FotMob and Soccerway in the build documentation, but does not provide complete, independently verified permissions for systematic collection, retention, frozen model inference, AI training or commercial use for each provider. The build pipeline runs in a private repository, so the acquisition implementation and per-source collection history are not independently auditable here.

Therefore the repository's non-commercial compilation grant does not establish that the project's intended inference or any automated source capture is authorized. Written permission and provider-specific rights evidence would be required before integration.

## Point-in-time provenance and feature suitability

- The repository claims a daily refresh, but publishes no per-match or per-field first-seen timestamps.
- No immutable source receipt, correction history, or row-level capture timestamp is documented.
- A daily Git commit/build timestamp cannot prove when an individual statistic first became available or whether it was later corrected.
- The data dictionary has no stable match ID; it recommends joining on date, home and away.
- Kickoff times use a fixed CET-1 convention and the documentation warns that summer fixtures can be one hour off local time. That is not sufficient for strict quote-time gating.
- The data dictionary documents nullable stats and the README describes uneven coverage. Exact 19-feature completeness for the frozen candidate is unverified.
- The latest Serie A date in the reviewed build metadata is 2026-12-14, four days before this audit's review date.

Consequently `source_before_quote` cannot be established from this repository's public artifacts, even if a future fixture has a row in the daily CSV.

## Decision

**HOLD — do not integrate, archive as an authorized V2 source, or run frozen inference from open-matchday.**

Reconsider only after all of the following are independently documented:
1. written rights for automated collection, private retention, original frozen inference and the intended project use from every relevant upstream provider;
2. a reproducible source-build implementation or immutable per-row/per-field first-seen and correction receipts;
3. reliable UTC kickoff provenance;
4. measured, lawful per-fixture coverage of the exact 19 frozen inputs.

No candidate weights, feature definitions, imputer/scaler, `active_lambda=0`, `shadow_lambda=1`, protocol, thresholds, production artifacts, schedules, or outcome gates are changed by this audit.

## Evidence references

- [README.md](https://github.com/oladeeayo/open-matchday/blob/9e3b6654e343f8d41039a02fdbe2032e256a904d/README.md) — blob `b50fe89e1735e6d306ea6dc8eae5169cb6f47a7e`
- [DISCLAIMER.md](https://github.com/oladeeayo/open-matchday/blob/9e3b6654e343f8d41039a02fdbe2032e256a904d/DISCLAIMER.md) — blob `198a9cc33cfe25534213a38346d7f10e07e6a1a9`
- [CITATION.cff](https://github.com/oladeeayo/open-matchday/blob/9e3b6654e343f8d41039a02fdbe2032e256a904d/CITATION.cff) — blob `68676b873baeedbc49f24683749c7cdbcdf5a75c`
- [LEAGUE_INDEX.md](https://github.com/oladeeayo/open-matchday/blob/9e3b6654e343f8d41039a02fdbe2032e256a904d/LEAGUE_INDEX.md) — blob `bd742bb069c72b08f41b7631a1ae14e5c05947b3`
- [DATA_DICTIONARY.md](https://github.com/oladeeayo/open-matchday/blob/9e3b6654e343f8d41039a02fdbe2032e256a904d/DATA_DICTIONARY.md) — blob `640dc58c2de961afbdb9b3960a71216ecb230223`
- [build_summary.json](https://github.com/oladeeayo/open-matchday/blob/9e3b6654e343f8d41039a02fdbe2032e256a904d/build_summary.json) — blob `7eb5619403af2e9440b78203f1a8bb312a0bf6b1`
- Original frozen V2 candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
