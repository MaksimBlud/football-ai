# Sports Data Vault — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review time:** 2026-12-11 04:52 UTC  
**Decision:** `HOLD_FREE_SAMPLE_SCOPE_AND_AUTOMATION_RIGHTS_AND_HISTORY_COVERAGE_UNVERIFIED`  
**Scope:** official data/pricing page and official terms only. No account, sample download, dataset asset, API request, Supabase access, or match row was used.

## Potential technical fit

The official Football section documents:
- match rows with kickoff in UTC, score, and whether statistics exist;
- match-stat rows with corners, shots, possession, cards and other full-time statistics;
- top-five European league coverage back to August 2025, and stated coverage of all listed competitions from September 2026;
- a daily rebuild at 09:00 Hong Kong time (01:00 UTC) containing the previous day's data.

Those fields are schema-level candidates for parts of the unchanged V2 inputs: points/goals can be derived from scores, and corners/cards are listed in match statistics. This does **not** establish exact Serie A row coverage, null rates, stable fixture identity, or parity with the original 19-feature builder.

## Free versus paid coverage

The Football page lists a **free sample limited to the last 7 days (9.9 MB)**. It does not state that this sample includes the complete 2026/27 season history, that it is refreshed daily for repeatable automated capture, or that its exact Serie A fixtures contain every required field.

The full current-season 2026/27 file is listed at 136.5 MB with 44,585 match rows and 29,778 match-stat rows. The published prices are US$19 for one season, US$10/month for the current season, and US$99 for the full archive. The monthly plan is the one explicitly described as including raw daily snapshots. These are page metadata only; no file was downloaded.

A 7-day sample cannot reconstruct the already elapsed 2026/27 5- and 10-match rolling histories for all Serie A clubs. In principle, repeated authorized daily receipts could accumulate a new prospective history from now, but that would require explicit confirmation that the free sample is repeatably available and may be retained/automated. It would take several matchweeks to build a full 10-match window for every club.

## Source-before-quote and SHA

The stated daily rebuild time and a project-side receipt timestamp plus SHA-256 could support a local source-before-quote proof **if** the exact sample bytes are lawfully and repeatedly available before each quote. The page does not document per-record first-observed or correction timestamps. The raw daily snapshots are described in the full dataset, but their inclusion in the free sample is unverified.

A local receipt SHA proves which bytes the project possessed before a quote. It does not prove upstream first publication, field-level provider origin, or correction chronology.

## Rights and storage gate

The Football page states **single-user research use** and prohibits redistribution, resale, and public re-hosting. The Terms page says purchased files are licensed to the purchaser for their own research and internal analysis, and separately states that the dataset is collected from public pages and is not affiliated with or licensed by Livescore or other named sources.

The reviewed pages do not explicitly settle:
1. whether the free sample carries the same single-user research licence as purchased files;
2. whether repeatable automated retrieval of the free sample is permitted;
3. whether private raw-data retention for a prospective archive is permitted;
4. whether internal AI/ML inference on the data is permitted;
5. whether required upstream rights from Livescore and other sources are cleared.

**Decision: HOLD.** Do not download, automate, archive, calculate features, or run inference until those points are clarified in writing. The full current-season file is paid and is not an allowed workaround.

## Binding original V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`.
- Exactly 19 frozen features and 20×2 weights.
- `active_lambda=0` remains the market.
- `shadow_residual_lambda=1` remains research-only.
- Historical stability gate remains FAILED.
- The separate prospective evaluation gate remains closed until 30 eligible primary completed forecasts are captured under the frozen protocol.
- NO_BET; no automatic promotion.

No legacy XGBoost model, refit, threshold tuning, production `.pkl` change, paid data/API call, paid The Odds API call, Supabase write/DDL, protected 2026/27 outcome read, schedule change, or main update is introduced.

## Official pages reviewed

- [Football datasets, free sample, coverage and pricing](https://sportsdatavault.com/en/data/)
- [Terms of use and data licence](https://sportsdatavault.com/en/terms)
