# Original MARKET_ANCHOR_1X2_V2 — Open-Matchday source audit

**Latest review:** 2027-01-01 09:57 UTC  
**Decision:** `HOLD_NONCOMMERCIAL_AND_UPSTREAM_RIGHTS_AND_FIELD_PROVENANCE_UNRESOLVED`  
**Scope:** public repository documentation and aggregate build metadata only. No raw CSV, fixture file, release archive, or dataset row was downloaded or opened. One result-bearing example embedded in documentation was visible; it is recorded separately below and was not used.

## 1. Pinned upstream state

The latest reviewed upstream commit is [`50636d7ac71b48885728c395d62ecc861f0c5164`](https://github.com/oladeeayo/open-matchday/commit/50636d7ac71b48885728c395d62ecc861f0c5164), message **Daily data refresh 2027-01-01**, committed at **2027-01-01 06:18:38 UTC**. The pinned `build_summary.json` blob is `ef1008d983c9c186e84c5c99be53a15703e198b2`, generated at **2027-01-01 06:10:33 UTC**.

Other reviewed blob SHAs:
- README: `a8767cabcfe8fb6c5e23ab2431cf3ec35dd61ab7`
- DATA_DICTIONARY: `640dc58c2de961afbdb9b3960a71216ecb230223`
- DISCLAIMER: `198a9cc33cfe25534213a38346d7f10e07e6a1a9`
- LEAGUE_INDEX: `fb1ddee2044309015237e1a393c12f29bf65589c`

The README claims a daily 00:00 UTC refresh; the current pinned build reports its actual generation time as 06:10:33 UTC. For any future point-in-time proof, use the exact build/receipt timestamp, not the nominal cadence.

## 2. Latest Serie A catalogue metadata — not raw match evidence

| Serie A 2026/27 build metadata | Value |
|---|---:|
| Finished result rows in build summary | 160 |
| Upcoming fixture rows | 220 |
| Latest result date in build summary | 2026-12-20 |
| Build errors | 0 |
| Build warnings | 0 |
| Build-summary `corners` counter | 0 — semantics unspecified |
| Build-summary `flashscore_stats` counter | 8 — semantics unspecified |

These are aggregate catalogue/build metadata only. Neither counter is documented as an exact per-match coverage count. No inference about corner or card completeness is permitted from these numbers.

The README advertises 147 competitions, while the data dictionary describes a results schema shared by 75 competitions. These are different documented scopes; they must not be treated as equivalent counts or as proof of 147 fully populated results datasets.

## 3. Feature-family overlap and provenance limits

The documented result schema has goals/results, corners, yellow cards and red cards, which are plausible raw ingredients for parts of the unchanged V2 feature families. Points can be derived from prior match results using the existing 3/1/0 rule. This is schema-level possibility only: no row-level completeness, exact Serie A 19-feature coverage, or parity with the original feature builder was verified.

A new provenance mismatch is visible in the current documentation:
- README names ESPN, FotMob and Flashscore as enrichment sources; it specifically attributes corner splits and other enrichments to FotMob and Flashscore.
- DATA_DICTIONARY's row-level `source` enum lists `openligadb`, `fixturedl`, `espn`, `fd.co.uk`, and `soccerway`; it does not list FotMob or Flashscore.
- LEAGUE_INDEX lists Serie A sources as fixturedownload, ESPN and football-data.co.uk.
- DISCLAIMER's provider-terms table does not list FotMob or Flashscore.
- The current Serie A build summary reports `flashscore_stats: 8`, but does not define whether this is a row count, a source count, or another counter.

Therefore the published row-level source field is not field-level provenance, and the current provider/rights map is incomplete. Do not treat the README's broad enrichment claims or build counters as proof that any frozen feature is available for a particular fixture.

The data dictionary also documents a fixed CET-1 time convention and warns that summer kickoff times may be one hour off local time. That is not an adequate exact kickoff clock for the V2 source-before-quote gate without an independently verified UTC fixture identity.

## 4. Rights remain a hard blocker

The current README and DISCLAIMER restrict the compilation to informational, research, educational and non-commercial use. The disclaimer says the upstream publishers' terms continue to apply and are not overridden by the compilation. It specifically describes football-data.co.uk and ESPN as personal/non-commercial sources.

The README names FotMob and Flashscore as enrichment sources, but neither appears in the disclaimer's provider-terms table or the row-level source enum. No written permission for private raw retention, automated capture, model training/evaluation, or the intended product scope is documented for those upstream sources.

**No integration, automated capture, feature calculation, or inference is authorized.** The compilation's non-commercial permission is not proof of an upstream rights chain and is not permission for a commercial Football AI product.

## 5. Source-before-quote and SHA

The exact upstream Git commit, README/data-dictionary/disclaimer/index blob SHAs, and build generation timestamp are now pinned. If rights were cleared, a private project archive could record exact response bytes, local receipt UTC, per-file SHA-256, workflow completion time and artifact digest before a later saved quote is read.

That would prove that the project possessed those exact bytes before the quote. It would not prove upstream first-observed or per-field correction times, which are not documented. No private archive has been implemented or authorized. Source-before-quote is therefore **not proven**.

## 6. Documentation exposure — quarantined, not used

During this documentation-only review, one result-bearing current-season example row embedded in `DATA_DICTIONARY.md` was visible. No row from a dataset CSV or release asset was downloaded or opened. The example's result values were not copied, used, calculated from, or fed into any model, test fixture, feature builder, inference, training, or evaluation.

For blinding integrity, this is recorded as a **potential protected 2026/27 documentation-example exposure**. Exclude that documentation example from all model research and evaluation. The 30-primary-completed-forecast outcome gate remains **CLOSED at 0/30**; this exposure does not count toward the gate and does not authorize opening any further protected outcomes.

## 7. Frozen original V2 invariants

The original candidate remains unchanged:
- candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`;
- exactly 19 original ordered features and original 20×2 weights;
- scaler and imputer unchanged;
- `active_lambda=0` remains the market fallback;
- `shadow_lambda=1` remains research-only;
- historical stability gate remains **FAILED**;
- prospective target-outcome gate remains **CLOSED at 0/30**.

This current-season source does not replace the original 2016/17–2025/26 training window and cannot justify a refit or a change to the frozen contract.

## 8. What was not done

- No raw match CSV, fixtures CSV, release archive, or dataset row was downloaded or opened.
- No provider API call, account, or key was used or created.
- No Supabase access for this source audit; no saved-quote read or odds-value read.
- No feature calculation, inference, training/refit, threshold tuning, or evaluation occurred.
- No production `.pkl`, original weight, feature-order, lambda, schedule, main branch, or other-agent setting was changed.
- No paid API request, bet, publication, or promotion occurred.
- One result-bearing documentation example was visible as described in Section 6; its values were not used.

## 9. Reconsideration requirements

1. Written permission from the dataset maintainer for the intended private research use and explicit downstream scope.
2. Written upstream permission for private raw retention and ML research/evaluation for each relevant Serie A field, including FotMob and Flashscore enrichment.
3. Exact per-match Serie A coverage and field-definition parity for all 19 original features, including card features and corner totals.
4. A stable fixture identity and independently verified UTC kickoff clock.
5. A private, immutable, commit-pinned source archive with receipt UTC and SHA-256, completed strictly before every later quote.
6. Keep the independent 30-primary-completed-forecast outcome gate closed until its own prospective cohort is satisfied.

Until all requirements are met, keep Open-Matchday on **HOLD** and do not integrate it.
