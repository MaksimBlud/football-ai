# Original MARKET_ANCHOR_1X2_V2 — open-matchday source audit

**Superseding review:** 2026-12-05 06:49 UTC  
**Decision:** **HOLD — non-commercial compilation terms, unresolved upstream rights, incomplete field-level provenance, and unverified per-match feature coverage.**  
**Scope:** documentation and repository metadata only. No raw Serie A CSV, fixtures CSV, or source archive was downloaded or read.

## 1. Why this source remains worth tracking

The public repository [oladeeayo/open-matchday](https://github.com/oladeeayo/open-matchday) advertises daily refreshed 2026/27 CSVs for 75 competitions, including Serie A. Its documented schema contains full-time scores, points-derivable results, corners, yellow/red cards, shots and shots on target. It is therefore a plausible *technical* overlap with the original V2 feature families, but public availability is not a data licence.

The latest reviewed upstream commit is [`3d71e7f9323dc6c017c746ed726d239a2940df86`](https://github.com/oladeeayo/open-matchday/commit/3d71e7f9323dc6c017c746ed726d239a2940df86), message `Daily data refresh 2026-12-04`, committed at **2026-12-04 00:43:20 UTC**. Its pinned `build_summary.json` blob is `eb0920ab216076dfc7a47c8a879d73eb28f6e63b`, generated at **2026-12-04 00:32:03 UTC**.

## 2. Latest Serie A catalogue metadata — not raw match evidence

| Serie A 2026/27 build metadata | Value |
|---|---:|
| Finished result rows | 130 |
| Upcoming fixture rows | 250 |
| Latest result date | 2026-11-30 |
| Build errors | 0 |
| Build warning | `fotmob corners: fotmob blocked earlier in this run; using cache` |
| Build-summary `corners` counter | 0; semantics are undocumented |

**Important correction to the 2026-11-25 audit:** the earlier manifest treated a prior build-summary `corners` value as if it were a count of rows with corner totals. The current build summary exposes `corners: 0` and does not document that counter's meaning. It must not be interpreted as a per-match row count or as evidence that corner coverage is complete. The refreshed manifest now records the counter as **UNSPECIFIED**, and sets the exact row count with corner totals to **unknown**, not 130.

No CSV rows were inspected. The 130/250 figures are catalogue counts only.

## 3. Feature-family overlap and coverage limits

The README and data dictionary document these result fields: full-time goals/result, corners, yellow cards, red cards, shots and shots on target. Points can be derived from the full-time result using the original builder's existing 3/1/0 rule. The original frozen candidate uses 19 ordered inputs from points, goals for/against, corners for/against, yellow cards and red cards.

The same README describes coverage as uneven:
- shots, fouls and cards: approximately **19%** of result rows;
- corner totals: approximately **19%** of result rows;
- first/second-half corner splits: claimed for every played match in the top-10 leagues.

These are repository-wide approximate claims, not exact per-fixture Serie A completeness. The top-10 corner-split claim is attributed to **FotMob**, while the Serie A League Index lists `fixturedownload + ESPN + football-data.co.uk`. The row-level `source` field enumerates `openligadb`, `fixturedl`, `espn`, `fd.co.uk`, and `soccerway`; it is not field-level provenance and does not identify FotMob as the corner source. The disclaimer's provider-terms table also omits FotMob.

Therefore the published schema establishes only broad field-family overlap. It does **not** establish exact 19-feature parity, field definitions identical to the frozen Football-Data builder, or non-null Serie A values for each match. Sparse card coverage is especially material because the original candidate contains four yellow/red rolling features. Do not replace missing values with zero, substitute fields, change the frozen imputer, or alter the feature order.

The results schema has no stable match ID; documented identity is based on date and team names. The published `time` uses a fixed CET-1 convention and may be one hour off in summer. The existing V2 date-only cutoff and same-day exclusion must not be weakened to compensate.

## 4. Rights remain a hard blocker

The open-matchday compilation is explicitly for **informational, non-commercial use**. It allows research with attribution, but prohibits selling, sublicensing, charging for access, or presenting the dataset as a commercial feed. Its disclaimer expressly says upstream publisher terms continue to apply and are not overridden by the compilation.

For the Serie A source set:
- **football-data.co.uk** — described as personal, non-commercial use; the project's pending V2 rights review denies automated capture and inference absent authorization.
- **ESPN** — described as personal, non-commercial use.
- **fixturedownload.com** — described as free fixture/result feeds, but exact automated-retention and ML-use permission was not established in this audit.
- **FotMob** — identified by the README as the source for top-10 corner splits, but absent from the disclaimer's provider-terms table.
- **OpenLigaDB** — listed as a German-league source, not the Serie A sources in the League Index.
- **Soccerway** — listed as a possible merge source, but its exact Serie A field-level contribution and rights are unresolved.

No written permission was found for private raw-source retention or for model training/evaluation across these upstream fields. The compilation's non-commercial research grant does not clear the upstream rights chain and is not permission for a commercial Football AI product.

**No integration, automated capture, feature calculation, or inference is authorized.**

## 5. Source-before-quote and SHA

This source has a useful *technical* chronology primitive: a Git commit SHA, immutable Git blob SHAs, and a daily build timestamp. If rights were cleared, a private project archive could record the exact pinned commit, raw response bytes, local receipt UTC, per-file SHA-256, workflow completion time, and artifact digest before a later saved quote is read.

That would prove that the project possessed those exact bytes before the quote. It would **not** prove upstream first-observed or per-field correction times: those are not published in the reviewed documentation. No private archive has been implemented or authorized.

## 6. Frozen original V2 invariants

The original candidate remains unchanged:
- candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`;
- exactly 19 original ordered features;
- original 20×2 weights, scaler and imputer unchanged;
- `active_lambda=0` remains the market fallback;
- `shadow_lambda=1` remains research-only;
- historical stability gate remains **FAILED**;
- prospective target-outcome gate remains **CLOSED at 0/30**.

This source does not replace the original 2016/17–2025/26 training window and cannot justify a refit or a change to the frozen contract.

## 7. What was not done

- No raw match CSV, fixtures CSV, or source ZIP was downloaded, read, or archived.
- No provider API call, account, or key was used or created.
- No Supabase access for this source audit; no saved-quote read or odds-value read.
- No feature calculation, inference, training/refit, threshold tuning, or protected 2026/27 target-outcome read.
- No production `.pkl`, original weight, feature-order, lambda, schedule, main branch, or other-agent setting was changed.
- No paid API request, bet, publication, or promotion occurred.

## 8. Reconsideration requirements

1. Written permission from the dataset maintainer for the intended private research use and explicit downstream scope.
2. Written upstream permission for private raw retention and ML research/evaluation for each relevant Serie A field, including FotMob-derived corner splits.
3. Exact per-match Serie A coverage and field-definition parity for all 19 original features, including card features and corner totals.
4. Stable fixture identity or a separately tested collision-safe date/team identity contract.
5. A private, immutable, commit-pinned source archive with receipt UTC and SHA-256, completed strictly before every later quote.
6. Keep the independent 30-primary-completed-forecast outcome gate closed until its own prospective cohort is satisfied.

Until all requirements are met, keep open-matchday on **HOLD** and do not integrate it.
