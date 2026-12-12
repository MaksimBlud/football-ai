# Open-Matchday source audit for original MARKET_ANCHOR_1X2_V2 — 2026-12-12

**Decision: `HOLD_NONCOMMERCIAL_SCOPE_UPSTREAM_RIGHTS_FEATURE_COVERAGE_AND_POINT_IN_TIME_PROVENANCE_UNRESOLVED`.**

This is a documentation-only screen of [open-matchday](https://github.com/oladeeayo/open-matchday) as a possible free current-season source for the unchanged original `MARKET_ANCHOR_1X2_V2`. No source CSV, dataset archive, API, or match row was downloaded or opened.

## Pinned evidence reviewed

The upstream repository was reviewed at commit [`13ff67568fb58b8920f7c1615ae6420066c10149`](https://github.com/oladeeayo/open-matchday/commit/13ff67568fb58b8920f7c1615ae6420066c10149), committed 2026-12-11 14:30:05 UTC.

- [README](https://github.com/oladeeayo/open-matchday/blob/13ff67568fb58b8920f7c1615ae6420066c10149/README.md)
- [LEAGUE_INDEX](https://github.com/oladeeayo/open-matchday/blob/13ff67568fb58b8920f7c1615ae6420066c10149/LEAGUE_INDEX.md)
- [DATA_DICTIONARY](https://github.com/oladeeayo/open-matchday/blob/13ff67568fb58b8920f7c1615ae6420066c10149/DATA_DICTIONARY.md)
- [DISCLAIMER / data rights](https://github.com/oladeeayo/open-matchday/blob/13ff67568fb58b8920f7c1615ae6420066c10149/DISCLAIMER.md)

The README advertises 2026/27 CSVs for 75 competitions, including Serie A, with daily publication and no API key. The Serie A entry in LEAGUE_INDEX identifies `fixturedownload + ESPN + fd.co.uk` as its row sources. The README separately says top-10 corner splits are obtained from FotMob.

## Potential usefulness and feature limitations

The documented result schema includes full-time goals/result and team-level corners, cards and other statistics. This is superficially relevant to the frozen V2 rolling inputs.

It is not yet a complete 19-feature source:

- The README estimates shots/fouls/cards and total-corner values at about 19% of result rows; it separately claims first-/second-half corner splits for every played match in the top-10 leagues. These are repository-wide claims, not a verified per-fixture Serie A coverage matrix.
- The row-level `source` field identifies the winning provider for a row; documentation does not establish a per-field source map for every V2 feature.
- No per-record/per-field first-observed or correction timestamp is documented. A daily Git commit/build timestamp is not an upstream first-publication timestamp and does not prove when a particular statistic first became available.
- The README says statistics from football-data.co.uk can lag by one or two gameweeks.
- Match `time` uses a fixed CET-1 convention and may be one hour off in summer. It must not be treated as a canonical UTC kickoff clock for a strict source-before-quote test.

Consequently, exact original 19-feature parity, missingness, freshness and Serie A per-fixture coverage remain unverified. No thresholds or feature substitutions are proposed.

## Rights and retention

The compilation's own terms permit informational **non-commercial** use in personal projects, research, journalism, dashboards and open-source tools with attribution. They prohibit selling or charging for access. The disclaimer explicitly says upstream provider terms still apply and that this compilation does not override them.

The published Serie A source list includes ESPN and Football-Data.co.uk, whose own terms are restrictive; the README also attributes top-10 corner splits to FotMob. The repository does not establish the upstream licences or sublicensing chain for this project's automated collection, private raw retention, or frozen-model inference. A non-commercial compilation statement is not a provider-issued licence for every underlying field.

**Project decision:** do not automate capture, persist raw source rows, calculate V2 features, or run frozen inference from this candidate unless the relevant upstream rights and the permitted automation/retention/inference scope are independently established. Public availability and a Git commit SHA prove neither those rights nor upstream point-in-time history.

## Frozen V2 invariants

- Candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`
- Original ordered feature count: 19
- Weight matrix: 20 × 2
- `active_lambda=0` remains exact de-vigged market fallback.
- `shadow_residual_lambda=1` remains research-only.
- Historical stability gate remains FAILED; automatic promotion remains disabled.
- The preregistered 30-primary-completed-event outcome-read gate remains unchanged and closed.

## Evidence boundary

Documentation only. No account/key, API call, provider contact, CSV/dataset download, row access, feature calculation, inference, training, target-outcome read, Supabase operation, paid request, production `.pkl` change, candidate/weight/contract change, schedule change, main update or merge occurred.

This audit is not legal advice and does not authorize integration. A future source-first trial would require an explicit rights review first, then a separately approved read-only sample, per-response SHA and local receipt timestamp, exact fixture/field coverage, and a pre-kickoff capture proof.

